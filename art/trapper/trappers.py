"""Ловцы из ветки Пастуха: шестеро, кто ставит силки, капканы и сети. Сами ловушки рисует traps.py"""
import math, sys
from pathlib import Path
_A = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(_A), str(_A / 'skeleton'), str(_A / 'spirit'), str(_A / 'sorcerer'), str(_A / 'trapper')]
import engine, bows
from engine import Fighter
from kit import d, ramp, M, INK, N
from units import face, beard, lip, torso, skirt, belt, cape, pads, furcollar, pouch, feather, burst, ring, legs, chain
from archers import scarf, mask, hoodback, paw
from sorcerers import send
import traps
K = INK
M.update(antler=ramp('5a3c30', '946a48', 'cca470', 'ecd09c', 'fff2cc'), moss=ramp('1c2c24', '36503a', '5c7c48', '8cac5c', 'c4d88c'))


def folded(a, y0, kind, s=1):
    """сложенная ловушка в руке и в полёте"""
    with a.at(0, y0 + 10, 0, s):
        if kind == 'silok': ring(a, 0, 0, 7, 8, 'rope', 1, 3.4); ring(a, 0, 0, 7, 8, 'rope', 3, 1.8); a.L('rope', 2, 0, 8, 2, 14, vol=0)
        elif kind == 'set': a.S('rope', -7, -5, 0, -10, 7, -5, 8, 4, 0, 9, -8, 4, vol=2); [a.l('rope', 0, 1, *q) for q in ((-6, -6, 6, 6), (6, -6, -6, 6), (0, -9, 0, 8), (-8, 0, 8, 0))]; [a.E('iron', x, y, 2, 2, vol=1) for x, y in ((-8, 6), (0, 10), (8, 6))]
        else:
            m, w, t = dict(kapkan=('iron', 8, 'iron'), rossyp=('green', 7, 'green'), zhelezny=('steel', 9, 'steel'), titan=('titan', 11, 'bone'))[kind]
            for i in range(4): a.P(t, -w * .7 + i * w * .47 - 1.4, -4, -w * .7 + i * w * .47 + 1.4, -4, -w * .7 + i * w * .47, -9 - (kind == 'titan') * 3, vol=0, lift=1)
            a.S(m, -w, -2, -w * .6, -6, w * .6, -6, w, -2, w * .6, 1, -w * .6, 1, vol=2); a.S(m, -w, 1, w, 1, w * .6, 5, -w * .6, 5, vol=2); a.E('gold' if kind in ('titan', 'zhelezny') else 'rusty', -w, 0, 2.6, 2.6, vol=1); a.E('gold' if kind in ('titan', 'zhelezny') else 'rusty', w, 0, 2.6, 2.6, vol=1)


class Lovets(Fighter):
    dies = 'fall'; fat = 10; size = .95; kind = 'throw'; sk = 'shot'; far = (2,); land = 7; sleeve = 'leath'; glove = 'skin'; cuff = 'fur'; aw = 7.4; smear = 'linen'; hand = (49, 40); wa = 12; off = (13, 41); alen = 24; muzzle = 2; offfree = True; swidth = 5; wlen = 18
    trap = 'kapkan'; tk = 1; n = 1
    def legs(self, a, p): legs(a, p, 'leath', 'dfur', wide=5.8, w=6.6)
    def tool(self, a, y): pass
    def weapon(self, a, p):
        if p.pose == 'skill': folded(a, -14, self.trap, self.tk)
        else: self.tool(a, -self.alen * .62)
    def arrow(self, a, y0, y1=None): self.tool(a, y0)
    def fx(self, a, p):
        X = bows.tx(self); f = p.f - 7; two = self.n > 1
        def fly(a, y):
            for i in range(self.n):
                with a.at((i - (self.n - 1) / 2) * 15, abs(i) * 5): folded(a, y, self.trap, self.tk * 1.1)
        send(a, p, self, fly, 20)
        if p.cast != 1 and f >= 0:                              # упал, раскрылся, пыль осела
            h = (9, 0, 0)[min(2, f)]; traps.KINDS[self.trap](a, X, 60 - h, 0)
            f < 3 and [a.E('dfur', X + k * (17 + f * 6), 60 - f * 2, 4 - f, 3 - f * .7, vol=1, ink=False, lift=1) for k in (-1, 1)]; f == 1 and burst(a, X, 52, 22, 'glow', 9, 8, 1.6)


