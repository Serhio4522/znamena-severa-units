"""Четыре героя игры: Маг, Паладин, Лучник, Скелет. Это не бойцы веток: у каждого свой вид, а свои ветки развития автор распишет позже.
Образец — портреты героев из 6.2.0: синее перо и золотой крест у Паладина, красное перо и золотой лук у Лучника."""
import math, sys
from pathlib import Path
_A = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(_A), str(_A / 'skeleton'), str(_A / 'spirit'), str(_A / 'sorcerer')]
import engine
from engine import Fighter
from kit import d, ramp, M, INK
from units import eye, legs, face, beard, torso, skirt, belt, cape, pads, ring, burst, crown, feather, furcollar, chain, pouch
from archers import bow, shaft, quiver, scarf, vial, hoodback
from skeletons import hoodrim, Bones, legs as blegs, ribs, skull, blade, horn, flames, bonepads, tatter
from spirits import robe
from sorcerers import Warlock, crystal, rod, dart, witchhat
K = INK
M.update(hiron=ramp('14161f', '2b303f', '4a5266', '76819a', 'b4c0d2'), hsilver=ramp('4a5878', '8492b0', 'b8c6da', 'e0eaf4', 'ffffff'))


# ---- женское лицо и длинные волосы: у лучницы все облики девичьи
M.setdefault('fair', ramp('8a4a40', 'd08a70', 'f4bc9a', 'ffdcc0', 'fff0e0'))
def fface(a, p, brow='hair', glow=None, wink=False, lips=False):
    """лицо лучницы: светлая кожа, узкий подбородок, большие глаза с ресницами, румянец; lips — красные губы, идут не всем (автор оставил Подрывнице)"""
    a.S('fair', 22, 20, 31, 17, 40, 19, 42, 25, 39.4, 30.4, 33, 34, 26, 31.4, 21.6, 26, vol=2); a.tone('ruby', 3, 23, 28.4, 24.4, 28.4); a.tone('ruby', 3, 39, 28.2, 40.4, 28.2)
    for i, ex in enumerate((27, 36)):
        if p.blink or p.hurt or (wink and i == 0): a.l(K, 0, 1.2, ex - .8, 26 - (i == 0) * .4, ex + 2.8, 26 - (i == 1) * .4)
        else:
            c = M[glow][1] if glow else M['navy'][1]
            if a.mat[0] != 1 and abs(a.mat[1]) < .13: eye(a, 0, ex, c, glow or 'aqua')
            else:
                for yy in range(22, 26): a.tone(c, 0, ex, yy, ex + 1, yy, ex + 2, yy)
                a.tone('white', 4, ex, 22); a.tone(glow or 'aqua', 3, ex + 1, 24)
            a.l(K, 0, 1.3, ex - (1.8 if i == 0 else .4), 21.4 + (.6 if i == 0 else 0), ex + (3 if i == 0 else 4.4), 21.4 + (0 if i == 0 else .6))      # ресницы стрелкой к виску
        a.l(brow, 1, 1, ex - .6, 19.2 + .5 * (i == 0), ex + 3, 19.2 + .5 * (i == 1))
    a.tone('fair', 1, 34, 27)
    if p.mouth: a.flat('ruby' if lips else 'fair', 0, 31.6, 29, 35.4, 29, 34.6, 31.6, 32.4, 31.6)
    elif lips: a.l('ruby', 2, 1.3, 32, 30.2, 34.6, 30.2)
    else: a.l('fair', 1, 1, 32.2, 30, 34.4, 30)
