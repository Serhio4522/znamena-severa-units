"""Портреты: боец целиком, ноги у нижнего края, сам он посередине. Что выше головы — крылья, секира, туча — выходит за рамку сверху на UP точек.
Берёт готовый лист бойца art/units. Зовёт export.py data. Рисует D.pic (scripts/data.gd)."""
from pathlib import Path
import numpy as np
from PIL import Image
GAME = Path(__file__).resolve().parents[1]; S, UP, W = 64, 14, 17
def build(D):
    P = Image.new('RGBA', (W * S, -(-len(D) // W) * (S + UP))); seen = {}
    for i, u in D.items():
        sp = u['sp']; art = u.get('art', i)
        if art not in seen:
            f = sp['fr'][sp['an']['idle'][0]]; im = Image.open(GAME / 'art' / 'units' / (art + '.png')).convert('RGBA').crop((f[0], f[1], f[0] + f[2], f[1] + f[3])); a = np.array(im)[..., 3] > 60; hero = i.startswith('hero_')
            # середина: пояс и ноги бойца, а не крылья и древко
            low = a[int(np.clip(-26 - f[5], 0, f[3] - 6)):]; xs = np.nonzero(low.any(0))[0]; mid = f[4] + (xs[0] + xs[-1] + 1) / 2 if len(xs) else 0; c = f[4] + f[2] / 2
            x = round(c) if f[2] <= S and not hero else round(float(np.clip(c, -6, 6))) if f[2] <= S + 4 else round(float(np.clip(mid, -5, 5)))
            y1 = min(f[5] + f[3], 5) if hero else f[5] + f[3]; k = seen[art] = len(seen); q = Image.new('RGBA', (S, S + UP)); q.paste(im, (f[4] - x + S // 2, f[5] - y1 + S + UP)); P.paste(q, (k % W * S, k // W * (S + UP)))
        sp['pic'] = seen[art]
    P.crop((0, 0, P.width, -(-len(seen) // W) * (S + UP))).save(GAME / 'art' / 'portraits.png', optimize=True); print('портретов', len(seen))
