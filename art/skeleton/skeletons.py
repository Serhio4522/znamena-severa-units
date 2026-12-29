"""Ветка Скелета: 17 бойцов. Кости и череп общие, силуэт, оружие и умение у каждого свои."""
import math, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import fire, rig
from engine import Fighter, SH, SO, loosebone
from kit import d, M, INK
from units import skirt, belt, cape, pads, chain, feather, burst, ring, crown
import bows
from archers import bow, shaft, quiver, hoodback, mz, fly, splash
K = INK


# ------------------------------------------------------------------ детали
def legs(a, p, mat='bone', boot=None, wide=6, w=3.4, plate=None):
    F = getattr(p, 'feet', None)
    if F:                                                          # крит и второй удар: ступни заданы, колено гнётся вперёд
        for k, (x, y, q) in zip((-1, 1), F):
            hx, hy = 30 + k * (wide - 1.6), 47 + p.bob; u, v = d(q); ax, ay = x + 2 * u, y - 2; L = 7.4; D = math.hypot(ax - hx, ay - hy) or 1
            z = math.sqrt(max(0, L * L - D * D / 4)); kx, ky = (hx + ax) / 2 + (ay - hy) / D * z, (hy + ay) / 2 - (ax - hx) / D * z
            a.L(mat, w, hx, hy, kx, ky, vol=1); a.L(mat, w * .86, kx, ky, x, y - 1, vol=1); a.E(mat, kx, ky, w * .62, w * .62, vol=1)
            if plate: a.S(plate, kx - 3, ky - 1.6, kx, ky - 3.4, kx + 3, ky - 1.6, x + 3, y - 1.6, x - 3, y - 1.6, vol=1)
            with a.at(x, y, q):
                if boot: a.S(boot, -4, -5, 3, -5, 4, -2, 8, -1, 8.5, 2, -4, 2, vol=2)
                else: a.S(mat, -3, -2, 2, -3, 5, -1, 8, .6, 7.6, 2, -3.4, 2, vol=1); a.tone(mat, 1, 4, 1, 6, 1)
        return
    for k in (-1, 1):
        s = p.stride * k; x = 30 + k * wide + s * 9; y = 58 - max(0, p.lift * k) * 5 * (p.pose == 'walk')
        kx, ky = 30 + k * (wide - .4) + s * 3, 52.6
        a.L(mat, w, 30 + k * (wide - 1.6), 47 + p.bob, kx, ky, vol=1); a.L(mat, w * .86, kx, ky, x, y - 1, vol=1); a.E(mat, kx, ky, w * .62, w * .62, vol=1)
        if plate: a.S(plate, kx - 3, ky - 1.6, kx, ky - 3.4, kx + 3, ky - 1.6, x + 3, y - 1.6, x - 3, y - 1.6, vol=1)
        with a.at(x, y, -s * 14):
            if boot: a.S(boot, -4, -5, 3, -5, 4, -2, 8, -1, 8.5, 2, -4, 2, vol=2)
            else:
                a.S(mat, -3, -2, 2, -3, 5, -1, 8, .6, 7.6, 2, -3.4, 2, vol=1); a.tone(mat, 1, 4, 1, 6, 1)


def ribs(a, p, mat='bone', w=10.5, glow=None, y0=34):
    a.S(K, 21, y0 - 1, 30, y0 - 2.6, 41, y0 - 1, 40, 44, 31, 47.6, 22, 44, vol=0, ink=False)
    if glow: a.E(glow, 31, 40.5, 5, 5.4, vol=2, ink=False); a.tone('white', 4, 30, 39, 31, 39)
    a.L(mat, 3, 31, y0 - 2, 31, 49, vol=1)
    for i in range(4):
        y = y0 + 1 + i * 3.1; q = w - abs(i - 1) * 1.1 - i * .5
        for k in (-1, 1): a.L(mat, 2.1, 31, y, 31 + k * q * .62, y - 1, 31 + k * q, y + 1, 31 + k * (q - 1.6), y + 2.6, vol=1)
    a.L(mat, 2.6, 31 - w, y0 - .6, 31, y0 - 1.6, 31 + w, y0 - .6, vol=1)
    a.S(mat, 23, 46.4, 27, 48, 31, 47.4, 35, 48, 39, 46.4, 38, 51, 33.6, 52.6, 31, 50.4, 28.4, 52.6, 24, 51, vol=2)


def skull(a, p, eye='ruby', mat='bone', big=1, brow=True, crack=False, jaw=True):
    m = 3 if p.mouth else 1.6 if p.hurt else 0
    with a.at(31, 22, 0, big), a.at(-31, -22):
        if jaw:
            a.S(mat, 24.4, 27, 31, 29, 40, 26, 40, 32 + m, 36, 36 + m, 28.6, 36 + m, 24.6, 32 + m, vol=1)
            if m: a.S(K, 27, 29.5, 33, 30.5, 39, 29, 38, 30.6 + m, 28, 31 + m, vol=0, ink=False)
            for x in (28.4, 31, 33.6, 36.2): a.l(mat, 0, 1, x, 31.4 + m, x, 33.4 + m)
        a.S(mat, 18, 20.4, 19.6, 11, 26, 6.6, 34, 6, 41.6, 10, 44.6, 19, 42.6, 25, 39, 29.4, 33, 30.6, 27, 29.6, 21, 26, vol=2)
        a.S(mat, 20.4, 23, 23.4, 25.6, 27, 27, 27.4, 29, 24, 27.8, 21, 25.4, vol=0, ink=False); a.S(mat, 37, 27, 41, 25.4, 43, 22.6, 42, 26, 38.6, 28.8, vol=0, ink=False)
        for pts in ((22.6, 20.6, 25, 17, 29.6, 18, 31, 22, 28.4, 25.4, 24.4, 24.8), (34.6, 21.6, 35.4, 17.6, 40, 17, 42.8, 20, 41.4, 24.4, 37, 25.2)): a.S(K, *pts, vol=0, ink=False)
        if not (p.blink or p.hurt):
            for x in (27, 38.6): a.E(eye, x, 21.6, 2, 2, ink=False, vol=0, lift=1); a.tone('white', 4, x - 1, 20.8)
        if brow: a.l(mat, 1, 1.4, 22.4, 16.4, 30, 18); a.l(mat, 1, 1.4, 34.6, 17.8, 42, 15.6)
        a.S(K, 32, 24, 33.4, 23.6, 34.4, 27, 31, 27.2, vol=0, ink=False)
        for x in (28.6, 31.2, 33.8, 36.4): a.l(mat, 0, 1, x, 28.4, x, 30)
        if crack: a.l(mat, 0, 1, 25, 7.6, 27, 11, 25.4, 13, 27.6, 15.4)


def blade(a, mat='steel', L=22, w=2.6, guard='rust', grip='leath', jag=False, pommel=None, gw=5.5, glow=None):
    a.L(grip, 3.2, 0, 5.6, 0, -3, vol=1)
    a.P(mat, -w, -4, w, -4, w, -L + 4, 0, -L - 1.4, -w, -L + 3, vol=1); a.l(mat, 4, 1, -w + 1, -5, -w + 1, -L + 4)
    if jag:
        for y, k in ((-10, 1), (-15, -1), (-L + 5, 1)): a.flat(K, 0, k * (w + 1), y - 1.6, k * (w - 1.8), y, k * (w + 1), y + 1.6)
    if glow: a.l(glow, 3, 1.4, 0, -6, 0, -L + 3)
    a.L(guard, 2.8, -gw, -3.6, gw, -3.6, vol=1)
    if pommel: a.gem(pommel, 0, 7, 1.8)


def helm(a, mat='rust', trim=None, nose=True, y=0):
    """открытый шлем на череп"""
    a.S(mat, 17, 18 + y, 18.6, 9 + y, 25, 3.6 + y, 33, 2.6 + y, 41, 6 + y, 45.4, 15 + y, 45, 18 + y, 38, 15 + y, 31, 14.6 + y, 24, 16.4 + y, vol=3)
    a.L(trim or mat, 2.8, 17, 18.4 + y, 24, 15.6 + y, 33, 14.4 + y, 45, 16.6 + y, vol=1)
    if nose: a.P(trim or mat, 31, 14 + y, 34.4, 13.6 + y, 34, 24 + y, 32, 24 + y, vol=1)


def tatter(a, p, mat, w=17, hem=57, top=33, n=6, trim=None, tw=12):
    """рваный плащ"""
    s = p.sway * 1.6; pts = [30 + tw, top, 30 - tw, top]; edge = []
    for i in range(n * 2 + 1):
        t = i / (n * 2); edge += [30 - w - 1 + (2 * w + 1) * t + s * (1.3 if t in (0, 1) else 1), hem - (5 if i % 2 else 0) + (i * 7 % 3)]
    a.P(mat, *pts, *edge, vol=3)
    if trim: a.l(trim, 3, 1.4, *edge)


def horn(a, k, x, y, L=1, mat='bone', up=1):
    with a.at(x, y, 0, k * L, L): a.S(mat, -2, 2, 3, 3, 9, -1, 11, -8 * up, 9, -14 * up, 6, -7 * up, 2, -3, vol=2); a.l(mat, 1, 1, 4, 1, 6, -1); a.l(mat, 1, 1, 7, -2, 9, -4)


def flames(a, x, y, s, mat, ph=0, n=5):
    """язычки призрачного огня"""
    fire.fire(a, x, y + 2 * s, (n * 3.1 + .5) * s, 12.5 * s, ph, mat, n)


def handbones(a, mat='bone'):
    a.S(mat, -3.2, -2.6, 0, -3.4, 3.2, -2.6, 3.4, 1, 2, 3, -2, 3, -3.4, 1, vol=1); a.l(mat, 1, 1, -1, -2, -1, 1); a.l(mat, 1, 1, 1, -2, 1, 1)


class Bones(Fighter):
    arm = 'bone'; aw = 7.4
    def palm(self, a): handbones(a, self.glove) if self.glove == self.bonemat else Fighter.palm(self, a)
    def legs(self, a, p): legs(a, p, self.bonemat)


def hoodrim(a, p, mat, trim=None, s=1., y=0):
    """край капюшона поверх черепа: закрывает темя, лоб и виски, под ним на кость ложится тень"""
    with a.at(31, 22 + y, 0, s), a.at(-31, -22):
        a.S(K, 17.4, 36, 17, 26, 19.4, 18.4, 25, 14.6, 31.6, 13.6, 39, 14.8, 44, 19, 45.8, 27, 45, 36, 42.6, 28, 41, 21.6, 37.4, 17.8, 31.6, 16.4, 26, 17.6, 22, 21.6, 20, 28, vol=0, ink=False)
        a.P(mat, 13, 39, 11.8, 30, 12.4, 20, 16, 11, 22.6, 5, 31, 2.4, 39.6, 4.2, 46.4, 10.4, 50, 20, 50.2, 30, 49, 39, 45.4, 37, 46, 28, 44, 19.6, 39, 15, 31.6, 12.4, 25, 14.6, 19.4, 19, 17.2, 27, 17.6, 37, vol=4)
        a.l(mat, 1, 1.2, 31.6, 4, 31.6, 11.6); a.l(mat, 1, 1.1, 21.6, 8.6, 18.4, 15.6); a.l(mat, 1, 1.1, 42, 8.4, 45.4, 16)
        if trim: a.l(trim, 3, 1.5, 18, 36, 17.8, 27, 20, 19.6, 25.2, 15.2, 31.6, 13, 38.8, 15.6, 43.4, 20, 45.4, 28, 44.8, 36)


