"""Значки способностей и эффектов: способность рисуется НАД целью в шестиугольнике, эффект ПОД целью в кружке.
python -B icons.py  ->  icons/icons.png (в ряд, клетка 16x16) и icons/icons.json (имя -> номер)"""
import json, math
import branch                                                  # настраивает пути
from kit import Art, OX, OY, INK
from units import clover, dice, pouch
from archers import eye
from skeletons import smallskull
from spirits import flake
from branch import ART
K = INK; C = 16


def flask(mat, mark=None):
    def f(a):
        a.S('white', -2, -6, 2, -6, 2, -2, 5.4, 3, 3.6, 6, -3.6, 6, -5.4, 3, -2, -2, vol=1); a.S(mat, -3.6, .6, 3.6, .6, 5, 3.4, 3.2, 5.6, -3.2, 5.6, -5, 3.4, vol=2, ink=False); a.L('leath', 2.6, -2, -6.4, 2, -6.4, vol=0)
        if mark == 'dot': [a.R(K, x, 2, 1.6, 1.8, ink=False, vol=0) for x in (-2.8, 1)]
        if mark == 'chain': a.l('white', 4, 1.4, -5, -1, 5, 5.4); a.l('white', 4, 1.4, 5, -1, -5, 5.4)
    return f


def sword(a, broken=False):
    with a.at(0, 0, 40):
        if broken: a.S('steel', -1.8, 2, 1.8, 2, 1.8, -1.6, .2, .2, -1.8, -2, vol=1); a.S('steel', -.4, -4, 2.8, -5, 2, -8, .6, -8, vol=1)
        else: a.S('steel', -1.8, 2, 1.8, 2, 1.8, -5.4, 0, -8, -1.8, -5.4, vol=1)
        a.L('gold', 2.2, -3.6, 3, 3.6, 3, vol=0); a.L('leath', 2, 0, 4, 0, 7, vol=0)


def shield(a): a.S('blue', -5.6, -5.4, 0, -6.8, 5.6, -5.4, 5, 2, 0, 7, -5, 2, vol=2); a.l('gold', 4, 1.6, 0, -4.6, 0, 4.4); a.l('gold', 4, 1.6, -3.4, -1.4, 3.4, -1.4)


def arrows(n, mat='steel'):
    def f(a):
        for i in range(n):
            with a.at((i - (n - 1) / 2) * 4.4, abs(i - (n - 1) / 2) * 1.4, (i - (n - 1) / 2) * 14 + 0): a.L('wood', 1.5, 0, 6, 0, -3, vol=0); a.P(mat, -2.6, -2.6, 0, -7.4, 2.6, -2.6, vol=1); a.L('red', 2.6, 0, 5, 0, 6.4, vol=0)
    return f


def puppet(a):
    a.L('gold', 2, -5.4, -6, 5.4, -6, vol=0); [a.l('viol', 4, 1, x, -5, x * .9, y) for x, y in ((-4.6, 2), (4.6, 2), (0, -2))]
    a.L('purp', 2.4, -4.4, 2.4, 4.4, 2.4, vol=0); a.E('viol', 0, -.6, 2.8, 2.7, vol=1); a.L('purp', 3.4, 0, 3, 0, 4, vol=0); [a.L('purp', 1.8, x * .5, 4.4, x, 7, vol=0) for x in (-2.4, 2.4)]


def ghost(a): a.S('ice', -4.8, 6, -5, -2, 0, -7, 5, -2, 4.8, 6, 2.4, 4, 0, 6.4, -2.4, 4, vol=2); [a.E(K, x, -1.4, 1.2, 1.8, vol=0, ink=False) for x in (-2, 2)]


def target(a): a.E('ruby', 0, 0, 6.6, 6.6, vol=1); a.E('white', 0, 0, 4.4, 4.4, vol=0, ink=False); a.E('ruby', 0, 0, 2.2, 2.2, vol=0, ink=False)


def boot(a): a.S('leath', -3, -6.4, 2, -6.4, 2, 1, 6, 2.6, 6, 5.6, -3.4, 5.6, vol=2); a.l('white', 4, 1.2, -6.6, -1, -4.4, -1); a.l('white', 4, 1.2, -7, 2.4, -4.6, 2.4)


def bubble(a): a.S('white', -6.4, -5.6, 6.4, -5.6, 6.6, 1.6, 1, 2.6, -3.4, 6.4, -2.6, 2.4, -6.4, 1.6, vol=0); a.L('red', 2, 0, -4, 0, -1.6, vol=0, ink=False); a.R('red', -1, .2, 2, 1.6, vol=0, ink=False)


def pawprint(a): a.S('red', 0, -.6, 4.4, 2.6, 3.6, 5.6, 0, 5, -3.6, 5.6, -4.4, 2.6, vol=2); [a.E('red', x, y, 1.9, 2.4, vol=1) for x, y in ((-5.2, -1.4), (-2, -4.8), (2, -4.8), (5.2, -1.4))]


def flame(a): a.S('flame', 0, 7, -5.4, 4.4, -5, -.6, -2.6, 1, -1.4, -7, 3, -2.6, 4, -4.4, 5.6, 1.6, 4, 5.6, vol=2); a.S('glow', 0, 6, -2.4, 3.6, 0, -.4, 2.6, 3.4, vol=0, ink=False)


