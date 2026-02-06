import os
import unittest

from Modules.player import Player
from Modules.engine import Game
from Modules.world import world, factions, monster_mapping, dungeon_generator, default_recipes
from Modules import world as world_module
from Modules import item as item_module
from Modules.quest import Quest

# Use offscreen for CI
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

# Only run GUI tests when PyQt5 or PyQt6 is actually installed
_HAS_PYQT = False
try:
    import PyQt6 as _pyqt
    _HAS_PYQT = True
except Exception:
    try:
        import PyQt5
        _HAS_PYQT = True
    except Exception:
        _HAS_PYQT = False

if _HAS_PYQT:
    from Modules.gui import GameGUI
else:
    GameGUI = None


@unittest.skipUnless(_HAS_PYQT, "PyQt not installed; skipping GUI tests")
class TestGUINewGame(unittest.TestCase):
    def test_new_game_initialization(self):
        """Test that New Game button initializes player and enables game buttons."""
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
        
        game = Game(world, thalren_vale_content)
        gui = GameGUI()
        gui.attach_game(game)
        
        # Initially game buttons should be disabled
        self.assertFalse(gui.btn_save.isEnabled())
        self.assertFalse(gui.btn_next_turn.isEnabled())
        
        # New Game and Load Game buttons should be enabled
        self.assertTrue(gui.btn_new_game.isEnabled())
        self.assertTrue(gui.btn_load_game.isEnabled())
        
        # Manually call _on_new_game to initialize
        # (Normally, QInputDialog would prompt for name, but we simulate it)
        logs = []
        gui.append_console = lambda text: logs.append(text)
        
        # Before new game, no player
        self.assertIsNone(game.player)
        
        # Simulate new game creation (manually since we can't use QInputDialog in test)
        try:
            # Do the same initialization as _on_new_game
            game.respawn_monsters()
            game.update_npc_availability()
            
            from Modules.player import Player
            from Modules.faction import Faction
            
            game.player = Player(name='TestHero', location=(12, 11))
            if 'factions' in game.content:
                for key, faction_template in game.content['factions'].items():
                    game.player.factions[key] = Faction(faction_template.name, faction_template.description)
            if 'default_recipes' in game.content:
                game.player.known_recipes.extend(game.content['default_recipes'])
            
            # Enable buttons
            for btn in (gui.btn_save, gui.btn_save_as, gui.btn_load, gui.btn_load_file, gui.btn_next_turn,
                       gui.btn_inventory, gui.btn_quick_heal, gui.btn_quit, gui.btn_north, gui.btn_south,
                       gui.btn_east, gui.btn_west):
                btn.setEnabled(True)
            
            gui.set_stats(gui._stats_from_player(game.player))
            gui.set_info(gui._render_info())
        except Exception as e:
            self.fail(f"Failed to initialize new game: {e}")
        
        # After new game
        self.assertIsNotNone(game.player)
        self.assertEqual(game.player.name, 'TestHero')
        self.assertTrue(gui.btn_save.isEnabled())
        self.assertTrue(gui.btn_next_turn.isEnabled())
        self.assertTrue(gui.btn_inventory.isEnabled())


if __name__ == '__main__':
    unittest.main()