# ================================================================== тир 0
class Skelet(Bones):
    id, name, tier, skill = 'skelet', 'Скелет', 0, 'Нежить'
    size = .87; wlen = 18; swidth = 6; smear = 'bone'; hand = (47, 43); wa = 14; off = (14, 45)
    look = 'Голые кости, треснувший череп, обрывок тряпки на поясе. Дерётся чужой берцовой костью.'

    def body(self, a, p): ribs(a, p); a.P('rag', 24, 47, 38, 47, 36 + p.sway, 55, 33 + p.sway, 52, 29 + p.sway, 56, 25, 53, vol=1)
    def head(self, a, p): skull(a, p, 'ruby', crack=True)
    def weapon(self, a, p):
        a.L('obone', 3.6, 0, 8, 0, -13, vol=1)
        for x in (-2.4, 2.4): a.E('obone', x, -15.4, 2.8, 2.8, vol=1); a.E('obone', x * .8, 9, 2, 2, vol=1)

    def fx(self, a, p):                                          # стрелы и яд его не берут
        for i in range(3):
            t = p.t * 1.5 - i * .22
            if 0 < t < 1:
                x = 78 - 40 * min(1, t * 1.7); y = 30 + i * 7
                with a.at(x + (6 if t > .6 else 0), y + max(0, t - .6) * 60, -90 + max(0, t - .6) * 300): shaft(a, -8, 8, fl='red')
        if p.f in (4, 5, 6): burst(a, 42, 36, 9, 'bone', 7, p.f * 20)


# ================================================================== щит
class SkeletVoin(Bones):
    id, name, tier, skill = 'skelet_voin', 'Скелет-воин', 1, 'Ржавый щит'
    size = .91; wlen = 22; swidth = 8; smear = 'steel'; hand = (48, 42); wa = 10; off = (14, 42)
    cast = dict(hand=(43, 45), wa=30, off=(46, 39), lean=3, bob=2)
    look = 'Дырявый ржавый шлем, круглый щит и зазубренный меч: всё, с чем похоронили.'

    def back(self, a, p): tatter(a, p, 'rag', 12, 50, n=4)
    def body(self, a, p):
        ribs(a, p); a.l('leath', 1, 2.8, 21, 34, 40, 45); a.l('leath', 3, 1, 21, 33, 40, 44); belt(a, 47, 10, 'leath', 'rust')
        a.P('wine', 23, 48, 39, 48, 37 + p.sway, 56, 33 + p.sway, 53, 28 + p.sway, 57, 24, 53, vol=2)
    def head(self, a, p):
        skull(a, p, 'ruby'); helm(a, 'rust'); a.flat(K, 0, 37, 6, 40, 7.4, 39, 10, 36.6, 9)
    def offhand(self, a, p):
        a.E('rust', 0, 0, 10.6, 10.6, vol=3); a.E('wood', 0, 0, 8, 8, vol=2)
        for x in (-4, 0, 4): a.l('wood', 1, 1, x, -7, x, 7)
        a.E('rust', 0, 0, 3.4, 3.4, vol=2); a.flat(K, 0, 6, -8, 10, -5, 7, -3)
        for q in range(30, 390, 60): x, y = d(q); a.tone('steel', 3, x * 9.4 - .5, y * 9.4 - .5)
    def weapon(self, a, p): blade(a, 'steel', 22, 2.8, 'rust', jag=True)
    def fx(self, a, p):
        if 3 <= p.f <= 7:
            x, y = p.off; ring(a, x, y, 13 + p.f, 13 + p.f, 'rust', 3, 1.6, (0, 180))
            if p.f in (4, 5): burst(a, x + 12, y - 2, 9, 'glow', 8, p.f * 20)


def bonearmor(a, p, mat='bone', trim=None, w=12):
    a.S(mat, 30 - w, 34, 27, 31.5, 35, 31.5, 31 + w, 34, 31 + w, 42, 38, 47, 31, 49, 24, 47, 30 - w, 42, vol=3)
    a.l(mat, 0, 1.2, 31, 33, 31, 48)
    for y in (37, 40.4, 43.8):
        for k in (-1, 1): a.l(mat, 1, 1.4, 31 + k * 2, y, 31 + k * 6, y - .6, 31 + k * 10, y + 1.6)
    if trim: a.l(trim, 3, 1.6, 20, 34, 31, 32.4, 42, 34)


def bonepads(a, mat='bone', s=1, spikes=2, y=35):
    im = a.img; 'pads' in a.order and a.use('pads')
    for k in (-1, 1):
        with a.at(30 + k * 12, y, 0, k * s, s):
            for i in range(spikes): a.P(mat, 1 + i * 3.4, -3 + i * 1.6, 4.6 + i * 3.4, -1 + i * 1.6, 5 + i * 4, -9 + i * 2.4, vol=1)
            a.S(mat, -4, -3, 1, -5, 6, -3, 8, 2, 5, 4.5, -4, 3, vol=2); a.l(mat, 1, 1, -1, 2, 5, 2.4)
    a.img = im


class KostyanoyLatnik(Bones):
    id, name, tier, skill = 'kostyanoy_latnik', 'Костяной латник', 2, 'Костяной щит'
    size = .95; aw = 8.4; wlen = 24; swidth = 11; smear = 'bone'; hand = (48, 42); wa = 8; off = (13, 41)
    cast = dict(hand=(43, 46), wa=30, off=(47, 38), lean=3, bob=2)
    look = 'Латы собраны из чужих рёбер, шлем с рогами. Щит из огромного черепа, в руке секира из лопатки.'

    def legs(self, a, p): legs(a, p, 'bone', w=4, plate='obone')
    def back(self, a, p): tatter(a, p, 'rag', 15, 54)
    def body(self, a, p):
        bonearmor(a, p); belt(a, 47.6, 11, 'leath', 'bone'); a.P('rag', 23, 49, 39, 49, 38 + p.sway, 57, 34 + p.sway, 54, 28 + p.sway, 57.6, 23, 54, vol=2); bonepads(a, 'bone', 1, 2)
    def head(self, a, p):
        skull(a, p, 'flame')
        for k, x in ((-1, 21), (1, 42)): horn(a, k, x, 11, .72, 'obone')
        a.S('obone', 17.6, 17, 19, 8, 26, 3.4, 34, 2.6, 41.6, 6.4, 45, 15, 38, 13, 31, 12.4, 24, 14.6, vol=3); a.L('bone', 2.6, 18, 17, 25, 14.6, 33, 13.4, 45, 15.4, vol=1)
        for x, y in ((25, 13.6), (32, 12.4), (39, 13)): a.P('bone', x - 1.4, y, x + 1.6, y, x, y + 5, vol=0)
    def offhand(self, a, p): skullshield(a, 1, 'bone', 'flame', p)
    def weapon(self, a, p):
        a.L('obone', 3.4, 0, 13, 0, -20, vol=1); a.E('obone', 0, 14, 2.4, 2.4, vol=1)
        a.S('bone', 0, -22, 5, -25, 12, -24, 13.6, -17, 11, -9, 5, -11, 0, -13, vol=2); a.l('bone', 1, 1, 3, -21, 9, -20); a.l('bone', 1, 1, 3, -14, 9, -13); a.P('bone', -1, -20, -8, -17, -1, -14, vol=1)
    def fx(self, a, p):
        if 3 <= p.f <= 7:
            x, y = p.off
            for i in range(5): u, v = d(30 + i * 30); a.P('bone', x + u * 13 - v * 3, y + v * 13 + u * 3, x + u * 13 + v * 3, y + v * 13 - u * 3, x + u * (17 + 1.5 * p.f), y + v * (17 + 1.5 * p.f), vol=1)
            if p.f in (4, 5): burst(a, x + 15, y - 2, 11, 'glow', 8, p.f * 20)


def skullshield(a, s, mat, eye, p, trim=None):
    with a.at(0, 0, 0, s):
        a.S(trim or 'obone', -10, -13, 0, -15, 10, -13, 11.4, 0, 8, 12, 0, 16, -8, 12, -11.4, 0, vol=2)
        a.S(mat, -8.4, -10, 0, -12.4, 8.4, -10, 9, 0, 5.4, 6, 5, 12, 0, 13.6, -5, 12, -5.4, 6, -9, 0, vol=3)
        for k in (-1, 1): a.S(K, k * 1.6, -2, k * 3, -5.4, k * 7, -5, k * 7.4, -.6, k * 4, 1.6, vol=0, ink=False); a.E(eye, k * 4.4, -2, 1.7, 1.7, ink=False, vol=0, lift=1)
        a.P(K, 0, 1, 1.8, 4.6, -1.8, 4.6, vol=0, ink=False)
        for x in (-3, -.6, 1.8): a.l(mat, 0, 1, x, 8, x, 11.4)


