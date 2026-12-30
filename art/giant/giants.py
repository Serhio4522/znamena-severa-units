"""Ветка Великана: 22 бойца. Рисуются в той же клетке 64x64, что и все, а в игре вся картинка чуть растянута (scale), поэтому великан крупнее соседей.
Голова маленькая, плечи и руки огромные: так видно, что он велик, даже без растягивания."""
import math, sys
from contextlib import contextmanager
from pathlib import Path
_A = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(_A), str(_A / 'skeleton')]
import fire
from engine import Fighter
from kit import d, ramp, M, INK
from units import chain, burst, ring, feather, crown
from skeletons import quake, horn, smallskull, tatter
import bows
K = INK
M.update(sand=ramp('34283a', '6c5454', 'a08a78', 'ccb898', 'f0e2c0'), rock=ramp('2a2838', '4a4858', '74727e', 'a3a2a6', 'd6d3cc'), clay=ramp('5a2834', '964a3c', 'd08452', 'eeb078', 'ffdaa6'), pink=ramp('6a2c40', 'aa5450', 'e8947a', 'ffbe9c', 'ffe4c8'), ash=ramp('343648', '5a6070', '8c96a0', 'bcc6c8', 'eaf0ea'),
         iron=ramp('181c2e', '323a52', '5a667e', '8c9cb0', 'd0dce6'), moss=ramp('1c2c24', '34502c', '5e8038', '90b04c', 'c8dc80'), bronze=ramp('4a2024', '8a4826', 'c8803a', 'ecb45c', 'ffe8a4'))

OWN = {k: M[k] for k in 'sand rock clay pink ash iron moss bronze'.split()}


# ------------------------------------------------------------------ тело
def glegs(a, p, mat='clay', foot=None, w=10, wide=8.6, wrap=None, plate=None):
    foot = foot or mat; q = p.u.long; n = 51 - q * .5                          # q — насколько ноги длиннее обычных
    for k in (-1, 1):
        s = p.stride * k; x = 30 + k * wide + s * 7; y = 58 - max(0, p.lift * k) * 4 * (p.pose == 'walk')
        a.L(mat, w, 30 + k * (wide - 1.4), 47 + p.bob - q, 30 + k * wide + s * 3, n + p.bob * .5, x, y - 3, vol=2)
        if plate: v = 30 + k * wide + s * 3; a.S(plate, v - 5.6, n, v, n - 3.4, v + 5.6, n, x + 5.6, y - 3, x - 5.6, y - 3, vol=2); a.l(plate, 1, 1.2, v - 4.6, n + 1.6, v + 4.6, n + 1.6)
        with a.at(x, y, -s * 12):
            a.S(foot, -6, -4, 3, -5, 8, -2.6, 10, 0, 9.4, 2, -6, 2, vol=2)
            if foot == mat: [a.l(foot, 0, 1, q, -.6, q + .6, 1.4) for q in (4.4, 7)]
            if wrap: a.R(wrap, -6, -7.4, 11, 4, vol=1); a.l(wrap, 0, 1, -5, -5.4, 4.6, -5.4)


def trunk(a, mat='clay', w=18, belly=0, top=27, chest=True, navel=False):
    """туловище: широкие плечи, belly — насколько вываливается живот"""
    b = belly
    a.S(mat, 31 - w, 35, 31 - w + 3, top + 2, 24, top - 1, 38, top - 1, 31 + w - 3, top + 2, 31 + w, 35, 31 + w - 3 + b, 43, 31 + 11 + b, 51, 31, 53 + b * .3, 31 - 11 - b, 51, 31 - w + 3 - b, 43, vol=5)
    if chest: a.l(mat, 1, 1.4, 21, 37, 26, 39, 31, 37.6, 36, 39, 42, 37); a.l(mat, 1, 1.2, 31, 32, 31, 37.6)
    if navel: a.E(mat, 32, 46, 1.6, 1.8, vol=0, ink=False, lift=-2)


def loin(a, p, mat='dfur', w=13, top=46, hem=54, belt=None, buckle=None):
    s = p.sway * 1.4 - p.stride * 1.5; e = []
    for i in range(9): e += [31 + w + 1 - (2 * w + 2) * i / 8 + s, hem - (4 if i % 2 else 0) + i * 5 % 3]
    a.P(mat, 31 - w, top, 31 + w, top, *e, vol=3)
    if belt: a.L(belt, 4, 31 - w, top, 31, top + 1.6, 31 + w, top, vol=1)
    if buckle: a.E(buckle, 32, top + 1.4, 3.4, 3.2, vol=2); a.tone(K, 0, 31.6, top + 1)


@contextmanager
def hd(a, s=.8, y=0, x=0):
    """голова рисуется в обычных размерах, а здесь уменьшается и садится на плечи"""
    with a.at(31 + x, 30 + y, 0, s * .84), a.at(-31, -31): yield


def eyes(a, p, glow=None, x=32, y=23.4, gap=5):
    """глаза ставятся целыми точками экрана, оба от одного места: в стойке голова качается, а глаза не мигают и не меняют размер"""
    u, v = (int(math.floor(c)) for c in a.tr(x, y)); w = M[glow][3] if glow else M['white'][3]; im = a.img; dark = INK + (255,)
    for k in (-gap, gap - 2):
        if p.blink or p.hurt: im[v + 1, u + k:u + k + 3] = dark; continue
        im[v:v + 2, u + k:u + k + 3] = w + (255,); im[v:v + 2, u + k + 1 + (not glow)] = (M[glow][4] + (255,)) if glow else dark


def mug(a, p, skin='clay', brow='hair', eye=None, mad=True, teeth=2, ears=True):
    """грубое лицо: тяжёлый лоб, большой нос, нижние клыки"""
    if ears: a.E(skin, 17.6, 23, 3.4, 4.2, vol=1); a.tone(skin, 0, 17, 23)
    a.S(skin, 18.6, 20, 20.4, 11, 27, 6.4, 36, 6.4, 43, 11, 45, 20, 45.6, 29, 41.6, 36.4, 33, 39, 25, 37, 19, 30, vol=4)
    q = 1.6 if mad else -1
    a.L(brow or skin, 3, 22.4, 19.4 - q * .4, 29.6, 20 + q, vol=1); a.L(brow or skin, 3, 35, 20 + q, 42.6, 19 - q * .4, vol=1)
    a.S(skin, 30.4, 23, 34, 21.6, 37.6, 23.6, 39.8, 28, 36, 30.6, 31, 29.6, 29.6, 26.6, vol=2, lift=0); a.tone(skin, 0, 32.4, 28.4, 36.4, 28.8); eyes(a, p, eye)
    m = 4 if p.mouth else 0
    if m: a.S(K, 26, 32, 33, 31.4, 41, 31.6, 39.6, 34 + m, 33, 35.6 + m, 27.4, 34 + m, vol=0, ink=False); a.l('red', 2, 2, 30, 33.4 + m, 37, 33.4 + m)
    else: a.l(K, 0, 1.5, 26.6, 33.4, 33, 32.8, 40.4, 33)
    for i in range(teeth): x = (28.6, 38.4, 33.4)[i]; a.P('white', x - 1.5, 34 + m * .8, x + 1.5, 34 + m * .8, x + .2, 29.8 + m * .8, vol=0)


def bigbeard(a, mat, L=46, w=12, s=0):
    a.S(mat, 19, 24, 23, 29, 31, 31, 39, 30, 45, 24, 45, 34, 31 + w * .8 + s * .5, L - 5, 32 + s, L, 31 - w * .7 + s * .5, L - 6, 19, 34, vol=3)
    a.l(mat, 1, 1.3, 27, 34, 28 + s * .4, L - 7); a.l(mat, 1, 1.3, 36, 34, 35 + s * .4, L - 7); a.l(mat, 4, 1.3, 23, 30, 30, 32)


@contextmanager
def over(a):
    """броня на плечах лежит поверх руки: рука выходит из-под неё, а не растёт сверху"""
    top = a.img; a.img = a.layers['pads']
    try: yield
    finally: a.img = top


def pauldron(a, k, mat, s=1, y=31, x=16, spikes=0, spike='iron', trim=None, long=1):
    with over(a), a.at(31 + k * x, y, 0, k * s, s):
        for i in range(spikes): u, v = d(-34 + i * 44); a.P(spike, u * 7 - v * 2.4 * long, v * 6 + u * 2.4 * long, u * 7 + v * 2.4 * long, v * 6 - u * 2.4 * long, u * 14 * long, v * 13 * long, vol=1)
        a.S(mat, -7, -4, -1, -8, 6, -6, 9.6, 1, 8, 6.6, -6, 5, vol=3)
        if trim: a.l(trim, 3, 1.7, -5.6, 4, 7.4, 5.4, 9, 1)


def rock(a, x, y, r, mat='rock', q=0, moss=False, snow=False):
    """камень с гранями, катится — грани едут вместе с ним"""
    with a.at(x, y, q, r / 10):
        a.P(mat, -10, -2, -7.6, -8, -1, -10, 6.6, -8, 10, -1.6, 8, 6, 2, 10, -6, 8.4, vol=5)
        a.l(mat, 1, 1.6, -7, -6, -1, -3, 1, 4, 2, 9); a.l(mat, 1, 1.4, -1, -3, 6, -6); a.l(mat, 4, 1.4, -6, -7, -1.6, -8.6, 4, -7.4); a.l(mat, 0, 1.4, 4, 3, 7, 1)
        if moss: a.S('moss', -8, -5, -3, -9.6, 4, -8.6, 2, -5, -2, -6, -5, -2, vol=1, ink=False)
        if snow: a.S('white', -8, -5, -4, -9.4, 1, -10, 6, -8, 4, -5.4, 0, -7, -3, -4.4, vol=1, ink=False)


def bandrock(a, x, y, r, q=0, mat='sand', band='rust', rivet='steel'):
    rock(a, x, y, r, mat, q)
    with a.at(x, y, q, r / 10): a.L(band, 5, -9, -3, 0, 1, 9, 5, vol=1); [a.E(rivet, u, v, 1.5, 1.5, vol=0, ink=False, lift=1) for u, v in ((-6, -1.6), (0, 1), (6, 3.6))]


def club(a, mat='wood', L=24, w=5, stud=None, band=None, spike=None):
    if spike:
        for i, y in enumerate((-L + 3, -L + 9, -L + 15)):
            for k in (-1, 1): a.P(spike, k * (w - 1), y - 2, k * (w - 1), y + 2, k * (w + 5), y - 1.4 + i, vol=1)
    a.S(mat, -2, 8, -2.3, -4, -w * .8, -L + 12, -w, -L + 4, -w * .6, -L - 1, w * .6, -L - 1, w, -L + 4, w * .8, -L + 12, 2.3, -4, 2, 8, vol=3)
    if band: a.L(band, 2.8, -w, -L + 4, w, -L + 4, vol=1); a.L(band, 2.8, -w * .8, -L + 12, w * .8, -L + 12, vol=1)
    if stud: [a.E(stud, u, v, 1.4, 1.4, vol=1) for u, v in ((-2, -L + 8), (2, -L + 8), (0, -L + 1), (0, -L + 15.6))]


def X1(u): return bows.tx(u)


def paw(a, s, mat, spike=None):
    """кулак — просто круглый кулачок, без пальцев и складок"""
    with a.at(0, 0, 0, s):
        if spike: [a.P(spike, 4.6, y - 1.5, 4.6, y + 1.5, 9.6, y, vol=0) for y in (-3, .4, 3.6)]
        a.E(mat, 0, 0, 6.3, 5.9, vol=2)


def warn(a, p, x, y=60):
    """знак ⚠: клетка, куда сейчас придётся удар"""
    if p.f > 4 or p.cast == 1: return
    r = 1 + .12 * (p.f % 2); ring(a, x, y - 3, 21 * r, 9 * r, 'red', 3, 2)
    with a.at(x, 6, 0, r): a.P('gold', 0, -9, 9.4, 7, -9.4, 7, vol=1); a.L(K, 0, 0, 0, 0) if 0 else None; a.l(K, 0, 2.4, 0, -4, 0, 1.6); a.flat(K, 0, -1.2, 3.4, 1.2, 3.4, 1.2, 5.4, -1.2, 5.4)


