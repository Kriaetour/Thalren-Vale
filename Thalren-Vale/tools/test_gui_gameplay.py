#!/usr/bin/env python3
"""Test GUI gameplay: create new game, move around, use look command."""
import os
import sys
import pathlib

root = pathlib.Path(__file__).resolve().parent.parent
if str(root) not in sys.path:
    sys.path.insert(0, str(root))

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

from Modules.gui import GameGUI, dispatch_command_to_game
from Modules.engine import Game
from Modules.quest_hooks import register_quest_listeners
from Modules.world import (
    world, factions, monster_mapping, dungeon_generator, default_recipes
)
from Modules import world as world_module
from Modules import item as item_module
from Modules.quest import Quest
from Modules.player import Player
from Modules.faction import Faction

# Create game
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

game = Game(world, thalren_vale_content)
register_quest_listeners()

# Create GUI
gui = GameGUI()
gui.attach_game(game)

print("[SETUP] GUI and Game created")

# Initialize new game
game.respawn_monsters()
game.update_npc_availability()
game.player = Player(name='Tester', location=(12, 11))
for key, faction_template in game.content['factions'].items():
    game.player.factions[key] = Faction(faction_template.name, faction_template.description)
game.player.known_recipes.extend(game.content['default_recipes'])

print(f"[SETUP] New game initialized for {game.player.name}")

# Capture output
output_log = []

def capture_output(text):
    output_log.append(text)
    try:
        print(f"[OUTPUT] {text[:60]}")  # Truncate to first 60 chars to avoid encoding issues
    except Exception:
        print(f"[OUTPUT] (non-ASCII output captured)")

# Test commands
print("\n=== TEST 1: Look Command ===")
output_log.clear()
dispatch_command_to_game(game, 'look', console_callback=capture_output)
if output_log:
    print("[PASS] Look command produced output")
else:
    print("[FAIL] Look command produced no output")

print("\n=== TEST 2: Movement (Go North) ===")
output_log.clear()
start_loc = game.player.location
print(f"[INFO] Starting location: {start_loc}")

dispatch_command_to_game(game, 'go north', console_callback=capture_output)
end_loc = game.player.location
print(f"[INFO] Ending location: {end_loc}")

if start_loc != end_loc:
    print("[PASS] Player moved to a new location")
else:
    if any('You go north' in str(msg) for msg in output_log):
        print("[FAIL] Output says moved but location didn't change")
    else:
        print("[INFO] Couldn't go north from current location (exit not available)")

print("\n=== TEST 3: Movement (Go South) ===")
output_log.clear()
start_loc = game.player.location
dispatch_command_to_game(game, 'go south', console_callback=capture_output)
end_loc = game.player.location

if start_loc != end_loc:
    print("[PASS] Player moved to a new location")
else:
    print("[INFO] Couldn't go south from current location")

print("\n=== TEST 4: Look After Movement ===")
output_log.clear()
dispatch_command_to_game(game, 'look', console_callback=capture_output)
if output_log:
    print("[PASS] Look command works after movement")
else:
    print("[FAIL] Look command produced no output after movement")

print("\n=== TEST 5: Invalid Command ===")
output_log.clear()
dispatch_command_to_game(game, 'invalid_command', console_callback=capture_output)
if any('Unknown' in str(msg) or 'unsupported' in str(msg) for msg in output_log):
    print("[PASS] Invalid command properly rejected")
else:
    print("[FAIL] Invalid command not handled")

print("\n=== ALL TESTS COMPLETE ===")
print(f"[SUMMARY] Output log has {len(output_log)} messages")
print(f"[SUMMARY] Player location: {game.player.location}")
print(f"[SUMMARY] Player HP: {game.player.health}/{game.player.max_health}")