class KostyanoyStrazh(Bones):
    id, name, tier, skill = 'kostyanoy_strazh', 'Костяной страж', 3, 'Стена костей'
    size = .97; aw = 8.6; tall = True; kind = 'thrust'; wlen = 42; smear = 'teal'; hand = (48, 42); wa = 7; off = (13, 41); sleeve = 'dbone'; glove = 'bone'
    cast = dict(hand=(49, 34), wa=0, off=(11, 40), lean=0, bob=1)
    look = 'Стена на двух ногах: ростовой щит из рёбер и позвонков, длинное копьё из хребта с костяным наконечником и клыками по бокам, шлем с костяным гребнем.'

    def legs(self, a, p): legs(a, p, 'bone', w=4.4, plate='dbone', wide=6.4)
    def back(self, a, p): tatter(a, p, 'teal', 17, 57)
    def body(self, a, p):
        bonearmor(a, p, 'dbone', 'bone', 12.6); belt(a, 47.6, 12, 'leath', 'bone'); a.P('teal', 25, 49, 37, 49, 37 + p.sway, 58, 31 + p.sway, 55, 25 + p.sway, 58, vol=2)
        a.S('bone', 27.6, 36, 31, 34.6, 34.6, 36, 34, 40, 31, 42, 28.2, 40, vol=1); a.tone(K, 0, 29, 38, 32, 38); bonepads(a, 'bone', 1.12, 2)
    def head(self, a, p):
        for i in range(6):                                          # гребень из хребта
            x = 17 + i * 4.4; y = 11 - 8 * math.sin((i + 1) / 7 * 3.14); a.P('bone', x - 1, y + 4, x + 4, y + 2, x - 1 + i * .4, y - 5, vol=1)
        skull(a, p, 'teal', mat='bone'); helm(a, 'dbone', 'bone')
        for k, x in ((0, 18), (1, 41)): a.P('dbone', x, 17, x + 4, 17, x + 4 - k * 1, 30, x + 1, 32, vol=2)
    def offhand(self, a, p): bonewall(a, 1)
    def weapon(self, a, p):
        a.L('obone', 3.4, 0, 17, 0, -26, vol=1); a.P('dbone', -2.4, 16, 2.4, 16, 0, 22, vol=1)
        for y in range(-20, 16, 6): a.L('bone', 2.6, -2.6, y - .8, 0, y, 2.6, y - .8, vol=0)
        a.P('teal', -2, -20, -9 - p.sway, -15, -7 - p.sway, -12, -11 - p.sway, -7, -5 - p.sway, -9, -1, -15, vol=1)
        for k in (-1, 1): a.S('bone', k * 1.4, -25, k * 6, -26, k * 10, -32, k * 9.4, -38, k * 7, -32, k * 3, -30, vol=1)
        a.P('bone', 0, -53, 5.4, -42, 4.4, -34, 2.4, -27, -2.4, -27, -4.4, -34, -5.4, -42, vol=3); a.l('bone', 4, 1.2, -1.4, -48, -3.6, -41); a.l('teal', 3, 1.6, 0, -47, 0, -32)
        a.S('bone', -4.4, -25, -3.6, -29, 0, -30.4, 3.6, -29, 4.4, -25, 2.4, -21.6, -2.4, -21.6, vol=2); [a.E(K, k * 1.9, -25.6, 1.3, 1.4, vol=0, ink=False) for k in (-1, 1)]; [a.tone('teal', 4, k * 1.9 - .5, -26) for k in (-1, 1)]
    def fx(self, a, p):
        h = min(1, p.f / 3) if p.f < 7 else 1 - (p.f - 6) * .4              # из земли встаёт стена, стрелы ломаются
        for i in range(3):
            with a.at(56 + i * 15, 62 - 19 * h + i % 2 * 2, 0, .92, .92 * max(.1, h)): bonewall(a, 1)
        if p.f in (4, 5, 6):
            for i in range(3):
                with a.at(96 + (p.f - 4) * 3, 24 + i * 10 + (p.f - 4) * 5, -110 + 50 * (p.f - 4)): a.L('wood', 1.4, 0, -5, 0, 5, vol=0); a.P('red', -2, 4, 2, 4, 0, 8, vol=0)
            burst(a, 92, 34, 10, 'glow', 8, p.f * 15)


def bonewall(a, s, mat='bone', frame_='dbone', glow=None):
    with a.at(0, 0, 0, s):
        a.P(frame_, -10, -17, 0, -20, 10, -17, 10, 15, 0, 19, -10, 15, vol=3)
        for i in range(5):
            y = -13 + i * 6
            for k in (-1, 1): a.L(mat, 2.6, k * 1.5, y, k * 5, y - 1.4, k * 8, y + 1.6, vol=1)
        a.L(mat, 3.4, 0, -18, 0, 16, vol=1)
        for y in range(-16, 16, 4): a.tone(mat, 1, 0, y, -1, y)
        a.S(mat, -4.6, -5, 0, -7.6, 4.6, -5, 4, 0, 2, 3, -2, 3, -4, 0, vol=2)
        for k in (-1, 1): a.flat(K, 0, k * 2 - 1.2, -3.6, k * 2 + 1.2, -3.6, k * 2 + 1.2, -.8, k * 2 - 1.2, -.8)
        if glow:
            for k in (-1, 1): a.tone(glow, 4, k * 2 - .5, -3)
            a.l(glow, 3, 1.4, -8.6, -15.6, 0, -18.4, 8.6, -15.6, 8.6, 14, 0, 17.4, -8.6, 14, -8.6, -15.6)


class VechnyStrazh(Bones):
    id, name, tier, skill = 'vechny_strazh', 'Вечный страж', 4, 'Несокрушимые кости'
    size = .97; aw = 9; tall = True; kind = 'thrust'; drive = 2; wlen = 45; swidth = 13; smear = 'aqua'; hand = (49, 42); wa = 7; off = (12, 40); glove = 'gold'; cuff = 'gold'; sleeve = 'dbone'
    cast = dict(hand=(49, 41), wa=8, off=(12, 40), lean=0, bob=0)
    look = 'Древний царь-страж: золотой венец, бирюзовый огонь в груди и глазах, щит с рунами, длинное царское копьё с наконечником из драконьего клыка. Рассыпается и встаёт снова.'

    def tweak(self, k):                                             # рассыпается и собирается
        k['crumb'] = (0, .15, .55, 1, 1, .95, .6, .25, 0, 0)[k['f']]; k['bob'] = 0; k['lean'] = 0; k['off'] = self.off; k['hand'] = self.hand; k['wa'] = self.wa
    def legs(self, a, p): legs(a, p, 'bone', w=4.8, plate='gold', wide=6.6)
    def back(self, a, p): tatter(a, p, 'teal', 20, 59, trim='gold', n=7)
    def body(self, a, p):
        ribs(a, p, 'bone', 11.6, 'aqua')
        a.P('dbone', 18, 33, 27, 31.4, 26, 38, 23, 46, 19, 45, vol=2); a.P('dbone', 44, 33, 35, 31.4, 36, 38, 39, 46, 43, 45, vol=2); a.l('gold', 3, 1.4, 26.6, 32, 25.6, 38, 23, 46); a.l('gold', 3, 1.4, 35.4, 32, 36.4, 38, 39, 46)
        belt(a, 48, 12, 'gold', 'aqua', 3.4); a.gem('aqua', 32.5, 48, 2.2); a.P('teal', 25, 50, 37, 50, 38 + p.sway, 59, 31 + p.sway, 57, 24 + p.sway, 59, vol=2); a.l('gold', 3, 1.4, 24 + p.sway, 58, 31 + p.sway, 56, 38 + p.sway, 58)
        bonepads(a, 'dbone', 1.24, 2); pads(a, 'gold', 'aqua', .8, 34)
    def head(self, a, p):
        skull(a, p, 'aqua'); a.S('dbone', 16.4, 22, 17, 9, 25, 3, 34, 2.4, 42.6, 6, 46, 16, 45.6, 24, 42, 22, 42, 16, 31, 13.6, 22, 16.6, 21, 25, vol=3)
        crown(a, 31.4, 12.6, 1.02, 'aqua'); a.P('gold', 31, 14, 35, 14, 34, 24, 32, 24, vol=1)
        for k, x in ((0, 16.4), (1, 41.6)): a.P('gold', x, 19, x + 4.4, 19, x + 3.4 - k, 32, x + 1, 33, vol=2)
    def offhand(self, a, p): bonewall(a, 1.04, 'bone', 'gold', 'aqua')
    def weapon(self, a, p):
        with a.at(0, (4, 9, 10, 10, 10, 10, 5, 0)[min(7, p.f)] if p.pose == 'attack' else 0): self.spear(a)      # в выпаде держит копьё ближе к середине
    def spear(self, a):
        a.L('dbone', 3.6, 0, 17, 0, -30, vol=1); [a.L('gold', 2.4, -2.2, y, 2.2, y - 1, vol=1) for y in (13, 7, -9, -16, -23)]; a.P('gold', -2, 17, 2, 17, 0, 23, vol=1)
        a.P('bone', -2.4, -30, -6, -36, -4.4, -43, 0, -56, 4.4, -43, 6, -36, 2.4, -30, vol=2); a.l('white', 4, 1.4, -4.6, -37, -3.4, -43, 0, -53); a.L('aqua', 2, 0, -33, 0, -48, vol=0); a.l('aqua', 4, 1, 0, -36, 0, -46)
        [a.S('gold', k * 1.4, -28, k * 6, -28.6, k * 9.4, -33, k * 9, -39, k * 6.6, -33.6, k * 1.4, -32.4, vol=1) for k in (-1, 1)]
        a.P('gold', -3.4, -25, 3.4, -25, 4, -31, -4, -31, vol=1); a.gem('aqua', 0, -28.4, 1.9)
    def headfire(self, a, p, k=1): flames(a, 31.4, 6, 1.3 * k, 'aqua', p.t, 7)
    def fx(self, a, p):
        ring(a, 30, 59, 10 + p.f * 3, 3 + p.f * .5, 'aqua', 3, 1.8)
        if p.f in (3, 4, 5):
            for i in range(7): q = i / 7 * 6.28 + p.f; a.star(30 + 24 * math.cos(q), 46 + 12 * math.sin(q) - (p.f - 3) * 6, 'aqua', 1 + i % 2)
        if p.f in (6, 7, 8): burst(a, 30, 36, 36, 'aqua', 14, p.f * 9, 1.6, 4, .8); flames(a, 30, 60, 3.4 - (p.f - 6) * .8, 'aqua', p.t, 7) if p.f == 6 else None


