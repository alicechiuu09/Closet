"""python3 tools/photo.py PIECE_ID IMAGE_FILE   cut the piece out of its plain background and save photos/PIECE_ID.png"""
import sys
from PIL import Image, ImageDraw, ImageFilter
from common import ROOT
im = Image.open(sys.argv[2]).convert('RGBA')
if im.getchannel('A').getextrema()[0] > 200:   # no cut-out yet: take away the plain ground that touches the edge
    im.thumbnail((1000, 1000), Image.LANCZOS)
    rgb = im.convert('RGB'); w, h = rgb.size; key = (255, 0, 255)
    for x, y in [(0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1), (w // 2, 0), (w // 2, h - 1), (0, h // 2), (w - 1, h // 2)]:
        p = rgb.getpixel((x, y))
        if p != key and min(p) > 225: ImageDraw.floodfill(rgb, (x, y), key, thresh=14)
    mask = Image.new('L', (w, h)); mask.putdata([0 if p == key else 255 for p in rgb.getdata()])
    im.putalpha(mask.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.8)))
box = im.getchannel('A').point(lambda v: 255 if v > 60 else 0).getbbox()
if not box: sys.exit('No piece found in this picture')
im = im.crop(box); im.thumbnail((380, 380), Image.LANCZOS)
out = Image.new('RGBA', im.size); out.paste(im); out.save(f'{ROOT}/photos/{sys.argv[1]}.png', optimize=True)
share = sum(v > 128 for v in out.getchannel('A').getdata()) / (out.width * out.height)
print('Saved', out.size, f'filled {share:.0%}. Look at photos/{sys.argv[1]}.png')
