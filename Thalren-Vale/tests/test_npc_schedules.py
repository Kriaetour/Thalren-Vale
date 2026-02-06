import unittest

from Modules.npc import NPC, process_npc_schedules


class FakeGame:
    def __init__(self, world=None, turn_count=0):
        self.world = world or {}
        self.turn_count = turn_count


class TestNPCSchedules(unittest.TestCase):
    def setUp(self):
        # Create a simple three-room linear world: a <-> b <-> c
        self.world = {
            'a': {'exits': {'east': 'b'}, 'npcs': []},
            'b': {'exits': {'west': 'a', 'east': 'c'}, 'npcs': []},
            'c': {'exits': {'west': 'b'}, 'npcs': []}
        }
        self.npc = NPC('Bob', 'A friendly villager')
        self.npc.schedule = [(5, 'c')]
        # Place NPC in room 'a'
        self.world['a']['npcs'].append(self.npc)

    def test_npc_moves_on_scheduled_turn(self):
        game = FakeGame(world=self.world, turn_count=4)
        # Before scheduled turn: no movement
        process_npc_schedules(game)
        self.assertIn(self.npc, self.world['a']['npcs'])

        # On scheduled turn: moves one step towards 'c' (to 'b')
        game.turn_count = 5
        process_npc_schedules(game)
        self.assertIn(self.npc, self.world['b']['npcs'])
        self.assertNotIn(self.npc, self.world['a']['npcs'])

        # Next turn: continues moving one more step to 'c'
        game.turn_count = 6
        process_npc_schedules(game)
        self.assertIn(self.npc, self.world['c']['npcs'])
        self.assertNotIn(self.npc, self.world['b']['npcs'])

    def test_npc_does_not_move_if_already_at_destination(self):
        # NPC already at destination
        self.world['c']['npcs'].append(self.npc)
        game = FakeGame(world=self.world, turn_count=5)
        process_npc_schedules(game)
        # Since NPC already at c, it should not be moved elsewhere
        self.assertIn(self.npc, self.world['c']['npcs'])


if __name__ == '__main__':
    unittest.main()