# ================================================================== рыцари смерти
class RytsarSmerti(Bones):
    id, name, tier, skill = 'rytsar_smerti', 'Рыцарь смерти', 3, 'Ужас'; folk = True
    size = .97; arm = 'sleeve'; aw = 8; tall = True; wlen = 50; swidth = 18; smear = 'ruby'; hand = (50, 37); wa = -61; off = (14, 43); sleeve = 'black'; cuff = 'wine'; glove = 'black'
    cast = dict(hand=(50, 28), wa=-2, off=(8, 34), lean=-2, bob=-1)
    look = 'Чёрные латы, глухой шлем с рогами, багровый плащ. Огромный чёрный палаш с багровой жилой лежит на плече. От взгляда бегут новобранцы.'

    def legs(self, a, p): legs(a, p, 'black', 'black', w=6, plate='black')
    def back(self, a, p): tatter(a, p, 'wine', 19, 58, trim='ruby', n=6)
    def body(self, a, p):
        a.S('black', 18, 34, 27, 31.5, 35, 31.5, 43, 34, 42, 43, 31, 49.5, 20, 43, vol=3); a.l('ruby', 2, 1.4, 21, 42, 31, 48, 41, 42); a.l('black', 4, 1, 31, 33, 31, 46)
        a.S('bone', 27, 36, 31, 34, 35, 36, 34.4, 40, 32.6, 42.6, 29.4, 42.6, 27.6, 40, vol=1); a.tone('ruby', 4, 29, 38, 32, 38)
        belt(a, 48, 11.6, 'leath', 'ruby'); a.P('black', 22, 49.6, 40, 49.6, 41 + p.sway, 57, 31 + p.sway, 55, 21 + p.sway, 57, vol=2)
        pads(a, 'black', 'ruby', 1.15)
        for k in (-1, 1): a.P('steel', 30 + k * 14, 32, 30 + k * 19, 33, 30 + k * 20, 25, vol=1)
    def head(self, a, p):
        for k, x in ((-1, 20), (1, 43)): horn(a, k, x, 13, .95, 'bone')
        a.S('black', 17, 33, 16.6, 18, 21, 8, 31, 4, 41, 7.4, 45.6, 18, 44.6, 31, 38, 37, 25, 37, vol=3)
        a.P(K, 21, 20, 32, 23, 44, 19, 43.4, 24, 34.6, 27, 34, 35, 31, 35, 30.6, 27, 22, 25, vol=0, ink=False)
        if not (p.blink or p.hurt):
            for x, k in ((25, 1), (37, -1)): a.flat('ruby', 3, x, 22 + (k < 0), x + 4.4, 22.4 + (k > 0) * .8, x + 4, 24.8, x + .6, 24.6); a.tone('white', 4, x + 2, 23)
        a.l('black', 4, 1.2, 31, 5, 32, 19); a.L('steel', 2, 20, 19, 32, 21.6, 44.6, 18, vol=1)
        for x in (24, 27.6, 38, 41): a.l('black', 0, 1, x, 29, x, 33)
    def keys(self, way, th): import folk; return folk.cleaved(self, way)
    def weapon(self, a, p):
        import folk; folk.greatsword(a, p, self, 53, 3.5, 'black', 'bone', 'ruby', 'ruby')
    def fx(self, a, p):
        h = 1 if p.f < 8 else .6
        for r in (16, 26, 36):
            q = (p.f * 7 - r + 30)
            if 0 < q < 46: ring(a, 31, 24, q * h, q * .72 * h, 'ruby', 2, 1.6)
        ghostskull(a, 31, -14, min(1, p.f / 3) * 1.1, 'ruby', p)
        if p.f >= 4: runner(a, 80 + (p.f - 4) * 4, 60, p.f)


def ghostskull(a, x, y, s, mat, p):
    if s < .25: return
    with a.at(x, y, 0, s):
        a.S(mat, -12, -2, -10, -11, 0, -15, 10, -11, 12, -2, 8, 4, 7, 9, 0, 11, -7, 9, -8, 4, vol=3)
        for k in (-1, 1): a.S(K, k * 2, -2, k * 4, -6, k * 9, -6, k * 9, -1, k * 5, 1, vol=0, ink=False)
        a.P(K, 0, 0, 2, 4, -2, 4, vol=0, ink=False); a.S(K, -5, 6, 5, 6, 3, 9, -3, 9, vol=0, ink=False)


def runner(a, x, y, f):
    """новобранец бежит со страху. В игре вместо него настоящий враг"""
    if getattr(a, 'nofolk', 0): return
    s = 1 if f % 2 else -1
    a.L('brown', 2.4, x, y - 7, x + 3 * s, y, vol=0); a.L('brown', 2.4, x, y - 7, x - 3 * s, y - 1, vol=0); a.R('linen', x - 3, y - 14, 6, 7, vol=1); a.E('skin', x + 1, y - 17, 3.4, 3.4, vol=1)
    a.L('skin', 1.8, x, y - 13, x + 5, y - 19, vol=0); a.L('skin', 1.8, x, y - 13, x - 4, y - 19, vol=0); a.tone(K, 0, x + 2, y - 18); a.star(x - 5, y - 23, 'ice', 1)


class PovelitelUzhasa(Bones):
    id, name, tier, skill = 'povelitel_uzhasa', 'Повелитель ужаса', 4, 'Ужас могилы'; folk = True
    size = .95; arm = 'sleeve'; aw = 8.6; wlen = 32; swidth = 14; smear = 'viol'; hand = (48, 40); wa = 2; off = (11, 41); sleeve = 'dusk'; cuff = 'steel'; glove = 'bone'
    cast = dict(hand=(50, 27), wa=-6, off=(6, 26), lean=-2, bob=-2)
    look = 'Железная корона с шипами, череп в фиолетовом огне, плащ из теней. Коса выше хозяина, на ладони чужая душа.'

    def legs(self, a, p): legs(a, p, 'black', 'black', w=6, plate='dusk')
    def back(self, a, p):
        tatter(a, p, 'dusk', 20, 59, trim='viol', n=8)
        for k in (-1, 1):
            with a.at(30, 35, 0, k, 1): a.P('black', 7, 1, 13, 3, 24, -5, 21, -8, 26, -17, 19, -14, 17, -22, 12, -10, vol=2)
    def body(self, a, p):
        a.S('black', 17, 34, 27, 31.5, 35, 31.5, 44, 34, 42.6, 44, 31, 50, 19.4, 44, vol=3)
        for y in (37, 40.4, 43.8):
            for k in (-1, 1): a.L('bone', 2, 31 + k * 1.4, y, 31 + k * 6, y - 1, 31 + k * 9.4, y + 1.4, vol=1)
        a.gem('viol', 31, 37.4, 2.6); belt(a, 48.6, 12, 'dusk', 'viol', 3.4); a.P('dusk', 20, 50, 42, 50, 45 + p.sway, 59, 37 + p.sway, 57, 31 + p.sway, 60, 25 + p.sway, 57, 19 + p.sway, 59, vol=3)
        chain(a, 21, 47, 30, 53, 'silver'); chain(a, 41, 47, 34, 53, 'silver'); bonepads(a, 'dbone', 1.25, 2)
    def head(self, a, p):
        a.S('dusk', 13, 35, 14, 18, 22, 8, 41, 8, 47, 18, 47, 33, 40, 38, 21, 38, vol=3)
        skull(a, p, 'viol', 'bone', 1.02); hoodrim(a, p, 'dusk', 'viol')
        a.P('black', 16.6, 18, 13, 4, 20, 9.6, 21.4, -1, 27, 8, 31.6, -3.4, 36, 8, 42, 0, 43, 9.6, 50, 3.4, 46, 17, 39, 14.6, 31, 14, 23, 15.6, vol=2)
        a.l('viol', 3, 1.4, 18, 16.4, 24, 13.6, 32, 12.2, 44, 14.6); a.gem('viol', 32, 9, 2.6)
    def offhand(self, a, p):
        g = 1 + .5 * p.charge; fire.fire(a, 0, 0, 14 * g, 20 * g, p.t, 'viol', 1, arch=.8, cup=True); a.S('white', -2.6 * g, -7 * g, 0, -10 * g, 2.6 * g, -7 * g, 1.6 * g, -4 * g, -1.6 * g, -4 * g, vol=0, ink=False); [a.tone(K, 0, k, -7 * g) for k in (-1, 1)]; self.palm(a)
    def weapon(self, a, p):
        a.L('black', 3.6, 0, 18, 0, -26, vol=1)
        for y in (-18, -8, 8, 14): a.L('bone', 2, -2, y, 2, y, vol=0)
        a.S('bone', -4, -26, 0, -30, 4, -27, 3, -22, -3, -22, vol=1); a.tone('viol', 4, 1, -27)
        a.P('steel', -1, -30, 7, -31, 14, -27, 18, -19, 19, -10, 15, -17, 10, -21.6, 2, -23.4, vol=2); a.l('viol', 3, 1.4, 4, -24.6, 10, -22.6, 15, -18, 18.4, -11)
    def headfire(self, a, p, k=1): flames(a, 31.6, 9, 1.5 * k, 'viol', p.t, 7)
    def aura(self, a, p):
        for i in range(6):
            t = (p.t + i / 6) % 1; a.E('dusk' if i % 2 else 'purp', 2 + (i * 23) % 58, 60 - 26 * t, 3 * (1 - t) + .5, 3 * (1 - t) + .5, ink=False, vol=1)
    def fx(self, a, p):
        h = min(1, p.f / 3) if p.f < 7 else 1 - (p.f - 6) * .35
        ghostskull(a, 31, -16, 1.7 * h, 'viol', p)
        ring(a, 30, 59, 12 + p.f * 5, 3 + p.f, 'viol', 3, 2); ring(a, 30, 59, 4 + p.f * 5, 1 + p.f, 'viol', 4, 1)
        for i in range(4):                                         # руки мертвецов из земли
            q = max(0, h - i * .15); x = (-10, 66, 80, 2)[i]; y = 62 + i % 2 * 3
            if q > .1: a.L('dbone', 2.6, x, y, x + 1, y - 12 * q, vol=1); [a.L('dbone', 1.4, x + 1, y - 12 * q, x + 1 + j * 2.6, y - 17 * q, vol=0) for j in (-1, 0, 1)]
        if p.f >= 4: runner(a, 74 + (p.f - 4) * 4, 52, p.f)


# ================================================================== стрелки
class BoneBow(Bones):
    kind = 'bow'; sk = 'shot'; far = (2,); hand = (54, 40); wa = 86; off = (13, 45); reach = 16; amat = 'obone'; ahead = 'bone'; fl = 'rag'; fl2 = 'rag'; big = 1
    def arrow(self, a, y0, y1=None): shaft(a, y0, y1, self.alen, self.amat, self.ahead, self.fl, self.fl2, self.big)
    def offhand(self, a, p):
        if p.pose in ('idle', 'walk'):
            with a.at(0, 0, 212): self.arrow(a, -13, 5)
        self.palm(a)
    def shaft_(self, a, p, ang=0, off=0): fly(a, p, self, ang, off)


class SkeletLuchnik(BoneBow):
    id, name, tier, skill = 'skelet_luchnik', 'Скелет-лучник', 1, 'Костяная стрела'
    size = .91; smear = 'slime'
    look = 'Рваный капюшон, лук из двух рёбер. Стрелы вытащены из могил, на них трупный яд.'

    def back(self, a, p): tatter(a, p, 'rag', 12, 50, n=4); quiver(a, 14, 35, -22 + p.sway, 'leath', 'rust', ('rag', 'bone', 'rag'), .95)
    def body(self, a, p): ribs(a, p); a.l('leath', 1, 2.6, 21, 34, 40, 45); belt(a, 47, 9.6, 'leath', 'rust'); a.P('rag', 24, 48, 38, 48, 36 + p.sway, 55, 33 + p.sway, 52, 28 + p.sway, 56, 24, 53, vol=1)
    def head(self, a, p):
        a.S('rag', 14, 33, 14, 19, 20, 9, 30, 5, 40, 8, 45, 18, 45, 30, 40, 35, 22, 36, vol=3); a.S('rag', 18, 12, 11, 9, 6, 13, 9, 17, 16, 18, vol=1); skull(a, p, 'slime', big=.94); hoodrim(a, p, 'rag', None, .94, .6)
    def weapon(self, a, p): bow(a, p, 20, 8, 'bone', 3.2, 2, 'leath')
    def fx(self, a, p):
        if p.f <= 4: a.E('slime', *mz(p, 5), 1 + p.f * .7, 1 + p.f * .7, ink=False, vol=1)
        self.shaft_(a, p)
        if 6 <= p.f <= 9:
            for i in range(8): a.E('slime', *splash(p, self, i), *(2 * [max(.7, 4.4 - (7 - i) * .4 - (p.f - 6))]), ink=False, vol=1)


