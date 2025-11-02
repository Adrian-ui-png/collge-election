Browser FPS Demo

A small browser-based 3D FPS demo using Three.js. It includes:
- First-person movement (WASD) and mouse look (Pointer Lock API)
- Two weapons (Pistol and Rifle) with different fire rates
- Bots that move toward the player and can be shot
- Static box obstacles

How to run
1. Start a local web server in the project folder (recommended). In PowerShell run:

```powershell
# If you have Python 3 installed
py -m http.server 8000
# or
python -m http.server 8000
```

2. Open your browser and go to: http://localhost:8000/fps-game/

Controls
- Click anywhere to lock the mouse (Pointer Lock). Press Esc to release.
- W/A/S/D — Move
- Mouse — Look
- Left click — Fire (hold for rifle auto)
- 1 / 2 — Switch weapons

Notes & limitations
- Use a modern browser (Chrome/Edge/Firefox). Because modules are used, opening the file directly (file:///) may not work due to CORS; use a local server.
- This is a small demo for learning. Bots use a simple "move toward" AI and raycast-based shooting.

Enjoy!