def locks(a, p, m='ginger', y=30, L=24, w=1., tie='gold', braid=True):
    """одна толстая коса с лентой, перекинутая на грудь с той стороны, где нет лука. Возле лука волос не бывает: там они только мешают"""
    s = p.sway; n = 5; h = (L - 4.8) / 4
    a.S(m, 23, y - 5, 17, y - 4, 14.6, y + 2, 20, y + 4, 23.4, y, vol=2)
    for j in range(n): k = j / (n - 1); x, z = 18.4 - s * k * .8 - 1.2 * math.sin(k * 3), y + 1 + j * h; a.E(m, x, z, 4.7 - .5 * j, 3.5, vol=2); a.l(m, 1, 1, x - 2.6, z - .6, x, z + 1.4, x + 2.6, z - .8)
    x, z = 18.4 - s * .8, y + 4 * h + 4.2; a.L(tie, 2.2, x - 2.6, z, x + 2.6, z, vol=1); a.S(m, x - 2, z + 1, x + 2, z + 1, x + 1, z + 6.4, x - 1.6, z + 5.4, vol=1)


class Hero(Fighter):
    tall = True; tier = 1; skill = ''; dies = 'fall'; offfree = False


def coif(a, mat='grey'):
    """кольчужный ворот вокруг лица и на плечах"""
    a.S(mat, 15.6, 33, 16, 19, 22, 11, 31, 8.6, 41, 11, 46, 19, 46, 32, 43, 39, 31, 41.6, 19, 39, vol=3)
    for y in (27, 30, 33, 36): [a.tone(mat, 1, x + y % 2, y) for x in (17, 19.6, 42.6, 45)]
def openhelm(a, mat='steel', trim='gold', nose=False):
    """открытый шлем: купол, обод и нащёчники, лицо видно"""
    a.S(mat, 15.6, 19, 17, 9, 23.6, 3, 31.6, 1.4, 40, 3.4, 45.6, 9.6, 46.6, 19, 31, 16.8, vol=4); a.S(mat, 14.6, 17, 19.6, 17, 20, 25, 18.6, 31, 15.4, 28, vol=2); a.S(mat, 43, 17, 47.4, 17, 47, 28, 44.4, 31, 43, 25, vol=2)
    a.L(trim, 2.8, 15.4, 18.4, 23, 16.6, 31, 16, 39.6, 16.4, 46.8, 18, vol=1); a.l(trim, 3, 1.4, 31.4, 2.6, 32, 9, 32.2, 15)
    if nose: a.P(mat, 31, 16, 34.6, 16, 34.4, 26, 32.6, 28, 31.4, 26, vol=1)
def kite(a, mat='blue', trim='gold', sign='cross', col='white', s=1, y=0):
    """щит каплей со знаком"""
    with a.at(0, y, 0, s):
        a.S(trim, -11, -12.6, 0, -15, 11, -12.6, 10.6, 3, 0, 15.6, -10.6, 3, vol=2); a.S(mat, -8.4, -10, 0, -12, 8.4, -10, 8, 2, 0, 12, -8, 2, vol=3); emblem(a, sign, col)
def sword(a, L=26, w=3.2, mat='steel', guard='gold', gem='aqua', glow=None, gw=7.6):
    a.L('leath', 3.4, 0, 6, 0, -3, vol=1); a.E(guard, 0, 8, 2.5, 2.5, vol=1); a.P(mat, -w, -5, w, -5, w * .86, -L + 5, 0, -L - 1, -w * .86, -L + 5, vol=2); a.l('white' if mat == 'steel' else mat, 4, 1.4, -w * .5, -7, -w * .5, -L + 5); a.l(glow or mat, 3 if glow else 1, 1.4 + .6 * bool(glow), .5, -7, .3, -L + 6)
    a.S(guard, -gw, -6.4, 0, -4.6, gw, -6.4, gw - .8, -2.6, 0, -2, -gw + .8, -2.6, vol=1)
    if gem: a.gem(gem, 0, -3.8, 1.8)
