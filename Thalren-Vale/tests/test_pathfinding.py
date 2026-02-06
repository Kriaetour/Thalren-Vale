import unittest
from Modules.pathfinding import grid_graph, find_path, heuristic_manhattan, clear_cache


class TestPathfinding(unittest.TestCase):
    def test_simple_grid_path(self):
        g = grid_graph(5, 5)
        path = find_path(g, (0,0), (4,4), heuristic=heuristic_manhattan)
        self.assertTrue(path)
        self.assertEqual(path[0], (0,0))
        self.assertEqual(path[-1], (4,4))

    def test_blocked_cell(self):
        # Block the middle column except the bottom row so a path can go around
        def walkable(x, y):
            return not (x == 2 and 0 <= y <= 3)
        g = grid_graph(5, 5, walkable=walkable)
        path = find_path(g, (0,0), (4,4), heuristic=heuristic_manhattan)
        # Path must go around the partially blocked column
        self.assertTrue(path)
        for x,y in path:
            self.assertFalse((x == 2 and y <= 3))

    def test_cache_behavior(self):
        g = grid_graph(10, 10)
        clear_cache()
        p1 = find_path(g, (0,0), (9,9), heuristic=heuristic_manhattan, cache_key='grid10')
        self.assertTrue(p1)
        info = find_path.__module__
        # Ensure cache entry exists
        from Modules.pathfinding import cache_info
        self.assertGreater(cache_info()['entries'], 0)


if __name__ == '__main__':
    unittest.main()
