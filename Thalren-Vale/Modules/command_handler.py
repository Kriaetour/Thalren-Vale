import random
import sys

from .item import Item, Weapon, Armor, Consumable, Spellbook, RecipeScroll, Key
from .npc import QuestGiver, Shopkeeper, Banker, Guard, ProceduralQuestGiver
from .monster import Mimic
try:
    from .world import cooking_recipes, herblore_recipes, smelting_recipes, word_combinations
except Exception:
    # Import may fail in lightweight test environments; provide fallbacks
    cooking_recipes = {}
    herblore_recipes = {}
    smelting_recipes = {}
    word_combinations = {}

from .ui import print_bordered


def handle_movement(game, direction):
    """Handles player movement."""
    player = game.player
    current_location = game.get_current_location()
    if player.jail_time_remaining > 0 and current_location.get("name") == "Rivenshade Jail":
        print("The guard outside rattles the bars. 'Not so fast! You're not done serving your time.'")
        return

    if direction in current_location.get("exits", {}):
        destination = current_location["exits"][direction]

        if isinstance(destination, dict) and destination.get('locked'):
            key_id = destination.get('key_id')
            key_in_inventory = next((item for item in player.inventory if isinstance(item, Key) and item.unlocks_what == key_id), None)
            
            if key_in_inventory:
                print(f"You use the {key_in_inventory.name} to unlock the door.")
                player.inventory.remove(key_in_inventory)
                unlocked_destination = destination['destination']
                current_location["exits"][direction] = unlocked_destination
                destination = unlocked_destination
            else:
                print("The door is locked. It requires a specific key.")
                return

        player.location = destination
        game.advance_time()
        print(f"You go {direction}.")
        game.print_location()
        return

    if isinstance(player.location, tuple):
        row, col = player.location
        new_row, new_col = row, col

        if direction == "north": new_row -= 1
        elif direction == "south": new_row += 1
        elif direction == "east": new_col += 1
        elif direction == "west": new_col -= 1
        else:
            print(f"You can't go {direction}.")
            return

        if 0 <= new_row < len(game.world["grid"]) and 0 <= new_col < len(game.world["grid"][new_row]):
            player.location = (new_row, new_col)
            game.advance_time()
            print(f"You go {direction}.")
            game.print_location()
        else:
            print("You can't go that way.")
    else:
        print("You can only move to specific exits from here.")

def handle_take_item(game, item_name):
    """Handles the player taking an item."""
    player = game.player
    current_location = game.get_current_location()
    items_in_room = current_location.get("items", [])
    
    item_to_take = next((item for item in items_in_room if item_name.lower() in item.name.lower()), None)
    
    if item_to_take:
        player.inventory.append(item_to_take)
        items_in_room.remove(item_to_take)
        print(f"You take the {item_to_take.name}.")
        
        # Dispatch an event for picking up an item
        game.event_manager.dispatch('on_item_pickup', player=player, item=item_to_take)
    else:
        print(f"You don't see a {item_name} here.")

def handle_drop_item(game, item_name):
    """Handles the player dropping an item from their inventory."""
    player = game.player
    item_to_drop = next((item for item in player.inventory if item_name.lower() in item.name.lower()), None)

    if not item_to_drop:
        print(f"You don't have a '{item_name}' in your inventory.")
        return

    current_location = game.get_current_location()
    current_location.setdefault("items", []).append(item_to_drop)
    player.inventory.remove(item_to_drop)
    print(f"You drop the {item_to_drop.name} on the ground.")


def handle_attack(game, target_name):
    """Handles the player attacking a monster or NPC.
    
    For GUI mode, this performs a single attack action instead of entering
    the full interactive combat loop (which requires terminal input).
    """
    player = game.player
    current_location = game.get_current_location()
    
    # Look for monsters first
    monsters_in_room = current_location.get("monsters", [])
    target_monster = next((m for m in monsters_in_room if target_name.lower() in m.name.lower()), None)
    
    if not target_monster:
        print(f"There is no {target_name} here to attack.")
        return
    
    if not target_monster.is_alive():
        print(f"The {target_monster.name} is already defeated.")
        return
    
    # Perform a single attack action (for GUI mode)
    # This avoids the interactive combat loop which requires terminal input
    print(f"You attack the {target_monster.name}!")
    player.attack(target_monster)
    
    # If monster still alive, it attacks back
    if target_monster.is_alive():
        from .enemy_ai import enemy_decision
        action, _ = enemy_decision(target_monster.health, target_monster.max_health, 'a')
        if action == 'attack':
            print(f"The {target_monster.name} attacks you!")
            target_monster.attack(player)
        elif action == 'defend':
            print(f"The {target_monster.name} braces for an attack!")
        elif action == 'parry':
            print(f"The {target_monster.name} takes a ready stance!")
    else:
        print(f"You defeated the {target_monster.name}!")
    
    # Show current status
    print(f"Your HP: {player.health}/{player.max_health}")


def handle_debug(game, subcommand, *args):
    """In-game debug commands to inspect and exercise tools.

    Usage:
      debug path <from_key> <to_key>
      debug generate_dungeon <seed> [num_floors rooms_per_floor]
      debug profile viewport [count]
    """
    sub = (subcommand or '').lower()
    from .pathfinding import find_path_in_world
    if sub == 'path':
        if len(args) < 2:
            print('Usage: debug path <from_key> <to_key>')
            return
        a, b = args[0], args[1]
        try:
            world_def = game.world
            path = find_path_in_world(world_def, a, b, cache_key='debug')
            if path:
                print(' -> '.join(path))
            else:
                print('No path found.')
        except Exception as e:
            print('Error computing path:', e)
        return

    if sub == 'generate_dungeon':
        if len(args) < 1:
            print('Usage: debug generate_dungeon <seed> [num_floors rooms_per_floor]')
            return
        seed = int(args[0])
        num_floors = int(args[1]) if len(args) >= 2 else 3
        rooms_per_floor = int(args[2]) if len(args) >= 3 else 8
        dg = getattr(game, 'dungeon_generator', None)
        if dg is None:
            print('No dungeon generator found on game object.')
            return
        dg.precompute_template(num_floors=num_floors, rooms_per_floor=rooms_per_floor, seed=seed)
        print(f'Precomputed dungeon template (seed={seed})')
        return

    if sub == 'profile' and len(args) >= 1 and args[0] == 'viewport':
        count = int(args[1]) if len(args) > 1 else 200
        from Modules.viewport_generator import generate_viewport
        import time
        start = time.time()
        for _ in range(count):
            generate_viewport(['monster.txt', 'npc.txt', 'rock.txt', 'tree.txt'], seed=42)
        elapsed = time.time() - start
        print(f'Viewport: {elapsed:.4f}s for {count} runs ({elapsed/count:.6f}s per run)')
        return

    print('Unknown debug command.')
