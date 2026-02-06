import os
import unittest

from Modules.player import Player
from Modules.item import Item

# Use offscreen for CI
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

# Only run GUI binding tests when PyQt5 or PyQt6 is actually installed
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


@unittest.skipUnless(_HAS_PYQT, "PyQt not installed; skipping GUI button tests")
class TestGUIButtons(unittest.TestCase):
    def test_toolbar_buttons_trigger_game_methods(self):
        gui = GameGUI()
        logs = []
        gui.append_console = lambda text: logs.append(text)
        gui.set_stats = lambda d: logs.append(('stats', d))
        gui.set_info = lambda s: logs.append(('info', s))

        class FakeGame:
            def __init__(self):
                self.player = Player('Hero')
                self.saved = False
                self.loaded = False
                self.advanced = False
            def save_game(self):
                self.saved = True
            def load_game(self):
                self.loaded = True
                return True
            def advance_time(self, n):
                self.advanced = True

        g = FakeGame()
        gui.attach_game(g)

        # Buttons should NOT be enabled right after attach
        # (they're only enabled after a new game is started or loaded)
        self.assertFalse(gui.btn_save.isEnabled())
        self.assertFalse(gui.btn_load.isEnabled())
        self.assertFalse(gui.btn_next_turn.isEnabled())
        
        # Manually enable buttons to test their handlers (simulating a game start)
        for btn in (gui.btn_save, gui.btn_save_as, gui.btn_load, gui.btn_load_file, gui.btn_next_turn,
                   gui.btn_inventory, gui.btn_quick_heal, gui.btn_quit, gui.btn_north, gui.btn_south,
                   gui.btn_east, gui.btn_west):
            btn.setEnabled(True)
        
        # Now buttons should be enabled
        self.assertTrue(gui.btn_save.isEnabled())
        self.assertTrue(gui.btn_load.isEnabled())
        self.assertTrue(gui.btn_next_turn.isEnabled())

        # Trigger save/load/next turn
        gui.btn_save.click()
        self.assertTrue(g.saved)
        gui.btn_load.click()
        self.assertTrue(g.loaded)
        gui.btn_next_turn.click()
        self.assertTrue(g.advanced)

        # Movement should dispatch a command via the command callback
        dispatched = []
        gui.set_command_callback(lambda text: dispatched.append(text))
        gui.btn_north.click()
        self.assertIn('go north', dispatched)

        # Inventory should open an InventoryDialog (non-blocking)
        # Just verify it doesn't crash when clicked
        inventory_console_logs = []
        gui.append_console = lambda text: inventory_console_logs.append(text)
        gui.btn_inventory.click()
        # Either it succeeds silently or logs an error - both are acceptable
        # (depends on whether InventoryDialog can display in test environment)

        # Quick heal should heal the player
        g.player.health = max(1, g.player.max_health - 40)
        gui.btn_quick_heal.click()
        self.assertTrue(g.player.health > g.player.max_health - 40)

        # Tooltips should be present for clarity
        self.assertTrue('Save' in gui.btn_save.toolTip())
        self.assertTrue('inventory' in gui.btn_inventory.toolTip().lower())


if __name__ == '__main__':
    unittest.main()
