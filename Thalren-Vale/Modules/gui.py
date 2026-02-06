"""PyQt-based GUI front-end for the text-based RPG.

This module provides a lightweight `GameGUI` class that creates a window
with panes for: Console, Player Stats, Quests, and Misc Info. The class
is intentionally decoupled from the engine so it can be attached to an
existing `Game` instance or used for lightweight UI-driven experiments.

The GUI aims to be simple and testable. Tests use an "offscreen" Qt
platform when available so CI environments without a display can run the
smoke tests.
"""

import os

# Try PyQt6, then PyQt5
try:
    from PyQt6 import QtWidgets, QtCore, QtGui
    _QT_VER = 6
except Exception:
    try:
        from PyQt5 import QtWidgets, QtCore, QtGui
        _QT_VER = 5
    except Exception:
        QtWidgets = None
        QtCore = None
        QtGui = None
        _QT_VER = None

# PyQt6 enum compatibility layer
# In PyQt6, enums are nested (e.g., SelectionMode.SingleSelection)
# In PyQt5, enums are flat (e.g., just SingleSelection)
if _QT_VER == 6 and QtWidgets is not None:
    # Add flat access for backwards compatibility with PyQt5-style code
    if not hasattr(QtWidgets.QAbstractItemView, 'SingleSelection'):
        QtWidgets.QAbstractItemView.SingleSelection = QtWidgets.QAbstractItemView.SelectionMode.SingleSelection
    if not hasattr(QtCore.Qt, 'MoveAction'):
        QtCore.Qt.MoveAction = QtCore.Qt.DropAction.MoveAction
    if not hasattr(QtCore.Qt, 'CustomContextMenu'):
        QtCore.Qt.CustomContextMenu = QtCore.Qt.ContextMenuPolicy.CustomContextMenu
    if not hasattr(QtCore.Qt, 'UserRole'):
        QtCore.Qt.UserRole = QtCore.Qt.ItemDataRole.UserRole


