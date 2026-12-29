"""Крестьянин и стог сена: строка hay (подцепил вилами охапку и кинул во врага) и строка rake (сам, без кнопки, ворошит стог).
Стог стоит справа вплотную: кадры 0–3 смотрят на стог, с кадра TURN боец смотрит на врага. На кадре HIT охапка слетает с вил."""
import math
from crits_pa import K, mix, WIDE, LUNGE
from crits_op import two, done
from kit import M, ramp
M.setdefault('straw_', ramp('4a3218', '8a6428', 'c09a44', 'dcbc68', 'f2dc98'))
TURN, HIT = 4, 6
def bundle(a, n, L=27):
    """охапка на зубьях: ком соломы с торчащими стеблями. n — размер, 1 полная"""
    y = -L - 5; r = 10 * n
    a.S('straw_', -r * 1.15, y + 4, -r, y - 2, -r * .45, y - r * .62, r * .1, y - r * .45, r * .6, y - r * .7, r * 1.1, y - 1, r * 1.05, y + 4, r * .3, y + 6, -r * .5, y + 5, vol=3)
    for i in range(15):                                       # стебли торчат во все стороны, ком рыхлый
        q = i * 2.4; x, z = math.cos(q) * r, math.sin(q) * r * .6; k = .9 + .5 * ((i * .377) % 1)
        a.l('straw_', (0, 4, 1, 3)[i % 4], 1.3, x * .3, y + z * .3, x * k * 1.15 + 1.5 * math.sin(i), y + z * k)
def seq(u, ks): return [dict(k, t=i / 10) for i, k in enumerate(done(u, ks + [mix(ks[-1], K(u), .55), K(u)], 99))]
def pitch(u):
    s = K(u, **two((52, 44), 104), lean=15, dx=11, bob=4, feet=LUNGE, mouth=1)
    return seq(u, [K(u, **two((38, 42), 92), lean=-7, dx=-4, bob=2, feet=WIDE), s, dict(s, dx=13, bob=5, hay=.7), K(u, **two((47, 30), 40), lean=-4, dx=5, bob=1, feet=WIDE, hay=1),
                   K(u, **two((40, 15), -14), away=True, lean=-9, dx=-3, bob=1, feet=WIDE, hay=1), K(u, **two((34, 12), -38), away=True, behind=True, lean=-14, dx=-6, bob=3, feet=WIDE, mouth=1, hay=1),
                   K(u, **two((52, 24), 62), lean=12, dx=9, bob=2, feet=LUNGE, mouth=1), K(u, **two((52, 34), 88), lean=13, dx=9, bob=3, feet=LUNGE)])
def rake(u):
    s = K(u, **two((50, 42), 100), lean=11, dx=9, bob=3, feet=WIDE)
    return seq(u, [K(u, **two((42, 42), 84), lean=2, dx=3, bob=1, feet=WIDE), s, dict(s, dx=11, hay=.45), K(u, **two((48, 32), 58), lean=2, dx=6, bob=1, feet=WIDE, hay=.7),
                   K(u, **two((47, 27), 36), lean=-4, dx=5, feet=WIDE, hay=.6), K(u, **two((49, 36), 84), lean=6, dx=7, bob=1, feet=WIDE), dict(s, bob=4)])
ACTS = {'kr_krestyanin': dict(hay=(pitch, 11, HIT), rake=(rake, 7, 0))}
def acts(i): return [(a, f) for a, (_, f, _h) in ACTS.get(i, {}).items()]
