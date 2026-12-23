"""Быстрый просмотр кадров на поле из гексов, ничего в папках веток не меняет:
python -B preview.py merchant|archer|skeleton|spirit id[,id] idle,attack_side,attack_up [файл.png] [увеличение]
Клетка бойца подсвечена голубым: всё, что висит на нём постоянно (снег, дымка, искры), должно помещаться в неё."""
import sys, importlib
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw
import branch                                                  # настраивает пути
import engine
from kit import N, OX, OY
W, H = engine.HEX


def ground():
    im = Image.new('RGB', (N * 2, N), (74, 106, 80)); d = ImageDraw.Draw(im); a, b = W / 2, H * 2 / 3
    for r in (-2, -1, 1, 2, 0):
        for c in range(-2, 6):
            x, y = OX + 30 + (c + (r % 2) / 2) * W, OY + 52 + r * H; own = r == 0 and c == 0
            d.polygon([(x, y - b), (x + a, y - b / 2), (x + a, y + b / 2), (x, y + b), (x - a, y + b / 2), (x - a, y - b / 2)], fill=(78, 114, 104) if own else None, outline=(120, 170, 205) if own else (58, 84, 64))
    return im


def one(j):
    """широкий кадр: у дальних умений справа видна далёкая цель"""
    br, i, a, f, wide = j; u = {x.id: x for x in importlib.import_module(branch.MOD[br]).ALL}[i](); ps = branch.poses(br, u, a); fr = branch.FRAME.get(br, engine.frame)
    if f >= len(ps): return None
    im = Image.new('RGBA', (N * (1 + wide), N)); im.paste(fr(u, ps[f]).compose(), (0, 0))
    if wide and getattr(u, 'far', ()): im.paste(fr(u, ps[f], view=N).compose(), (N, 0))
    return im


if __name__ == '__main__':
    br, ids, acts = sys.argv[1], sys.argv[2].split(','), sys.argv[3].split(','); out = sys.argv[4] if len(sys.argv) > 4 else 'preview.png'; z = int(sys.argv[5]) if len(sys.argv) > 5 else 2
    wide = acts == ['skill']; jobs = [(br, i, a, f, wide) for i in ids for a in acts for f in range(10)]; C = N * (1 + wide); G = ground().crop((0, 0, C, N)); S = Image.new('RGB', (C * 10, N * len(jobs) // 10), (74, 106, 80))
    with ProcessPoolExecutor(4) as ex:
        for k, im in enumerate(ex.map(one, jobs, chunksize=5)):
            if im: c = G.copy(); c.paste(im, (0, 0), im); S.paste(c, (k % 10 * C, k // 10 * N))
    S.resize((S.width * z, S.height * z), 0).save(out); print(out)
