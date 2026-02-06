import os
import random
from functools import lru_cache

# --- Constants ---
VIEWPORT_WIDTH = 40
VIEWPORT_HEIGHT = 20
MAX_PLACEMENT_TRIES = 50  # Max attempts to place a sprite without overlapping

# Build a robust path to the sprites directory relative to this script's location
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
SPRITES_DIR = os.path.join(SCRIPT_DIR, "sprites")

# ANSI color codes for styling
COLORS = {
    "default": "\033[0m",
    "rock": "\033[90m",   # Dark Grey
    "tree": "\033[32m",   # Green
    "npc": "\033[93m",    # Yellow
    "monster": "\033[91m", # Red
}

@lru_cache(maxsize=256)
def load_sprite(filename):
    """Loads a multi-line ASCII sprite from a file and caches the result."""
    filepath = os.path.join(SPRITES_DIR, filename)
    try:
        with open(filepath, 'r') as f:
            # Strip trailing newlines from each line
            return tuple(line.rstrip('\n') for line in f.readlines())
    except FileNotFoundError:
        # Keep warnings minimal to avoid spamming logs; return an empty tuple
        return tuple()


def check_overlap(viewport, sprite_lines, x, y):
    """Checks if placing a sprite at (x, y) would overlap with existing content."""
    sprite_height = len(sprite_lines)
    for i, line in enumerate(sprite_lines):
        sprite_width = len(line)
        if y + i >= VIEWPORT_HEIGHT or x + sprite_width > VIEWPORT_WIDTH:
            return True # Sprite is out of bounds

        for j, char in enumerate(line):
            if char != ' ' and viewport[y + i][x + j] != ' ':
                return True  # Overlap detected
    return False


def place_sprite(viewport, sprite_lines, x, y, color_code):
    """Places a colored sprite onto the viewport grid."""
    reset_color = COLORS["default"]
    for i, line in enumerate(sprite_lines):
        for j, char in enumerate(line):
            if char != ' ':
                viewport[y + i][x + j] = f"{color_code}{char}{reset_color}"


# Deterministic, cacheable viewport generator (seeded)
@lru_cache(maxsize=128)
def _generate_viewport_cached(sprite_files_tuple, seed):
    sprite_files = list(sprite_files_tuple)
    rnd = random.Random(seed)

    viewport = [[' ' for _ in range(VIEWPORT_WIDTH)] for _ in range(VIEWPORT_HEIGHT)]

    sprites_to_place = []
    for filename in sprite_files:
        sprite_lines = load_sprite(filename)
        if sprite_lines:
            sprites_to_place.append({'filename': filename, 'lines': sprite_lines})

    rnd.shuffle(sprites_to_place)

    for sprite_data in sprites_to_place:
        sprite_name = os.path.splitext(sprite_data['filename'])[0]
        color = COLORS.get(sprite_name, COLORS["default"])
        sprite_lines = sprite_data['lines']
        
        sprite_height = len(sprite_lines)
        sprite_width = max(len(line) for line in sprite_lines) if sprite_lines else 0

        for _ in range(MAX_PLACEMENT_TRIES):
            rand_x = rnd.randint(0, VIEWPORT_WIDTH - sprite_width)
            rand_y = rnd.randint(0, VIEWPORT_HEIGHT - sprite_height)

            if not check_overlap(viewport, sprite_lines, rand_x, rand_y):
                place_sprite(viewport, sprite_lines, rand_x, rand_y, color)
                break

    return ["".join(row) for row in viewport]


def generate_viewport(sprite_files, seed=None):
    """Generates a complete viewport.

    If a `seed` is provided, the result is deterministic and cached.
    """
    if seed is not None:
        return _generate_viewport_cached(tuple(sprite_files), int(seed))

    # Non-deterministic (fast path): use a local RNG to avoid global state
    rnd = random.Random()
    viewport = [[' ' for _ in range(VIEWPORT_WIDTH)] for _ in range(VIEWPORT_HEIGHT)]

    sprites_to_place = []
    for filename in sprite_files:
        sprite_lines = load_sprite(filename)
        if sprite_lines:
            sprites_to_place.append({'filename': filename, 'lines': sprite_lines})

    rnd.shuffle(sprites_to_place)

    for sprite_data in sprites_to_place:
        sprite_name = os.path.splitext(sprite_data['filename'])[0]
        color = COLORS.get(sprite_name, COLORS["default"])
        sprite_lines = sprite_data['lines']
        
        sprite_height = len(sprite_lines)
        sprite_width = max(len(line) for line in sprite_lines) if sprite_lines else 0

        for _ in range(MAX_PLACEMENT_TRIES):
            rand_x = rnd.randint(0, VIEWPORT_WIDTH - sprite_width)
            rand_y = rnd.randint(0, VIEWPORT_HEIGHT - sprite_height)

            if not check_overlap(viewport, sprite_lines, rand_x, rand_y):
                place_sprite(viewport, sprite_lines, rand_x, rand_y, color)
                break

    return ["".join(row) for row in viewport]


# Batched console output and no-op if identical to last draw (reduces flicker and I/O)
_last_viewport_output = None

def display_viewport(viewport_lines, title="Viewport", exits=None, force=False):
    """Prints a formatted viewport to the console. Returns True if printed."""
    exits = exits or []
    out_lines = []

    # --- Top Border ---
    top_border = list("+" + "-" * VIEWPORT_WIDTH + "+")
    if 'north' in exits:
        mid = len(top_border) // 2
        top_border[mid] = '^'
    out_lines.append("".join(top_border))

    # --- Content with Side Borders ---
    mid_row = VIEWPORT_HEIGHT // 2
    for i, line in enumerate(viewport_lines):
        # Calculate visible length by removing ANSI codes
        visible_line = line
        for color_code in COLORS.values():
            visible_line = visible_line.replace(color_code, "")
        
        # Calculate padding to ensure consistent viewport width
        visible_width = len(visible_line)
        if visible_width < VIEWPORT_WIDTH:
            padding = ' ' * (VIEWPORT_WIDTH - visible_width)
        else:
            padding = ''
        
        left_border = '<' if 'west' in exits and i == mid_row else '|'
        right_border = '>' if 'east' in exits and i == mid_row else '|'
        out_lines.append(f"{left_border}{line}{padding}{right_border}")

    # --- Bottom Border ---
    bottom_border = list("+" + "-" * VIEWPORT_WIDTH + "+")
    if 'south' in exits:
        mid = len(bottom_border) // 2
        bottom_border[mid] = 'v'
    out_lines.append("".join(bottom_border))

    output = "\n" + "\n".join(out_lines) + "\n"

    global _last_viewport_output
    if not force and output == _last_viewport_output:
        return False

    print(output, end='')
    _last_viewport_output = output
    return True