import os
import unittest

# Make Qt use offscreen platform when running tests in CI
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

# Detect whether PyQt6 or PyQt5 is available before importing GameGUI
_HAS_PYQT = False
try:
    import PyQt6 as _pyqt
    _HAS_PYQT = True
except Exception:
    try:
        import PyQt5 as _pyqt
        _HAS_PYQT = True
    except Exception:
        _HAS_PYQT = False

if _HAS_PYQT:
    from Modules.gui import GameGUI
else:
    GameGUI = None


@unittest.skipUnless(_HAS_PYQT, "PyQt not installed; skipping GUI smoke tests")
class GUISmokeTests(unittest.TestCase):
    def test_gamegui_instantiation_and_updates(self):
        # Import inside test to avoid importing PyQt in environments where it isn't available
        gui = GameGUI(command_callback=lambda c: None)
        # Basic updates should not raise
        gui.append_console('Hello')
        gui.set_stats({'HP': '10/20', 'MP': '5/5'})
        gui.set_quests(['Quest A'], ['Quest B'])
        gui.set_info('Inventory: none')
        # Simulate entering a command by calling the callback
        gui.command_callback('look')
        # Close the GUI cleanly
        gui.close()


if __name__ == '__main__':
    unittest.main()
