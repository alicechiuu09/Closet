import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SHAPES = 'coat puffer fur short leather roll knit cable stripe vneck cardi off shirt vest tee tank bustier pants jeans shorts skirt lace dress halter ankle tall loafer slipper sneaker flap bag tote scarf'.split()
def load(): return json.load(open(ROOT + '/closet.json'))
def dump(d):
    body = ',\n'.join(json.dumps(k) + ': ' + ('[\n' + ',\n'.join('  ' + json.dumps(x, ensure_ascii=False) for x in v) + '\n]' if isinstance(v, list) else json.dumps(v)) for k, v in d.items())
    open(ROOT + '/closet.json', 'w').write('{\n' + body + '\n}\n')