class Zverolov(Lovets):
    id, name, tier, skill = 'lov_zverolov', 'Зверолов', 1, 'Силок'; size = .92; trap = 'silok'; tk = .9; sleeve = 'linen'; cuff = 'leath'; swidth = 5
    look = 'Шапка из енота с хвостом, через плечо моток верёвки, за поясом колышки. Зайцы его знают и обходят, поэтому он ставит петли там, где их не ждут.'
    def body(self, a, p):
        torso(a, 'linen', 10.8); a.S('leath', 20, 34, 27, 32, 29, 48, 20, 51, vol=3); a.S('leath', 41, 34, 35, 32, 33, 48, 41, 51, vol=3); [a.l('fur', 3, 2, x, 50, x + 7, 49) for x in (20, 34)]; belt(a, 46.6, 10.8, 'leath', 'dgold')
        ring(a, 30, 41, 9.4, 8, 'rope', 1, 4.4); ring(a, 30, 40.4, 9.4, 8, 'rope', 3, 2.4); [a.P('wood', x, 48, x + 3, 48, x + 1.6, 57, vol=1) for x in (36, 40)]
    def head(self, a, p):
        a.S('hair', 18, 30, 18, 17, 43, 17, 43, 28, vol=1); face(a, p, 'skin', 'hair'); s = p.sway; a.S('dfur', 20, 17, 12, 17 + s, 7, 26 + s, 9, 36 + s * 1.4, 14, 33 + s, 14, 25 + s, 21, 22, vol=2); [a.l('coal', 1, 2.6, *q) for q in ((8, 27 + s, 14, 28 + s), (8, 32 + s * 1.2, 13, 32 + s))]
        a.S('dfur', 17, 21, 19, 9, 30, 4, 42, 9, 45, 20, 31, 17, vol=4); a.S('fur', 17, 22, 30, 16, 45, 19, 45, 22, 31, 19.6, 18, 25, vol=2); a.E('coal', 27, 12, 2, 1.6, vol=0); a.E('coal', 35, 12, 2, 1.6, vol=0); a.E('coal', 31, 14.6, 1.6, 1.2, vol=0); [a.P('dfur', x - 3, 8, x, 3, x + 3, 8, vol=1) for x in (23, 39)]
    def tool(self, a, y): a.L('wood', 2.2, 0, y + 6, 0, y + 26, vol=1); a.P('steel', -2.6, y + 7, 0, y, 2.6, y + 7, vol=1); a.L('leath', 2.6, 0, y + 8, 0, y + 10, vol=0); a.P('white', -2.6, y + 25, 0, y + 21, 2.6, y + 25, vol=0)


class Kapkanshchik(Lovets):
    id, name, tier, skill = 'lov_kapkanshchik', 'Капканщик', 2, 'Капкан'; size = .95; trap = 'kapkan'; tk = .9; sleeve = 'brown'; cuff = 'dfur'; glove = 'leath'; aw = 8
    look = 'Меховой воротник, войлочная шляпа, за спиной связка капканов. Двух пальцев на левой не хватает: первый капкан он испытывал сам.'
    def back(self, a, p):
        a.S('leath', 12, 29, 48, 29, 46, 53, 15, 53, vol=3)
        for x, q in ((11, -34), (47, 32)):
            with a.at(x, 28 + p.sway * .5, q): folded(a, -10, 'kapkan', .92)
    def body(self, a, p): torso(a, 'brown', 11.6); skirt(a, p, 'brown', w=14, hem=54, trim='dfur'); [a.l('dgold', 3, 1.3, 27, y, 35, y) for y in (39, 43)]; belt(a, 47, 12, 'leath', 'steel'); chain(a, 21, 49, 39, 49, 'silver'); furcollar(a, 'dfur', 15, 34, 4.8)
    def head(self, a, p): a.S('hair', 18, 31, 18, 17, 43, 17, 44, 30, vol=1); face(a, p, 'tan', 'hair', evil=True); beard(a, 'hair', 1); lip(a, p, 'tan'); a.S('olive', 9, 20, 19, 14, 31, 15, 43, 13, 53, 18, 44, 21.6, 31, 19, 18, 23, vol=2); a.S('olive', 20, 16, 22, 6, 31, 3, 40, 6, 42, 15, 31, 14, vol=3); a.l('leath', 2, 2.4, 21, 14.6, 31, 12, 41, 14); [a.P('white', x, 14, x + 3, 13.6, x + 1.6, 19, vol=0) for x in (25, 30, 35)]
    def tool(self, a, y): a.L('wood', 2.8, 0, y + 3, 0, y + 25, vol=1); a.S('steel', -1, y + 1, 5, y - 1, 9, y + 3, 9, y + 9, 5, y + 9, -1, y + 8, vol=2); a.l('white', 4, 1, 8.4, y + 2.6, 8.4, y + 8.6); a.R('steel', -3, y + 2, 3, 5, vol=1)