def smash(a, p, u, mat='flame', s=1, crack=True, dust='dfur'):
    """удар по земле у врага: вспышка, трещины, летят камни"""
    f = p.f - 5; X = X1(u)
    if f < 0 or p.cast == 1: return
    if crack:
        g = min(1, (f + 1) / 2)
        for k, m in ((-1, 1), (1, 1), (-1, -.5), (1, -.6)): pts = [X, 60, X + k * 8 * g * s, 60 + m * 3, X + k * 15 * g * s, 60 + m * 2, X + k * 24 * g * s, 60 + m * 5]; a.l(K, 0, 3.4, *pts); a.l(mat, 3 if f < 3 else 1, 1.5, *pts)
    if f < 3: burst(a, X, 46, (16, 24, 28)[f] * s, mat, 10, f * 14, (3, 2.2, 1.2)[f]); ring(a, X, 60, (13 + f * 6) * s, (4 + f * 1.6) * s, 'linen', 3, 1.8)
    for i in range(7):
        k = -1 if i % 2 else 1; t = min(1, (f + .5) / 4); x = X + k * (4 + i * 2.4 + 12 * t) * s; y = 60 - (14 + i * 5 % 12) * s * math.sin(t * 3.14); rock(a, x, y, 2 + i % 3 * .8, 'rock', i * 40 + f * 50)


def stars(a, x, y, f, mat='glow', n=3, r=12):
    """оглушён: звёзды над головой"""
    for i in range(n): q = i / n * 6.28 + f * .7; a.star(x + r * math.cos(q), y + 4 * math.sin(q), mat, 2)


class Giant(Fighter):
    dies = 'fall'; heavy = 1; mood = OWN; scale = 1.3; long = 7; tall = 5; fat = 15; skin = 'clay'; sleeve = 'clay'; glove = 'clay'; sh = (45, 33); so = (16, 33); aw = 11; fs = 1.05; hand = (52, 46); off = (9, 47); wa = 6; wlen = 24; swidth = 13; smear = 'linen'; reach = 13; arm = 'sleeve'
    cast = dict(hand=(51, 28), off=(9, 30), lean=0, bob=-1, wa=0)
    def palm(self, a): paw(a, self.fs, self.glove)
    def wind(self, k):                                                        # замах над плечом, а не через лицо
        x, y = k['hand']
        if k['pose'] in ('attack', 'skill') and (self.kind in ('swing', 'punch') or self.kind == 'throw' and not self.roll and not self.lob) and not k.get('smear') and not k.get('away') and not k.get('mouth') and not k.get('fix') and abs(x - 31) < 15 and y < 44:
            if self.kind == 'swing': k['hand'] = (48, 24); k['wa'] = -34; k['behind'] = True
            else: k['hand'] = (47, 35)
        if k['pose'] in ('attack', 'skill') and self.kind == 'punch' and not k.get('fix') and k.get('smear') != 'off' and not k.get('away'): k['off'] = (min(k['off'][0], 10), k['off'][1])
    def fist(self, a, p): self.palm(a)
    def offhand(self, a, p): self.palm(a)
    def legs(self, a, p): glegs(a, p, self.skin)


def heave(u, way):
    """огромный молот двумя руками: висит за спиной, падает отвесно и продавливает (позы молотов героев, hero/arms.py)"""
    import arms, rig; r = rig.rest(u); ks = arms.smash(u, way)
    ks[0] = {**rig.mix(r, ks[1], .5), **{n: ks[0][n] for n in ('th', 't', 'f', 'pose')}, 'smear': None, 'stride': 0, 'away': 0, 'behind': 0}; ks[6] = {**rig.mix(ks[5], r, .6), **{n: ks[6][n] for n in ('th', 't', 'f', 'pose')}, 'smear': None, 'away': 0, 'behind': 0}
    if u.tall > 6 and way in ('up', 'upl'):                                   # самому высокому кадра сверху не хватает
        for i in (2, 3, 4, 5): k = ks[i]; k['hand'] = (k['hand'][0], k['hand'][1] + 7)
    if way in ('side', 'down'):
        for i in (4, 5): k = ks[i]; k['hand'] = (k['hand'][0], k['hand'][1] + 4)              # кулаки у груди, а не у рта
    for i, k in enumerate(ks): x, y = d(k['wa']); n = u.haft if i in (0, 6, 7) else u.haft - 3; k['off'] = (k['hand'][0] - x * n, k['hand'][1] - y * n)      # обе руки ни разу не отпускают рукоять
    return ks


class Mauler(Giant):
    """огромная дубина или молот: держит двумя руками и в стойке, и на ходу, и в ударе (просьба автора 30.12)"""
    maul = 1; two = 1; haft = 16.4; slip = 0; kind = 'swing'; own = staticmethod(heave); hand = (46, 41); wa = 52; off = (33, 51)


class Puncher(Giant):
    kind = 'punch'; wa = 0; wlen = 7; reach = 12


def leap(f, k, top=30):
    """прыжок пузом: присел, взлетел, раскинул руки и плашмя рухнул на кадре 4. Падает на зрителя, поэтому туловище видно сплющенным"""
    k['dy'] = (0, 1, -.55 * top, -top, 3, 1, 3, 2, 0, 0)[f]; k['dx'] = 0; k['tilt'] = (0, 0, -6, 5, 0, 0, 0, 0, 0, 0)[f]
    k['sv'] = (.95, .84, 1.08, .92, .62, .7, .64, .74, .9, 1)[f]; k['sq'] = (1.04, 1.1, .94, 1.04, 1.24, 1.16, 1.22, 1.1, 1.03, 1)[f]; k['bob'] = (0, 2, 0, 0, 5, 4, 5, 3, 1, 0)[f]; k['lean'] = 0
    if 2 <= f <= 3: k['hand'], k['off'] = (59, 22), (3, 22)
    if 4 <= f <= 6: k['hand'], k['off'] = (60, 40), (2, 40)
    k['mouth'] = int(2 <= f <= 6); k['hurt'] = False


# ================================================================== тир 0
class Velikan(Mauler):
    tall = 3
    id, name, tier, skill = 'velikan', 'Великан', 0, ''
    size = .9
    look = 'Горный верзила в медвежьей шкуре через плечо. Дубину выломал по дороге: это просто сосна без веток.'

    def body(self, a, p):
        trunk(a, 'clay', 17, 1); a.S('dfur', 16, 30, 23, 26, 30, 31, 38, 41, 43, 47, 31, 51, 20, 48, 15, 40, vol=3); [a.l('dfur', 3, 1.2, x, y, x + 1.6, y + 3) for x, y in ((20, 34), (25, 37), (24, 43), (31, 44), (36, 46))]
        loin(a, p, 'dfur', 13, belt='leath', buckle='obone')
    def head(self, a, p):
        with hd(a, .8, 1):
            mug(a, p); a.S('hair', 17, 19, 16, 9, 22, 6, 24, 1, 29, 4, 34, 0, 37, 5, 43, 5, 45.6, 12, 44.6, 18, 38, 12.6, 30, 14.6, 22, 13, vol=3)
            a.S('hair', 20, 29, 24, 32, 26, 37, 33, 36.4, 40, 37, 43, 30, 43, 37, 34, 42, 24, 40, vol=2)
    def weapon(self, a, p):                                                   # сосна, вывернутая с корнем: комель вместо бойка
        a.S('wood', -2.8, 20, -3, -6, -6, -18, -9.6, -26, -10, -38, 10, -38, 9.6, -26, 6, -18, 3, -6, 2.8, 20, vol=4)
        for x, y, u, v in ((-7, -35, -16, -42), (7, -35, 15, -44), (0, -37, 2, -47)): a.P('wood', x - 4, y + 3, x + 4, y + 3, u + 1.4, v, u - 1.4, v + 1, vol=2)
        a.E('tan', 0, -37.6, 8.6, 3.4, vol=1); a.l('wood', 1, 1.2, -4, -37.6, 0, -39, 4, -37.4, 0, -36.4); [a.l('wood', 1, 1.4, x, -12 - i * 4, x + 1, -20 - i * 4) for i, x in enumerate((-2, 2.4, -4.4))]; a.L('wood', 3, 4, -10, 9, -15, vol=1); [a.L('leath', 2.2, -3, y, 3, y + 1.6, vol=0) for y in (1, 6, 11)]


# ================================================================== железо: дубина
class ZheleznyVelikan(Mauler):
    id, name, tier, skill = 'zhelezny_velikan', 'Железный великан', 1, 'Удар дубиной'; sk = 'blow'; far = (1,); land = 5
    size = .93; wlen = 26; cuff = 'iron'; smear = 'iron'
    look = 'На голове котёл вместо шлема, на груди печная дверца на ремнях. Дубина окована железом.'

    def legs(self, a, p): glegs(a, p, 'clay', wrap='iron')
    def body(self, a, p):
        trunk(a, 'clay', 17.6, 1); a.l('leath', 1, 3.4, 17, 31, 42, 47); a.l('leath', 1, 3.4, 45, 31, 20, 47); loin(a, p, 'leath', 13, belt='iron', buckle='rust')
        a.P('iron', 21, 32, 41, 32, 42, 45, 20, 45, vol=3); [a.E('steel', x, y, 1.3, 1.3, vol=0, ink=False) for x in (23, 39) for y in (34.4, 42.6)]; a.L('rust', 2, 26, 38.6, 36, 38.6, vol=1)
    def head(self, a, p):
        with hd(a, .8, 1):
            mug(a, p); a.S('iron', 16, 17, 16, 8, 21, 2.4, 31, .6, 41, 2.4, 46, 8, 46, 17, 31, 14.4, vol=4); a.L('iron', 3.6, 14.6, 17.4, 31, 15, 47.4, 17, vol=1); a.L('rust', 2, 28, .4, 31, -3, 34, .4, vol=1); a.l('rust', 2, 1.6, 21, 6, 20, 12)
            a.S('hair', 20, 31, 26, 36, 33, 36, 40, 36, 44, 31, 41, 41, 32, 44, 23, 41, vol=2)
    def weapon(self, a, p):                                                   # бревно в железных обручах, конец утыкан заклёпками
        a.S('leath', -2.8, 20, -3, -4, -8, -15, -11, -24, -10.6, -40, 10.6, -40, 11, -24, 8, -15, 3, -4, 2.8, 20, vol=4)
        for y, w in ((-38, 11), (-28, 11.6), (-18, 9.6)): a.L('iron', 4.4, -w, y, w, y, vol=2); [a.E('steel', x * w, y, 1.4, 1.4, vol=0, ink=False, lift=1) for x in (-.7, 0, .7)]
        [a.l('leath', 1, 1.4, x, -23, x, -32) for x in (-5, 1, 6)]; [a.L('iron', 2.2, -3, y, 3, y + 1.6, vol=0) for y in (2, 7, 12)]
    def fx(self, a, p): warn(a, p, X1(self)); smash(a, p, self, 'glow')


class ZheleznyKrushitel(Mauler):
    id, name, tier, skill = 'zhelezny_krushitel', 'Железный крушитель', 2, 'Быстрый удар дубиной'; sk = 'blow'; far = (1,); land = 5
    size = .95; wlen = 27; swidth = 15; cuff = 'iron'; aw = 11.6; smear = 'flame'
    look = 'Рогатый шлем, рыжая борода и железные наплечники. Булава с шипами весит больше лошади.'

    def legs(self, a, p): glegs(a, p, 'clay', 'iron', plate='iron')
    def body(self, a, p):
        trunk(a, 'clay', 18, 1); a.P('iron', 18, 31, 44, 31, 44, 42, 31, 48, 18, 42, vol=4); a.l('rust', 2, 1.6, 19, 41, 31, 47, 43, 41); a.l('iron', 1, 1.4, 31, 32, 31, 46)
        loin(a, p, 'rust', 13.6, belt='leath', buckle='iron'); [pauldron(a, k, 'iron', 1, trim='rust', spikes=1) for k in (-1, 1)]
    def head(self, a, p):
        with hd(a, .8, 1):
            [horn(a, k, x, 10, .95, 'obone') for k, x in ((-1, 19), (1, 43))]; mug(a, p, brow='ginger'); bigbeard(a, 'ginger', 48, 12, p.sway); p.mouth and a.S(K, 28, 32, 38, 32, 37, 37, 29, 37, vol=0, ink=False)
            a.S('iron', 16, 18, 17, 8, 24, 2, 33, 1, 41, 4, 46, 12, 46, 18, 31, 15, vol=4); a.L('rust', 3, 16, 18, 31, 15.4, 46, 17.6, vol=1); a.P('iron', 30, 14, 34.6, 14, 34, 25, 31, 25, vol=1)
    def weapon(self, a, p):                                                   # железный шар с шипами на толстом древке
        a.L('wood', 5, 0, 20, 0, -18, vol=1); [a.L('rust', 2.2, -3.4, y, 3.4, y + 1.6, vol=0) for y in (2, 7, 12)]
        for q in range(0, 360, 45): u, v = d(q + 22); a.P('steel', u * 9 - v * 4, -29 + v * 9 + u * 4, u * 9 + v * 4, -29 + v * 9 - u * 4, u * 21, -29 + v * 21, vol=2)
        a.E('iron', 0, -29, 13.4, 13, vol=5); a.L('rust', 3.6, -13, -29, 13, -29, vol=1); a.L('rust', 4, -5, -15.6, 5, -15.6, vol=1)
        for x, y in ((-5, -36), (5, -36), (0, -22)): a.P('steel', x - 3, y + 2.4, x + 3, y + 2.4, x, y - 4, vol=1)
    def fx(self, a, p): smash(a, p, self, 'flame', 1.05)


