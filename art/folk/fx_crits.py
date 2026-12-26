"""Эффекты критических ударов для страницы «Тест способностей»: переносит LIST из scripts/crit.gd игры в crits_fx.json, чтобы страница и игра показывали одно и то же.
python -B folk/fx_crits.py путь/к/crit.gd        всё из одной игры
python -B folk/fx_crits.py pa_,lov_=путь ce_=путь   ветки из разных копий
Пути запоминаются (_src), и сборка страницы (app.py) каждый раз перечитывает их сама. Когда игра в папке автора новее копий, берётся она."""
import re, json, sys
from pathlib import Path
J = Path(__file__).with_name('crits_fx.json'); HOME = Path(__file__).resolve().parents[3] / 'znamena-severa-game' / 'scripts' / 'crit.gd'
def read(f):
    T = {}
    for l in Path(f).read_text(encoding='utf8').splitlines():
        m = re.match(r'\t(\w+) = (\{n = .*\}),?\s*(#.*)?$', l)
        if not m: continue
        try: q = eval(re.sub(r'(\w+) = ', r'"\1": ', m[2]), {'__builtins__': {}}, dict(true=1, false=0))
        except Exception as e: print('крит не прочитан:', m[1], e); continue
        q.pop('n'); T[m[1]] = q
    return T
def load(src=None):
    old = json.loads(J.read_text(encoding='utf8')) if J.exists() else {}; src = src or old.pop('_src', {}) or {'': 'game'};      # game — соседняя папка znamena-severa-game
     old.pop('_src', 0); T = dict(old)
    for p, f in src.items():
        f = Path(f)
        if HOME.exists() and (not f.exists() or HOME.stat().st_mtime > f.stat().st_mtime): f = HOME
        if f.exists(): T.update({k: v for k, v in read(f).items() if k.startswith(tuple(p.split(',')))})
    s = '{\n' + ',\n'.join(f'"{k}": ' + json.dumps(v, ensure_ascii=False) for k, v in [('_src', src), *T.items()]) + '\n}\n'
    if not J.exists() or J.read_text(encoding='utf8') != s: J.write_text(s, encoding='utf8')
    return T
if __name__ == '__main__': print('критов', len(load(dict(a.rsplit('=', 1) if '=' in a else ('', a) for a in sys.argv[1:]))))
