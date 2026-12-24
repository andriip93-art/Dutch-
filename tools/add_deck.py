#!/usr/bin/env python3
"""Merges tools/deck_extra.txt (scenes, phrases, dialogues) into the deck embedded in index.html. Safe to run again: same ids are replaced.
## scene | en | nl | ru        id | level | grammar tag | cue_ru | nl | ru | chunk [| other wordings;]
>> dialogue id | scene | title   then lines: A or me | nl | ru [| phrase id | words to underline]   ? label opens a route of the fork"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); IDX = os.path.join(HERE, '..', 'index.html')
s = open(IDX, encoding='utf8').read(); m = re.search(r'(<script id="deck" type="application/json">)(.*?)(</script>)', s, re.S)
d = json.loads(m.group(2)); bad = []; sc = {x['id']: x for x in d['scenes']}; it = {x['id']: x for x in d['items']}; dl = {x['id']: x for x in d['dialogues']}
scene = dlg = route = None
for n, line in enumerate(open(os.path.join(HERE, 'deck_extra.txt'), encoding='utf8'), 1):
    line = line.strip()
    if not line: continue
    if line.startswith('## '):
        i, en, nl, ru = [x.strip() for x in line[3:].split('|')]; scene = i; dlg = None; sc[i] = {'id': i, 'en': en, 'nl': nl, 'ru': ru}; continue
    if line.startswith('>> '):
        i, scn, title = [x.strip() for x in line[3:].split('|')]; dlg = {'id': i, 'scene': scn, 'title': title, 'lines': []}; dl[i] = dlg; route = None; continue
    if dlg is not None:
        if line.startswith('? '):
            if not dlg['lines'] or 'fork' not in dlg['lines'][-1]: dlg['lines'].append({'fork': []})
            route = {'label_ru': line[2:], 'lines': []}; dlg['lines'][-1]['fork'].append(route); continue
        p = [x.strip() for x in line.split('|')]; o = {'who': p[0], 'nl': p[1], 'ru': p[2]}
        if len(p) == 5:
            o['item'], o['ck'] = p[3], p[4]
            if p[3] not in it: bad.append('%d item %s' % (n, p[3]))
            if p[4] not in p[1]: bad.append('%d underline %s' % (n, p[4]))
        elif len(p) != 3 or p[0] not in ('A', 'me'): bad.append('%d line' % n)
        (route['lines'] if route else dlg['lines']).append(o); continue
    p = [x.strip() for x in line.split('|')]
    if len(p) not in (7, 8): bad.append('%d parts' % n); continue
    if p[2] not in d['gram']: bad.append('%d tag %s' % (n, p[2]))
    if p[6].lower() not in p[4].lower(): bad.append('%d chunk not in sentence: %s' % (n, p[6]))
    it[p[0]] = {'id': p[0], 'scene': scene, 'lvl': p[1], 'gram': p[2], 'cue_ru': p[3], 'nl': p[4], 'ru': p[5], 'chunk': p[6], 'alt': [x.strip() for x in p[7].split(';')] if len(p) == 8 else []}
if bad: print('\n'.join(bad)); sys.exit(1)
d['scenes'], d['items'], d['dialogues'] = list(sc.values()), list(it.values()), list(dl.values())
s = s[:m.start(2)] + json.dumps(d, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/') + s[m.end(2):]
open(IDX, 'w', encoding='utf8').write(s); print(len(d['scenes']), 'scenes', len(d['items']), 'phrases', len(d['dialogues']), 'dialogues')