class Kostolom(Mauler):
    id, name, tier, skill = 'kostolom', 'Костолом', 3, 'Раскол брони'; sk = 'blow'; far = (1,); land = 5
    size = .93; wlen = 27; swidth = 16; cuff = 'rust'; aw = 12; smear = 'ruby'; skin = 'clay'
    look = 'Глухой шлем с решёткой, пояс из черепов. Молотом колет латы, как орехи: на бойке застряли чужие шлемы.'

    def legs(self, a, p): glegs(a, p, 'iron', 'iron', plate='rust')
    def back(self, a, p): tatter(a, p, 'wine', 20, 57, n=6, tw=14)
    def body(self, a, p):
        trunk(a, 'iron', 18.6, 1, chest=False); a.S('rust', 20, 32, 31, 29, 42, 32, 41, 42, 31, 47, 21, 42, vol=3); a.l(K, 0, 1.6, 26, 32, 28.6, 37, 26, 41); a.l('iron', 4, 1.4, 21, 41, 31, 46, 41, 41)
        loin(a, p, 'wine', 14, belt='leath'); [smallskull(a, x, y, .82, 0, 'bone') for x, y in ((21, 47.4), (31, 49), (41, 47.4))]; [pauldron(a, k, 'iron', 1.1, spikes=2, trim='rust') for k in (-1, 1)]
    def head(self, a, p):
        with hd(a, .8, 1):
            a.S('iron', 16, 32, 15.6, 14, 22, 4, 32, 1, 42, 4, 47, 14, 46.6, 32, 40, 40, 23, 40, vol=4); a.S(K, 21, 20, 32, 18.6, 44, 20, 43, 33, 37, 36, 26, 36, 22, 32, vol=0, ink=False)
            for x in (27, 38.4): p.blink or p.hurt or (a.E('flame', x, 23.4, 2.2, 1.8, vol=0, ink=False, lift=1), a.tone('white', 4, x, 22.6))
            [a.L('rust', 2, x, 20, x - .4, 35, vol=1) for x in (23.4, 28.6, 33.8, 39)]; a.L('rust', 2.6, 20, 28, 44, 28, vol=1); a.L('rust', 3.2, 17, 17.6, 32, 15.6, 46, 17.6, vol=1); a.P('rust', 29, 2, 35, 2, 34, -7, 31, -4, vol=2)
    def weapon(self, a, p):
        a.L('leath', 5, 0, 20, 0, -20, vol=1); [a.L('rust', 2.2, -3.4, y, 3.4, y + 1.6, vol=0) for y in (2, 7, 12)]
        a.P('iron', -17, -39, 17, -39, 18, -19, -18, -19, vol=5); [a.P('rust', k * 13, -41, k * 20, -41, k * 21, -17, k * 13, -17, vol=2) for k in (-1, 1)]; [a.P('steel', k * 20, y - 3, k * 20, y + 3, k * 27, y, vol=1) for k in (-1, 1) for y in (-35, -23)]
        a.L('steel', 2.4, -11, -21.6, 11, -21.6, vol=1); a.L('steel', 2.4, -11, -36.6, 11, -36.6, vol=1); smallskull(a, 0, -28.6, 1.3, 0, 'bone', 'ruby')
    def fx(self, a, p):
        smash(a, p, self, 'ruby', 1.05); f = p.f - 5; X = X1(self)
        if f >= 0 and p.cast != 1: shards(a, X, 30, f)


def shards(a, x, y, f):
    """щит и латы разлетаются на куски"""
    t = f / 4
    for i, (q, m) in enumerate(((-60, 'steel'), (-20, 'steel'), (25, 'iron'), (65, 'steel'), (110, 'iron'), (-110, 'steel'))):
        u, v = d(q); r = 8 + 26 * t
        with a.at(x + u * r, y + v * r + 26 * t * t, q + f * 70): a.P(m, -4, -4, 3, -5, 5, 1, 0, 5, -5, 2, vol=2)


class Zemlekrushitel(Mauler):
    tall = 6
    id, name, tier, skill = 'zemlekrushitel', 'Землекрушитель', 4, 'Удар по земле'; sk = 'blow'; far = (1,); land = 5
    size = .92; wlen = 27; swidth = 18; cuff = 'gold'; glove = 'iron'; sleeve = 'clay'; aw = 12.6; smear = 'flame'
    look = 'Бычьи рога, чёрные латы с горящими трещинами. Молот из куска горы: внутри камень ещё раскалён.'

    def legs(self, a, p): glegs(a, p, 'iron', 'iron', plate='gold', w=11)
    def back(self, a, p): tatter(a, p, 'red', 22, 59, n=7, tw=15, trim='gold')
    def body(self, a, p):
        trunk(a, 'iron', 19, 2, chest=False); a.P('flame', 23, 33, 28, 37, 26, 42, 31, 46, 36, 41, 34, 37, 39, 33, 35, 40, 31, 43, 27, 40, vol=0, ink=False, lift=0); a.l('flame', 3, 1.6, 23, 33, 28, 38, 27, 42, 31, 47, 35, 42, 34, 38, 39, 33); a.gem('ruby', 31, 35, 3)
        loin(a, p, 'red', 14.6, belt='gold', buckle='ruby'); [pauldron(a, k, 'iron', 1.22, spikes=2, spike='gold', trim='gold') for k in (-1, 1)]
    def head(self, a, p):
        with hd(a, .8, 1):
            for k, x in ((-1, 18), (1, 44)):
                with a.at(x, 11, 0, k, 1): a.S('obone', -2, 3, 5, 4, 13, 0, 17, -9, 13, -17, 12, -9, 7, -4, 0, -4, vol=3); a.P('gold', 13, -9, 17, -9, 13, -18, vol=1)
            mug(a, p, eye='flame', brow='coal'); bigbeard(a, 'coal', 50, 13, p.sway); [a.L('gold', 2.4, 28 + q * 7, 42, 31 + q * 7, 42, vol=1) for q in (0, 1)]; p.mouth and a.S(K, 28, 32, 38, 32, 37, 37, 29, 37, vol=0, ink=False)
            a.S('iron', 15.6, 19, 16, 8, 23, 2, 32, 0, 42, 3, 47, 11, 47, 19, 31, 15, vol=4); a.L('gold', 3.4, 15.6, 19, 31, 15.6, 47, 18.6, vol=1); a.P('gold', 28, 15, 32, 1, 36, 15, 32, 19, vol=2); a.gem('ruby', 32, 11, 2.4)
    def weapon(self, a, p):
        a.L('wood', 5.4, 0, 20, 0, -20, vol=1); [a.L('gold', 2.2, -3.4, y, 3.4, y + 1.6, vol=0) for y in (2, 7, 12)]
        a.P('rock', -21, -24, -18, -39, -6, -45, 11, -43, 21, -35, 20, -20, 8, -14, -12, -16, vol=6)
        pts = [-15, -34, -6, -29, -8, -21, 3, -25, 10, -37]; a.l('flame', 1, 3.6, *pts); a.l('flame', 4, 1.6, *pts); a.l('flame', 1, 3, 3, -25, 13, -21); a.l('flame', 3, 1.6, 3, -25, 13, -21); a.L('gold', 4, -6, -14.6, 6, -14.6, vol=1)
    def fx(self, a, p):
        smash(a, p, self, 'flame', 1.25); f = p.f - 5; X = X1(self)
        if 0 <= f < 4 and p.cast != 1:
            for i, x in enumerate((-15, 0, 15)): h = (16, 26, 18, 7)[f] * (1.2 if x == 0 else .8); fire.fire(a, X + x, 61, 14, h + 3, p.f / 8 + i / 3, 'flame', 3 + i)


# ================================================================== железо: кулак
def knock(a, p, u, mat, s=1, n=3):
    """оглушающий удар кулаком: вспышка у лица врага и звёзды над ним"""
    f = p.f - 5; X = X1(u)
    if f < 0 or p.cast == 1: return
    if f < 3: burst(a, X - 5, 34, (14, 22, 27)[f] * s, mat, 12, f * 15, (3.2, 2.2, 1.2)[f]); burst(a, X - 5, 34, (8, 13, 17)[f] * s, 'white', 8, f * 15 + 10, 1.6)
    if f >= 1: stars(a, X, 9, f, 'glow', n)


def gaunt(a, s, mat, trim, gem=None):
    """латный кулак: круглый, пальцы прикрыты тремя пластинами, по краю раструба светлая полоса"""
    with a.at(0, 0, 0, s):
        a.E(mat, 0, 0, 6.5, 6.1, vol=4)
        for x in (-2.9, .2, 3.2): a.S(mat, x - 1.5, .6, x + 1.5, .6, x + 1.4, 4, x, 5.2, x - 1.4, 4, vol=1)
        a.S(trim, -5.4, -1.4, -3.4, -4.4, 0, -5.4, 3.4, -4.4, 5.4, -1.4, 0, -2.4, vol=2)
        gem and a.gem(gem, 0, -3.4, 1.8)


def shell(a, k, mat, s, trim, x=17, y=31, n=3):
    """наплечник из находящих друг на друга пластин"""
    with over(a), a.at(31 + k * x, y, 0, k * s, s):
        for i in range(n)[::-1]: h = 4.4 * i; a.S(mat, -7 + i * 1.6, -2 + h, 0, -8 + h, 7, -5.6 + h, 10.6 - i, 1 + h, 9.6 - i, 5 + h, 1, 3 + h, -6 + i * 1.6, 3.6 + h, vol=3); a.l(trim, 3, 1.4, -5.4 + i * 1.6, 3 + h, 1, 2.4 + h, 9 - i, 4.2 + h)


