import unittest

from Modules.gui import dispatch_command_to_game


from Modules.event_manager import event_manager

class FakeGame:
    def __init__(self):
        # Minimal state for command handlers
        self.player = type('P', (), {'inventory': [], 'name': 'Tester', 'jail_time_remaining': 0})()
        self.world = {'room': {'exits': {'north': 'room2'}, 'items': []}, 'room2': {'exits': {'south': 'room'}}}
        self.player.location = 'room'
        self.event_manager = event_manager

    def advance_time(self):
        # noop for tests
        pass

    def print_location(self):
        # Lightweight stub used by handlers that show the current room
        loc = self.get_current_location()
        print(loc.get('description', ''))

    def get_current_location(self):
        return self.world.get(self.player.location, {})


class TestGUICommandDispatch(unittest.TestCase):
    def test_move_command_calls_handle_movement(self):
        g = FakeGame()
        called = dispatch_command_to_game(g, 'go north', console_callback=lambda s: None)
        self.assertTrue(called)
        self.assertEqual(g.player.location, 'room2')

    def test_take_and_drop_commands(self):
        g = FakeGame()
        # Prepare an item-like object in room
        class Item:
            def __init__(self, name):
                self.name = name
        apple = Item('Apple')
        g.world['room']['items'].append(apple)

        called = dispatch_command_to_game(g, 'take apple', console_callback=lambda s: None)
        self.assertTrue(called)
        self.assertIn(apple, g.player.inventory)

        called = dispatch_command_to_game(g, 'drop apple', console_callback=lambda s: None)
        self.assertTrue(called)
        self.assertNotIn(apple, g.player.inventory)
        self.assertIn(apple, g.world['room']['items'])

    def test_debug_command_routed(self):
        g = FakeGame()
        # Should return True even if debug subcommand is malformed; handler will handle it
        called = dispatch_command_to_game(g, 'debug path a b', console_callback=lambda s: None)
        self.assertTrue(called)

    def test_unknown_command_reports(self):
        messages = []
        g = FakeGame()
        called = dispatch_command_to_game(g, 'foobar 1 2', console_callback=lambda s: messages.append(s))
        self.assertFalse(called)
        self.assertTrue(any('Unknown' in m for m in messages))


if __name__ == '__main__':
    unittest.main()
