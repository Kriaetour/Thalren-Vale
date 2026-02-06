import unittest
from Modules.dungeon_generator import DungeonGenerator

class DummyMonster:
    def __init__(self):
        pass

class TestDungeonTemplates(unittest.TestCase):
    def test_precompute_and_retrieve(self):
        mm = {'troll': lambda: None, 'giant_eagle': lambda: None, 'thalraxos': lambda: None}
        dg = DungeonGenerator(mm)
        # use a slightly larger room count to avoid rare connectivity edge cases
        dg.precompute_template(num_floors=2, rooms_per_floor=6, exit_location=(4,2), seed=12345)
        tpl = dg.get_cached_template(num_floors=2, rooms_per_floor=6, exit_location=(4,2), seed=12345)
        self.assertIsNotNone(tpl)
        tpl2 = dg.get_cached_template(num_floors=2, rooms_per_floor=4, exit_location=(4,2), seed=99999)
        self.assertIsNone(tpl2)

if __name__ == '__main__':
    unittest.main()