class ZheleznyTitan(Puncher):
    id, name, tier, skill = 'zhelezny_titan', 'Железный титан', 2, 'Железный кулак'; sk = 'blow'; far = (1,); land = 5
    size = .98; tall = 7; aw = 13; fs = 1.5; glove = 'iron'; sleeve = 'iron'; cuff = 'rust'; smear = 'flame'; hand = (53, 45); off = (8, 46)
    look = 'Заковал себя в кузнечную печь: в груди за решёткой горит уголь, из-за плеча торчит труба. Кулаки отлиты вместе с рукавами.'

    def legs(self, a, p): glegs(a, p, 'iron', 'iron', plate='iron', w=12, wide=9)
    def back(self, a, p):
        a.L('iron', 6.4, 12, 34, 10.6, 10, vol=3); a.L('rust', 8, 10.6, 12, 10.5, 9, vol=1); a.l(K, 0, 2, 8, 7.6, 13, 7.6)
    def body(self, a, p):
        trunk(a, 'iron', 19, 2, chest=False); a.S('iron', 15, 32, 22, 27, 40, 27, 47, 32, 48, 41, 42, 50, 20, 50, 14, 41, vol=6)
        a.S('rust', 20.6, 47.4, 20.6, 35, 25, 31, 37, 31, 41.4, 35, 41.4, 47.4, vol=2); a.S(K, 23, 45.6, 23, 36, 26.4, 33.4, 35.6, 33.4, 39, 36, 39, 45.6, vol=0, ink=False)
        f = int(p.t * 10) + p.f
        for i, x in enumerate((25.4, 29, 33, 36.6)): h = 5 + (f + i * 2) % 3 * 1.6; a.P('flame', x - 2.6, 45.6, x + 2.6, 45.6, x + .4, 45.6 - h - 2, vol=0, ink=False, lift=0); a.P('gold', x - 1.4, 45.6, x + 1.4, 45.6, x, 45.6 - h * .6, vol=0, ink=False, lift=1)
        [a.L('iron', 1.7, x, 33.6, x, 46, vol=1) for x in (27, 31, 35)]; a.L('iron', 1.7, 23, 39.6, 39, 39.6, vol=1)
        [a.E('steel', x, y, 1.3, 1.3, vol=0, ink=False) for x in (17.6, 44.4) for y in (35, 42)]
        loin(a, p, 'leath', 15, top=48, hem=56, belt='rust', buckle='iron'); [shell(a, k, 'iron', 1.14, 'rust', n=2) for k in (-1, 1)]
    def head(self, a, p):
        with hd(a, .84, 1):
            a.S('iron', 16, 37, 15.4, 15, 19, 6, 31, 2.6, 43, 6, 46.6, 15, 46, 37, 39, 41, 31, 42, 23, 41, vol=6); a.S(K, 19.4, 19.4, 31, 17.6, 44, 19, 43.4, 26, 31, 27, 20, 26, vol=0, ink=False)
            for x in (26, 38): p.blink or p.hurt or (a.S('flame', x - 3.4, 22, x + 3, 20.8, x + 3, 24, x - 2.6, 24.6, vol=0, ink=False, lift=1), a.tone('white', 4, x, 22))
            a.L('rust', 3, 16, 17.4, 31, 15, 46, 17, vol=1); a.L('rust', 3, 31.6, 3, 31.6, 16, vol=1); [a.l(K, 0, 1.6, x, 30, x, 37) for x in (24, 28, 32, 36, 40)]
    def fist(self, a, p): gaunt(a, self.fs, 'iron', 'rust')
    def offhand(self, a, p): gaunt(a, self.fs, 'iron', 'rust')
    def fx(self, a, p): knock(a, p, self, 'flame')


class StalnoyTitan(Puncher):
    id, name, tier, skill = 'stalnoy_titan', 'Стальной титан', 3, 'Стальной кулак'; sk = 'blow'; far = (1,); land = 5
    size = 1; tall = 8; aw = 13.6; fs = 1.6; glove = 'steel'; sleeve = 'steel'; cuff = 'gold'; smear = 'ice'; hand = (54, 45); off = (7, 46)
    look = 'Старые железки переплавил в латы по росту: ни щели, ни заплаты. Синий гребень видно раньше, чем его самого.'

    def legs(self, a, p): glegs(a, p, 'steel', 'steel', plate='steel', w=12.6, wide=9.2)
    def back(self, a, p): tatter(a, p, 'blue', 23, 60, n=6, tw=17, trim='gold')
    def body(self, a, p):
        trunk(a, 'steel', 19.6, 2, chest=False)
        for i in range(3): y = 49 - i * 3.4; a.S('steel', 18 - i * .6, y - 3, 31, y - 1.4, 44 + i * .6, y - 3, 43 + i * .6, y + 2, 31, y + 3.6, 19 - i * .6, y + 2, vol=2)      # пластины на животе
        a.S('steel', 14, 32, 21, 26.6, 41, 26.6, 48, 32, 47.6, 39, 41, 43.6, 31, 45, 21, 43.6, 14.4, 39, vol=6); a.l('steel', 0, 1.5, 31, 27, 31, 44.6); a.l('white', 4, 1.7, 19, 32, 25, 30); a.L('gold', 2, 15, 39.4, 21, 43.6, 31, 45, 41, 43.6, 47, 39.4, vol=1)
        a.S('blue', 26, 31, 31, 29.4, 36, 31, 36, 37, 31, 41.6, 26, 37, vol=2); a.l('gold', 3, 1.6, 31, 31, 31, 39.6); a.l('gold', 3, 1.6, 28, 34, 34, 34)
        s = p.sway; a.S('blue', 24, 51, 38, 51, 39 + s, 59, 31 + s, 62, 23 + s, 59, vol=3); a.l('gold', 3, 1.4, 23.4 + s, 59, 31 + s, 61.6, 38.6 + s, 59)
        for k in (-1, 1): a.S('steel', 31 + k * 6, 51, 31 + k * 15, 50, 31 + k * 16, 57, 31 + k * 8, 58.6, vol=2)
        a.L('gold', 3.6, 17, 50, 31, 51.6, 45, 50, vol=1); a.gem('blue', 31, 51.4, 2.6); [shell(a, k, 'steel', 1.3, 'gold', n=3, y=30) for k in (-1, 1)]
    def head(self, a, p):
        with hd(a, .86, 1):
            s = p.sway; a.S('blue', 27, 8, 21, -2, 25, -10, 33, -13, 43 + s, -10, 51 + s, -2, 52 + s * 1.4, 9, 46 + s, 3, 40, 1, 36, 8, vol=4); [a.l('blue', 1, 1.3, 32, 4, x + s, y) for x, y in ((29, -8), (37, -9), (45, -4))]      # гребень одной волной
            a.S('steel', 16, 34, 15, 15, 20, 5.6, 31, 2, 42, 5.6, 47, 15, 46.4, 34, 38, 42, 31, 45, 24, 42, vol=6); a.S(K, 19, 21, 31, 24, 44.4, 20.4, 43.6, 26, 34, 29, 31, 31, 28.4, 29, 19.8, 26.4, vol=0, ink=False)
            for x in (25, 38.4): p.blink or p.hurt or (a.S('ice', x - 3, 23.6, x + 3, 24.6, x + 2.6, 26.4, x - 2.6, 26, vol=0, ink=False, lift=1), a.tone('white', 4, x, 24.6))
            a.L('gold', 2.4, 17, 18.6, 31, 21.6, 46, 17.8, vol=1); a.l('steel', 4, 1.6, 31.4, 4, 31.4, 19); a.l('steel', 0, 1.4, 31.2, 32, 31.2, 43); [a.l(K, 0, 1.3, 31 + k * x, 34, 31 + k * x, 38) for k in (-1, 1) for x in (5, 9)]
    def fist(self, a, p): gaunt(a, self.fs, 'steel', 'gold')
    def offhand(self, a, p): gaunt(a, self.fs, 'steel', 'gold')
    def fx(self, a, p):
        knock(a, p, self, 'ice', 1.15); f = p.f - 5
        if 0 <= f < 4 and p.cast != 1: X = X1(self); [a.l('white', 4, 1.6, X + 8 + f * 5, y, X + 24 + f * 6, y) for y in (26, 34, 42)]


class Nesokrushimy(Puncher):
    id, name, tier, skill = 'nesokrushimy', 'Несокрушимый', 4, 'Железная кожа'
    size = 1.04; tall = 10; aw = 15.4; fs = 1.75; glove = 'iron'; sleeve = 'iron'; cuff = 'gold'; smear = 'gold'; hand = (56, 45); off = (5, 46); sh = (47, 33); so = (14, 33); cast = dict(hand=(47, 40), off=(15, 40), lean=0, bob=2, wa=0)
    look = 'Крепость, которая научилась ходить: на плечах башни с огнями в бойницах, в груди опущенная решётка ворот. Его не сдвинуть.'

    def legs(self, a, p): glegs(a, p, 'iron', 'iron', plate='steel', w=14.6, wide=10)
    def back(self, a, p): tatter(a, p, 'wine', 26, 60, n=8, tw=20, trim='gold')
    def body(self, a, p):
        a.S('iron', 8, 34, 13, 27, 24, 24, 38, 24, 49, 27, 54, 34, 51, 44, 43, 52, 31, 54, 19, 52, 11, 44, vol=7)
        for k in (-1, 1): a.S('iron', 31 + k * 9, 29, 31 + k * 18, 29, 31 + k * 20, 38, 31 + k * 14, 47, 31 + k * 10, 47, vol=3); [a.E('gold', 31 + k * x, y, 1.4, 1.4, vol=0, ink=False, lift=1) for x, y in ((12, 32.6), (17, 33.6), (13, 43))]
        a.S('gold', 19.6, 49, 19.6, 33, 24, 27.6, 31, 25.6, 38, 27.6, 42.4, 33, 42.4, 49, vol=3); a.S(K, 22.6, 49, 22.6, 34, 26, 30, 31, 28.6, 36, 30, 39.4, 34, 39.4, 49, vol=0, ink=False)      # ворота: арка, тьма и решётка с остриями
        [a.P('steel', x - 1.1, 29.6 + abs(x - 31) * .3, x + 1.1, 29.6 + abs(x - 31) * .3, x + 1.1, 45, x, 48.4, x - 1.1, 45, vol=0, ink=False) for x in (24.8, 28.9, 33.1, 37.2)]; [a.l('steel', 1, 1.8, 23, y, 39, y) for y in (35, 41)]
        s = p.sway; a.P('wine', 17, 50, 45, 50, 47 + s, 58, 39 + s, 60, 31 + s, 58, 23 + s, 60, 15 + s, 58, vol=3); a.L('gold', 4.6, 15.6, 50, 31, 51.6, 46.4, 50, vol=2); a.E('gold', 31, 51, 5.4, 4.6, vol=3); a.gem('ruby', 31, 51, 2.8)
        for k in (-1, 1):                                                     # башни на плечах: зубцы, карниз, бойница с огнём
            with a.at(31 + k * 20.4, 34, k * 5, k * .86, .86):
                a.P('steel', -8, 5, -7, -13, 9, -13, 10, 5, vol=5); [a.l('steel', 1, 1.2, *q) for q in ((-6, -5, -1, -5), (4, -5, 8, -5), (-6, 0, 8, 0), (-3, -5, -3, 0), (5, 0, 5, 4))]
                [a.R('steel', x, -19, 4.4, 6, vol=1) for x in (-9, -1.6, 5.8)]; a.L('gold', 2.6, -9, -12.6, 10.4, -12.6, vol=1); a.L('gold', 3, -9, 5.4, 11, 5.4, vol=1); a.S(K, -.8, -1.6, -.8, -7.6, 1.2, -10, 3.2, -7.6, 3.2, -1.6, vol=0, ink=False); a.S('flame', .2, -2, .2, -6, 1.2, -8, 2.4, -6, 2.4, -2, vol=0, ink=False, lift=1)
    def head(self, a, p):
        with hd(a, .84, 0):
            a.S('iron', 15.6, 35, 14.6, 14, 47.4, 14, 46.6, 35, 39, 43, 31, 45.6, 23, 43, vol=6); a.S(K, 18.6, 21, 31, 23.6, 45, 20.6, 44, 26.6, 34, 28.6, 33.6, 40, 28.8, 40, 28.4, 28.6, 19.6, 27, vol=0, ink=False)
            for x in (24.8, 38.6): p.blink or p.hurt or (a.S('ruby', x - 3.2, 22.8, x + 3.2, 23.6, x + 2.8, 26.2, x - 2.6, 25.8, vol=0, ink=False, lift=1), a.tone('white', 4, x, 24))
            a.l('iron', 4, 1.4, 18.4, 30, 20.6, 38); [a.E('gold', 31 + k * x, y, 1.3, 1.3, vol=0, ink=False, lift=1) for k in (-1, 1) for x, y in ((10, 33), (8, 38))]
            a.P('gold', 12.4, 19, 12, 2, 18.4, 2, 18.4, 7.6, 23.4, 7.6, 23.4, 0, 28.4, 0, 28.4, 6.4, 34, 6.4, 34, 0, 39, 0, 39, 7.6, 44, 7.6, 44, 2, 50.4, 2, 50, 19, 31, 21, vol=4); a.L('gold', 2.6, 12.4, 18, 31, 20, 50, 18, vol=1); a.gem('ruby', 31.2, 13, 3.2); [a.gem('ruby', x, 13.4, 1.8) for x in (20, 42.6)]
    def fist(self, a, p): gaunt(a, self.fs, 'iron', 'gold', 'ruby')
    def offhand(self, a, p): gaunt(a, self.fs, 'iron', 'gold', 'ruby')
    def fx(self, a, p):                                                       # стрелы и мечи ломаются о него
        h = min(1, p.f / 3) if p.f < 7 else 1 - (p.f - 6) * .3; ring(a, 31, 30, 38 * h, 40 * h, 'gold', 3, 2.2); ring(a, 31, 30, 35 * h, 37 * h, 'white', 3, 1.1)
        for i, (x, y, q) in enumerate(((-6, 20, 100), (-7, 42, 84), (69, 18, -104), (70, 40, -86))):
            t = p.f - 2 - i % 2; k = 1 if x > 30 else -1
            if t < 0 or t > 5: continue
            if t < 2: r = (1 - t) * 16; [a.L('wood', 1.7, x + k * (r + 2), y, x + k * (r + 15), y - 2, vol=0), a.P('steel', x + k * (r - 3), y, x + k * (r + 3), y - 3, x + k * (r + 3), y + 3, vol=0)]
            else:
                burst(a, x, y, 8, 'glow', 8, t * 20) if t == 2 else None
                with a.at(x + k * t * 3, y + (t - 2) ** 2 * 4, q + t * 50): a.L('wood', 1.7, -5, 0, 4, 0, vol=0); a.P('red', 4, -2, 8, 0, 4, 2, vol=0)