class Brakoner(Lovets):
    id, name, tier, skill = 'lov_brakoner', 'Браконьер', 3, 'Россыпь капканов'; size = .95; trap = 'rossyp'; tk = .92; n = 2; sleeve = 'moss'; cuff = 'leath'; glove = 'leath'; aw = 8.4
    look = 'Весь в листьях и мхе, лицо измазано углём, на поясе шкурки. Лесник видел его один раз и до сих пор думает, что это был куст.'
    def back(self, a, p):
        cape(a, p, 'moss', 19, 58); s = p.sway; [traps.leaf(a, x + s * (y > 45), y, q, m, 1.2) for x, y, q, m in ((12, 40, 60, 'green'), (50, 41, -60, 'olive'), (9, 50, 40, 'olive'), (52, 51, -30, 'green'), (15, 57, 20, 'ginger'), (46, 58, -20, 'olive'))]
    def body(self, a, p): torso(a, 'moss', 11.8); skirt(a, p, 'moss', w=14, hem=55); [traps.leaf(a, x, y, q, m) for x, y, q, m in ((23, 38, 30, 'green'), (38, 40, -30, 'olive'), (24, 52, 80, 'olive'), (31, 54, 95, 'green'), (38, 52, 100, 'ginger'))]; a.l('leath', 2, 3.6, 22, 34, 39, 47); belt(a, 47, 12, 'leath', 'dgold'); a.S('ginger', 19, 48, 24, 48, 24, 55, 21, 60 + p.sway, 18, 55, vol=2); a.S('fur', 38, 48, 43, 48, 43, 54, 40, 59 + p.sway, 38, 54, vol=2)
    def head(self, a, p):
        a.S('moss', 12, 37, 12, 19, 20, 8, 31, 4, 42, 8, 50, 19, 48, 36, 39, 39, 23, 39, vol=4); a.S(K, 19, 30, 21, 19, 31, 15, 42, 19, 44, 30, 38, 36, 25, 36, vol=0, ink=False); face(a, p, 'tan', 'coal', evil=True); [a.l('coal', 0, 2, x, 27, x + 3, 29) for x in (22, 37)]; a.S('moss', 22, 31, 32, 30, 41, 30.6, 39, 36, 32, 38, 25, 36, vol=2)
        [traps.leaf(a, x, y, q, m, 1.25) for x, y, q, m in ((15, 17, -60, 'green'), (20, 9, -40, 'olive'), (27, 4, -70, 'green'), (35, 3, -110, 'ginger'), (42, 8, -140, 'olive'), (47, 17, -120, 'green'))]; [a.L('wood', 2, *q, vol=1) for q in ((26, 5, 22, -1, 17, -3), (22, 0, 25, -4), (38, 5, 43, 0, 48, -2), (43, 0, 41, -4))]
    def tool(self, a, y): a.L('leath', 3, 0, y + 14, 0, y + 24, vol=1); a.S('steel', -2.6, y + 14, -3.4, y + 6, 1, y, 3, y + 6, 2.6, y + 14, vol=2); a.l('white', 4, 1, -1, y + 12, 0, y + 3); a.L('dgold', 2.2, -4, y + 14, 4, y + 14, vol=0)