class KostyanoyStrelok(BoneBow):
    id, name, tier, skill = 'kostyanoy_strelok', 'Костяной стрелок', 2, 'Залп мёртвых'
    size = .95; aw = 8; smear = 'slime'; ahead = 'slime'
    look = 'Железная шапка, костяной нагрудник, колчан из черепа зверя. Кладёт на тетиву две стрелы сразу.'

    def legs(self, a, p): legs(a, p, 'bone', w=3.8, plate='obone')
    def back(self, a, p):
        tatter(a, p, 'wine', 14, 53, n=5)
        quiver(a, 13, 33, -24 + p.sway, 'obone', 'bone', ('wine', 'bone', 'wine'), 1.05)
    def body(self, a, p):
        ribs(a, p); a.S('obone', 20, 33, 27, 31.6, 30, 38, 28, 44, 21, 43, vol=2); a.S('obone', 42, 33, 35, 31.6, 32, 38, 34, 44, 41, 43, vol=2)
        a.l('leath', 1, 2.8, 21, 35, 41, 46); belt(a, 47, 10.6, 'leath', 'bone'); a.P('wine', 23, 48.6, 39, 48.6, 37 + p.sway, 57, 33 + p.sway, 54, 28 + p.sway, 57.6, 23, 54, vol=2); bonepads(a, 'bone', .9, 1)
    def head(self, a, p):
        skull(a, p, 'slime'); a.S('steel', 18, 16, 20, 7, 30, 2, 40, 6, 44, 15, 31, 12, vol=3); a.S('rust', 11, 19, 19, 13, 31, 12.4, 44, 12.6, 51, 17, 44, 19, 31, 16.4, 18, 20.6, vol=2)
        a.P('bone', 29, -1, 34, -1, 33, 12, 30.6, 12, vol=1); a.flat(K, 0, 38, 7, 41, 9, 39, 11)
    def weapon(self, a, p):
        bow(a, p, 21, 8, 'bone', 4, 4, 'leath', 'obone')
        for s in (-1, 1): a.P('bone', s * 9, 0, s * 12, 1, s * 12, -5, vol=0)
    def fx(self, a, p):
        if 2 <= p.f <= 4:
            with a.at(*p.hand, p.wa + 6): self.arrow(a, -14 + 3 * p.f)
        for k in (-1, 1): self.shaft_(a, p, ang=k * 3, off=k * 4)
        if 7 <= p.f <= 9:
            for k in (-1, 1):
                for i in range(3): r = 4 - (p.f - 7) * 1; x, y = bows.tx(self) - 4, mz(p, 0)[1]; a.E('slime', x + i * 4 - 4, y + k * 9 + i % 2 * 3, r, r, ink=False, vol=1) if r > .5 else None


class MyortvyStrelok(BoneBow):
    id, name, tier, skill = 'myortvy_strelok', 'Мёртвый стрелок', 3, 'Стрела сквозь кость'; beam = ('ice', 6, 4)
    far = (2, 3)                                                       # пробивает двоих
    size = .97; aw = 8; arm = 'sleeve'; sleeve = 'navy'; cuff = 'silver'; glove = 'bone'; smear = 'ice'; ahead = 'ice'; fl = 'black'; fl2 = 'navy'; hand = (54, 37); big = 1.2
    look = 'Широкая истлевшая шляпа, долгополый плащ, ворон на плече. Лук вырезан из хребта, глаза светятся холодным.'

    def legs(self, a, p): legs(a, p, 'bone', 'black', w=4)
    def back(self, a, p): tatter(a, p, 'navy', 18, 58, n=6); quiver(a, 12, 37, -24 + p.sway, 'black', 'silver', ('black', 'ice', 'black'), 1.05)
    def body(self, a, p):
        ribs(a, p, glow='ice'); a.P('navy', 18, 33, 27, 31.4, 27, 40, 24, 57, 16 + p.sway, 57, 18, 44, vol=3); a.P('navy', 44, 33, 35, 31.4, 35.4, 40, 38, 57, 46 + p.sway, 57, 43, 44, vol=3)
        a.l('silver', 2, 1.4, 27, 32, 26.6, 40, 24, 56); a.l('silver', 2, 1.4, 35, 32, 35.8, 40, 38, 56); belt(a, 47.4, 10.6, 'leath', 'silver'); a.S('navy', 18, 36, 21, 31, 41, 31, 45, 36, 38, 38, 31, 36, 24, 38.6, vol=2)
    def head(self, a, p):
        a.S('dbone', 16, 33, 17, 18, 24, 16, 24, 30, 21, 37, vol=1); skull(a, p, 'ice')
        a.S('navy', 19, 14, 21, 4, 27, 1, 32, 3, 38, 1, 41, 6, 42, 13, 31, 11, vol=3); a.l('silver', 2, 2.2, 20, 12.6, 31, 10, 42, 11.6)
        a.P('navy', 6, 20, 13, 13, 24, 12, 38, 11.4, 48, 11, 55, 17, 49, 16.6, 47, 19.6, 41, 17, 31, 16, 20, 18, 17, 21, 12, 19, vol=2)
        s = p.sway * .4                                                       # ворон
        a.S('black', 5, 27 + s, 9, 21 + s, 13, 20 + s, 15, 23 + s, 13, 29 + s, 7, 32 + s, 3, 33 + s, vol=2); a.P('gold', 14, 22 + s, 18.6, 23.6 + s, 14, 24.6 + s, vol=0); a.tone('ice', 4, 12, 22 + s)
    def weapon(self, a, p):
        L, D = bow(a, p, 23, 8, 'bone', 3.6, 4, 'navy', 'silver', 'ice')
        for i in range(-6, 7):
            if i: t = i / 7; a.P('bone', t * L - 1.4, D * abs(t) ** 1.7 - 1, t * L + 1.4, D * abs(t) ** 1.7 - 1, t * L, D * abs(t) ** 1.7 - 5, vol=0)
    def fx(self, a, p):
        if p.f <= 4: burst(a, *mz(p, 6), 3 + p.f * 2, 'ice', 8, p.f * 12, 1.3)
        self.shaft_(a, p); i = p.f - 7
        if 0 <= i < 3:
            x, y = mz(p, 10); u, v = d(getattr(p, 'aim', (0, p.wa))[1]); w = (4, 2.4, 1)[i]; solo = getattr(p, 'cast', 0)
            if not solo: a.l('ice', 2, w + 2, x, y, x + u * 152, y + v * 152); a.l('ice', 4, w, x, y, x + u * 154, y + v * 154)
            for q in (0,) if solo else (0, 1): X, Y = bows.tx(self, q) - 4, mz(p, 0)[1]; burst(a, X, Y, 6 + i * 2, 'bone', 6, 20 * i + q * 30, 1.6)


class PrizrachnyStrelok(BoneBow):
    id, name, tier, skill = 'prizrachny_strelok', 'Призрачный стрелок', 4, 'Стрела сквозь строй'; beam = ('aqua', 9, 5)
    far = (2, 3)
    size = .95; aw = 8.4; arm = 'sleeve'; sleeve = 'teal'; cuff = 'silver'; glove = 'aqua'; smear = 'aqua'; ahead = 'aqua'; amat = 'aqua'; fl = 'aqua'; fl2 = 'teal'; hand = (54, 35); big = 1.3
    look = 'Мёртвый охотник, ставший призраком: шлем с крыльями, череп в бирюзовом огне, лук из чистого света. Плащ тает в воздухе.'

    def legs(self, a, p): legs(a, p, 'dbone', w=4.2, plate='teal')
    def back(self, a, p):
        tatter(a, p, 'teal', 22, 61, trim='aqua', n=7); quiver(a, 11, 35, -26 + p.sway, 'silver', 'aqua', ('aqua', 'white', 'aqua'), 1.1)
    def body(self, a, p):
        ribs(a, p, 'dbone', 11.6, 'aqua'); a.P('silver', 18, 33, 27, 31.4, 25.6, 38, 23, 46, 19, 45, vol=2); a.P('silver', 44, 33, 35, 31.4, 36.4, 38, 39, 46, 43, 45, vol=2)
        belt(a, 48, 11.6, 'silver', 'aqua', 3.4); a.P('teal', 21, 50, 41, 50, 43 + p.sway, 59, 36 + p.sway, 56, 31 + p.sway, 60, 26 + p.sway, 56, 19 + p.sway, 59, vol=2); pads(a, 'silver', 'aqua', 1.15)
        a.S('teal', 17, 37, 20, 31, 42, 31, 45, 37, 38, 37, 31, 40, 24, 37.6, vol=2); a.gem('aqua', 31, 36, 2.2)
    def head(self, a, p):
        for k, x in ((-1, 20), (1, 43)):                                     # крылья шлема
            with a.at(x, 13, 0, k, 1):
                for i in range(3): a.S('white', -1, 3 - i * 3, 5, 1 - i * 3.4, 12 - i * 2, -5 - i * 4, 13 - i * 3, -10 - i * 3, 6 - i, -5 - i * 3.4, 0, -2 - i * 3, vol=1)
        skull(a, p, 'aqua', 'dbone'); helm(a, 'silver', 'aqua'); a.gem('aqua', 32, 9, 2.8)
        for k, x in ((0, 17.4), (1, 41)): a.P('silver', x, 17, x + 4.4, 17, x + 3.4 - k, 30, x + 1, 32, vol=2)
    def weapon(self, a, p):
        L, D = bow(a, p, 24, 9, 'aqua', 3.6, 5, 'silver', None, 'white')
        for s in (-1, 1): a.S('silver', s * 5, -2, s * 11, -5, s * 14, 1, s * 9, 3, vol=1)
        a.gem('aqua', 0, -2, 2.8)
    def arrow(self, a, y0, y1=None):
        y1 = y0 + self.alen if y1 is None else y1
        a.l('aqua', 1, 3.6, 0, y0 + 3, 0, y1); a.l('aqua', 4, 1.6, 0, y0 + 2, 0, y1); a.P('aqua', 0, y0 - 2, 3.4, y0 + 6, 0, y0 + 4, -3.4, y0 + 6, vol=0, lift=1)
        for q in (0, 4): a.l('aqua', 3, 1.4, -3, y1 - q + 1, 0, y1 - q - 2, 3, y1 - q + 1)
    def headfire(self, a, p, k=1): flames(a, 31.4, 7, 1.4 * k, 'aqua', p.t, 7)
    def aura(self, a, p):
        for i in range(5):
            t = (p.t + i / 5) % 1; a.E('aqua' if i % 2 else 'teal', 4 + (i * 23) % 54, 60 - 32 * t, 2 * (1 - t) + .5, 2 * (1 - t) + .5, ink=False, vol=0, lift=1)
    def fx(self, a, p):
        if p.f <= 4: burst(a, *mz(p, 6), 4 + p.f * 3, 'aqua', 10, p.f * 12, 1.5)
        i = p.f - 5
        if i >= 0 and getattr(p, 'cast', 0):                                             # луч в любую сторону рисует игра, здесь стрела и вспышка у цели
            if i == 0:
                with a.at(*mz(p, 0), 90): self.arrow(a, -48, -14)
            elif i > 1: burst(a, bows.tx(self) - 4, 36, 8 + i * 2, 'aqua', 10, i * 14, 1.6); ring(a, bows.tx(self), 36, 3 + i * 2, 5 + i * 3, 'aqua', 4, 1.4)
        elif 0 <= i < 5:
            x, y = mz(p, 6); u, v = d(getattr(p, 'aim', (0, p.wa))[1]); w = (8, 7, 5, 3, 1)[i]; R = (44, 116, 176, 176, 176)[i]
            a.l('teal', 2, w + 3, x, y, x + u * R, y + v * R); a.l('aqua', 2, w, x, y, x + u * (R + 2), y + v * (R + 2)); a.l('aqua', 4, w * .5, x, y, x + u * (R + 3), y + v * (R + 3))
            for j in range(1 + int(R / 26)):                                             # души на линии
                X, Y = mz(p, 13 + j * 26); q = 7 + i * 2 if i < 3 else 6
                with a.at(X, Y): ring(a, 0, 0, 2.4, q, 'aqua', 4 if j % 2 else 3, 1.4)
            if i < 3:
                with a.at(*mz(p, 0), 90): self.arrow(a, -R - 4, -R + 28)


