/**
 * Praat Mee: progress sync, error journal and key vault backend.
 * Lives inside its own Google Sheet (Extensions > Apps Script). Adapted from the Business English Trainer backend.
 *
 * Tab "Progress" (created automatically): key | json | u | sv
 *   c|<item>:<say|listen>  one FSRS card                         (last write wins, u = card.last)
 *   d|<YYYY-MM-DD>         one day of the activity log            (merged: numbers highest wins, lists union)
 *   x                      dialogue counts and best scores        (merged like d|)
 *   miss                   recent mistakes list                   (last write wins)
 *   g                      synced settings, never secrets         (last write wins)
 *   m|<id>                 one "My words" phrase, {"del":1} if removed (last write wins)
 *   sv = server time of the last change, so each device downloads only what is new.
 *
 * Tab "Errors" (created automatically): one row per mistake, appended by action "errors", deduplicated by key.
 *   key | date | source | scene | original | corrected | rule | why_ru | level | added
 *
 *   gs|<unit>              grammar rule: best score and review schedule  (last write wins)
 *   fx|<rule>, dl          AI lessons and three-pass dialogues
 *   Word cards are ordinary c| rows: c|w~<word>:rec and c|w~<word>:pro.
 *
 * Key vault: action "keys" returns GEMINI_KEY and GEMINI_FREE_KEY to a device that knows the TOKEN. Keys live only in Script Properties.
 *
 * Setup: Project Settings > Script Properties:
 *          TOKEN       a long random string (typed once per device in the app)
 *          GEMINI_KEY       your paid Gemini API key                                  (optional)
 *          GEMINI_FREE_KEY  key of a free-tier project; the app tries it first        (optional)
 *        Deploy > New deployment > Web app, Execute as: Me, Who has access: Anyone. Copy the /exec URL into the app.
 *        After editing this file: Deploy > Manage deployments > Edit > Version: New version (the URL stays the same).
 */
const TOKEN_FALLBACK = 'CHANGE_ME_TO_A_LONG_RANDOM_STRING';   // never accepted: set the TOKEN script property
function prop_(k) { return PropertiesService.getScriptProperties().getProperty(k); }
function token_() { return PropertiesService.getScriptProperties().getProperty('TOKEN') || TOKEN_FALLBACK; }
const TAB = 'Progress';
const ERR_TAB = 'Errors';
const ERR_COLS = ['key', 'date', 'source', 'scene', 'original', 'corrected', 'rule', 'why_ru', 'level', 'added'];

function json_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}

// Text from the learner or the model must never be read as a formula
function safe_(v) { const t = String(v == null ? '' : v).slice(0, 1000); return /^[=+\-@]/.test(t) ? "'" + t : t; }

function tab_() {
  const ss = SpreadsheetApp.getActive();
  let s = ss.getSheetByName(TAB);
  if (!s) {
    s = ss.insertSheet(TAB);
    s.getRange(1, 1, 1, 4).setValues([['key', 'json', 'u', 'sv']]).setFontWeight('bold');
    s.setFrozenRows(1);
    s.getRange('A:B').setNumberFormat('@');   // keep keys and JSON as plain text
  }
  return s;
}

function errTab_() {
  const ss = SpreadsheetApp.getActive();
  let s = ss.getSheetByName(ERR_TAB);
  if (!s) {
    s = ss.insertSheet(ERR_TAB);
    s.getRange(1, 1, 1, ERR_COLS.length).setValues([ERR_COLS]).setFontWeight('bold');
    s.setFrozenRows(1);
  }
  return s;
}

// numbers: highest wins; arrays: union; objects: field by field (same rule as mergeDeep in the app)
function mergeDeep_(a, b) {
  if (typeof b === 'number') return typeof a === 'number' ? Math.max(a, b) : b;
  if (Array.isArray(b)) { const o = Array.isArray(a) ? a.slice() : []; b.forEach(function (x) { if (o.indexOf(x) < 0) o.push(x); }); return o; }
  if (b && typeof b === 'object') {
    const r = (a && typeof a === 'object' && !Array.isArray(a)) ? Object.assign({}, a) : {};
    Object.keys(b).forEach(function (k) { r[k] = mergeDeep_(r[k], b[k]); });
    return r;
  }
  return b === undefined ? a : b;
}
function mergeJson_(a, b) {
  let x = {}, y = {};
  try { x = JSON.parse(a) || {}; } catch (e) {}
  try { y = JSON.parse(b) || {}; } catch (e) {}
  return JSON.stringify(mergeDeep_(x, y));
}
const isMerged_ = function (k) { return k.indexOf('d|') === 0 || k === 'x'; };