class Setochnik(Lovets):
    id, name, tier, skill = 'lov_setochnik', 'Сеточник', 4, 'Сеть'; size = .96; trap = 'set'; tk = 1.05; sleeve = 'tan'; cuff = 'gold'; glove = 'tan'; aw = 9; alen = 34; hand = (51, 40); wa = 8
    look = 'Чемпион арены: бронзовый наплечник, шлем с рыбьим гребнем, трезубец и сеть с грузами. Поймал однажды кита. Кит до сих пор обижен.'
    def back(self, a, p): s = p.sway; a.S('aqua', 18, 33, 44, 33, 49 + s, 48, 45 + s, 60, 31 + s, 56, 17 + s, 60, 13 + s, 48, vol=3); traps.netmesh(a, 16, 57 + s * .4, 11, 22, 0, 0, tw=.6)
    def legs(self, a, p): legs(a, p, 'tan', 'gold', wide=6.4, w=7.6, cuff='gold')
    def body(self, a, p): torso(a, 'tan', 12.6); [a.l('tan', 1, 1.3, *q) for q in ((23, 41, 30, 42, 38, 41), (31, 35, 31, 46))]; skirt(a, p, 'teal', w=14, hem=55, trim='gold'); a.S('gold', 34, 37, 36, 29, 44, 27, 51, 31, 51, 39, 42, 41, vol=3); [a.l('gold', 1, 1.3, 37, y, 50, y + 1) for y in (32, 36)]; a.l('leath', 2, 3.6, 38, 34, 22, 46); belt(a, 47, 12.6, 'gold', 'aqua', 5); a.E('gold', 28, 41, 3, 3, vol=1); [a.P('gold', x, 50, x + 4, 50, x + 3 + p.sway * .5, 57, x + 1 + p.sway * .5, 57, vol=1) for x in (22, 27, 32, 37)]
    def head(self, a, p):
        face(a, p, 'tan', 'hair', evil=True, glow='aqua'); beard(a, 'hair', 2); lip(a, p, 'tan'); a.S('dgold', 16, 30, 16, 15, 24, 7, 38, 7, 46, 15, 45, 29, 41, 31, 39.6, 23, 32, 20.6, 22.6, 23, 21, 31, vol=4); [a.tone('gold', 1, x, y) for x, y in ((19, 26), (43, 26), (19, 30), (43, 30))]
        for i, (x, h) in enumerate(((18, 4), (23, 8), (29, 11), (35, 10), (41, 7), (45, 4))): a.S('aqua', x - 3.4, 13 - (3 - abs(i - 2.5)) * 1.6, x + 3.4, 13 - (3 - abs(i - 2.5)) * 1.6, x + 1 - p.sway * .5, 11 - h, vol=1)
        a.S('gold', 16, 15, 31, 6.6, 46, 15, 45, 18, 31, 10.4, 17, 18, vol=1); a.gem('ruby', 31, 10, 2); a.P('gold', 30, 18, 34, 18, 32.4, 28, vol=1)
    def tool(self, a, y): a.L('wood', 3, 0, y + 12, 0, y + 36, vol=1); a.S('gold', -7, y + 6, -5, y + 11, 0, y + 13, 5, y + 11, 7, y + 6, 8, y + 12, 0, y + 16, -8, y + 12, vol=1); [a.P('steel', x - 1.6, y + 10, x + 1.6, y + 10, x, y - (x == 0) * 3, vol=1) for x in (-6.4, 0, 6.4)]; a.L('aqua', 2.6, -1, y + 18, 3, y + 24, vol=0)
    def offhand(self, a, p): a.S('rope', -6, -3, 5, -4, 7, 6, 2, 14 + p.sway, -7, 10, vol=2); [a.l('rope', 0, 1, *q) for q in ((-5, -2, 4, 11), (5, -2, -5, 9), (-6, 4, 6, 3))]; [a.E('iron', x, y, 2, 2, vol=1) for x, y in ((-7, 11), (1, 14 + p.sway), (7, 7))]; self.palm(a)
    def fx(self, a, p):
        X = bows.tx(self); f = p.f - 7
        def fly(a, y):                                          # сеть раскрывается на лету, грузики впереди
            [a.l('rope', 1, 2.4, x * .3, y + 24, x, y + 3) for x in (-15, -8, 0, 8, 15)]; [a.l('rope', 3, 1.2, x * .3, y + 24, x, y + 3) for x in (-15, -8, 0, 8, 15)]; [a.l('rope', 3, 1.6, -w, y + h, 0, y + h - 3, w, y + h) for w, h in ((14, 6), (11, 12), (7, 18))]; [a.E('iron', x, y + 2 + abs(x) * .16, 2.6, 2.6, vol=1) for x in (-15, -8, 0, 8, 15)]
        send(a, p, self, fly, 26)
        if p.cast != 1 and f >= 0: traps.set_(a, X, 60, (.7, 1, 1)[min(2, f)]); f < 2 and burst(a, X, 34, 27 + f * 4, 'rope', 9, f * 12, 1.8)