class GameGUI:
    """A simple GUI wrapper for the game.

    Methods:
      - append_console(text)
      - set_stats(dict)
      - set_quests(ongoing, completed)
      - set_info(text)
      - set_command_callback(callable)
      - show() -> starts the Qt mainloop (blocking)

    The GUI itself never assumes ownership of the game loop; it simply
    provides callbacks that the game can wire into its command handling.
    """

    def __init__(self, game=None, command_callback=None, settings_path: str = None):
        if QtWidgets is None:
            raise ImportError("PyQt5 or PyQt6 is required to use the GUI module")

        # Ensure offscreen platform can be used in tests if requested
        if os.environ.get('QT_QPA_PLATFORM') is None:
            # Do not override if user explicitly set it
            os.environ.setdefault('QT_QPA_PLATFORM', os.environ.get('QT_QPA_PLATFORM', ''))

        # Create QApplication if not already present
        self._own_app = False
        self.app = QtWidgets.QApplication.instance()
        if self.app is None:
            self.app = QtWidgets.QApplication([])
            self._own_app = True

        self.game = game
        self.command_callback = command_callback
        self._settings_path = settings_path
        # Use QSettings; if settings_path provided, use an INI-based file so tests can isolate
        try:
            if settings_path:
                self._settings = QtCore.QSettings(os.path.normpath(settings_path), QtCore.QSettings.Format.IniFormat)
            else:
                self._settings = QtCore.QSettings('ThalrenVale', 'Thalren-Vale')
        except Exception:
            self._settings = None

        # Main window
        self.win = QtWidgets.QMainWindow()
        self.win.setWindowTitle('Thalren Vale - GUI (Experimental)')
        central = QtWidgets.QWidget()
        self.win.setCentralWidget(central)

        # Layouts
        main_layout = QtWidgets.QHBoxLayout()
        central.setLayout(main_layout)

        # Left: Console (text output + entry)
        left = QtWidgets.QVBoxLayout()

        # Controls (toolbar-like row)
        self._controls_widget = QtWidgets.QWidget()
        controls_layout = QtWidgets.QHBoxLayout(self._controls_widget)
        controls_layout.setContentsMargins(0, 0, 0, 0)
        
        # Game initialization buttons (always enabled)
        self.btn_new_game = QtWidgets.QPushButton('New Game')
        self.btn_load_game = QtWidgets.QPushButton('Load Game')
        controls_layout.addWidget(self.btn_new_game)
        controls_layout.addWidget(self.btn_load_game)
        
        # Separator
        separator = QtWidgets.QFrame()
        separator.setFrameShape(QtWidgets.QFrame.Shape.VLine)
        separator.setFrameShadow(QtWidgets.QFrame.Shadow.Sunken)
        controls_layout.addWidget(separator)
        
        # Game action buttons (enabled after game starts)
        self.btn_save = QtWidgets.QPushButton('Save')
        self.btn_save_as = QtWidgets.QPushButton('Save As')
        self.btn_load = QtWidgets.QPushButton('Load')
        self.btn_load_file = QtWidgets.QPushButton('Load From...')
        self.btn_next_turn = QtWidgets.QPushButton('Next Turn')
        self.btn_inventory = QtWidgets.QPushButton('Inventory')
        self.btn_quick_heal = QtWidgets.QPushButton('Quick Heal')
        self.btn_quit = QtWidgets.QPushButton('Quit')
        self.btn_north = QtWidgets.QPushButton('North')
        self.btn_south = QtWidgets.QPushButton('South')
        self.btn_east = QtWidgets.QPushButton('East')
        self.btn_west = QtWidgets.QPushButton('West')
        for btn in (self.btn_save, self.btn_save_as, self.btn_load, self.btn_load_file, self.btn_next_turn, self.btn_inventory, self.btn_quick_heal, self.btn_quit, self.btn_north, self.btn_south, self.btn_east, self.btn_west):
            btn.setEnabled(False)
            controls_layout.addWidget(btn)
        left.addWidget(self._controls_widget)

        # Menu bar with a View menu to toggle toolbar
        menubar = self.win.menuBar()
        view_menu = menubar.addMenu('View')
        self.action_toggle_toolbar = QtGui.QAction('Show Toolbar', self.win, checkable=True)
        self.action_toggle_toolbar.setChecked(True)
        self.action_toggle_toolbar.toggled.connect(self._set_toolbar_visible)
        view_menu.addAction(self.action_toggle_toolbar) 

        self.console = QtWidgets.QTextEdit()
        self.console.setReadOnly(True)
        self.console.setMinimumWidth(500)
        self.command_entry = QtWidgets.QLineEdit()
        self.command_entry.returnPressed.connect(self._on_command_entered)
        left.addWidget(self.console)
        left.addWidget(self.command_entry)

        # Right: vertical stack for stats, quests, info
        right = QtWidgets.QVBoxLayout()

        # Stats area
        stats_group = QtWidgets.QGroupBox('Player Stats')
        stats_layout = QtWidgets.QVBoxLayout()
        stats_group.setLayout(stats_layout)
        self.stats_labels = {}
        for key in ('HP', 'MP', 'XP', 'Gold'):
            lbl = QtWidgets.QLabel(f'{key}: -')
            stats_layout.addWidget(lbl)
            self.stats_labels[key] = lbl
        right.addWidget(stats_group)

        # Quests area
        quests_group = QtWidgets.QGroupBox('Quests')
        quests_layout = QtWidgets.QVBoxLayout()
        quests_group.setLayout(quests_layout)
        self.ongoing_list = QtWidgets.QListWidget()
        self.completed_list = QtWidgets.QListWidget()
        quests_layout.addWidget(QtWidgets.QLabel('Ongoing:'))
        quests_layout.addWidget(self.ongoing_list)
        quests_layout.addWidget(QtWidgets.QLabel('Completed:'))
        quests_layout.addWidget(self.completed_list)
        right.addWidget(quests_group, stretch=1)

        # Info area (inventory, status)
        info_group = QtWidgets.QGroupBox('Info')
        info_layout = QtWidgets.QVBoxLayout()
        info_group.setLayout(info_layout)
        self.info_text = QtWidgets.QTextEdit()
        self.info_text.setReadOnly(True)
        info_layout.addWidget(self.info_text)
        right.addWidget(info_group)

        main_layout.addLayout(left, stretch=3)
        main_layout.addLayout(right, stretch=1)

    # --- Update API ---
    def append_console(self, text: str):
        self.console.append(str(text))

    def set_stats(self, stats: dict):
        for key, lbl in self.stats_labels.items():
            lbl.setText(f"{key}: {stats.get(key, '-')}")

    def set_quests(self, ongoing=None, completed=None):
        ongoing = ongoing or []
        completed = completed or []
        self.ongoing_list.clear()
        for q in ongoing:
            self.ongoing_list.addItem(str(q))
        self.completed_list.clear()
        for q in completed:
            self.completed_list.addItem(str(q))

    def set_info(self, text: str):
        self.info_text.setPlainText(str(text))

    def set_command_callback(self, cb):
        self.command_callback = cb

    def attach_game(self, game):
        """Attach a `Game`-like object to the GUI.

        This will:
          - Set the command callback so console input routes to the small dispatcher.
          - Register listeners for a few common events to keep the GUI in sync.
          
        Note: Game action buttons remain disabled until a new game is started or
        an existing game is loaded.
        """
        from .event_manager import event_manager as _event_manager
        self.game = game
        self.set_command_callback(lambda text: dispatch_command_to_game(game, text, console_callback=self.append_console, parent_widget=self.window if hasattr(self, 'window') else None))

        # NOTE: Game action buttons are NOT automatically enabled here.
        # They are enabled only when a new game is started or a game is loaded
        # via the _on_new_game() or _on_load_game() methods.
        # This allows the GUI to have a clear "New Game" / "Load Game" starting point.
        # Set tooltips and platform-standard icons for clarity
        style = QtWidgets.QApplication.style()
        self.btn_save.setToolTip('Save to default save file')
        try:
            icon_path = os.path.join(os.path.dirname(__file__), '..', 'assets', 'icons', 'save.svg')
            self.btn_save.setIcon(QtWidgets.QIcon(os.path.normpath(icon_path)))
        except Exception:
            try:
                self.btn_save.setIcon(style.standardIcon(QtWidgets.QStyle.StandardPixmap.SP_DialogSaveButton))
            except Exception:
                pass
        self.btn_save_as.setToolTip('Save to a selected file (Save As)')
        try:
            icon_path = os.path.join(os.path.dirname(__file__), '..', 'assets', 'icons', 'save.svg')
            self.btn_save_as.setIcon(QtWidgets.QIcon(os.path.normpath(icon_path)))
        except Exception:
            pass
        self.btn_load.setToolTip('Load from default save file')
        try:
            icon_path = os.path.join(os.path.dirname(__file__), '..', 'assets', 'icons', 'open.svg')
            self.btn_load.setIcon(QtWidgets.QIcon(os.path.normpath(icon_path)))
        except Exception:
            try:
                self.btn_load.setIcon(style.standardIcon(QtWidgets.QStyle.StandardPixmap.SP_DialogOpenButton))
            except Exception:
                pass
        self.btn_load_file.setToolTip('Load from a JSON file')
        try:
            icon_path = os.path.join(os.path.dirname(__file__), '..', 'assets', 'icons', 'open.svg')
            self.btn_load_file.setIcon(QtWidgets.QIcon(os.path.normpath(icon_path)))
        except Exception:
            pass
        self.btn_next_turn.setToolTip('Advance one turn')
        self.btn_inventory.setToolTip('Open inventory window')
        try:
            icon_path = os.path.join(os.path.dirname(__file__), '..', 'assets', 'icons', 'inventory.svg')
            self.btn_inventory.setIcon(QtWidgets.QIcon(os.path.normpath(icon_path)))
        except Exception:
            pass
        self.btn_quick_heal.setToolTip('Quickly heal 50 HP')
        try:
            icon_path = os.path.join(os.path.dirname(__file__), '..', 'assets', 'icons', 'heal.svg')
            self.btn_quick_heal.setIcon(QtWidgets.QIcon(os.path.normpath(icon_path)))
        except Exception:
            pass
        self.btn_quit.setToolTip('Quit the game')
        try:
            icon_path = os.path.join(os.path.dirname(__file__), '..', 'assets', 'icons', 'quit.svg')
            self.btn_quit.setIcon(QtWidgets.QIcon(os.path.normpath(icon_path)))
        except Exception:
            pass
        self.btn_north.setToolTip('Go north')
        self.btn_south.setToolTip('Go south')
        self.btn_east.setToolTip('Go east')
        self.btn_west.setToolTip('Go west')

        self.btn_save.clicked.connect(self._on_save)
        self.btn_save_as.clicked.connect(self._on_save_as)
        self.btn_load.clicked.connect(self._on_load)
        self.btn_load_file.clicked.connect(self._on_load_from_file)
        self.btn_next_turn.clicked.connect(self._on_next_turn)
        self.btn_inventory.clicked.connect(self._on_inventory)
        self.btn_quick_heal.clicked.connect(self._on_quick_heal)
        self.btn_quit.clicked.connect(self._on_quit)
        self.btn_new_game.clicked.connect(self._on_new_game)
        self.btn_load_game.clicked.connect(self._on_load_game)
        self.btn_north.clicked.connect(lambda: self._on_button_command('go north'))
        self.btn_south.clicked.connect(lambda: self._on_button_command('go south'))
        self.btn_east.clicked.connect(lambda: self._on_button_command('go east'))
        self.btn_west.clicked.connect(lambda: self._on_button_command('go west'))

        # Register a few listeners to update the GUI reactively
        def _pickup_listener(**kwargs):
            item = kwargs.get('item')
            player = kwargs.get('player')
            if item:
                self.append_console(f"{player.name} picked up {getattr(item, 'name', str(item))}.")
                self.set_info(self._render_info())
        _event_manager.register_listener('on_item_pickup', _pickup_listener)

        def _npc_move_listener(**kwargs):
            npc = kwargs.get('npc')
            to_room = kwargs.get('to_room')
            if npc:
                self.append_console(f"{npc.name} moved to {to_room}.")
        _event_manager.register_listener('on_npc_move', _npc_move_listener)

        def _monster_move_listener(**kwargs):
            monster = kwargs.get('monster')
            to_room = kwargs.get('to_room')
            if monster:
                self.append_console(f"{monster.name} moved to {to_room}.")
        _event_manager.register_listener('on_monster_move', _monster_move_listener)

        def _player_stats_listener(**kwargs):
            player = kwargs.get('player')
            if player:
                self.set_stats(self._stats_from_player(player))
        _event_manager.register_listener('on_player_stats_changed', _player_stats_listener)

        def _faction_listener(**kwargs):
            player = kwargs.get('player')
            faction_name = kwargs.get('faction_name')
            amount = kwargs.get('amount')
            new_standing = kwargs.get('new_standing')
            if player:
                self.append_console(f"Reputation changed with {faction_name}: {amount} (New: {new_standing})")
                self.set_stats(self._stats_from_player(player))
        _event_manager.register_listener('on_faction_change', _faction_listener)

        def _quest_update_listener(**kwargs):
            self.set_quests(ongoing=getattr(self.game.player, 'active_quests', []), completed=getattr(self.game.player, 'completed_quests', []))
        _event_manager.register_listener('on_quest_update', _quest_update_listener)

        def _quest_complete_listener(**kwargs):
            quest = kwargs.get('quest')
            player = kwargs.get('player')
            if quest:
                self.append_console(f"Quest completed: {quest.name}")
            _quest_update_listener()
        _event_manager.register_listener('on_quest_complete', _quest_complete_listener)

    def _render_info(self):
        if not self.game:
            return ''
        p = getattr(self.game, 'player', None)
        lines = []
        if p:
            lines.append(f"Inventory: {', '.join([i.name for i in getattr(p, 'inventory', [])])}")
            lines.append(f"Status: {getattr(p, 'status', 'Healthy')}")
        return '\n'.join(lines)

    def _stats_from_player(self, player):
        # Build a small mapping compatible with `set_stats`
        hp = f"{getattr(player, 'health', '-')}/{getattr(player, 'max_health', '-') }"
        mp = f"{getattr(player, 'mana', '-')}/{getattr(player, 'max_mana', '-') }"
        gold = getattr(player, 'money', '-')
        # Use total skill XP as a rough XP indicator
        total_xp = 0
        skills = getattr(player, 'skills', {})
        for s in skills.values():
            try:
                total_xp += getattr(s, 'xp', 0)
            except Exception:
                pass
        return {'HP': hp, 'MP': mp, 'XP': total_xp, 'Gold': gold}

    # Called when the user presses Return in the entry box
    def _on_command_entered(self):
        text = self.command_entry.text().strip()
        if not text:
            return
        # Echo to console
        self.append_console(f"> {text}")
        self.command_entry.clear()
        if callable(self.command_callback):
            try:
                self.command_callback(text)
                # Refresh GUI after command execution
                if self.game and hasattr(self.game, 'player'):
                    self.set_stats(self._stats_from_player(self.game.player))
                    self.set_info(self._render_info())
            except Exception as e:
                self.append_console(f"Error executing command: {e}")

    def _on_button_command(self, text: str):
        if callable(self.command_callback):
            try:
                self.command_callback(text)
                # Refresh GUI after command execution
                if self.game and hasattr(self.game, 'player'):
                    self.set_stats(self._stats_from_player(self.game.player))
                    self.set_info(self._render_info())
            except Exception as e:
                self.append_console(f"Error executing command: {e}")

    def _on_save(self):
        if self.game and hasattr(self.game, 'save_game'):
            try:
                self.game.save_game()
                self.append_console("Game saved.")
            except Exception as e:
                self.append_console(f"Error saving game: {e}")
        else:
            self.append_console("No game attached or save not supported.")

    def _on_load(self):
        """Load game state from the default save file."""
        if not self.game:
            self.append_console("No game attached.")
            return
        try:
            if hasattr(self.game, 'load_game'):
                self.game.load_game()
                self.append_console("Game loaded.")
                if hasattr(self.game, 'player'):
                    self.set_stats(self._stats_from_player(self.game.player))
                    self.set_info(self._render_info())
                    self.set_quests(ongoing=getattr(self.game.player, 'active_quests', []), completed=getattr(self.game.player, 'completed_quests', []))
            else:
                self.append_console("Load not supported by game.")
        except Exception as e:
            self.append_console(f"Error loading game: {e}")

    def _on_save_as(self):
        """Prompt for a filename and save game state to that path."""
        if not self.game:
            self.append_console("No game attached.")
            return
        try:
            path, _ = QtWidgets.QFileDialog.getSaveFileName(self.win, "Save Game As", "", "JSON Files (*.json);;All Files (*)")
            if not path:
                self.append_console("Save cancelled.")
                return
            # Overwrite confirmation if file exists
            if os.path.exists(path):
                resp = QtWidgets.QMessageBox.question(self.win, "Overwrite?", f"File '{path}' already exists. Overwrite?", QtWidgets.QMessageBox.StandardButton.Yes | QtWidgets.QMessageBox.StandardButton.No)
                if resp != QtWidgets.QMessageBox.StandardButton.Yes:
                    self.append_console("Save cancelled by user.")
                    return
            # Lazy import to avoid circular dependencies
            from .json_utils import save_to_file
            save_data = {
                "player": self.game.player,
                "world": self.game.world,
                "game_state": self.game.game_state,
                "current_dungeon": self.game.current_dungeon,
                "faction_events": self.game.faction_events
            }
            save_to_file(save_data, path)
            self.append_console(f"Game saved to {path}")
        except Exception as e:
            self.append_console(f"Error saving game: {e}")

    def _on_load_from_file(self):
        if not self.game:
            self.append_console("No game attached.")
            return
        try:
            path, _ = QtWidgets.QFileDialog.getOpenFileName(self.win, "Load Game", "", "JSON Files (*.json);;All Files (*)")
            if not path:
                self.append_console("Load cancelled.")
                return
            # Prefer Game-provided loader if present
            if hasattr(self.game, 'load_game_from_path'):
                self.game.load_game_from_path(path)
                self.append_console(f"Loaded game from {path}")
                if hasattr(self.game, 'player'):
                    self.set_stats(self._stats_from_player(self.game.player))
                    self.set_info(self._render_info())
                    self.set_quests(ongoing=getattr(self.game.player, 'active_quests', []), completed=getattr(self.game.player, 'completed_quests', []))
            else:
                from .json_utils import load_from_file
                save_data = load_from_file(path)
                # Basic best-effort load
                self.game.player = save_data.get('player')
                self.game.world = save_data.get('world')
                self.game.game_state = save_data.get('game_state', self.game.game_state)
                self.append_console(f"Loaded game from {path}")
        except Exception as e:
            self.append_console(f"Error loading game: {e}")

    def _on_inventory(self):
        if not self.game or not hasattr(self.game, 'player'):
            self.append_console("No game attached.")
            return
        # Show a non-blocking inventory dialog that allows interaction
        try:
            if InventoryDialog is None:
                self.append_console("PyQt not available for inventory dialog.")
                return
            dlg = InventoryDialog(self.game, self)
            dlg.show()
        except Exception as e:
            self.append_console(f"Error opening inventory: {e}")

    def _on_quick_heal(self):
        if not self.game or not hasattr(self.game, 'player'):
            self.append_console("No game attached.")
            return
        p = self.game.player
        healed = p.heal(50)
        self.append_console(f"Healed {healed} HP.")
        self.set_stats(self._stats_from_player(p))

    def _on_quit(self):
        try:
            resp = QtWidgets.QMessageBox.question(self.win, "Quit", "Are you sure you want to quit?", QtWidgets.QMessageBox.StandardButton.Yes | QtWidgets.QMessageBox.StandardButton.No)
            if resp == QtWidgets.QMessageBox.StandardButton.Yes:
                self.append_console("Quitting...")
                self.close()
            else:
                self.append_console("Quit cancelled.")
        except Exception as e:
            self.append_console(f"Error during quit: {e}")

    def _on_new_game(self):
        """Prompt for player name and initialize a new game."""
        if not self.game:
            self.append_console("No game engine attached.")
            return
        
        # Prompt for player name
        text, ok = QtWidgets.QInputDialog.getText(self.win, "New Game", "Enter your character name:", QtWidgets.QLineEdit.EchoMode.Normal)
        if not ok or not text.strip():
            self.append_console("New game cancelled.")
            return
        
        player_name = text.strip()
        
        try:
            # Initialize the game state for a new game
            if hasattr(self.game, 'respawn_monsters'):
                self.game.respawn_monsters()
            if hasattr(self.game, 'update_npc_availability'):
                self.game.update_npc_availability()
            
            # Create the player
            from .player import Player
            from .faction import Faction
            
            if hasattr(self.game, 'content') and self.game.content:
                self.game.player = Player(name=player_name, location=(12, 11))
                # Set up factions if available
                if 'factions' in self.game.content:
                    for key, faction_template in self.game.content['factions'].items():
                        self.game.player.factions[key] = Faction(faction_template.name, faction_template.description)
                # Add default recipes if available
                if 'default_recipes' in self.game.content:
                    self.game.player.known_recipes.extend(self.game.content['default_recipes'])
            else:
                self.game.player = Player(name=player_name, location=(12, 11))
            
            # Enable game action buttons
            for btn in (self.btn_save, self.btn_save_as, self.btn_load, self.btn_load_file, self.btn_next_turn, 
                       self.btn_inventory, self.btn_quick_heal, self.btn_quit, self.btn_north, self.btn_south, 
                       self.btn_east, self.btn_west):
                btn.setEnabled(True)
            
            # Update GUI
            self.append_console(f"Welcome, {self.game.player.name}! Your journey begins now.")
            self.set_stats(self._stats_from_player(self.game.player))
            self.set_info(self._render_info())
            self.set_quests(ongoing=getattr(self.game.player, 'active_quests', []), 
                          completed=getattr(self.game.player, 'completed_quests', []))
            
            # Display the initial location to show the player where they are
            if hasattr(self.game, 'print_location'):
                self.game.print_location()
        except Exception as e:
            self.append_console(f"Error creating new game: {e}")

    def _on_load_game(self):
        """Load a game from the default save file."""
        if not self.game:
            self.append_console("No game engine attached.")
            return
        
        try:
            if hasattr(self.game, 'load_game'):
                success = self.game.load_game()
                if success:
                    self.append_console("Game loaded successfully.")
                    # Enable game action buttons
                    for btn in (self.btn_save, self.btn_save_as, self.btn_load, self.btn_load_file, self.btn_next_turn,
                               self.btn_inventory, self.btn_quick_heal, self.btn_quit, self.btn_north, self.btn_south,
                               self.btn_east, self.btn_west):
                        btn.setEnabled(True)
                    # Update GUI
                    if hasattr(self.game, 'player'):
                        self.set_stats(self._stats_from_player(self.game.player))
                        self.set_info(self._render_info())
                        self.set_quests(ongoing=getattr(self.game.player, 'active_quests', []),
                                      completed=getattr(self.game.player, 'completed_quests', []))
                else:
                    self.append_console("Failed to load game.")
            else:
                self.append_console("Game loading not supported.")
        except Exception as e:
            self.append_console(f"Error loading game: {e}")
        except Exception:
            # Fallback in environments where QMessageBox is not available
            self.append_console("Quitting...")
            self.close()

    def _on_next_turn(self):
        if self.game and hasattr(self.game, 'advance_time'):
            try:
                self.game.advance_time(1)
                self.append_console("Advanced one turn.")
                if hasattr(self.game, 'player'):
                    self.set_stats(self._stats_from_player(self.game.player))
                    self.set_info(self._render_info())
                # Print location for visibility
                if hasattr(self.game, 'print_location'):
                    self.game.print_location()
            except Exception as e:
                self.append_console(f"Error advancing time: {e}")
        else:
            self.append_console("No game attached or time progression not supported.")

    def show(self):
        """Show the GUI window and, if this instance created the QApplication, run the mainloop."""
        self.win.show()
        if self._own_app:
            self.app.exec()

    def close(self):
        """Close the window and quit the application if owned."""
        # Save preferences before closing
        self._save_prefs()
        self.win.close()
        if self._own_app and self.app:
            self.app.quit()

    # --- Preferences persistence ---
    def _save_prefs(self):
        if not self._settings:
            return
        try:
            self._settings.beginGroup('MainWindow')
            self._settings.setValue('geometry', self.win.saveGeometry())
            self._settings.setValue('toolbar_visible', self._controls_widget.isVisible())
            self._settings.endGroup()
            self._settings.sync()
        except Exception:
            pass

    def _load_prefs(self):
        if not self._settings:
            return
        try:
            self._settings.beginGroup('MainWindow')
            geom = self._settings.value('geometry')
            if geom:
                try:
                    self.win.restoreGeometry(geom)
                except Exception:
                    pass
            tv = self._settings.value('toolbar_visible')
            if tv is not None:
                # QSettings stores booleans as strings in some backends
                if isinstance(tv, str):
                    visible = tv.lower() in ('1', 'true', 'yes')
                else:
                    visible = bool(tv)
                self._controls_widget.setVisible(visible)
            self._settings.endGroup()
        except Exception:
            pass

    def _set_toolbar_visible(self, visible: bool):
        try:
            self._controls_widget.setVisible(visible)
            self._save_prefs()
        except Exception:
            pass


