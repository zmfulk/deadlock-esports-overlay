import asyncio
import json
import threading
import tkinter as tk
from tkinter import ttk, filedialog
import os 
import websockets
import shutil
import http.server
import socketserver
import sys
from tkinter import colorchooser

def get_base_dir():
    if getattr(sys, 'frozen', False):
        return os.path.dirname(sys.executable)
    else:
        return os.path.dirname(os.path.abspath(__file__))

BASE_DIR = get_base_dir()
SAVE_FILE = os.path.join(BASE_DIR, "deadlock_draft_state.json")

# Static list of Deadlock Heroes
HERO_LIST = [
    "None", "Abrams", "Apollo", "Baba", "Billy", "Bebop", "Calico", "Celeste", 
    "Deadman Danny", "The Doorman", "Drifter", "Dynamo", "Graves", "Grey Talon", "Haze", 
    "Holliday", "Infernus", "Ivy", "Kelvin", "Lady Geist", "Lash", "McGinnis", 
    "Mina", "Mirage", "Mo & Krill", "Nurse Harrow", "Paige", "Paradox", "Pocket", 
    "Rat King", "Rem", "Seven", "Shiv", "Silver", "Sinclair", "Solomon", "Venator",
    "Victor", "Vindicta", "Violet", "Viscous", "Vyper", "Warden", "Wraith", "Yamato"
]

default_state = {
    "patch": "Week 1",
    "sponsor": "College Deadlock",
    "sponsor_logo": "collegedeadlock.png",
    "match_format": "Best of 2",
    
    "team1": {
        "name": "PFW",
        "logo": "",
        "score": 0,
        "color": "#4080ff",
        "use_hero_names": False,
        "players": ["Player 1", "Player 2", "Player 3", "Player 4", "Player 5", "Player 6"],
        "picks": ["None", "None", "None", "None", "None", "None"],
        "bans": ["None", "None"]
    },
    "team2": {
        "name": "OPP",
        "logo": "",
        "score": 0,
        "color": "#ffb840",
        "use_hero_names": False,
        "players": ["Player 1", "Player 2", "Player 3", "Player 4", "Player 5", "Player 6"],
        "picks": ["None", "None", "None", "None", "None", "None"],
        "bans": ["None", "None"]
    }
}

def load_state():
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r") as f:
                saved_state = json.load(f)
                for key in default_state:
                    if key not in saved_state:
                        saved_state[key] = default_state[key]
                return saved_state
        except Exception as e:
            print(f"Error reading save file: {e}")
    return default_state

state = load_state()

connected_clients = set()
server_loop = None

async def handler(websocket):
    connected_clients.add(websocket)
    await websocket.send(json.dumps(state))
    try:
        await websocket.wait_closed()
    finally:
        connected_clients.remove(websocket)

async def broadcast_state():
    if connected_clients:
        message = json.dumps(state)
        await asyncio.gather(*[client.send(message) for client in connected_clients])

def trigger_broadcast():
    if server_loop and server_loop.is_running():
        asyncio.run_coroutine_threadsafe(broadcast_state(), server_loop)

async def run_server():
    async with websockets.serve(handler, "localhost", 8765):
        await asyncio.Future() 

def start_server():
    global server_loop
    server_loop = asyncio.new_event_loop()
    asyncio.set_event_loop(server_loop)
    server_loop.run_until_complete(run_server())

def start_http_server():
    PORT = 8000
    os.chdir(BASE_DIR)
    Handler = http.server.SimpleHTTPRequestHandler
    with socketserver.TCPServer(("localhost", PORT), Handler) as httpd:
        print(f"Serving HTTP at http://localhost:{PORT}")
        httpd.serve_forever()