# ================================================================== туша
class Belly(Puncher):
    skin = 'pink'; sleeve = 'pink'; glove = 'pink'; belly = 5; fat = 18; folk = False
    def legs(self, a, p): glegs(a, p, self.skin, w=11, wide=9)


def slam(a, p, s, mat):
    q = p.f - 4
    if q >= 0: quake(a, q, s, mat); [a.S('linen', 31 + k * (24 + q * 6 + i * 5) * s - 4, 62, 31 + k * (24 + q * 6 + i * 5) * s, 55 - i % 2 * 4 + q, 31 + k * (24 + q * 6 + i * 5) * s + 4, 62, vol=1, ink=False) for k in (-1, 1) for i in range(3) if q < 4]


class OgromnyVelikan(Belly):
    id, name, tier, skill = 'ogromny_velikan', 'Огромный великан', 1, 'Прыжок пузом'
    size = .93; belly = 5
    look = 'Съел запасы трёх деревень и не заметил. Штаны держатся на одной лямке, пузо живёт своей жизнью.'

    def tweak(self, k): leap(k['f'], k)
    def body(self, a, p):
        trunk(a, 'pink', 17, 6); a.S('brown', 15, 47, 24, 50, 38, 50, 47, 46, 47, 54, 37, 57, 25, 57, 15, 54, vol=2); a.l('leath', 1, 3.4, 20, 29, 22, 40, 24, 50); a.l('leath', 4, 1.2, 19, 30, 21, 40, 23, 50); a.E('dgold', 24, 50, 2, 2, vol=1)
        a.E('pink', 33, 45.4, 1.7, 1.6, vol=0, ink=False, lift=-2); a.l('pink', 4, 2, 23, 40, 28, 38.6); a.R('red', 36, 49.6, 7, 6, vol=1); a.l('linen', 3, 1, 36.6, 52.6, 42, 52.6)
    def head(self, a, p):
        with hd(a, .82, 1):
            mug(a, p, 'pink', 'hair', mad=False, teeth=1); a.S('pink', 22, 35, 32, 38, 43, 35, 41, 41, 32, 43.4, 23, 41, vol=2); a.l('hair', 2, 1.8, 31, 7, 28, 1, 25, 2); a.l('hair', 2, 1.8, 33, 7, 35, 0, 38, 2); a.l('hair', 2, 1.8, 32, 7, 32, -1)
            [a.E('red', x, 29, 2.6, 1.8, vol=0, ink=False, lift=1) for x in (23.4, 42)]
    def fx(self, a, p): slam(a, p, 1.05, 'glow')


class ShipastyGromila(Belly):
    id, name, tier, skill = 'shipasty_gromila', 'Шипастый громила', 2, 'Шипы'
    size = .94; cuff = 'iron'; aw = 11.6; cast = dict(hand=(50, 34), off=(12, 34), lean=0, bob=2, wa=0)
    look = 'Кожаный доспех утыкан гвоздями с ладонь, на спине колья, как у ежа. Кто его ударит, сам пожалеет.'

    def back(self, a, p):
        for i in range(9): u, v = d(-104 + i * 26); a.P('iron', 31 + u * 14 - v * 4, 38 + v * 14 + u * 4, 31 + u * 14 + v * 4, 38 + v * 14 - u * 4, 31 + u * (26 + i % 2 * 2), 37 + v * 24, vol=2)
    def body(self, a, p):
        trunk(a, 'leath', 17.6, 6, chest=False); a.l('leath', 0, 1.4, 31, 28, 32, 50); loin(a, p, 'dfur', 15, top=49, hem=55, belt='iron')
        e = 1 + (.55 * p.k if p.pose == 'skill' else 0)
        for x, y in ((20, 35), (27, 38), (36, 38), (43, 35), (18, 43), (25, 45.6), (38, 45.6), (45, 43)): u = (x - 31.5) / 14; a.P('steel', x - 2.2, y + 2, x + 2.2, y + 2, x + u * 5 * e, y - 5 * e, vol=1)
        [pauldron(a, k, 'iron', .98, spikes=3, spike='steel') for k in (-1, 1)]
    def head(self, a, p):
        with hd(a, .8, 1):
            [a.P('steel', x - 2.6, 7, x + 2.6, 7, x + (x - 31) * .35, -6 + abs(x - 31) * .35, vol=1) for x in (20, 25.6, 31.6, 37.6, 43)]; mug(a, p, 'pink', 'coal'); a.S('leath', 16, 18, 17, 9, 24, 4, 33, 3, 42, 6, 46, 13, 46, 18, 31, 14.6, vol=3); a.L('iron', 3, 16, 18, 31, 15.2, 46, 17.6, vol=1)
    def palm(self, a): paw(a, 1.1, 'pink', 'steel')
    def fx(self, a, p): thorns(a, p, 'steel')


def thorns(a, p, mat, s=1):
    """чужой меч бьёт по нему, шипы отвечают: искры летят назад, в того, кто ударил"""
    t = p.f
    if 1 <= t <= 7:
        x = (92, 80, 66, 60, 68, 80, 94)[t - 1]
        with a.at(x, 34 - (t - 3) * 2, (-50, -64, -84, -96, -60, -20, 20)[t - 1]): a.L('leath', 3, 0, 7, 0, 1, vol=1); a.L('gold', 2.4, -5, 0, 5, 0, vol=1); a.P('steel', -2.4, -1, 2.4, -1, 2.4, -17, 0, -21, -2.4, -17, vol=1)
    if 4 <= t <= 7:
        g = t - 4; burst(a, 57, 34, (11, 16, 19, 21)[g] * s, 'ruby', 10, g * 12, (3, 2.4, 1.6, 1)[g])
        for i in range(5):
            with a.at(56 + (g + 1) * 9 * s, 34 + (i - 2) * (3 + g * 3), 90 + (i - 2) * 14): a.P(mat, -2.2, 5, 2.2, 5, 0, -8, vol=1)


class GrudaMyshts(Puncher):
    tall = 6
    id, name, tier, skill = 'gruda_myshts', 'Груда мышц', 3, 'Тяжёлый прыжок'
    top = 34; size = .95; aw = 13.6; fs = 1.35; cuff = 'red'; smear = 'glow'; hand = (53, 44); off = (8, 45); sh = (46, 32); so = (15, 32); fat = 17
    look = 'Весь жир ушёл в плечи. Борцовский пояс чемпиона, хвост на макушке, шея шире головы.'

    def tweak(self, k): leap(k['f'], k, self.top)
    def legs(self, a, p): glegs(a, p, 'clay', 'red', w=12, wide=8.8)
    def body(self, a, p):
        a.S('clay', 10, 34, 13, 26, 23, 22, 39, 22, 49, 26, 52, 34, 45, 43, 41, 51, 31, 53, 21, 51, 17, 43, vol=5)
        for k in (-1, 1): a.S('clay', 31 + k * 1, 30, 31 + k * 13, 28, 31 + k * 15, 35, 31 + k * 8, 39.6, 31 + k * 1, 38, vol=3, ink=False); a.l('clay', 0, 1.6, 31 + k * 1, 38.6, 31 + k * 8, 40, 31 + k * 14.6, 36); [a.l('clay', 1, 1.4, 31 + k * 1.6, y, 31 + k * 6.6, y - .6) for y in (43, 46.4)]
        a.l('clay', 0, 1.4, 31, 30, 31, 47); a.l('red', 2, 1.3, 15, 31, 19, 29, 20, 26); a.l('red', 2, 1.3, 47, 31, 43, 29, 42, 26)
        a.S('red', 18, 48, 44, 48, 43, 55, 36, 56, 31, 59, 26, 56, 19, 55, vol=2); a.L('leath', 4.6, 17.6, 48, 44.4, 48, vol=1); a.E('gold', 31, 48.6, 7, 5, vol=3); a.star(31, 48, 'red', 2); [a.E('gold', x, 48, 2.6, 2.6, vol=1) for x in (21, 41)]
    def head(self, a, p):
        with hd(a, .76, -1):
            mug(a, p, 'clay', 'coal', teeth=2); a.S('coal', 25, 9, 27, 3, 26, -3, 31, -9, 38 + p.sway * 2, -6, 36, -2, 36, 3, 39, 9, 32, 7, vol=3); a.L('gold', 2.8, 27, 3, 36, 3, vol=1); a.S('coal', 25, 37, 32, 35.6, 39, 37, 35, 42, 32, 45, 29, 42, vol=2); a.L('red', 3.4, 18, 14.6, 31, 12, 45, 14, vol=1)
    def fx(self, a, p):
        slam(a, p, 1.2, 'flame')
        if p.f >= 6: [a.l('ice', 3, 1.6, 31 + k * (44 + i * 8), 58, 31 + k * (44 + i * 8), 50 - i * 2) for k in (-1, 1) for i in (0, 1)]


