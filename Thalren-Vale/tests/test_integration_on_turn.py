import unittest
from types import SimpleNamespace

from Modules.npc import NPC
from Modules.monster import Goblin
from Modules import json_utils
from Modules.event_manager import event_manager
# Ensure enemy AI is imported so its on_turn listener is registered
from Modules import enemy_ai  # noqa: F401


class FakeGame:
    def __init__(self, world, player_location= None, turn_count=0):
        self.world = world
        self.player = SimpleNamespace(location=player_location)
        self.turn_count = turn_count

    def advance_time(self):
        self.turn_count += 1
        # Dispatch per-turn event passing the game instance
        event_manager.dispatch('on_turn', game=self)


class IntegrationOnTurnTests(unittest.TestCase):
    def test_advance_time_dispatches_on_turn_processors(self):
        # world: a <-> b <-> c
        world = {
            'a': {'exits': {'east': 'b'}, 'npcs': [], 'monsters': []},
            'b': {'exits': {'west': 'a', 'east': 'c'}, 'npcs': [], 'monsters': []},
            'c': {'exits': {'west': 'b'}, 'npcs': [], 'monsters': []}
        }

        # NPC scheduled to be at 'c' at turn 1
        npc = NPC('Martha', 'Villager')
        npc.schedule = [(1, 'c')]
        world['a']['npcs'].append(npc)

        # Monster set to chase player in room 'c'
        g = Goblin()
        g.aggressive = True
        world['a']['monsters'].append(g)

        game = FakeGame(world, player_location='c', turn_count=0)

        # Sanity: ensure both processors are registered
        listeners = event_manager.listeners.get('on_turn', [])
        listener_names = [getattr(l, '__name__', repr(l)) for l in listeners]
        self.assertIn('process_npc_schedules', listener_names)
        self.assertIn('process_enemy_movements', listener_names)

        # Advance time once: both NPC and monster should move from 'a' to 'b'
        game.advance_time()

        self.assertIn(npc, world['b']['npcs'])
        self.assertNotIn(npc, world['a']['npcs'])

        self.assertIn(g, world['b']['monsters'])
        self.assertNotIn(g, world['a']['monsters'])

    def test_npc_schedule_persistence_via_json(self):
        npc = NPC('Etta', 'Traveler')
        npc.schedule = [(12, 'market'), (20, 'inn')]
        world = {'a': {'npcs': [npc], 'exits': {}}}

        s = json_utils.dumps(world)
        restored = json_utils.loads(s)

        restored_npc = restored['a']['npcs'][0]
        self.assertIsInstance(restored_npc, NPC)
        self.assertEqual(restored_npc.schedule, [(12, 'market'), (20, 'inn')])


if __name__ == '__main__':
    unittest.main()
