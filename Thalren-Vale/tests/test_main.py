import unittest
import os
import sys
# Ensure project root is on sys.path so tests can import the top-level Modules package
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
# Modules package is at project root now; import directly from Modules
from Modules.player import Player
from Modules.item import Item, Weapon, Armor, Consumable, Spellbook, RecipeScroll
from Modules.recipe import Recipe
from Modules.ability import Ability
from Modules.skill import Skill
from Modules.quest import Quest
from Modules.monster import Monster
from Modules.npc import NPC, Shopkeeper, Banker, Guard, QuestGiver


class TestPlayer(unittest.TestCase):
    def test_player_creation(self):
        """Tests if a player is created with the correct attributes."""
        player = Player(name="TestPlayer", location="town_square")
        self.assertEqual(player.name, "TestPlayer")
        self.assertEqual(player.location, "town_square")
        self.assertEqual(player.inventory, [])
        self.assertEqual(player.health, 100)
        self.assertEqual(player.base_attack, 10)
        self.assertEqual(player.defense, 5)
        self.assertEqual(player.money, 25)
        self.assertIsNone(player.weapon) # Should be None initially
        self.assertIsNone(player.armor)
        self.assertIsInstance(player.skills, dict)
        self.assertIn("Attack", player.skills)
        self.assertIn("Magic", player.skills)
        self.assertIn("Crafting", player.skills)
        self.assertIn("Wordbinding", player.skills)
        self.assertIn("Mining", player.skills)
        self.assertIn("Smelting", player.skills)
        self.assertIn("Smithing", player.skills)
        self.assertIn("Thieving", player.skills)
        self.assertIn("Woodcutting", player.skills)
        self.assertIn("Lockpicking", player.skills)
        self.assertIn("Fishing", player.skills)
        self.assertIn("Cooking", player.skills)
        self.assertIn("Herblore", player.skills)
        self.assertGreater(len(player.abilities), 0) # Player starts with at least one ability (Firebolt)
        self.assertEqual(player.jail_time_remaining, 0)
        self.assertEqual(player.max_words_to_bind, 2)

    def test_player_equip_weapon(self):
        """Tests equipping a weapon."""
        player = Player(name="TestPlayer")
        iron_sword = Weapon("Iron Sword", "A basic sword.", 10, 5)
        player.inventory.append(iron_sword)
        player.equip_item(iron_sword)
        self.assertEqual(player.weapon, iron_sword) # Check if weapon is equipped
        self.assertEqual(player.attack_power, player.base_attack + iron_sword.attack_bonus) # Check calculated attack power
        self.assertNotIn(iron_sword, player.inventory) # Equipped item should be removed from inventory

    def test_player_equip_armor(self):
        """Tests equipping armor."""
        player = Player(name="TestPlayer")
        leather_armor = Armor("Leather Armor", "Basic leather protection.", 10, 3)
        player.inventory.append(leather_armor)
        player.equip_item(leather_armor)
        self.assertEqual(player.armor, leather_armor) # Check if armor is equipped
        self.assertEqual(player.defense, player.base_defense + leather_armor.defense_bonus) # Check calculated defense
        self.assertNotIn(leather_armor, player.inventory) # Equipped item should be removed from inventory

    def test_player_unequip_weapon(self):
        """Tests unequipping a weapon."""
        player = Player(name="TestPlayer")
        iron_sword = Weapon("Iron Sword", "A basic sword.", 10, 5)
        player.inventory.append(iron_sword) # Add to inventory first
        player.equip_item(iron_sword) # Equip it
        
        player.unequip_item("weapon")
        self.assertIsNone(player.weapon) # Weapon slot should be empty
        self.assertEqual(player.attack_power, player.base_attack) # Attack power should revert to base
        self.assertIn(iron_sword, player.inventory) # Weapon should be back in inventory

    def test_player_unequip_armor(self):
        """Tests unequipping armor."""
        player = Player(name="TestPlayer")
        leather_armor = Armor("Leather Armor", "Basic leather protection.", 10, 3)
        player.inventory.append(leather_armor) # Add to inventory first
        player.equip_item(leather_armor) # Equip it

        player.unequip_item("armor")
        self.assertIsNone(player.armor) # Armor slot should be empty
        self.assertEqual(player.defense, player.base_defense) # Defense should revert to base
        self.assertIn(leather_armor, player.inventory) # Armor should be back in inventory

    def test_player_add_skill_xp(self):
        """Tests adding XP to a skill and leveling up."""
        player = Player(name="TestPlayer")
        initial_attack_level = player.skills["Attack"].level
        initial_attack_xp = player.skills["Attack"].xp
        initial_base_attack = player.base_attack

        # Add enough XP to level up Attack skill
        xp_to_level_up = player.skills["Attack"].xp_to_next_level - initial_attack_xp
        player.add_skill_xp("Attack", xp_to_level_up)

        self.assertEqual(player.skills["Attack"].level, initial_attack_level + 1) # Level should increase
        self.assertGreaterEqual(player.skills["Attack"].xp, 0) # XP should reset or carry over correctly
        self.assertEqual(player.base_attack, initial_base_attack + 1) # Base attack should increase by 1

        # Test adding XP to an unknown skill (should not raise error)
        player.add_skill_xp("NonExistentSkill", 100)
        # No assertion needed, just ensuring it doesn't crash

    def test_player_learn_recipe(self):
        """Tests learning a new recipe."""
        player = Player(name="TestPlayer")
        test_recipe = Recipe("Test Item", {"Ingredient": 1}, Item("Test Item", "A test item.", 1))
        
        player.learn_recipe(test_recipe)
        self.assertIn(test_recipe, player.known_recipes)

        # Test learning the same recipe again (should not add duplicate)
        initial_recipe_count = len(player.known_recipes)
        player.learn_recipe(test_recipe)
        self.assertEqual(len(player.known_recipes), initial_recipe_count)

    def test_player_learn_ability(self):
        """Tests learning a new ability."""
        player = Player(name="TestPlayer")
        # Player starts with Firebolt, so test a new one
        new_ability = Ability("Ice Shard", "Hurls a shard of ice.", mana_cost=10, effect={'type': 'damage', 'amount': 15})
        
        player.learn_ability(new_ability)
        self.assertIn(new_ability, player.abilities)

        # Test learning the same ability again (should not add duplicate)
        initial_ability_count = len(player.abilities)
        player.learn_ability(new_ability)
        self.assertEqual(len(player.abilities), initial_ability_count)

    def test_player_take_damage(self):
        """Tests player taking damage."""
        player = Player(name="TestPlayer", health=100, defense=5)
        initial_health = player.health
        damage_taken = player.take_damage(20) # 20 attack - 5 defense = 15 damage
        self.assertEqual(player.health, initial_health - 15)
        self.assertEqual(damage_taken, 15)

        # Test damage with bypass_defense
        player.health = 50
        damage_taken_bypass = player.take_damage(30, bypass_defense=True)
        self.assertEqual(player.health, 50 - 30)
        self.assertEqual(damage_taken_bypass, 30)

        # Test defeat
        player.health = 10
        player.take_damage(20, bypass_defense=True)
        self.assertEqual(player.health, -10)
        self.assertFalse(player.is_alive())

    def test_player_heal(self):
        """Tests player healing."""
        player = Player(name="TestPlayer", health=50, attack_power=10, defense=5)
        player.max_health = 100
        
        amount_healed = player.heal(30)
        self.assertEqual(player.health, 80)
        self.assertEqual(amount_healed, 30)

        # Test healing beyond max health
        amount_healed_over = player.heal(50)
        self.assertEqual(player.health, 100)
        self.assertEqual(amount_healed_over, 20) # Only 20 was actually healed

    def test_player_restore_mana(self):
        """Tests player restoring mana."""
        player = Player(name="TestPlayer")
        player.mana = 10
        player.max_mana = 50

        amount_restored = player.restore_mana(20)
        self.assertEqual(player.mana, 30)
        self.assertEqual(amount_restored, 20)

        # Test restoring beyond max mana
        amount_restored_over = player.restore_mana(30)
        self.assertEqual(player.mana, 50)
        self.assertEqual(amount_restored_over, 20) # Only 20 was actually restored

    def test_player_add_status_effect(self):
        """Tests adding a status effect to the player."""
        player = Player(name="TestPlayer")
        initial_defense = player.defense
        
        defense_buff = {'type': 'defense_buff', 'amount': 10, 'duration': 3}
        player.add_status_effect(defense_buff)
        
        self.assertEqual(len(player.status_effects), 1)
        self.assertEqual(player.defense, initial_defense + 10)

    def test_player_process_turn_effects(self):
        """Tests processing status effects at the start of a turn."""
        player = Player(name="TestPlayer", health=100)
        
        # Add a poison effect
        poison_effect = {'type': 'poison', 'damage': 5, 'duration': 2}
        player.add_status_effect(poison_effect)
        
        # Add a stun effect
        stun_effect = {'type': 'stun', 'duration': 1}
        player.add_status_effect(stun_effect)

        # Turn 1: Process effects
        is_stunned = player.process_turn_effects()
        self.assertTrue(is_stunned) # Should be stunned
        self.assertEqual(player.health, 95) # Took 5 damage from poison
        self.assertEqual(player.status_effects[0]['turns_left'], 1) # Poison duration reduced
        self.assertNotIn(stun_effect, player.status_effects) # Stun should be gone after 1 turn

        # Turn 2: Process effects (only poison left)
        is_stunned = player.process_turn_effects()
        self.assertFalse(is_stunned) # Not stunned
        self.assertEqual(player.health, 90) # Took another 5 damage from poison
        self.assertNotIn(poison_effect, player.status_effects) # Poison should be gone
        self.assertEqual(len(player.status_effects), 0) # No effects left















































































































































































































































































































































































































































































































































































































































































































































































































































































































































































































































































































































































































































































































































































































if __name__ == '__main__':
    unittest.main()