M['ash_'] = ramp('343848', '5a6074', '8c92a4', 'bcc2cc', 'eceef0')      # волчий мех


def openjaw(a, r, y=.86, n=4, tooth=.56):
    """раскрытый железный капкан: зубастая пасть из двух толстых дуг на шарнирах"""
    h = r * y; a.E('coal', 0, 0, r, h, vol=0, lift=-2)
    for z in (-1, 1):                                           # зубья сверху и снизу стоят вперебежку, как в пасти
        for i in range(n):
            x = ((i + .5) / n * 2 - 1) * r * .86 + (r * .1 if z > 0 else -r * .1); e = z * h * math.sqrt(max(0, 1 - (x / r) ** 2)); w = r * .23; a.P('silver', x - w, e, x + w, e, x * .8, e - z * r * tooth, vol=0, ink=False, lift=2 if z > 0 else 1); a.l('silver', 1, 1, x + w, e, x * .8, e - z * r * tooth)
        a.L('steel', 4, *[c for q in range(-80, 81, 10) for c in (d(q + (180 if z > 0 else 0))[0] * r, d(q + (180 if z > 0 else 0))[1] * h)], vol=1)
    for k in (-1, 1): a.E('gold', k * r, 0, 3, 3, vol=1); a.tone(K, 0, k * r, 0)


