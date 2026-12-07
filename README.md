# Deadlock Esports Broadcast Overlay

A real-time broadcast overlay package for *Deadlock* featuring a full-screen draft overlay, an in-game top-bar HUD, and a standalone Python GUI controller powered by WebSockets.

## Features
* **Dual Overlays (1920×1080):**
  * `deadlock_draft.html` — Full-screen pick/ban draft overlay with custom team colors, logos, series score, match format, and animated mini ban icons.
  * `ingame.html` — Compact top-bar HUD with aligned 6-player rosters, team branding, and mini ban icons.
* **Live GUI Controller (`controller.exe`):** Instant updates over local WebSockets (`ws://localhost:8765`) with persistent state saving.
* **Independent Hero Name Toggles:** Swap between player names and hero names per team on both overlays.
* **Roster Reordering:** Quickly move players up or down the lineup with arrow buttons.

---

## Quick Setup (Windows)

### 1. Download the Files
1. Click the green **Code** button on this page and select **Download ZIP**, then extract the folder to your PC.
2. Go to the **[Releases](../../releases)** tab on the right and download `controller.exe`.
3. Move `controller.exe` directly into the extracted `deadlock-esports-overlay` folder (in the same directory as `deadlock_draft.html` and `ingame.html`).

### 2. Launch the Controller
1. Double-click `controller.exe` to start the GUI and local WebSocket server.
   * *Note: If Windows SmartScreen pops up, click **More info** → **Run anyway**.*
2. *(Optional)* Right-click `controller.exe` → **Send to** → **Desktop (create shortcut)** for quick access.

### 3. Add Overlays to OBS Studio
Repeat these steps for both **`deadlock_draft.html`** and **`ingame.html`**:

1. In OBS Studio, click **`+`** under **Sources** and choose **Browser**.
2. Name the source (e.g., `Deadlock Draft` or `Deadlock In-Game HUD`).
3. Check **Local file**, click **Browse**, and select the `.html` file from your folder.
4. Set **Width** to `1920` and **Height** to `1080`.
5. Click **OK**.

> **Tip:** If you ever edit the HTML/CSS files while OBS is open, double-click the Browser Source and click **Refresh cache of current page** to apply the changes.

---

## Running from Source / Rebuilding the `.exe`

If you want to run or modify `controller.py` directly:

```powershell
# Install dependencies
py -m pip install websockets pillow pyinstaller

# Run from source
py controller.py

# Rebuild standalone executable with custom icon
py -m PyInstaller --clean --onefile --noconsole --icon=desktop_icon.ico controller.py
