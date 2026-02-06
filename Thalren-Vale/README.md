# Thalren Vale: A Text-Based RPG Engine

Welcome to Thalren Vale, a classic text-based RPG with a modern, extensible engine written in Python. Explore a dynamic world, make meaningful choices that impact factions and storylines, and develop your character through a deep, multi-faceted skill system.

## Features

*   **Classic RPG Gameplay:** Explore a grid-based world, interact with NPCs, fight monsters, and complete quests.
*   **Dynamic World:** The world of Thalren Vale features a full day/night cycle that affects monster spawns and NPC availability.
*   **ASCII Viewport:** An immersive pseudo-graphical viewport renders the player's immediate surroundings using colored ASCII sprites, complete with indicators for available exits.
*   **Deep Skill System:** Level up a wide range of skills including Attack, Defense, Agility, Magic, Mining, Smithing, Fishing, Woodcutting, Thieving, Herblore, and more.
*   **Complex Crafting:** Gather resources using skills like `Mining`, `Woodcutting`, and `Fishing`, then use them to `Craft`, `Cook`, `Smelt`, and `Brew` powerful items and consumables.
*   **Branching Quests:** Engage in a rich narrative with quests that feature meaningful choices, affecting faction reputation and story outcomes.
*   **Tactical Combat:** Fight enemies in a turn-based combat system that includes a variety of spells and status effects like poison, stuns, and stat-boosting buffs.
*   **Robust Save/Load System:** Your progress is saved in a human-readable JSON format, ensuring safety and portability across different systems and game versions.
*   **Unique Wordbinding System:** Discover rare Words of Power from fallen enemies. Combine them using the `bind` command to create powerful and unique new spells. The higher your Wordbinding skill, the more words you can combine at once!

## How to Run

Run the game from the repository root using:

```sh
python src/main.py
```

**Development note:** The project's functional modules have been refactored into a top-level `Modules/` package in the repository root. Tests and imports have been updated to import from `Modules.*`.

## Getting Started: Beginner's Guide

Welcome to Thalren Vale! Here are a few tips to start your adventure:

1.  **Explore the Town:** Your journey begins in Rivenshade. Use the `look` command to see what's around you. You'll find exits to other locations and people to talk to.
2.  **Get Your First Quest:** Use the `talk to <npc name>` command to speak with the people in town. **Bjorn** the blacksmith in the market needs help with his forge.
3.  **Arm Yourself:** A true adventurer needs supplies. In the **Rivenshade Market**, `talk to Boris` to see what he has for sale. You'll need tools like a `pickaxe` or `axe` for gathering skills.
4.  **Check Your Status:** Use the `status` or `stats` command frequently to check your health, mana, and skill levels. Use `inventory` or `i` to see what you're carrying.
5.  **Be Wary of the Dark:** Time passes as you move. When night falls, more dangerous creatures emerge in the wilderness. It might be wise to `enter inn` from the market and `rest` for a small fee to heal up and wait for morning.

## Command List

Here is a full list of commands available in the game. Use `help` at any time to see this list.

### Movement
*   **go \<direction\>** - Move to a new location (e.g., `go north`).
*   **north, south, etc.** - Shortcut for movement.

### Interaction
*   **look** - Examine your current location.
*   **look at \<target\>** - Examine an item, NPC, or monster (e.g., `look at sword`).
*   **take \<item\>** - Pick up an item from the ground.
*   **drop \<item\>** - Drop an item from your inventory.
*   **use \<item\>** - Use an item from your inventory (e.g., `use healing potion`).
*   **talk to \<npc\>** - Speak with a person (e.g., `talk to elara`).
*   **wait** - Pass a short amount of time (e.g., to serve a jail sentence).
*   **rest** - Rest at a tavern to heal (costs gold).

### Gathering & Crafting
*   **mine \<vein\>** - Mine an ore vein (e.g., `mine copper`).
*   **chop \<tree\>** - Chop a tree (e.g., `chop tree`).
*   **fish \<spot\>** - Fish at a fishing spot (e.g., `fish spot`).
*   **cook \<item\>** - Cook raw food at a campfire or range.
*   **brew \<potion\>** - Brew a potion from herbs.
*   **smelt \<bar\>** - Smelt ore into a bar at a forge.
*   **craft \<item\>** - Craft a new item from materials.
*   **recipes** - Show a list of known crafting recipes.
*   **bind \<word1\> ...** - Attempt to bind words of power into a new spell.

### Thievery
*   **pickpocket \<npc\>** - Attempt to steal from an NPC.
*   **lockpick** - Attempt to pick the lock of your jail cell.
*   **bribe** - Attempt to bribe a guard to get out of jail.

### Magic & Combat
*   **attack \<monster\>** - Engage a monster in combat.
*   **cast \<spell_number\>** - Cast a known spell during combat.
*   **defend** - Take a defensive stance to block damage.
*   **parry** - Attempt to parry an attack, reducing damage and possibly counter-attacking.
*   **flee** - Attempt to escape from combat (chance-based).

### Character & Inventory
*   **inventory (i)** - View the items you are carrying.
*   **map (m)** - Display the world map.
*   **status (stats)** - View your character's stats and skills.
*   **quests (journal)** - View your active quests.
*   **equip \<item\>** - Equip a weapon or armor from your inventory.
*   **unequip \<slot\>** - Unequip an item ('weapon' or 'armor').

### Banking & Game
*   **bank** - View your bank balance.
*   **deposit/withdraw** - Manage your bank account (e.g., `deposit gold 100`).
*   **save** - Save your progress.
*   **quit** - Exit the game.

## Advanced Engine Architecture

Thalren Vale is built on a modern, modular architecture designed for easy expansion.

### Event-Driven System
The game engine uses a powerful event manager to decouple core logic from specific gameplay consequences. Hooks like `on_kill`, `on_item_pickup`, and `on_talk` allow new content and mechanics to be "plugged in" without modifying the main game loop. This makes adding new quests and interactions clean and simple.

### Procedural Content Generation
*   **Procedural Questing:** A quest generator can create dynamic tasks for the player, including "hunt," "fetch," and "sabotage" missions. This system is fully extensible to support new objective types.
*   **Procedural World Events:** The world can change dynamically through faction events. The "Bandit Raid" system, for example, can temporarily change a peaceful village into a hostile area, clearing out NPCs and spawning bandits until the threat is resolved.

### Modular Command Handling
All player commands are processed through a dedicated `command_handler.py` module. This separates the "what" of a player's action from the "how" of the game's execution, keeping the main loop clean and making it easy to add or modify player abilities.

## Project Documentation

For a detailed overview of the game's narrative and additional documentation, see the files in the `docs/` directory (for example `docs/WALKTHROUGH.md`).