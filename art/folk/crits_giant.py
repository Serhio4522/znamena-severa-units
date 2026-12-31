"""Второй обычный удар великанов и купцов: короткий и тяжёлый, без вспышек. Рука всегда идёт со своей стороны, вторая остаётся на месте."""
import engine, sys
from kit import d
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1] / 'merchant'))
from crits_two import backhand, ram, P
MOVES = {}; FX = {}; KICKS = {}


def slam(u):
    """оба кулака взлетели над головой и рухнули на врага"""
    return P(u, dict(hand=(50, 34), off=(13, 34), lean=-3), dict(hand=(44, 13), off=(20, 13), lean=-7, dx=-2, away=True, bob=-1), dict(hand=(41, 8), off=(24, 8), lean=-10, dx=-4, away=True, bob=-2, mouth=1), dict(hand=(56, 16), off=(38, 16), lean=5, dx=4, away=True, mouth=1, stride=.5),
             dict(hand=(63, 48), off=(47, 50), lean=17, dx=9, bob=4, mouth=1, stride=.9), dict(hand=(62, 50), off=(46, 52), lean=16, dx=9, bob=5, mouth=1, stride=.9), dict(hand=(54, 46), off=(24, 48), lean=5, dx=4, bob=1, stride=.3), {})
def hook(u):
    """той же рукой снизу вверх, под челюсть. Вторая рука не двигается"""
    b = dict(off=u.off, wa=u.wa)
    return P(u, dict(b, hand=(53, 50), lean=2, bob=2), dict(b, hand=(50, 55), lean=7, dx=-3, bob=5), dict(b, hand=(48, 56), lean=9, dx=-5, bob=6, stride=-.4), dict(b, hand=(58, 50), lean=5, dx=4, bob=3, stride=.6),
             dict(b, hand=(65, 26), lean=-2, dx=10, dy=-3, bob=-1, stride=1, mouth=1), dict(b, hand=(61, 13), lean=-7, dx=9, dy=-4, bob=-2, stride=.9, mouth=1), dict(b, hand=(55, 36), lean=1, dx=4, stride=.3), {})
def bump(u):
    """отвёл плечи назад и с шага двинул врага пузом"""
    b = dict(wa=u.wa)
    return P(u, dict(b, hand=(54, 44), off=(6, 44), lean=-2), dict(b, hand=(52, 40), off=(3, 40), lean=6, dx=-5, bob=3), dict(b, hand=(50, 40), off=(1, 41), lean=9, dx=-8, bob=5, stride=-.5), dict(b, hand=(52, 34), off=(4, 36), lean=-4, dx=8, bob=0, stride=.7),
             dict(b, hand=(50, 28), off=(1, 32), lean=-14, dx=20, dy=-3, bob=-1, stride=1, mouth=1), dict(b, hand=(50, 30), off=(2, 34), lean=-12, dx=19, stride=.9, mouth=1), dict(b, hand=(53, 42), off=(7, 43), lean=-3, dx=8, stride=.4), {})

def _two(u, *ks):
    """обе руки не отпускают рукоять"""
    out = P(u, *ks)
    for k in out: x, y = d(k['wa']); k['off'] = (k['hand'][0] - x * u.haft, k['hand'][1] - y * u.haft)
    return out
def wide(u):
    """огромным молотом сбоку, на уровне пояса"""
    h = lambda x, y, q, **k: dict(hand=(x, y), wa=q, **k)
    return _two(u, h(42, 42, 0, lean=-3, bob=1), h(34, 40, -58, lean=-9, dx=-3, bob=2, behind=True), h(31, 41, -74, lean=-12, dx=-5, bob=3, behind=True, stride=-.4), h(44, 45, 150, lean=5, dx=4, bob=3, stride=.5, smear=(230, 150)),
                h(50, 46, 98, lean=12, dx=8, bob=3, stride=.9, mouth=1, smear=(190, 98)), h(50, 43, 82, lean=10, dx=8, bob=2, stride=.8), h(47, 40, 50, lean=3, dx=3, stride=.3), {})
def rise(u):
    """молот идёт снизу вверх и подбрасывает"""
    h = lambda x, y, q, **k: dict(hand=(x, y), wa=q, **k)
    return _two(u, h(45, 46, 88, lean=3, bob=2), h(43, 50, 118, lean=7, dx=-2, bob=4), h(42, 51, 126, lean=9, dx=-4, bob=5, stride=-.3), h(48, 50, 108, lean=6, dx=4, bob=3, stride=.5, smear=(140, 108)),
                h(51, 43, 76, lean=4, dx=9, bob=1, stride=.9, mouth=1, smear=(150, 76)), h(51, 37, 46, lean=-3, dx=8, stride=.7), h(48, 40, 46, dx=3, stride=.3), {})


for f, l in ((slam, 'zhelezny_titan nesokrushimy gruda_myshts buyan'), (hook, 'stalnoy_titan tolstosum'), (bump, 'ogromny_velikan shipasty_gromila zadira'), (ram, 'vozhak_velikanov'), (wide, 'velikan kostolom goliaf skovanny_vozhak'), (rise, 'strazh_vrat zhelezny_velikan zhelezny_krushitel zemlekrushitel')):
    for i in l.split(): KICKS[i] = (f, engine.HIT)


def poke(u):
    """короткий тычок остриём с шага, оружие идёт прямо"""
    b = dict(off=u.off)
    return P(u, dict(b, hand=(42, 38), wa=60, lean=-3), dict(b, hand=(35, 36), wa=80, lean=-8, dx=-3, bob=1), dict(b, hand=(33, 36), wa=84, lean=-10, dx=-4, bob=2, stride=-.4), dict(b, hand=(48, 36), wa=88, lean=6, dx=5, stride=.6), dict(b, hand=(58, 37), wa=92, lean=14, dx=11, bob=1, stride=1, mouth=1), dict(b, hand=(56, 37), wa=92, lean=12, dx=10, bob=1, stride=.9), dict(b, hand=(48, 40), wa=50, lean=3, dx=4, stride=.3), {})
import units
for U in units.ALL:
    if U.id not in KICKS: KICKS[U.id] = (backhand if U.kind == 'swing' or U.kind == 'thrust' and U.tier > 2 else poke, engine.HIT)