def emblem(a, sign, col):
    """знак на щите: середина в (0, -2)"""
    if sign == 'cross': a.P(col, -1.6, -9, 1.6, -9, 1.6, -4.6, 6, -4.6, 6, -1.4, 1.6, -1.4, 1.6, 8, -1.6, 8, -1.6, -1.4, -6, -1.4, -6, -4.6, -1.6, -4.6, vol=1)      # одним куском: между перекладинами нет чёрной полосы
    elif sign == 'sun':
        for i in range(8): x, y = d(i * 45); a.L(col, 1.8, x * 4, -2 + y * 4, x * 7.4, -2 + y * 7.4, vol=0)
        a.E(col, 0, -2, 4, 4, vol=1)
    elif sign == 'skull':
        a.S(col, -6, -5, 0, -8.4, 6, -5, 6, 0, 3.4, 3, 3, 6.4, -3, 6.4, -3.4, 3, -6, 0, vol=2)
        for x in (-2.8, 2.8): a.E(K, x, -1.6, 1.8, 2, vol=0, ink=False)
        [a.l(col, 0, 1, x, 4, x, 6.4) for x in (-1.4, 1)]
    elif sign == 'bars': [a.L(col, 2.6, x, -9, x, 7 - abs(x) * .8, vol=1) for x in (-5, 0, 5)]
    elif sign == 'heart': a.S(col, 0, -4.6, 3, -8, 6.6, -5, 5, 0, 0, 6, -5, 0, -6.6, -5, -3, -8, vol=2)
    elif sign == 'chevron': [a.L(col, 2.8, -6, y + 4, 0, y - 1, 6, y + 4, vol=1) for y in (-6, 0)]
    elif sign == 'tower': a.P(col, -5, 6, -5, -3, -6, -3, -6, -8, -3.4, -8, -3.4, -5.6, -1.4, -5.6, -1.4, -8, 1.4, -8, 1.4, -5.6, 3.4, -5.6, 3.4, -8, 6, -8, 6, -3, 5, -3, 5, 6, vol=1); a.flat(K, 0, -1.6, 6, -1.6, 1, 1.6, 1, 1.6, 6)
    elif sign == 'gem': a.gem(col, 0, -2, 4.4)
def cowl(a, p, mat='night', trim=None):
    """рваный капюшон, наброшенный на череп"""
    s = p.sway; a.S(mat, 12.6, 38, 12, 22, 17, 9, 27, 2.6, 38, 3, 47, 11, 50, 23, 49, 38, 42, 40, 22, 40, vol=4); a.P(mat, 14, 32, 11 - s, 42, 16, 40, 18 - s, 45, 22, 39, vol=2); a.P(mat, 48, 32, 51 - s, 42, 46, 40, 44 - s, 45, 41, 39, vol=2)
    a.S(K, 17, 32, 17.6, 18, 23, 9.6, 31, 7, 40, 9, 45.6, 18, 45.6, 31, 40, 37, 22, 37, vol=0, ink=False)
    if trim: a.l(trim, 3, 1.4, 17, 31, 17.4, 18.6, 23, 9.6, 31, 6.8, 40, 9, 45.8, 18, 46, 30)
def notched(a, L=27, w=3.8, mat='hiron', glow='soul', guard='bone'):
    """старый меч с зазубринами, по клинку бежит холодный огонь"""
    a.L('leath', 3.4, 0, 6, 0, -3, vol=1); a.gem(glow, 0, 8, 2); a.P(mat, -w, -5, w, -5, w * 1.05, -L + 8, w * .2, -L - 1, -w * .9, -L + 6, vol=2); a.l(mat, 4, 1.2, -w + 1, -6, -w + 1.2, -L + 7); a.l(glow, 3, 1.6, .4, -8, .4, -L + 6)
    for y, k in ((-12, 1), (-19, -1), (-L + 9, 1)): a.flat(K, 0, k * (w + 1.2), y - 1.8, k * (w - 1.8), y, k * (w + 1.2), y + 1.8)
    a.L(guard, 3, -7, -4, 0, -3.2, 7, -4, vol=1); [a.E(guard, k * 7.4, -4, 1.7, 1.7, vol=1) for k in (-1, 1)]


