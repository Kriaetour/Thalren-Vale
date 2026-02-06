"""Test that new game in GUI mode properly displays initial game state."""

import pytest
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from Modules.gui import GameGUI
from Modules.engine import Game
from unittest.mock import Mock, patch, MagicMock
from io import StringIO


class TestNewGameGUIFeedback:
    """Test suite for new game GUI feedback and initial state display."""

    def test_new_game_displays_map(self):
        """Test that _on_new_game() calls print_location to display the map."""
        # Create a mock game with required methods
        mock_game = Mock(spec=Game)
        mock_game.respawn_monsters = Mock()
        mock_game.update_npc_availability = Mock()
        mock_game.print_location = Mock()
        mock_game.content = {}
        
        # Create GUI
        gui = GameGUI(game=mock_game)
        gui.append_console = Mock()
        gui.set_stats = Mock()
        gui.set_info = Mock()
        gui.set_quests = Mock()
        
        # Mock the QInputDialog to return a player name
        with patch('Modules.gui.QtWidgets.QInputDialog.getText') as mock_dialog:
            mock_dialog.return_value = ('TestHero', True)
            
            # Call the new game method
            gui._on_new_game()
        
        # Verify print_location was called to display the map
        assert mock_game.print_location.called, "print_location() should be called to display the map"
        print("✓ print_location() called")

    def test_new_game_shows_welcome_message(self):
        """Test that _on_new_game() shows a welcome message in the console."""
        mock_game = Mock(spec=Game)
        mock_game.respawn_monsters = Mock()
        mock_game.update_npc_availability = Mock()
        mock_game.print_location = Mock()
        mock_game.content = {}
        
        gui = GameGUI(game=mock_game)
        gui.append_console = Mock()
        gui.set_stats = Mock()
        gui.set_info = Mock()
        gui.set_quests = Mock()
        
        with patch('Modules.gui.QtWidgets.QInputDialog.getText') as mock_dialog:
            mock_dialog.return_value = ('TestHero', True)
            gui._on_new_game()
        
        # Verify welcome message was added to console
        console_calls = [call[0][0] for call in gui.append_console.call_args_list]
        assert any('Welcome' in str(msg) for msg in console_calls), "Welcome message should be displayed"
        assert any('TestHero' in str(msg) for msg in console_calls), "Player name should be in welcome message"
        print("✓ Welcome message displayed")

    def test_new_game_updates_player_stats(self):
        """Test that _on_new_game() updates and displays player stats."""
        mock_game = Mock(spec=Game)
        mock_game.respawn_monsters = Mock()
        mock_game.update_npc_availability = Mock()
        mock_game.print_location = Mock()
        mock_game.content = {}
        
        gui = GameGUI(game=mock_game)
        gui.append_console = Mock()
        gui.set_stats = Mock()
        gui.set_info = Mock()
        gui.set_quests = Mock()
        
        with patch('Modules.gui.QtWidgets.QInputDialog.getText') as mock_dialog:
            mock_dialog.return_value = ('TestHero', True)
            gui._on_new_game()
        
        # Verify stats were updated
        assert gui.set_stats.called, "set_stats() should be called with player stats"
        print("✓ Player stats displayed")

    def test_new_game_shows_initial_quest_state(self):
        """Test that _on_new_game() displays quests."""
        mock_game = Mock(spec=Game)
        mock_game.respawn_monsters = Mock()
        mock_game.update_npc_availability = Mock()
        mock_game.print_location = Mock()
        mock_game.content = {}
        
        gui = GameGUI(game=mock_game)
        gui.append_console = Mock()
        gui.set_stats = Mock()
        gui.set_info = Mock()
        gui.set_quests = Mock()
        
        with patch('Modules.gui.QtWidgets.QInputDialog.getText') as mock_dialog:
            mock_dialog.return_value = ('TestHero', True)
            gui._on_new_game()
        
        # Verify quests were set
        assert gui.set_quests.called, "set_quests() should be called"
        print("✓ Quest display initialized")

    def test_new_game_enables_action_buttons(self):
        """Test that action buttons are enabled after new game."""
        mock_game = Mock(spec=Game)
        mock_game.respawn_monsters = Mock()
        mock_game.update_npc_availability = Mock()
        mock_game.print_location = Mock()
        mock_game.content = {}
        
        gui = GameGUI(game=mock_game)
        gui.append_console = Mock()
        gui.set_stats = Mock()
        gui.set_info = Mock()
        gui.set_quests = Mock()
        
        with patch('Modules.gui.QtWidgets.QInputDialog.getText') as mock_dialog:
            mock_dialog.return_value = ('TestHero', True)
            gui._on_new_game()
        
        # Verify action buttons are enabled
        assert gui.btn_next_turn.isEnabled(), "Next turn button should be enabled"
        assert gui.btn_north.isEnabled(), "Movement buttons should be enabled"
        assert gui.btn_south.isEnabled(), "Movement buttons should be enabled"
        assert gui.btn_east.isEnabled(), "Movement buttons should be enabled"
        assert gui.btn_west.isEnabled(), "Movement buttons should be enabled"
        print("✓ Action buttons enabled")

    def test_cancelling_new_game(self):
        """Test that cancelling new game doesn't crash."""
        mock_game = Mock(spec=Game)
        gui = GameGUI(game=mock_game)
        gui.append_console = Mock()
        gui.set_stats = Mock()
        gui.set_info = Mock()
        gui.set_quests = Mock()
        
        with patch('Modules.gui.QtWidgets.QInputDialog.getText') as mock_dialog:
            mock_dialog.return_value = ('', False)  # User cancelled
            gui._on_new_game()
        
        # Verify cancel message
        console_calls = [call[0][0] for call in gui.append_console.call_args_list]
        assert any('cancelled' in str(msg).lower() for msg in console_calls), "Cancel message should be displayed"
        print("✓ Cancel handled gracefully")


if __name__ == '__main__':
    pytest.main([__file__, '-v', '--tb=short'])