class SearchableDropdown(ttk.Frame):
    def __init__(self, parent, values, width=16, **kwargs):
        super().__init__(parent)
        self.values = values
        self.current_value = tk.StringVar(value="None")
        
        self.btn = ttk.Button(self, textvariable=self.current_value, width=width, command=self.open_popup)
        self.btn.pack(fill="both", expand=True)
        self.popup = None

    def set(self, value):
        self.current_value.set(value)

    def get(self):
        return self.current_value.get()
        
    def bind(self, sequence, func, add=None):
        self.btn.bind(sequence, func, add)
        
    def event_generate(self, sequence):
        self.btn.event_generate(sequence)

    def open_popup(self):
        if self.popup and self.popup.winfo_exists():
            return

        self.popup = tk.Toplevel(self)
        self.popup.wm_overrideredirect(True)
        self.popup.attributes('-topmost', True)
        
        x = self.winfo_rootx()
        y = self.winfo_rooty() + self.winfo_height()
        self.popup.geometry(f"{self.winfo_width() + 40}x200+{x}+{y}")

        search_var = tk.StringVar()
        search_entry = ttk.Entry(self.popup, textvariable=search_var)
        search_entry.pack(fill="x", padx=1, pady=1)
        search_entry.focus_set()

        list_frame = ttk.Frame(self.popup)
        list_frame.pack(fill="both", expand=True)
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")
        
        listbox = tk.Listbox(list_frame, yscrollcommand=scrollbar.set, selectmode="browse")
        listbox.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=listbox.yview)

        def update_list(*args):
            typed = search_var.get().lower()
            listbox.delete(0, tk.END)
            for item in self.values:
                if typed in item.lower():
                    listbox.insert(tk.END, item)
            if listbox.size() > 0:
                listbox.selection_set(0)

        update_list()
        search_var.trace_add("write", update_list)

        def make_selection(event=None):
            if listbox.curselection():
                self.set(listbox.get(listbox.curselection()[0]))
                self.event_generate("<<ComboboxSelected>>")
            if self.popup:
                self.popup.destroy()

        def check_focus():
            if self.popup and self.popup.winfo_exists():
                focus = self.popup.focus_get()
                if not focus or not str(focus).startswith(str(self.popup)):
                    self.popup.destroy()

        listbox.bind("<ButtonRelease-1>", make_selection)
        search_entry.bind("<Return>", make_selection)
        search_entry.bind("<Escape>", lambda e: self.popup.destroy() if self.popup else None)
        
        if self.popup:
            self.popup.bind("<FocusOut>", lambda e: self.after(100, check_focus))

