# Praat Mee

Spoken Dutch (A2-B1) for daily life: 309 phrases in 19 situations, 19 short dialogues, FSRS-5 spaced repetition. Single static page, works offline, no accounts, no external APIs. Progress is stored in the browser on your device.

## Files

| File | Purpose |
|---|---|
| `index.html` | The whole app (v2: sync, AI, Dialogue, Speak & Record, My mistakes), phrase data embedded |
| `manifest.webmanifest` | Home-screen install (name, icons, standalone mode) |
| `sw.js` | Offline cache |
| `icon-*.png`, `apple-touch-icon.png` | App icons |
| `.nojekyll` | Tells GitHub Pages to serve files as-is |
| `v1/index.html` | Archive of the first version (same progress, no sync or AI) |
| `v2/index.html` | Redirect: old `/v2/` links open the main app |
| `apps-script/Code.gs` | Backend for sync, error journal and key vault (runs in your own Google Sheet) |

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
2. In `sw.js` change `VERSION` (e.g. `praat-mee-v6`) so phones fetch the new version.
3. Progress is kept: it lives in the phone's browser storage, not in the repository.
4. If you change icons or the manifest, remove the home-screen icon and add it again (iOS caches icons).

## Backup

Settings → Backup → *Export progress* saves a JSON file. Do this before clearing Safari data or switching phones.

## Sync and AI (optional)

Since December 2026 the former v2 preview is the main app at the root URL; `/v2/` redirects there and the first version is kept at `/v1/`. Progress carries over (same browser storage). The app works fully offline without any setup. Sync and AI switch on only after the steps below. The Apps Script URL and token are entered in the app, never stored in this public repository.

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

### What v2 adds

The AI parts (last column) work only after the setup above: sync with `GEMINI_KEY`, or a key pasted in Settings.

| Feature | What it does | Needs AI |
|---|---|---|
| Sync & AI | Progress, settings, "My words", dialogue progress and Fix it lessons go to the Progress tab; mistakes go to the Errors tab. AI spend per feature is shown in Settings. | Sync only |
| Dialogue | A live voice call in Dutch with a partner from one of the situations, a Help button during the call, then an analysis of your own audio (errors, pronunciation, outcome). | Yes |
| Speak & Record | Record yourself on a situation task or a free topic (or upload a file) and get the same analysis. | Yes |
| Dialogues in 3 passes | Read and listen, fill the gaps, then say your lines from memory. Every dialogue has a fork with two routes. | No |
| My mistakes | All your mistakes from Dialogue, Speak & Record, Dialogues and AI practice, grouped by rule, with examples, the rule in Russian and audio of the corrected sentence. Filter by source. | No |
| Fix it lessons | One lesson per rule, written from your own mistakes: a Russian explanation with RU vs NL contrast and examples, then 10 to 12 drills (choose, build the sentence, fill the gap, transform, translate). Saved on the device and synced; a fresh lesson is written once 5 new mistakes of that rule have come in. A saved lesson works offline. | To write a lesson and to check translations |
| AI practice | Pick a situation (or Random) and get 6 short tasks: translate from Russian, answer a Dutch question, complete a sentence. Type or dictate the answer; each one is checked and mistakes go to My mistakes. Tasks are kept per situation per day; the cost of each session is shown. | Yes |

Setup for the new features: none beyond "Sync and AI setup" above. If you used an older `Code.gs`, nothing changes for the lessons (they are ordinary Progress rows `fx|<rule>`).
