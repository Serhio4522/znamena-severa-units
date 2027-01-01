"""Бойцы богов, предложение от 01.01.2027: страж, провидица, грифон из чертогов за Олимпом, с ними кузнец и горгона. 02.01.2027: все движения готовы, ветка «Боги» есть в игре и на странице теста. Листы собирает branch.py gods, криты и движения способностей — folk/crits_zzgods.py.
python -B gods.py — портреты для схемы (страницы 28–32) в pics и pics.json. python -B gods.py лист.png — все на одном листе, вдвое крупнее"""
import json, math, sys
from pathlib import Path
from types import SimpleNamespace as NS
_A = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(_A), *(str(_A / x) for x in 'archer merchant skeleton giant boss sorcerer spirit beast mammoth elder'.split())]
import engine, contextlib
from giants import *
from giants import K, M, OWN
from kit import Art, d, ramp, OX, OY
from elders import Elder, cloak
from mammoths import Mammoth, P0, REST, tube, path, mixp, rot

new = dict(marb=ramp('3a3c4e', '6c6f80', 'a4a6ae', 'd0d0cc', 'f8f4e6'), marbd=ramp('20222e', '3a3d4c', '5f6372', '8b8f99', 'bfc2c6'), aur=ramp('4a2a14', '8a5a1e', 'c8922e', 'f0c85a', 'fff2b4'),
           bolt=ramp('123a5a', '2078a8', '52b8e0', 'a4e8fa', 'f4ffff'), veil=ramp('120e20', '221b38', '3a3058', '584c7c', '8478a8'), pale=ramp('6a5460', '9c8488', 'cbb4ae', 'e8d8cc', 'fff6ea'),
           thr=ramp('6a4a20', 'b08838', 'ecca6c', 'fff0b0', 'ffffff'), doom=ramp('1a0a1c', '3c1238', '741c50', 'b83868', 'f490a0'), blk=ramp('07070c', '12121a', '20212c', '343643', '525666'),
           lion=ramp('3a2018', '6a3e22', '9e6a34', 'c8984e', 'eecd84'), plum=ramp('241820', '483038', '70504c', '9c7c68', 'ccb294'), plumw=ramp('4c5068', '8488a0', 'bcc0cc', 'e4e6e8', 'ffffff'), beak=ramp('3a2410', '7a5018', 'c08a2c', 'ecc054', 'fff0b0'))
new.update(hot=ramp('5a1408', 'a8300c', 'ec6a1c', 'ffb648', 'fff0b0'), soot=ramp('101014', '24242c', '3e3e48', '60606a', '8c8c94'), sootd=ramp('0c0a0c', '1c181a', '322a2a', '4e4240', '746460'), ruddy=ramp('4a2018', '7c3c28', 'a8603e', 'cc8a60', 'eab890'), ash=ramp('2a2222', '4a3c3a', '6e5c56', '948078', 'bcaaa0'),
           brassd=ramp('2c2010', '584218', '8a6a2c', 'b8944c', 'e0c484'), snow=ramp('5c6070', '8c92a0', 'bcc2cc', 'e0e4e8', 'ffffff'), venom=ramp('1c4010', '3c8018', '7cc82c', 'c0f060', 'f4ffc8'), moss=ramp('2c3424', '4c5c3c', '748858', '9eb07c', 'c8d4a4'),
           snake=ramp('12281c', '1f4a30', '35704a', '5c9a68', '9cc894'), snaker=ramp('3a1010', '6c2018', '9c3c24', 'c86a38', 'eca868'), snakep=ramp('1e1434', '3a2860', '5c4490', '8a70bc', 'c0a8e0'), plumv=ramp('1a0e2c', '301c4c', '4c3070', '6e5094', '9c82bc'), grey=ramp('34363c', '565a62', '7e828a', 'a8acb2', 'd4d8dc'), blkm=ramp('12131c', '262838', '42455a', '686c84', '9ca0b4'))
M.update(new); OWN.update(new)
Fighter = engine.Fighter
# 01.01.2027, просьба автора: боги ростом с обычных бойцов, может, чуть выше. Каркас человеческий: голова крупная, плечи узкие, оружие не больше головы
@contextlib.contextmanager
def hd(a, s=.8, y=0, x=0):
    with a.at(31, 35, 0, .92), a.at(-31, -36): yield
@contextlib.contextmanager
def low(a, y0, y1, k, kx=1):
    """туловище под большой головой короче: y0 переходит в y1, высота в k раз"""
    with a.at(31, y1, 0, kx, k), a.at(-31, -y0): yield
def shins(a, p, m, boot, w=6.4, plate=None, wide=5.6):
    for k in (-1, 1):
        s = p.stride * k; x = 30.6 + k * wide + s * 7; y = 59 - max(0, p.lift * k) * 4 * (p.pose == 'walk'); a.L(m, w, 30.6 + k * (wide - .6), 47 + p.bob, x, y - 3, vol=2)
        if plate: a.P(plate, x - w * .6, 51, x + w * .6, 51, x + w * .55, y - 3, x - w * .55, y - 3, vol=2)
        a.S(boot, x - 4.4, y - 3.4, x + 2.4, y - 4, x + 6.4, y - 1.4, x + 6, y + 1, x - 4.4, y + 1, vol=2)


def crack(a, *q, w=1.5): a.l('aur', 1, w + 1.2, *q); a.l('aur', 4, w, *q)
def nimb(a, x, y, r, rays=0, mat='aur', w=2.6, ky=.86):
    """диск за головой: чем выше тир, тем больше лучей"""
    a.use('wback')
    for i in range(rays): u, v = d(i * 360 / rays); a.P(mat, x + u * r - v * 2.2, y + (v * r + u * 2.2) * ky, x + u * r + v * 2.2, y + (v * r - u * 2.2) * ky, x + u * (r + (5 if i % 2 else 8)), y + v * (r + (5 if i % 2 else 8)) * ky, vol=1)
    for m_, t, g in ((K, 0, w + 2.4), (mat, 2, w), (mat, 4, 1)): a.l(m_, t, g, *[c for q in range(0, 361, 15) for c in (x + r * d(q)[0], y + r * ky * d(q)[1])])
    a.use('body')
def wing(a, k, x, y, L, mat, n=6, lift=0, trim=None, up=62, sp=17):
    """крыло перьями: k сторона, L длина, up насколько поднято"""
    for i in range(n):
        q = math.radians(up - i * sp); l = L * (1 - i * .09); u, v = math.cos(q) * k, -math.sin(q); w = 3.6 + L * .05; bx, by = x + k * i * .6, y + i * 2.2; tx, ty = bx + u * l, by + v * l
        a.S(mat, bx - v * w * .5, by + u * w * .5, bx + u * l * .6 - v * w, by + v * l * .6 + u * w, tx, ty, bx + u * l * .6 + v * w, by + v * l * .6 - u * w, bx + v * w * .5, by - u * w * .5, vol=2, lift=lift); a.l(mat, 1, 1.1, bx + u * l * .25, by + v * l * .25, bx + u * l * .85, by + v * l * .85)
        if trim: a.l(trim, 3, 1.6, bx + u * l * .84, by + v * l * .84, tx - u, ty - v)
    for i in range(n - 2): q = math.radians(up - 4 - i * sp); l = L * .46; u, v = math.cos(q) * k, -math.sin(q); a.S(mat, x - v * 3, y + 2 + u * 3, x + u * l, y + v * l + i, x + v * 3, y + 2 - u * 3, vol=2, lift=lift)


