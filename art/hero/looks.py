"""Облики веток главных героев: герой тот же, меняются одежда, оружие и свита. Способности веток — generator/heroes_v8.py.
Маг: looks_mag.py и looks_time.py, Паладин: looks_pal.py, Лучник: looks_arc.py, Скелет: looks_ske.py. Общие детали: gearkit.py.
Критические удары (позы): CRIT, id -> (функция поз, кадр удара); что происходит у цели — scripts/crit.gd игры."""
import importlib
from pathlib import Path
from heroes import ALL as BASE
ALL = [*BASE]; CRIT = {}; KICK = {}; PARENT = {}
for _n in ('looks_mag', 'looks_time', 'looks_pal', 'looks_arc', 'looks_ske'):
    if Path(__file__).with_name(_n + '.py').exists(): _m = importlib.import_module(_n); ALL += _m.ALL; CRIT.update(_m.CRIT); KICK.update(getattr(_m, 'KICK', {}))
# у начальных героев тоже есть свой критический удар
import looks_mag as _g, looks_arc as _r, crits_ce as _c
CRIT.update(hero_mag=(_g.whirl, 4), hero_paladin=(_c.crosscut, 4), hero_luchnik=(_r.aimed, next(j for j, q in enumerate(_r.aimed(BASE[2]())) if q.get('shot'))), hero_skelet=(_c.crosscut, 4))
def _keep(f): return lambda u, a, p: (setattr(u, 'at_', a.tr(0, 0)), f(u, a, p)) and None
BASE[2].weapon = _keep(BASE[2].weapon); BASE[2].tether = None      # где кисть: по ней считается вылет критического выстрела (Arc пишет её сам)
import crit_moves; crit_moves.install(ALL, CRIT)
import blows; blows.install(ALL, CRIT)
import anyone; anyone.dress(__import__('looks'), legs=False)      # следы удара вокруг пояса (extra) рисует общая обвязка
