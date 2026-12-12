# Praat Mee

Spoken Dutch (A2-B1) for daily life: 309 phrases in 19 situations, 19 short dialogues, FSRS-5 spaced repetition. Single static page, works offline, no accounts, no external APIs. Progress is stored in the browser on your device.

## Files

| File | Purpose |
|---|---|
| `index.html` | The whole app, phrase data embedded |
| `manifest.webmanifest` | Home-screen install (name, icons, standalone mode) |
| `sw.js` | Offline cache |
| `icon-*.png`, `apple-touch-icon.png` | App icons |
| `.nojekyll` | Tells GitHub Pages to serve files as-is |
| `v2/index.html` | Preview of the next version: optional sync and AI foundation (see below) |
| `apps-script/Code.gs` | Backend for v2 sync, error journal and key vault (runs in your own Google Sheet) |

## Publish on GitHub Pages

1. Create a public repository, e.g. `praat-mee`.
2. Upload all files from this folder to the repository root (including `.nojekyll`).
3. Settings → Pages → Source: *Deploy from a branch* → Branch `main`, folder `/ (root)` → Save.
4. After about a minute the app is live at `https://<username>.github.io/praat-mee/`.

## Install on the phone

- **iPhone (Safari):** open the link → Share → *Add to Home Screen*.
- **Android (Chrome):** open the link → menu → *Install app* / *Add to Home screen*.
- Open the app once while online; after that it works offline.
- For Dutch audio on iPhone: Settings → Accessibility → Spoken Content → Voices → Dutch → download a voice.

## Updating

1. Replace `index.html` in the repository.
2. In `sw.js` change `VERSION` (e.g. `praat-mee-v4`) so phones fetch the new version.
3. Progress is kept: it lives in the phone's browser storage, not in the repository.
4. If you change icons or the manifest, remove the home-screen icon and add it again (iOS caches icons).

## Backup

Settings → Backup → *Export progress* saves a JSON file. Do this before clearing Safari data or switching phones.

## v2 preview: sync and AI (optional)

Open `https://<username>.github.io/<repo>/v2/` to try the next version. It shares progress with the main app (same browser storage) and works fully offline without any setup. Sync and AI switch on only after the steps below.

### Sync and AI setup

1. Create a new, empty Google Sheet (for example `praat-mee-sync`). Do not reuse the Business English Trainer sheet.
2. In the sheet: Extensions > Apps Script. Replace the default code with the contents of `apps-script/Code.gs` and save.
3. Project Settings (gear icon) > Script Properties > Add:
   - `TOKEN`: a long random string, for example from a password manager. The app needs it once per device.
   - `GEMINI_KEY`: your Gemini API key (optional; without it AI features stay off unless you paste a key in the app).
4. Deploy > New deployment > type *Web app*. Execute as: *Me*. Who has access: *Anyone*. Deploy, allow access, copy the URL that ends with `/exec`.
5. In the app: Settings > Sync & AI. Paste the URL and the token, press *Save*. The first sync uploads this device's progress; other devices download it on start.
6. Optional: press *Test AI key*. It lists the Gemini Flash models your key can use (no paid call is made).

The script creates two tabs: **Progress** (one row per card, per day of activity and per setting; newest change wins, daily counters merge) and **Errors** (one row per mistake: date, source, scene, original, corrected, rule, explanation in Russian). After editing the script later, use Deploy > Manage deployments > Edit > Version: *New version* so the URL stays the same.

Keys never go into the repository or the sheet. A key pasted in the app stays in that browser only; a key from Script Properties is handed only to devices that know the token.