# ================================================================== Небесный страж: мраморный истукан, трещины залиты золотом
class Guard(Fighter):
    id, name, tier, skill = 'nebesny_strazh', 'Небесный страж', 0, ''; mood = OWN; dies = 'fall'; size = .95; skin = sleeve = glove = 'marb'; cuff = 'aur'; aw = 7.6; smear = 'aur'; rays = 0; halo = 0; st = 'marb'; line = ''; wings = 0; lv = 0; hand = (48, 43); off = (14, 44); wa = 8; wlen = 30
    look = 'Ожившая статуя из чертога богов. Лица ему не высекли: судить будет не он. Там, где мрамор треснул за тысячу лет, трещины залили золотом.'
    def legs(self, a, p): shins(a, p, self.st, 'aur' if self.lv > 3 else self.st, plate='aur' if self.lv > 2 else None)
    def back(self, a, p):
        if self.halo: nimb(a, 31, 20, self.halo, self.rays, 'bolt' if self.line == 'kara' else 'aur', 2.2)
        if self.wings: a.use('wback'); [wing(a, k, 31 + k * 8, 37, self.wings, 'marb', 5, up=62, trim='aur') for k in (-1, 1)]; a.use('back')
        if self.line == 'porog': tatter(a, p, 'blue', 15, 59, n=7, tw=11, trim='aur')
        if self.line == 'sud': tatter(a, p, 'wine', 13, 59, n=6, tw=10)
    def body(self, a, p):
        m = self.st; s = p.sway; g = 'bolt' if self.line == 'kara' else 'ruby'
        a.P('wine' if self.line == 'sud' else 'blue', 21, 46, 41, 46, 42.6 + s, 54.6, 36 + s, 53.4, 31 + s, 56, 26 + s, 53.4, 19.4 + s, 54.6, vol=3); [a.P('aur', x - 1.8, 47, x + 1.8, 47, x + 1.4 + s * .6, 52.6, x - 1.4 + s * .6, 52.6, vol=1) for x in (23.6, 31, 38.4)]
        a.S(m, 20, 34, 25, 31, 37, 31, 42, 34, 41, 42, 39.4, 48, 22.6, 48, 21, 42, vol=4); a.l(m, 1, 1.4, 31, 36, 31, 46); crack(a, 23.6, 37, 26, 40, 24.6, 44, w=1.2); crack(a, 39, 36, 36.6, 39.4, 38, 43, w=1.2)
        a.P('aur', 22, 33, 31, 31.6, 40, 33, 38, 38, 31, 41.4, 24, 38, vol=3); a.gem(g, 31, 36, 2.3); a.L('aur', 3, 21.6, 46.6, 31, 47.8, 40.4, 46.6, vol=1)
        for k in (-1, 1):
            if self.line == 'porog':                                          # на плечах капители колонн
                with over(a), a.at(31 + k * 12.4, 34, 0, k * .72, .72): a.P(m, -6.6, 5, -5.4, -3, 7.4, -3, 8.6, 5, vol=3); a.P('aur', -8, -3, -8, -7, 10, -7, 10, -3, vol=2); [a.P('aur', x - 2, -6.6, x + 2, -6.6, x, -12, vol=1) for x in (-4, 1.6, 7)]
            else: pauldron(a, k, 'aur', .68, 35, 12, spikes=(self.line != '') * 2, spike='bolt' if self.line == 'kara' else 'aur', trim='aur')
    def offhand(self, a, p):
        if self.line == 'porog':                                              # золотой щит, в середине портик
            a.P('aur', -11, -13, 0, -18, 11, -13, 11, 8, 0, 18, -11, 8, vol=4); a.P('marb', -8, -11, 0, -14.6, 8, -11, 8, 6.6, 0, 13.6, -8, 6.6, vol=3); [a.L('aur', 2, x, -6, x, 6, vol=1) for x in (-5, 0, 5)]; a.P('aur', -7.6, -6, 0, -11, 7.6, -6, vol=2); a.L('aur', 2, -7, 6.4, 7, 6.4, vol=1); return
        self.palm(a)
    def head(self, a, p):
        L = self.lv
        with hd(a, .8, 1):
            a.S(self.st, 18, 20, 20, 9, 28, 4, 36, 4, 44, 9, 46, 20, 45, 31, 39, 38.6, 32, 40.6, 25, 38.6, 19, 31, vol=5)
            a.P('aur', 22, 14, 32, 10.6, 42, 14, 42.6, 27, 37.6, 35.6, 32, 38, 26.4, 35.6, 21.4, 27, vol=4); a.l('aur', 1, 1.6, 32, 12.6, 32, 36.6); a.L('aur', 2.2, 23, 18, 30.6, 20.4, vol=1); a.L('aur', 2.2, 33.4, 20.4, 41, 18, vol=1); eyes(a, p, 'bolt' if self.line == 'kara' else 'glow'); a.l(K, 0, 1.3, 29, 32, 35, 32); crack(a, 41, 7, 38.6, 11, 41, 13)
            if L and self.line == 'porog':                                    # шлем-портик
                a.P(self.st if L < 3 else 'aur', 15, 15, 32, 3 - L, 49, 15, 49, 18, 15, 18, vol=3); a.l('aur', 4, 1.5, 19, 14.6, 32, 5.6 - L, 45, 14.6)
                if L > 1: a.gem('ruby', 32, 11.6, 2.4)
                if L > 2: [a.P('aur', x - 2.2, 7 + abs(x - 32) * .5 - L, x + 2.2, 7 + abs(x - 32) * .5 - L, x, -3 + abs(x - 32) * .5 - L, vol=1) for x in (22, 32, 42)]
            elif L:                                                           # венец из молний
                a.L('aur', 3.4, 18, 14, 32, 9, 46, 14, vol=2)
                for x, h in ((20, 7), (26, 10), (32, 15), (38, 10), (44, 7)): a.P('bolt' if L > 2 else 'aur', x - 2.2, 12, x + 2.2, 12, x + (x - 32) * .14, 11 - h * (.6 + L * .08), vol=1)
    def weapon(self, a, p):
        L = self.lv
        if self.line == 'porog':                                              # обломок колонны вместо палицы
            a.L('aur', 3, 0, 10, 0, -6, vol=2); a.P('marb', -4, -6, 4, -6, 5, -22, -5, -22, vol=3); [a.l('marb', 1, 1.2, x, -8, x * 1.2, -21) for x in (-1.6, 1.6)]; a.P('aur', -7, -22, 7, -22, 8, -27, -8, -27, vol=3); a.L('aur', 2.4, -5, -7, 5, -7, vol=1); return
        if self.line == 'sud':                                                # чёрный меч, на перекрестье весы
            a.L('leath', 3, 0, 7, 0, -3, vol=1); a.P('blkm', -3.6, -5, 3.6, -5, 4.4, -25, 0, -32, -4.4, -25, vol=3); a.l('aur', 3, 1.4, -3.6, -7, -4, -24.6, 0, -31, 4, -24.6, 3.6, -7); a.l('ruby', 3, 1.5, 0, -9, 0, -24); a.L('aur', 2.8, -9, -4, 0, -5.4, 9, -4, vol=2); a.gem('ruby', 0, -4.6, 2)
            for k, h in ((-1, 6), (1, 4)): a.l('aur', 2, 1.1, k * 9, -4, k * 9, -4 + h); a.S('aur', k * 9 - 3.6, -4 + h, k * 9 + 3.6, -4 + h, k * 9, -.6 + h, vol=1)
            return
        a.L('aur', 3, 0, 17, 0, -16, vol=2); [a.L('leath', 2, -2, y, 2, y + 1.2, vol=0) for y in (-2, 3)]
        m = 'bolt' if L > 2 else 'marb'; a.S(m, -1.6, -15, -5, -19, -5.4, -25, 0, -34, 5.4, -25, 5, -19, 1.6, -15, vol=3); a.l(m, 4, 1.4, -2.6, -20, -2.4, -25, 0, -30); a.P('aur', -5, -13, -2.6, -17, 2.6, -17, 5, -13, 0, -11, vol=2)
        if L > 2: a.l('bolt', 4, 1.5, 7, -33, 4.4, -29, 8, -27, 5, -22)


