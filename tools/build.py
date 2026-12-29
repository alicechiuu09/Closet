"""python3 tools/build.py   check closet.json, lay out every outfit picture that is missing or changed, take away unused ones"""
import hashlib, json, os, sys, glob
from multiprocessing import Pool
from PIL import Image, ImageFilter
import imagequant
from common import ROOT, SHAPES, load, dump
LOOKS = ROOT + '/looks/'; BUILD = '3'
SIZE = {'t': (152, 210, 3), 's': (134, 122, 3), 'w': (122, 80, 4)}
SLOTS = {
 'wide': dict(coat=(0, 0, .36, .66), scarf=(.04, .71, .28, .29), main=(.34, 0, .36, .5), bottom=(.34, .34, .36, .66), dress=(.34, 0, .36, .96), bag=(.74, .02, .26, .42), shoes=(.72, .58, .28, .42)),
 'bare': dict(main=(0, 0, .5, .52), bottom=(0, .34, .5, .66), dress=(0, 0, .5, 1), bag=(.64, .04, .34, .42), shoes=(.62, .56, .38, .44)),
 'tall': dict(coat=(0, 0, .48, .48), scarf=(.06, .5, .34, .26), main=(.44, 0, .56, .38), bottom=(.46, .27, .52, .53), dress=(.46, 0, .54, .76), shoes=(.04, .8, .34, .2), bag=(.5, .81, .44, .19)),
 'tallBare': dict(main=(0, 0, .8, .42), bottom=(.08, .3, .64, .5), dress=(0, 0, .8, .76), shoes=(.02, .82, .36, .18), bag=(.54, .79, .46, .21))}
c = load(); items = {x.split('|')[0]: x.split('|') for x in c['items']}; bad = []
def row(x, n):
    v = x.split('|')
    if len(v) != n: bad.append(f'{x}: {len(v)} fields, not {n}'); return None
    return v
for x in c['items']:
    v = row(x, 5)
    if not v: continue
    if len(v[1]) > 17: bad.append(f'{v[1]}: a name has 17 letters at most')
    if len(v[2]) > 18: bad.append(f'{v[2]}: a brand has 18 letters at most')
    if v[3] not in SHAPES: bad.append(f'{x}: shape {v[3]} is not one of {" ".join(SHAPES)}')
    if len(v[4]) != 7 or v[4][0] != '#': bad.append(f'{x}: the color is #rrggbb')
    if not os.path.exists(f'{ROOT}/photos/{v[0]}.png'): bad.append(f'{v[0]}: no photos/{v[0]}.png')
if len(items) != len(c['items']): bad.append('an id stands twice in items')
def known(i, where):
    if i not in items: bad.append(f'{where}: {i} is not in items')
looks = []
for x in c['looks']:
    v = row(x, 4)
    if not v: continue
    ids = v[3].split()
    if len(ids) not in (3, 4): bad.append(f'{x}: main, bottom, shoes, bag, or dress, shoes, bag')
    for i in ids: known(i, x)
    looks.append((v[0], float(v[1]), float(v[2]), ids))
def rule(k, words):
    out = []
    for x in c[k]:
        v = row(x, 3 if k == 'boots' else 5)
        if not v: continue
        known(v[-1], x)
        if v[-2] not in words: bad.append(f'{x}: {v[-2]} is not one of {words}')
        out.append(v)
    return out
coats, layers, boots = rule('coats', ('any', 'dry', 'wet')), rule('layers', ('any', 'dark', 'light')), rule('boots', ('tall', 'low'))
for o, n in (('w', 'work'), ('c', 'casual'), ('e', 'evening'), ('a', 'active')):
    for t in range(-35, 36, 5):
        k = sum(o in l[0] and l[1] <= t <= l[2] for l in looks)
        if k < 2: bad.append(f'{n} has {k} looks at {t} degrees: it needs 2')
    for t in range(-39, 7, 3):
        if not any(o in v[0] and v[3] == 'any' and (t > float(v[1])) and t <= float(v[2]) for v in coats): bad.append(f'{n} has no coat for any weather at {t} degrees'); break
