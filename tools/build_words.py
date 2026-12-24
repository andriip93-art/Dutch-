#!/usr/bin/env python3
"""Builds words.json from tools/words_*.txt.
Line: headword | Russian | example with the *target* marked | Russian translation
Headword: "de afspraak, afspraken" (noun, plural) · "werken, heeft gewerkt" (verb, perfect) · anything else (other).
Usage: python3 tools/build_words.py [NT2Lex-CGN-v01.tsv]   the optional file sets the CEFR label (first level where the word is
used at least 3 times in NT2 textbooks); without it the labels of the current words.json are kept."""
import csv, glob, json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'words.json')
LV = ['A1', 'A2', 'B1', 'B2', 'C1']
lex = {}
if len(sys.argv) > 1:
    for r in csv.DictReader(open(sys.argv[1], encoding='utf8'), delimiter='\t'):
        d = lex.setdefault(r['word'].lower(), {})
        for l in LV:
            v = r['F@' + l]; d[l] = d.get(l, 0) + (0 if v == '-' else int(v))
old = {}
if os.path.exists(OUT): old = {x['id']: x.get('lvl') for x in json.load(open(OUT, encoding='utf8'))['items']}
def level(w):
    core = w.replace('zich ', '').split(' ')[0]
    for k in (w, core):
        d = lex.get(k.lower())
        if d:
            c = 0
            for l in LV:
                c += d[l]
                if c >= 3: return l
            return 'B2'
    return None
topics, items, seen, bad = [], [], set(), []
for f in sorted(glob.glob(os.path.join(HERE, 'words_*.txt'))):
    t = None
    for n, line in enumerate(open(f, encoding='utf8'), 1):
        line = line.strip(); where = '%s:%d' % (os.path.basename(f), n)
        if not line: continue
        if line.startswith('## '):
            h = [x.strip() for x in line[3:].split('|')]; t = h[0]
            if len(h) == 3: topics.append({'id': h[0], 'en': h[1], 'ru': h[2]})
            elif t not in [x['id'] for x in topics]: bad.append(where + ' unknown topic ' + t)
            continue
        p = [x.strip() for x in line.split('|')]
        if len(p) != 4 or not all(p): bad.append(where + ' needs 4 parts'); continue
        head, ru, ex, exru = p; o = {'t': t}
        m = re.match(r'^(de|het) (.+)$', head); v = re.match(r'^(.+), (heeft|is) (.+)$', head)
        if m and not v:
            a = [x.strip() for x in m.group(2).split(',')]; o.update(w=a[0], pos='n', art=m.group(1)); 
            if len(a) > 1: o['pl'] = a[1]
        elif v: o.update(w=v.group(1), pos='v', aux=v.group(2), pp=v.group(3))
        else: o.update(w=head, pos='o')
        if ex.count('*') % 2 or ex.count('*') == 0: bad.append(where + ' marks: ' + ex)
        o.update(ru=ru, ex=ex, exru=exru)
        o['id'] = (o['pos'] + '-' + re.sub(r'[^a-zà-ÿ0-9]+', '-', o['w'].lower())).strip('-')
        if o['id'] in seen: bad.append(where + ' duplicate ' + o['id']); continue
        seen.add(o['id'])
        # textbooks hardly use words such as "vork" or "tandarts": they are basic for daily life, so B1 is the ceiling here
        o['lvl'] = {'B2': 'B1', 'C1': 'B1'}.get(level(o['w']), level(o['w'])) if lex else None
        o['lvl'] = o['lvl'] or old.get(o['id']) or 'B1' if lex or old else 'B1'
        if re.search(r'[а-яё]', ex, re.I) or re.search(r'[a-z]{2,}', exru + ru, re.I) and 'A9' not in exru: bad.append(where + ' script mix')
        items.append(o)
if bad: print('\n'.join(bad)); sys.exit(1)
json.dump({'v': 1, 'topics': topics, 'items': items}, open(OUT, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
from collections import Counter
print(len(items), 'words', Counter(x['lvl'] for x in items), Counter(x['pos'] for x in items), os.path.getsize(OUT), 'bytes')