class Paladin(Hero):
    id, name = 'hero_paladin', 'Паладин'; kind = 'swing'
    size = 1.0; fat = 11; arm = 'sleeve'; aw = 8.4; sleeve = 'steel'; cuff = 'gold'; glove = 'leath'; hand = (49, 42); wa = 12; off = (12.5, 45); wlen = 30; swidth = 11; smear = 'aqua'
    cast = dict(hand=(50, 28), wa=-2, off=(10, 40), lean=-2, bob=-1)
    look = 'Открытый шлем с золотым ободом и коротким синим пером, русая борода, кольчужный ворот. Стальные латы, белая накидка с синим крестом, длинный меч и щит.'

    def legs(self, a, p): legs(a, p, 'steel', 'steel', wide=6, w=7.4, cuff='gold')
    def back(self, a, p): cape(a, p, 'blue', 19, 59)
    def body(self, a, p):
        s = p.sway; torso(a, 'steel', 12); skirt(a, p, 'grey', w=13, hem=54)
        a.S('white', 23, 34, 39, 34, 39.6, 46, 40 + s, 57, 31 + s, 59, 22 + s, 57, 22.6, 46, vol=3); a.L('blue', 3, 31, 36, 31, 45, vol=0, ink=False); a.L('blue', 3, 26.6, 39.6, 35.4, 39.6, vol=0, ink=False); a.l('blue', 2, 1.8, 23 + s, 56, 31 + s, 57.8, 39 + s, 56)
        belt(a, 47, 12, 'leath', 'gold'); pads(a, 'steel', 'gold', 1.1)
    def head(self, a, p):
        coif(a); face(a, p, 'skin', 'blond'); beard(a, 'blond'); openhelm(a, 'steel', 'gold')
        with a.at(29, 6): feather(a, 0, 0, 14, 'blue', .92, p.sway)
        a.gem('aqua', 32.4, 12.6, 2)
    def offhand(self, a, p): kite(a, 'blue', 'gold', 'cross', 'white')
    def weapon(self, a, p): sword(a, 26, 3.2, 'steel', 'gold', 'aqua')
    def fx(self, a, p):
        if 3 <= p.f <= 8:
            x, y = p.hand; burst(a, x, y - 24, 8 + p.f, 'glow', 8, p.f * 12); a.E('white', x, y - 24, 3, 3, vol=0, ink=False)


def tash(a, m, chin=True):
    """усы ложатся на бороду одним пятном: контура между ними нет, под усами только мягкая тень. chin=False — бороды под усами нет"""
    if chin: a.l(m, 1, 1.3, 25.4, 33, 28.4, 32.4, 31.2, 31.2, 34.4, 32.4, 38, 32.6)
    a.S(m, 22.8, 30.6, 26.6, 28.4, 31.2, 28.8, 36, 28.2, 40.6, 30.2, 37, 31.8, 31.2, 30.6, 26, 32.2, vol=1, ink=False, lift=1)


