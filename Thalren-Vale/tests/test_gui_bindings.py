import os
import unittest

# Use offscreen for CI
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

# Only run GUI binding tests when PyQt5 or PyQt6 is actually installed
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

from Modules.event_manager import event_manager
from Modules.player import Player
from Modules.quest import Quest
from Modules.item import Item


@unittest.skipUnless(_HAS_PYQT, "PyQt not installed; skipping GUI binding tests")
class TestGUIBindings(unittest.TestCase):
    def test_attach_game_registers_listeners_and_updates(self):
        gui = GameGUI()
        logs = []
        stats_calls = []

        # Monkeypatch GUI methods to capture calls
        gui.append_console = lambda text: logs.append(('console', text))
        gui.set_stats = lambda d: stats_calls.append(d)
        gui.set_quests = lambda ongoing=None, completed=None: logs.append(('quests', list(ongoing), list(completed)))

        # Create fake game
        class FakeGame:
            def __init__(self):
                self.player = Player('Hero')
        g = FakeGame()

        # Attach and dispatch events
        gui.attach_game(g)

        # Simulate item pickup
        apple = Item('Apple', 'A juicy apple')
        event_manager.dispatch('on_item_pickup', player=g.player, item=apple)
        self.assertTrue(any('picked up' in t[1] for t in logs if t[0] == 'console'))

        # Simulate player stats change
        event_manager.dispatch('on_player_stats_changed', player=g.player)
        self.assertTrue(len(stats_calls) > 0)

        # Simulate quest update/complete
        q = Quest('Q', 'd', {'type': 'discover', 'target': 'place'})
        g.player.active_quests.append(q)
        event_manager.dispatch('on_quest_update', quest=q)
        self.assertTrue(any(t[0] == 'quests' for t in logs))

        event_manager.dispatch('on_quest_complete', quest=q, player=g.player)
        # Quest complete should append console line
        self.assertTrue(any('Quest completed' in t[1] for t in logs if t[0] == 'console'))


if __name__ == '__main__':
    unittest.main()
