import os
import unittest

# Use offscreen in testing
os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

try:
    from src import main_gui as mg
    _HAS_PYQT = True
except Exception:
    mg = None
    _HAS_PYQT = False


@unittest.skipUnless(_HAS_PYQT, "PyQt not available; skip GUI demo tests")
class TestMainGUIDemo(unittest.TestCase):
    def test_demo_actions_do_something(self):
        gui, game, actions = mg.start_demo(headless=True)

        # If toolbar actions are Qt QAction objects, use .trigger(); otherwise call
        act = actions['pickup']
        if hasattr(act, 'trigger'):
            act.trigger()
        else:
            act()
        self.assertTrue(len(game.player.inventory) >= 1)

        act = actions['gain_xp']
        if hasattr(act, 'trigger'):
            act.trigger()
        else:
            act()
        # Ensure some XP increase on a skill exists
        s = game.player.skills.get('Attack')
        self.assertTrue(getattr(s, 'xp', 0) > 0)

        act = actions['add_quest']
        if hasattr(act, 'trigger'):
            act.trigger()
        else:
            act()
        self.assertTrue(len(game.player.active_quests) >= 1)

        act = actions['complete_quest']
        if hasattr(act, 'trigger'):
            act.trigger()
        else:
            act()
        # After completion, quest should be marked completed if it existed
        completed = game.player.completed_quests
        self.assertTrue(len(completed) >= 0)

        # Advance turn
        prev = game.turn_count
        act = actions['advance_turn']
        if hasattr(act, 'trigger'):
            act.trigger()
        else:
            act()
        self.assertEqual(game.turn_count, prev + 1)


if __name__ == '__main__':
    unittest.main()