function sync_(req) {
  const s = tab_();
  const now = Date.now();
  const last = s.getLastRow();
  const data = last > 1 ? s.getRange(2, 1, last - 1, 4).getValues() : [];
  const idx = {};
  data.forEach(function (r, i) { idx[r[0]] = i; });
  let dirty = false;

  (req.items || []).forEach(function (it) {
    if (!it || typeof it.k !== 'string' || typeof it.j !== 'string' || it.j.length > 45000) return;
    const i = idx[it.k];
    if (i === undefined) {
      idx[it.k] = data.length;
      data.push([it.k, it.j, Number(it.u) || 0, now]);
      dirty = true;
      return;
    }
    const row = data[i];
    if (isMerged_(it.k)) {
      const merged = mergeJson_(row[1], it.j);
      if (merged !== String(row[1])) { row[1] = merged; row[2] = Math.max(Number(row[2]) || 0, Number(it.u) || 0); row[3] = now; dirty = true; }
    } else if ((Number(it.u) || 0) > (Number(row[2]) || 0)) {
      row[1] = it.j; row[2] = Number(it.u); row[3] = now; dirty = true;
    }
  });

  if (dirty) s.getRange(2, 1, data.length, 4).setValues(data);

  const since = Number(req.since) || 0;
  const rows = data
    .filter(function (r) { return r[0] && Number(r[3]) >= since; })
    .map(function (r) { return { k: String(r[0]), j: String(r[1]), u: Number(r[2]) }; });
  return { ok: true, now: now, rows: rows };
}

function errors_(req) {
  const s = errTab_();
  const n = s.getLastRow() - 1;
  const keys = n > 0 ? s.getRange(2, 1, n, 1).getValues() : [];
  const have = {};
  keys.forEach(function (r) { have[r[0]] = 1; });
  const stamp = new Date().toISOString().slice(0, 10);
  const add = [];
  (req.rows || []).forEach(function (o) {
    if (!o || !o.key || have[o.key]) return;
    have[o.key] = 1;
    add.push(ERR_COLS.map(function (c) { return c === 'added' ? stamp : safe_(o[c]); }));
  });
  if (add.length) s.getRange(s.getLastRow() + 1, 1, add.length, ERR_COLS.length).setValues(add);
  return { ok: true, added: add.length };
}

function errorsGet_() {
  const s = errTab_();
  const n = s.getLastRow() - 1;
  const data = n > 0 ? s.getRange(2, 1, n, ERR_COLS.length).getValues() : [];
  return { ok: true, rows: data.slice(-2000).map(function (r) {
    const o = {};
    ERR_COLS.forEach(function (c, j) { o[c] = r[j] instanceof Date ? r[j].toISOString().slice(0, 10) : String(r[j]); });
    return o;
  }) };
}

// Tab "Bank" (optional): id | kind | unit | json | updated. kind = task (unit = grammar rule id) or story. Written by a scheduled Claude run, only read here.
function bankGet_() {
  const s = SpreadsheetApp.getActive().getSheetByName('Bank');
  const n = s ? s.getLastRow() - 1 : 0;
  const data = n > 0 ? s.getRange(2, 1, n, 4).getValues() : [];
  return { ok: true, rows: data.slice(-600).filter(function (r) { return r[0] && r[3]; }).map(function (r) { return { id: String(r[0]), kind: String(r[1]), unit: String(r[2]), json: String(r[3]) }; }) };
}

function doGet() {
  return json_({ ok: true, service: 'praat-mee-sync' });
}

function doPost(e) {
  let req;
  try { req = JSON.parse(e.postData.contents); } catch (err) { return json_({ error: 'bad request' }); }
  if (!req || token_() === TOKEN_FALLBACK || req.token !== token_()) { Utilities.sleep(800); return json_({ error: 'bad token' }); }

  if (req.action === 'keys') {
    return json_({ ok: true, gemini: prop_('GEMINI_KEY') || '', geminiFree: prop_('GEMINI_FREE_KEY') || '' });
  }

  const lock = LockService.getScriptLock();
  lock.waitLock(25000);
  try {
    if (req.action === 'sync') return json_(sync_(req));
    if (req.action === 'errors') return json_(errors_(req));
    if (req.action === 'bank') return json_(bankGet_());
    if (req.action === 'errorsGet') return json_(errorsGet_());
    return json_({ error: 'unknown action' });
  } catch (err) {
    return json_({ error: String(err) });
  } finally {
    lock.releaseLock();
  }
}