class Mag(Warlock):
    tall = True
    id, name, tier, skill = 'hero_mag', 'Маг', 1, ''; sk = 'cast'; far = ()
    size = .95; fat = 9; sleeve = 'purp'; cuff = 'gold'; aw = 7.6; wlen = 31; smear = 'aqua'; offfree = False; glove = 'skin'; hand = (48, 41); off = (14.5, 43); rw = (9.2, 11.6); cw = 15.6      # rw, cw: ширина мантии у плеч и у подола, ширина плаща. Маг стройный, рясы колоколом больше нет
    look = 'Мятая шляпа с обломанными полями, седая борода, рваный плащ до земли. В корявом посохе один холодный камень, на ремне книга в железных застёжках.'

    def back(self, a, p): tatter(a, p, 'black', self.cw, 59, trim='void', n=6)
    def body(self, a, p):
        s = p.sway; robe(a, p, 'void', *self.rw, 60, 'dgold', 32, 4, False); a.P('black', 27.4, 34, 34.8, 34, 36 + s, 57, 26.2 + s, 57, vol=2); a.l('dgold', 1, 1.1, 27.6, 35, 26.6 + s, 56); a.l('dgold', 1, 1.1, 34.6, 35, 35.6 + s, 56)
        belt(a, 46.4, 9.4, 'leath', 'dgold'); vial(a, 24, 50, 'aqua', .62); a.S('black', 18, 38, 21.6, 31.6, 31, 34, 40.6, 31.6, 44, 38, 37, 40, 31, 42, 25, 40, vol=2)
    def head(self, a, p):
        s = p.sway
        a.S('grey', 18, 31, 18, 18, 42, 18, 44, 31, 40, 34, 22, 34, vol=2); face(a, p, 'skin', 'grey')
        a.S('grey', 21.6, 27, 25, 30, 31, 28.6, 37, 30, 41.8, 26.6, 41, 33, 37 + s, 39.6, 32 + s * 1.4, 47, 27.4 + s, 40.6, 22.6, 34, vol=4)
        for x in (27, 31, 35.4): a.l('grey', 1, 1.1, x, 35, x + s * .8, 42)
        tash(a, 'grey')
        a.S('void', 20.6, 14, 22, 4, 26, -4, 31, -10, 38, -12 + s, 45, -7 + s * 1.6, 49, 0 + s * 2, 42, -3.4 + s, 38.6, -2, 40, 5, 42, 14, vol=4); a.l('void', 0, 1.4, 27, 1, 33, -3, 38, -2.4); a.l('void', 0, 1.3, 24.4, 7, 30, 5)
        a.S('void', 11.6, 21, 19, 12.6, 31, 10.6, 42, 11.8, 52, 19.6, 47.6, 19.2, 43.6, 20.6, 31, 18, 19.4, 21, 16, 19.8, vol=3)
        a.S('leath', 20.6, 12.8, 31, 9.8, 42, 12, 41.4, 8.2, 31, 6, 21.4, 8.8, vol=1); a.P('dgold', 29, 5.6, 34, 5.8, 34.2, 10.8, 28.8, 10.6, vol=1); a.tone(K, 0, 31.4, 8.2)
    def offhand(self, a, p):
        with a.at(1, -1, -10, .84):
            a.P('black', -11, -7, 0, -4.6, 11, -7, 11, 6, 0, 8.6, -11, 6, vol=2); a.P('paper', -9.4, -7.6, 0, -5, 0, 5.4, -9.4, 3.6, vol=1, lift=-1); a.P('paper', 9.4, -7.6, 0, -5, 0, 5.4, 9.4, 3.6, vol=1, lift=-1)
            [a.l('dusk', 1, 1, k * 7.4, y, k * 2.4, y + 1) for k in (-1, 1) for y in (-3.6, -.8, 2)]; [a.L('dgold', 1.8, k * 10.6, -4, k * 10.6, 3, vol=0) for k in (-1, 1)]
    def weapon(self, a, p):
        rod(a, 22, 18, 'wood', 3.4, (-12, 5), 'leath'); q = p.sway * .6
        a.S('wood', -2, -19, 2, -19, 6.4, -25, 7, -33, 3, -40, 4, -33, 1.6, -26, -1.6, -26, -4.4, -31, -4, -37, -7.4, -32, -5.6, -24, vol=2)
        a.P('aqua', 0, -37 - q, 3.2, -31 - q, 0, -25 - q, -3.2, -31 - q, vol=2); a.l('white', 4, 1, -.8, -33 - q, -1.2, -30 - q)
    def arrow(self, a, y0, y1=None): dart(a, 'aqua', y0, 17, 5.2)
    def fx(self, a, p):
        if 3 <= p.f <= 8:
            x, y = p.hand
            for i in range(6): u, v = d(i * 60 + p.f * 25); a.star(x + u * (8 + p.f), y - 32 + v * (8 + p.f), 'aqua', 2)
            ring(a, 31, 60, 14 + p.f, 5 + p.f * .3, 'aqua', 3, 1.8)