class OverlayController(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Deadlock Broadcast Controller")

        icon_path = os.path.join(BASE_DIR, "gui_icon.ico")
        if os.path.exists(icon_path):
            self.iconbitmap(icon_path)
            
        self.geometry("950x800")
        self.configure(padx=10, pady=10)

        # --- GUI LAYOUT ---
        meta_frame = ttk.LabelFrame(self, text="Broadcast Match Info", padding=8)
        meta_frame.pack(fill="x", pady=5)

        ttk.Label(meta_frame, text="League/Match:").grid(row=0, column=0, padx=4, sticky="w")
        self.patch_entry = ttk.Entry(meta_frame, width=20)
        self.patch_entry.insert(0, state["patch"])
        self.patch_entry.grid(row=0, column=1, padx=4)

        ttk.Label(meta_frame, text="Sponsor/Bottom Text:").grid(row=0, column=2, padx=4, sticky="w")
        self.sponsor_entry = ttk.Entry(meta_frame, width=25)
        self.sponsor_entry.insert(0, state["sponsor"])
        self.sponsor_entry.grid(row=0, column=3, padx=4)

        # Row 1: Sponsor Logo & Match Format
        ttk.Label(meta_frame, text="Sponsor Logo:").grid(row=1, column=0, padx=4, sticky="w", pady=4)
        self.sponsor_logo_var = tk.StringVar(value=state.get("sponsor_logo") or "collegedeadlock.png")
        
        def browse_sponsor_logo():
            filename = filedialog.askopenfilename(
                title="Select Sponsor Logo",
                filetypes=[("Image Files", "*.png *.jpg *.jpeg *.webp *.svg")]
            )
            if filename:
                ext = os.path.splitext(filename)[1]
                local_name = f"center_sponsor_logo{ext}"
                dest_path = os.path.join(BASE_DIR, local_name)
                try:
                    shutil.copy(filename, dest_path)
                    self.sponsor_logo_var.set(local_name)  
                    self.push_updates()
                except Exception as e:
                    print(f"Failed to copy image: {e}")

        ttk.Button(meta_frame, textvariable=self.sponsor_logo_var, width=15, command=browse_sponsor_logo).grid(row=1, column=1, padx=4, sticky="w")

        ttk.Label(meta_frame, text="Match Format:").grid(row=1, column=2, padx=4, sticky="w")
        self.format_entry = ttk.Entry(meta_frame, width=25)
        self.format_entry.insert(0, state.get("match_format", "Best of 3"))
        self.format_entry.grid(row=1, column=3, padx=4)

        

        ttk.Button(
            meta_frame, text="Swap Teams ⇄", command=self.swap_teams
        ).grid(row=0, column=4, rowspan=3, padx=(20, 0), sticky="ns")

        teams_container = ttk.Frame(self)
        teams_container.pack(fill="both", expand=True, pady=5)

        self.team1_widgets = self._build_team_column(teams_container, "Team 1", "team1", 0)
        self.team2_widgets = self._build_team_column(teams_container, "Team 2", "team2", 1)

        broadcast_btn = tk.Button(
            self, text="BROADCAST UPDATE TO OVERLAY", command=self.push_updates,
            font=("Segoe UI", 10, "bold"), pady=5
        )
        broadcast_btn.pack(fill="x", pady=10)

    def _build_team_column(self, parent, title, side_key, column_idx):
        frame = ttk.LabelFrame(parent, text=title, padding=10)
        frame.grid(row=0, column=column_idx, sticky="nsew", padx=5)
        parent.grid_columnconfigure(column_idx, weight=1)

        info_frame = ttk.Frame(frame)
        info_frame.pack(fill="x", pady=2)

        ttk.Label(info_frame, text="Team Tag:").grid(row=0, column=0, sticky="w")
        team_name_entry = ttk.Entry(info_frame, width=12)
        team_name_entry.insert(0, state[side_key]["name"])
        team_name_entry.grid(row=0, column=1, padx=4, pady=2)

        ttk.Label(info_frame, text="Score:").grid(row=1, column=0, sticky="w")
        score_entry = ttk.Entry(info_frame, width=12)
        score_entry.insert(0, str(state[side_key]["score"]))
        score_entry.grid(row=1, column=1, padx=4, pady=2)

        ttk.Label(info_frame, text="Logo:").grid(row=2, column=0, sticky="w")
        logo_path_var = tk.StringVar(value=state[side_key].get("logo", ""))
        
        def browse_logo():
            filename = filedialog.askopenfilename(
                title="Select Team Logo",
                filetypes=[("Image Files", "*.png *.jpg *.jpeg *.webp *.svg")]
            )
            if filename:
                ext = os.path.splitext(filename)[1]
                local_name = f"{side_key}_logo{ext}"
                dest_path = os.path.join(BASE_DIR, local_name)
                
                try:
                    shutil.copy(filename, dest_path)
                    logo_path_var.set(local_name)  
                    self.push_updates()
                except Exception as e:
                    print(f"Failed to copy image: {e}")

        logo_btn = ttk.Button(info_frame, textvariable=logo_path_var, width=10, command=browse_logo)
        logo_btn.grid(row=2, column=1, padx=4, pady=2)

        ttk.Label(info_frame, text="Color:").grid(row=3, column=0, sticky="w")
        current_color = state[side_key].get("color", "#ffffff")
        color_var = tk.StringVar(value=current_color)

        def pick_color():
            color_code = colorchooser.askcolor(title="Choose Team Color", initialcolor=color_var.get())
            if color_code[1]: 
                color_var.set(color_code[1])
                color_btn.config(bg=color_code[1])
                self.push_updates()

        color_btn = tk.Button(info_frame, text="Select Color", bg=current_color, command=pick_color, width=10)
        color_btn.grid(row=3, column=1, padx=4, pady=2)

        # --- BANS (DYNAMIC) ---
        ban_frame = ttk.LabelFrame(frame, text="Hero Bans", padding=6)
        ban_frame.pack(fill="x", pady=6)

        ban_inner_frame = ttk.Frame(ban_frame)
        ban_inner_frame.pack(side="left", fill="x", expand=True)

        ban_ctrl_frame = ttk.Frame(ban_frame)
        ban_ctrl_frame.pack(side="right", padx=4)

        ban_combos = []

        def build_ban_ui():
            for widget in ban_inner_frame.winfo_children():
                widget.destroy()
            ban_combos.clear()
            
            bans_list = state[side_key].get("bans", ["None", "None"])
            for i, ban_val in enumerate(bans_list):
                cb = SearchableDropdown(ban_inner_frame, values=HERO_LIST, width=12)
                cb.set(ban_val)
                cb.grid(row=i//3, column=i%3, padx=2, pady=2)
                cb.bind("<<ComboboxSelected>>", lambda e: self.push_updates())
                ban_combos.append(cb)

        def add_ban():
            state[side_key]["bans"] = [cb.get() for cb in ban_combos]
            state[side_key]["bans"].append("None")
            build_ban_ui()
            self.push_updates()

        def remove_ban():
            state[side_key]["bans"] = [cb.get() for cb in ban_combos]
            if len(state[side_key]["bans"]) > 0:
                state[side_key]["bans"].pop()
                build_ban_ui()
                self.push_updates()

        ttk.Button(ban_ctrl_frame, text="+", width=3, command=add_ban).pack(side="top", pady=1)
        ttk.Button(ban_ctrl_frame, text="-", width=3, command=remove_ban).pack(side="bottom", pady=1)

        build_ban_ui()

        # --- HERO PICKS ---
        pick_frame = ttk.LabelFrame(frame, text="Players & Hero Picks (6v6)", padding=6)
        pick_frame.pack(fill="x", pady=6)
        
        player_entries, pick_combos = [], []

        ttk.Label(pick_frame, text="Player Name").grid(row=0, column=1, pady=2)
        ttk.Label(pick_frame, text="Hero Pick").grid(row=0, column=2, pady=2)

        for i in range(6):
            r = i + 1
            ttk.Label(pick_frame, text=f"P{r}:").grid(row=r, column=0, sticky="w", pady=2)
            
            p_entry = ttk.Entry(pick_frame, width=18)
            p_entry.insert(0, state[side_key]["players"][i])
            p_entry.grid(row=r, column=1, padx=4, pady=4)
            player_entries.append(p_entry)

            cb = SearchableDropdown(pick_frame, values=HERO_LIST, width=16)
            cb.set(state[side_key]["picks"][i])
            cb.grid(row=r, column=2, padx=4, pady=4)
            cb.bind("<<ComboboxSelected>>", lambda e: self.push_updates())
            pick_combos.append(cb)

            ttk.Button(pick_frame, text="▲", width=2, command=lambda idx=i, team=side_key: self.move_up(team, idx)).grid(row=r, column=3, padx=1)
            ttk.Button(pick_frame, text="▼", width=2, command=lambda idx=i, team=side_key: self.move_down(team, idx)).grid(row=r, column=4, padx=1)

        def clear_picks():
            for cb in pick_combos:
                cb.set("None")
                cb.event_generate("<<ComboboxSelected>>") 
            for cb in ban_combos:
                cb.set("None")
                cb.event_generate("<<ComboboxSelected>>") 
            self.push_updates()

        ttk.Button(pick_frame, text="Clear All Picks & Bans", command=clear_picks).grid(row=7, column=1, columnspan=2, pady=10, sticky="ew")

        use_hero_names_var = tk.BooleanVar(value=state[side_key].get("use_hero_names", False))

        ttk.Checkbutton(
            pick_frame, text="Display Hero Names Over Player Names",
            variable=use_hero_names_var,
            command=self.push_updates
        ).grid(row=8, column=0, columnspan=5, pady=5)

        return {
            "name": team_name_entry, 
            "score": score_entry,
            "logo": logo_path_var,
            "color": color_var,
            "color_btn": color_btn,
            "players": player_entries, 
            "picks": pick_combos,
            "bans": ban_combos,
            "rebuild_bans": build_ban_ui,
            "use_hero_names": use_hero_names_var
        }

    def swap_teams(self):
        team1_name = self.team1_widgets["name"].get()
        team1_score = self.team1_widgets["score"].get()
        team1_logo = self.team1_widgets["logo"].get()
        team1_players = [entry.get() for entry in self.team1_widgets["players"]]
        
        team2_name = self.team2_widgets["name"].get()
        team2_score = self.team2_widgets["score"].get()
        team2_logo = self.team2_widgets["logo"].get()
        team2_players = [entry.get() for entry in self.team2_widgets["players"]]
        
        self.team1_widgets["name"].delete(0, tk.END)
        self.team1_widgets["name"].insert(0, team2_name)
        self.team2_widgets["name"].delete(0, tk.END)
        self.team2_widgets["name"].insert(0, team1_name)

        self.team1_widgets["score"].delete(0, tk.END)
        self.team1_widgets["score"].insert(0, team2_score)
        self.team2_widgets["score"].delete(0, tk.END)
        self.team2_widgets["score"].insert(0, team1_score)
        
        self.team1_widgets["logo"].set(team2_logo)
        self.team2_widgets["logo"].set(team1_logo)

        # Swap dynamic bans
        team1_bans = [cb.get() for cb in self.team1_widgets["bans"]]
        team2_bans = [cb.get() for cb in self.team2_widgets["bans"]]
        state["team1"]["bans"] = team2_bans
        state["team2"]["bans"] = team1_bans
        self.team1_widgets["rebuild_bans"]()
        self.team2_widgets["rebuild_bans"]()

        for i in range(6):
            self.team1_widgets["players"][i].delete(0, tk.END)
            self.team1_widgets["players"][i].insert(0, team2_players[i])
            self.team2_widgets["players"][i].delete(0, tk.END)
            self.team2_widgets["players"][i].insert(0, team1_players[i])

        # Swap Checkbox states
        team1_use_hero = self.team1_widgets["use_hero_names"].get()
        team2_use_hero = self.team2_widgets["use_hero_names"].get()
        self.team1_widgets["use_hero_names"].set(team2_use_hero)
        self.team2_widgets["use_hero_names"].set(team1_use_hero)

        self.push_updates()

    def push_updates(self):
        state["patch"] = self.patch_entry.get()
        state["sponsor"] = self.sponsor_entry.get()
        state["sponsor_logo"] = self.sponsor_logo_var.get()
        state["match_format"] = self.format_entry.get()
        

        for side_key, widgets in [("team1", self.team1_widgets), ("team2", self.team2_widgets)]:
            state[side_key]["name"] = widgets["name"].get()
            state[side_key]["color"] = widgets["color"].get()
            state[side_key]["use_hero_names"] = widgets["use_hero_names"].get()
            
            try:
                state[side_key]["score"] = int(widgets["score"].get())
            except ValueError:
                state[side_key]["score"] = 0

            state[side_key]["logo"] = widgets["logo"].get()
            state[side_key]["players"] = [entry.get() for entry in widgets["players"]]
            state[side_key]["picks"] = [cb.get() for cb in widgets["picks"]]
            state[side_key]["bans"] = [cb.get() for cb in widgets["bans"]]

        try:
            with open(SAVE_FILE, "w") as f:
                json.dump(state, f, indent=4)
        except Exception as e:
            print(f"Error writing save file: {e}")

        trigger_broadcast()





    def move_up(self, team_key, index):
        if index > 0:
            self.swap_players(team_key, index, index - 1)

    def move_down(self, team_key, index):
        if index < 5:  # 5 is the max index for 6 players
            self.swap_players(team_key, index, index + 1)

    def swap_players(self, team_key, i, j):
        # Determine which team's dictionary we are modifying
        widgets = self.team1_widgets if team_key == "team1" else self.team2_widgets
        
        # Swap the Player Names
        entry_i = widgets["players"][i]
        entry_j = widgets["players"][j]
        
        name_i = entry_i.get()
        name_j = entry_j.get()
        
        entry_i.delete(0, tk.END)
        entry_i.insert(0, name_j)
        
        entry_j.delete(0, tk.END)
        entry_j.insert(0, name_i)
        
        # Swap the Hero Picks
        cb_i = widgets["picks"][i]
        cb_j = widgets["picks"][j]
        
        pick_i = cb_i.get()
        pick_j = cb_j.get()
        
        cb_i.set(pick_j)
        cb_j.set(pick_i)



if __name__ == "__main__":
    threading.Thread(target=start_server, daemon=True).start()
    threading.Thread(target=start_http_server, daemon=True).start() 
    app = OverlayController()
    app.mainloop()