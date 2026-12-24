#!/usr/bin/env python3
"""Builds stories.json from tools/stories.txt.
# id | level | title | Russian title      sentence with one *target* or none | Russian      ? question | right | wrong | wrong | reason in Russian"""
import json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); S, bad = [], []
for n, line in enumerate(open(os.path.join(H, 'stories.txt'), encoding='utf8'), 1):
    line = line.strip()
    if not line: continue
    p = [x.strip() for x in line.lstrip('#? ').split('|')]
    if line[0] == '#':
        if len(p) != 4: bad.append(n)
        S.append({'id': p[0], 'lvl': p[1], 'title': p[2], 'ru': p[3], 'lines': [], 'q': []})
    elif line[0] == '?':
        if len(p) != 5 or len(set(p[1:4])) != 3: bad.append(n); continue
        S[-1]['q'].append({'q': p[0], 'options': p[1:4], 'answer': 0, 'why_ru': p[4]})
    else:
        if len(p) != 2 or p[0].count('*') not in (0, 2) or re.search('[а-я]', p[0]): bad.append(n); continue
        S[-1]['lines'].append({'nl': p[0], 'ru': p[1]})
for s in S:
    g = sum('*' in l['nl'] for l in s['lines'])
    if len(s['q']) != 4 or g != 4 or not 8 <= len(s['lines']) <= 10: bad.append('%s q=%d gaps=%d lines=%d' % (s['id'], len(s['q']), g, len(s['lines'])))
if bad: print('bad', bad); sys.exit(1)
json.dump({'v': 1, 'stories': S}, open(os.path.join(H, '..', 'stories.json'), 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print(len(S), 'stories')
