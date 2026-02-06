import unittest
from Modules.pathfinding import build_graph_from_world, find_path_in_world

class TestWorldPathfinding(unittest.TestCase):
    def test_simple_room_graph(self):
        world = {
            'a': {'exits': {'east': 'b'}},
            'b': {'exits': {'west': 'a', 'east': 'c'}},
            'c': {'exits': {'west': 'b'}}
        }
        graph = build_graph_from_world(world)
        self.assertIn('a', graph)
        self.assertIn('b', graph['a'])
        path = find_path_in_world(world, 'a', 'c')
        self.assertEqual(path, ['a', 'b', 'c'])

    def test_locked_door_destination(self):
        world = {
            'a': {'exits': {'east': {'locked': True, 'destination': 'b'}}},
            'b': {'exits': {'west': 'a'}}
        }
        path = find_path_in_world(world, 'a', 'b')
        self.assertEqual(path, ['a', 'b'])

if __name__ == '__main__':
    unittest.main()
