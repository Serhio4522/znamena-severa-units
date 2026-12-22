#!/usr/bin/env python3
"""Frame strip helper for gallery.mjs.
  strip.py OUT LABEL frame1.png frame2.png ...   -> frames side by side with a label bar
  strip.py --stack OUT strip1.png strip2.png ... -> strips stacked vertically
"""
import sys
from PIL import Image, ImageDraw

args = sys.argv[1:]
if args[0] == '--stack':
    out, files = args[1], args[2:]
    ims = [Image.open(f).convert('RGB') for f in files]
    w = max(i.width for i in ims)
    sheet = Image.new('RGB', (w, sum(i.height for i in ims)), (20, 24, 43))
    y = 0
    for i in ims:
        sheet.paste(i, (0, y))
        y += i.height
    sheet.save(out)
else:
    out, label, files = args[0], args[1], args[2:]
    ims = [Image.open(f).convert('RGB') for f in files]
    h = max(i.height for i in ims)
    pad = 4
    sheet = Image.new('RGB', (sum(i.width for i in ims) + pad * (len(ims) + 1), h + 22), (20, 24, 43))
    ImageDraw.Draw(sheet).text((6, 4), label, fill=(255, 255, 255))
    x = pad
    for i in ims:
        sheet.paste(i, (x, 20))
        x += i.width + pad
    sheet.save(out)