class Zhelezny(Lovets):
    id, name, tier, skill = 'lov_zhelezny', 'Железный капкан', 3, 'Железный капкан'; size = .98; trap = 'zhelezny'; tk = 1; sleeve = 'ash_'; cuff = 'steel'; glove = 'leath'; aw = 9.4; alen = 26; offfree = False; off = (14, 43); hand = (48.4, 42); wa = 4
    look = 'Тот же капканщик, только шапку сменил на железную, а куртку на волчий мех. Капкан носит перед собой, как щит: сам сковал, сам наточил, сам и кормит.'
    def wind(self, k):
        """на замахе кулак уходит к плечу, а не на лицо"""
        x, y = k['hand']
        if k['f'] < (4 if k['pose'] == 'skill' else 3) and 22 < x < 47 and y < 40: k['hand'] = (x + (48 - x) * (.6 if k['f'] == 0 else 1), y)
    def tweak(self, k):
        """берёт капкан двумя руками, поднимает над шляпой и бросает"""
        f = k['f']; k['behind'] = False
        if f < 5: x, y = ((29, 42), (29, 9), (29, 3), (28, 2), (36, 8))[f]; k.update(hand=(x + 12, y), off=(x - 12, y), away=f > 1, wa=0)
    def legs(self, a, p): legs(a, p, 'leath', 'iron', wide=6.6, w=8.4, cuff='ash_')
    def back(self, a, p):
        s = p.sway; a.P('ash_', 14, 33, 46, 33, 50 + s, 50, 47 + s, 57, 42 + s, 53, 38 + s, 59, 32 + s, 54, 26 + s, 59, 21 + s, 53, 16 + s, 58, 11 + s, 50, vol=3)      # волчья шкура за спиной
    def body(self, a, p):
        torso(a, 'iron', 13); a.l('iron', 3, 1.4, 20, 41, 31, 43, 41, 41); [a.tone('silver', 4, x, y) for x, y in ((22, 38), (39, 38), (22, 44), (39, 44))]; skirt(a, p, 'leath', w=14.6, hem=55, trim='steel'); chain(a, 40, 34, 24, 47, 'silver'); belt(a, 48, 13, 'leath', 'gold', 4)
        [a.S('iron', 31 + k * 9, 37, 31 + k * 11, 31, 31 + k * 18, 30.6, 31 + k * 22, 36, 31 + k * 20, 40, 31 + k * 13, 40, vol=3) for k in (-1, 1)]; [a.tone('silver', 4, 31 + k * 18, 37) for k in (-1, 1)]; furcollar(a, 'ash_', 15.6, 34.6, 5)
    def head(self, a, p):
        a.S('hair', 17, 33, 17, 17, 44, 17, 45, 32, vol=1); face(a, p, 'tan', 'hair', evil=True); beard(a, 'hair', 3); [a.l('ash_', 3, 1.6, *q) for q in ((27, 32, 28, 36.4), (31.4, 34, 31.6, 41), (36.4, 32, 35.4, 36.4))]; lip(a, p, 'tan'); a.l('tan', 0, 1.2, 39.6, 26.4, 40.6, 29)      # седина в бороде, шрам
        a.S('iron', 6.4, 21, 18, 14, 31, 15, 44, 13, 56, 19, 45, 22.4, 31, 19.6, 18, 23.6, vol=2); a.S('iron', 19, 16, 20.6, 7, 31, 2.6, 41, 7, 43, 15.4, 31, 14.4, vol=4); a.l('iron', 1, 1.4, 31.4, 4, 31.6, 13); a.L('gold', 2.4, 20, 14.4, 31, 12.4, 42, 14, vol=1); [a.P('silver', x - 2, 15.6 - (x > 25) * .6, x + 2, 15.4 - (x > 25) * .6, x, 21.4, vol=0, lift=1) for x in (24.6, 31, 37.4)]      # железная шляпа с зубьями
    def hold(self, a, p): return p.pose == 'skill' and p.f < 9
    def weapon(self, a, p):
        if self.hold(a, p):
            with a.at(-12, -2, -p.wa): openjaw(a, 13)
        else: self.tool(a, -14)
    def tool(self, a, y):
        """малый капкан на цепи: летит раскрытой пастью вперёд"""
        [a.E('iron', (i % 2) * .8 - .4, y + 17 + i * 3, 1.9 if i % 2 else 1.4, 1.4 if i % 2 else 1.9, vol=0, lift=1 + i % 2) for i in range(4)]
        a.S('coal', 0, y + 14, -7, y + 7, -5, y, 0, y + 5, 5, y, 7, y + 7, vol=0, lift=-2)
        for k in (-1, 1):
            [a.P('silver', k * x - ux, yy - uy, k * x + ux, yy + uy, k * tx, ty, vol=0, lift=1) for x, yy, ux, uy, tx, ty in ((7.4, y + 1, 0, 2, 1.6, y + .6), (7.4, y + 6, 0, 2, 1.4, y + 6))]; a.L('steel', 3.6, k * 1, y + 13.4, k * 6, y + 11, k * 8.4, y + 6, k * 7.4, y + .6, k * 4.6, y - 3, vol=1)
        a.E('gold', 0, y + 13.6, 2.8, 2.8, vol=1)
    def offhand(self, a, p):
        if self.hold(a, p): self.palm(a); return
        with a.at(-2, 0, -14 + p.sway): openjaw(a, 12)
        a.E(self.glove, 1, -10, 3.2, 3, vol=2)
    def fx(self, a, p):
        send(a, p, self, lambda a, y: openjaw_at(a, y + 12, p.f * 70), 22); q = p.cast; f = p.f - 7
        q != 1 and f >= 0 and Lovets.fx(self, a, p)


def openjaw_at(a, y, q):
    with a.at(0, y, q): openjaw(a, 11.4)


def links_(a, y): [a.E('iron', 0, y + 17 + i * 3, 1.8 if i % 2 else 1.2, 1.2 if i % 2 else 1.8, vol=0, lift=i % 2) for i in range(4)]


