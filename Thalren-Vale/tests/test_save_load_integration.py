import os
import tempfile
import unittest

from Modules.engine import Game
from Modules.world import world, factions, monster_mapping, dungeon_generator, default_recipes
from Modules import world as world_module
from Modules import item as item_module
from Modules.quest import Quest
from Modules.player import Player


class TestSaveLoadIntegration(unittest.TestCase):
    def test_save_and_load_roundtrip(self):
        # Create a temp file path
        fd, path = tempfile.mkstemp(suffix='.json')
        os.close(fd)
        try:
            content = {
                "world_definition": world,
                "factions": factions,
                "monster_mapping": monster_mapping,
                "dungeon_generator": dungeon_generator,
                "default_recipes": default_recipes,
                "world_module": world_module,
                "item_module": item_module,
                "Quest": Quest
            }
            game = Game(world, content)
            # Create a player and set some state
            game.player = Player('Tester')
            game.player.health = 30
            game.player.money = 123

            # Save to path
            game.save_game_to(path)
            self.assertTrue(os.path.exists(path))

            # Mutate state and ensure load restores
            game.player.health = 5
            game.player.money = 0
            ok = game.load_game_from_path(path)
            self.assertTrue(ok)
            self.assertEqual(game.player.money, 123)
            self.assertEqual(game.player.health, 30)
        finally:
            try:
                os.unlink(path)
            except Exception:
                pass


if __name__ == '__main__':
    unittest.main()
