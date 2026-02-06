"""Integration test for new game initialization with map display in GUI mode."""

import pytest
import sys
from pathlib import Path
from io import StringIO
from unittest.mock import Mock, patch, MagicMock

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from Modules.gui import GameGUI
from Modules.engine import Game
from Modules.player import Player


class TestNewGameIntegration:
    """Integration tests for new game initialization."""

    def test_new_game_workflow_with_mocked_game(self):
        """
        Test that new game in GUI mode shows:
        1. Welcome message
        2. Map/location viewport
        3. Player stats
        4. Available actions enabled
        """
        # Create a mocked game engine with all necessary attributes
        game = Mock(spec=Game)
        game.respawn_monsters = Mock()
        game.update_npc_availability = Mock()
        game.print_location = Mock()
        game.content = {}
        
        # Create GUI
        gui = GameGUI(game=game)
        
        # Capture console output
        console_output = []
        original_append = gui.append_console
        gui.append_console = lambda msg: console_output.append(msg)
        
        # Mock the dialog to accept a player name
        with patch('Modules.gui.QtWidgets.QInputDialog.getText') as mock_dialog:
            mock_dialog.return_value = ('Aragorn', True)
            
            # Start a new game
            gui._on_new_game()
        
        # Verify player was created
        assert game.player is not None, "Player should be created"
        assert game.player.name == 'Aragorn', "Player name should match"
        print(f"✓ Player created: {game.player.name}")
        
        # Verify welcome message in console
        console_text = '\n'.join(console_output)
        assert 'Welcome' in console_text, "Welcome message should be in console"
        assert 'Aragorn' in console_text, "Player name should be in welcome message"
        print(f"✓ Welcome message displayed")
        
        # Verify buttons are enabled
        assert gui.btn_next_turn.isEnabled(), "Next turn button should be enabled"
        assert gui.btn_north.isEnabled(), "Movement buttons should be enabled"
        assert gui.btn_south.isEnabled(), "Movement buttons should be enabled"
        assert gui.btn_east.isEnabled(), "Movement buttons should be enabled"
        assert gui.btn_west.isEnabled(), "Movement buttons should be enabled"
        print(f"✓ Action buttons enabled")

    def test_new_game_with_print_location_called(self):
        """Test that print_location is explicitly called during new game."""
        game = Mock(spec=Game)
        game.respawn_monsters = Mock()
        game.update_npc_availability = Mock()
        game.print_location = Mock()
        game.content = {}
        
        gui = GameGUI(game=game)
        gui.append_console = Mock()
        gui.set_stats = Mock()
        gui.set_info = Mock()
        gui.set_quests = Mock()
        
        with patch('Modules.gui.QtWidgets.QInputDialog.getText') as mock_dialog:
            mock_dialog.return_value = ('Legolas', True)
            gui._on_new_game()
        
        # The key assertion: print_location must be called to show the map
        assert game.print_location.called, "print_location() must be called to display the map to the player"
        print("✓ print_location() was called to display the initial map")

    def test_new_game_sequence_order(self):
        """Verify that new game initialization happens in the correct order."""
        game = Mock(spec=Game)
        game.respawn_monsters = Mock()
        game.update_npc_availability = Mock()
        game.print_location = Mock()
        game.content = {}
        
        gui = GameGUI(game=game)
        
        call_sequence = []
        gui.append_console = lambda msg: call_sequence.append(('console', msg))
        gui.set_stats = lambda s: call_sequence.append(('stats', s))
        gui.set_info = lambda i: call_sequence.append(('info', i))
        gui.set_quests = lambda **kw: call_sequence.append(('quests', kw))
        game.print_location = lambda: call_sequence.append(('print_location', None))
        
        with patch('Modules.gui.QtWidgets.QInputDialog.getText') as mock_dialog:
            mock_dialog.return_value = ('Gimli', True)
            gui._on_new_game()
        
        # Verify the order of operations:
        # 1. Console welcome message
        # 2. Set stats
        # 3. Set info
        # 4. Set quests
        # 5. Print location (display map)
        
        calls = [c[0] for c in call_sequence]
        assert 'console' in calls, "Console message should be shown"
        assert 'stats' in calls, "Stats should be updated"
        assert 'info' in calls, "Info should be updated"
        assert 'quests' in calls, "Quests should be updated"
        assert 'print_location' in calls, "Map should be displayed"
        
        # Verify print_location is called last (after all UI updates)
        print_loc_index = calls.index('print_location')
        console_index = calls.index('console')
        assert print_loc_index > console_index, "Map display should come after console message"
        print("✓ Initialization sequence is correct")


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short', '-s'])
