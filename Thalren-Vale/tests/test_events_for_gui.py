import unittest

from Modules.quest import Quest
from Modules.player import Player
from Modules.event_manager import event_manager
from Modules.item import Item


class TestEventDispatchForGUI(unittest.TestCase):
    def test_quest_update_dispatches_event(self):
        q = Quest('Test', 'desc', {'type': 'kill', 'target': 'goblin', 'count': 2})
        called = {'count': 0}

        def listener(**kwargs):
            called['count'] += 1
            self.assertIn('quest', kwargs)
            self.assertIs(kwargs['quest'], q)

        event_manager.register_listener('on_quest_update', listener)
        q.update_progress('kill', 'goblin')
        self.assertEqual(called['count'], 1)

    def test_quest_complete_dispatches_and_rewards(self):
        p = Player('Hero')
        q = Quest('Fetch', 'desc', {'type': 'fetch', 'target': 'apple', 'count': 1}, reward={'gold': 10, 'item': Item('Apple', 'A juicy apple')})

        got_complete = {'called': False}
        got_item = {'called': False}
        got_stats = {'called': False}

        def complete_listener(**kwargs):
            got_complete['called'] = True
            self.assertIn('quest', kwargs)
            self.assertIn('player', kwargs)

        def item_listener(**kwargs):
            got_item['called'] = True
            self.assertIn('item', kwargs)
            self.assertIsInstance(kwargs['item'], Item)

        def stats_listener(**kwargs):
            got_stats['called'] = True
            self.assertIn('player', kwargs)

        event_manager.register_listener('on_quest_complete', complete_listener)
        event_manager.register_listener('on_item_pickup', item_listener)

        # Give player the required item first
        p.inventory.append(Item('Apple', 'A juicy apple'))
        q.complete(p)

        self.assertTrue(got_complete['called'])
        self.assertTrue(got_item['called'])
        # Some systems may dispatch player-stats events on reward; ensure player's gold was increased
        self.assertEqual(p.money, 35)

    def test_add_skill_xp_dispatches_stats_changed(self):
        p = Player('Hero')
        called = {'count': 0}

        def listener(**kwargs):
            called['count'] += 1
            self.assertIn('player', kwargs)
            self.assertIs(kwargs['player'], p)

        event_manager.register_listener('on_player_stats_changed', listener)
        p.add_skill_xp('Attack', 10)
        self.assertEqual(called['count'], 1)


if __name__ == '__main__':
    unittest.main()
