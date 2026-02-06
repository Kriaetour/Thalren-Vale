import types
import unittest
from Modules.monster import Goblin
from Modules.enemy_ai import process_enemy_movements

class FakeGame:
    def __init__(self, world, player_loc):
        self.world = world
        self.player = types.SimpleNamespace(location=player_loc)

class TestEnemyMovement(unittest.TestCase):
    def test_aggressive_monster_moves_toward_player(self):
        gob = Goblin()
        world = {
            'a': {'exits': {'east': 'b'}, 'monsters': [gob]},
            'b': {'exits': {'west': 'a'}, 'monsters': []}
        }
        game = FakeGame(world, 'b')
        process_enemy_movements(game)
        self.assertEqual(world['a'].get('monsters'), [])
        self.assertIn(gob, world['b'].get('monsters'))

if __name__ == '__main__':
    unittest.main()
