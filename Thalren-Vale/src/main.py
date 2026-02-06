try:
    import sys
    import pathlib
    root = pathlib.Path(__file__).resolve().parent.parent
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
except Exception:
    pass

# The engine module may be absent in some trimmed test/workspaces. Import
# defensively so we can fall back to a demo GUI if `Game` is unavailable.
try:
    from Modules.engine import Game
except Exception:
    Game = None

try:
    from Modules.event_manager import event_manager
except Exception:
    event_manager = None

try:
    from Modules.quest_hooks import register_quest_listeners
except Exception:
    def register_quest_listeners():
        return None

# Import game-specific content
from Modules.world import (
    world, 
    factions,
    monster_mapping,
    dungeon_generator,
    default_recipes
)
from Modules import world as world_module
from Modules import item as item_module
from Modules.quest import Quest

if __name__ == "__main__":
    # This dictionary will hold all the game-specific content modules and data
    # that the engine needs to run the "Thalren Vale" game.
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

    # Initialize the engine with the game-specific content
    game_engine = Game(world, thalren_vale_content)

    # Register event listeners
    register_quest_listeners()
    # ... register any other core listeners here ...

    # Command-line flags
    import argparse
    parser = argparse.ArgumentParser(description="Thalren Vale")
    parser.add_argument('--gui', action='store_true', help='Launch the PyQt GUI and attach it to the game')
    args = parser.parse_args()

    if args.gui:
        # Try to start the GUI and attach the real game. If PyQt isn't available
        # or GUI initialization fails, fall back to the normal CLI start.
        try:
            from Modules.gui import GameGUI
        except Exception as e:
            print(f"Could not start GUI (PyQt not available or error): {e}")
            print("Falling back to CLI mode.")
            game_engine.start()
        else:
            gui = GameGUI()
            try:
                gui.attach_game(game_engine)
                gui.append_console('Thalren Vale - GUI mode attached to the game.')
                gui.set_stats(gui._stats_from_player(game_engine.player))
                gui.set_info(gui._render_info())
            except Exception as e:
                print(f"Warning: failed to initialize GUI with the game: {e}")
            gui.show()
    else:
        # Normal, non-GUI start
        game_engine.start()