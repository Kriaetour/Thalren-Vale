#!/usr/bin/env python3
"""Test that the GUI launches correctly without CLI interference."""
import os
import sys
import pathlib

# Add repo root to path
root = pathlib.Path(__file__).resolve().parent.parent
if str(root) not in sys.path:
    sys.path.insert(0, str(root))

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

from Modules.gui import GameGUI
from Modules.engine import Game
from Modules.quest_hooks import register_quest_listeners
from Modules.world import (
    world, factions, monster_mapping, dungeon_generator, default_recipes
)
from Modules import world as world_module
from Modules import item as item_module
from Modules.quest import Quest

# Create game content dictionary
thalren_vale_content = {
    "world_definition": world,
    "factions": factions,
    "monster_mapping": monster_mapping,
    "dungeon_generator": dungeon_generator,
    "default_recipes": default_recipes,
    "world_module": world_module,
    "item_module": item_module,
    "Quest": Quest
}

# Initialize game engine
game_engine = Game(world, thalren_vale_content)
register_quest_listeners()

# Create GUI
gui = GameGUI()
gui.attach_game(game_engine)

print("GUI creation successful!")
print(f"New Game button enabled: {gui.btn_new_game.isEnabled()}")
print(f"Load Game button enabled: {gui.btn_load_game.isEnabled()}")
print(f"Save button enabled (should be False): {gui.btn_save.isEnabled()}")

# Test that clicking New Game would work
print("\nTesting new game initialization...")
if game_engine.player is None:
    print("[PASS] No player before new game (correct)")
else:
    print("[FAIL] Player exists before new game (incorrect)")

# Simulate new game creation
try:
    game_engine.respawn_monsters()
    game_engine.update_npc_availability()
    
    from Modules.player import Player
    from Modules.faction import Faction
    
    game_engine.player = Player(name='TestPlayer', location=(12, 11))
    for key, faction_template in game_engine.content['factions'].items():
        game_engine.player.factions[key] = Faction(faction_template.name, faction_template.description)
    game_engine.player.known_recipes.extend(game_engine.content['default_recipes'])
    
    print("[PASS] New game initialization successful")
    print(f"[PASS] Player created: {game_engine.player.name}")
except Exception as e:
    print(f"[FAIL] New game initialization failed: {e}")
    import traceback
    traceback.print_exc()