# ================================================================== чума
class ChumnoyStrelok(BoneBow):
    id, name, tier, skill = 'chumnoy_strelok', 'Чумной стрелок', 3, 'Чума'
    size = .97; aw = 8; bonemat = 'obone'; sleeve = 'obone'; glove = 'slime'; smear = 'slime'; ahead = 'slime'; amat = 'obone'; fl = 'slime'; fl2 = 'green'; hand = (54, 37); big = 1.2
    look = 'Кости заросли грибами и слизью, капюшон прогнил, вокруг мухи. На поясе кадило с чумным дымом.'

    def legs(self, a, p): legs(a, p, 'obone', w=4.2)
    def back(self, a, p):
        tatter(a, p, 'slime', 17, 57, n=6); quiver(a, 13, 36, -24 + p.sway, 'obone', 'slime', ('slime', 'rag', 'slime'), 1.05); shroom(a, 10, 40, -40, 1); shroom(a, 14, 29, -20, .8)
    def body(self, a, p):
        ribs(a, p, 'obone', 11, 'slime'); a.P('rag', 18, 33, 27, 31.4, 25, 40, 22, 47, 18, 46, vol=2); a.P('rag', 44, 33, 35, 31.4, 37, 40, 40, 47, 44, 46, vol=2)
        belt(a, 47.4, 11, 'leath', 'slime'); a.P('rag', 21, 49, 41, 49, 42 + p.sway, 57, 37 + p.sway, 54, 31 + p.sway, 58, 26 + p.sway, 54, 20 + p.sway, 57, vol=2)
        s = p.sway; chain(a, 24, 48, 22 + s, 53); a.S('dgold', 19 + s, 53, 25 + s, 53, 26 + s, 57, 22 + s, 60, 18 + s, 57, vol=2); a.tone('slime', 4, 21 + s, 56, 23 + s, 56)
        shroom(a, 42, 32, 25, 1.1); shroom(a, 38, 31, 5, .8)
    def head(self, a, p):
        hoodback(a, 'rag', False); skull(a, p, 'slime', 'obone', .96, crack=True); hoodrim(a, p, 'rag', None, .96)
        a.S('rag', 14, 24, 17, 11, 29, 4.6, 41, 8, 46, 21, 41, 15, 31, 12, 22, 15.6, 18, 27, vol=2)
        a.S('slime', 22, 13, 30, 9, 40, 11, 41, 15, 38.6, 14.6, 37, 19, 35, 14, 31, 13.4, 29, 18, 27, 14.4, vol=2)              # слизь стекает
        shroom(a, 21, 9, -30, 1); shroom(a, 27, 5.4, -8, .8)
    def weapon(self, a, p):
        bow(a, p, 23, 8, 'obone', 4.2, 3, 'rag', None, 'slime')
        for x in (-14, 9): a.E('slime', x, 2.4 + 2.2 * p.draw, 3, 2.4, vol=1); a.l('slime', 2, 1.6, x, 4 + 2.2 * p.draw, x, 7 + 2.2 * p.draw)
    def aura(self, a, p):
        for i in range(5): q = p.t * 6.28 * (1 + i % 2) + i * 1.3; a.tone(K, 0, 30 + 27 * math.cos(q), 22 + 15 * math.sin(q * 1.3), 31 + 27 * math.cos(q), 22 + 15 * math.sin(q * 1.3))
    def fx(self, a, p):
        if p.f <= 4: burst(a, *mz(p, 5), 2 + p.f * 1.8, 'slime', 6, p.f * 14, 1.3)
        self.shaft_(a, p); t = p.f - 7; X = bows.tx(self)
        if t >= 0:                                                       # облако перекидывается на соседей
            for i, (x, y) in enumerate(((X, 38), (X - 24, 14), (X + 24, 14), (X - 26, 60), (X + 24, 60))):
                r = (3 + 2.4 * t if i == 0 else 2.6 * max(0, t - .4)) if t < 3 else 2.4
                if r > .6: cloud(a, x, y, min(r, 6), 'slime')
                if i and t in (1, 2): a.l('slime', 3, 1.4, X, 38, (X + x) / 2, (38 + y) / 2)


def shroom(a, x, y, q, s=1, mat='wine'):
    with a.at(x, y, q, s): a.L('linen', 2.4, 0, 1, 0, -3, vol=0); a.S(mat, -4, -3, -2.6, -6.4, 0, -7.4, 2.6, -6.4, 4, -3, vol=1); a.tone('linen', 4, -2, -5, 1, -6)


def cloud(a, x, y, r, mat):
    for u, v, q in ((-.8, .3, .7), (.8, .3, .7), (0, -.4, .9), (0, .5, .7)): a.E(mat, x + u * r, y + v * r, r * q, r * q, ink=False, vol=2)
    if r > 3: a.tone(K, 0, x - 2, y - 1, x + 1, y - 1, x - 1, y + 1, x, y + 1)


class VestnikChumy(BoneBow):
    id, name, tier, skill = 'vestnik_chumy', 'Вестник чумы', 4, 'Мор'
    size = .97; aw = 8.6; arm = 'sleeve'; bonemat = 'obone'; sleeve = 'purp'; cuff = 'slime'; glove = 'obone'; smear = 'slime'; ahead = 'slime'; amat = 'black'; fl = 'slime'; fl2 = 'green'; hand = (54, 35); big = 1.3; sk = 'cast'
    dummy = False; cast = dict(hand=(53, 34), wa=86, off=(9, 22), lean=-1, bob=-1)
    look = 'Чумной архиерей: высокая митра, гнилая риза, колокол в руке. Его звон поднимает умерших от яда.'

    def legs(self, a, p): legs(a, p, 'obone', 'black', w=4)
    def back(self, a, p):
        tatter(a, p, 'purp', 22, 60, trim='slime', n=7)
        for k in (-1, 1): a.S('slime', 30 + k * 9, 33, 30 + k * 19, 32, 30 + k * 23, 22, 30 + k * 21, 14, 30 + k * 15, 21, 30 + k * 10, 25, vol=2); a.l('slime', 1, 1.2, 30 + k * 12, 30, 30 + k * 20, 19)      # ворот
    def body(self, a, p):
        ribs(a, p, 'obone', 11, 'slime'); s = p.sway
        a.P('purp', 17, 33, 27, 31.4, 25.6, 42, 23 + s, 59, 13 + s, 58, 17, 44, vol=3); a.P('purp', 45, 33, 35, 31.4, 36.4, 42, 39 + s, 59, 49 + s, 58, 45, 44, vol=3)
        a.l('slime', 3, 1.6, 27, 32, 25.6, 42, 23 + s, 58); a.l('slime', 3, 1.6, 35, 32, 36.4, 42, 39 + s, 58)
        a.P('linen', 27, 48, 35, 48, 35.6 + s, 59, 31 + s, 57, 26.4 + s, 59, vol=2); a.l('slime', 1, 2, 31 + s * .5, 50, 31 + s, 55); a.l('slime', 1, 2, 29 + s * .5, 52, 33 + s * .5, 52); belt(a, 47.4, 11, 'dgold', 'slime', 3)
        for i in range(5): a.E('obone', 23 + i * 4, 36 + (2 - abs(i - 2)) * 2, 1.9, 1.9, vol=1); a.tone(K, 0, 22.6 + i * 4, 35.6 + (2 - abs(i - 2)) * 2)          # чётки из черепов
        bonepads(a, 'obone', 1.1, 2); shroom(a, 46, 31, 30, 1.1)
    def head(self, a, p):
        a.P('linen', 16, 30, 17, 16, 23, 15, 23, 31, 21, 37, 15, 36, vol=2); a.P('linen', 41, 16, 45, 16, 46, 35, 41, 36, 40, 29, vol=2)
        skull(a, p, 'slime', 'obone')
        a.P('purp', 17.6, 16, 17, 7, 23, 1, 31.4, -3, 40, 1, 46, 7, 45, 15, 31, 12.6, vol=3); a.l('slime', 3, 1.8, 18.6, 15.4, 31, 12.6, 44.6, 14.6); a.l('slime', 3, 1.4, 18, 8, 24, 2, 31.4, -1.8, 39, 2, 45, 8)
        a.E('obone', 31.6, 5.4, 3.8, 3.8, vol=2); a.tone(K, 0, 29.6, 5, 32.4, 5); a.l('obone', 1, 1, 30, 8, 33, 8)
        a.S('slime', 20, 14, 26, 12.6, 27, 17, 25.6, 19, 24, 15.6, vol=1)
    def offhand(self, a, p):                                               # колокол
        q = 26 * math.sin(p.f * 2.2) if p.pose == 'skill' else 6 * p.sway
        with a.at(0, 2, q): a.S('dgold', -2, 1, 2, 1, 4, 6, 6.4, 11, 0, 12.6, -6.4, 11, -4, 6, vol=2); a.E('dgold', 1, 13, 1.8, 1.8, vol=1); a.l('slime', 3, 1.4, -4, 8, 4, 8)
        self.palm(a)
    def weapon(self, a, p):
        L, D = bow(a, p, 24, 9, 'black', 4, 5, 'slime', None, 'slime')
        for s in (-1, 1):
            for t in (.4, .7): a.P('black', s * t * L - 1.6, D * t ** 1.7, s * t * L + 1.6, D * t ** 1.7, s * (t * L + 2), D * t ** 1.7 - 6, vol=1)
            a.E('slime', s * 6, -1, 2.4, 2.4, vol=1)
    def aura(self, a, p):
        for i in range(7):
            t = (p.t + i / 7) % 1; r = 3.4 * (1 - t) + .5; a.E('slime' if i % 2 else 'green', (i * 27) % 60, 60 - 26 * t, r, r, ink=False, vol=1)
    def fx(self, a, p):
        X = bows.tx(self); part = getattr(p, 'cast', 0)
        for r in () if part == 2 else (0, 1): ring(a, p.off[0], p.off[1] + 8, 6 + (p.f * 5 + r * 12) % 28, 5 + (p.f * 5 + r * 12) % 28, 'slime', 3, 1.3)
        if part == 1: return
        h = min(1, max(0, (p.f - 2) / 3))                                 # умерший встаёт скелетом
        for i, (x, y) in enumerate(((X - 9, 60), (X + 9, 62), (X, 55))): cloud(a, x, y, 4 + (p.f + i) % 3, 'slime')
        if h > .1:
            with a.at(X, 62 - 30 * h, 0, .8):
                a.L('bone', 2.6, 0, 12, 0, 24, vol=1)
                for y in (14, 18): a.L('bone', 2, -6, y + 2, 0, y, 6, y + 2, vol=1)
                a.L('bone', 2.2, -6, 13, -10, 4 - 4 * h, vol=1); a.L('bone', 2.2, 6, 13, 11, 5 - 4 * h, vol=1)
                a.S('bone', -8, 3, -6, -5, 0, -8, 6, -5, 8, 3, 4, 7, 4, 11, -4, 11, -4, 7, vol=2)
                for k in (-1, 1): a.E(K, k * 3.4, 1, 2.4, 2.6, vol=0, ink=False); a.tone('slime', 4, k * 3.4 - .5, 1)
            for i in range(4): a.S('dfur', X - 11 + i * 7, 64, X - 8 + i * 7, 58 + i % 2 * 2, X - 5 + i * 7, 64, vol=1)


