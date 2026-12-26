"""Четыре героя игры: Маг, Паладин, Лучник, Скелет. Это не бойцы веток: у каждого свой вид, а свои ветки развития автор распишет позже.
Образец — портреты героев из 6.2.0: синее перо и золотой крест у Паладина, красное перо и золотой лук у Лучника."""
import math, sys
from pathlib import Path
_A = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(_A), str(_A / 'skeleton'), str(_A / 'spirit'), str(_A / 'sorcerer')]
import engine
from engine import Fighter
from kit import d, ramp, M, INK
from units import legs, face, beard, torso, skirt, belt, cape, pads, ring, burst, crown, feather, furcollar, chain, pouch
from archers import bow, shaft, quiver, scarf, vial, hoodback
from skeletons import Bones, legs as blegs, ribs, skull, blade, horn, flames, bonepads, tatter
from spirits import robe
from sorcerers import Warlock, crystal, rod, dart, witchhat
K = INK
M.update(hiron=ramp('14161f', '2b303f', '4a5266', '76819a', 'b4c0d2'), hsilver=ramp('4a5878', '8492b0', 'b8c6da', 'e0eaf4', 'ffffff'))


class Hero(Fighter):
    tall = True; tier = 1; skill = ''; dies = 'fall'; offfree = False


class Paladin(Hero):
    id, name = 'hero_paladin', 'Паладин'; kind = 'swing'
    size = 1.0; fat = 11; arm = 'sleeve'; aw = 8.4; sleeve = 'steel'; cuff = 'gold'; glove = 'steel'; hand = (49, 42); wa = 10; off = (12.5, 45); wlen = 28; swidth = 11; smear = 'aqua'
    cast = dict(hand=(50, 28), wa=-2, off=(10, 40), lean=-2, bob=-1)
    look = 'Глухой шлем с золотым крестом и большим синим пером, стальные латы, голубой плащ. Меч с камнем в рукояти, на щите белый крест.'

    def legs(self, a, p): legs(a, p, 'steel', 'steel', wide=6, w=7.4, cuff='gold')
    def back(self, a, p): cape(a, p, 'blue', 20, 59, trim='gold')
    def body(self, a, p):
        torso(a, 'steel', 12); skirt(a, p, 'blue', w=14, hem=56, trim='gold')
        a.S('white', 25, 34, 37, 34, 37.6, 52 + p.sway * .5, 31, 57, 24.4, 52 + p.sway * .5, vol=3); a.L('blue', 2.6, 31, 36, 31, 45, vol=0); a.L('blue', 2.6, 27, 39.4, 35, 39.4, vol=0)
        a.l('steel', 4, 1.2, 22.6, 36, 22, 43); belt(a, 47, 12, 'leath', 'gold'); pads(a, 'steel', 'gold', 1.15)
    def head(self, a, p):
        s = p.sway * 1.6
        a.S('blue', 27, 7, 30, -3, 22, -9 + s * .4, 11, -9 + s * .7, 2, -3 + s, -1, 6 + s, 1, 14 + s, 4, 7 + s, 10, 2 + s * .7, 18, 2 + s * .4, 23, 7, vol=4)
        a.l('aqua', 3, 1.6, 27, 0, 19, -5 + s * .5, 9, -3 + s * .8, 3, 4 + s); a.l('blue', 1, 1.2, 25, 3, 17, -1 + s * .5, 9, 0 + s * .8)
        a.S('hsilver', 16, 34, 15.6, 18, 20, 8, 30, 3.6, 41, 7, 46.4, 17, 46, 33, 39, 37.6, 24, 37.6, vol=4); a.l('white', 4, 1.8, 20, 18, 22, 11, 27, 7.4)
        a.P(K, 20, 21, 31, 22, 45.6, 20.4, 45.4, 25.6, 32, 27.4, 20.4, 26, vol=0, ink=False)
        if not (p.blink or p.hurt):
            for x in (26, 38.6): a.flat('aqua', 3, x - 2, 23, x + 2, 23, x + 1.8, 24.9, x - 1.8, 24.9); a.tone('white', 4, x - .5, 23.6)
        elif p.hurt: [a.l('aqua', 2, 1.2, x - 2, 24, x + 2, 24) for x in (26, 38.6)]
        a.L('gold', 3.4, 16, 18.4, 31, 17.6, 46.4, 17.4, vol=1); a.L('gold', 3.6, 33, 5.4, 33.4, 36.4, vol=1); a.l('glow', 4, 1, 32.4, 6, 32.8, 35); a.gem('aqua', 33.2, 18, 2.4)
        for x in (22, 25, 28, 37.6, 40.6, 43.4): a.l(K, 0, 1.1, x, 30, x, 33)
    def offhand(self, a, p):
        a.S('gold', -11, -12.6, 0, -15, 11, -12.6, 10.6, 3, 0, 15.6, -10.6, 3, vol=2); a.S('blue', -8.4, -10, 0, -12, 8.4, -10, 8, 2, 0, 12, -8, 2, vol=3)
        a.L('white', 3.4, 0, -8.6, 0, 7.6, vol=1); a.L('white', 3.4, -5.6, -2.4, 5.6, -2.4, vol=1); a.gem('aqua', 0, -2.4, 1.8)
    def weapon(self, a, p):
        a.L('leath', 3.4, 0, 6, 0, -3, vol=1); a.E('gold', 0, 8, 2.6, 2.6, vol=1)
        a.P('steel', -3.6, -5, 3.6, -5, 3.8, -22, 0, -29, -3.8, -22, vol=2); a.l('white', 4, 1.6, -2.2, -6, -2.4, -22, -.4, -26.6); a.l('aqua', 2, 1.2, .6, -7, .6, -21)
        a.S('gold', -8, -7, -6.6, -3, 0, -2.2, 6.6, -3, 8, -7, 3, -5.4, 0, -6.4, -3, -5.4, vol=1); a.gem('aqua', 0, -4, 2.2)
    def fx(self, a, p):
        if 3 <= p.f <= 8:
            x, y = p.hand; burst(a, x, y - 24, 8 + p.f, 'glow', 8, p.f * 12); a.E('white', x, y - 24, 3, 3, vol=0, ink=False)