class UbiytsaTitanov(Lovets):
    id, name, tier, skill = 'lov_titanov', 'Убийца титанов', 4, 'Капкан на титана'; size = .98; trap = 'titan'; tk = 1; sleeve = 'titan'; cuff = 'bone'; glove = 'leath'; aw = 9.4; alen = 56; hand = (53, 42); wa = 14; swidth = 8; tall = True
    look = 'Шлем из черепа великана, рёбра титана вместо кирасы, гарпун выше хозяина, с наконечником из драконьего клыка. Всё, что крупнее лошади, он называет «дичь».'
    def back(self, a, p): cape(a, p, 'titan', 21, 60, trim='gold'); s = p.sway; [a.S('bone', 31 + k * 15, 34, 31 + k * 25, 28, 31 + k * 28, 15, 31 + k * 22, 24, 31 + k * 13, 28, vol=2) for k in (-1, 1)]
    def legs(self, a, p): legs(a, p, 'titan', 'dfur', wide=6.4, w=8, cuff='bone')
    def body(self, a, p): torso(a, 'titan', 13); [a.S('bone', 31 + k * 2, y, 31 + k * 8, y - 2.4, 31 + k * 12.6, y + 1, 31 + k * 8, y + .6, 31 + k * 2, y + 2.8, vol=1) for k in (-1, 1) for y in (36, 40.4, 44.8)]; a.L('bone', 3, 31, 34, 31, 47, vol=1); skirt(a, p, 'dfur', w=15, hem=56); belt(a, 48.6, 13, 'leath', 'gold', 5); a.gem('glow', 31, 48.6, 2); furcollar(a, 'dfur', 16, 34, 4.6)
    def head(self, a, p):
        face(a, p, 'tan', 'coal', evil=True, glow='glow'); beard(a, 'coal', 1); lip(a, p, 'tan')
        for k in (-1, 1): a.S('antler', 31 + k * 12, 12, 31 + k * 20, 10, 31 + k * 26, 3, 31 + k * 25, -2, 31 + k * 30, 3, 31 + k * 27, 14, 31 + k * 14, 19, vol=3); [a.l('antler', 1, 1.4, 31 + k * x, y, 31 + k * (x + 2), y + 5) for x, y in ((18, 10.6), (22, 8))]
        a.S('bone', 14, 24, 15, 11, 23, 3, 39, 3, 47, 11, 48, 23, 43, 26, 38, 20, 34, 22, 31, 19, 28, 22, 24, 20, 19, 27, vol=4); [a.S(K, x - 4, 12, x, 8.6, x + 4, 12, x + 1, 16, x - 2, 16, vol=0, ink=False) for x in (24, 38)]; [a.E('glow', x, 12.6, 1.6, 1.6, vol=0, ink=False, lift=1) for x in (24, 38)]; a.P(K, 31, 14, 32.6, 17, 29.4, 17, vol=0, ink=False); [a.P('bone', x - 1.8, 20, x + 1.8, 20, x, 26, vol=1) for x in (21, 41)]; a.l('bone', 1, 1.2, 33, 4, 31, 8, 34, 10)
    def tool(self, a, y): a.L('wood', 4.2, 0, y + 18, 0, y + 60, vol=1); [a.S('bone', k * 2, y + 21, k * 8, y + 19, k * 11.6, y + 25, k * 10, y + 14, k * 5, y + 11, vol=1) for k in (-1, 1)]; a.S('bone', -3, y + 20, -6.4, y + 12, -5, y + 3, 0, y - 8, 5, y + 3, 6.4, y + 12, 3, y + 20, vol=3); a.l('glow', 3, 1.8, 0, y - 2, 0, y + 14); a.l('bone', 4, 1.2, -2.4, y - 1, -4.4, y + 8); a.L('gold', 5, 0, y + 20, 0, y + 25, vol=1); [a.L('rope', 2.2, -2, v, 2, v + 3, vol=0) for v in (y + 29, y + 33, y + 37)]; a.P('gold', -2.2, y + 59, 2.2, y + 59, 0, y + 65, vol=1)


ALL = [Zverolov, Kapkanshchik, Brakoner, Setochnik, Zhelezny, UbiytsaTitanov]
LINES = [['Силки и сети', 'lov_zverolov lov_kapkanshchik lov_brakoner lov_setochnik'], ['Железные капканы', 'lov_zhelezny lov_titanov']]
PARENT = dict(lov_kapkanshchik='lov_zverolov', lov_brakoner='lov_kapkanshchik', lov_setochnik='lov_brakoner', lov_zhelezny='lov_kapkanshchik', lov_titanov='lov_zhelezny')
TITLE, START = 'Ловцы', 'lov_zverolov'