# Only define InventoryDialog if PyQt is available
if QtWidgets is not None:
    class InventoryDialog(QtWidgets.QDialog):
        """A small non-blocking inventory window with context menu, drag/drop and a details pane."""
        def __init__(self, game, gui_parent=None):
            super().__init__(gui_parent.win if gui_parent else None)
            self.game = game
            self.gui = gui_parent
            self.setWindowTitle('Inventory')
            self.setMinimumSize(450, 300)

            hmain = QtWidgets.QHBoxLayout()

            # Left: list
            v = QtWidgets.QVBoxLayout()
            self.list = QtWidgets.QListWidget()
            self.list.setSelectionMode(QtWidgets.QAbstractItemView.SingleSelection)
            self.list.setDragEnabled(True)
            self.list.setAcceptDrops(True)
            self.list.setDefaultDropAction(QtCore.Qt.DropAction.MoveAction)
            self.list.setContextMenuPolicy(QtCore.Qt.ContextMenuPolicy.CustomContextMenu)
            self.list.customContextMenuRequested.connect(self._on_context_menu)
            self.list.itemSelectionChanged.connect(self._on_selection_change)
            v.addWidget(self.list)

            h = QtWidgets.QHBoxLayout()
            self.btn_use = QtWidgets.QPushButton('Use')
            self.btn_equip = QtWidgets.QPushButton('Equip')
            self.btn_drop = QtWidgets.QPushButton('Drop')
            self.btn_close = QtWidgets.QPushButton('Close')
            for b in (self.btn_use, self.btn_equip, self.btn_drop, self.btn_close):
                h.addWidget(b)
            v.addLayout(h)

            hmain.addLayout(v, stretch=3)

            # Right: details pane
            details_group = QtWidgets.QGroupBox('Item Details')
            details_layout = QtWidgets.QVBoxLayout()
            self.details_text = QtWidgets.QTextEdit()
            self.details_text.setReadOnly(True)
            details_layout.addWidget(self.details_text)
            details_group.setLayout(details_layout)
            hmain.addWidget(details_group, stretch=2)

            self.setLayout(hmain)

            self.btn_use.clicked.connect(self._use_selected)
            self.btn_equip.clicked.connect(self._equip_selected)
            self.btn_drop.clicked.connect(self._drop_selected)
            self.btn_close.clicked.connect(self.close)
            self.list.itemDoubleClicked.connect(lambda it: self._use_selected())

            self._refresh()

        def _refresh(self):
            self.list.clear()
            for it in getattr(self.game.player, 'inventory', []):
                item_widget = QtWidgets.QListWidgetItem(getattr(it, 'name', str(it)))
                item_widget.setData(QtCore.Qt.ItemDataRole.UserRole, it)
                self.list.addItem(item_widget)
            # Clear details when refreshed
            self.details_text.setPlainText('')

        def _selected_item(self):
            it_item = self.list.currentItem()
            if not it_item:
                return None
            return it_item.data(QtCore.Qt.ItemDataRole.UserRole)

        def _on_selection_change(self):
            it = self._selected_item()
            if not it:
                self.details_text.setPlainText('')
                return
            desc = getattr(it, 'description', '')
            lines = [f"Name: {getattr(it, 'name', str(it))}", f"Desc: {desc}"]
            if hasattr(it, 'value'):
                lines.append(f"Value: {getattr(it, 'value')}")
            # Consumable specifics
            try:
                from .item import Consumable
                if isinstance(it, Consumable):
                    lines.append(f"Effect: {it.effect} ({it.amount})")
            except Exception:
                pass
            self.details_text.setPlainText('\n'.join(lines))

        def _on_context_menu(self, pos):
            menu = QtWidgets.QMenu(self)
            use_action = menu.addAction('Use')
            equip_action = menu.addAction('Equip')
            drop_action = menu.addAction('Drop')
            details_action = menu.addAction('View Details')
            action = menu.exec(self.list.mapToGlobal(pos))
            if action == use_action:
                self._use_selected()
            elif action == equip_action:
                self._equip_selected()
            elif action == drop_action:
                self._drop_selected()
            elif action == details_action:
                it = self._selected_item()
                if it:
                    QtWidgets.QMessageBox.information(self, getattr(it,'name', 'Item'), getattr(it,'description',''))

        def _use_selected(self):
            it = self._selected_item()
            if it is None:
                return
            # Handle basic consumables
            try:
                from .item import Consumable
                if isinstance(it, Consumable):
                    if it.effect == 'heal':
                        healed = self.game.player.heal(it.amount)
                        self.gui.append_console(f"Used {it.name}, healed {healed} HP.")
                    elif it.effect == 'restore_mana':
                        restored = self.game.player.restore_mana(it.amount)
                        self.gui.append_console(f"Used {it.name}, restored {restored} MP.")
                    # Remove item from inventory
                    try:
                        self.game.player.inventory.remove(it)
                    except Exception:
                        pass
                    self._refresh()
                    self.gui.set_stats(self.gui._stats_from_player(self.game.player))
                    return
            except Exception:
                pass
            self.gui.append_console(f"Cannot use {getattr(it, 'name', str(it))}.")

        def _equip_selected(self):
            it = self._selected_item()
            if it is None:
                return
            try:
                self.game.player.equip_item(it)
                try:
                    self.game.player.inventory = [i for i in self.game.player.inventory if i is not it]
                except Exception:
                    pass
                self._refresh()
                self.gui.append_console(f"Equipped {it.name}.")
                self.gui.set_stats(self.gui._stats_from_player(self.game.player))
            except Exception as e:
                self.gui.append_console(f"Could not equip item: {e}")

        def _drop_selected(self):
            it = self._selected_item()
            if it is None:
                return
            try:
                self.game.player.inventory.remove(it)
            except Exception:
                pass
            # Attempt to place in current location's items if possible
            try:
                loc = self.game.get_current_location()
                if loc is not None:
                    loc.setdefault('items', []).append(it)
            except Exception:
                pass
            self._refresh()
            self.gui.append_console(f"Dropped {it.name}.")