class Mag(Warlock):
    tall = True
    id, name, tier, skill = 'hero_mag', 'Маг', 1, ''; sk = 'cast'; far = ()
    size = .95; fat = 11; sleeve = 'purp'; cuff = 'gold'; aw = 8.6; wlen = 31; smear = 'aqua'; offfree = False; glove = 'skin'; hand = (51, 42); off = (12.5, 43)
    look = 'Высокая фиолетовая шляпа с золотой луной, белая борода, звёздный плащ. Посох держит живой голубой камень, книга сама листает страницы.'

    def back(self, a, p): cape(a, p, 'navy', 20, 59, trim='gold'); [a.star(x + p.sway, y, 'glow', 1) for x, y in ((13, 50), (47, 52), (15, 40))]
    def body(self, a, p):
        robe(a, p, 'purp', 11.6, 15, 60, 'gold', 32, 4); a.P('navy', 27, 34, 35, 34, 36.6 + p.sway, 57, 25.6 + p.sway, 57, vol=2); a.l('gold', 3, 1.2, 27, 35, 25.8 + p.sway, 56); a.l('gold', 3, 1.2, 35, 35, 36.4 + p.sway, 56)
        belt(a, 47, 11.6, 'gold', 'aqua'); [a.star(x + p.sway * .7, y, 'glow', 1) for x, y in ((31, 53), (22, 53), (40, 52))]; vial(a, 22, 50, 'aqua', .7)
        a.S('gold', 17, 36, 22, 31.6, 31, 34.4, 40, 31.6, 45, 36, 38, 38, 31, 40, 24, 38, vol=2); a.gem('aqua', 31, 37, 2.4)
    def head(self, a, p):
        s = p.sway
        a.S('white', 18, 31, 18, 18, 42, 18, 44, 31, 40, 35, 22, 35, vol=2); face(a, p, 'skin', 'white')
        a.S('white', 21, 27, 25, 30, 31, 28.6, 37, 30, 42.4, 26.6, 43, 34, 39 + s, 43, 32 + s * 1.4, 50, 26 + s, 44, 21, 35, vol=4); a.S('white', 23.6, 29.4, 31, 27, 39.6, 29.2, 36, 32, 31, 30.4, 26.6, 32.2, vol=1)
        for x in (27, 31, 35.4): a.l('white', 1, 1.1, x, 34, x + s * .8, 42)
        a.S('purp', 20, 14, 22, 2, 27, -7, 35, -11 + s, 44, -9 + s * 1.6, 48, -2 + s * 2, 43, -4 + s * 1.4, 39, -2, 40, 6, 42.4, 14, vol=4)
        a.S('purp', 11, 18, 20, 11.6, 31, 10.4, 42, 11.4, 53, 17, 44, 20.4, 31, 18.4, 19, 21, vol=3); a.l('gold', 3, 1.8, 12.4, 18.6, 20, 20, 31, 17.6, 44, 19.4, 51.6, 17)
        a.S('gold', 20.6, 12.6, 31, 9.4, 42, 11.8, 41.4, 7.6, 31, 5.2, 21.4, 8.4, vol=1); ring(a, 31.4, 1, 4.6, 4.6, 'glow', 3, 2.6, (60, 300)); a.star(37, -3 + s, 'glow', 1); a.star(47, -2 + s * 2, 'glow', 2)
    def offhand(self, a, p):
        with a.at(0, -1, -10):
            a.P('wine', -11, -7, 0, -4.6, 11, -7, 11, 6, 0, 8.6, -11, 6, vol=2); a.P('paper', -9.4, -7.6, 0, -5, 0, 5.4, -9.4, 3.6, vol=1); a.P('paper', 9.4, -7.6, 0, -5, 0, 5.4, 9.4, 3.6, vol=1)
            [a.l('dusk', 1, 1, k * 7.4, y, k * 2.4, y + 1) for k in (-1, 1) for y in (-3.6, -.8, 2)]; a.S('gold', -1, -4, 1.4, -4, 1.4, 11, 0, 9.6, -1, 11, vol=0)
        self.palm(a) if False else None
    def weapon(self, a, p):
        rod(a, 23, 18, 'wood', 3.6, (-14, 5), 'gold'); q = p.sway
        for k in (-1, 1): a.S('gold', k * 1, -21, k * 8, -25, k * 9, -34, k * 5, -39, k * 6, -32, k * 4, -27, k * 1, -25, vol=1)
        a.P('aqua', 0, -42 - q, 4.6, -33 - q, 0, -25 - q, -4.6, -33 - q, vol=3); a.l('white', 4, 1.4, -1.4, -37 - q, -2, -32 - q); a.star(7, -40 + q, 'aqua', 1); a.star(-7, -37 - q, 'aqua', 1)
    def arrow(self, a, y0, y1=None): dart(a, 'aqua', y0, 17, 5.2)
    def fx(self, a, p):
        if 3 <= p.f <= 8:
            x, y = p.hand
            for i in range(6): u, v = d(i * 60 + p.f * 25); a.star(x + u * (8 + p.f), y - 32 + v * (8 + p.f), 'aqua', 2)
            ring(a, 31, 60, 14 + p.f, 5 + p.f * .3, 'aqua', 3, 1.8)


