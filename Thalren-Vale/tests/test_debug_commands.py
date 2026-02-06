import io
import contextlib
import unittest

from Modules.command_handler import handle_debug
from Modules.dungeon_generator import DungeonGenerator
from Modules import monster as monster_module


class FakeGame:
    def __init__(self, world=None, dungeon_generator=None):
        self.world = world or {}
        self.dungeon_generator = dungeon_generator


class DebugCommandTests(unittest.TestCase):
    def test_debug_path_finds_route(self):
        world = {
            'a': {'exits': {'east': 'b'}},
            'b': {'exits': {'west': 'a', 'east': 'c'}},
            'c': {'exits': {'west': 'b'}}
        }
        game = FakeGame(world=world)

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            handle_debug(game, 'path', 'a', 'c')
        output = buf.getvalue().strip()
        self.assertIn('a -> b -> c', output)

    def test_debug_generate_dungeon_precomputes(self):
        monster_map = {
            'troll': monster_module.Troll,
            'giant_eagle': monster_module.GiantEagle,
            'thalraxos': monster_module.Thalraxos,
        }
        dg = DungeonGenerator(monster_map)
        game = FakeGame(dungeon_generator=dg)

        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            handle_debug(game, 'generate_dungeon', '12345', '2', '5')
        output = buf.getvalue()
        self.assertIn('Precomputed dungeon template (seed=12345)', output)

        tmpl = dg.get_cached_template(num_floors=2, rooms_per_floor=5, seed=12345)
        self.assertIsNotNone(tmpl)


if __name__ == '__main__':
    unittest.main()
