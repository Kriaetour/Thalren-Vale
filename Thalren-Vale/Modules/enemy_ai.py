import random

def enemy_decision(enemy_hp, enemy_max_hp, player_last_action):
    """
    Determines the enemy's action based on weighted probabilities.

    :param enemy_hp: Current HP of the enemy.
    :param enemy_max_hp: Maximum HP of the enemy.
    :param player_last_action: The player's last action ('a', 'd', 'p').
    :return: A tuple containing the chosen action ('attack', 'defend', 'parry') and the final weights.
    """
    # Base weights
    weights = {
        'attack': 50,
        'defend': 25,
        'parry': 25
    }

    # Modify weights based on context
    # 1. Enemy HP is low
    if (enemy_hp / enemy_max_hp) < 0.3:
        weights['defend'] += 20

    # 2. Player's last action
    if player_last_action == 'a':
        weights['defend'] += 15
    elif player_last_action == 'd':
        weights['parry'] += 15
    elif player_last_action == 'p':
        weights['attack'] += 15

    # Normalize weights to ensure they sum to 100
    total_weight = sum(weights.values())
    normalized_weights = {action: (weight / total_weight) for action, weight in weights.items()}

    # Randomly select an action based on the normalized weights
    actions = list(normalized_weights.keys())
    probabilities = list(normalized_weights.values())
    
    chosen_action = random.choices(actions, weights=probabilities, k=1)[0]

    # For debugging, let's format the final weights as percentages
    final_weights_percent = {action: f"{prob:.1%}" for action, prob in normalized_weights.items()}

    return chosen_action, final_weights_percent


# --- Simple world movement processor for monsters ---
from .pathfinding import find_path_in_world
from .event_manager import event_manager

def process_enemy_movements(game):
    """Move aggressive monsters one step toward the player if a path exists.

    This function is intended to be hooked to a per-turn event: `event_manager.register_listener('on_turn', process_enemy_movements)`.
    It expects `game.world` to be a mapping of room_key -> room_data dict, and that each room_data may contain a 'monsters' list.
    """
    try:
        world_def = game.world
        player_loc = game.player.location
        # Only handle named locations (string keys)
        if not isinstance(player_loc, str):
            return
    except Exception:
        return

    moves = []  # list of (monster, from_key, to_key)

    for room_key, room_data in list(world_def.items()):
        monsters = room_data.get('monsters', []) if isinstance(room_data, dict) else []
        for monster in list(monsters):
            # Only move aggressive monsters
            if not getattr(monster, 'aggressive', False):
                continue
            # Compute a path from this room to the player's room
            path = find_path_in_world(world_def, room_key, player_loc, cache_key='world')
            if path and len(path) > 1:
                next_room = path[1]
                moves.append((monster, room_key, next_room))

    # Apply moves
    for monster, from_key, to_key in moves:
        from_room = world_def.get(from_key)
        to_room = world_def.get(to_key)
        if not from_room or not to_room:
            continue
        try:
            from_room['monsters'].remove(monster)
        except Exception:
            pass
        to_room.setdefault('monsters', []).append(monster)
        # Emit an event so other systems can react
        event_manager.dispatch('on_monster_move', monster=monster, from_room=from_key, to_room=to_key)

# Register the processor on import so engines that use the global event manager
# will get this behavior automatically when they dispatch 'on_turn'.
event_manager.register_listener('on_turn', process_enemy_movements)