class Luchnik(Hero):
    id, name = 'hero_luchnik', 'Лучник'; kind = 'bow'; sk = 'cast'; far = ()
    size = .93; fat = 10; arm = 'sleeve'; aw = 8; sleeve = 'emer'; cuff = 'leath'; glove = 'leath'; hand = (54, 40); wa = 86; off = (13, 45); reach = 16; smear = 'lime'
    look = 'Зелёный капюшон, длинное красное перо с золотой пряжкой, плащ до земли. Большой золочёный лук со стальными рогами.'

    def legs(self, a, p): legs(a, p, 'brown', 'leath', wide=6, w=6.8, cuff='dgold')
    def back(self, a, p): cape(a, p, 'emer', 19, 59, trim='lime'); quiver(a, 13, 33, -26 + p.sway, 'leath', 'gold', ('red', 'white', 'red'), 1.12)
    def body(self, a, p):
        torso(a, 'emer', 11.4); skirt(a, p, 'emer', w=14, hem=56, open_=3, trim='lime'); a.S('leath', 22, 34, 40, 34, 38.4, 46, 31, 49, 23.6, 46, vol=3); a.l('dgold', 3, 1.4, 23.6, 45.6, 31, 48.6, 38.4, 45.6)
        a.l('leath', 0, 3.4, 20, 34, 41, 46); a.l('dgold', 3, 1.4, 20.4, 33.6, 41, 45.4); belt(a, 48, 11.4, 'leath', 'gold'); pouch(a, 22.6, 51, .8, mark=False); pads(a, 'leath', 'dgold', .95)
    def head(self, a, p):
        s = p.sway
        with a.at(20, 10, 0): feather(a, 0, 0, 26, 'red', 1.05, s)
        a.S('emer', 13.6, 35, 13, 20, 18, 9.4, 29, 4, 40, 7, 46.6, 17, 47, 31, 41, 38, 23, 38.6, vol=4); a.S('emer', 17, 13, 9, 13 + s * .5, 4, 20 + s, 10, 21 + s * .4, 14.6, 23, vol=2)
        a.S(K, 19, 27, 21.6, 18.4, 31, 14.6, 41.6, 17.4, 45, 26, 42, 33.6, 31, 36.4, 22, 34.4, vol=0, ink=False)
        with a.at(1, 1): face(a, p, 'skin', 'ginger')
        a.S('ginger', 21, 22, 23, 17, 32, 15.4, 42, 17.6, 44, 22, 38, 19.6, 33, 22.4, 28, 19.6, vol=2); a.l('emer', 3, 1.8, 17.4, 30, 18.4, 20, 24, 14.4, 32, 12.6, 41, 15, 45, 21)
        a.S('emer', 21, 33, 31, 35, 43, 32.6, 41, 38.6, 31, 41, 22, 39, vol=2); a.E('gold', 21.6, 11.4, 3.4, 3.4, vol=1); a.gem('ruby', 21.6, 11.4, 1.8)
    def weapon(self, a, p):
        bow(a, p, 24, 9.4, 'gold', 4.2, 3, 'leath'); L = 24 * (1 - .13 * p.draw)
        for s in (-1, 1): a.P('steel', s * (L - 5), 4.4, s * (L + 1), 6.4, s * (L + 3), .6, s * (L - 1), 2.6, vol=1)
        a.gem('ruby', 0, -.4, 2.2)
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
    size = 1.0; aw = 8; wlen = 28; swidth = 11; smear = 'soul'; hand = (48, 42); wa = 10; off = (13, 44)
    cast = dict(hand=(50, 28), wa=-2, off=(9, 34), lean=-2, bob=-1)
    look = 'Мёртвый князь: корона вросла в череп, глаза горят зелёным. Рваный тёмный плащ, меч с холодным огнём, на щите чужой череп.'

    def legs(self, a, p): blegs(a, p, 'bone', w=3.8, plate='hiron')
    def back(self, a, p): tatter(a, p, 'night', 20, 59, trim='soul', n=6)
    def body(self, a, p):
        ribs(a, p, glow='soul'); a.S('hiron', 19, 34, 28, 31.4, 30, 39, 27.4, 46, 21, 44, vol=3); a.S('hiron', 43, 34, 34, 31.4, 32, 39, 34.6, 46, 41, 44, vol=3); a.l('dgold', 3, 1.4, 28.6, 32, 30.4, 39, 27.6, 45.6); a.l('dgold', 3, 1.4, 33.4, 32, 31.6, 39, 34.4, 45.6)
        a.E('soul', 31, 38.6, 2.4, 3, vol=1); belt(a, 48, 11, 'leath', 'dgold'); a.P('night', 23, 49.6, 39, 49.6, 38 + p.sway, 58, 34 + p.sway, 54.6, 29 + p.sway, 59, 24, 55, vol=2); a.l('soul', 2, 1.2, 38 + p.sway, 57, 34 + p.sway, 54, 29 + p.sway, 58, 24, 54.6)
        bonepads(a, 'hiron', 1.05, 2)
    def head(self, a, p):
        a.S('night', 14.6, 36, 14, 20, 20, 9, 31, 5, 42, 8, 48, 19, 47.6, 34, 40, 38, 23, 38.6, vol=3); skull(a, p, 'soul', big=1.02, crack=True)
        a.P('dgold', 17, 13.4, 14.6, 1, 22, 6.4, 25.4, -4, 31.4, 5, 37.6, -4.6, 40.4, 6, 48, .6, 45.4, 13, 38, 10.8, 31, 10.4, 24, 11.6, vol=3); a.l('gold', 4, 1.2, 18, 12, 24, 10.4, 31, 9.4, 38, 9.6, 45, 11.6)
        a.gem('soul', 31.4, 7.4, 2.2); a.gem('ruby', 22, 9, 1.4); a.gem('ruby', 41, 8.6, 1.4)
    def offhand(self, a, p):
        a.S('hiron', -11, -11, 0, -14, 11, -11, 11, 4, 0, 14, -11, 4, vol=3); a.l('dgold', 3, 1.8, -10, -10, 0, -13, 10, -10, 10, 3.6, 0, 13, -10, 3.6, -10, -10)
        a.S('bone', -6, -5, 0, -8, 6, -5, 6, 0, 3.4, 3, 3, 7, -3, 7, -3.4, 3, -6, 0, vol=2)
        for x in (-2.8, 2.8): a.E(K, x, -1.6, 1.8, 2, vol=0, ink=False); a.tone('soul', 4, x - .4, -1.8)
        [a.l('bone', 0, 1, x, 4.4, x, 7) for x in (-1.4, 1)]
    def weapon(self, a, p):
        a.L('leath', 3.4, 0, 6, 0, -3, vol=1); a.gem('soul', 0, 8, 2.4)
        a.P('black', -4, -5, 4, -5, 4.6, -20, 1.4, -30, -3.4, -23, vol=2); a.l('steel', 3, 1.2, -3.2, -7, -3, -22, 1, -28); a.l('soul', 3, 2, .4, -8, .6, -24); a.flat(K, 0, 5, -12, 2.6, -13, 5, -15)
        a.S('bone', -9, -9, -7, -3.4, 0, -4.8, 7, -3.4, 9, -9, 4, -5.8, 0, -7.4, -4, -5.8, vol=1)
        for y, k in ((-14, 1), (-21, -1), (-27, 1)): a.S('soul', k * 3, y + 2, k * (5.6 + p.sway * .5), y - 3, k * 1.6, y - 1, vol=0, ink=False, lift=1)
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
    hero_luchnik=dict(name='Лучник', fam='archer', kind='arrow', snd=['bow', 'human', []], stats=[(45, 13, 1, 8, 9, 3, 4), (66, 20, 2, 9, 11, 3, 4), (92, 29, 4, 10, 13, 4, 5), (122, 40, 5, 11, 15, 4, 5), (156, 53, 7, 12, 17, 4, 5)]),
    hero_skelet=dict(name='Скелет', fam='skeleton', kind='blade', snd=['boneaxe', 'bone', []], stats=[(50, 13, 2, 6, 6, 3, 1), (76, 20, 4, 7, 7, 3, 1), (108, 29, 7, 8, 8, 4, 1), (146, 40, 9, 9, 9, 4, 1), (190, 54, 12, 10, 10, 4, 1)]))