class Luchnik(Hero):
    id, name = 'hero_luchnik', 'Лучница'; kind = 'bow'; sk = 'cast'; far = ()
    size = .93; fat = 10; arm = 'sleeve'; aw = 8; sleeve = 'emer'; cuff = 'leath'; glove = 'leath'; hand = (54, 40); wa = 86; off = (13, 45); reach = 16; smear = 'lime'
    look = 'Рыжая коса из-под простого зелёного капюшона, короткое красное перо, плащ до земли. Обычный деревянный лук: всё лучшее ещё впереди.'

    def legs(self, a, p): legs(a, p, 'brown', 'leath', wide=6, w=6.8, cuff='dgold')
    def back(self, a, p): cape(a, p, 'emer', 19, 59, trim='lime'); quiver(a, 13, 33, -26 + p.sway, 'leath', 'gold', ('red', 'white', 'red'), 1.12)
    def body(self, a, p):
        torso(a, 'emer', 11.4); skirt(a, p, 'emer', w=14, hem=56, open_=3, trim='lime'); a.S('leath', 22, 34, 40, 34, 38.4, 46, 31, 49, 23.6, 46, vol=3); a.l('dgold', 3, 1.4, 23.6, 45.6, 31, 48.6, 38.4, 45.6)
        a.l('leath', 0, 3.4, 20, 34, 41, 46); a.l('dgold', 3, 1.4, 20.4, 33.6, 41, 45.4); belt(a, 48, 11.4, 'leath', 'gold'); pouch(a, 22.6, 51, .8, mark=False); pads(a, 'leath', 'dgold', .95)
    def head(self, a, p):
        s = p.sway
        with a.at(20, 11, 0): feather(a, 0, 0, 17, 'red', .8, s)
        a.S('emer', 13.6, 35, 13, 20, 18, 9.4, 29, 4, 40, 7, 46.6, 17, 47, 31, 41, 38, 23, 38.6, vol=4); a.S('emer', 17, 13, 9, 13 + s * .5, 4, 20 + s, 10, 21 + s * .4, 14.6, 23, vol=2)
        a.S(K, 19, 27, 21.6, 18.4, 31, 14.6, 41.6, 17.4, 45, 26, 42, 33.6, 31, 36.4, 22, 34.4, vol=0, ink=False)
        with a.at(1, 1): fface(a, p, 'ginger')
        a.S('ginger', 21, 22, 23, 17, 32, 15.4, 42, 17.6, 44, 22, 38, 19.6, 33, 22.4, 28, 19.6, vol=2); a.l('emer', 3, 1.8, 17.4, 30, 18.4, 20, 24, 14.4, 32, 12.6, 41, 15, 45, 21)
        a.S('emer', 21, 33, 31, 35, 43, 32.6, 41, 38.6, 31, 41, 22, 39, vol=2); locks(a, p, 'ginger', braid=True); a.E('leath', 21.6, 12, 2.6, 2.6, vol=1)
    def weapon(self, a, p):
        bow(a, p, 22, 8.6, 'wood', 3.6, 3, 'leath')
    def arrow(self, a, y0, y1=None): shaft(a, y0, y1, self.alen, 'wood', 'steel', 'red', 'wine', 1.15)
    def offhand(self, a, p):
        if p.pose in ('idle', 'walk'):
            with a.at(0, 0, 212): self.arrow(a, -13, 5)
        self.palm(a)
    def fx(self, a, p):
        if 3 <= p.f <= 8:
            for i in range(7): u, v = d(i * 51 + p.f * 20); a.star(31 + u * (15 + p.f), 34 + v * (13 + p.f), 'lime', 2)


