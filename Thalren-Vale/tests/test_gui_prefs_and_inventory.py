import os
import tempfile
import unittest

from Modules.player import Player
from Modules.item import Consumable, Weapon

# Use offscreen for CI
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

_HAS_PYQT = False
try:
    import PyQt6
    _HAS_PYQT = True
except Exception:
    try:
        import PyQt5
        _HAS_PYQT = True
    except Exception:
        _HAS_PYQT = False

if _HAS_PYQT:
    from Modules.gui import GameGUI, InventoryDialog
else:
    GameGUI = None
    InventoryDialog = None


@unittest.skipUnless(_HAS_PYQT, "PyQt not installed; skipping GUI prefs/inventory tests")
class TestGUIPrefsAndInventory(unittest.TestCase):
    def test_toolbar_visibility_persisted(self):
        tmpfile = tempfile.NamedTemporaryFile(delete=False, suffix='.ini')
        tmp_path = tmpfile.name
        tmpfile.close()
        try:
            g1 = GameGUI(settings_path=tmp_path)
            g1._controls_widget.setVisible(False)
            # force save
            g1._save_prefs()
            g1.close()

            g2 = GameGUI(settings_path=tmp_path)
            # load prefs should have been applied in constructor's flow in normal usage; call explicitly
            g2._load_prefs()
            self.assertFalse(g2._controls_widget.isVisible())
            g2.close()
        finally:
            try:
                os.unlink(tmp_path)
            except Exception:
                pass

    def test_inventory_details_and_context_menu(self):
        g = GameGUI()
        class FakeGame:
            def __init__(self):
                self.player = Player('Hero')
        game = FakeGame()
        g.attach_game(game)
        # populate inventory
        potion = Consumable('Potion', 'Restores health', value=5, effect='heal', amount=10)
        sword = Weapon('Sword', 'A blade', value=10, attack_bonus=2)
        game.player.inventory = [potion, sword]

        dlg = InventoryDialog(game, g)
        # Select and check details updated
        dlg.list.setCurrentRow(0)
        dlg._on_selection_change()
        self.assertIn('Potion', dlg.details_text.toPlainText())

        # Use the potion via context menu action call
        dlg.list.setCurrentRow(0)
        dlg._use_selected()
        self.assertTrue(game.player.health > 0)

        # Equip the sword
        dlg.list.setCurrentRow(0)
        dlg._equip_selected()
        self.assertIsNotNone(game.player.weapon)

        dlg.close()
        g.close()


if __name__ == '__main__':
    unittest.main()
