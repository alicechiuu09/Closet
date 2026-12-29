"""python3 tools/sync.py ITEMS.jsonl         take out pieces she no longer owns, and list what is new or changed
python3 tools/sync.py ITEMS.jsonl --done  remember this state of the closet, after tools/build.py has passed"""
import hashlib, json, sys, os
from common import ROOT, load, dump
rows = {}
for line in open(sys.argv[1]):
    if line.startswith('{'):
        d = json.loads(line); d = d.get('data', d)
        if d.get('id') and d.get('cat'): rows[d['id']] = d
path = ROOT + '/tools/state.json'
old = json.load(open(path)) if os.path.exists(path) else {}
if len(rows) < 100 or len(rows) < len(old) * .8: sys.exit(f'STOP: only {len(rows)} pieces were read, {len(old)} are known. Read the whole collection again. Change nothing.')
h = lambda t: hashlib.sha1(str(t).encode()).hexdigest()[:8]   # the repository is public: it holds fingerprints, not the list of the closet
now = {h(i): [d.get('status') or ''] + [h(x) for x in (d.get('asset') or '', d.get('name') or '', ','.join(sorted(d.get('occ') or [])))] for i, d in rows.items()}
if '--done' in sys.argv:
    json.dump(now, open(path, 'w'), indent=0, sort_keys=True); print('Saved the state of', len(now), 'pieces'); sys.exit()
c = load(); used = {x.split('|')[0] for x in c['items']}
gone = sorted(i for i in used if now.get(h(i), ['returned'])[0] in ('returned', 'arriving'))
if len(gone) > 15: sys.exit(f'STOP: {len(gone)} pieces would go at once: {gone}. Change nothing and tell the owner.')
if gone:
    c['looks'] = [l for l in c['looks'] if not set(l.split('|')[3].split()) & set(gone)]
    for k in ('coats', 'layers', 'boots'): c[k] = [l for l in c[k] if l.split('|')[-1] not in gone]
    c['items'] = [l for l in c['items'] if l.split('|')[0] not in gone]
    dump(c); print('REMOVED', ', '.join(gone))
todo = 0
for i, d in sorted(rows.items()):
    v, o = now[h(i)], old.get(h(i))
    text = ' | '.join(str(d.get(k) or '') for k in ('id', 'cat', 'type', 'brand', 'name', 'colour', 'hex', 'pattern')) + f" | warmth {d.get('warmth')} | {','.join(d.get('occ') or [])} | asset {d.get('asset') or 'none'}"
    if v[0] == 'owned' and (not o or o[0] != 'owned'): print('NEW', text); todo += 1
    elif o and i in used and i not in gone:
        what = [n for n, a, b in zip(('status', 'photo', 'name', 'occasions'), o, v) if a != b]
        if what: print('CHANGED', '+'.join(what), text); todo += 1
print('NOTHING TO DO' if not gone and not todo and now == old else f'{len(gone)} removed, {todo} to handle')
