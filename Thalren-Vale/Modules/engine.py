import sys
import os
import random
import json

from .player import Player
from .item import Item, Weapon, Armor, Consumable, Spellbook, RecipeScroll, Key
from .monster import Monster
from .npc import QuestGiver, Shopkeeper
from .ui import print_bordered
from .json_utils import GameEncoder, decode_game_object
from .event_manager import event_manager
from . import viewport_generator
from . import command_handler as cmd

SAVE_FILENAME = "savegame.json"

class Game:
    """
    The main game engine class. It encapsulates the game state and core logic.
    """
    def __init__(self, world_definition, content_modules):
        self.world = world_definition
        self.content = content_modules
        self.player = None
        self.game_state = {
            "time_of_day": "Day",
            "turn_count": 0,
            "day_length": 20,
            "night_length": 15
        }
        self.faction_events = {
            "bandit_raid": {
                "is_active": False, "location_key": None, "duration": 0, "original_npcs": []
            }
        }
        self.current_dungeon = None

        # The context passed to handlers is the game object itself.
        self.context = self
        self.event_manager = event_manager

    def respawn_monsters(self):
        """Clears and repopulates monsters in all locations based on the time of day."""
        monster_mapping = self.content['monster_mapping']
        for row in self.world["grid"]:
            for location_data in row:
                location_data["monsters"] = []
                monster_names_to_spawn = list(location_data.get("enemies", []))
                monster_names_to_spawn.extend(location_data.get("rare_creatures", []))
                if self.game_state['time_of_day'] == "Night":
                    monster_names_to_spawn.extend(location_data.get("night_enemies", []))
                for name in monster_names_to_spawn:
                    if name in monster_mapping:
                        location_data["monsters"].append(monster_mapping[name]())

    def update_npc_availability(self):
        """Updates NPC availability based on the time of day."""
        is_day = self.game_state['time_of_day'] == "Day"
        for row in self.world["grid"]:
            for location_data in row:
                for npc in location_data.get("npcs", []):
                    if isinstance(npc, Shopkeeper):
                        npc.is_available = is_day

    def advance_time(self, turns=1):
        """Advances the game time and handles the day/night cycle."""
        self.game_state["turn_count"] += turns
        total_cycle_length = self.game_state["day_length"] + self.game_state["night_length"]
        current_cycle_turn = self.game_state["turn_count"] % total_cycle_length
        new_time_of_day = "Day" if 0 <= current_cycle_turn < self.game_state["day_length"] else "Night"
        
        if new_time_of_day != self.game_state["time_of_day"]:
            self.game_state["time_of_day"] = new_time_of_day
            if new_time_of_day == "Night":
                print("\nThe sun sets, and darkness falls upon Thalren Vale.")
            else:
                print("\nThe sun rises, casting long shadows across the land.")
            self.respawn_monsters()
            self.update_npc_availability()
            self.process_npc_schedules()
        
        self.process_faction_events()

    def _get_location_data_by_key(self, location_key):
        """Helper to get location data from either the grid or special locations."""
        if isinstance(location_key, tuple):
            row, col = location_key
            if 0 <= row < len(self.world["grid"]) and 0 <= col < len(self.world["grid"][row]):
                return self.world["grid"][row][col]
        elif isinstance(location_key, str):
            return self.world["special"].get(location_key)
        return None

    def process_npc_schedules(self):
        """Moves NPCs based on their schedules."""
        current_cycle_turn = self.game_state["turn_count"] % (self.game_state["day_length"] + self.game_state["night_length"])
        scheduled_npcs = [npc for row in self.world["grid"] for loc in row for npc in loc.get("npcs", []) if npc.schedule]
        for loc in self.world["special"].values():
            scheduled_npcs.extend([npc for npc in loc.get("npcs", []) if npc.schedule])

        for npc in scheduled_npcs:
            target_location_key = None
            for time, location_key in reversed(npc.schedule):
                if current_cycle_turn >= time:
                    target_location_key = location_key
                    break
            
            if target_location_key and npc.current_location_key != target_location_key:
                old_loc_data = self._get_location_data_by_key(npc.current_location_key)
                new_loc_data = self._get_location_data_by_key(target_location_key)

                if old_loc_data and new_loc_data:
                    if npc in old_loc_data.get("npcs", []):
                        old_loc_data["npcs"].remove(npc)
                    if "npcs" not in new_loc_data: new_loc_data["npcs"] = []
                    new_loc_data["npcs"].append(npc)
                    npc.current_location_key = target_location_key

    def process_faction_events(self):
        """Manages the lifecycle of procedural world events."""
        event = self.faction_events["bandit_raid"]
        if event["is_active"]:
            event["duration"] -= 1
            if event["duration"] <= 0:
                raided_loc = self._get_location_data_by_key(event["location_key"])
                if raided_loc:
                    print(f"The bandits have been driven from {raided_loc['name']} and the villagers are returning.")
                    raided_loc["monsters"] = [m for m in raided_loc.get("monsters", []) if not isinstance(m, self.content['monster_mapping'].get("bandit"))]
                    raided_loc["npcs"] = event["original_npcs"]
                event["is_active"] = False
                event["location_key"] = None
                event["original_npcs"] = []
        else:
            if random.random() < 0.02:
                possible_locations = []
                for r, row in enumerate(self.world["grid"]):
                    for c, loc in enumerate(row):
                        if loc.get("type") in ["village", "camp", "plains"] and loc.get("npcs"):
                            possible_locations.append(((r, c), loc))
                
                if possible_locations:
                    loc_key, target_loc = random.choice(possible_locations)
                    print(f"\n[World Event] Word on the road is that bandits are raiding {target_loc['name']}!")
                    event["is_active"] = True
                    event["location_key"] = loc_key
                    event["duration"] = random.randint(20, 40)
                    event["original_npcs"] = list(target_loc.get("npcs", []))
                    target_loc["npcs"] = []
                    if "monsters" not in target_loc: target_loc["monsters"] = []
                    target_loc["monsters"].extend([self.content['monster_mapping']["bandit"]() for _ in range(random.randint(2, 4))])

    def get_current_location(self):
        """Gets the location data for the player's current position."""
        loc = self.player.location
        if isinstance(loc, tuple):
            row, col = loc
            if 0 <= row < len(self.world["grid"]) and 0 <= col < len(self.world["grid"][row]):
                return self.world["grid"][row][col]
        elif isinstance(loc, str):
            if self.current_dungeon and loc in self.current_dungeon:
                return self.current_dungeon[loc]
            return self.world["special"].get(loc)
        return None

    def set_dungeon(self, dungeon_data):
        """Sets the current dungeon data."""
        self.current_dungeon = dungeon_data

    def print_location(self):
        """Prints a clear and concise summary of the player's location and available interactions."""
        location_data = self.get_current_location()
        if not location_data:
            print(f"You are lost. Your map says you are at {self.player.location}, but there is nothing there.")
            self.player.location = (12, 11)
            print("You magically find your way back to Rivenshade.")
            return

        sprites_to_render = []
        if location_data.get("npcs"):
            sprites_to_render.extend(["npc.txt"] * len(location_data["npcs"]))
        if location_data.get("night_npcs") and self.game_state['time_of_day'] == 'Night':
            sprites_to_render.extend(["npc.txt"] * len(location_data["night_npcs"]))
        
        living_monsters = [m for m in location_data.get("monsters", []) if m.is_alive()]
        if living_monsters:
            sprites_to_render.extend(["monster.txt"] * len(living_monsters))

        for node in location_data.get("nodes", []):
            if "tree" in node.name.lower():
                sprites_to_render.append("tree.txt")
            elif "vein" in node.name.lower() or "rock" in node.name.lower():
                sprites_to_render.append("rock.txt")
        
        available_exits = list(location_data.get("exits", {}).keys())
        if isinstance(self.player.location, tuple):
            row, col = self.player.location
            grid = self.world["grid"]
            if row > 0 and grid[row - 1][col]: available_exits.append("north")
            if row < len(grid) - 1 and grid[row + 1][col]: available_exits.append("south")
            if col > 0 and grid[row][col - 1]: available_exits.append("west")
            if col < len(grid[row]) - 1 and grid[row][col + 1]: available_exits.append("east")

        viewport_generator.display_viewport(viewport_generator.generate_viewport(sprites_to_render), exits=available_exits)

        for quest in self.player.active_quests:
            if quest.objective.get('type') == 'ambush':
                if self.player.location == quest.objective.get('location') and self.game_state['time_of_day'] == 'Night':
                    if not quest.progress:
                        print("\nAs you step into the clearing, the shadows themselves seem to writhe and coalesce!")
                        ambush_monsters = quest.objective.get('monsters', [])
                        for monster_name in ambush_monsters:
                            if monster_name in self.content['monster_mapping']:
                                location_data.setdefault('monsters', []).append(self.content['monster_mapping'][monster_name]())
                        quest.update_progress('ambush', 'trigger')
                        if location_data['monsters']:
                            self.handle_combat(location_data['monsters'][0].name)

        title = f"{location_data['name']} ({self.game_state['time_of_day']})"
        content = []
        description = location_data.get(f"description_{self.game_state['time_of_day'].lower()}", location_data.get("description_day"))
        content.append(description)

        exits = location_data.get("exits", {})
        if exits:
            content.append("")
            content.append(f"Exits: {', '.join(exits.keys())} (`go <exit>`)")

        if self.game_state['time_of_day'] == "Night":
            npcs_in_room = location_data.get("npcs", []) + location_data.get("night_npcs", [])
        else:
            npcs_in_room = location_data.get("npcs", [])

        if npcs_in_room:
            content.append("")
            content.append("People:")
            for npc in npcs_in_room:
                if npc.is_available:
                    content.append(f"- {npc.name} (`talk to {npc.name.lower()}`)")
                else:
                    content.append(f"- {npc.name} (Unavailable)")

        items_in_room = location_data.get("items", [])
        if items_in_room:
            content.append("")
            content.append("Items:")
            for item in items_in_room:
                content.append(f"- A {item.name} (`take {item.name.lower()}`)")

        living_monsters = [m for m in location_data.get("monsters", []) if m.is_alive()]
        if living_monsters:
            content.append("")
            content.append("Danger!")
            for monster in living_monsters:
                content.append(f"- {monster.name} ({monster.health}/{monster.max_health} HP) (`attack {monster.name.lower()}`)")

        nodes_in_room = location_data.get("nodes", [])
        if nodes_in_room:
            content.append("")
            content.append("Resources:")
            for node in nodes_in_room:
                target_keyword = node.name.split()[0].lower()
                content.append(f"- {node.name} (`{node.verb} {target_keyword}`)")
        
        features_in_room = location_data.get("features", [])
        if features_in_room:
            content.append("")
            for feature in features_in_room:
                content.append(f"You see a {feature}. (`enter {feature}`)")
        
        if location_data.get('chest'):
            content.append("")
            content.append("You see a treasure chest. (`open chest`, `disarm chest`)")
        
        print_bordered(title, content)

    def get_target(self, parts):
        """Helper function to get the target of a command (e.g., 'look at sword')."""
        if len(parts) > 1:
            if parts[1] == "at" and len(parts) > 2:
                return " ".join(parts[2:])
            return " ".join(parts[1:])
        return None

    def handle_combat(self, monster_name_input):
        """Manages the turn-based combat loop."""
        from .enemy_ai import enemy_decision
        current_location = self.get_current_location()
        monsters_in_room = current_location.get("monsters", [])
        target_monster = next((m for m in monsters_in_room if monster_name_input.lower() in m.name.lower()), None)

        if not target_monster:
            print(f"There is no {monster_name_input} here to attack.")
            return

        if not target_monster.is_alive():
            print(f"The {target_monster.name} is already defeated.")
            return
        print(f"\n--- You engage the {target_monster.name}! ---")

        while self.player.is_alive() and target_monster.is_alive():
            self.player.clear_affected_skills()
            print("\n" + "="*15 + " Your Turn " + "="*15)
            player_is_stunned = self.player.process_turn_effects()
            if not self.player.is_alive():
                break

            player_action = None

            if player_is_stunned:
                pass
            else:
                print("Choose your action: (A)ttack, (D)efend, (P)arry, (C)ast, (F)lee, (S)tatus")
                action = input("> ").lower()
                player_action = action

                if action == 'a':
                    print(f"You attack the {target_monster.name}!")
                elif action == 'd':
                    print("You brace yourself for an attack, focusing on defense.")
                elif action == 'p':
                    print("You take a ready stance, preparing to parry the next blow.")
                    self.player.add_skill_xp("Attack", 2)
                elif action == 'c':
                    if not self.player.abilities:
                        print("You don't know any spells!")
                        continue
                    print("Spells:")
                    for i, ability in enumerate(self.player.abilities):
                        print(f"  {i+1}. {ability.name} (Cost: {ability.mana_cost} MP) - {ability.description}")
                    spell_choice = input("Cast which spell? (number) > ")
                    try:
                        spell_index = int(spell_choice) - 1
                        chosen_ability = self.player.abilities[spell_index]
                        if self.player.mana >= chosen_ability.mana_cost:
                            self.player.mana -= chosen_ability.mana_cost
                            print(f"You cast {chosen_ability.name}!")
                            if chosen_ability.effect:
                                self.player.add_skill_xp("Magic", 5)
                                if chosen_ability.effect['type'] == 'damage':
                                    target_monster.take_damage(chosen_ability.effect['amount'])
                                elif chosen_ability.effect['type'] == 'heal':
                                    self.player.heal(chosen_ability.effect['amount'])
                            if chosen_ability.status_effect:
                                target_monster.add_status_effect(chosen_ability.status_effect)
                        else:
                            print("Not enough mana!")
                    except (ValueError, IndexError):
                        print("Invalid spell choice.")
                elif action == 's':
                    self.player.print_combat_status(target_monster)
                    continue
                elif action == 'f':
                    level_difference = self.player.skills["Agility"].level - (target_monster.attack_power / 4)
                    flee_chance = 0.5 + (level_difference * 0.05)
                    flee_chance = max(0.1, min(flee_chance, 0.9))
                    print(f"(Your chance to flee is {int(flee_chance * 100)}%)")
                    if random.random() < flee_chance:
                        print("You successfully escape from the battle!")
                        break
                    else:
                        print("You failed to escape!")
                else:
                    print("Invalid action. You hesitate and do nothing.")

            if not target_monster.is_alive():
                break

            print("\n" + "="*14 + " Enemy Turn " + "="*14)
            monster_is_stunned = target_monster.process_turn_effects()
            if not target_monster.is_alive():
                break

            monster_action, final_weights = enemy_decision(target_monster.health, target_monster.max_health, player_action)
            print(f"({target_monster.name} considers its options: {final_weights})")

            if player_action == 'a':
                player_damage = int(self.player.attack_power * 1.1)
                if monster_action == 'defend':
                    damage_blocked = min(player_damage, target_monster.defense)
                    damage_dealt = player_damage - damage_blocked
                    print(f"{target_monster.name} defends, blocking {damage_blocked} damage!")
                elif monster_action == 'parry':
                    damage_blocked = int(player_damage * 0.5)
                    damage_dealt = player_damage - damage_blocked
                    print(f"{target_monster.name} parries, blocking {damage_blocked} damage!")
                else:
                    damage_dealt = max(1, player_damage - target_monster.defense)
                    print(f"Your attack hits!")
                
                if damage_dealt > 0:
                    target_monster.take_damage(damage_dealt)
                    self.player.add_skill_xp("Attack", damage_dealt)

            if not target_monster.is_alive():
                continue

            if not monster_is_stunned:
                can_use_ability = any(target_monster.mana >= ab.mana_cost for ab in target_monster.abilities)
                if can_use_ability and random.random() < 0.5:
                    affordable_abilities = [ab for ab in target_monster.abilities if target_monster.mana >= ab.mana_cost]
                    chosen_ability = random.choice(affordable_abilities)
                    target_monster.mana -= chosen_ability.mana_cost
                    print(f"The {target_monster.name} uses {chosen_ability.name}!")
                    if chosen_ability.effect:
                        if chosen_ability.effect['type'] == 'damage':
                            self.player.take_damage(chosen_ability.effect['amount'])
                        elif chosen_ability.effect['type'] == 'heal':
                            target_monster.heal(chosen_ability.effect['amount'])
                    if chosen_ability.status_effect:
                        self.player.add_status_effect(chosen_ability.status_effect)
                elif monster_action == 'attack':
                    enemy_damage = int(target_monster.attack_power * 0.9)
                    print(f"The {target_monster.name} attacks you for {enemy_damage} potential damage!")

                    if player_action == 'd':
                        damage_blocked = min(enemy_damage, self.player.defense)
                        damage_taken = enemy_damage - damage_blocked
                        self.player.health -= damage_taken
                        self.player.add_skill_xp("Defense", damage_blocked)
                        print(f"You defend, blocking {damage_blocked} damage and taking {damage_taken} damage.")
                    elif player_action == 'p':
                        block_percentage = 0.4 + (self.player.skills["Agility"].level * 0.01)
                        block_percentage = min(block_percentage, 0.8)
                        damage_blocked = int(enemy_damage * block_percentage)
                        damage_taken = enemy_damage - damage_blocked
                        self.player.health -= damage_taken
                        self.player.add_skill_xp("Defense", damage_blocked)
                        print(f"You parry, blocking {damage_blocked} damage and taking {damage_taken} damage.")
                        if random.random() < 0.25:
                            counter_damage = int(self.player.attack_power * 0.5)
                            print(f"You seize an opening and counter-attack for {counter_damage} damage!")
                            target_monster.take_damage(counter_damage)
                            self.player.add_skill_xp("Attack", counter_damage)
                    else:
                        damage_mitigated = min(enemy_damage, self.player.defense)
                        damage_taken = enemy_damage - damage_mitigated
                        self.player.health -= damage_taken
                        self.player.add_skill_xp("Defense", damage_mitigated)
                        print(f"Your armor mitigates {damage_mitigated} damage. You take {damage_taken} damage.")
                elif monster_action == 'defend':
                    print(f"{target_monster.name} takes a defensive stance, preparing for your next move.")
                elif monster_action == 'parry':
                    print(f"{target_monster.name} readies itself to parry an attack.")

            if not self.player.is_alive():
                print("\nYou have been defeated. Game Over.")
                sys.exit()
            
            self.player.print_status(affected_skills=self.player.skills_affected_this_turn)
            print(f"Enemy HP: {target_monster.health}/{target_monster.max_health}")
            print("-" * 25)

        if not target_monster.is_alive():
            event_manager.dispatch('on_kill', player=self.player, monster=target_monster)
            print(f"\nYou have defeated the {target_monster.name}!")
            
            quest = next((q for q in self.player.active_quests if q.name == "Ashes on the Road"), None)
            if quest and quest.check_completion(self.player):
                print(f"\nThe {target_monster.name} slumps to the ground, defeated but still breathing. You have a moment to act.")
                for i, choice in enumerate(quest.reward_choice):
                    print(f"  {i+1}. {choice['description']}")
                
                while True:
                    try:
                        choice_input = input("Choose your action (number): > ")
                        if not choice_input: continue
                        choice_index = int(choice_input) - 1
                        if 0 <= choice_index < len(quest.reward_choice):
                            chosen_option = quest.reward_choice[choice_index]
                            quest.complete(self.player, chosen_reward_option=chosen_option)
                            current_location.get("monsters", []).remove(target_monster)
                            return
                        else:
                            print("Invalid choice.")
                    except (ValueError, IndexError):
                        print("Please enter a number.")
                return

            xp_reward = target_monster.xp_yield
            self.player.add_skill_xp("Attack", xp_reward // 2)
            self.player.add_skill_xp("Defense", xp_reward // 2)
            
            dropped_loot = target_monster.drop_loot()
            if dropped_loot:
                current_location.get("items", []).extend(dropped_loot)
                print(f"The {target_monster.name} dropped:")
                for item in dropped_loot:
                    print(f"- A {item.name}")

            if target_monster.name == "Thalraxos":
                print("\n" + "="*20)
                print("With a final, earth-shattering groan, Thalraxos crumbles to dust.")
                print("The shadow over the mountain has been lifted. You are victorious!")
                print(f"Congratulations, {self.player.name}! You have saved Thalren Vale.")
                sys.exit()

    def save_game(self):
        """Saves the current game state to the default JSON file."""
        # Delegate to save_game_to for flexibility
        self.save_game_to(SAVE_FILENAME)

    def save_game_to(self, path):
        """Saves the current game state to the specified path using JSON utilities."""
        save_data = {
            "player": self.player,
            "world": self.world,
            "game_state": self.game_state,
            "current_dungeon": self.current_dungeon,
            "faction_events": self.faction_events,
            # Small meta block for compatibility and quick checks
            "player_meta": {
                "health": getattr(self.player, 'health', None),
                "mana": getattr(self.player, 'mana', None),
                "money": getattr(self.player, 'money', None),
                "inventory_names": [getattr(i, 'name', str(i)) for i in getattr(self.player, 'inventory', [])]
            }
        }
        try:
            from .json_utils import save_to_file
            save_to_file(save_data, path)
            print(f"\nGame saved successfully to {path}!")
        except Exception as e:
            print(f"\nError saving game to {path}: {e}")

    def load_game(self):
        """Loads the game state from the default save file."""
        return self.load_game_from_path(SAVE_FILENAME)

    def load_game_from_path(self, path):
        """Loads game state from the given path and performs post-load reconstruction."""
        if not os.path.exists(path):
            return False

        try:
            from .json_utils import load_from_file
            save_data = load_from_file(path)

            self.player = save_data["player"]
            # Backwards compatibility: ensure essential Player attributes exist
            if self.player is not None:
                if not hasattr(self.player, 'health'):
                    self.player.health = getattr(self.player, 'max_health', 100)
                if not hasattr(self.player, 'mana'):
                    self.player.mana = getattr(self.player, 'max_mana', 20)
                if not hasattr(self.player, 'money'):
                    self.player.money = 0
                if not hasattr(self.player, 'inventory'):
                    self.player.inventory = []
                if not hasattr(self.player, 'active_quests'):
                    self.player.active_quests = []
                if not hasattr(self.player, 'completed_quests'):
                    self.player.completed_quests = []

            self.world = save_data["world"]
            self.game_state = save_data.get("game_state", self.game_state)
            self.current_dungeon = save_data.get("current_dungeon", None)
            self.faction_events = save_data.get("faction_events", {
                "bandit_raid": {"is_active": False, "location_key": None, "duration": 0, "original_npcs": []}
            })

            # --- Post-load reconstruction (re-use existing logic) ---
            world_module = self.content['world_module']
            item_module = self.content['item_module']
            Quest = self.content['Quest']
            
            world_items = {i.name: i for i in world_module.__dict__.values() if isinstance(i, Item) and not isinstance(i, type)}
            item_items = {i.name: i for i in item_module.__dict__.values() if isinstance(i, Item) and not isinstance(i, type)}
            all_items = {**world_items, **item_items}
            all_quests = {q.name: q for q in world_module.__dict__.values() if isinstance(q, Quest) and not isinstance(q, type)}

            self.player.inventory = [all_items.get(item_name, Item(item_name, "Lost Item")) for item_name in self.player.inventory]
            self.player.active_quests = [all_quests.get(quest_name) for quest_name in self.player.active_quests if quest_name in all_quests]
            self.player.completed_quests = [all_quests.get(quest_name) for quest_name in self.player.completed_quests if quest_name in all_quests]
            
            if self.player.weapon:
                self.player.weapon = all_items.get(self.player.weapon)
            if self.player.armor:
                self.player.armor = all_items.get(self.player.armor)

            # If a small 'player_meta' blob was saved, use it to restore primitive fields
            player_meta = save_data.get('player_meta') if isinstance(save_data, dict) else None
            if player_meta:
                try:
                    if 'health' in player_meta and player_meta['health'] is not None:
                        self.player.health = player_meta['health']
                    if 'mana' in player_meta and player_meta['mana'] is not None:
                        self.player.mana = player_meta['mana']
                    if 'money' in player_meta and player_meta['money'] is not None:
                        self.player.money = player_meta['money']
                except Exception:
                    pass

            for row in self.world["grid"]:
                for loc_data in row:
                    if "items" in loc_data:
                        loc_data["items"] = [all_items.get(item_name) for item_name in loc_data["items"] if item_name in all_items]
                    if "npcs" in loc_data:
                        for npc in loc_data["npcs"]:
                            if hasattr(npc, 'quests'):
                                if isinstance(npc.quests, list) and npc.quests:
                                    npc.quests = [all_quests.get(q_name) for q_name in npc.quests if q_name in all_quests]
                            # Re-link procedural quest giver templates
                            if hasattr(npc, 'quest_generator'):
                                original_npc = None
                                for r in self.content['world_definition']['grid']:
                                    for loc in r:
                                        for npc_template in loc.get('npcs', []):
                                            if npc_template.name == npc.name:
                                                original_npc = npc_template
                                                break
                                if original_npc:
                                    npc.quest_generator = original_npc.quest_generator
                                    npc.templates = original_npc.templates
                                    npc.reputation_quests = original_npc.reputation_quests
                                    npc.schedule = original_npc.schedule
                                    if npc.quest_generator:
                                        npc.quest_generator.world = self.world # Update generator's world reference
            # Also process special locations
            for loc_data in self.world["special"].values():
                if "items" in loc_data:
                    loc_data["items"] = [all_items.get(item_name) for item_name in loc_data["items"] if item_name in all_items]
                if "npcs" in loc_data:
                    for npc in loc_data["npcs"]:
                        if hasattr(npc, 'quests'):
                            if isinstance(npc.quests, list) and npc.quests:
                                npc.quests = [all_quests.get(q_name) for q_name in npc.quests if q_name in all_quests]
                        if hasattr(npc, 'quest_generator'):
                            original_npc = None
                            for r in self.content['world_definition']['special'].values():
                                for npc_template in r.get('npcs', []):
                                    if npc_template.name == npc.name:
                                        original_npc = npc_template
                                        break
                            if original_npc:
                                npc.quest_generator = original_npc.quest_generator
                                npc.templates = original_npc.templates
                                npc.reputation_quests = original_npc.reputation_quests
                                npc.schedule = original_npc.schedule
                                if npc.quest_generator:
                                    npc.quest_generator.world = self.world # Update generator's world reference
            
            self.respawn_monsters()
            self.update_npc_availability()

            print("\nGame loaded successfully!")
            return True
        except Exception as e:
            print(f"\nError loading game: {e}")
            return False

    def parse_command(self, command):
        """Parses the player's command."""
        parts = command.lower().split()
        if not parts:
            print("Say something!")
            return

        current_location = self.get_current_location()
        if self.player.jail_time_remaining > 0 and current_location and current_location.get("name") == "Rivenshade Jail":
            allowed_verbs = ["wait", "look", "status", "stats", "inventory", "i", "help", "quit", "bribe", "lockpick", "talk"]
            verb = parts[0].lower()
            if verb not in allowed_verbs:
                print("You can't do that in jail. You must serve your time. (Type 'wait', 'bribe', or 'lockpick').")
                return

        verb = parts[0]

        if verb == "quit":
            print(f"Goodbye, {self.player.name}!")
            sys.exit()
        elif verb == "help":
            cmd.handle_help()
        elif verb == "look":
            target = self.get_target(parts)
            if target and target != "at":
                cmd.handle_look_at(self, target)
            else:
                self.print_location()
        elif verb in ["get", "take"]:
            item_name = " ".join(parts[1:])
            if not item_name: print("Take what?")
            else: cmd.handle_take_item(self, item_name)
        elif verb == "drop":
            item_name = " ".join(parts[1:])
            if not item_name: print("Drop what?")
            else: cmd.handle_drop_item(self, item_name)
        elif verb in ["go", "move"]:
            if len(parts) > 1: cmd.handle_movement(self, parts[1])
            else: print("Go where?")
        elif verb in ["north", "south", "east", "west"]:
            cmd.handle_movement(self, verb)
        elif verb in ["inventory", "i"]:
            cmd.handle_inventory(self)
        elif verb in ["status", "stats"]:
            self.player.print_status()
        elif verb == "attack":
            target_name = " ".join(parts[1:])
            if not target_name: print("Attack what?")
            else: self.handle_combat(target_name)
        elif verb == "equip":
            item_name = " ".join(parts[1:])
            if not item_name: print("Equip what?")
            else: cmd.handle_equip_item(self, item_name)
        elif verb == "unequip":
            slot = parts[1] if len(parts) > 1 else ""
            if not slot: print("Unequip what? ('weapon' or 'armor')")
            else: cmd.handle_unequip_item(self, slot)
        elif verb == "save":
            self.save_game()
        elif verb == "load":
            print("Loading the game will overwrite your current progress.")
            print("This feature is best used from the main menu.")
        elif verb == "talk":
            if len(parts) > 1 and parts[1] == "to":
                npc_name = " ".join(parts[2:])
                cmd.handle_talk_to(self, npc_name)
            else:
                print("Talk to whom?")
        elif verb == "insult":
            npc_name = " ".join(parts[1:])
            if not npc_name: print("Insult whom?")
            else: cmd.handle_insult(self, npc_name)
        elif verb == "accept":
            cmd.handle_accept_quest(self)
        elif verb == "decline":
            print("You decide not to take on the task for now.")
        elif verb in ["quests", "journal"]:
            cmd.handle_quests_log(self)
        elif verb == "sell":
            item_name = " ".join(parts[1:])
            if not item_name:
                print("Sell what?")
            else:
                current_location = self.get_current_location()
                shopkeeper = next((npc for npc in current_location.get("npcs", []) if isinstance(npc, Shopkeeper)), None)
                if shopkeeper:
                    shopkeeper.sell_item(self.player, item_name, self.game_state)
                else:
                    print("There is no one here to sell to.")
        elif verb == "factions":
            cmd.handle_factions(self)
        elif verb == "use":
            item_name = " ".join(parts[1:])
            if not item_name: print("Use what?")
            else: cmd.handle_use_item(self, item_name)
        elif verb == "bank":
            cmd.handle_bank_view(self)
        elif verb == "deposit":
            cmd.handle_deposit(self, parts[1:])
        elif verb == "withdraw":
            cmd.handle_withdraw(self, parts[1:])
        elif verb == "wait":
            cmd.handle_wait(self)
        elif verb == "craft":
            item_name = " ".join(parts[1:])
            if not item_name: print("Craft what? (e.g., 'craft goblin leather gloves')")
            else: cmd.handle_craft_item(self, item_name)
        elif verb == "pickpocket":
            npc_name = " ".join(parts[1:])
            if not npc_name: print("Pickpocket whom?")
            else: cmd.handle_pickpocket(self, npc_name)
        elif verb == "lockpick":
            cmd.handle_lockpick(self)
        elif verb == "bribe":
            cmd.handle_bribe(self)
        elif verb == "smelt":
            item_name = " ".join(parts[1:])
            if not item_name: print("Smelt what? (e.g., 'smelt copper bar')")
            else: cmd.handle_smelt_item(self, item_name)
        elif verb == "mine":
            node_name = " ".join(parts[1:])
            if not node_name: print("Mine what?")
            else: cmd.handle_gather_node(self, "mine", node_name)
        elif verb == "cook":
            item_name = " ".join(parts[1:])
            if not item_name: print("Cook what? (e.g., 'cook trout')")
            else: cmd.handle_cook_item(self, item_name)
        elif verb == "open":
            if " ".join(parts[1:]) == "chest": cmd.handle_open_chest(self)
            else: print("Open what?")
        elif verb == "disarm":
            if " ".join(parts[1:]) == "chest": cmd.handle_disarm_chest(self)
            else: print("Disarm what?")
        elif verb == "brew":
            item_name = " ".join(parts[1:])
            if not item_name: print("Brew what? (e.g., 'brew greater healing potion')")
            else: cmd.handle_brew_potion(self, item_name)
        elif verb == "chop":
            node_name = " ".join(parts[1:])
            if not node_name: print("Chop what?")
            else: cmd.handle_gather_node(self, "chop", node_name)
        elif verb == "fish":
            node_name = " ".join(parts[1:])
            if not node_name: print("Fish what? (e.g., 'fish spot')")
            else: cmd.handle_gather_node(self, "fish", node_name)
        elif verb == "bind":
            if " ".join(parts[1:]) == "altar":
                cmd.handle_cleanse_shrine(self)
                return
            words_to_bind_str = " ".join(parts[1:])
            words = [word.strip().title() for word in words_to_bind_str.split(',')]
            cmd.handle_bind_words(self, words)
        elif verb == "recipes":
            cmd.handle_recipes(self)
        elif verb == "rest":
            cmd.handle_rest(self)
        elif verb in ["map", "m"]:
            cmd.handle_map(self)
        elif verb == "enter":
            target = " ".join(parts[1:])
            if not target: print("Enter what?")
            else: cmd.handle_enter(self, target)
        elif verb == "cleanse":
            cmd.handle_cleanse_shrine(self)
        else:
            print("I don't understand that command.")

    def game_loop(self):
        """The main game loop."""
        self.print_location()
        while True:
            try:
                command = input("> ")
                self.parse_command(command)
            except (EOFError, KeyboardInterrupt):
                print(f"\nGoodbye, {self.player.name}!")
                sys.exit()

    def start(self):
        """Initializes and starts the game."""
        print("Welcome to Ashania!")
        if os.path.exists(SAVE_FILENAME):
            print("A saved game was found. (L)oad or (N)ew Game?")
            choice = ""
            while choice not in ['l', 'n']:
                choice = input("> ").lower()
            
            if choice == 'l':
                if self.load_game():
                    self.game_loop()
                    return

        print("\nStarting a new adventure...")
        print("What is your name, adventurer?")
        
        player_name = ""
        while not player_name:
            try:
                player_name = input("> ")
                if not player_name:
                    print("You must enter a name.")
            except (EOFError, KeyboardInterrupt):
                print("\nQuitting game.")
                sys.exit()
        
        from .faction import Faction
        self.respawn_monsters()
        self.update_npc_availability()

        self.player = Player(name=player_name, location=(12, 11))
        for key, faction_template in self.content['factions'].items():
            self.player.factions[key] = Faction(faction_template.name, faction_template.description)
        
        self.player.known_recipes.extend(self.content['default_recipes'])
        print(f"\nWelcome, {self.player.name}! Your journey begins now.")
        print("Commands: look, go, take, drop, craft, recipes, bind, brew, mine, chop, fish, cook, smelt, pickpocket, bribe, lockpick, map, enter, open, disarm, use, attack, inventory, status, quests, talk to, insult, bank, deposit, withdraw, wait, rest, equip, unequip, save, quit, help.")
        self.game_loop()