else:
    # Fallback for when PyQt is not available
    InventoryDialog = None


# --- Combat Window for turn-based combat ---
if _QT_VER and QtWidgets:
    class CombatWindow(QtWidgets.QDialog):
        """A dialog window for conducting turn-based combat."""
        
        def __init__(self, game, player, monster, parent=None):
            super().__init__(parent)
            self.game = game
            self.player = player
            self.monster = monster
            self.player_action = None
            self.combat_active = True
            
            self.setWindowTitle(f"Combat - {self.monster.name}")
            self.setGeometry(200, 200, 600, 500)
            
            layout = QtWidgets.QVBoxLayout()
            
            # Combat log/display
            self.log = QtWidgets.QTextEdit()
            self.log.setReadOnly(True)
            layout.addWidget(QtWidgets.QLabel("Combat Log:"))
            layout.addWidget(self.log)
            
            # Stats display
            stats_layout = QtWidgets.QHBoxLayout()
            self.player_stats = QtWidgets.QLabel()
            self.monster_stats = QtWidgets.QLabel()
            stats_layout.addWidget(self.player_stats)
            stats_layout.addWidget(self.monster_stats)
            layout.addLayout(stats_layout)
            
            # Action buttons
            buttons_layout = QtWidgets.QGridLayout()
            
            self.btn_attack = QtWidgets.QPushButton("Attack")
            self.btn_defend = QtWidgets.QPushButton("Defend")
            self.btn_parry = QtWidgets.QPushButton("Parry")
            self.btn_cast = QtWidgets.QPushButton("Cast Spell")
            self.btn_flee = QtWidgets.QPushButton("Flee")
            self.btn_status = QtWidgets.QPushButton("Status")
            
            self.btn_attack.clicked.connect(lambda: self.take_action('a'))
            self.btn_defend.clicked.connect(lambda: self.take_action('d'))
            self.btn_parry.clicked.connect(lambda: self.take_action('p'))
            self.btn_cast.clicked.connect(lambda: self.take_action('c'))
            self.btn_flee.clicked.connect(lambda: self.take_action('f'))
            self.btn_status.clicked.connect(lambda: self.take_action('s'))
            
            buttons_layout.addWidget(self.btn_attack, 0, 0)
            buttons_layout.addWidget(self.btn_defend, 0, 1)
            buttons_layout.addWidget(self.btn_parry, 0, 2)
            buttons_layout.addWidget(self.btn_cast, 1, 0)
            buttons_layout.addWidget(self.btn_flee, 1, 1)
            buttons_layout.addWidget(self.btn_status, 1, 2)
            
            layout.addLayout(buttons_layout)
            
            self.setLayout(layout)
            
            # Initialize combat log
            self.add_log_entry(f"You engage the {self.monster.name}!")
            self.update_stats()
        
        def add_log_entry(self, text):
            """Add a line to the combat log."""
            self.log.append(text)
            # Auto-scroll to bottom
            self.log.verticalScrollBar().setValue(self.log.verticalScrollBar().maximum())
        
        def update_stats(self):
            """Update the stats display."""
            self.player_stats.setText(
                f"<b>Player:</b> HP {self.player.health}/{self.player.max_health}"
            )
            self.monster_stats.setText(
                f"<b>{self.monster.name}:</b> HP {self.monster.health}/{self.monster.max_health}"
            )
        
        def take_action(self, action):
            """Handle a player action."""
            if not self.combat_active:
                return
            
            # Disable buttons while processing
            self.set_buttons_enabled(False)
            
            # Process player action
            if action == 'a':
                self.add_log_entry("You attack the " + self.monster.name + "!")
                self.player.attack(self.monster)
                self.add_log_entry(f"{self.monster.name} takes {self.player.attack_power} damage!")
            elif action == 'd':
                self.add_log_entry("You brace yourself for an attack, focusing on defense.")
                self.player.add_skill_xp("Attack", 1)
            elif action == 'p':
                self.add_log_entry("You take a ready stance, preparing to parry the next blow.")
                self.player.add_skill_xp("Attack", 2)
            elif action == 'c':
                if not self.player.abilities:
                    self.add_log_entry("You don't know any spells!")
                    self.set_buttons_enabled(True)
                    return
                self.add_log_entry("Spell casting not yet implemented in combat window.")
            elif action == 'f':
                self.add_log_entry("You attempt to flee from combat!")
                self.monster_action()
                self.combat_active = False
                self.close()
                return
            elif action == 's':
                status = f"Player HP: {self.player.health}/{self.player.max_health}\n"
                status += f"{self.monster.name} HP: {self.monster.health}/{self.monster.max_health}"
                self.add_log_entry(status)
                self.set_buttons_enabled(True)
                return
            
            self.update_stats()
            
            # Check if monster is defeated
            if not self.monster.is_alive():
                self.add_log_entry(f"You defeated the {self.monster.name}!")
                
                # Award XP
                xp_reward = self.monster.xp_yield
                self.player.add_skill_xp("Attack", xp_reward // 2)
                self.player.add_skill_xp("Defense", xp_reward // 2)
                self.add_log_entry(f"You gained {xp_reward} XP!")
                
                # Drop loot
                dropped_loot = self.monster.drop_loot()
                current_location = self.game.get_current_location()
                if dropped_loot:
                    current_location.setdefault("items", []).extend(dropped_loot)
                    self.add_log_entry(f"The {self.monster.name} dropped:")
                    for item in dropped_loot:
                        self.add_log_entry(f"  - {item.name}")
                
                # Remove monster from location
                if self.monster in current_location.get("monsters", []):
                    current_location["monsters"].remove(self.monster)
                
                # Dispatch kill event
                from .event_manager import event_manager
                event_manager.dispatch('on_kill', player=self.player, monster=self.monster)
                
                self.combat_active = False
                self.close()
                return
            
            # Monster's turn
            self.monster_action()
            self.update_stats()
            
            # Check if player is defeated
            if not self.player.is_alive():
                self.add_log_entry("You have been defeated!")
                self.combat_active = False
                self.close()
                return
            
            self.set_buttons_enabled(True)
        
        def monster_action(self):
            """Handle the monster's turn."""
            from .enemy_ai import enemy_decision
            action, _ = enemy_decision(self.monster.health, self.monster.max_health, 'a')
            
            if action == 'attack':
                self.add_log_entry(f"The {self.monster.name} attacks you!")
                self.monster.attack(self.player)
                self.add_log_entry(f"You take {self.monster.attack_power} damage!")
            elif action == 'defend':
                self.add_log_entry(f"The {self.monster.name} braces for an attack!")
            elif action == 'parry':
                self.add_log_entry(f"The {self.monster.name} takes a ready stance!")
        
        def set_buttons_enabled(self, enabled):
            """Enable or disable action buttons."""
            self.btn_attack.setEnabled(enabled)
            self.btn_defend.setEnabled(enabled)
            self.btn_parry.setEnabled(enabled)
            self.btn_cast.setEnabled(enabled)
            self.btn_flee.setEnabled(enabled)
            self.btn_status.setEnabled(enabled)
else:
    # Fallback for when PyQt is not available
    CombatWindow = None


# --- Decoupled command dispatcher for tests and non-Qt environments ---
from .command_handler import handle_movement, handle_take_item, handle_drop_item, handle_attack, handle_debug
import io

def handle_attack_gui(game, target_name, console_callback=None, parent_widget=None):
    """Handle attack in GUI mode - opens a combat window if PyQt is available."""
    player = game.player
    current_location = game.get_current_location()
    
    # Look for monsters first
    monsters_in_room = current_location.get("monsters", [])
    target_monster = next((m for m in monsters_in_room if target_name.lower() in m.name.lower()), None)
    
    if not target_monster:
        msg = f"There is no {target_name} here to attack."
        if console_callback:
            console_callback(msg)
        else:
            print(msg)
        return
    
    if not target_monster.is_alive():
        msg = f"The {target_monster.name} is already defeated."
        if console_callback:
            console_callback(msg)
        else:
            print(msg)
        return
    
    # If PyQt is available, open combat window; otherwise use CLI combat
    if _QT_VER and CombatWindow:
        msg = f"You engage the {target_monster.name}!"
        if console_callback:
            console_callback(msg)
        combat_window = CombatWindow(game, player, target_monster, parent=parent_widget)
        combat_window.show()
    else:
        # Fall back to CLI combat handler
        handle_attack(game, target_name)

def dispatch_command_to_game(game, command_text, console_callback=None, parent_widget=None):
    """A simple dispatcher that maps very small subset of textual commands
    to the existing handler functions. `console_callback` is a callable that
    receives text to be echoed back to the UI (if any).

    Supported commands:
      - go|move <direction>
      - take|get <item_name>
      - drop <item_name>
      - attack <target_name>
      - debug <...> (forwards to handle_debug)
      - look (show current location)

    Returns True if command was handled, False otherwise.
    """
    import sys
    if console_callback is None:
        console_callback = lambda s: None

    text = command_text.strip()
    if not text:
        return False
    parts = text.split()
    cmd = parts[0].lower()

    # Special handling for attack command - use GUI window if available
    if cmd == 'attack' and len(parts) >= 2:
        handle_attack_gui(game, ' '.join(parts[1:]), console_callback=console_callback, parent_widget=parent_widget)
        return True

    # Capture stdout from handler functions
    old_stdout = sys.stdout
    sys.stdout = captured_output = io.StringIO()
    
    try:
        if cmd in ('go', 'move') and len(parts) >= 2:
            handle_movement(game, parts[1].lower())
        elif cmd in ('take', 'get') and len(parts) >= 2:
            handle_take_item(game, ' '.join(parts[1:]))
        elif cmd == 'drop' and len(parts) >= 2:
            handle_drop_item(game, ' '.join(parts[1:]))
        elif cmd == 'debug' and len(parts) >= 2:
            handle_debug(game, parts[1], *parts[2:])
        elif cmd == 'look':
            if hasattr(game, 'print_location'):
                game.print_location()
            else:
                console_callback("Cannot display location.")
                return False
        else:
            # Unknown command
            console_callback(f"Unknown or unsupported command: {text}")
            return False
    except Exception as e:
        console_callback(f"Command error: {e}")
        return False
    finally:
        # Restore stdout and get captured output
        sys.stdout = old_stdout
        output = captured_output.getvalue()
        if output:
            # Send captured output to console (strip trailing newline if present)
            for line in output.rstrip('\n').split('\n'):
                console_callback(line)
    
    return True