# ================================================================== Провидица: парит, на глазах золотая повязка
class Seer(Fighter):
    id, name, tier, skill = 'providitsa', 'Провидица', 0, ''; mood = OWN; kind = 'magic'; dies = 'fall'; wa = 4; size = .84; skin = 'pale'; sleeve = 'veil'; glove = 'pale'; aw = 6.4; wlen = 30; smear = 'thr'; line = ''; lv = 0; robe = 'veil'; over_ = 'linen'; hand = (49, 43); off = (13, 45)
    look = 'Жрица, которой боги показали всё, что будет, и она попросила завязать ей глаза. Земли не касается уже триста лет.'
    def palm(self, a): a.E(self.glove, 0, 0, 3, 3, vol=1)
    def legs(self, a, p): pass
    def back(self, a, p):
        L = self.lv; g = 'doom' if self.line == 'rok' else 'thr'
        if L: nimb(a, 31, 19, 15 + L * .8, (0, 0, 8, 10, 12)[L], g if self.line == 'rok' else 'aur', 2)
        with low(a, 25, 32, .74): a.S(self.robe, 31 - 11, 22, 31 + 11, 22, 46, 50, 42, 62, 31, 58, 20, 62, 16, 50, vol=4)
        if self.line == 'rok' and L > 1: tatter(a, p, 'blk', 18, 59, n=8, tw=11, trim='doom' if L > 2 else None)
        if self.line == 'nit' and L > 2: a.use('wback'); [a.l('thr', 3, 1.4, *[c for t in range(13) for c in (31 + k * (8 + (12 + i * 3) * math.sin(t / 12 * 3.0)), 34 + i * 3 + t * (1.5 + i * .2))]) for k in (-1, 1) for i in range(L - 1)]; a.use('back')
    def body(self, a, p):
        with low(a, 25, 32, .72): self.torso(a, p)
    def torso(self, a, p):
        L = self.lv; r = self.robe; s = p.sway; w = 9.4 + L * .3
        a.S(r, 31 - w, 27, 31, 25, 31 + w, 27, 31 + w - 2, 40, 31 + w + 5, 54, 31 + 6, 60 + s, 31, 66 + s, 31 - 6, 60 + s, 31 - w - 5, 54, 31 - w + 2, 40, vol=5); [a.l(r, 1, 1.5, 31 + x, 44, 31 + x * 1.5 + s * .4, 58) for x in (-7, -2.6, 2.6, 7)]
        m = self.over_; a.P(m, 27, 28, 35, 28, 34, 44, 35.4, 57, 31, 62, 26.6, 57, 28, 44, vol=3); g = 'doom' if self.line == 'rok' else 'aur'
        a.l(g, 3, 1.4, 28.6, 54, 31, 58.6, 33.4, 54); a.L(g if L else 'aur', 3, 31 - w + 2, 41, 31, 42.4, 31 + w - 2, 41, vol=1); a.gem('doom' if self.line == 'rok' else 'bolt', 31, 42, 2.4)
        if L: a.S(g, 31 - w - 2, 30, 31 - 6, 25.6, 31, 29, 31 + 6, 25.6, 31 + w + 2, 30, 31 + 6, 32.6, 31, 36 + L * .6, 31 - 6, 32.6, vol=2)
        if L > 2: [a.gem('bolt' if self.line == 'nit' else 'doom', 31 + k * 7, 30, 1.7) for k in (-1, 1)]
        for k in (-1, 1):
            if L > 1:
                with over(a), a.at(31 + k * (w + 3), 29, 0, k, 1): a.S('blk' if self.line == 'rok' else m, -5, 3, -4, -4, 3, -5, 7, 1, 5, 5, vol=2); a.l(g, 3, 1.5, -4, 4, 5, 5.4); self.line == 'rok' and [a.P('blk', x - 1.8, -3, x + 1.8, -3, x + 1, -9, vol=1) for x in (-2, 3)]
    def head(self, a, p):
        L = self.lv; g = 'doom' if self.line == 'rok' else 'aur'
        with hd(a, .74, 1):
            a.S(self.robe, 14, 36, 15, 14, 23, 3, 32, 0, 41, 3, 49, 14, 50, 36, 43, 42, 21, 42, vol=5); a.S('pale', 21, 19, 24, 11, 32, 8.6, 40, 11, 43, 19, 42, 29, 37, 36, 32, 38.4, 27, 36, 22, 29, vol=4)
            a.P('blk' if self.line == 'rok' else 'aur', 20.4, 19, 32, 17.6, 43.6, 19, 43.4, 25.6, 32, 26.4, 20.6, 25.6, vol=2); a.l(g, 4, 1.3, 22, 20.4, 32, 19, 42, 20.4)
            u, v = a.tr(32, 22.4); im = a.img; u, v = int(u), int(v); im[v - 1:v + 1, u - 1:u + 2] = M['doom' if self.line == 'rok' else 'bolt'][4] + (255,)      # око на повязке
            a.l('pale', 1, 1.3, 30, 32.6, 34.4, 32.6); a.l(g, 3, 1.8, 17, 30, 17.4, 14, 24, 5, 32, 2.6, 40, 5, 46.6, 14, 47, 30)
            if self.line == 'nit' and L: [a.P('aur', x - 2, 5 + abs(x - 32) * .36, x + 2, 5 + abs(x - 32) * .36, x + (x - 32) * .1, -3 - L + abs(x - 32) * .5, vol=1) for x in ((32,), (24, 32, 40), (20, 26, 32, 38, 44), (18, 25, 32, 39, 46))[L - 1]]
            if self.line == 'rok' and L: [a.L('blk', 3.4 - .3 * i, 32 + k * 10, 5, 32 + k * 19, -2, 32 + k * 15, -10, vol=2) for k in (-1, 1) for i in (0,)]; L > 2 and a.P('doom', 29, 5, 35, 5, 32, -7, vol=2)
    def weapon(self, a, p):
        with a.at(0, 2, 0, .74): self.staff(a, p)
    def arrow(self, a, y0, y1=None):                                          # сгусток света с хвостом из нитей
        y1 = y0 if y1 is None else y1; g = 'doom' if self.line == 'rok' else 'thr'; [a.l(g, 3, 1.5, x, y0 + 15, x * .5, y0 + 4) for x in (-3.4, 0, 3.4)]; a.E(g, 0, y0, 4.6, 5.4, vol=1, ink=False); a.E('white', 0, y0 - .6, 2, 2.4, vol=0, ink=False)
    alen = 12
    def staff(self, a, p):
        L = self.lv; g = 'doom' if self.line == 'rok' else 'aur'; a.L('blk' if self.line == 'rok' else 'aur', 2.8, 0, 20, 0, -18, vol=2)
        if self.line == 'nit':                                                # веретено с нитью судьбы
            z = 1 + L * .1; a.S('linen', 0, -14, 6 * z, -23, 3.4, -32 * z, 0, -37 * z, -3.4, -32 * z, -6 * z, -23, vol=3); [a.l('thr', 3 + i % 2, 1.6, -5 * z + abs(i - 2) * .8, -18 - i * 3.6 * z, 5 * z - abs(i - 2) * .8, -20.4 - i * 3.6 * z) for i in range(5)]; a.L('aur', 3, -5, -13, 5, -13, vol=1); a.P('aur', -2, -35 * z, 2, -35 * z, 0, -42 * z, vol=1)
            if L > 1: a.l('thr', 4, 1.4, *[c for t in range(11) for c in (5 + 3 * math.sin(t * .6), -18 + t * 2.8)])
            if L > 2: a.l('aur', 3, 2, *[c for q in range(0, 361, 24) for c in (10 * z * d(q)[0], -25 * z + 12 * z * d(q)[1])])
        elif self.line == 'nozh':                                             # ножницы, которыми режут нить
            for k in (-1, 1): a.P('marb', -k * 1.6, -19, k * 2.4, -21, k * 9.4, -44, k * 8.6, -51, k * 3.4, -40, vol=3); a.l('marb', 4, 1.4, k * 3, -26, k * 7.6, -45); a.l('aur', 3, 2.6, *[c for q in range(0, 361, 30) for c in (k * 6 + 4.6 * d(q)[0], -11 + 5 * d(q)[1])])
            a.gem('ruby', 0, -20, 2.4); a.l('thr', 4, 1.4, -14, -47, -6, -43, 2, -46, 12, -42)
        elif self.line == 'rok':                                              # чёрное солнце
            r = 7 + L; [a.P('doom', d(q)[0] * r - d(q)[1] * 2, -26 + d(q)[1] * r + d(q)[0] * 2, d(q)[0] * r + d(q)[1] * 2, -26 + d(q)[1] * r - d(q)[0] * 2, d(q)[0] * (r + 4 + L), -26 + d(q)[1] * (r + 4 + L), vol=1) for q in range(0, 360, 45 if L < 3 else 30)]; a.E('blk', 0, -26, r, r, vol=3); a.l('doom', 4, 1.6, -r * .5, -26, 0, -26 - r * .36, r * .5, -26, 0, -26 + r * .36, -r * .5, -26); a.E('doom', 0, -26, 1.8, 1.8, vol=0, ink=False, lift=1)
        else: [a.l(m_, t, w, *[c for q in range(0, 361, 20) for c in (9 * d(q)[0] * s, -27 + 9 * d(q)[1])]) for s in (1, .36) for m_, t, w in ((K, 0, 4), ('aur', 3, 2))]; a.E('bolt', 0, -27, 3, 3, vol=1)