class Goliaf(Mauler):
    tall = 7
    id, name, tier, skill = 'goliaf', 'Голиаф', 4, 'Колючая шкура'
    top = 25; size = .97; aw = 13; fs = 1.15; cuff = 'bronze'; skin = 'clay'; wlen = 29; swidth = 18; smear = 'bronze'; fat = 17; cast = dict(hand=(46, 38), wa=20, lean=0, bob=2)
    look = 'Бронза с головы до ног, гребень до небес, молот тяжелее наковальни, весь в шипах. Шкура вся в шипах. Лоб почему-то открыт.'

    def legs(self, a, p): glegs(a, p, 'clay', 'bronze', plate='bronze', w=12)
    def back(self, a, p):
        tatter(a, p, 'wine', 22, 59, n=7, tw=16, trim='gold')
        for i in range(9): u, v = d(-116 + i * 29); a.P('steel', 31 + u * 14 - v * 4.4, 37 + v * 14 + u * 4.4, 31 + u * 14 + v * 4.4, 37 + v * 14 - u * 4.4, 31 + u * 29.5, 36 + v * 27, vol=2)
    def body(self, a, p):
        trunk(a, 'bronze', 19, 3, chest=False)
        for y in range(4):                                                    # чешуя панциря
            for x in range(7 - y % 2): q = 18.4 + x * 4.2 + y % 2 * 2.1; a.l('bronze', 1, 1.2, q - 1.8, 33 + y * 4, q, 35 + y * 4, q + 1.8, 33 + y * 4)
        e = 1 + (.6 * p.k if p.pose == 'skill' else 0)
        for x, y in ((22, 36), (40, 36), (19, 44), (43, 44), (27, 45), (35, 45)): u = (x - 31) / 12; a.P('steel', x - 2.8, y + 2.4, x + 2.8, y + 2.4, x + u * 6 * e, y - 6.4 * e, vol=1)
        s = p.sway; a.P('leath', 17, 48, 45, 48, 46 + s, 57, 31 + s, 58.6, 16 + s, 57, vol=2); [a.l('bronze', 3, 2, x, 49.6, x + (x - 31) * .08 + s, 57) for x in (19, 25, 31, 37, 43)]; a.L('gold', 3.6, 17, 48, 45, 48, vol=1); a.gem('ruby', 31, 48, 2.6)
        [pauldron(a, k, 'bronze', 1.12, spikes=4, spike='steel', trim='gold', long=1) for k in (-1, 1)]
    def head(self, a, p):
        with hd(a, .8, 1):
            for i in range(9): q = -84 + i * 18; u, v = d(q); a.S('red', 32 + u * 12 - v * 3, 13 + v * 10 + u * 3, 32 + u * 25, 12 + v * 21, 32 + u * 12 + v * 3, 13 + v * 10 - u * 3, vol=2)
            mug(a, p, 'clay', 'coal'); bigbeard(a, 'coal', 47, 11, p.sway); [a.l('coal', 4, 1.2, x, 36, x + 1, 43) for x in (25, 31, 37)]; p.mouth and a.S(K, 28, 32, 38, 32, 37, 37, 29, 37, vol=0, ink=False)
            a.S('bronze', 16, 21, 16, 9, 22, 2, 32, 0, 42, 3, 47, 10, 47, 21, 43.6, 20, 42, 10, 32, 6.4, 22, 11, 20.4, 21, vol=3); [a.P('bronze', x, 19, x + 5, 19, x + 4.4 - k * 1.6, 34, x + 1, 33, vol=2) for k, x in ((0, 16), (1, 42))]      # лоб открыт: сюда и попал камень
    def weapon(self, a, p):
        a.L('wood', 5.4, 0, 20, 0, -20, vol=1); [a.L('gold', 2.2, -3.4, y, 3.4, y + 1.6, vol=0) for y in (2, 7, 12)]
        for k in (-1, 1): [a.P('steel', k * 19, y - 3.4, k * 19, y + 3.4, k * 26, y, vol=2) for y in (-38, -30, -22)]
        a.P('bronze', -20, -42, 20, -42, 18, -30, 20, -18, -20, -18, -18, -30, vol=5); [a.P('gold', k * 14, -43.4, k * 20.6, -43.4, k * 19, -30, k * 20.6, -16.6, k * 14, -16.6, k * 13, -30, vol=2) for k in (-1, 1)]
        a.gem('ruby', 0, -30, 4.4); a.l('bronze', 1, 1.4, -9, -36, -9, -24); a.l('bronze', 1, 1.4, 9, -36, 9, -24); a.L('gold', 4, -6, -16, 6, -16, vol=1)
    def spiked(self, a, k):
        for q in (28, 76, 124): u, v = d(q); u *= k; a.P('steel', u * 5 - v * 2.8, v * 5 + u * 2.8, u * 5 + v * 2.8, v * 5 - u * 2.8, u * 10.4, v * 11.6, vol=1)
        self.palm(a)
    def fist(self, a, p): self.spiked(a, 1)
    def offhand(self, a, p): self.spiked(a, -1)
    def fx(self, a, p): thorns(a, p, 'steel', 1.2)


# ================================================================== задиры
def taunt(a, p, s, mat='red', n=2):
    """рёв и дразнилка: волны и злые значки разлетаются во все стороны"""
    for i in range(3):
        r = (p.f * 8 - i * 13) * s
        if 4 < r < 74 * s: ring(a, 31, 34, r, r * .8, mat, 3, 2 - i * .4)
    if 2 <= p.f <= 8:
        for i in range(n * 2):
            q = i / (n * 2) * 6.28 + .5; r = (22 + p.f * 3.4) * s
            with a.at(31 + r * math.cos(q), 26 + r * .7 * math.sin(q), 0, .9): [a.L(mat, 2.4, u * 1.6, v * 1.6, u * 6, v * 6, vol=0) for u, v in (d(45), d(135), d(225), d(315))]


class Zadira(Belly):
    id, name, tier, skill = 'zadira', 'Задира', 2, 'Провокация'
    size = .94; belly = 4; aw = 11.6; cuff = 'leath'; cast = dict(hand=(50, 24), off=(12, 24), lean=0, bob=-1, wa=0)
    look = 'Рыжий гребень, серьга, рисунки на пузе. Бьёт себя в живот и корчит рожи, пока все не бросятся на него.'

    def body(self, a, p):
        trunk(a, 'pink', 17.4, 5, chest=False); a.l('blue', 2, 1.8, 20, 34, 24, 37, 22, 41, 26, 43); a.l('blue', 2, 1.8, 42, 34, 38, 37, 41, 41, 37, 43); a.E('blue', 31.6, 44, 5, 5, vol=0, ink=False); a.E('pink', 31.6, 44, 3.4, 3.4, vol=0, ink=False); a.E(K, 31.6, 44, 1.2, 1.2, vol=0, ink=False)
        a.S('leath', 13, 31, 20, 27, 22, 34, 20, 46, 14, 45, vol=2); a.S('leath', 49, 31, 42, 27, 40, 34, 43, 46, 48, 45, vol=2); loin(a, p, 'green', 15, top=49, hem=55, belt='leath', buckle='dgold')
    def head(self, a, p):
        with hd(a, .82, 1):
            for i in range(7): x = 20 + i * 3.8; a.P('ginger', x - 3, 10 - 3 * math.sin(i / 6 * 3.14), x + 3, 9 - 3 * math.sin(i / 6 * 3.14), x + (i - 3) * 1.2 + p.sway, -3 - 7 * math.sin((i + .6) / 7 * 3.14), vol=2)
            q = 1 if p.pose == 'skill' and 2 <= p.f <= 7 else 0; mug(a, p, 'pink', 'ginger', mad=False, teeth=0); a.E('gold', 17, 28.6, 2.2, 2.6, vol=1); a.E('pink', 17, 28, .9, 1, vol=0, ink=False)
            a.S(K, 26, 31.6, 33, 33, 41.6, 30.6, 40, 35 + 2 * q, 33, 37 + 2 * q, 28, 35 + 2 * q, vol=0, ink=False); a.l('white', 4, 1.8, 28.6, 33, 33, 34, 39, 32.4); q and a.S('red', 31, 35, 37, 35, 38, 42, 34.6, 45, 31, 42, vol=2)
    def fx(self, a, p): taunt(a, p, 1)


class Buyan(Belly):
    id, name, tier, skill = 'buyan', 'Буян', 3, 'Злой прыжок'
    size = .95; belly = 5; aw = 12.4; skin = 'wrath'; sleeve = 'pink'; glove = 'pink'; cuff = 'iron'; fs = 1.2; smear = 'red'
    look = 'Красный от злости, на руках обрывки цепей, вместо пояса пивная бочка. Стоит его задеть, и он уже в воздухе.'

    def tweak(self, k): f = k['f']; f >= 1 and leap(f, k, 32)
    def legs(self, a, p): glegs(a, p, 'pink', 'leath', w=11, wide=9)
    def body(self, a, p):
        trunk(a, 'pink', 18, 5); a.P('wood', 15, 43, 48, 43, 47, 56, 16, 56, vol=4); [a.l('wood', 1, 1.2, x, 44, x, 55) for x in (21, 26.5, 32, 37.5, 43)]; a.L('iron', 2.6, 14.4, 45.6, 48.6, 45.6, vol=1); a.L('iron', 2.6, 15.4, 53.6, 47.6, 53.6, vol=1); a.E('dgold', 32, 49.6, 2.4, 2.4, vol=1)
        a.l('leath', 1, 3.4, 19, 30, 21, 43); a.l('leath', 1, 3.4, 44, 30, 42, 43); [a.l('red', 2, 1.4, *q) for q in ((26, 33, 29, 37), (28, 32, 31, 36))]
    def head(self, a, p):
        with hd(a, .82, 1):
            a.S('ginger', 14, 27, 12, 12, 18, 9, 18, 1, 25, 4, 29, -4, 34, 3, 40, -3, 42, 5, 49, 5, 48, 14, 51, 20, 47, 28, 40, 12, 22, 12, vol=3); mug(a, p, 'wrath', 'ginger', teeth=3); a.S('ginger', 18, 27, 23, 33, 26, 38, 33, 37, 40, 38, 45, 27, 47, 37, 40, 42, 36, 47, 32, 43, 27, 47, 23, 41, 16, 37, vol=3)
            for k in (-1, 1): t = (p.t * 2 + .5 * (k > 0)) % 1; p.pose in ('idle', 'walk') or a.E('white', 31 + k * (17 + 6 * t), 20 - 8 * t, 3 * (1 - t) + 1, 2.4 * (1 - t) + 1, vol=0, ink=False)
    def fist(self, a, p): self.palm(a); [a.E('iron', 1 + i * .8 * p.sway, 7 + i * 3.4, 1.8, 2, vol=1) for i in range(2)]
    def offhand(self, a, p): self.fist(a, p)
    def fx(self, a, p):
        if p.f <= 3: taunt(a, NSf(p, p.f + 2), .9)
        slam(a, p, 1.1, 'red')


def NSf(p, f):
    q = type(p)(**p.__dict__); q.f = f; return q


class VozhakVelikanov(Belly):
    tall = 6
    id, name, tier, skill = 'vozhak_velikanov', 'Вожак великанов', 4, 'Большой злой прыжок'
    size = .97; belly = 4; aw = 13; skin = 'clay'; sleeve = 'clay'; glove = 'clay'; cuff = 'gold'; fs = 1.35; smear = 'gold'; hand = (53, 45); off = (8, 46)
    look = 'Череп мамонта с бивнями вместо короны, плащ из белого медведя, золотой пояс. За ним идут все великаны Севера.'

    def tweak(self, k): f = k['f']; f >= 1 and leap(f, k, 33)
    def legs(self, a, p): glegs(a, p, 'clay', 'fur', w=12, wide=9)
    def back(self, a, p): tatter(a, p, 'fur', 23, 59, n=8, tw=17)
    def body(self, a, p):
        trunk(a, 'clay', 19, 4, navel=True); [a.l('red', 2, 2, *q) for q in ((24, 41, 27, 44, 25, 47), (39, 41, 36, 44, 38, 47))]; loin(a, p, 'red', 16, top=48, hem=56, belt='gold'); a.E('gold', 31.4, 49, 6.4, 5, vol=3); a.gem('amber', 31.4, 49, 2.4)
        for k in (-1, 1): a.S('fur', 31 + k * 6, 30, 31 + k * 10, 23, 31 + k * 21, 22, 31 + k * 26, 31, 31 + k * 22, 39, 31 + k * 12, 38, vol=4); [a.l('fur', 1, 1.2, 31 + k * x, 30, 31 + k * (x + 1), 34) for x in (12, 17, 21)]
        [a.P('white', x - 1.8, 34 + abs(x - 31) * -.12, x + 1.8, 34 + abs(x - 31) * -.12, x, 41 + abs(x - 31) * -.12, vol=1) for x in (22, 26.6, 31, 35.4, 40)]; a.l('leath', 1, 1.8, 19, 32, 31, 35, 43, 32)
    def head(self, a, p):
        with hd(a, .8, 2):
            mug(a, p, 'clay', 'silver', mad=True); bigbeard(a, 'silver', 46, 11, p.sway); p.mouth and a.S(K, 28, 32, 38, 32, 37, 37, 29, 37, vol=0, ink=False)
            for k in (-1, 1):
                with a.at(31.4 + k * 14, 16, 0, k, 1): a.S('white', -3, -1, 3, -3, 10, 3, 14, 13, 13, 22, 9, 26, 10, 19, 8, 11, 3, 6, vol=3); a.L('gold', 2.6, 6, 1, 3.4, 6, vol=1)
            a.S('bone', 15, 17, 15, 3, 21, -8, 31.4, -12, 42, -8, 48, 3, 48, 17, 40, 13.4, 31.4, 17.4, 23, 13.4, vol=5); [a.S(K, 31.4 + k * 5, 6, 31.4 + k * 8, 1, 31.4 + k * 13, 2, 31.4 + k * 12, 8, 31.4 + k * 8, 10, vol=0, ink=False) for k in (-1, 1)]; a.S(K, 29, 10, 31.4, 7, 34, 10, 31.4, 13.6, vol=0, ink=False); a.gem('amber', 31.4, -4, 3)
    def fx(self, a, p):
        if p.f <= 3: taunt(a, NSf(p, p.f + 2), 1.15, 'gold', 3)
        slam(a, p, 1.16, 'gold')