# ================================================================== груды и големы
class Golem(Bones):
    kind = 'punch'; dies = 'crumble'; smear = 'bone'; wa = 0; cast = dict(hand=(50, 20), off=(9, 22), lean=0, bob=-2, wa=0)
    fs = 1; blow = 'fist'      # fist: одной рукой опёрся о землю, другой бьёт сверху. both: обе в замок над головой. spikes: удар в землю, и под врагом лезут клыки
    def palm(self, a): bigfist(a, self.fs, self.glove)
    def keys(self, way, th):
        """обычный удар без перебора руками: каждая рука остаётся на своей стороне"""
        fx, fy = d(th); r = rig.rest(self); up = fy < -.3; W = self.sh[0] - 41; s = 1 if fx > 0 else -1; both = self.blow == 'both'
        T = {'side': (62 + W, 46), 'up': (49 + W, 8), 'down': (49 + W, 60), 'upl': (24, 6), 'downl': (31, 60)}[way]
        w0, w1, w2 = ((50 + W, 30), (43 + W, 4), (38 + W, -4)) if not up else ((49 + W, 50), (45 + W, 57), (42 + W, 58))
        L = lambda h, j: (h[0] - 13 - W, h[1] + (3 if up else -1)) if both else (self.off[0] - 3, 56) if j < 6 and not up else (self.off[0] - 2, self.off[1] + 2)
        ax, ay = (40 + W, 32); an = lambda h: math.degrees(math.atan2(h[0] - ax, ay - h[1])); q0, q1 = an(w2), an(T)
        while s * (q1 - q0) < 0 and not up: q1 += 360 * s
        def P(h, j, **k): return dict(r, **{**dict(hand=h, off=L(h, j), wa=0, pose='attack', smear=None, away=h[1] < 26), **k})
        A = [(self.smear, ax, ay, math.dist((ax, ay), T) + 6, q0 + (q1 - q0) * .25, q1, 13)]; m = (ax + d(q0 + (q1 - q0) * .5)[0] * 27, ay + d(q0 + (q1 - q0) * .5)[1] * 27)
        k = (lambda j: dict(extra=self.teeth(way, th, j))) if self.blow == 'spikes' else lambda j: {}
        out = [P(w0, 0, lean=-3 * s, bob=1), P(w1, 1, lean=-8 * s, bob=0 if not up else 4, dx=-2 * s), P(w2, 2, lean=-11 * s, bob=-1 if not up else 5, dx=-3 * s, dy=-3 if both and not up else 0, charge=.7), P(m, 3, lean=3 * s, dx=3 * s, dy=-5 if both else -2),
               P(T, 4, lean=(14 if way == 'side' else 6) * s, dx=7 * s * abs(fx) + 2 * s, dy=4 * fy * (not up) - 4 * up, bob=5 if not up else -1, mouth=1, arcs=A, **k(4)), P((T[0], T[1] + (2 if not up else 0)), 5, lean=(13 if way == 'side' else 5) * s, dx=6 * s * abs(fx) + 2 * s, dy=3 * fy * (not up) - 3 * up, bob=5 if not up else -1, mouth=1, **k(5)),
               P(((T[0] + self.hand[0]) / 2, (T[1] + self.hand[1]) / 2), 6, lean=4 * s, dx=2 * s, bob=2, away=False, **k(6)), dict(r, pose='attack')]
        return out
    def teeth(self, way, th, j):
        fx, fy = d(th); h = {4: .75, 5: 1, 6: .45}[j]
        def f(a, p, u):
            a.use('fx')
            for i in range(4):
                x, y = 34 + fx * (30 + i * 11) + (i % 2 - .5) * 6 * abs(fy), 60 + fy * (22 + i * 9) * (1 if fy > 0 else .8); H = (12 + 5 * i) * h; w = 4 + i * .8
                a.S('dfur', x - w - 2, y + 2, x, y - 2, x + w + 2, y + 2, vol=0); a.P('bone', x - w, y + 1, x + w, y + 1, x + 2 + i, y - H, vol=2); a.l(self.smear, 3, 1.4, x - w + 1.4, y - 1, x + 1 + i, y - H + 3)
        return f


def bigfist(a, s, mat='bone', spike=None):
    with a.at(0, 0, 0, s):
        if spike:
            for x in (-4, 0, 4): a.P(spike, x - 1.6, -3.6, x + 1.6, -3.6, x, -8, vol=0)
        a.S(mat, -6, -4, 0, -5.6, 6, -4, 6.6, 2, 4, 5.6, -4, 5.6, -6.6, 2, vol=2)
        for x in (-3, 0, 3): a.l(mat, 0, 1, x, -4, x, 0)


def smallskull(a, x, y, s=1, q=0, mat='bone', eye=None):
    with a.at(x, y, q, s):
        a.S(mat, -5, 0, -4, -4.6, 0, -6, 4, -4.6, 5, 0, 3, 2.6, 2.6, 5, -2.6, 5, -3, 2.6, vol=2)
        for k in (-1, 1): a.E(K, k * 2.1, -.6, 1.5, 1.6, vol=0, ink=False)
        if eye:
            for k in (-1, 1): a.tone(eye, 4, k * 2.1 - .5, -1)


class KostyanayaGruda(Golem):
    id, name, tier, skill = 'kostyanaya_gruda', 'Костяная груда', 1, 'Сборка'
    size = .91; aw = 8.6; hand = (48, 46); off = (12, 47); reach = 11; wlen = 6
    look = 'Куча костей, которая решила встать. Череп торчит сбоку, руки из разных скелетов.'
    cast = dict(hand=(46, 40), off=(16, 40), lean=0, bob=3, wa=0)

    def legs(self, a, p): legs(a, p, 'obone', w=4, wide=7)
    def body(self, a, p):
        a.S('obone', 16, 52, 14, 40, 20, 31, 31, 28, 43, 32, 47, 42, 45, 52, 31, 55, vol=4)
        for x, y, q, m in ((20, 36, 30, 'bone'), (40, 37, -40, 'bone'), (24, 48, -15, 'bone'), (38, 48, 20, 'bone'), (31, 51, 0, 'obone'), (17, 45, 80, 'obone'), (44, 44, 70, 'obone')):
            with a.at(x, y, q): loosebone(a, m, 11, 2.8)
        for i in range(3): a.L('bone', 2, 25, 38 + i * 3, 31, 36.6 + i * 3, 37, 38 + i * 3, vol=1)
        smallskull(a, 38, 42, .7, 20, 'obone')
    def head(self, a, p):
        with a.at(32, 26, 9), a.at(-31, -24): skull(a, p, 'ruby', 'bone', .84, crack=True)
    def fx(self, a, p): merge(a, p, 3, 'bone', 'ruby')


def merge(a, p, n, mat, glow):
    """кости соседей слетаются в него"""
    for i in range(n * 3):
        t = min(1, max(0, p.f / 5 - (i % 3) * .12)); q = i / (n * 3) * 6.28 + .4
        if 0 <= t < 1:
            R = 40 * (1 - t) + 8; x = 31 + R * math.cos(q) * 1.1; y = 38 + R * math.sin(q) * .6
            if i % 3 == 0: smallskull(a, x, y, .8, t * 200, mat)
            else:
                with a.at(x, y, i * 50 + t * 240): loosebone(a, mat, 8)
    if p.f >= 5: burst(a, 31, 36, 32 - (p.f - 5) * 2, glow, 10, p.f * 12, 1.6, 3, .8)


class KostyanoyGolem(Golem):
    id, name, tier, skill = 'kostyanoy_golem', 'Костяной голем', 2, 'Голем костей'
    size = .95; aw = 11; hand = (50, 45); off = (10, 46); sh = (43, 36); so = (17, 36); reach = 12; wlen = 8; fs = 1.15
    look = 'Три скелета срослись в одного великана. На груди два лишних черепа, кулаки тяжелее головы.'

    def legs(self, a, p): legs(a, p, 'bone', w=6, wide=7.4)
    def body(self, a, p):
        a.S('obone', 14, 38, 20, 30, 31, 28, 42, 30, 48, 38, 43, 47, 37, 52, 25, 52, 19, 47, vol=4)
        for i in range(3):
            for k in (-1, 1): a.L('bone', 2.8, 31 + k * 2, 36 + i * 4, 31 + k * 8, 34.6 + i * 4, 31 + k * (13 - i * 2), 37 + i * 4, vol=1)
        a.L('bone', 4, 31, 31, 31, 50, vol=2); smallskull(a, 23, 38, 1, -12, 'bone', 'ruby'); smallskull(a, 40, 38, 1, 12, 'bone', 'ruby')
        a.S('bone', 23, 48, 31, 50, 39, 48, 37, 54, 31, 52, 25, 54, vol=2)
        for k in (-1, 1): a.S('bone', 31 + k * 9, 33, 31 + k * 13, 28, 31 + k * 19, 30, 31 + k * 20, 36, 31 + k * 13, 38, vol=3)
    def head(self, a, p):
        for k, x in ((-1, 22), (1, 41)): horn(a, k, x, 12, .6, 'obone')
        skull(a, p, 'ruby', 'bone', .92)
    def fx(self, a, p): merge(a, p, 5, 'bone', 'ruby')


