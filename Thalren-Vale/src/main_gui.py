"""Interactive GUI for Thalren Vale with real game engine.

When run directly, this launches the full game with PyQt GUI.
"""
# When running the script directly (python src/main_gui.py), ensure the
# repository root is on sys.path so `Modules` can be imported reliably.
try:
    import sys, pathlib
    root = pathlib.Path(__file__).resolve().parent.parent
    if str(root) not in sys.path:
        sys.path.insert(0, str(root))
except Exception:
    pass
import os

# Try to prefer offscreen mode if a display isn't available
if os.environ.get('DISPLAY') is None and os.name != 'nt':
    os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')

from Modules.gui import GameGUI
from Modules.engine import Game
from Modules.quest_hooks import register_quest_listeners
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


def main():
    """Launch the GUI with the real game engine."""
    try:
        # Create the game content dictionary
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
        
        # Initialize the game engine
        game_engine = Game(world, thalren_vale_content)
        
        # Register event listeners
        register_quest_listeners()
        
        # Create and display GUI
        gui = GameGUI()
        gui.attach_game(game_engine)
        
        # Initial message
        gui.append_console('Thalren Vale - GUI Mode')
        gui.append_console('Click "New Game" to start a new adventure or "Load Game" to continue.')
        
        gui.show()
    except Exception as e:
        print(f"Error launching GUI: {e}")
        import traceback
        traceback.print_exc()


def start_demo(headless=False):
    """Legacy demo function for backwards compatibility with tests.
    
    Creates a FakeGame, attaches a GameGUI, and returns the GUI, game, and actions.
    """
    from Modules.gui import GameGUI
    from Modules.event_manager import event_manager
    from Modules.player import Player
    from Modules.item import Item
    from Modules.quest import Quest
    
    # Build a tiny fake game with minimal structure expected by handlers/listeners
    class FakeGame:
        def __init__(self):
            self.player = Player('Demo')
            self.world = {}
            self.turn_count = 0
            self.event_manager = event_manager

        def advance_time(self):
            self.turn_count += 1
            event_manager.dispatch('on_turn', game=self)

    game = FakeGame()

    gui = GameGUI()
    gui.attach_game(game)

    # Pre-populate GUI
    gui.append_console('Welcome to the interactive GUI demo.')
    gui.set_stats(gui._stats_from_player(game.player))
    gui.set_info(gui._render_info())

    # Helper actions (callable wrappers) that tests can trigger
    def do_pickup():
        item = Item('Demo Sword', 'A shiny sword for testing', value=10)
        game.player.inventory.append(item)
        event_manager.dispatch('on_item_pickup', player=game.player, item=item)
        gui.append_console('Simulated pickup: Demo Sword')
        gui.set_info(gui._render_info())

    def do_gain_xp():
        game.player.add_skill_xp('Attack', 5)
        gui.append_console('Simulated: gained 5 Attack XP')
        gui.set_stats(gui._stats_from_player(game.player))

    demo_quest = Quest('Demo Quest', 'Find the demo item', {'type': 'fetch', 'target': 'Demo Sword', 'count': 1}, reward={'gold': 5})
    def do_add_quest():
        if demo_quest not in game.player.active_quests and demo_quest not in game.player.completed_quests:
            game.player.active_quests.append(demo_quest)
            event_manager.dispatch('on_quest_update', quest=demo_quest)
            gui.append_console('Simulated: quest added')

    def do_complete_quest():
        if demo_quest in game.player.active_quests:
            demo_quest.complete(game.player)
            gui.append_console('Simulated: quest completed')

    def do_advance_turn():
        game.advance_time()
        gui.append_console(f'Simulated: advanced turn to {game.turn_count}')

    # Create a small toolbar in the main window with actions
    try:
        tb = gui.win.addToolBar('Demo')
        a_pickup = tb.addAction('Pickup')
        a_pickup.triggered.connect(lambda: do_pickup())
        a_xp = tb.addAction('Gain XP')
        a_xp.triggered.connect(lambda: do_gain_xp())
        a_addq = tb.addAction('Add Quest')
        a_addq.triggered.connect(lambda: do_add_quest())
        a_cq = tb.addAction('Complete Quest')
        a_cq.triggered.connect(lambda: do_complete_quest())
        a_turn = tb.addAction('Advance Turn')
        a_turn.triggered.connect(lambda: do_advance_turn())

        actions = {
            'pickup': a_pickup,
            'gain_xp': a_xp,
            'add_quest': a_addq,
            'complete_quest': a_cq,
            'advance_turn': a_turn,
        }
    except Exception:
        # If toolbar creation fails (very old Qt), fall back to callables
        actions = {
            'pickup': do_pickup,
            'gain_xp': do_gain_xp,
            'add_quest': do_add_quest,
            'complete_quest': do_complete_quest,
            'advance_turn': do_advance_turn,
        }

    if not headless:
        gui.show()

    return gui, game, actions


if __name__ == '__main__':
    main()