# ================================================================== камни
class Stoner(Giant):
    """камень лежит на ладони у плеча, а бросает его боец двумя руками и навесом, как мяч в корзину"""
    kind = 'throw'; skin = 'ash'; sleeve = 'ash'; glove = 'ash'; hand = (51, 40); wa = 0; r = 7; alen = 14; muzzle = 1; smear = 'rock'; lob = True
    def ball(self, a, x, y, q=0): rock(a, x, y, self.r, 'sand', q)
    def weapon(self, a, p): self.ball(a, (p.off[0] - p.hand[0]) / 2 * p.two, -self.r - 1.6 + 2 * p.two)
    def arrow(self, a, y0, y1=None): self.ball(a, 0, y0 + self.r, 20)


class VelikanMetatel(Stoner):
    id, name, tier, skill = 'velikan_metatel', 'Великан-метатель', 1, ''
    size = .93
    look = 'Серокожий горец с мешком камней за спиной. Самый точный в деревне: попадает в корову с трёх шагов.'

    def back(self, a, p): a.S('leath', 3, 34, 8, 22, 18, 20, 24, 30, 20, 46, 8, 46, vol=3); [rock(a, x, y, r, 'sand') for x, y, r in ((9, 21, 5), (17, 18, 5.4), (4, 27, 3.6))]
    def body(self, a, p):
        trunk(a, 'ash', 17.6, 1); a.l('leath', 1, 3.6, 18, 29, 42, 46); a.l('leath', 4, 1.2, 18, 28, 42, 45); loin(a, p, 'leath', 13, belt='dfur'); a.S('dfur', 36, 48, 45, 48, 44, 56, 37, 56, vol=2); rock(a, 40, 48, 3.4, 'sand')
    def head(self, a, p):
        with hd(a, .8, 1): mug(a, p, 'ash', 'coal', mad=False); a.S('coal', 17, 17, 18, 8, 25, 3, 36, 3, 44, 8, 46, 16, 36, 12, 26, 12, vol=3); a.L('red', 3.4, 17, 16.6, 31, 13.6, 45.6, 15.8, vol=1); a.S('red', 17, 16, 12, 18, 9 + p.sway, 25, 13, 23, 15 + p.sway, 27, 18, 19, vol=1)


class Bowler(Giant):
    """катит камень по земле"""
    kind = 'throw'; roll = True; skin = 'ash'; sleeve = 'ash'; glove = 'ash'; hand = (51, 48); wa = 0; r = 8.6; alen = 17; muzzle = -8; smear = 'rock'
    cast = dict(hand=(52, 47))
    sk = 'shot'; far = (2,)
    def ball(self, a, x, y, q=0): rock(a, x, y, self.r, 'sand', q)
    def weapon(self, a, p): self.ball(a, 0, self.r - 1, 60 * p.stride)      # рука лежит на камне
    def arrow(self, a, y0, y1=None): self.ball(a, 0, y0 + self.r, -40 - y0 * 4)
    def fx(self, a, p):
        f = p.f - 5; X = X1(self)
        if p.cast != 2 and 4 <= p.f <= 6: [a.E('linen', 44 - i * 7, 60 - i % 2 * 2, 3.4 - i * .5, 2.6 - i * .4, vol=0, ink=False) for i in range(4)]
        if p.cast != 1 and 0 <= f < 2: x = 56 + (X - 66) * f * .7; self.ball(a, x if not p.cast else X - 30, 60 - self.r, f * 130)
        if p.cast != 1 and f >= 2:
            g = f - 2; burst(a, X - 6, 48, (13, 19, 22)[g] * self.r / 8.6, 'glow', 9, g * 14, (3, 2, 1.1)[g]); [a.E('linen', X + (i - 3) * (5 + g * 2), 60 - i % 2 * 3, 3.6 - g * .9, 2.8 - g * .7, vol=0, ink=False) for i in range(7)]
            self.hitfx(a, p, X, g)
    def hitfx(self, a, p, X, g): pass


class Bouler(Bowler):
    id, name, tier, skill = 'bouler', 'Боулер', 2, 'Катящийся камень'
    size = .94; cuff = 'red'
    look = 'Полосатая безрукавка, на камне три дырки под пальцы. Любимая игра: кегли. Кегли — это вы.'

    def legs(self, a, p): glegs(a, p, 'brown', 'leath', w=11)
    def body(self, a, p):
        trunk(a, 'ash', 17.6, 2); a.S('red', 14, 32, 20, 26, 26, 27, 26, 44, 24, 50, 15, 47, vol=3); a.S('red', 48, 32, 42, 26, 36, 27, 37, 44, 39, 50, 47, 47, vol=3)
        [a.l('linen', 3, 2, 31 + k * x, 29, 31 + k * (x + 1), 47) for k in (-1, 1) for x in (8, 13)]; a.L('leath', 4.4, 17, 48.6, 45, 48.6, vol=1); a.E('dgold', 31, 48.8, 3.2, 3, vol=2)
    def head(self, a, p):
        with hd(a, .8, 1):
            mug(a, p, 'ash', 'hair', mad=False, teeth=1); a.S('hair', 27, 30.6, 33, 31, 40, 30, 45, 33, 40, 33.6, 34, 32.4, 28, 34, 22, 33, vol=1); a.S('red', 17, 15, 18, 6, 26, 1.4, 36, 1.4, 44, 6, 45.6, 15, 31, 12, vol=4); a.S('red', 36, 13, 46, 12.6, 53, 16, 46, 17.6, 36, 16.4, vol=1); a.l('linen', 3, 2, 31, 2, 32, 12); a.E('linen', 31, 1.6, 2, 1.6, vol=1)
    def ball(self, a, x, y, q=0):
        rock(a, x, y, self.r, 'sand', q)
        with a.at(x, y, q): [a.E(K, u, v, 1.4, 1.4, vol=0, ink=False) for u, v in ((-2, -3), (2, -3.4), (.4, .6))]


class Kamnekat(Bowler):
    id, name, tier, skill = 'kamnekat', 'Камнекат', 3, 'Сбить с ног'
    size = .96; r = 9.6; alen = 19; aw = 12; cuff = 'iron'; hand = (50, 46); far = (2,)
    look = 'Камень окован железом, на плечах каменные плиты. Первый на пути падает как подкошенный.'

    def legs(self, a, p): glegs(a, p, 'ash', 'iron', wrap='iron', w=11.6)
    def body(self, a, p):
        trunk(a, 'ash', 18.4, 1); a.S('dfur', 17, 31, 24, 27, 30, 34, 40, 42, 44, 47, 31, 50, 19, 47, vol=3); a.L('iron', 3, 18, 31, 42, 46, vol=1); loin(a, p, 'dfur', 14, belt='iron', buckle='steel')
        for k in (-1, 1): a.P('rock', 31 + k * 9, 33, 31 + k * 9, 25, 31 + k * 16, 21, 31 + k * 24, 26, 31 + k * 25, 34, 31 + k * 17, 37, vol=4); a.l('rock', 1, 1.4, 31 + k * 16, 22, 31 + k * 17, 30, 31 + k * 24, 33)
    def head(self, a, p):
        with hd(a, .8, 1): mug(a, p, 'ash', 'coal'); bigbeard(a, 'coal', 44, 10, p.sway); p.mouth and a.S(K, 28, 32, 38, 32, 37, 37, 29, 37, vol=0, ink=False); a.P('rock', 16, 17, 15, 8, 22, 1, 32, -1, 42, 2, 47, 9, 46, 17, 31, 13.6, vol=4); a.L('iron', 3, 16, 17.4, 31, 14.4, 46.6, 17, vol=1); a.l('rock', 1, 1.4, 24, 3, 27, 9, 25, 13)
    def ball(self, a, x, y, q=0): bandrock(a, x, y, self.r, q)
    def hitfx(self, a, p, X, g): stars(a, X, 12, g); [a.l('white', 4, 1.5, X - 14 - i * 4, 54 - i * 7, X - 6 - i * 3 + g * 4, 50 - i * 7) for i in range(3)]


class Lavina(Bowler):
    tall = 6
    id, name, tier, skill = 'lavina', 'Лавина', 4, 'Обвал'
    size = .97; r = 9.8; alen = 20; aw = 13; cuff = 'ice'; skin = 'ash'; hand = (50, 46); fs = 1.2; smear = 'white'
    look = 'Сошёл с заснеженного пика вместе с половиной склона. Борода из снега, на плечах сугробы, камни катятся сразу по трём путям.'

    def legs(self, a, p): glegs(a, p, 'rock', 'white', w=12)
    def back(self, a, p):
        a.P('rock', 4, 58, 3, 30, 12, 15, 22, 24, 31, 8, 42, 24, 52, 14, 60, 32, 58, 58, vol=5); a.P('white', 5, 27, 12, 14, 19, 22, 15, 25, 12, 22, 8, 29, vol=2); a.P('white', 45, 21, 52, 13, 58, 27, 54, 25, 51, 21, 48, 25, vol=2)
    def body(self, a, p):
        trunk(a, 'ash', 18.6, 2); a.P('rock', 18, 31, 44, 31, 45, 41, 38, 48, 24, 48, 17, 41, vol=5); a.l('rock', 1, 1.5, 24, 32, 28, 39, 24, 46); a.l('rock', 1, 1.5, 38, 32, 35, 40, 39, 46); a.gem('ice', 31.4, 38, 3.2); loin(a, p, 'fur', 15, belt='ice')
        for k in (-1, 1): a.P('rock', 31 + k * 8, 34, 31 + k * 8, 25, 31 + k * 15, 20, 31 + k * 25, 25, 31 + k * 26, 35, 31 + k * 17, 38, vol=4); a.S('white', 31 + k * 7, 28, 31 + k * 9, 22, 31 + k * 16, 18, 31 + k * 24, 22, 31 + k * 27, 30, 31 + k * 22, 27, 31 + k * 17, 31, 31 + k * 12, 27, vol=3)
    def head(self, a, p):
        with hd(a, .8, 1):
            mug(a, p, 'ash', 'white', eye='ice'); bigbeard(a, 'white', 50, 13, p.sway); [a.P('ice', x - 2, 43 - abs(x - 31) * .5, x + 2, 43 - abs(x - 31) * .5, x + p.sway * .6, 52 - abs(x - 31) * .5, vol=1) for x in (25, 31.4, 37.6)]; p.mouth and a.S(K, 28, 32, 38, 32, 37, 37, 29, 37, vol=0, ink=False)
            [a.P('ice', x - 3.4, 12, x + 3.4, 12, x + (x - 31) * .3, -8 + abs(x - 31) * .5, vol=2) for x in (20, 26, 32, 38, 44)]; a.S('white', 15, 19, 15, 10, 22, 5, 32, 6, 42, 5, 48, 10, 47.6, 19, 40, 14, 31, 16.6, 23, 14, vol=3)
    def ball(self, a, x, y, q=0): rock(a, x, y, self.r, 'rock', q, snow=True)
    def hitfx(self, a, p, X, g): [a.E('white', X + (i - 3) * (6 + g), 50 - (i * 7 % 17) - g * 3, 4.4 - g, 3.8 - g, vol=1, ink=False) for i in range(7)]


class Boulder(Stoner):
    """валун бросает двумя руками из-за головы, он разбивается о землю и задевает соседние клетки"""
    mat = 'sand'; sk = 'shot'; far = (2,); r = 10; alen = 20; hand = (51, 38); off = (10, 46); aw = 11.8; cuff = 'leath'
    def fx(self, a, p):
        if p.cast != 2 and p.f <= 4: burst(a, (p.hand[0] + p.off[0]) / 2, p.hand[1] - self.r, self.r + 4 + p.f, 'glow', 7, p.f * 16, 1.2) if p.f in (3, 4) else None
        if p.cast != 1 and p.f in (5, 6): t = (.3, .72)[p.f - 5]; self.ball(a, 34 + (bows.tx(self) - 34) * t, 4 + 44 * t - 4 * 26 * t * (1 - t), p.f * 70)      # летит дугой
        f = p.f - 7
        if p.cast != 1 and f >= 0: self.land_(a, p, bows.tx(self), f)
    def land_(self, a, p, X, f):
        q = (0, 1.4, 2.8)[f]; s = self.r / 10
        ring(a, X, 59, (22 + f * 12) * s, (6 + f * 3) * s, 'linen', 3, 2.2); ring(a, X, 59, (12 + f * 12) * s, (3 + f * 3) * s, 'glow', 3, 1.6); burst(a, X, 46, (20, 28, 32)[f] * s, 'glow', 11, f * 12, (3.2, 2, 1)[f])
        for i in range(9): k = -1 if i % 2 else 1; t = (f + .8) / 3.4; rock(a, X + k * (5 + i * 2.6 + 16 * t) * s, 60 - (18 + i * 5 % 13) * s * math.sin(t * 3.14), (4.6 - i * .3) * s, self.mat, i * 44 + f * 60)
        [a.E('linen', X + (i - 3) * (7 + f * 3), 60 - i % 2 * 4, 5 - f * 1.2, 4 - f, vol=0, ink=False) for i in range(7)]