class KostyanoyKoloss(Golem):
    id, name, tier, skill = 'kostyanoy_koloss', 'Костяной колосс', 3, 'Топот колосса'; folk = True
    size = .97; aw = 12.6; hand = (51, 44); off = (9, 45); sh = (44, 34); so = (16, 34); reach = 12; wlen = 9; fs = 1.35; glove = 'dbone'; smear = 'flame'; blow = 'both'
    look = 'Сгорбленная гора костей с бычьими рогами. В рёбрах горит огонь, кулаки обиты чужими черепами.'
    cast = dict(hand=(51, 30), off=(9, 30), lean=0, bob=-2, wa=0)

    def tweak(self, k): f = k['f']; k['dy'] = (0, 2, -8, -16, 0, 2, 1, 0, 0, 0)[f]; k['bob'] = (0, 3, -1, -1, 4, 4, 2, 1, 0, 0)[f]; k['hand'], k['off'] = ((51, 24), (9, 24)) if f in (2, 3) else ((50, 48), (10, 48)) if f in (4, 5, 6) else (k['hand'], k['off'])
    def legs(self, a, p): legs(a, p, 'bone', w=7, wide=8, plate='dbone')
    def body(self, a, p):
        a.S('dbone', 11, 38, 15, 28, 26, 24, 38, 24, 48, 28, 51, 38, 44, 48, 37, 53, 25, 53, 18, 48, vol=4)
        a.S(K, 22, 35, 31, 32, 40, 35, 39, 46, 31, 50, 23, 46, vol=0, ink=False); a.E('flame', 31, 42, 6.6, 6, vol=2, ink=False); a.E('flame', 31, 43, 3, 3, vol=0, ink=False, lift=2)
        for i in range(4):
            for k in (-1, 1): a.L('bone', 2.6, 31 + k * 1.6, 35 + i * 3.6, 31 + k * 7, 33.6 + i * 3.6, 31 + k * (12 - i), 36.4 + i * 3.6, vol=1)
        a.L('bone', 4, 31, 31, 31, 51, vol=2); a.S('bone', 22, 49, 31, 51, 40, 49, 38, 55, 31, 53, 24, 55, vol=2)
        for k in (-1, 1):
            a.S('dbone', 31 + k * 8, 32, 31 + k * 12, 25, 31 + k * 20, 26, 31 + k * 22, 33, 31 + k * 15, 37, vol=3); smallskull(a, 31 + k * 16, 30, 1, k * 14, 'bone', 'flame')
            for j in (0, 1): a.P('bone', 31 + k * (10 + j * 5), 26 + j, 31 + k * (14 + j * 5), 26 + j, 31 + k * (13 + j * 7), 18 + j * 2, vol=1)
    def head(self, a, p):
        with a.at(0, 3):
            for k, x in ((-1, 21), (1, 42)): horn(a, k, x, 13, .92, 'obone')
            skull(a, p, 'flame', 'bone', .9)
    def fist(self, a, p): bigfist(a, self.fs, 'dbone', 'bone')
    offhand = fist
    def fx(self, a, p):
        q = p.f - 4
        if q >= 0:
            quake(a, q, 1, 'flame')
            if q < 4 and not a.nofolk: a.R('linen', 78 + q * 4, 40 - q * 6 + q * q * 2, 6, 7, vol=1); a.E('skin', 82 + q * 4, 37 - q * 6 + q * q * 2, 3.2, 3.2, vol=1)       # лёгкий враг отлетает


def quake(a, q, s, mat):
    ring(a, 30, 61, (14 + q * 9) * s, (3 + q * 2) * s, mat, 3, 2); ring(a, 30, 61, (8 + q * 9) * s, (2 + q * 2) * s, 'linen', 3, 1.4)
    for i in range(8):
        k = -1 if i % 2 else 1; x = 30 + k * (12 + i * 4 + q * 5) * s; y = 60 - max(0, (12 + i % 3 * 6) * math.sin(min(1, (q + .6) / 3.6) * 3.14))
        a.S('dfur', x - 3, y + 1, x - 1, y - 3, x + 3, y - 2, x + 3, y + 2, vol=1)


class KostyanoyTitan(Golem):
    id, name, tier, skill = 'kostyanoy_titan', 'Костяной титан', 4, 'Землетрясение'
    size = .97; aw = 14; hand = (52, 45); off = (9, 46); sh = (47, 29); so = (13, 29); reach = 12; wlen = 10; fs = 1.5; glove = 'dbone'; smear = 'viol'; blow = 'spikes'; sleeve = 'dbone'; cuff = 'gold'
    look = 'Титан из целого кладбища: корона из клыков, драконий череп, фиолетовое сердце. От его шага трескается земля.'
    tweak = KostyanoyKoloss.tweak

    def legs(self, a, p): legs(a, p, 'dbone', w=8, wide=8.6, plate='bone')
    def back(self, a, p):
        for k in (-1, 1):                                              # хребты за спиной
            for j in range(4): a.P('bone', 30 + k * (6 + j * 5), 28 + j * 2, 30 + k * (11 + j * 5), 30 + j * 2, 30 + k * (13 + j * 5.4), 9 + j * 5, vol=2)
    def body(self, a, p):
        a.S('dbone', 7, 36, 9, 24, 21, 15, 40, 15, 53, 24, 55, 36, 47, 49, 38, 54, 24, 54, 15, 49, vol=4)
        a.S(K, 18, 36, 31, 32, 44, 36, 42, 47, 31, 51, 20, 47, vol=0, ink=False); r = 1 + .12 * math.sin(p.t * 6.28)
        a.E('viol', 31, 41.6, 8.6 * r, 7.6 * r, vol=2, ink=False); a.E('viol', 31, 42, 4 * r, 4 * r, vol=0, ink=False, lift=2)
        for i in range(4):
            for k in (-1, 1): a.L('bone', 3, 31 + k * 9, 34 + i * 4, 31 + k * (15 - i), 36.4 + i * 4, 31 + k * (10 - i), 38.6 + i * 4, vol=1)
        a.L('gold', 3, 18, 50, 31, 53, 44, 50, vol=1); smallskull(a, 31, 51, .95, 0, 'bone', 'viol')
        for k in (-1, 1):
            a.S('bone', 31 + k * 9, 27, 31 + k * 12, 16, 31 + k * 22, 17, 31 + k * 26, 28, 31 + k * 17, 33, vol=3); smallskull(a, 31 + k * 18, 23.6, 1.3, k * 14, 'dbone', 'viol')
            a.L('gold', 1.8, 31 + k * 10, 30, 31 + k * 17, 33, 31 + k * 25, 29, vol=1)
    def head(self, a, p):
        with a.at(31, 25, 0, .86), a.at(-31, -20):
            for k, x in ((-1, 20), (1, 43)): horn(a, k, x, 12, 1.1, 'bone')
            skull(a, p, 'viol', 'bone')
            a.P('gold', 19, 14.6, 18, 5, 24, 8.4, 27, 0, 32, 7.4, 37, -.4, 40, 8, 45, 4.4, 44.6, 14, 32, 11.6, vol=2); a.gem('viol', 32, 9.6, 2.6)
    def fist(self, a, p): bigfist(a, self.fs, 'dbone', 'bone'); a.l('viol', 3, 1.4, -6, 4, 6, 4)
    offhand = fist
    def aura(self, a, p):
        for i in range(7):
            t = (p.t + i / 7) % 1; a.E('viol' if i % 2 else 'purp', 2 + (i * 29) % 58, 60 - 28 * t, 2.4 * (1 - t) + .5, 2.4 * (1 - t) + .5, ink=False, vol=0)
    def fx(self, a, p):
        q = p.f - 4
        if q >= 0:
            quake(a, q, 1.15, 'viol')
            for k in (-1, 1):                                          # трещины светятся
                L = min(1, (q + 1) / 3) * (1 if q < 4 else .5); pts = [30 + k * 8, 61, 30 + k * (8 + 14 * L), 64, 30 + k * (8 + 24 * L), 60, 30 + k * (8 + 38 * L), 64]
                a.l(K, 0, 4, *pts); a.l('viol', 3, 2, *pts)
            for i, x in enumerate((-16, 78, 90)):
                h = max(0, math.sin(min(1, (q + 1 - i * .3) / 4) * 3.14)); a.P('dbone', x - 5, 65, x + 5, 65, x + 1, 65 - 26 * h, vol=2) if h > .15 else None


ALL = [Skelet, SkeletVoin, KostyanoyLatnik, KostyanoyStrazh, VechnyStrazh, RytsarSmerti, PovelitelUzhasa, SkeletLuchnik, KostyanoyStrelok, MyortvyStrelok, PrizrachnyStrelok,
       ChumnoyStrelok, VestnikChumy, KostyanayaGruda, KostyanoyGolem, KostyanoyKoloss, KostyanoyTitan]
PARENT = dict(skelet_voin='skelet', kostyanoy_latnik='skelet_voin', kostyanoy_strazh='kostyanoy_latnik', vechny_strazh='kostyanoy_strazh', rytsar_smerti='kostyanoy_latnik', povelitel_uzhasa='rytsar_smerti',
              skelet_luchnik='skelet', kostyanoy_strelok='skelet_luchnik', myortvy_strelok='kostyanoy_strelok', prizrachny_strelok='myortvy_strelok', chumnoy_strelok='kostyanoy_strelok', vestnik_chumy='chumnoy_strelok',
              kostyanaya_gruda='skelet', kostyanoy_golem='kostyanaya_gruda', kostyanoy_koloss='kostyanoy_golem', kostyanoy_titan='kostyanoy_koloss')
TITLE = 'Ветка Скелета'
LINES = [('Щит', 'skelet skelet_voin kostyanoy_latnik kostyanoy_strazh vechny_strazh'), ('Ужас', 'skelet skelet_voin kostyanoy_latnik rytsar_smerti povelitel_uzhasa'), ('Лук', 'skelet skelet_luchnik kostyanoy_strelok myortvy_strelok prizrachny_strelok'),
         ('Чума', 'skelet skelet_luchnik kostyanoy_strelok chumnoy_strelok vestnik_chumy'), ('Груда костей', 'skelet kostyanaya_gruda kostyanoy_golem kostyanoy_koloss kostyanoy_titan')]
START = 'povelitel_uzhasa'