# ================================================================== Грифон: орёл и лев, клюв и небольшие когти
def griffin(a, p, u):
    L, m, f, g = u.lv, u.coat_, u.feath, u.metal; hr = u.line == 'hram'; s = p.sway
    F = min(1, p.fall); t = p.tilt * (1 - F); px = 6 if t < 0 else 22; D = p.bob * .7 + p.lo + 13 * F; W = p.wing * (1 - F) - .9 * F      # W: 1 крылья вверх, −1 вниз
    def T(x, y): q, w = rot(x - px, y - 46, t); return px + q, 46 + w + D
    def leg(i, far, fore):
        x0, y0 = ((5, 58), (-2, 59), (33, 58), (28, 59))[i]; c = f if fore and not far else m; z = -1 if far else 0; w = 7.4 + L * .2; hx, hy = T(x0 + (0 if fore else 2), 38)
        x = x0 + p.st[i] * 5.4 + (9 if fore else -6) * F; y = y0 - p.up[i] * 5; kx, ky = (hx + x) / 2 + 1, (hy + y) / 2
        if fore: kx += .6; a.L(m, w, hx, hy, kx, ky, vol=3, lift=z); a.L('beak', 3.6, kx, ky, x + 1, y - 2, vol=1, lift=z); [a.L('beak', 2, x + 1, y - 2, x + 1 + q, y + .8, vol=0, lift=z) for q in (-2.6, 1.4, 5)]
        else: kx += 2.4; ky -= 3; a.L(m, w + 4, hx, hy, kx, ky, vol=4, lift=z); a.L(m, 5, kx - 1, ky + 1, x - 1, y - 7, vol=2, lift=z); a.L(m, 4.4, x - 1, y - 7, x, y - 2, vol=2, lift=z); a.S(m, x - 3, y + 1, x - 2.4, y - 3, x + 3, y - 4, x + 6.4, y - 1, x + 6, y + 1, vol=2, lift=z)
        if g and not far and L > 1: a.L(g, 3.4, x - (1 if fore else 3), y - 8, x + (4 if fore else 3), y - 8, vol=1)
    torso = lambda: a.at(px, 46 + D, t)
    a.use('back')
    with torso(), a.at(-px, -46): wing(a, 1, 27, 24, u.span * .92, f, 5 + (L > 2), up=104 - 50 * max(0, -W) + 6 * max(0, W), sp=15 + 3 * abs(W), trim=u.tipc)
    a.use('back'); leg(0, True, False); leg(2, True, True); a.use('body')
    with torso(), a.at(-px, -46):
        griffin_body(a, p, u)
    leg(1, False, False); leg(3, False, True)
    with torso(), a.at(-px, -46): griffin_top(a, p, u, W)
    x, y = T(40, 15); x += p.hx + 4 * F; y += p.hy + 12 * F
    a.use('head')
    with a.at(x, y, -3 + s + p.ha * .7 + t * .3 + 24 * F): griffin_head(a, p, u)
    if L > 3 and F < .2: a.use('wback'); nimb(a, x, y - 2, 17, 12, 'aur' if hr else 'bolt', 2)


def griffin_body(a, p, u):
    L, m, f, g = u.lv, u.coat_, u.feath, u.metal; hr = u.line == 'hram'; s = p.sway + p.tail * .2
    a.L(m, 2.8, -2, 34, -11, 30 + s, -14, 21 + s, -10, 15 + s, vol=1); a.S(f if L > 1 else m, -13, 17 + s, -12, 9 + s, -5, 7 + s, -5, 13 + s, -9, 18 + s, vol=2)
    a.S(m, -4, 36, -3, 28, 4, 24.6, 14, 26, 24, 22, 34, 21, 41, 27, 40, 37, 33, 43, 20, 42, 10, 43, 0, 43, vol=6); [a.l(m, 1, 1.3, x, 31 + x % 5, x - 1.4, 35 + x % 5) for x in (2, 8, 14, 20)]


def griffin_top(a, p, u, W):
    L, m, f, g = u.lv, u.coat_, u.feath, u.metal; hr = u.line == 'hram'; s = p.sway; a.use('body')
    a.S(f, 25, 28, 29, 18, 37, 13, 45, 18, 45, 30, 40, 41, 33, 45, 29, 38, vol=5)                                   # перья на груди
    for j, (y, n) in enumerate(((27, 3), (33, 4), (38, 3))): [a.S(f, x - 2.6, y - 2, x, y + 4.4, x + 2.6, y - 2, vol=1) for x in [36 + (i - (n - 1) / 2) * 4.6 for i in range(n)]]
    if hr and L:                                                                                                    # латы храма
        a.S('wine' if L < 4 else 'blue', 2, 26, 12, 24, 22, 25, 23, 41, 18, 47, 12, 44, 6, 48, 1, 41, vol=3); a.l('aur', 3, 1.7, 2, 42, 6, 46, 12, 42.4, 18, 45.6, 22.6, 40)
        a.P(g, 32, 22, 45, 22, 46, 31, 40, 40, 33, 35, vol=4); a.gem('bolt', 40, 29, 2.4)
        if L > 2: [a.P('aur', x, 26, x + 4, 24, x + 1, 16 - L, vol=1) for x in (4, 10, 16)]
    if not hr and L > 1: [a.P('bone', x - 2, y, x + 2, y, x - 1, y + 6, vol=1) for x, y in ((31, 36), (35, 38), (39, 37))]; a.l('leath', 2, 1.8, 28, 32, 35, 37, 44, 33)
    a.use('wmid'); wing(a, -1, 21, 29, u.span, f, 6 + (L > 2), up=76 + 22 * max(0, W) - 62 * max(0, -W), sp=14 + 3 * abs(W), trim=u.tipc)
    if hr and L > 1: a.S(g, 12, 27, 15, 20, 22, 19, 27, 24, 25, 32, 17, 33, vol=3); a.l('aur', 4, 1.5, 14, 31, 24, 31)


def griffin_head(a, p, u):
    L, m, f, g = u.lv, u.coat_, u.feath, u.metal; hr = u.line == 'hram'; J = max(0, min(1, p.jaw)); p.muz = a.tr(19, 3)
    with a.at(0, 0):
        a.S(f, -9, 10, -10, 0, -6, -8, 2, -12, 10, -9, 13, -2, 11, 5, 4, 9, 0, 13, vol=5); [a.P(f, x, y, x + 3, y + 3, x - 5 - L, y + 2 - L, vol=1) for x, y in ((-7, -6), (-8, -1), (-8, 4))]
        for k in (0, 1): a.S(f, -2 + k * 5, -9, -4 + k * 5 - L * .5, -17 - L * .7, 2 + k * 5, -10, vol=1)                      # ушки
        a.S('beak', 8, -5, 14, -6, 20, -2, 21, 5, 18, 9, 17, 3, 9, 3, vol=3); J and a.S(K, 8, 3, 16, 4, 14, 6 + 5 * J, 8, 6 + 2 * J, vol=0, ink=False); a.S('beak', 8, 3 + 2 * J, 15, 4 + 5 * J, 14, 7.4 + 5 * J, 8, 6.6 + 2 * J, vol=1); J or a.l(K, 0, 1.2, 8, 3, 17, 3.2); a.tone(K, 0, 13, -2)
        if p.blink or p.hurt or p.fall > .5: a.l(K, 0, 1.6, 3.4, -3, 8, -2.4)
        else: a.E(K, 5.4, -3, 2.8, 2.3, vol=0, ink=False); a.E('amber' if not hr else 'bolt', 5.8, -3, 1.8, 1.6, vol=0, ink=False, lift=1); a.tone('white', 4, 6.4, -3.8)
        a.l(f, 1, 2, 1, -6.4, 8, -5)
        if hr and L: a.S(g, -8, 1, -7, -7, 1, -12.6, 9, -9.6, 11, -6, 4, -6.4, 1, 0, -3, 7, vol=3); a.l('aur', 4, 1.4, -6, 0, -4, -6, 2, -10, 9, -8); [a.P('aur', x, -10, x + 3, -10.6, x - 1, -14 - L * 2, vol=1) for x in ((-3,), (-3, 2), (-5, -1, 3), (-5, -1, 3))[L - 1]]
        if not hr and L > 2: a.l('red', 3, 1.6, 2, 0, 6, 4); a.l('red', 3, 1.6, -2, 1, 2, 6)


