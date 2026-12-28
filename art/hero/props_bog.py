"""Болотные двойники водяных картинок: в топи всё, что колдуют маги воды, из тины. python -B hero/props_bog.py -> props_bog.png и props_bog.json
Имя: bog_<имя водяной картинки>. Страница и игра берут их сами, когда бой на болоте (fxAt, hero.gd wetname)."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
H = Path(__file__).parent
LIST = 'mag_spray mag_geyser mag_pour mag_stream mag_pool mag_poolb mag_ring mag_drop mag_wade mag_wadeb mag_curl mag_curls wavefront'.split()
PAL = np.array([(16, 20, 11), (33, 37, 17), (56, 57, 24), (80, 88, 32), (110, 124, 44), (142, 154, 66), (174, 180, 98), (200, 202, 134)])   # та же тина, что в sea.glsl и whip.gdshader
def mud(a):
    a = a.astype(float); l = (a[..., 0] * .3 + a[..., 1] * .5 + a[..., 2] * .2) / 255; k = (l ** .92 * 8).astype(int).clip(0, 7); o = a.copy()
    m = (a[..., 2] >= a[..., 0] - 12) & (a[..., 3] > 0); o[m, :3] = PAL[k][m]; return o.astype(np.uint8)
src = {}
for p in sorted(H.glob('props*.json')):
    if p.stem != 'props_bog':
        for n, m in json.loads(p.read_text(encoding='utf8')).items():
            if n in LIST: src[n] = (m, p.with_suffix('.png'))
im = {p: np.array(Image.open(p).convert('RGBA')) for _, p in src.values()}
W, x, y, row, out, cells = 1024, 1, 1, 0, {}, []
for n in sorted(src, key=lambda n: -src[n][0]['h']):
    m, p = src[n]; at = []
    for q in m['at']:
        if x + m['w'] + 1 > W: x, y, row = 1, y + row + 1, 0
        cells.append((x, y, mud(im[p][q[1]:q[1] + m['h'], q[0]:q[0] + m['w']]))); at.append([x, y]); x += m['w'] + 1; row = max(row, m['h'])
    out['bog_' + n] = dict(m, at=at, p='props_bog')
A = np.zeros((y + row + 1, W, 4), np.uint8)
for x, y, c in cells: A[y:y + c.shape[0], x:x + c.shape[1]] = c
Image.fromarray(A).save(H / 'props_bog.png', optimize=True); (H / 'props_bog.json').write_text(json.dumps(out), encoding='utf8'); print('болотных картинок', len(out), 'нет', set(LIST) - set(src), A.shape)
