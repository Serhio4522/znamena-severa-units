"""Картинки бойцов страниц 4–7 для unit_trees_v7:  python -B pics.py
Бойцов рисует folk.py. Картинки ложатся в idle64, список имён и размеров в pics.json, оттуда их берёт generator/build7.py"""
import sys, json
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
HERE = Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parent)]
import engine, folk


def one(job):
    b, k = job; u = folk.BR[b][k](); im = engine.frame(u, dict(engine.poses(u, 'idle')[1], blink=False), arrows=False).compose(('fxback', 'fxfront')); q = im.getbbox()
    x0, y0, x1, y1 = q; w = max(64, x1 - x0); h = max(64, y1 - y0); x = (x0 + x1 - w) // 2; im.crop((x, y1 - h, x + w, y1)).save(HERE / 'idle64' / (u.id + '.png'), optimize=True)
    return u.name, [u.id, w, h, getattr(u, 'scale', 1)]


if __name__ == '__main__':
    (HERE / 'idle64').mkdir(exist_ok=True)
    with ProcessPoolExecutor(6) as ex: out = {b: dict(ex.map(one, [(b, k) for k in range(len(l))])) for b, l in folk.BR.items()}
    (HERE / 'pics.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8'); print({b: len(l) for b, l in out.items()})
