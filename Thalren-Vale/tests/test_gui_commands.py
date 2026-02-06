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
    from Modules.gui import GameGUI, dispatch_command_to_game
else:
    GameGUI = None


@unittest.skipUnless(_HAS_PYQT, "PyQt not installed; skipping GUI tests")
class TestGUICommandExecution(unittest.TestCase):
    def test_movement_commands_work(self):
        """Test that movement commands actually move the player."""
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
        
        # Initialize a new game
        from Modules.faction import Faction
        
        game.respawn_monsters()
        game.update_npc_availability()
        game.player = Player(name='TestHero', location=(12, 11))
        for key, faction_template in game.content['factions'].items():
            game.player.factions[key] = Faction(faction_template.name, faction_template.description)
        game.player.known_recipes.extend(game.content['default_recipes'])
        
        # Get starting location
        start_location = game.get_current_location()
        self.assertIsNotNone(start_location)
        
        # Record output
        console_output = []
        
        def capture_output(text):
            console_output.append(text)
        
        # Test movement
        initial_location = game.player.location
        
        # Try moving north
        if 'north' in start_location.get('exits', {}):
            dispatch_command_to_game(game, 'go north', console_output=capture_output)
            # Check that player moved
            new_location = game.player.location
            self.assertNotEqual(initial_location, new_location, "Player should move after 'go north' command")
            self.assertTrue(any('You go north' in str(msg) for msg in console_output), 
                          "Should output movement message")
    
    def test_look_command_works(self):
        """Test that look command displays location."""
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
        
        # Initialize a new game
        from Modules.faction import Faction
        
        game.respawn_monsters()
        game.update_npc_availability()
        game.player = Player(name='TestHero', location=(12, 11))
        for key, faction_template in game.content['factions'].items():
            game.player.factions[key] = Faction(faction_template.name, faction_template.description)
        
        # Record output
        console_output = []
        
        def capture_output(text):
            console_output.append(text)
        
        # Test look command
        dispatch_command_to_game(game, 'look', console_callback=capture_output)
        
        # Should have some output
        self.assertTrue(len(console_output) > 0, "Look command should produce output")


if __name__ == '__main__':
    unittest.main()