class MetatelValunov(Boulder):
    id, name, tier, skill = 'metatel_valunov', 'Метатель валунов', 2, 'Валун'
    size = .94
    look = 'На плече подушка из шкуры, чтобы валун не тёр. Мох с валуна не счищает: так красивее летит.'

    def body(self, a, p): trunk(a, 'ash', 18, 1); a.S('moss', 16, 31, 24, 27, 30, 33, 40, 42, 44, 47, 31, 50, 19, 47, vol=3); loin(a, p, 'moss', 14, belt='leath', buckle='rock'); pauldron(a, 1, 'dfur', 1.1); pauldron(a, 1, 'leath', .7, y=32)
    def legs(self, a, p): glegs(a, p, 'ash', wrap='leath', w=11)
    def head(self, a, p):
        with hd(a, .78, 1, -2): mug(a, p, 'ash', 'moss'); a.S('moss', 16, 19, 15, 8, 23, 2, 34, 1, 43, 5, 46, 13, 38, 11, 30, 13, 21, 13, vol=3); a.S('moss', 20, 30, 25, 35, 33, 35.6, 41, 35, 45, 30, 43, 40, 33, 44, 23, 40, vol=3)
    def ball(self, a, x, y, q=0): rock(a, x, y, self.r, 'sand', q, moss=True)


class Skalolom(Boulder):
    id, name, tier, skill = 'skalolom', 'Скалолом', 3, 'Завал'
    size = .95; r = 11; alen = 22; aw = 12.4; cuff = 'iron'; far = (2,)
    look = 'Рудокоп-одиночка: каска с фонарём, за спиной кирка с человека ростом. Где он прошёл, там завал.'

    def back(self, a, p):
        with a.at(20, 34, -38): a.L('wood', 3.4, 0, 26, 0, -22, vol=1); a.S('iron', -17, -14, -9, -22, 0, -25, 9, -22, 17, -14, 8, -18.6, 0, -20, -8, -18.6, vol=2)
    def legs(self, a, p): glegs(a, p, 'brown', 'iron', w=11.6)
    def body(self, a, p):
        trunk(a, 'ash', 18.4, 1); a.S('tan', 14, 32, 21, 27, 41, 27, 48, 32, 45, 44, 40, 51, 22, 51, 17, 44, vol=4); a.l('leath', 0, 1.4, 31, 28, 31, 50); a.L('leath', 3.6, 20, 28, 40, 47, vol=1); a.L('leath', 4.6, 18, 48, 44, 48, vol=1); a.E('iron', 31, 48, 3.4, 3.2, vol=2); chain(a, 34, 49, 43, 51, 'steel')
        pauldron(a, 1, 'iron', 1.12, trim='rust'); pauldron(a, -1, 'iron', 1, trim='rust')
    def head(self, a, p):
        with hd(a, .78, 1, -2):
            mug(a, p, 'ash', 'ginger'); a.S('ginger', 19, 27, 24, 32, 33, 33, 41, 32, 45.6, 26, 45, 38, 37, 41, 32, 46, 27, 41, 20, 38, vol=3); p.mouth and a.S(K, 28, 32, 38, 32, 37, 36, 29, 36, vol=0, ink=False)
            a.S('dgold', 16, 16, 17, 6, 24, 0, 33, -1, 42, 3, 46.6, 11, 46.6, 16, 31, 13, vol=4); a.L('dgold', 3.2, 13.6, 17, 31, 14, 49, 16.6, vol=1); a.E('iron', 33, 7, 4.6, 4.6, vol=1); a.E('glow', 33.4, 7, 3, 3, vol=0, ink=False, lift=1); a.tone('white', 4, 32.4, 6)
    def land_(self, a, p, X, f):                                              # валун остаётся лежать и загораживает проход
        Boulder.land_(self, a, p, X, f); rock(a, X - 13, 57, 7, 'sand', 30); rock(a, X + 13, 57, 7.6, 'sand', -50); rock(a, X, 50 + f * .6, 12.6, 'sand', 16)


class SynGor(Boulder):
    tall = 6
    id, name, tier, skill = 'syn_gor', 'Сын гор', 4, 'Скала'
    size = .93; mat = 'rock'; r = 12; alen = 24; aw = 13.4; skin = 'rock'; sleeve = 'rock'; glove = 'rock'; cuff = 'moss'; far = (3,); fs = 1.3; hand = (51, 40); smear = 'aqua'
    look = 'Он не горец, он сама гора: каменное тело, на плече растут ели, в трещинах светится древний огонь.'

    def legs(self, a, p): glegs(a, p, 'rock', w=13, wide=9, wrap='moss')
    def firs(self, a, p):
        """ели растут прямо из мха на плечах: ствол уходит в камень"""
        for x, y, s in ((17.4, 21.6, .92), (9.6, 27, .78), (51.4, 26, .8)):
            with a.at(x, y, (x - 31) * .35 + p.sway * .6, s): a.L('wood', 3, 0, 3, 0, -6, vol=0); [a.P('green', -6.6 + i * 1.4, -4 - i * 5, 6.6 - i * 1.4, -4 - i * 5, 0, -13.6 - i * 5, vol=2) for i in range(3)]; a.P('white', -2.2, -20, 2.2, -20, 0, -24.4, vol=0)
    def body(self, a, p):
        a.P('rock', 9, 36, 12, 25, 22, 20, 40, 20, 51, 25, 53, 36, 47, 47, 40, 54, 22, 54, 15, 47, vol=6)
        [a.l('rock', 1, 1.6, *q) for q in ((14, 30, 22, 32, 24, 40), (48, 30, 41, 33, 40, 41), (20, 48, 27, 46), (42, 48, 36, 46))]
        pts = [23, 33, 28, 38, 26, 43, 31, 48]; a.l('aqua', 1, 3.4, *pts); a.l('aqua', 4, 1.4, *pts); pts = [40, 32, 35, 37, 37, 43, 32, 48]; a.l('aqua', 1, 3.4, *pts); a.l('aqua', 4, 1.4, *pts); a.E('aqua', 31.4, 38, 3.6, 3.6, vol=1); a.tone('white', 4, 30.6, 37)
        self.firs(a, p)
        a.S('moss', 8, 31, 12, 23, 22, 19, 27, 24, 22, 27, 18, 32, 13, 31, 11, 36, vol=3); a.S('moss', 53, 33, 50, 24, 41, 20, 38, 24, 43, 27, 47, 31, 51, 36, vol=3); loin(a, p, 'moss', 15, top=49, hem=56)
    def head(self, a, p):
        with hd(a, .78, 0, -1):
            a.P('rock', 17, 22, 18, 10, 25, 4, 38, 4, 45, 10, 46, 24, 44, 35, 36, 40, 26, 39, 19, 33, vol=5); a.P('rock', 18, 19, 26, 16.6, 32, 20, 38, 16.6, 46, 18, 45, 23, 38, 21, 32, 24, 26, 21.4, 19, 24, vol=2)
            for x in (26, 38.6): p.blink or p.hurt or (a.E('aqua', x, 25, 2.8, 1.9, vol=0, ink=False, lift=1), a.tone('white', 4, x, 24.4))
            a.P('rock', 30, 24, 35, 24, 37, 31, 29.6, 31, vol=2); m = 4 if p.mouth else 0; a.P(K, 25, 34, 40, 33.6, 38, 36 + m, 27, 36 + m, vol=0, ink=False)
            a.S('moss', 18, 32, 23, 36, 32, 38, 41, 36, 46, 31, 44, 42, 38, 45, 32, 50, 26, 45, 20, 42, vol=3); a.P('white', 17, 13, 20, 4, 25, 1, 28, -8, 33, -1, 38, -6, 41, 3, 46, 7, 46, 13, 40, 9, 35, 12, 30, 8, 24, 12, vol=3)
    def ball(self, a, x, y, q=0):
        rock(a, x, y, self.r, 'rock', q, snow=True)
        with a.at(x, y, q): a.l('aqua', 3, 1.5, -4, 4, 0, 1, 1, -5)
    def aura(self, a, p): [a.star(6 + i * 17, 52 - 30 * ((p.t + i / 4) % 1), 'aqua', 1) for i in range(4)]
    def land_(self, a, p, X, f):
        """та же скала, что была в руках, врезалась в землю: земля треснула лучами, и на этом месте встаёт гора"""
        cr = (.62, 1, 1)[f]
        for q in (-82, -48, 46, 80, 118, -120): u, v = d(q); w = [X + u * 9, 60 + v * 3, X + u * 20 * cr - v * 3, 60 + v * 7 * cr, X + u * 34 * cr, 60 + v * 11 * cr]; a.l(K, 0, 3, *w); a.l('aqua', 3, 1.3, *w)
        ring(a, X, 60, 20 + f * 10, 6 + f * 3, 'linen', 3, 2.4 - f * .5)
        if f == 0:
            with a.at(X, 46, 14, 1.24, 1.1): self.ball(a, 0, 0)      # дальше на этом месте вырастает гора: hero/props_folk.py, gora
        else:
            for x, y, r, q in ((-22, 57, 6, -38), (22, 57, 6.4, 42)): rock(a, X + x, y, r, 'rock', q)
        for i in range(8): k = -1 if i % 2 else 1; t = (f + .8) / 3.4; rock(a, X + k * (12 + i * 3 + 20 * t), 58 - (20 + i * 5 % 13) * math.sin(t * 3.14), 4.4 - i * .3, 'rock', i * 44 + f * 60)
        [a.E('linen', X + (i - 3) * (8 + f * 3), 62 - i % 2 * 3, 4.6 - f * 1.2, 3.6 - f, vol=0, ink=False) for i in range(7)]


ALL = [Velikan, ZheleznyVelikan, ZheleznyKrushitel, Kostolom, Zemlekrushitel, ZheleznyTitan, StalnoyTitan, Nesokrushimy, OgromnyVelikan, ShipastyGromila, GrudaMyshts, Goliaf, Zadira, Buyan, VozhakVelikanov,
       VelikanMetatel, Bouler, Kamnekat, Lavina, MetatelValunov, Skalolom, SynGor]
PARENT = dict(zhelezny_velikan='velikan', zhelezny_krushitel='zhelezny_velikan', kostolom='zhelezny_krushitel', zemlekrushitel='kostolom', zhelezny_titan='zhelezny_velikan', stalnoy_titan='zhelezny_titan', nesokrushimy='stalnoy_titan',
              ogromny_velikan='velikan', shipasty_gromila='ogromny_velikan', gruda_myshts='shipasty_gromila', goliaf='gruda_myshts', zadira='ogromny_velikan', buyan='zadira', vozhak_velikanov='buyan',
              velikan_metatel='velikan', bouler='velikan_metatel', kamnekat='bouler', lavina='kamnekat', metatel_valunov='velikan_metatel', skalolom='metatel_valunov', syn_gor='skalolom')
TITLE = 'Ветка Великана'
LINES = [('Дубина', 'velikan zhelezny_velikan zhelezny_krushitel kostolom zemlekrushitel'), ('Железный кулак', 'velikan zhelezny_velikan zhelezny_titan stalnoy_titan nesokrushimy'), ('Туша', 'velikan ogromny_velikan shipasty_gromila gruda_myshts goliaf'),
         ('Задиры', 'velikan ogromny_velikan zadira buyan vozhak_velikanov'), ('Катящийся камень', 'velikan velikan_metatel bouler kamnekat lavina'), ('Валуны', 'velikan velikan_metatel metatel_valunov skalolom syn_gor')]
START = 'goliaf'
