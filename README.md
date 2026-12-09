# ENCRYPTED

A Windows desktop toolkit for organizing, inspecting, comparing, and backing up PS5 save files, plus planning GTA outfit presets.

## Appearance
- Black and deep-purple interface with violet accents and matching selection highlights.

## Features
- Dashboard with live counts for loaded files, games, outfit presets, backups, recent file activity, and quick actions.
- Add custom PNG/GIF cover images to games; covers appear in the Game Library and game profiles.
- Import local files and view file size/date.
- Read-only hexadecimal preview.
- Timestamped backups and separate file exports.
- Game library with per-game save profiles.
- GTA outfit preset planner.
- Advanced hex editor for inspecting and editing a separate copy.
- Read-only Save Analyzer with file properties and SHA-256 fingerprint.
- Read-only Save Compare showing differing byte offsets between two files.

## Run on Windows
1. Install Python 3.10 or newer from https://www.python.org/downloads/
2. During setup, enable "Add Python to PATH".
3. Download this repository using Code > Download ZIP and extract it.
4. Double-click **Run_ENCRYPTED.bat** (or the older Run_SAVEHEX.bat launcher).

## Local data
For compatibility with existing installations, settings, game library, backups, and outfit presets remain in `Documents/SAVEHEX`. Updating the app will not move or delete that folder.

## PS5 limitations
This app does not decrypt, resign, or inject PS5 save data. Many PS5 saves are encrypted and/or signed. Keep backups and only use formats you can lawfully access. The Outfit Maker is a local planning tool; it does not write outfits into GTA 6 or console saves. The Save Compare and Save Analyzer tools are read-only.

ENCRYPTED is an original project and is not affiliated with CloudHexer, Sony, PlayStation, Rockstar Games, or Take-Two.
