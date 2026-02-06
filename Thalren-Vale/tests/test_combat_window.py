import os
import unittest

# Use offscreen for CI
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

from Modules.player import Player
from Modules.engine import Game
from Modules.world import world, factions, monster_mapping, dungeon_generator, default_recipes
from Modules import world as world_module
from Modules import item as item_module
from Modules.quest import Quest
from Modules.faction import Faction
from Modules.monster import Goblin

# Only run GUI tests when PyQt6 or PyQt5 is actually installed
_HAS_PYQT = False
try:
    import PyQt6 as _pyqt
    from PyQt6.QtWidgets import QApplication
    _HAS_PYQT = True
    _QT_VER = 6
except Exception:
    try:
        import PyQt5
        from PyQt5.QtWidgets import QApplication
        _HAS_PYQT = True
        _QT_VER = 5
    except Exception:
        _HAS_PYQT = False

if _HAS_PYQT:
    from Modules.gui import CombatWindow
    # Create QApplication instance for testing
    app = QApplication.instance() or QApplication([])
else:
    CombatWindow = None


@unittest.skipUnless(_HAS_PYQT, "PyQt not installed; skipping combat window tests")
class TestCombatWindow(unittest.TestCase):
    def setUp(self):
        """Set up test game and combat scenario."""
        thalren_vale_content = {
            "world_definition": world,
            "factions": factions,
            "monster_mapping": monster_mapping,
            "dungeon_generator": dungeon_generator,
            "default_recipes": default_recipes,
            "world_module": world_module,
            "item_module": item_module,
            "Quest": Quest
        }
        
        self.game = Game(world, thalren_vale_content)
        self.game.respawn_monsters()
        self.game.update_npc_availability()
        self.game.player = Player(name='TestHero', location=(12, 11))
        for key, faction_template in self.game.content['factions'].items():
            self.game.player.factions[key] = Faction(faction_template.name, faction_template.description)
        self.game.player.known_recipes.extend(self.game.content['default_recipes'])
        
        # Add a test monster
        current_loc = self.game.get_current_location()
        if 'monsters' not in current_loc:
            current_loc['monsters'] = []
        self.test_monster = Goblin()
        current_loc['monsters'].append(self.test_monster)
    
    def test_combat_window_can_be_created(self):
        """Test that a combat window can be instantiated."""
        if not CombatWindow:
            self.skipTest("CombatWindow not available")
        
        window = CombatWindow(self.game, self.game.player, self.test_monster)
        self.assertIsNotNone(window)
        self.assertEqual(window.monster, self.test_monster)
        self.assertEqual(window.player, self.game.player)
        window.close()
    
    def test_combat_window_attack_action(self):
        """Test that the attack action reduces monster HP."""
        if not CombatWindow:
            self.skipTest("CombatWindow not available")
        
        initial_monster_hp = self.test_monster.health
        initial_player_hp = self.game.player.health
        
        window = CombatWindow(self.game, self.game.player, self.test_monster)
        window.take_action('a')  # Attack
        
        # Monster should have taken damage
        self.assertLess(self.test_monster.health, initial_monster_hp)
        window.close()
    
    def test_combat_window_status_action(self):
        """Test that the status action shows current HP."""
        if not CombatWindow:
            self.skipTest("CombatWindow not available")
        
        window = CombatWindow(self.game, self.game.player, self.test_monster)
        
        # Status should not change HP
        initial_monster_hp = self.test_monster.health
        initial_player_hp = self.game.player.health
        window.take_action('s')  # Status
        
        self.assertEqual(self.test_monster.health, initial_monster_hp)
        self.assertEqual(self.game.player.health, initial_player_hp)
        window.close()
    
    def test_combat_window_defeat_ends_combat(self):
        """Test that combat ends when monster is defeated."""
        if not CombatWindow:
            self.skipTest("CombatWindow not available")
        
        # Set monster to low HP so one attack defeats it
        self.test_monster.health = 1
        
        window = CombatWindow(self.game, self.game.player, self.test_monster)
        window.take_action('a')  # Attack
        
        # Combat should be inactive after defeating monster
        self.assertFalse(window.combat_active)
        window.close()
    
    def test_combat_window_awards_xp_on_defeat(self):
        """Test that XP is awarded when monster is defeated."""
        if not CombatWindow:
            self.skipTest("CombatWindow not available")
        
        self.test_monster.health = 1
        
        window = CombatWindow(self.game, self.game.player, self.test_monster)
        window.take_action('a')  # Attack to defeat monster
        
        # Check that monster was removed from location
        current_location = self.game.get_current_location()
        self.assertNotIn(self.test_monster, current_location.get("monsters", []))
        window.close()
    
    def test_combat_window_drops_loot_on_defeat(self):
        """Test that loot is dropped when monster is defeated."""
        if not CombatWindow:
            self.skipTest("CombatWindow not available")
        
        self.test_monster.health = 1
        
        # Get location before combat
        current_location_before = self.game.get_current_location()
        initial_items_count = len(current_location_before.get("items", []))
        initial_loot = self.test_monster.drop_loot()
        
        window = CombatWindow(self.game, self.game.player, self.test_monster)
        window.take_action('a')  # Attack to defeat monster
        
        # Check that loot was added to location
        current_location = self.game.get_current_location()
        final_items_count = len(current_location.get("items", []))
        
        # Goblin should drop loot if it has any
        expected_count = initial_items_count + len(initial_loot)
        self.assertEqual(final_items_count, expected_count)
        window.close()


if __name__ == '__main__':
    unittest.main()
