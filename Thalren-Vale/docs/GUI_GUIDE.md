# Thalren Vale - GUI Mode

## Starting the Game

### With GUI
```bash
python src/main_gui.py
```

### With CLI + GUI
```bash
cd Thalren-Vale
python src/main.py --gui
```

## How to Play in GUI

### Getting Started
1. Click **"New Game"** to start a new adventure
2. Enter your character name
3. Game initializes with your player at Rivenshade

### Playing the Game

#### Movement
- Use the **directional buttons** (North, South, East, West) to move around
- Or type commands in the text field:
  - `go north`, `go south`, `go east`, `go west`
  - `move north`, etc.

#### Viewing
- Type `look` to see the current location details
- Stats panel shows your HP, MP, XP, and Gold

#### Items
- `take <item>` - Pick up an item
- `drop <item>` - Drop an item
- **Inventory** button - View and manage items

#### Saving/Loading
- **Save** - Save to default savegame.json
- **Save As** - Save to a custom file
- **Load** - Load from default savegame.json
- **Load Game** - Load from custom file (at startup)

#### Other Actions
- **Next Turn** - Advance game time
- **Quick Heal** - Restore 50 HP
- **Quit** - Exit the game

## Gameplay Features

### Status Updates
- Stats automatically update after each action
- Location info updates after movement
- Console shows all game output

### Commands Supported
- Movement: `go [direction]`, `move [direction]`
- Items: `take [item]`, `drop [item]`
- Viewing: `look`
- Debug: `debug [command]` (for testing)

### Not Yet Implemented in GUI
The following features work in CLI but need GUI implementation:
- Combat system (attack, defensive abilities)
- Crafting and brewing
- NPC interactions and talking
- Spell casting
- Many other CLI-exclusive commands

To use these features, use the CLI version: `python src/main.py`
