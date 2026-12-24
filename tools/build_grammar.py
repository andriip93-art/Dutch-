#!/usr/bin/env python3
"""Builds grammar.json from tools/grammar_a2.txt and grammar_b1.txt (format: see the top of any unit).
rule / ex (nl = ru) / pair (wrong > right = note) / tip, then tasks:
c: cue | sentence with ___ | right | wrong | wrong | why      choose
f: sentence with ___ | ru | answers; | why                    fill the gap
r: ru | sentence | other orders; | why                        build the sentence
t: instruction | sentence | answers; | why                    transform
v: ru | answers; | why                                        translate"""
import json, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', 'grammar.json')
units, bad = [], []
spl = lambda s: [x.strip() for x in s.split(';') if x.strip()]
key = lambda s: re.sub(r"[^\w' ]+", ' ', s.lower()).split()
for f in ('grammar_a2.txt', 'grammar_b1.txt'):
    u = None
    for n, line in enumerate(open(os.path.join(HERE, f), encoding='utf8'), 1):
        line = line.rstrip('\n'); w = '%s:%d ' % (f, n)
        if not line.strip(): continue
        if line.startswith('# '):
            i, code, lvl, en, ru = [x.strip() for x in line[2:].split('|')]
            u = {'id': i, 'code': code, 'lvl': lvl, 'en': en, 'ru': ru, 'rule': [], 'ex': [], 'pairs': [], 'tip': '', 'tasks': []}; units.append(u); continue
        k, v = line.split(':', 1); v = v.strip(); p = [x.strip() for x in v.split('|')]
        if k == 'rule': u['rule'].append(v)
        elif k == 'ex': a, b = v.rsplit(' = ', 1); u['ex'].append({'nl': a, 'ru': b})
        elif k == 'pair':
            m = re.match(r'^(.+?) > (.+?) = (.+)$', v)
            if not m: bad.append(w + 'pair'); continue
            u['pairs'].append({'x': m.group(1), 'ok': m.group(2), 'note': m.group(3)})
        elif k == 'tip': u['tip'] = v
        else:
            t = {'id': '%s-%d' % (u['id'], len(u['tasks']) + 1)}
            try:
                if k == 'c':
                    assert len(p) == 6 and '___' in p[1] and len({x.lower() for x in p[2:5]}) == 3 or (len(p) == 6 and '___' in p[1] and len(set(p[2:5])) == 3)
                    t.update(type='choose', q_ru=p[0], q=p[1], options=p[2:5], answer=0, why_ru=p[5])
                elif k == 'f':
                    assert len(p) == 4 and p[0].count('___') == 1 and spl(p[2])
                    t.update(type='fill', q=p[0], ru=p[1], answers=spl(p[2]), why_ru=p[3])
                elif k == 'r':
                    assert len(p) == 4 and 4 <= len(p[1].split()) <= 11
                    t.update(type='reorder', ru=p[0], answer=p[1], alts=spl(p[2]), why_ru=p[3])
                    for a in t['alts']: assert sorted(key(a)) == sorted(key(p[1])), 'other order must use the same words: ' + a
                elif k == 't':
                    assert len(p) == 4 and spl(p[2])
                    t.update(type='transform', instr_ru=p[0], q=p[1], answers=spl(p[2]), why_ru=p[3])
                elif k == 'v':
                    assert len(p) == 3 and spl(p[1])
                    t.update(type='translate', ru=p[0], answers=spl(p[1]), why_ru=p[2])
                else: raise AssertionError('type ' + k)
            except AssertionError as e: bad.append(w + str(e) + ' ' + line[:90]); continue
            nl = ' '.join([t.get('q', ''), t.get('answer', '') if isinstance(t.get('answer'), str) else ''] + t.get('answers', []) + t.get('options', []))
            nl = re.sub(r'\([^)]*\)', '', nl)
            if re.search('[а-яё]', nl, re.I): bad.append(w + 'Cyrillic in the Dutch part: ' + line[:90])
            if not t['why_ru']: bad.append(w + 'no reason')
            u['tasks'].append(t)
for u in units:
    if len(u['tasks']) < 12 or len(u['pairs']) < 2 or len(u['ex']) < 3 or len(u['rule']) < 3 or not u['tip']:
        bad.append('%s: %d tasks, %d pairs, %d examples, %d rules' % (u['id'], len(u['tasks']), len(u['pairs']), len(u['ex']), len(u['rule'])))
if bad: print('\n'.join(bad)); sys.exit(1)
json.dump({'v': 1, 'units': units}, open(OUT, 'w', encoding='utf8'), ensure_ascii=False, separators=(',', ':'))
print(len(units), 'units', sum(len(u['tasks']) for u in units), 'tasks', os.path.getsize(OUT), 'bytes')
