# Praat Mee

Spoken Dutch for daily life, from A2 to B1: 671 words, 30 grammar rules with 360 tasks, 386 phrases in 24 situations, 24 dialogues, FSRS-5 spaced repetition. A static page: everything above works offline with no account. Sync, live AI calls, speech analysis and the natural voice are optional.

## Files

| File | Purpose |
|---|---|
| `index.html` | The whole app, phrases and dialogues embedded |
| `words.json` | Word deck, built from `tools/words_*.txt` |
| `grammar.json` | Grammar course, built from `tools/grammar_a2.txt` and `tools/grammar_b1.txt` |
| `stories.json` | 12 listening stories, built from `tools/stories.txt` |
| `manifest.webmanifest`, `icon-*.png`, `apple-touch-icon.png` | Home-screen install |
| `sw.js` | Offline cache |
| `.nojekyll` | Tells GitHub Pages to serve files as-is |
| `v2/index.html` | The version before v3 (December 2026), same progress: open `/v2/` to go back |
| `v1/index.html` | The first version |
| `apps-script/Code.gs` | Backend for sync, error journal and key vault (runs in your own Google Sheet) |

## v3 (December 2026)

Ported from the Business English Trainer and rebuilt for everyday Dutch at A2.

- **Vandaag**: three steps a day. Cards (15 answers), one rule, speaking. The third step alternates between a live call and a recording; without AI it is a dialogue.
- **Words**: article, plural or perfect, and a sentence for every word. First recognition; saying it opens on a later day once the word holds for 3+ days: de or het, the word in a sentence, from Russian, the perfect with heeft or is. "I know it" skips recognition and tests use at once. *De of het?* is a 60-second sprint.
- **Grammar**: 18 rules for A2, 12 for B1, explained in Russian. A set is 8 tasks plus up to 2 of your own mistakes. First try 1 point, a hint or second try 1/2, 70% passes. Reviews after 1, 3 and 7 days mix the due rules with no label. Then the rule waits for two clean uses in live speech, after which its mistakes count as fixed.
- **My mistakes**: every rule links to its lesson. The AI lesson from your own mistakes is still there.
- **Rule in focus**: Speak and Dialogue name one rule; the coach counts right and broken uses. A slip sends the rule back to the first review.
- **Second take**: after a Speak analysis, the same story again at about 70% of the time, then both takes are compared. It does not move review dates.
- **Voice answers**: say a phrase or a word instead of typing. Gemini Flash-Lite writes down what you said, the app compares. Without a key the browser's own recogniser is used where it exists.
- **Fair checks**: a wrong *de/het*, preposition, *niet/geen* or *er* is a mistake, never a typo.
- **Natural voice** (Settings > Audio): Gemini TTS, made once per phrase and kept on the device. Phone voice is the default and the fallback.
- **Native clips**: YouGlish, real Dutch speakers on YouTube cued to the phrase.
- **AI level**: A2, A2+ or B1. The app suggests a step up after three good sessions in a row.
- **Progress**: errors per 100 spoken words, mistakes per week and per rule, grammar map, words, activity.

### Luisteren: listening stories

Hear a short story without the text, answer four questions, read along, then type single words by ear. At the end you can retell it aloud. **New story from my words** writes one with the words you are learning (needs AI, kept on this device, the 15 newest). Scores sync with the rule states.

### Voice in typed exercises

A microphone sits next to every field where you type Dutch: tap, speak, tap again. The words land in the field and nothing is checked until you tap Check. The model gets the sentence with a gap mark, never the answer or the Russian line, and is told not to correct you. Dictation and the listening gaps have no microphone, because they test hearing.

### The Bank tab

Optional tab `Bank` in your sheet: `id | kind | unit | json | updated`. `kind` is `task` (then `unit` is a rule id from `grammar.json`) or `story`. The app reads it at most every 12 hours, adds valid rows to the course and ignores the rest. It is meant for a scheduled Claude run that writes tasks from your own mistakes. Needs the current `Code.gs`; with an older one everything else keeps working.

### Free key first

Every AI call tries the free-tier key, then the paid key. Judging starts with the newest full Flash on the free key. A model that hit its daily cap is skipped until midnight Pacific. A silent model is dropped after seconds, every waiting screen has Stop, and the last recording stays on the device (7 days at most) until it is analysed. Live calls: up to 5 minutes on the free key, 7 on the paid one.

### Editing the content

```
python3 tools/build_words.py [NT2Lex-CGN-v01.tsv]   # words.json
python3 tools/build_grammar.py                      # grammar.json, stops on a task that does not parse
python3 tools/build_stories.py                      # stories.json, same checks
python3 tools/add_deck.py                           # merges tools/deck_extra.txt into the phrase deck in index.html
```

The word levels (A1, A2, B1) come from [NT2Lex](https://github.com/anaistack/NT2Lex) (Tack, François, Desmet, Fairon 2018, CC BY-NC-SA 4.0), capped at B1. Words, examples, rules and tasks are written for this app. After changing any file bump `VERSION` in `sw.js`.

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
2. In `sw.js` change `VERSION` (e.g. `praat-mee-v7`) so phones fetch the new version.
3. Progress is kept: it lives in the phone's browser storage, not in the repository.
4. If you change icons or the manifest, remove the home-screen icon and add it again (iOS caches icons).

## Backup

Settings → Backup → *Export progress* saves a JSON file. Do this before clearing Safari data or switching phones.

## Sync and AI (optional)

The app works fully offline without any setup. Sync and AI switch on only after the steps below. The Apps Script URL and token are entered in the app, never stored in this public repository.

### Sync and AI setup

1. Create a new, empty Google Sheet (for example `praat-mee-sync`). Do not reuse the Business English Trainer sheet.
2. In the sheet: Extensions > Apps Script. Replace the default code with the contents of `apps-script/Code.gs` and save.
3. Project Settings (gear icon) > Script Properties > Add:
   - `TOKEN`: a long random string, for example from a password manager. The app needs it once per device.
   - `GEMINI_KEY`: your paid Gemini API key (optional; without any key AI features stay off unless you paste one in the app).
   - `GEMINI_FREE_KEY`: a key from a free-tier Google AI Studio project (optional; it is tried first).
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

If you connected sync before v3: paste the new `Code.gs` and deploy a new version, otherwise the app cannot fetch `GEMINI_FREE_KEY`. Everything else, words and grammar included, syncs with the old script too.