class Griffin(Mammoth):
    id, name, tier, skill = 'grifon', 'Грифон', 0, ''; size = 1.16; lv = 0; line = ''; coat_ = 'lion'; feath = 'plum'; metal = ''; span = 32; tipc = None
    look = 'Спит на крышах чертогов и ест то, что приносят богам. На руки не идёт, но тому, кто не отвёл глаз, подставляет шею.'
    skill = ''; noway = ('upl', 'downl'); acts = {}
    def picture(self, p, arrows=True, view=0):
        p = NS(**{**REST, **p}); p.u = self; a = Art(); a.nofolk = p.cast; a.layers.clear(); a.order.clear(); z = self.size
        for n in ('fxback', 'hfire', 'wback', 'back', 'legs', 'body', 'wmid', 'head', 'off', 'smear', 'fx', 'fxfront'): a.use(n)
        with a.at(-view, 0), a.at(30 + p.dx, 60 + p.dy, 0, z * p.sq, z), a.at(-20, -60):
            griffin(a, p, self)
            if p.bite: self.spark(a, p)
        a.hit = p.muz; return a
    def spark(self, a, p):
        """росчерк клюва сверху вниз и звезда на месте удара"""
        a.use('fx'); old = a.mat; x, y = p.muz; z = self.size; a.mat = (z, 0, 0, z, x, y)
        if p.bite == 1: a.S('white', -12, -15, -2, -12, 7, -3, 8, 9, 3, 1, -5, -8, vol=0, ink=False)
        else: [a.S('white', -12 + k, -12, -3 + k, -8, 3 + k, 2, 2 + k, 9, -1 + k, 2, -6 + k, -6, vol=0, ink=False) for k in (-8, 0, 8)]
        for q in range(0, 360, 45): u, v = d(q + 12); a.l('glow', 4 if q % 90 else 2, 1.5, u * 5, v * 5, u * 11, v * 11)
        a.mat = old
    def motion(self, a, way='side'):
        if a in self.acts: return self.acts[a][0](self)
        if a == 'skill': return self.gust()
        return Mammoth.motion(self, a, way)
    def idle(self):
        ks = Mammoth.idle(self)
        for i, k in enumerate(ks): k['wing'] = .10 * math.sin(i / 6 * math.tau)
        return ks
    def walk(self):
        ks = Mammoth.walk(self)
        for i, k in enumerate(ks): k['wing'] = .16 * math.sin(i / 8 * math.tau); k['bob'] = -1.6 * abs(math.cos(i / 8 * math.tau)) + .6
        return ks
    def strike(self, way, own=True):
        """отвёл голову, приподнял крылья и ударил клювом с шага"""
        T_, H = dict(side=(0, 0), up=(-9, -22), down=(5, 16))[way]
        a_ = P0(dx=-3, lo=1, tilt=-2, ha=-10, hx=-3, hy=-2, wing=.3, st=(.3, .3, -.2, -.2), tail=-6); b = P0(dx=-6, lo=2, tilt=-4, ha=-20, hx=-6, hy=-3, wing=.7, jaw=.5, st=(.5, .5, -.3, -.3), tail=-12, charge=1)
        c = P0(dx=3, tilt=2 + T_ * .5, ha=6 + H, hx=3, hy=0, wing=.2, jaw=.9, st=(-.8, -.8, 1, .8), up=(0, 0, .8, .4), tail=10); e = P0(dx=8, tilt=5 + T_, ha=22 + H, hx=7, hy=3, wing=-.3, st=(-.9, -.9, .9, .9), tail=16, bite=1, mouth=1)
        f = P0(dx=8, tilt=5 + T_, ha=26 + H, hx=6, hy=4, wing=-.2, jaw=.2, st=(-.8, -.8, .8, .8), tail=10); ks = [mixp(P0(), a_, .7), a_, b, c, e, f, mixp(f, P0(), .6), P0()]; th = dict(side=90, up=30, down=150)[way]
        for i, k in enumerate(ks): k.update(pose='attack', f=i, t=i / 7, th=th, bite=int(i == 4), mouth=k['mouth'] if i == 4 else 0)
        return ks
    def stomp(self):
        """второй обычный удар: привстал на крыльях и полоснул передними когтями"""
        ks = Mammoth.stomp(self)
        for k, w in zip(ks, (.3, .5, 1, 1, -.5, -.4, .1, 0)): k['wing'] = w
        return ks
    def crush(self):
        """крит: взвился на дыбы, крылья вразмах, и вогнал клюв сверху вниз"""
        a_ = P0(dx=-3, lo=3, tilt=2, ha=6, wing=-.3, st=(.4, .4, -.2, -.2), tail=-8); b = P0(dx=-5, tilt=-22, ha=-18, hx=-3, jaw=.7, wing=.8, st=(.2, .2, .4, .6), up=(0, 0, 2.4, 3), mouth=1, tail=-16); c = P0(dx=-4, tilt=-30, ha=-26, hx=-4, jaw=.9, wing=1, st=(.1, .1, .6, .9), up=(0, 0, 3.4, 4.2), mouth=1, tail=-20)
        g = P0(dx=5, tilt=-10, ha=12, hx=3, jaw=.9, wing=-.2, st=(-.5, -.5, .8, 1), up=(0, 0, 1.2, 1.6)); e = P0(dx=10, tilt=10, lo=2, ha=34, hx=6, hy=5, wing=-.7, st=(-.9, -.9, 1.1, 1.2), tail=18); ks = [mixp(P0(), a_, .7), a_, b, c, dict(c, dx=-3), g, e, dict(e, lo=4), mixp(e, P0(), .6), P0()]
        for i, k in enumerate(ks): k.update(pose='attack', f=i, t=i / 9, th=90, bite=int(i == 6), k=1)
        return ks
    def keyed(self, *ks):
        out = [dict(P0(), **k) for k in ks]
        for i, k in enumerate(out): k.update(pose='act', f=i, t=i / 9)
        return out
    def soar(self):
        """присел, хлопнул крыльями и взмыл. С кадра 3 его несёт игра, на кадре 7 он падает на врага"""
        up = dict(st=(-.6, -.6, .7, .8), up=(.3, .3, 1.6, 1.8), dy=-4)
        return self.keyed(dict(lo=3, tilt=-2, wing=.4, ha=-6), dict(lo=6, tilt=-5, wing=1, ha=-12, tail=-10), dict(up, tilt=-12, wing=-1, jaw=.6, tail=-16), dict(up, tilt=-8, wing=.9, tail=-10), dict(up, tilt=0, wing=-.8), dict(up, tilt=8, wing=.9, ha=10, tail=10),
                          dict(up, tilt=14, wing=1, ha=18, jaw=.8, tail=16), dict(dx=5, lo=3, tilt=7, wing=-.5, ha=24, hx=5, st=(-.7, -.7, 1, 1.1), bite=2, tail=14), dict(dx=4, lo=4, tilt=5, wing=-.2, ha=14, st=(-.5, -.5, .7, .8)), {})
    def gust(self):
        """встал на дыбы и трижды ударил крыльями перед собой"""
        r = dict(tilt=-16, ha=-6, st=(.2, .2, .4, .6), up=(0, 0, 1.8, 2.2))
        return self.keyed(dict(lo=3, wing=.2, ha=-4), dict(r, wing=1, tilt=-10), dict(r, wing=-.9, jaw=.8, dx=3), dict(r, wing=1), dict(r, wing=-1, jaw=.9, dx=5), dict(r, wing=1), dict(r, wing=-1, jaw=.9, dx=5), dict(r, wing=.3, tilt=-8), dict(lo=2, wing=.1), {})
    def cover(self):
        """расправил оба крыла над своими и держит"""
        h = dict(wing=-.45, tilt=-5, ha=-8, lo=1)
        return self.keyed(dict(lo=3, wing=.3), dict(wing=1, tilt=-8, ha=-12, jaw=.7), dict(wing=1, tilt=-9, ha=-14, jaw=.8), dict(h, wing=.2), h, dict(h, wing=-.5, lo=2), h, dict(h, wing=-.5), dict(wing=-.1, tilt=-2), {})
    acts = dict(soar=(soar, 7), gust=(gust, 4))


