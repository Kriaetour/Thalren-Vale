from heapq import heappush, heappop
from functools import lru_cache
from typing import Callable, Dict, Iterable, List, Tuple, Optional

# Simple A* pathfinding with optional caching keyed by caller-provided cache_key.
# Graph representation: mapping node -> iterable of neighbor nodes or (neighbor, cost) tuples.

_cache: Dict[Tuple[object, object, object], List] = {}
_CACHE_MAXSIZE = 1024


def _neighbors_for(graph, node):
    # Normalize neighbor representation to (neighbor, cost) tuples
    for nb in graph.get(node, []):
        if isinstance(nb, tuple) and len(nb) == 2:
            yield nb
        else:
            yield (nb, 1)


def heuristic_manhattan(a: Tuple[int, int], b: Tuple[int, int]) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def find_path(graph: Dict, start, goal, heuristic: Optional[Callable] = None, cache_key: object = None):
    """Find a shortest path on `graph` from `start` to `goal` using A*.

    If `cache_key` is provided, results are cached keyed by (cache_key, start, goal).
    The caller is responsible for choosing a cache_key that changes if the underlying graph topology changes.

    The graph is a mapping node->iterable(neighbor | (neighbor, cost)).

    Returns: list of nodes from start to goal inclusive, or [] if no path.
    """
    if cache_key is not None:
        key = (cache_key, start, goal)
        if key in _cache:
            return list(_cache[key])

    if heuristic is None:
        heuristic = lambda a, b: 0

    open_set = []
    heappush(open_set, (0 + heuristic(start, goal), 0, start, None))
    came_from = {}
    g_score = {start: 0}

    while open_set:
        _, current_g, current, parent = heappop(open_set)
        if current in came_from:
            # Already processed with a lower cost
            continue
        came_from[current] = parent
        if current == goal:
            # Reconstruct path
            path = []
            node = current
            while node is not None:
                path.append(node)
                node = came_from[node]
            path.reverse()
            if cache_key is not None:
                if len(_cache) >= _CACHE_MAXSIZE:
                    # Simple eviction: pop an arbitrary item
                    _cache.pop(next(iter(_cache)))
                _cache[key] = list(path)
            return path

        for neighbor, cost in _neighbors_for(graph, current):
            tentative_g = current_g + cost
            prev_g = g_score.get(neighbor)
            if prev_g is None or tentative_g < prev_g:
                g_score[neighbor] = tentative_g
                priority = tentative_g + heuristic(neighbor, goal)
                heappush(open_set, (priority, tentative_g, neighbor, current))

    return []


def clear_cache():
    _cache.clear()


def cache_info():
    return {'entries': len(_cache), 'maxsize': _CACHE_MAXSIZE}


# Utility helper to build a 4-way grid graph
def grid_graph(width: int, height: int, walkable: Optional[Callable[[int, int], bool]] = None):
    g = {}
    for x in range(width):
        for y in range(height):
            if walkable is not None and not walkable(x, y):
                continue
            neighbors = []
            for dx, dy in ((1,0),(-1,0),(0,1),(0,-1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < width and 0 <= ny < height:
                    if walkable is None or walkable(nx, ny):
                        neighbors.append(((nx, ny), 1))
            g[(x, y)] = neighbors
    return g


# Helpers to work with the game's room-based world representation
def build_graph_from_world(world_def: dict):
    """Construct a simple directed graph mapping from room_key -> list of neighbor room_keys.

    `world_def` is expected to be a mapping of room_key -> room_data, where room_data may contain
    an 'exits' dict mapping directions -> destination (which may itself be a room_key string, or
    a dict with a 'destination' key, or other types). Only string destinations are included.
    """
    g = {}
    for room_key, room_data in world_def.items():
        exits = room_data.get('exits', {}) if isinstance(room_data, dict) else {}
        neighbors = []
        for dest in exits.values():
            # dest may be a string room key, a (floor, coord) tuple, or a dict for locked doors
            if isinstance(dest, str):
                neighbors.append(dest)
            elif isinstance(dest, dict):
                d = dest.get('destination')
                if isinstance(d, str):
                    neighbors.append(d)
            # ignore non-string destinations (e.g., grid coords or 'out')
        g[room_key] = neighbors
    return g


def find_path_in_world(world_def: dict, start_key: str, goal_key: str, cache_key: object = None):
    """Convenience wrapper: find a path between two room keys in a world definition."""
    graph = build_graph_from_world(world_def)
    return find_path(graph, start_key, goal_key, heuristic=None, cache_key=cache_key)