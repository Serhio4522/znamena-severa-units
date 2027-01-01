"""Все ветки бойцов из generator/units_v7.py вместе со старыми страницами 4–7. Нужны «Тесту способностей» (app.py) и игре (znamena-severa-game/tools/export.py)"""
import sys
from pathlib import Path
REPO = Path(__file__).resolve().parents[2]
TREE = dict(merchant='MERCHANT', archer='ARCHER', skeleton='SKELETON', spirit='SPIRIT', giant='GIANT', elder='SHAMAN', mammoth='MAMMOTH', gods='GODS', boss='BOSSES', sorcerer='SORCERER', jester='JESTER_A', beast='BEASTS2', assassin='ASSASSIN')


def trees():
    """все ветки из units_v7: старые собирает build7.py, поэтому берём его функции"""
    argv = sys.argv; sys.argv = ['build7.py', str(REPO / 'source' / 'unit_trees_original.drawio.html'), 'NUL']; f = REPO / 'generator' / 'build7.py'; src = f.read_text(encoding='utf8'); g = {'__file__': str(f), '__name__': 'x'}
    exec(compile(src[:src.index("tree_page('6. Церковь'")], 'build7', 'exec'), g); sys.argv = argv; V = g['V']
    T = {b: getattr(V, t) for b, t in TREE.items()}; T['beast'] = [n for t in T['beast'] for n in t]
    T.update(peasant=g['from_drawio']('Крестьянина'), militia=V.TOWN, church=V.CHURCH, shepherd=[n for n in g['from_drawio']('Пастуха') if n['name'] != 'Оборванец'])
    for t in T.values(): V.mark_final(t)
    return V, T, g['resolve']