# ================================================================== Кузнец богов: одноглазый великан, горн за спиной
class Forger(Fighter):
    id, name, tier, skill = 'kuznets_bogov', 'Кузнец богов', 3, ''; mood = OWN; dies = 'fall'; size = .95; skin = sleeve = glove = 'ruddy'; aw = 8.6; smear = 'hot'; line = ''; lv = 0; apron = 'leath'; hand = (48, 43); off = (14, 45); wa = 10; wlen = 26
    look = 'Ковал богам оружие, пока не ослеп на один глаз. Второго у него и не было.'
    def legs(self, a, p): shins(a, p, 'sootd', 'sootd', w=7, plate='aur' if self.line == 'laty' else None)
    def back(self, a, p):
        g = dict(grom='bolt', laty='aur').get(self.line, 'hot'); q = self.line == 'gorn'                                                  # горн за спиной: котёл и две трубы
        for k in (-1, 1): x = 31 + k * 20; a.L('soot', 5.6, 31 + k * 12, 38, x, 22, vol=3); a.L('aur' if self.line == 'laty' else 'sootd', 2.6, x - 3.4, 19.6, x + 3.4, 19.6, vol=1); a.P(g, x - 2.8, 18.4, x + 2.8, 18.4, x + k * .8, 8 - q * 4, vol=1); a.P(g, x - 1.2, 18, x + 1.4, 18, x, 14, vol=0, lift=1)
        a.E('soot', 31, 37, 15.4, 12, vol=4)
    def body(self, a, p):
        m = 'aur' if self.line else 'brassd'; s = p.sway
        a.S(self.skin, 18, 35, 24, 31, 38, 31, 44, 35, 42.6, 43, 40, 49, 22, 49, 19.4, 43, vol=4); a.P(self.apron, 23, 36, 39, 36, 41.6, 46, 41 + s, 56, 31 + s, 58, 21 + s, 56, 20.4, 46, vol=3); [a.l(self.apron, 1, 1.3, x, 48.6, x + (x - 31) * .1, 55) for x in (26, 36)]
        [a.L('leath', 2.4, 31 + k * 8, 36, 31 + k * 5, 31, vol=1) for k in (-1, 1)]; [a.E(m, x, 37.4, 1.4, 1.4, vol=1) for x in (24.4, 37.6)]; a.L('leath', 3, 20.4, 46, 31, 47.4, 41.6, 46, vol=1); a.E(m, 31, 47.2, 2.9, 2.7, vol=2)
        if self.line == 'laty': a.P('aur', 22, 33, 31, 31.6, 40, 33, 38.4, 42, 31, 45, 23.6, 42, vol=4); a.gem('ruby', 31, 38, 2.4)
        if self.line == 'grom': a.l('bolt', 4, 1.6, 28, 50, 32, 51, 29, 53, 33.6, 55.4)
        if self.line == 'gorn': [a.l('hot', 3, 1.4, *q) for q in ((25, 56, 26.4, 52, 25, 49.6), (31, 57, 31.6, 52), (37, 56, 35.4, 52.6, 37, 49.6))]
        for k in (-1, 1): pauldron(a, k, {'laty': 'aur', 'gorn': 'sootd'}.get(self.line, 'soot'), .74 + (self.line == 'laty') * .08, 35, 13, spikes=2 * (self.line in ('grom', 'gorn')), spike={'grom': 'bolt', 'gorn': 'hot'}.get(self.line, 'iron'), trim='aur' if self.line else None)
    def head(self, a, p):
        L = self.line
        with hd(a, .84, 1):
            m = self.skin; a.S(m, 18, 21, 20, 10, 27, 5, 37, 5, 44, 10, 46, 21, 45, 31, 39, 37, 32, 39, 25, 37, 19, 31, vol=5); [a.S(m, 32 + k * 14, 19, 32 + k * 18, 20, 32 + k * 17, 27, 32 + k * 13, 27, vol=2) for k in (-1, 1)]
            b = 'snow' if L == 'laty' else 'soot'; a.S(b, 19, 29, 25, 32.4, 32, 31, 39, 32.4, 45, 29, 44, 40, 38, 48, 32, 53, 26, 48, 20, 40, vol=4); [a.l(b, 1, 1.5, x, 37, x + (32 - x) * .2, 46) for x in (25, 32, 39)]; a.L('aur', 3, 28.6, 46.6, 35.4, 46.6, vol=1); a.l(K, 0, 1.6, 28, 34.6, 36, 34.6)
            a.S(m, 28.4, 24, 35.6, 24, 37, 30, 32, 31.6, 27, 30, vol=3)
            u, v = (int(math.floor(c)) for c in a.tr(32, 19)); im = a.img                                                             # один глаз
            for y, w in ((-3, 3), (-2, 4), (-1, 5), (0, 5), (1, 4), (2, 3)): im[v + y, u - w:u + w] = INK + (255,)
            g = dict(grom='bolt').get(L, 'hot')
            for y, w in ((-2, 2), (-1, 4), (0, 4), (1, 3)): im[v + y, u - w:u + w] = M['white'][3] + (255,)
            im[v - 2:v + 2, u - 2:u + 2] = M[g][2] + (255,); im[v - 1:v + 1, u - 1:u + 1] = INK + (255,); im[v - 2, u - 2] = M['white'][4] + (255,)
            a.L(m, 4, 22, 13.4, 32, 11.6, 42, 13.4, vol=2); a.l(m, 1, 1.4, 24, 15.4, 40, 15.4)
            if L == 'laty': a.P('aur', 17, 13, 20, 3, 32, -2, 44, 3, 47, 13, 32, 9, vol=3); a.P('aur', 30, -1, 34, -1, 32, -8, vol=1); a.gem('ruby', 32, 4, 2.4)
            elif L == 'grom': a.L('aur', 3.4, 18, 12, 32, 7, 46, 12, vol=2); [a.P('bolt', x - 2.2, 9, x + 2.2, 9, x + (x - 32) * .2, 0 - (x == 32) * 4, vol=1) for x in (22, 32, 42)]
            elif L == 'gorn': [a.P('hot', x - 3, 8, x + 3, 8, x + (x - 32) * .2, -1 - (x == 32) * 5 - (x in (26, 38)) * 2, vol=1) for x in (20, 26, 32, 38, 44)]; a.L('soot', 3.4, 18, 11, 32, 7, 46, 11, vol=2)
            else: a.L('leath', 3.4, 18, 12, 32, 7.6, 46, 12, vol=2)
    def weapon(self, a, p):
        with a.at(0, 0, 0, .66): self.hammer(a, p)
    def hammer(self, a, p):
        L = self.line; a.L('wood' if not L else 'aur', 4, 0, 21, 0, -20, vol=2); [a.L('leath', 2.2, -2.6, y, 2.6, y + 1.4, vol=0) for y in (0, 6, 12)]
        w, h, m = {'': (13, 8, 'soot'), 'grom': (15, 9, 'soot'), 'laty': (15, 9, 'aur'), 'gorn': (15, 10, 'sootd')}[L]; y = -27
        a.P(m, -w, y - h, w, y - h, w + 2, y - h + 4, w + 2, y + h - 4, w, y + h, -w, y + h, -w - 2, y + h - 4, -w - 2, y - h + 4, vol=4); g = {'grom': 'bolt', 'laty': 'ruby'}.get(L, 'hot')
        for k in (-1, 1): a.P('aur' if L else 'iron', k * (w - 5), y - h - 1, k * (w - 1), y - h - 1, k * (w - 1), y + h + 1, k * (w - 5), y + h + 1, vol=2)
        if L == 'grom': a.l('bolt', 4, 2.4, -6, y - 6, 1, y - 2, -3, y + 1, 5, y + 6); [a.l('bolt', 3, 1.6, k * (w + 3), y - 4, k * (w + 7), y - 7, k * (w + 6), y - 2, k * (w + 10), y - 4) for k in (-1, 1)]
        elif L == 'laty': a.gem('ruby', 0, y, 3.6); a.l('aur', 4, 1.5, -8, y - 5, 8, y - 5)
        else: a.l('hot', 3, 2.4 + (L == 'gorn'), -7, y + 3, -2, y - 3, 3, y + 2, 7, y - 4); a.l('hot', 4, 1.3, -7, y + 3, -2, y - 3, 3, y + 2, 7, y - 4)
        if L == 'gorn': [a.P('hot', k * (w + 1), y - 5, k * (w + 1), y + 5, k * (w + 9), y - 3, vol=1) for k in (-1, 1)]; a.P('hot', -5, y - h, 5, y - h, 1, y - h - 9, vol=1)