class SkeletHero(Bones):
    tall = True
    id, name, tier, skill = 'hero_skelet', 'Скелет', 1, ''
    size = 1.0; aw = 8; wlen = 28; swidth = 11; smear = 'soul'; hand = (48, 42); wa = 12; off = (13, 45)
    cast = dict(hand=(50, 28), wa=-2, off=(9, 34), lean=-2, bob=-1)
    look = 'Павший воин, который забыл умереть. Рваный капюшон, треснувший череп с зелёным огнём в глазах, железный нагрудник пробит, внутри горит душа. Зазубренный меч и расколотый щит.'

    def legs(self, a, p): blegs(a, p, 'bone', w=3.8, plate='hiron')
    def back(self, a, p): tatter(a, p, 'night', 19, 59, n=6)
    def body(self, a, p):
        ribs(a, p, glow='soul'); a.S('hiron', 18.6, 34, 29, 31.6, 28, 37, 30, 40, 26, 43, 27, 47, 20.6, 46, vol=3); a.S('hiron', 43.4, 34, 36, 31.6, 37, 37, 35, 41, 37.4, 46.4, 41.4, 46, vol=3); a.l('hiron', 4, 1.2, 20.6, 35.4, 21.6, 44)
        belt(a, 48, 11, 'leath', 'rust'); a.P('night', 23, 49.6, 39, 49.6, 38 + p.sway, 57, 35 + p.sway, 54, 31 + p.sway, 59, 28 + p.sway, 54.6, 24 + p.sway, 57.6, vol=2); bonepads(a, 'hiron', 1.02, 1)
    def head(self, a, p): cowl(a, p, 'night'); skull(a, p, 'soul', big=1.0, crack=True); hoodrim(a, p, 'night')
    def offhand(self, a, p):
        a.P('rust', -11.6, -9, -4, -13, 3, -13.4, 5.4, -9, 11.6, -8, 12, 3, 6, 11, 0, 13, -7, 11, -12, 3, vol=2); a.P('wood', -9.4, -7.4, -3.4, -10.6, 1.8, -11, 4.4, -6.8, 9.4, -6, 9.6, 2, 5, 8.6, 0, 10.4, -6, 8.6, -9.6, 2, vol=2)
        for x in (-4.6, 0, 4.8): a.l('wood', 0, 1, x, -8 + abs(x) * .4, x, 8 - abs(x) * .4)
        a.E('hiron', 0, 0, 4.2, 4.2, vol=2); a.l(K, 0, 1.4, 4.4, -7, 2.4, -3.4, 4.8, -1)
    def weapon(self, a, p): notched(a)
    def fx(self, a, p):
        if 3 <= p.f <= 8:
            flames(a, 31, 60, 1.5 + p.f * .06, 'soul', p.f * .2, 7)


ALL = [Mag, Paladin, Luchnik, SkeletHero]
PARENT = {}
TITLE = 'Герои'
LINES = [('Герои', 'hero_mag hero_paladin hero_luchnik hero_skelet')]
START = 'hero_paladin'


# ОЗ, атака, броня, инициатива, ловкость, ход, дальность по уровням: чуть сильнее обычного бойца того же тира
HEROES = dict(
    hero_mag=dict(name='Маг', fam='sorcerer', kind='magic', snd=['firebolt', 'human', []], stats=[(42, 13, 1, 7, 6, 3, 3), (62, 20, 2, 8, 7, 3, 3), (88, 29, 4, 9, 8, 3, 3), (118, 40, 5, 10, 9, 4, 4), (150, 54, 7, 11, 10, 4, 4)]),
    hero_paladin=dict(name='Паладин', fam='church', kind='blade', snd=['heavy', 'armor', []], stats=[(58, 12, 4, 5, 4, 3, 1), (88, 18, 7, 6, 5, 3, 1), (126, 26, 10, 7, 5, 3, 1), (170, 36, 13, 7, 6, 4, 1), (220, 48, 17, 8, 7, 4, 1)]),
    hero_luchnik=dict(name='Лучница', fam='archer', kind='arrow', snd=['bow', 'human', []], stats=[(45, 13, 1, 8, 9, 3, 4), (66, 20, 2, 9, 11, 3, 4), (92, 29, 4, 10, 13, 4, 5), (122, 40, 5, 11, 15, 4, 5), (156, 53, 7, 12, 17, 4, 5)]),
    hero_skelet=dict(name='Скелет', fam='skeleton', kind='blade', snd=['boneaxe', 'bone', []], stats=[(50, 13, 2, 6, 6, 3, 1), (76, 20, 4, 7, 7, 3, 1), (108, 29, 7, 8, 8, 4, 1), (146, 40, 9, 9, 9, 4, 1), (190, 54, 12, 10, 10, 4, 1)]))