if len(json.dumps(c)) > 40000: bad.append('closet.json is over 40 KB: take out the oldest looks')
if bad: sys.exit('FAULTS, nothing was built:\n- ' + '\n- '.join(bad))
def place(p, w, h):
    tall = h > w * 1.15; S = SLOTS[('tall' if tall else 'wide') if p.get('coat') else ('tallBare' if tall else 'bare')]; out = []
    for key in ('bottom', 'coat', 'main', 'scarf', 'bag', 'shoes'):
        i = p.get(key)
        if not i: continue
        x, y, sw, sh = S['dress' if key == 'main' and not p.get('bottom') else key]
        if key == 'bottom' and not p.get('coat') and items[i][3] == 'shorts': x, sw = x + sw * .15, sw * .7
        iw, ih = Image.open(f'{ROOT}/photos/{i}.png').size; r = iw / ih; W = min(sw * w, sh * h * r); H = W / r
        out.append((key, i, x * w + (sw * w - W) / 2, y * h + (sh * h - H if key == 'shoes' or key == 'bag' and h > w else 0), W, H))
    return out
want = {}
def put(ids, pieces, hide=()):
    for k in SIZE: want[f'{k}/' + '_'.join(i for i in ids if i) + '.png'] = (k, pieces, hide)
for occ, lo, hi, ids in looks:
    main, bottom, shoes, bag = ids if len(ids) == 4 else (ids[0], None, *ids[1:])
    feet = {shoes}
    if lo < 4 or 'a' in occ:
        kind = 'tall' if items[shoes][3] == 'tall' else 'low'
        feet |= {b[2] for b in boots if set(b[0]) & set(occ) and b[1] == kind}
    any_coat = coats[0][4]
    for s in feet:
        p = dict(main=main, bottom=bottom, shoes=s, bag=bag)
        put([main, bottom, s, bag], {**p, 'coat': any_coat}, ('coat',)); put([main, bottom, s, bag, 'bare'], p)
for co in coats:
    put([co[4]], dict(coat=co[4]))
    for la in layers:
        if set(co[0]) & set(la[0]) and max(float(co[1]), float(la[1])) < min(float(co[2]), float(la[2])): put([co[4], la[4]], dict(coat=co[4], scarf=la[4]))
for la in layers:
    if 'a' in la[0]: put([la[4]], dict(coat=la[4]))
digest = {i: hashlib.sha1(open(f'{ROOT}/photos/{i}.png', 'rb').read()).hexdigest()[:10] for i in items}
def mark(f):
    k, p, hide = want[f]; return hashlib.sha1((BUILD + ''.join(digest[i] for key, i in sorted(p.items()) if i and key not in hide)).encode()).hexdigest()[:10]
def draw(f):
    k, p, hide = want[f]; w, h, z = SIZE[k]; page = Image.new('RGBA', (w * z, h * z))
    for key, i, x, y, W, H in place(p, w, h):
        if key in hide: continue
        im = Image.open(f'{ROOT}/photos/{i}.png').convert('RGBA').resize((max(1, round(W * z)), max(1, round(H * z))), Image.LANCZOS)
        layer = Image.new('RGBA', page.size); layer.paste(im, (round(x * z), round(y * z)))
        shade = Image.new('RGBA', page.size, (0, 0, 0, 255)); shade.putalpha(layer.getchannel('A').filter(ImageFilter.GaussianBlur(5)).point(lambda v: int(v * .22)))
        page = Image.alpha_composite(page, Image.alpha_composite(shade, layer))
    os.makedirs(os.path.dirname(LOOKS + f), exist_ok=True)
    imagequant.quantize_pil_image(page, dithering_level=1.0, max_colors=256).save(LOOKS + f, optimize=True)
if __name__ == '__main__':
    path = ROOT + '/tools/made.json'; made = json.load(open(path)) if os.path.exists(path) else {}
    marks = {f: mark(f) for f in want}; todo = [f for f in want if made.get(f) != marks[f] or not os.path.exists(LOOKS + f)]
    with Pool() as pool: pool.map(draw, todo)
    old = [f for f in (os.path.relpath(g, LOOKS) for g in glob.glob(LOOKS + '*/*.png')) if f not in want]
    for f in old: os.remove(LOOKS + f)
    json.dump(marks, open(path, 'w'), indent=0, sort_keys=True)
    c.pop('v', None); v = hashlib.sha1((json.dumps(c, sort_keys=True) + json.dumps(marks, sort_keys=True)).encode()).hexdigest()[:8]
    dump({'v': v, **c}); json.dump({'v': v}, open(LOOKS + 'index.json', 'w'))
    print(f'OK. {len(want)} pictures, {len(todo)} made now, {len(old)} taken away. {len(items)} pieces, {len(looks)} looks, version {v}')