def jaws(a): a.L('steel', 2.4, -6, 3.6, 0, 5.4, vol=1); a.L('steel', 2.4, 6, 3.6, 0, 5.4, vol=1); [a.P('white', x - 1.6, 3.6, x + k, -4.4, x + 1.6, 3.6, vol=1) for x, k in ((-5, 1.6), (-1.7, .6), (1.7, -.6), (5, -1.6))]


def scythe(a): a.L('wood', 1.8, -3, 7, 2, -5.4, vol=0); a.S('steel', 3, -6.6, -2, -7.4, -6.6, -2.4, -2, -4.6, 2, -4, vol=1)


def fist(a): a.S('gold', -5.4, -3, -3.6, -5.4, 4, -5.4, 6, -2.6, 5, 4, -4, 4.6, vol=2); [a.l('dgold', 1, 1, x, -4.6, x, -.6) for x in (-2, .8, 3.4)]


def quake(a): a.S('dfur', -6.6, 6, -4, 1, -1, 3.4, 0, -4, 3, 1.6, 5, 0, 6.8, 6, vol=2); a.l('gold', 4, 1.4, -5, -3, -3, -6); a.l('gold', 4, 1.4, 5, -3, 3.6, -6)


def wind(a): a.l('white', 4, 1.8, -6, -3, 3, -3, 5, -5, 3, -6.6); a.l('ice', 3, 1.8, -6.6, .6, 6, .6); a.l('white', 4, 1.8, -4, 4, 2, 4, 4, 6, 2, 7)


def shout(a): a.P('dusk', -6, -2.4, -1, -5, -1, 5, -6, 2.4, vol=1); [a.l('viol', 4, 1.5, 1 + r, -2 - r, 2.4 + r * 1.2, 0, 1 + r, 2 + r) for r in (0, 2.6)]


def crown(a): a.S('gold', -6, 4.6, -6.4, -3.6, -3, 0, 0, -6, 3, 0, 6.4, -3.6, 6, 4.6, vol=2); a.E('ruby', 0, 1.6, 1.5, 1.5, vol=0)


def heart(a): a.S('red', 0, 6.4, -6, 0, -5, -5, -2, -5.4, 0, -3, 2, -5.4, 5, -5, 6, 0, vol=2)


def scaled(f, s, x=0, y=0):
    def g(a):
        with a.at(x, y, 0, s): f(a)
    return g


ICONS = dict(
    coin=scaled(lambda a: a.coin(0, 0, 6.2), 1), purse=scaled(lambda a: pouch(a, 0, 0, 1, 'tan'), .82, 0, 1), dice=lambda a: dice(a, 0, 0, 10.4, 5), clover=lambda a: clover(a, 0, -1, 1.25), shield=shield, sword=sword, weak=lambda a: sword(a, True),
    arrow=arrows(1), arrow2=arrows(2), arrow3=scaled(arrows(3), .92), pierce=arrows(1, 'gold'), eye=lambda a: eye(a, 0, 0, .56, 'aqua'), leaf=lambda a: a.S('green', -5.6, 5.6, -5, -2, 1, -6.4, 6.4, -6.6, 5.4, 0, 0, 5, vol=2).l('lime', 4, 1.2, -6, 6, 4, -4),
    poison=flask('lime'), plague=flask('green', 'dot'), curse=flask('viol', 'chain'), paw=pawprint, trap=jaws, slow=scaled(boot, .92), frost=lambda a: flake(a, 0, 0, 6.6, 0, 'ice', 2), skull=lambda a: smallskull(a, 0, 0, 1.05),
    fear=lambda a: smallskull(a, 0, 0, 1.05, 0, 'viol'), puppet=scaled(puppet, .92), ghost=ghost, mark=target, taunt=scaled(bubble, .92), fire=flame, scythe=scaled(scythe, .9), fist=fist, quake=quake, wind=wind, shout=shout, crown=crown, heart=heart)


def build():
    from PIL import Image
    sh = Image.new('RGBA', (C * len(ICONS), C))
    for i, f in enumerate(ICONS.values()):
        a = Art(); a.layers.clear(); a.order.clear(); a.nofolk = 0; a.use('fx')
        with a.at(0, 0): f(a)
        im = a.compose(); b = im.getbbox(); w, h = b[2] - b[0], b[3] - b[1]; q = im.crop(b)
        if w > C or h > C: print('великоват', list(ICONS)[i], w, h); q = q.crop((max(0, (w - C) // 2), max(0, (h - C) // 2), min(w, (w + C) // 2), min(h, (h + C) // 2)))
        sh.paste(q, (i * C + (C - q.width) // 2, (C - q.height) // 2))
    d = ART / 'icons'; d.mkdir(exist_ok=True); sh.save(d / 'icons.png', optimize=True); (d / 'icons.json').write_text(json.dumps({n: i for i, n in enumerate(ICONS)}), encoding='utf8'); print('значков', len(ICONS)); return sh


if __name__ == '__main__': build()