# ================================================================== Горгона: змеиный хвост вместо ног, змеи вместо волос, лук
class Gorgon(Fighter):
    kind = 'bow'; dies = 'fall'; alen = 28; fletch = 'venom'
    def arrow(self, a, y0, y1=None):
        import archers; h = 'grey' if self.line == 'kamen' else 'brassd'; L = self.alen; a.L('wood', 1.8, 0, y0 + L / 2, 0, y0 - L / 2, vol=0); a.P(h, -2.8, y0 - L / 2 + 2, 0, y0 - L / 2 - 6, 2.8, y0 - L / 2 + 2, vol=1); [a.P(self.gl, k * .6, y0 + L / 2 - 7, k * 3.4, y0 + L / 2 - 2, k * 3.4, y0 + L / 2 + 2, k * .6, y0 + L / 2 - 2, vol=0) for k in (-1, 1)]
    id, name, tier, skill = 'gorgona', 'Горгона', 3, ''; mood = OWN; wa = 4; size = .95; skin = glove = 'moss'; sleeve = 'moss'; aw = 6.8; wlen = 30; smear = 'venom'; line = ''; lv = 0; scale_ = 'snake'; mail = 'brassd'; gl = 'venom'; hand = (49, 43); off = (14, 45)
    look = 'Сторожит сад богов. Статуи в нём не высечены: это те, кто пришёл без приглашения.'
    def palm(self, a): a.E(self.glove, 0, 0, 3, 3, vol=1)
    def legs(self, a, p): pass
    def snake(self, a, pts, w, m, head=True, lift=0):
        n = len(pts) // 2
        for i in range(n - 1): a.L(m, w * (1 - i * .09), *pts[2 * i:2 * i + 4], vol=2, lift=lift)
        if head: x, y = pts[-2:]; k = 1 if x >= pts[-4] else -1; a.S(m, x - k * 2, y - 2.4, x + k * 2, y - 2.6, x + k * 4.4, y, x + k * 2, y + 2.2, x - k * 2, y + 2, vol=2, lift=1); a.tone(self.gl, 4, x + k * 1.2, y - .8)
    def back(self, a, p):
        with low(a, 28, 34, .78, .9): self.coil(a, p)
    def coil(self, a, p):
        s = p.sway; m = self.scale_; q = self.lv
        a.L(m, 5, 45, 57, 54, 52, vol=2); a.L(m, 3.4, 54, 52, 57, 45 + s, 53, 40 + s, vol=2); a.P('aur' if q else 'brassd', 51.4, 41 + s, 55, 40.6 + s, 51, 34 + s, vol=1)      # кончик хвоста
        a.E(m, 31, 57, 22, 7, vol=5); [a.l(m, 1, 1.5, 31 + x, 52.6 + abs(x) * .06, 31 + x * 1.06, 62 - abs(x) * .14) for x in (-15, -10, -5, 0, 5, 10, 15)]
        if self.line == 'tsaritsa': tatter(a, p, 'plumv', 18, 52, n=7, tw=11, trim='aur')
    def body(self, a, p):
        with low(a, 28, 34, .78, .9): self.torso(a, p)
    def torso(self, a, p):
        m = self.scale_; s = p.sway; g = 'aur' if self.lv else 'brassd'
        a.E(m, 32, 52, 16, 6, vol=4); [a.l(m, 1, 1.4, 32 + x, 48, 32 + x * 1.08, 56.6 - abs(x) * .1) for x in (-10, -5, 0, 5, 10)]
        a.S(m, 23, 40, 39, 40, 42, 47, 39, 54, 25, 54, 21, 47, vol=4); [a.L(g if y == 42 else m, 2.2, 24.6 - (y - 42) * .2, y, 31, y + 1.8, 37.4 + (y - 42) * .2, y, vol=1, lift=1) for y in (42, 46, 50)]
        a.S(self.mail, 20, 28, 26, 25.6, 36, 25.6, 42, 28, 41, 36, 38, 42, 24, 42, 21, 36, vol=4); a.l(self.mail, 1, 1.4, 31, 29, 31, 41); a.l(self.mail, 1, 1.3, 23, 36, 31, 38, 39, 36); a.gem(self.gl, 31, 31, 2.6)
        for k in (-1, 1):
            with over(a), a.at(31 + k * 12.4, 29, 0, k, 1):
                a.S(g, -5, 3, -4, -4, 3, -5, 7, 0, 5, 5, vol=2); a.l(g, 1, 1.3, -3, 2, 5, 3)
                if self.line == 'kamen': [a.P('grey', x - 2.4, -3, x + 2.4, -3, x + 1.6, -11 - x, vol=1) for x in (-2, 3)]
                if self.line == 'tsaritsa': [a.P('aur', x - 1.8, -3, x + 1.8, -3, x + 1, -10, vol=1) for x in (-2, 3)]
        if self.line == 'mat': self.snake(a, (20, 41, 26, 36, 33, 34, 40, 29), 3.6, 'snaker')
    def head(self, a, p):
        q = self.lv; h = 'snaker' if self.line == 'mat' else 'grey' if self.line == 'kamen' else self.scale_; s = p.sway
        with hd(a, .74, 1):
            a.S(h, 17, 26, 17, 12, 24, 4, 32, 2, 40, 4, 47, 12, 47, 26, 32, 22, vol=4)
            big = .8 if q else .74
            for i, (x, y, tx, ty) in enumerate(((19, 24, 3, 32), (45, 24, 61, 32), (18, 16, -1, 17), (46, 16, 65, 17), (21, 9, 4, 1), (43, 9, 60, 1), (27, 5, 20, -11), (37, 5, 44, -11))):
                mx, my = (x + tx) / 2, (y + ty) / 2; u, v = tx - x, ty - y; r = (u * u + v * v) ** .5; w = 3.4 * (-1) ** i; self.snake(a, (x, y, mx - u * .12 - v / r * w, my - v * .12 + u / r * w, mx + u * .2 * big + v / r * w, my + v * .2 * big - u / r * w + s * .4, 32 + (tx - 32) * big, 16 + (ty - 16) * big + s), 4.4, h)
            a.S(self.skin, 21, 19, 24, 11, 32, 8.6, 40, 11, 43, 19, 42, 29, 37, 36, 32, 39, 27, 36, 22, 29, vol=4); a.l(self.skin, 1, 1.5, 24, 30, 28, 34); a.l(self.skin, 1, 1.5, 40, 30, 36, 34)
            eyes(a, p, self.gl); a.l(self.skin, 1, 1.9, 24.6, 17.6, 30.4, 20); a.l(self.skin, 1, 1.9, 39.4, 17.6, 33.6, 20); a.l(K, 0, 1.3, 28.4, 32.6, 35.6, 32.6); [a.tone('white', 4, x, 33.8) for x in (29.6, 34.4)]
            if self.line == 'tsaritsa': a.L('aur', 3.4, 20, 13, 32, 9.6, 44, 13, vol=2); [a.P('aur', x - 2.2, 10, x + 2.2, 10, x + (x - 32) * .1, -4 - (x == 32) * 7, vol=1) for x in (24, 32, 40)]; a.gem('venom', 32, 10.6, 2.2)
            else: a.L('aur' if q else 'brassd', 2.8, 21, 14, 32, 11, 43, 14, vol=2)
    def weapon(self, a, p):
        with a.at(0, 0, 0, .8): self.bow(a, p)
    def bow(self, a, p):
        q = self.lv; m = {'kamen': 'grey', 'mat': 'snaker', 'tsaritsa': 'aur'}.get(self.line, 'brassd'); z = 1.02 + q * .05; pts = [(-5, -25), (1, -22), (5.4, -12), (3, -3), (3, 3), (5.4, 12), (1, 22), (-5, 25)]
        for i in range(7): a.L(m, 3.2 + 1.2 * (2 <= i <= 4), pts[i][0] * z, pts[i][1] * z, pts[i + 1][0] * z, pts[i + 1][1] * z, vol=2)
        a.l('white', 2, 1.1, -5 * z, -25 * z, -6, 0, -5 * z, 25 * z); [a.S(m, -5 * z, k * 24 * z, -2 * z, k * 27 * z, -8 * z, k * 31 * z, -10 * z, k * 27 * z, vol=2) for k in (-1, 1)]; a.L('leath', 4, 3, -3, 3, 3, vol=1)
        if self.line == 'kamen': [a.P('grey', 4, y, 6, y + 4, 11, y + (1 if y > 0 else 3), vol=1) for y in (-17, 10)]
        if self.line == 'tsaritsa': a.gem('venom', 5.4, -12, 2); a.gem('venom', 5.4, 12, 2)


