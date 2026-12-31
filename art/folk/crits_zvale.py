"""Критические и вторые удары Долины великанов: Мамонт и Великан-шаман. Мамонт в крите встаёт на дыбы и вгоняет бивни сверху, вторым обычным ударом топчет передними ногами.
Шаманы бьют чарами: крит — тот же снаряд с большего размаха, второй удар — чары с ладони, из-под земли или с разгона посоха."""
import mammoths
MOVES = {}; FX = {}; KICKS = {}
for U in mammoths.ALL:
    MOVES[U.id] = (lambda u: u.crush(), 6); KICKS[U.id] = (lambda u: u.stomp(), 4)
    FX[U.id] = dict(w=300 + 20 * U.tier, k=[['fx', 0, 'star_steel'], ['snd', 0, 'roar_bear*.5@.6+blunt_hit@.6']])

import engine, elders
from crits_col import palm, spin, sweep, ball, rays, H, P
from crits_spi import drummer
from crits_zsecond import twice


def bolt(u):
    """вскинул посох над головой, набрал силу и послал её всем телом"""
    m = u.smear; t = lambda x, y, q: (x + engine.d(q)[0] * u.wlen, y + engine.d(q)[1] * u.wlen); w = lambda q, r, k, **o: H(47, 20, q, off=(10, 26), lean=k, dx=k * .4, away=True, mouth=1, extra=ball(*t(47, 20, q), r, m, 6, r * 20), **o)
    return P(u, H(52, 36, 0, lean=-1, bob=1), w(-6, 3, -5), w(-10, 5.4, -9, dy=-2), w(-12, 7.4, -12, dy=-3), H(56, 37, 58, off=(8, 34), lean=13, dx=9, bob=3, stride=.8, mouth=1, extra=rays(*t(56, 37, 58), m, 5, 15, 9)), H(55, 38, 60, off=(8, 36), lean=12, dx=8, bob=3, stride=.8, mouth=1), H(53, 41, 28, lean=4, dx=4, stride=.4), {})


HUE = dict(rune=('aqua', '6fe4e6', 'stone_hit*.7@1.2+mg_spark*.6'), herb=('green', '9ac85a', 'potions*.8+mg_hex*.6@1.3'), frostb=('ice', 'c4e4f2', 'ice_pierce+frost_crack*.6'))
for U in elders.ALL:
    if U.kind == 'beat':
        MOVES[U.id] = (lambda u: drummer(u, 'gold' if u.tier < 3 else 'flame', 1), 4); KICKS[U.id] = (twice, twice.at)
        FX[U.id] = dict(w=300 + 20 * U.tier, k=[['toll', 0, 2, 'f4a070'], ['fx', 0, 'star_red'], ['snd', 0, 'drum@.7+blunt_hit*.6']]); continue
    c, t, s = HUE[U.smear]; f = {'rune': sweep, 'herb': palm, 'frostb': spin}[U.smear]
    MOVES[U.id] = (bolt, 4); KICKS[U.id] = (f, engine.HIT)
    FX[U.id] = dict(w=300 + 20 * U.tier, k=[['fx', 0, 'star_' + ('soul' if c == 'green' else c)], ['fling', 0, 'nudge', 380], ['snd', 0, s]], shot=dict(big=1.5 + .08 * U.tier, trail=t), size=.7 + .05 * U.tier)
