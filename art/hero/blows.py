"""Критические удары ближнего боя у героев: только красивый удар тем, что в руках. Ничего не призывается, вокруг бойца ничего не светится.
Обычный удар идёт сверху, поэтому крит виден сразу: сбоку в живот, снизу вверх, крест-накрест, с разворота или глубокий выпад.
Что видно у цели, решает melee_fx.py."""
import math
from looks_time import P
from looks_pal import spin
from crits_ce import crosscut, lowmace, leap, verdict, rise
import arms
from crit_moves import skewer
z = lambda x, y, wa, **k: dict(hand=(x, y), wa=wa, **k)


def scythed(m, q0, q1, w=1.):
    """след удара вокруг пояса: плоская дуга, за спиной тонкая, у живота врага самая широкая"""
    def f(a, p, u):
        R = 24 + u.wlen * .62; o, n = [], []
        for i in range(21):
            t = i / 20; q = math.radians(q0 + (q1 - q0) * t); c, s = math.cos(q), math.sin(q); k = w * 9 * t ** 1.3
            o += [32 + c * R, 40 + s * R * .3]; n = [32 + c * (R - k), 40 + s * (R * .3 - k * .55)] + n
        a.flat(m, 3, *o, *n); a.l(m, 4, 1.5, *o[14:])
    return f
def belly(u):
    """сбоку в живот: оружие уходит за спину и проносится поперёк, на уровне пояса, всем поворотом корпуса"""
    m = u.smear; two = getattr(u, 'two', 0)
    ks = P(u, z(43, 41, -30, lean=-3, bob=1), z(29, 41, -82, lean=-9, dx=-4, bob=3, stride=-.5, behind=True), z(23, 41, -96, lean=-13, dx=-6, bob=4, stride=-.7, behind=True, mouth=1),
           z(42, 45, 128, lean=5, dx=5, bob=4, stride=.6, extra=scythed(m, 205, 75, .7)), z(56, 40, 92, lean=13, dx=11, bob=3, stride=1, mouth=1, extra=scythed(m, 175, 8, 1.25)), z(56, 38, 82, lean=12, dx=11, bob=3, stride=1, mouth=1, extra=scythed(m, 90, -12, .7)), z(52, 38, 58, lean=6, dx=6, bob=1, stride=.5), {})
    return arms.gripped(u, ks) if two else ks
def rising(u):
    """снизу вверх: клинок от самой земли идёт через всю грудь врага и замирает над головой"""
    ks = lowmace(u); return arms.gripped(u, ks) if getattr(u, 'two', 0) else ks
MOVE = {}
for f, ids in ((crosscut, 'paladin svetonosets nechist kara mstitel mechnik nenasytnyy korol knyaz vzglyad cherep'), (belly, 'obet brat desnitsa zhizn rassvet rassekayushchiy stuzha krov_knyaz smert polkovodets uzhas koshmar pokoy vechnyy_knyaz hor sklep'),
               (rising, 'bastion svet vrachuyushchiy svetoch zarya sokrushitel vershitel budyashchiy sobiratel vopyashchiy'), (rise, 'nepreklonny voskresenie'), (verdict, 'posledniy gnev_nebes'),
               (skewer, 'styag znamya zastupnik solntse vechnyy_holod pyushchiy druzhina drakon drakon_bez kamen_vzor'), (leap, 'otets pravosudie merzlota iney ne_umiraet'), (spin, 'vikhr kosar')):
    for i in ids.split(): MOVE[i] = f
def bare(f):
    """та же поза без сияния вокруг бойца"""
    def g(u):
        ks = f(u)
        for k in ks: k.pop('light', 0); k.pop('power', 0); k['charge'] = 0
        return ks
    g.__name__ = f.__name__; return g
BARE = {}
def install(ALL, CRIT):
    for U in ALL:
        u = U()
        if u.kind not in ('swing', 'thrust'): continue
        s = U.id.split('_', 2)[2] if U.id.count('_') > 1 else U.id.split('_')[1]; f = MOVE.get(s) or CRIT[U.id][0]
        if s == 'skelet': f = crosscut
        n = 4 if s in MOVE or s == 'skelet' else CRIT[U.id][1]
        if f is crosscut: n = 4
        if f is leap or f is verdict: n = 5
        CRIT[U.id] = (BARE.setdefault(f, bare(f)), n)