def as_(base, id_, name, tier, skill, look, **kw): return type(id_, (base,), dict(id=id_, name=name, tier=tier, skill=skill, look=look, **kw))


# 01.01.2027: каждый боец начинает с тира 3, дальше три облика тира 4 на выбор
GUARD = [as_(Guard, 'nebesny_strazh', 'Небесный страж', 3, 'Не пройдёшь', Guard.look, lv=2, size=.97, halo=16),
    as_(Guard, 'shchit_bogov', 'Щит богов', 4, 'Никто не пройдёт', 'Последнее, что видит дошедший до чертога: колонна, закрывающая солнце.', line='porog', lv=4, size=.97, halo=16, rays=12),
    as_(Guard, 'desnitsa_groma', 'Десница грома', 4, 'Гром небес', 'Говорят, гроза это он перехватывает копьё в другую руку.', line='kara', lv=4, size=.97, halo=16, rays=12, wings=31),
    as_(Guard, 'sudya_pavshikh', 'Судья павших', 4, 'Последний суд', 'Взвешивает раненых взглядом. Кто слишком лёгок, тому вставать уже незачем.', line='sud', lv=3, size=.97, halo=16, rays=0, st='blkm', skin='blkm', sleeve='blkm', glove='blkm')]
SEER = [as_(Seer, 'providitsa', 'Провидица', 3, 'Переплести нити', Seer.look, lv=2, line='nit', size=.93),
    as_(Seer, 'starshaya_pryakha', 'Старшая пряха', 4, 'Спутать нити', 'Боги спрашивают у неё разрешения проснуться.', lv=4, line='nit', size=.93, over_='white'),
    as_(Seer, 'golos_roka', 'Голос рока', 4, 'Назначенный час', 'Когда она замолчит, не останется никого, кто бы это заметил.', lv=4, line='rok', size=.93, robe='blk', over_='doom', sleeve='blk'),
    as_(Seer, 'pererezayushchaya', 'Перерезающая нить', 4, 'Обрезать нить', 'Младшая из трёх сестёр. Ножницы точит сама, на вопросы не отвечает.', lv=3, line='nozh', size=.93, robe='marbd', over_='wine', sleeve='marbd')]
GRIF = [as_(Griffin, 'grifon', 'Грифон', 3, 'Бросок с неба', Griffin.look, lv=1, line='okhota', size=0.79, span=37, coat_='lion', feath='plum'),
    as_(Griffin, 'khishchnik_nebes', 'Хищник небес', 4, 'Уронить с высоты', 'Выше него только боги, и те поглядывают на крышу.', lv=4, line='okhota', size=0.86, span=46, coat_='blk', feath='veil', tipc='bolt'),
    as_(Griffin, 'krylaty_shchit', 'Крылатый щит', 4, 'Укрыть всех', 'Под его крыльями прятались от дождя из стрел. Сухими вышли все.', lv=3, line='hram', size=0.84, span=42, coat_='marb', feath='plumw', metal='marbd', tipc='bolt'),
    as_(Griffin, 'zolotoy_grifon', 'Золотой грифон', 4, 'Буря крыльев', 'Возит солнце, когда оно само не хочет вставать.', lv=4, line='hram', size=0.86, span=45, coat_='plumw', feath='aur', metal='aur', tipc='white')]
FORGE = [Forger, as_(Forger, 'kuyushchiy_molnii', 'Кующий молнии', 4, 'Молния в клинке', 'Зевс пришёл забрать заказ и ждал в очереди.', line='grom', lv=4, size=.98),
    as_(Forger, 'bronnik_chertoga', 'Бронник чертога', 4, 'Золотые латы', 'Мерки снимает на глаз. Глаз один, зато не ошибается.', line='laty', lv=4, size=.98, sleeve='ruddy', glove='aur'),
    as_(Forger, 'razduvshiy_gorn', 'Раздувший горн', 4, 'Расплавленная земля', 'Однажды он решил, что огня мало. С тех пор горн не закрывается.', line='gorn', lv=4, size=.98, skin='ash', sleeve='ash', glove='hot')]
GORG = [Gorgon, as_(Gorgon, 'tsaritsa_gorgon', 'Царица горгон', 4, 'Взгляд на всех', 'В её зале всегда полно гостей. Стоят и молчат.', line='tsaritsa', lv=4, size=.97, mail='aur', scale_='snakep', skin='pale', glove='pale', sleeve='pale'),
    as_(Gorgon, 'mat_zmey', 'Мать змей', 4, 'Клубок змей', 'Каждую знает по имени и каждой желает вырасти большой.', line='mat', lv=3, size=.97, scale_='snaker', mail='blk'),
    as_(Gorgon, 'kamennaya_luchnitsa', 'Каменная лучница', 4, 'Каменная стрела', 'Засмотрелась в собственный щит. Стрелять это не мешает.', line='kamen', lv=3, size=.97, scale_='grey', skin='marb', glove='marb', sleeve='marb', mail='marbd', gl='bolt')]
BR = dict(gguard=GUARD, gseer=SEER, griffin=GRIF, gforge=FORGE, gorgon=GORG)
KIND = dict(porog='swing', sud='swing')
for _u in GUARD: _u.kind = KIND.get(_u.line, 'thrust')
for _u in GRIF: _u.acts = dict(Griffin.acts, **(dict(cover=(Griffin.cover, 5)) if _u.id == 'krylaty_shchit' else {}))
ALL = [u for l in BR.values() for u in l]
PARENT = {u.id: l[0].id for l in BR.values() for u in l[1:]}
TITLE, START = 'Боги', 'nebesny_strazh'
LINES = [(n, ' '.join(u.id for u in l)) for n, l in (('Страж', GUARD), ('Провидица', SEER), ('Грифон', GRIF), ('Кузнец', FORGE), ('Горгона', GORG))]


def shot(u):
    import engine
    u = u(); ps = engine.poses(u, 'idle') if not isinstance(u, Griffin) else None
    a = u.picture({**REST}) if ps is None else engine.frame(u, dict(ps[1], blink=False), arrows=False); return u, a.compose(('fxback', 'fxfront'))


if __name__ == '__main__':
    H = Path(__file__).resolve().parent; (H / 'pics').mkdir(exist_ok=True); out = {}; rows = []
    for b, l in BR.items():
        out[b] = {}; rows.append([])
        for k in l:
            u, im = shot(k); x0, y0, x1, y1 = im.getbbox(); w, h = max(64, x1 - x0), max(64, y1 - y0); x = (x0 + x1 - w) // 2; im = im.crop((x, y1 - h, x + w, y1)); im.save(H / 'pics' / (u.id + '.png'), optimize=True); out[b][u.name] = [u.id, w, h, getattr(u, 'scale', 1)]; rows[-1].append(im)
    (H / 'pics.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8'); print({b: len(l) for b, l in out.items()})
    if len(sys.argv) > 1:                                                      # слева обычные бойцы: боги не должны быть заметно больше
        from PIL import Image
        o = Image.new('RGB', (1000, 860), (74, 80, 76)); near = ['hero/idle64/hero_paladin', 'folk/idle64/kr_viking', 'sorcerer/idle64/charodey', 'folk/idle64/op_latnik', 'archer/idle64/snayper']
        for j, r in enumerate(rows):
            import glob
            f = (glob.glob(str(_A / (near[j] + '*.png'))) or [None])[0]
            for i, im in enumerate(([Image.open(f).convert('RGBA')] if f else []) + r): z = im.resize((im.width * 2, im.height * 2), 0); o.paste(z, (i * 200 + 100 - z.width // 2, j * 170 + 166 - z.height), z)
        o.save(sys.argv[1])
