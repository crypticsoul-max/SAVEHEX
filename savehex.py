import hashlib
import json
import shutil
import tkinter as tk
from datetime import datetime
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

APP_NAME = "ENCRYPTED"
DATA_DIR = Path.home() / "Documents" / "SAVEHEX"
BACKUP_DIR = DATA_DIR / "Backups"
PRESET_FILE = DATA_DIR / "outfit_presets.json"
GAME_FILE = DATA_DIR / "game_library.json"
CATEGORIES = ["Top", "Outerwear", "Pants", "Shoes", "Headwear", "Mask", "Gloves", "Accessories", "Eyewear", "Other"]

class SaveHexApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME} | PS5 Save Toolkit")
        self.geometry("1040x700")
        self.minsize(850, 580)
        self.configure(bg="#08060D")
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        BACKUP_DIR.mkdir(parents=True, exist_ok=True)
        self.files = []
        self.games = self.load_games()
        self.presets = self.load_presets()
        self.setup_style()
        self.build_ui()

    def setup_style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TFrame", background="#08060D")
        style.configure("Panel.TFrame", background="#15101F")
        style.configure("TLabel", background="#08060D", foreground="#F1EAFB", font=("Segoe UI", 10))
        style.configure("Title.TLabel", font=("Segoe UI Semibold", 22), foreground="#ffffff")
        style.configure("Sub.TLabel", foreground="#B9A9CC")
        style.configure("TButton", font=("Segoe UI Semibold", 10), padding=8, background="#241631", foreground="#F1EAFB", bordercolor="#49305F")
        style.map("TButton", background=[("active", "#38204F"), ("pressed", "#4A2868")], foreground=[("disabled", "#806F91")])
        style.configure("Accent.TButton", background="#8B3DFF", foreground="white")
        style.map("Accent.TButton", background=[("active", "#A66BFF")])
        style.configure("TNotebook", background="#08060D", borderwidth=0)
        style.configure("TNotebook.Tab", padding=(18, 10), background="#21152F", foreground="#DCC9F5")
        style.map("TNotebook.Tab", background=[("selected", "#8B3DFF")], foreground=[("selected", "white")])
        style.configure("Treeview", background="#15101F", foreground="#F1EAFB", fieldbackground="#15101F", rowheight=28)
        style.configure("Treeview.Heading", background="#2B1B3D", foreground="#ffffff", font=("Segoe UI Semibold", 9))
        style.map("Treeview", background=[("selected", "#6330A3")], foreground=[("selected", "#FFFFFF")])

    def build_ui(self):
        root = ttk.Frame(self, padding=22)
        root.pack(fill="both", expand=True)
        header = ttk.Frame(root)
        header.pack(fill="x", pady=(0, 18))
        ttk.Label(header, text=APP_NAME, style="Title.TLabel").pack(anchor="w")
        ttk.Label(header, text="PS5 save toolkit  •  Windows edition", style="Sub.TLabel").pack(anchor="w", pady=(2, 0))
        self.tabs = ttk.Notebook(root)
        self.tabs.pack(fill="both", expand=True)
        self.dashboard_tab = ttk.Frame(self.tabs, padding=20)
        self.files_tab = ttk.Frame(self.tabs, padding=16)
        self.outfit_tab = ttk.Frame(self.tabs, padding=16)
        self.games_tab = ttk.Frame(self.tabs, padding=16)
        self.hex_tab = ttk.Frame(self.tabs, padding=16)
        self.analyzer_tab = ttk.Frame(self.tabs, padding=16)
        self.compare_tab = ttk.Frame(self.tabs, padding=16)
        self.tabs.add(self.dashboard_tab, text="Dashboard")
        self.tabs.add(self.files_tab, text="Save Manager")
        self.tabs.add(self.games_tab, text="Game Library")
        self.tabs.add(self.outfit_tab, text="Outfit Maker")
        self.tabs.add(self.hex_tab, text="Advanced Hex Editor")
        self.tabs.add(self.analyzer_tab, text="Save Analyzer")
        self.tabs.add(self.compare_tab, text="Save Compare")
        self.build_dashboard_tab()
        self.build_files_tab()
        self.build_games_tab()
        self.build_outfit_tab()
        self.build_hex_tab()
        self.build_analyzer_tab()
        self.build_compare_tab()
        ttk.Label(root, text="ENCRYPTED • Works on copies. Encrypted or signed PS5 saves may not be editable by this app.", style="Sub.TLabel").pack(anchor="w", pady=(12, 0))

    def build_dashboard_tab(self):
        tab = self.dashboard_tab
        ttk.Label(tab, text="Command Center", style="Title.TLabel").pack(anchor="w")
        ttk.Label(tab, text="Your PS5 save workspace at a glance.", style="Sub.TLabel").pack(anchor="w", pady=(3, 18))

        cards = ttk.Frame(tab)
        cards.pack(fill="x", pady=(0, 18))
        self.dashboard_values = {}
        card_specs = [
            ("files", "FILES LOADED"),
            ("games", "GAMES IN LIBRARY"),
            ("outfits", "OUTFIT PRESETS"),
            ("backups", "BACKUPS CREATED"),
        ]
        for key, heading in card_specs:
            card = ttk.Frame(cards, style="Panel.TFrame", padding=14)
            card.pack(side="left", fill="both", expand=True, padx=(0, 10))
            ttk.Label(card, text=heading, style="Sub.TLabel").pack(anchor="w")
            value = ttk.Label(card, text="0", font=("Segoe UI Semibold", 25), background="#15101F", foreground="#CFA8FF")
            value.pack(anchor="w", pady=(7, 0))
            self.dashboard_values[key] = value

        lower = ttk.Frame(tab)
        lower.pack(fill="both", expand=True)
        activity_panel = ttk.Frame(lower, style="Panel.TFrame", padding=14)
        activity_panel.pack(side="left", fill="both", expand=True, padx=(0, 12))
        ttk.Label(activity_panel, text="Recent activity", font=("Segoe UI Semibold", 12), background="#15101F").pack(anchor="w", pady=(0, 8))
        self.activity_list = tk.Listbox(activity_panel, bg="#08050D", fg="#E8D9F7", selectbackground="#8B3DFF",
                                        relief="flat", font=("Segoe UI", 9), height=10, activestyle="none")
        self.activity_list.pack(fill="both", expand=True)

        quick_panel = ttk.Frame(lower, style="Panel.TFrame", padding=14)
        quick_panel.pack(side="left", fill="y")
        ttk.Label(quick_panel, text="Quick actions", font=("Segoe UI Semibold", 12), background="#15101F").pack(anchor="w", pady=(0, 10))
        ttk.Button(quick_panel, text="Import save files", style="Accent.TButton", command=self.import_files).pack(fill="x", pady=4)
        ttk.Button(quick_panel, text="Open game library", command=lambda: self.tabs.select(self.games_tab)).pack(fill="x", pady=4)
        ttk.Button(quick_panel, text="Open outfit maker", command=lambda: self.tabs.select(self.outfit_tab)).pack(fill="x", pady=4)
        ttk.Button(quick_panel, text="Analyze a save", command=self.analyze_file).pack(fill="x", pady=4)
        ttk.Label(tab, text="ENCRYPTED • Black & purple edition", style="Sub.TLabel").pack(anchor="w", pady=(14, 0))
        self.refresh_dashboard()

    def refresh_dashboard(self):
        if not hasattr(self, "dashboard_values"):
            return
        backup_count = 0
        try:
            backup_count = sum(1 for item in BACKUP_DIR.iterdir() if item.is_file())
        except OSError:
            pass
        counts = {
            "files": len(self.files),
            "games": len(self.games),
            "outfits": len(self.presets),
            "backups": backup_count,
        }
        for key, value in counts.items():
            self.dashboard_values[key].configure(text=str(value))

        recent = []
        try:
            recent.extend((item.stat().st_mtime, f"Backup created • {item.name}") for item in BACKUP_DIR.iterdir() if item.is_file())
        except OSError:
            pass
        for path in self.files:
            try:
                if path.is_file():
                    recent.append((path.stat().st_mtime, f"Save file loaded • {path.name}"))
            except OSError:
                pass
        for game in self.games:
            for raw in game.get("saves", []):
                try:
                    path = Path(raw)
                    if path.is_file():
                        recent.append((path.stat().st_mtime, f"{game.get('name', 'Game')} • {path.name}"))
                except (OSError, TypeError):
                    pass
        recent.sort(key=lambda item: item[0], reverse=True)
        self.activity_list.delete(0, tk.END)
        if not recent:
            self.activity_list.insert(tk.END, "No activity yet. Import a save or create a backup to get started.")
        else:
            for _, description in recent[:8]:
                self.activity_list.insert(tk.END, description)

    def build_files_tab(self):
        tab = self.files_tab
        ttk.Label(tab, text="Save File Manager", style="Title.TLabel").pack(anchor="w")
        ttk.Label(tab, text="Import a file to inspect its size and preview its first bytes.", style="Sub.TLabel").pack(anchor="w", pady=(3, 14))
        actions = ttk.Frame(tab)
        actions.pack(fill="x", pady=(0, 12))
        ttk.Button(actions, text="Import save file", style="Accent.TButton", command=self.import_files).pack(side="left")
        ttk.Button(actions, text="Create backup", command=self.backup_selected).pack(side="left", padx=8)
        ttk.Button(actions, text="Export copy", command=self.export_selected).pack(side="left")
        self.file_tree = ttk.Treeview(tab, columns=("size", "modified"), show="headings", height=7)
        self.file_tree.heading("size", text="Size")
        self.file_tree.heading("modified", text="Last modified")
        self.file_tree.column("size", width=120)
        self.file_tree.column("modified", width=190)
        self.file_tree.pack(fill="x")
        self.file_tree.bind("<<TreeviewSelect>>", self.preview_selected)
        ttk.Label(tab, text="Read-only hex preview", style="Sub.TLabel").pack(anchor="w", pady=(16, 6))
        self.hex_text = tk.Text(tab, height=12, bg="#08050D", fg="#CFA8FF", insertbackground="white", font=("Consolas", 10), relief="flat", padx=12, pady=10)
        self.hex_text.pack(fill="both", expand=True)
        self.hex_text.insert("1.0", "Import a file to see a read-only preview.")
        self.hex_text.configure(state="disabled")


    def load_games(self):
        try:
            if GAME_FILE.exists():
                data = json.loads(GAME_FILE.read_text(encoding="utf-8"))
                return data if isinstance(data, list) else []
        except (OSError, json.JSONDecodeError):
            messagebox.showwarning(APP_NAME, "Could not read the game library. A fresh library will be used.")
        return []

    def write_games(self):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        GAME_FILE.write_text(json.dumps(self.games, indent=2), encoding="utf-8")

    def build_games_tab(self):
        tab = self.games_tab
        ttk.Label(tab, text="PS5 Game Library", style="Title.TLabel").pack(anchor="w")
        ttk.Label(tab, text="Organize games and link save files without moving or changing them.", style="Sub.TLabel").pack(anchor="w", pady=(3, 14))
        actions = ttk.Frame(tab)
        actions.pack(fill="x", pady=(0, 12))
        ttk.Button(actions, text="Add game", style="Accent.TButton", command=self.add_game).pack(side="left")
        ttk.Button(actions, text="Link save files", command=self.link_game_saves).pack(side="left", padx=8)
        ttk.Button(actions, text="Remove game", command=self.remove_game).pack(side="left")
        ttk.Button(actions, text="Set cover image", command=self.set_game_cover).pack(side="left", padx=8)
        ttk.Button(actions, text="Remove cover", command=self.remove_game_cover).pack(side="left")
        self.game_cover_images = {}
        self.game_tree = ttk.Treeview(tab, columns=("saves", "notes"), show="tree headings", height=12)
        self.game_tree.heading("#0", text="Game")
        self.game_tree.heading("saves", text="Linked saves")
        self.game_tree.heading("notes", text="Notes")
        self.game_tree.column("#0", width=320)
        self.game_tree.column("saves", width=110, anchor="center")
        self.game_tree.column("notes", width=430)
        self.game_tree.pack(fill="both", expand=True)
        self.game_tree.bind("<Double-1>", lambda event: self.open_game_profile())
        ttk.Button(tab, text="Open game profile", style="Accent.TButton", command=self.open_game_profile).pack(anchor="e", pady=(10, 0))
        self.refresh_games()
        ttk.Label(tab, text="Saved locally in Documents/SAVEHEX/game_library.json.", style="Sub.TLabel").pack(anchor="w", pady=(10, 0))

    def refresh_games(self):
        if not hasattr(self, "game_tree"):
            return
        for item in self.game_tree.get_children():
            self.game_tree.delete(item)
        for index, game in enumerate(self.games):
            image = self.load_game_cover(game.get("cover"))
            if image is not None:
                self.game_cover_images[index] = image
            self.game_tree.insert("", tk.END, iid=str(index), text=game.get("name", "Unnamed game"),
                                  image=image if image is not None else "",
                                  values=(len(game.get("saves", [])), game.get("notes", "")))

    def load_game_cover(self, raw_path):
        if not raw_path:
            return None
        path = Path(raw_path)
        if not path.is_file():
            return None
        try:
            image = tk.PhotoImage(file=str(path))
            width, height = image.width(), image.height()
            scale = max(1, (width + 79) // 80, (height + 59) // 60)
            if scale > 1:
                image = image.subsample(scale, scale)
            return image
        except (tk.TclError, OSError):
            return None

    def set_game_cover(self):
        index = self.selected_game_index()
        if index is None:
            return
        selected = filedialog.askopenfilename(
            title="Choose a game cover image",
            filetypes=[("PNG and GIF images", "*.png *.gif"), ("PNG images", "*.png"), ("GIF images", "*.gif")]
        )
        if not selected:
            return
        image = self.load_game_cover(selected)
        if image is None:
            messagebox.showerror("Game cover", "That image could not be opened. Please choose a PNG or GIF image.")
            return
        self.games[index]["cover"] = selected
        self.write_games()
        self.refresh_games()
        self.refresh_dashboard()

    def remove_game_cover(self):
        index = self.selected_game_index()
        if index is None:
            return
        self.games[index].pop("cover", None)
        self.write_games()
        self.refresh_games()
        self.refresh_dashboard()

    def add_game(self):
        dialog = tk.Toplevel(self)
        dialog.title("Add game")
        dialog.transient(self)
        dialog.grab_set()
        frame = ttk.Frame(dialog, padding=18)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Game title").pack(anchor="w")
        name_var = tk.StringVar()
        entry = ttk.Entry(frame, textvariable=name_var, width=42)
        entry.pack(fill="x", pady=(3, 10))
        ttk.Label(frame, text="Notes (optional)").pack(anchor="w")
        notes_var = tk.StringVar()
        ttk.Entry(frame, textvariable=notes_var, width=42).pack(fill="x", pady=(3, 12))
        def save_game():
            name = name_var.get().strip()
            if not name:
                messagebox.showinfo("Game Library", "Enter a game title.", parent=dialog)
                return
            if any(g.get("name", "").casefold() == name.casefold() for g in self.games):
                messagebox.showinfo("Game Library", "That game is already in your library.", parent=dialog)
                return
            self.games.append({"name": name, "notes": notes_var.get().strip(), "saves": []})
            self.write_games()
            self.refresh_games()
            self.refresh_dashboard()
            dialog.destroy()
        ttk.Button(frame, text="Add to library", style="Accent.TButton", command=save_game).pack(fill="x")
        entry.focus_set()
        dialog.bind("<Return>", lambda event: save_game())

    def selected_game_index(self):
        selection = self.game_tree.selection()
        if not selection:
            messagebox.showinfo("Game Library", "Select a game first.")
            return None
        return int(selection[0])

    def link_game_saves(self):
        index = self.selected_game_index()
        if index is None:
            return
        paths = filedialog.askopenfilenames(title="Choose save files to link")
        if not paths:
            return
        game = self.games[index]
        existing = set(game.get("saves", []))
        for path in paths:
            if path not in existing:
                game.setdefault("saves", []).append(path)
        self.write_games()
        self.refresh_games()
        self.refresh_dashboard()
        messagebox.showinfo("Game Library", "Selected files linked. Files were not moved or modified.")


    def open_game_profile(self):
        index = self.selected_game_index()
        if index is None:
            return
        game = self.games[index]
        window = tk.Toplevel(self)
        window.title(f"{APP_NAME} | " + game.get("name", "Game profile"))
        window.geometry("820x480")
        window.minsize(650, 360)
        frame = ttk.Frame(window, padding=18)
        frame.pack(fill="both", expand=True)
        cover = self.load_game_cover(game.get("cover"))
        if cover is not None:
            cover_header = ttk.Frame(frame, style="Panel.TFrame", padding=10)
            cover_header.pack(fill="x", pady=(0, 10))
            ttk.Label(cover_header, image=cover, background="#15101F").pack(side="left", padx=(0, 12))
            ttk.Label(cover_header, text=game.get("name", "Game profile"), style="Title.TLabel").pack(side="left")
            window.game_cover_image = cover
        else:
            ttk.Label(frame, text=game.get("name", "Game profile"), style="Title.TLabel").pack(anchor="w")
        ttk.Label(frame, text="Linked save files • original files are never changed by these actions", style="Sub.TLabel").pack(anchor="w", pady=(3, 12))
        tree = ttk.Treeview(frame, columns=("size", "modified", "status"), show="tree headings")
        tree.heading("#0", text="Save file")
        tree.heading("size", text="Size")
        tree.heading("modified", text="Last modified")
        tree.heading("status", text="Status")
        tree.column("#0", width=260)
        tree.column("size", width=110)
        tree.column("modified", width=160)
        tree.column("status", width=100)
        tree.pack(fill="both", expand=True)
        def refresh():
            for item in tree.get_children():
                tree.delete(item)
            for i, raw in enumerate(game.get("saves", [])):
                path = Path(raw)
                if path.is_file():
                    stat = path.stat()
                    size = f"{stat.st_size:,} bytes"
                    modified = datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M")
                    status = "Available"
                else:
                    size, modified, status = "—", "—", "Not found"
                tree.insert("", tk.END, iid=str(i), text=path.name or raw, values=(size, modified, status))
        def selected_file():
            choice = tree.selection()
            if not choice:
                messagebox.showinfo("Game Profile", "Select a save file first.", parent=window)
                return None
            raw = game.get("saves", [])[int(choice[0])]
            path = Path(raw)
            if not path.is_file():
                messagebox.showerror("Game Profile", "That linked file cannot be found. You can unlink it and link the correct file again.", parent=window)
                return None
            return path
        def backup_file():
            path = selected_file()
            if path is None:
                return
            try:
                BACKUP_DIR.mkdir(parents=True, exist_ok=True)
                stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                target = BACKUP_DIR / f"{path.stem}_{stamp}{path.suffix}.backup"
                shutil.copy2(path, target)
                messagebox.showinfo("Backup created", f"Backup saved to:\n{target}", parent=window)
            except OSError as exc:
                messagebox.showerror("Backup error", str(exc), parent=window)
        def export_file():
            path = selected_file()
            if path is None:
                return
            target = filedialog.asksaveasfilename(parent=window, initialfile=path.name, title="Export save copy")
            if not target:
                return
            try:
                shutil.copy2(path, target)
                messagebox.showinfo("Export complete", f"Copy exported to:\n{target}", parent=window)
            except OSError as exc:
                messagebox.showerror("Export error", str(exc), parent=window)
        def unlink_file():
            choice = tree.selection()
            if not choice:
                messagebox.showinfo("Game Profile", "Select a save file first.", parent=window)
                return
            if messagebox.askyesno("Unlink save", "Remove this file from the game profile? The actual file will not be deleted.", parent=window):
                del game["saves"][int(choice[0])]
                self.write_games()
                self.refresh_games()
                refresh()
        buttons = ttk.Frame(frame)
        buttons.pack(fill="x", pady=(12, 0))
        ttk.Button(buttons, text="Create backup", style="Accent.TButton", command=backup_file).pack(side="left")
        ttk.Button(buttons, text="Export copy", command=export_file).pack(side="left", padx=8)
        ttk.Button(buttons, text="Unlink file", command=unlink_file).pack(side="left")
        ttk.Button(buttons, text="Refresh", command=refresh).pack(side="right")
        refresh()

    def remove_game(self):
        index = self.selected_game_index()
        if index is None:
            return
        game = self.games[index]
        if messagebox.askyesno("Remove game", "Remove this game from the library? Files on disk will not be deleted."):
            del self.games[index]
            self.write_games()
            self.refresh_games()
            self.refresh_dashboard()

    def build_outfit_tab(self):
        tab = self.outfit_tab
        ttk.Label(tab, text="GTA Outfit Preset Maker", style="Title.TLabel").pack(anchor="w")
        ttk.Label(tab, text="Plan and save outfit combinations locally. Presets do not inject items into GTA or edit console saves.", style="Sub.TLabel").pack(anchor="w", pady=(3, 14))
        body = ttk.Frame(tab)
        body.pack(fill="both", expand=True)
        left = ttk.Frame(body, style="Panel.TFrame", padding=14)
        left.pack(side="left", fill="y", padx=(0, 14))
        right = ttk.Frame(body, style="Panel.TFrame", padding=14)
        right.pack(side="left", fill="both", expand=True)
        ttk.Label(left, text="Outfit details").pack(anchor="w", pady=(0, 8))
        ttk.Label(left, text="Preset name").pack(anchor="w")
        self.outfit_name = tk.StringVar()
        ttk.Entry(left, textvariable=self.outfit_name, width=30).pack(fill="x", pady=(3, 10))
        self.category_vars = {}
        for category in CATEGORIES:
            ttk.Label(left, text=category).pack(anchor="w")
            var = tk.StringVar()
            self.category_vars[category] = var
            ttk.Entry(left, textvariable=var, width=30).pack(fill="x", pady=(2, 7))
        ttk.Label(left, text="Notes").pack(anchor="w")
        self.notes = tk.Text(left, width=30, height=4, bg="#08050D", fg="#F1EAFB", insertbackground="white", relief="flat")
        self.notes.pack(fill="x", pady=(3, 10))
        ttk.Button(left, text="Save outfit preset", style="Accent.TButton", command=self.save_preset).pack(fill="x")
        ttk.Button(left, text="Clear fields", command=self.clear_outfit_fields).pack(fill="x", pady=(7, 0))
        ttk.Label(right, text="Saved presets").pack(anchor="w", pady=(0, 8))
        self.preset_list = tk.Listbox(right, bg="#08050D", fg="#F1EAFB", selectbackground="#8B3DFF", relief="flat", font=("Segoe UI", 10), height=9)
        self.preset_list.pack(fill="x")
        self.refresh_presets()
        buttons = ttk.Frame(right, style="Panel.TFrame")
        buttons.pack(fill="x", pady=10)
        ttk.Button(buttons, text="Load selected", command=self.load_selected_preset).pack(side="left")
        ttk.Button(buttons, text="Delete selected", command=self.delete_selected_preset).pack(side="left", padx=8)
        ttk.Label(right, text="Presets are stored in Documents/SAVEHEX/outfit_presets.json", style="Sub.TLabel").pack(anchor="w", pady=(8, 0))




    def build_compare_tab(self):
        tab = self.compare_tab
        ttk.Label(tab, text="Save Compare", style="Title.TLabel").pack(anchor="w")
        ttk.Label(tab, text="Compare two files without changing either original. Differences are shown by byte offset.", style="Sub.TLabel").pack(anchor="w", pady=(3, 12))
        actions = ttk.Frame(tab)
        actions.pack(fill="x", pady=(0, 10))
        ttk.Button(actions, text="Choose first file", style="Accent.TButton", command=self.choose_compare_first).pack(side="left")
        ttk.Button(actions, text="Choose second file", command=self.choose_compare_second).pack(side="left", padx=8)
        ttk.Button(actions, text="Compare files", style="Accent.TButton", command=self.run_compare).pack(side="left")
        self.compare_first = None
        self.compare_second = None
        self.compare_first_label = ttk.Label(tab, text="First: not selected", style="Sub.TLabel")
        self.compare_first_label.pack(anchor="w", pady=2)
        self.compare_second_label = ttk.Label(tab, text="Second: not selected", style="Sub.TLabel")
        self.compare_second_label.pack(anchor="w", pady=2)
        self.compare_report = tk.Text(tab, bg="#08050D", fg="#E8D9F7", insertbackground="white", font=("Consolas", 9), relief="flat", padx=12, pady=10, wrap="none")
        self.compare_report.pack(fill="both", expand=True, pady=(10, 0))
        self.compare_report.insert("1.0", "Choose two files, then select Compare files. The comparison is read-only.")
        self.compare_report.configure(state="disabled")

    def choose_compare_first(self):
        selected = filedialog.askopenfilename(title="Choose the first file to compare")
        if selected:
            self.compare_first = Path(selected)
            self.compare_first_label.configure(text=f"First: {self.compare_first}")

    def choose_compare_second(self):
        selected = filedialog.askopenfilename(title="Choose the second file to compare")
        if selected:
            self.compare_second = Path(selected)
            self.compare_second_label.configure(text=f"Second: {self.compare_second}")

    def run_compare(self):
        if self.compare_first is None or self.compare_second is None:
            messagebox.showinfo("Save Compare", "Choose both files first.")
            return
        if not self.compare_first.is_file() or not self.compare_second.is_file():
            messagebox.showerror("Save Compare", "One of the selected files can no longer be found.")
            return
        differences = []
        total_differences = 0
        offset = 0
        try:
            with self.compare_first.open("rb") as first, self.compare_second.open("rb") as second:
                while True:
                    block_a = first.read(65536)
                    block_b = second.read(65536)
                    if not block_a and not block_b:
                        break
                    shared = min(len(block_a), len(block_b))
                    if block_a[:shared] != block_b[:shared]:
                        for index in range(shared):
                            if block_a[index] != block_b[index]:
                                total_differences += 1
                                if len(differences) < 200:
                                    differences.append((offset + index, block_a[index], block_b[index]))
                    if len(block_a) > shared:
                        for index in range(shared, len(block_a)):
                            total_differences += 1
                            if len(differences) < 200:
                                differences.append((offset + index, block_a[index], None))
                    if len(block_b) > shared:
                        for index in range(shared, len(block_b)):
                            total_differences += 1
                            if len(differences) < 200:
                                differences.append((offset + index, None, block_b[index]))
                    offset += max(len(block_a), len(block_b))
            size_a = self.compare_first.stat().st_size
            size_b = self.compare_second.stat().st_size
            lines = [
                "ENCRYPTED FILE COMPARISON (READ-ONLY)",
                "====================================",
                "",
                f"First file:  {self.compare_first}",
                f"Second file: {self.compare_second}",
                f"First size:  {size_a:,} bytes",
                f"Second size: {size_b:,} bytes",
                f"Size change: {size_b - size_a:+,} bytes",
                f"Different byte positions: {total_differences:,}",
                "",
                "DIFFERENCES (offsets are hexadecimal)",
                "--------------------------------------",
            ]
            if total_differences == 0:
                lines.append("The files are identical byte-for-byte.")
            else:
                lines.append("Offset       First   Second")
                for position, value_a, value_b in differences:
                    a_text = "--" if value_a is None else f"{value_a:02X}"
                    b_text = "--" if value_b is None else f"{value_b:02X}"
                    lines.append(f"0x{position:08X}   {a_text:>5}   {b_text:>6}")
                if total_differences > len(differences):
                    lines.extend(["", f"Showing first {len(differences)} differences of {total_differences:,} total."])
            lines.extend(["", "Neither source file was modified. This comparison does not decrypt or validate PS5 save data."])
            self.compare_report.configure(state="normal")
            self.compare_report.delete("1.0", tk.END)
            self.compare_report.insert("1.0", "\n".join(lines))
            self.compare_report.configure(state="disabled")
        except OSError as exc:
            messagebox.showerror("Save Compare", f"Could not compare files: {exc}")

    def build_analyzer_tab(self):
        tab = self.analyzer_tab
        ttk.Label(tab, text="Save Analyzer", style="Title.TLabel").pack(anchor="w")
        ttk.Label(tab, text="Read-only file inspection: identify basic file properties, byte patterns, and a SHA-256 fingerprint.", style="Sub.TLabel").pack(anchor="w", pady=(3, 12))
        actions = ttk.Frame(tab)
        actions.pack(fill="x", pady=(0, 10))
        ttk.Button(actions, text="Analyze a file", style="Accent.TButton", command=self.analyze_file).pack(side="left")
        ttk.Button(actions, text="Analyze selected save", command=self.analyze_selected_file).pack(side="left", padx=8)
        self.analyzer_report = tk.Text(tab, bg="#08050D", fg="#E8D9F7", insertbackground="white", font=("Consolas", 10), relief="flat", padx=12, pady=10, wrap="word")
        self.analyzer_report.pack(fill="both", expand=True)
        self.analyzer_report.insert("1.0", "Choose a file to generate a read-only report. No file contents will be changed.")
        self.analyzer_report.configure(state="disabled")

    def analyze_selected_file(self):
        path = self.selected_path()
        if path is not None:
            self.run_file_analysis(path)

    def analyze_file(self):
        selected = filedialog.askopenfilename(title="Choose a file to analyze")
        if selected:
            self.run_file_analysis(Path(selected))

    def run_file_analysis(self, path):
        try:
            stat = path.stat()
            sample_limit = 1024 * 1024
            with path.open("rb") as sample_source:
                sample = sample_source.read(sample_limit)
            total = stat.st_size
            null_count = sample.count(0)
            printable_count = sum(1 for b in sample if b in (9, 10, 13) or 32 <= b < 127)
            unique_count = len(set(sample))
            digest = hashlib.sha256()
            with path.open("rb") as source:
                for chunk in iter(lambda: source.read(1024 * 1024), b""):
                    digest.update(chunk)
            header = " ".join(f"{b:02X}" for b in sample[:32]) or "(empty file)"
            sample_size = len(sample)
            printable_pct = (printable_count / sample_size * 100) if sample_size else 0
            null_pct = (null_count / sample_size * 100) if sample_size else 0
            classification = "Mostly readable text" if printable_pct >= 80 else "Binary or mixed data"
            report = (
                "ENCRYPTED FILE ANALYSIS (READ-ONLY)\n"
                "================================\n\n"
                f"File: {path.name}\n"
                f"Location: {path}\n"
                f"Extension: {path.suffix.lower() or '(none)'}\n"
                f"File size: {total:,} bytes ({total / 1024:.2f} KB)\n"
                f"Last modified: {datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')}\n\n"
                "BYTE PROFILE (first 1 MB maximum)\n"
                "---------------------------------\n"
                f"Analyzed sample: {sample_size:,} bytes\n"
                f"Unique byte values: {unique_count} / 256\n"
                f"Zero-byte frequency: {null_pct:.2f}%\n"
                f"Printable-character frequency: {printable_pct:.2f}%\n"
                f"Basic classification: {classification}\n\n"
                f"First 32 bytes: {header}\n\n"
                f"SHA-256: {digest.hexdigest()}\n\n"
                "NOTES\n"
                "-----\n"
                "This report describes general file properties only. It does not identify or decrypt PS5 save structures, "
                "verify console signatures, or guarantee that a file can be edited or restored. The source file was not modified."
            )
            self.analyzer_report.configure(state="normal")
            self.analyzer_report.delete("1.0", tk.END)
            self.analyzer_report.insert("1.0", report)
            self.analyzer_report.configure(state="disabled")
        except OSError as exc:
            messagebox.showerror("Save Analyzer", f"Could not analyze this file: {exc}")

    def build_hex_tab(self):
        tab = self.hex_tab
        ttk.Label(tab, text="Advanced Hex Editor", style="Title.TLabel").pack(anchor="w")
        ttk.Label(tab, text="Inspect bytes, search hex patterns, and change individual bytes in a separate output copy.", style="Sub.TLabel").pack(anchor="w", pady=(3, 12))
        toolbar = ttk.Frame(tab)
        toolbar.pack(fill="x", pady=(0, 10))
        ttk.Button(toolbar, text="Open file", style="Accent.TButton", command=self.hex_open_file).pack(side="left")
        self.hex_file_label = ttk.Label(toolbar, text="No file loaded", style="Sub.TLabel")
        self.hex_file_label.pack(side="left", padx=10)
        searchbar = ttk.Frame(tab)
        searchbar.pack(fill="x", pady=(0, 8))
        ttk.Label(searchbar, text="Find hex bytes").pack(side="left")
        self.hex_search_var = tk.StringVar()
        ttk.Entry(searchbar, textvariable=self.hex_search_var, width=24).pack(side="left", padx=6)
        ttk.Button(searchbar, text="Find first match", command=self.hex_find_pattern).pack(side="left")
        editbar = ttk.Frame(tab)
        editbar.pack(fill="x", pady=(0, 10))
        ttk.Label(editbar, text="Offset (hex)").pack(side="left")
        self.hex_offset_var = tk.StringVar()
        ttk.Entry(editbar, textvariable=self.hex_offset_var, width=12).pack(side="left", padx=6)
        ttk.Label(editbar, text="New byte (00–FF)").pack(side="left", padx=(8, 0))
        self.hex_byte_var = tk.StringVar()
        ttk.Entry(editbar, textvariable=self.hex_byte_var, width=8).pack(side="left", padx=6)
        ttk.Button(editbar, text="Change byte", command=self.hex_change_byte).pack(side="left")
        ttk.Button(editbar, text="Save as new copy", style="Accent.TButton", command=self.hex_save_copy).pack(side="right")
        self.hex_status = ttk.Label(tab, text="Open a file to begin. Preview shows the first 4 KB; search scans the full file.", style="Sub.TLabel")
        self.hex_status.pack(anchor="w", pady=(0, 6))
        self.hex_editor = tk.Text(tab, bg="#08050D", fg="#CFA8FF", insertbackground="white", font=("Consolas", 9), relief="flat", padx=10, pady=8, wrap="none")
        self.hex_editor.pack(fill="both", expand=True)
        self.hex_editor.insert("1.0", "Open a file to display its hex and ASCII view.")
        self.hex_editor.configure(state="disabled")
        self.hex_source_path = None
        self.hex_data = None

    def hex_render(self):
        if self.hex_data is None:
            return
        preview = self.hex_data[:4096]
        rows = []
        for offset in range(0, len(preview), 16):
            chunk = preview[offset:offset + 16]
            hex_part = " ".join(f"{value:02X}" for value in chunk)
            ascii_part = "".join(chr(value) if 32 <= value < 127 else "." for value in chunk)
            rows.append(f"{offset:08X}  {hex_part:<47}  {ascii_part}")
        if len(self.hex_data) > 4096:
            rows.append("")
            rows.append(f"... preview limited to 4 KB; full file is {len(self.hex_data):,} bytes.")
        self.hex_editor.configure(state="normal")
        self.hex_editor.delete("1.0", tk.END)
        self.hex_editor.insert("1.0", "\n".join(rows) or "(empty file)")
        self.hex_editor.configure(state="disabled")

    def hex_open_file(self):
        selected = filedialog.askopenfilename(title="Open a file in the hex editor")
        if not selected:
            return
        try:
            path = Path(selected)
            data = path.read_bytes()
            self.hex_source_path = path
            self.hex_data = bytearray(data)
            self.hex_file_label.configure(text=path.name)
            self.hex_status.configure(text=f"Loaded {len(data):,} bytes. Changes remain in memory until you save a separate copy.")
            self.hex_render()
        except OSError as exc:
            messagebox.showerror("Hex Editor", str(exc))

    def hex_find_pattern(self):
        if self.hex_data is None:
            messagebox.showinfo("Hex Editor", "Open a file first.")
            return
        raw = self.hex_search_var.get().strip()
        try:
            pattern = bytes.fromhex(raw)
        except ValueError:
            messagebox.showerror("Hex search", "Enter hex bytes separated by spaces, such as DE AD BE EF.")
            return
        if not pattern:
            messagebox.showinfo("Hex search", "Enter a byte pattern to find.")
            return
        offset = self.hex_data.find(pattern)
        if offset < 0:
            self.hex_status.configure(text="Pattern not found.")
        else:
            self.hex_offset_var.set(f"{offset:X}")
            self.hex_status.configure(text=f"First match found at offset 0x{offset:X} ({offset} decimal).")
            if offset >= 4096:
                self.hex_status.configure(text=f"Match at 0x{offset:X}; it is outside the 4 KB preview. You can still edit it using the offset field.")

    def hex_change_byte(self):
        if self.hex_data is None:
            messagebox.showinfo("Hex Editor", "Open a file first.")
            return
        try:
            offset = int(self.hex_offset_var.get().strip(), 16)
            value = int(self.hex_byte_var.get().strip(), 16)
            if offset < 0 or offset >= len(self.hex_data):
                raise ValueError("Offset is outside the file.")
            if value < 0 or value > 255:
                raise ValueError("A byte must be between 00 and FF.")
        except ValueError as exc:
            messagebox.showerror("Hex Editor", f"Check the offset and byte value. {exc}")
            return
        self.hex_data[offset] = value
        self.hex_status.configure(text=f"Changed in memory: offset 0x{offset:X} is now {value:02X}. Save as a new copy to keep it.")
        self.hex_render()

    def hex_save_copy(self):
        if self.hex_data is None or self.hex_source_path is None:
            messagebox.showinfo("Hex Editor", "Open a file first.")
            return
        target = filedialog.asksaveasfilename(title="Save edited file as a new copy", initialfile=f"{self.hex_source_path.stem}_edited{self.hex_source_path.suffix}")
        if not target:
            return
        target_path = Path(target)
        try:
            if target_path.resolve() == self.hex_source_path.resolve():
                messagebox.showerror("Hex Editor", "Choose a different filename. The original file cannot be overwritten.")
                return
            BACKUP_DIR.mkdir(parents=True, exist_ok=True)
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup = BACKUP_DIR / f"{self.hex_source_path.name}_{stamp}.backup"
            shutil.copy2(self.hex_source_path, backup)
            target_path.write_bytes(self.hex_data)
            self.hex_status.configure(text=f"Saved new copy. Original backup created at {backup}")
            messagebox.showinfo("Hex Editor", f"Edited copy saved to:\n{target_path}\n\nOriginal backup:\n{backup}\n\nThis does not decrypt or re-sign PS5 saves.")
        except OSError as exc:
            messagebox.showerror("Hex Editor", str(exc))

    def load_presets(self):
        try:
            if PRESET_FILE.exists():
                data = json.loads(PRESET_FILE.read_text(encoding="utf-8"))
                return data if isinstance(data, list) else []
        except (OSError, json.JSONDecodeError):
            messagebox.showwarning("ENCRYPTED", "Could not read the outfit preset file. A fresh list will be used.")
        return []

    def write_presets(self):
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        PRESET_FILE.write_text(json.dumps(self.presets, indent=2), encoding="utf-8")

    def refresh_presets(self):
        self.preset_list.delete(0, tk.END)
        for preset in self.presets:
            self.preset_list.insert(tk.END, preset.get("name", "Unnamed outfit"))

    def save_preset(self):
        name = self.outfit_name.get().strip()
        if not name:
            messagebox.showinfo("Outfit Maker", "Enter an outfit name first.")
            return
        preset = {"name": name, "items": {k: v.get().strip() for k, v in self.category_vars.items()}, "notes": self.notes.get("1.0", tk.END).strip()}
        self.presets.append(preset)
        self.write_presets()
        self.refresh_presets()
        self.refresh_dashboard()
        self.preset_list.selection_clear(0, tk.END)
        self.preset_list.selection_set(tk.END)
        messagebox.showinfo("Outfit Maker", "Outfit preset saved.")

    def load_selected_preset(self):
        selection = self.preset_list.curselection()
        if not selection:
            messagebox.showinfo("Outfit Maker", "Choose a preset first.")
            return
        preset = self.presets[selection[0]]
        self.outfit_name.set(preset.get("name", ""))
        items = preset.get("items", {})
        for category, var in self.category_vars.items():
            var.set(items.get(category, ""))
        self.notes.delete("1.0", tk.END)
        self.notes.insert("1.0", preset.get("notes", ""))

    def delete_selected_preset(self):
        selection = self.preset_list.curselection()
        if not selection:
            messagebox.showinfo("Outfit Maker", "Choose a preset first.")
            return
        index = selection[0]
        if messagebox.askyesno("Delete preset", "Delete the selected outfit preset?"):
            del self.presets[index]
            self.write_presets()
            self.refresh_presets()
            self.refresh_dashboard()

    def clear_outfit_fields(self):
        self.outfit_name.set("")
        for var in self.category_vars.values():
            var.set("")
        self.notes.delete("1.0", tk.END)

    def import_files(self):
        paths = filedialog.askopenfilenames(title="Select save files")
        for item in paths:
            path = Path(item)
            if path not in self.files:
                self.files.append(path)
                stat = path.stat()
                self.file_tree.insert("", tk.END, iid=str(len(self.files)-1), text=path.name, values=(f"{stat.st_size:,} bytes", datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M")))
        if paths:
            self.refresh_dashboard()
            self.file_tree["show"] = "tree headings"
            self.file_tree.heading("#0", text="File")

    def selected_path(self):
        selection = self.file_tree.selection()
        if not selection:
            messagebox.showinfo("Save Manager", "Select a file first.")
            return None
        return self.files[int(selection[0])]

    def preview_selected(self, _event=None):
        path = self.selected_path()
        if path is None:
            return
        try:
            data = path.read_bytes()[:256]
            lines = []
            for offset in range(0, len(data), 16):
                chunk = data[offset:offset+16]
                hex_part = " ".join(f"{b:02X}" for b in chunk)
                ascii_part = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
                lines.append(f"{offset:08X}  {hex_part:<47}  {ascii_part}")
            self.hex_text.configure(state="normal")
            self.hex_text.delete("1.0", tk.END)
            self.hex_text.insert("1.0", "\n".join(lines) or "(empty file)")
            self.hex_text.configure(state="disabled")
        except OSError as exc:
            messagebox.showerror("Preview error", str(exc))

    def backup_selected(self):
        path = self.selected_path()
        if path is None:
            return
        try:
            BACKUP_DIR.mkdir(parents=True, exist_ok=True)
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            target = BACKUP_DIR / f"{path.stem}_{stamp}{path.suffix}.backup"
            shutil.copy2(path, target)
            self.refresh_dashboard()
            messagebox.showinfo("Backup created", f"Backup saved to:\n{target}")
        except OSError as exc:
            messagebox.showerror("Backup error", str(exc))

    def export_selected(self):
        path = self.selected_path()
        if path is None:
            return
        target = filedialog.asksaveasfilename(initialfile=path.name, title="Export a copy")
        if not target:
            return
        try:
            shutil.copy2(path, target)
            messagebox.showinfo("Export complete", f"Copy exported to:\n{target}")
        except OSError as exc:
            messagebox.showerror("Export error", str(exc))

if __name__ == "__main__":
    SaveHexApp().mainloop()
