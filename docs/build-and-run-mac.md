# Build and run on a Mac and a real watch

🇬🇧 English · 🇷🇺 [Русский](build-and-run-mac.ru.md)

## 1. Setup (once)
- Developer account: sign in at developer.garmin.com with your regular Garmin account.
- Install VS Code and Garmin's **Monkey C** extension.
- Install the **Connect IQ SDK Manager** and sign in:
  - SDK tab: download the latest SDK → "Use as current SDK";
  - Devices tab: download your watch (for example fr945).
- `Cmd+Shift+P` → `Monkey C: Verify Installation`. If it complains about Java: `brew install openjdk@17`.
- `Cmd+Shift+P` → `Monkey C: Generate a Developer Key`, save it in `~/garmin/`. **Don't lose it:** every store update must be signed with the same key.

## 2. Simulator
- VS Code → File → Open Folder → the watch face folder.
- Run → Run Without Debugging (`Ctrl+F5`) → choose the device.
- What to check:
  - settings: File → Edit Persistent Storage → Edit Application.Properties;
  - sleep: Settings → Low Power Mode;
  - position: Simulation menu (for example Poznań, 52.41, 16.93);
  - weather, time, battery: Simulation menu.
- Store screenshot: File → Save Screenshot.

## 3. Build for the watch
- `Cmd+Shift+P` → `Monkey C: Build for Device` → device → output folder → you get a `.prg` file.

## 4. Install (sideload)
- Install **OpenMTP** and quit Garmin Express.
- Connect over USB → open `GARMIN/APPS` → drag the `.prg` there.
- Unplug the cable → on the watch hold UP → Watch Face → select it.
- To remove it, delete the `.prg` from `GARMIN/APPS`.

## 5. Crash (IQ!)
- Create an empty file `GARMIN/APPS/LOGS/CIQ_LOG.YML` → reproduce the crash → pass the file to `/wf-debug`.

## 6. Publish
- First run `python3 scripts/release_check.py templates/n3on-terminal` (or `/wf-release-check`). Fix every ❌ and go through the manual checklist.
- `Monkey C: Export Project` → `.iq` → apps-developer.garmin.com. Details: [store-listing.md](../.claude/skills/connectiq-watchface/references/store-listing.md).
