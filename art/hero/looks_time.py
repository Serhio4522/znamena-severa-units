"""Маг, ветка времени: пять обликов и их критические удары (позы)."""
import math
from kit import d, ramp, M, INK
from heroes import *
from heroes import Mag, K
M.update(sand=ramp('5a3a34', '9a6a4a', 'd8ac74', 'f4d8a4', 'fffae0'), copper=ramp('3a1a28', '74382e', 'b8653e', 'e89a62', 'ffd6a4'), chrono=ramp('0d2036', '16405c', '247488', '56b4b4', 'b4f0e0'), plum=ramp('1e1030', '3c1c50', '66306e', '985090', 'd890bc'))

# ================================================================== Маг: время
def dial(a, x, y, r, rim='copper', face_='linen', h=0, m=0, hands=K, ink=True, n=12):
    """циферблат; h и m — куда смотрят стрелки, градусы"""
    if r < 9:                                                  # маленькие часы: светлый круг и две чёткие стрелки, без рисок
        a.E(rim, x, y, r, r, vol=1, ink=ink); a.E(face_, x, y, r - 1.7, r - 1.7, vol=0, ink=False, lift=1)
        for q, L in ((h, .42), (m, .62)): u, v = d(q); a.l(hands, 3 if isinstance(hands, str) else 0, 1.2, x, y, x + u * r * L, y + v * r * L)
        return
    a.E(rim, x, y, r, r, vol=2, ink=ink); a.E(face_, x, y, r * .86, r * .86, vol=1, ink=False)
    for i in range(n):
        u, v = d(i * 360 / n); a.l(hands if isinstance(hands, str) else rim, 3, 2.4 if i % 3 == 0 else 1.2, x + u * r * .68, y + v * r * .68, x + u * r * .79, y + v * r * .79)
    for q, L, w in ((h, .4, 1.8), (m, .64, 1.2)): u, v = d(q); a.L(hands if isinstance(hands, str) else rim, w * 1.6, x, y, x + u * r * L * 1.1, y + v * r * L * 1.1, vol=0)
    a.E(rim, x, y, max(1, r * .1), max(1, r * .1), vol=0, ink=False, lift=1)
# часы каждого героя: обод, лицо, стрелки, риски, что торчит по краю. Те же часы стоят и лежат на поле, props_time.py
CLOCK = dict(vremya=('copper', 'linen', K, 'copper', 'cog'), mgnoveniya=('gold', 'white', 'chrono', 'gold', 'sun'), chasy=('silver', 'navy', 'ice', 'ice', 'spike'), vspyat=('copper', 'plum', 'sand', 'sand', 'saw'), minuvshee=('gold', 'dusk', 'aqua', 'gold', 'bars'))
def clockface(a, x, y, r, look, ky=1., thick=0):
    """цельный циферблат: край, обод, лицо, деления. ky < 1 — часы лежат на земле, thick — толщина обода"""
    rim, face_, _, mark, edge = CLOCK[look]; at = lambda q, k, dy=0: (x + d(q)[0] * r * k, y + d(q)[1] * r * k * ky + dy)
    for dy, low in ([(thick, -2)] if thick else []) + [(0, 0)]:
        kw = dict(lift=low, vol=0 if low else 1)
        if edge == 'cog':
            for i in range(12): a.P(rim, *at(i * 30 - 7, .9, dy), *at(i * 30 - 5, 1.17, dy), *at(i * 30 + 5, 1.17, dy), *at(i * 30 + 7, .9, dy), **kw)
        if edge == 'saw':
            for i in range(14): q = i * 360 / 14; a.P(rim, *at(q - 13, .9, dy), *at(q - 11, 1.2, dy), *at(q + 11, .95, dy), **kw)
        if edge == 'sun':
            for i in range(12): a.P(rim, *at(i * 30 - 8, .92, dy), *at(i * 30, 1.28 if i % 3 == 0 else 1.14, dy), *at(i * 30 + 8, .92, dy), **kw)
        if edge == 'spike':
            for i in range(8): k = i % 2; a.P(rim if not k else 'ice', *at(i * 45 - (5 if k else 9), .92, dy), *at(i * 45, 1.14 if k else 1.32, dy), *at(i * 45 + (5 if k else 9), .92, dy), **kw)
        if edge == 'bars':
            for i in range(12): a.L(rim if i % 3 else 'aqua', max(1.6, r * .1), *at(i * 30, .9, dy), *at(i * 30, 1.14 if i % 3 else 1.22, dy), **kw)
        a.E(rim, x, y + dy, r, r * ky, vol=0 if low else 2, lift=low)
    a.E(rim, x, y, r * .87, r * .87 * ky, vol=0, ink=False, lift=-2); a.E(face_, x, y, r * .82, r * .82 * ky, vol=1, ink=False, lift=-1 if face_ in ('navy', 'plum', 'dusk') else 0)
    if r >= 14:
        a.l(rim, 4, max(1, r * .045), *[v for q in range(-75, 16, 15) for v in at(q, .94)])
        if face_ in ('linen', 'white'): a.E(face_, x, y, r * .5, r * .5 * ky, vol=0, ink=False, lift=-1); a.E(face_, x, y, r * .44, r * .44 * ky, vol=0, ink=False)
        else: [a.star(*at(q, k), 'white', 1) for q, k in ((40, .42), (160, .5), (255, .38))]
    for i in range(12):
        if r >= 14 or i % 3 == 0: a.l(mark, 1 if face_ in ('linen', 'white') else 3, max(1, r * (.1 if i % 3 == 0 else .05)), *at(i * 30, .56 if i % 3 == 0 else .66), *at(i * 30, .74))
def clockhand(a, x, y, L, q, look, w=3., ky=1.):
    """стрелка: остриё, утолщение и хвостик; контур отделяет её от лица часов"""
    m = CLOCK[look][2]; u, v = d(q); f = lambda k, s: (x + u * k - v * s, y + (v * k + u * s) * ky)
    a.P(m, *f(L, 0), *f(L * .62, w * .95), *f(L * .5, w * .4), *f(-L * .2, w * .5), *f(-L * .2, -w * .5), *f(L * .5, -w * .4), *f(L * .62, -w * .95), vol=0, ink=not isinstance(m, tuple))
    if not isinstance(m, tuple): a.l(m, 4, 1, *f(0, 0), *f(L * .7, 0))
def bigclock(a, x, y, r, look, h, m, ky=1., thick=0):
    clockface(a, x, y, r, look, ky, thick); clockhand(a, x, y, r * .48, h, look, max(1.8, r * .11), ky); clockhand(a, x, y, r * .74, m, look, max(1.4, r * .08), ky); a.E(CLOCK[look][0], x, y, max(1.4, r * .11), max(1.2, r * .11 * ky), vol=0, lift=1)
def hourglass(a, x, y, s=1, q=.5, ang=0, frame='copper', sand='sand', up=False):
    """песочные часы: q — сколько песка уже внизу; up — песок течёт вверх"""
    with a.at(x, y, ang, s):
        a.P('ice', -5, -8, 5, -8, 4.4, -3.4, 1, 0, 4.4, 3.4, 5, 8, -5, 8, -4.4, 3.4, -1, 0, -4.4, -3.4, vol=2)
        k = 1 - q; a.flat(sand, 2, -4 * k, -1 - 5.6 * k, 4 * k, -1 - 5.6 * k, .6, -.4, -.6, -.4); a.flat(sand, 3, -4.2, 7.4, 4.2, 7.4, 3.6 * q + .4, 7 - 5 * q, -3.6 * q - .4, 7 - 5 * q); a.l(sand, 4 if up else 3, 1.2, 0, -2, 0, 6)
        for k in (-1, 1): a.L(frame, 2.8, -6, k * 8.6, 6, k * 8.6, vol=1); a.L(frame, 1.4, k * 5.6, -8, k * 5.6, 8, vol=0)
        a.l('white', 4, 1, -3, -6.4, -2.6, -4)
def cog(a, x, y, r, mat='copper', q=0, n=8):
    for i in range(n): u, v = d(i * 360 / n + q); a.L(mat, r * .42, x + u * r * .7, y + v * r * .7, x + u * r * 1.12, y + v * r * 1.12, vol=0)
    a.E(mat, x, y, r * .86, r * .86, vol=2, ink=False); a.E(K, x, y, r * .3, r * .3, vol=0, ink=False)
def motes(a, p, mat='sand', n=8, r=25, y=34, back=1, high=26):
    """песчинки кружат вокруг; back=-1 — против часовой и вверх"""
    for i in range(n):
        t = (p.t * back + i / n) % 1; u = i * 137.5 + p.t * 360 * back / 1; x = 31 + r * math.cos(math.radians(u)) ; a.tone(mat, 4 if i % 2 else 3, x, y + high * (.5 - t), *((x + 1, y + high * (.5 - t)) if i % 3 == 0 else ()))


class Chrono(Mag):
    """общий для ветки времени: зелёно-синяя мантия, медные механизмы, песочные часы на посохе"""
    robe_, trim, lap, hair, sleeve, cuff, smear = 'chrono', 'copper', 'navy', 'white', 'chrono', 'copper', 'aqua'; cape_ = 'navy'; q = .5; up = False; beard_ = 2; wlen = 31; turn = 1      # turn: куда бегут стрелки в миг чар, 0 — стоят
    def back(self, a, p): cape(a, p, self.cape_, 20, 59, trim=self.trim)
    def body(self, a, p):
        s = p.sway; robe(a, p, self.robe_, 11.6, 15, 60, self.trim, 32, 4); a.P(self.lap, 26.6, 34, 35.4, 34, 37 + s, 57, 25 + s, 57, vol=2); a.l(self.trim, 3, 1.2, 26.6, 35, 25.2 + s, 56); a.l(self.trim, 3, 1.2, 35.4, 35, 36.8 + s, 56)
        for i in range(3): a.l(self.trim, 3, 1, 29.6, 52 + i * 2.2, 32.6, 52 + i * 2.2)
        belt(a, 47, 11.6, 'leath', self.trim); chain(a, 34, 48, 41, 51, self.trim); dial(a, 41.4, 53, 3.6, self.trim, 'linen', 40, 150, n=4); self.neck(a, p)
    def neck(self, a, p): a.S(self.trim, 17, 36, 22, 31.6, 31, 34.4, 40, 31.6, 45, 36, 38, 38.4, 31, 40.4, 24, 38.4, vol=2)
    def whiskers(self, a, p):
        s, h = p.sway, self.hair
        if self.beard_ == 2:
            a.S(h, 21, 27, 25, 30, 31, 28.6, 37, 30, 42.4, 26.6, 43, 34, 39 + s, 42, 32 + s * 1.4, 48, 26 + s, 43, 21, 35, vol=4)
            for x in (27, 31, 35.4): a.l(h, 1, 1.1, x, 34, x + s * .8, 41)
        elif self.beard_ == 1: a.S(h, 21, 27, 25, 30, 31, 28.6, 37, 30, 42.4, 26.6, 42, 33, 37, 38, 31.6, 39, 26, 37.6, 22, 33, vol=3)
        if self.beard_: a.S(h, 23.6, 29.4, 31, 27, 39.6, 29.2, 36, 32, 31, 30.4, 26.6, 32.2, vol=1)
    def mane(self, a, p): a.S(self.hair, 17.6, 33, 18, 17, 42, 17, 44.6, 33, 40, 36, 22, 36, vol=2)
    def head(self, a, p): self.mane(a, p); face(a, p, 'skin', self.hair); self.whiskers(a, p); self.hat(a, p)
    def hat(self, a, p):
        s = p.sway; witchhat(a, self.robe_, self.trim, 23, (13 + s, 5), 20, 15); dial(a, 31.4, 7.6, 7, self.trim, 'linen', -50, 40)
    def offhand(self, a, p):
        chain(a, 0, 1, 0, 8, self.trim); self.palm(a); dial(a, 0 + p.sway, 11, 5.6, self.trim, 'linen', 120, -20 + p.sway * 40, n=4)
    def weapon(self, a, p):
        rod(a, 23, 18, 'wood', 3.6, (-12, 6), self.trim); a.S(self.trim, -3, -20, 3, -20, 5.4, -25, -5.4, -25, vol=1); hourglass(a, 0, -34, .98, self.q + .12 * p.sway, 0, self.trim, up=self.up)
    def aura(self, a, p):
        z = getattr(p, 'dial', 0)
        if z and self.id not in ('hero_mag_chasy', 'hero_mag_minuvshee'): bigclock(a, 31, 13, 27 * z, self.id[9:], getattr(p, 'hh', 0), getattr(p, 'mm', 0))      # эти двое носят часы за спиной всегда
    def fx(self, a, p):
        if 3 <= p.f <= 8:
            x, y = p.hand
            for i in range(6): u, v = d(i * 60 + p.f * 25 * self.turn); a.star(x + u * (8 + p.f), y - 32 + v * (8 + p.f), self.smear, 2)
    def arrow(self, a, y0, y1=None): dart(a, self.smear, y0, 17, 5.2)


class Vremya(Chrono):
    id, name, tier = 'hero_mag_vremya', 'Повелитель времени', 2
    look = 'Шляпа с циферблатом, мантия цвета морской волны, на поясе карманные часы. В навершии посоха пересыпается песок.'


class Mgnoveniya(Chrono):
    id, name, tier = 'hero_mag_mgnoveniya', 'Дарящий мгновения', 3
    robe_, lap, sleeve, cape_, trim, cuff, hair = 'white', 'chrono', 'white', 'chrono', 'gold', 'gold', 'white'; smear = 'sand'
    look = 'Светлая мантия и капюшон с золотой каймой, за плечами крутятся шестерни. На ладони висят маленькие песочные часы: чужой лишний миг.'
    def back(self, a, p):
        cog(a, 10, 27, 8, 'gold', p.t * 45); cog(a, 52, 25, 6, 'copper', -p.t * 45 + 12); Chrono.back(self, a, p)
    def head(self, a, p):
        a.S('chrono', 13, 36, 12.6, 21, 17, 9, 27, 3, 38, 3.4, 47, 11, 50, 22, 49, 35, 42, 40, 21, 40, vol=4); a.S(K, 18, 31, 19, 18.6, 25, 12.4, 32, 11, 40, 13, 45, 20, 45, 31, 40, 36, 23, 36, vol=0, ink=False)
        with a.at(1, 1): face(a, p, 'skin', self.hair)
        with a.at(1, 1): self.whiskers(a, p)
        a.L('gold', 2.6, 17.4, 31, 18.4, 18.4, 24.6, 12, 32, 10.4, 40.4, 12.6, 45.8, 20, 46, 30, vol=1); hourglass(a, 32, 7.6, .62, .5, 0, 'gold')
    def offhand(self, a, p): self.palm(a); hourglass(a, 0, -13 - p.sway * 1.4, .86, .5 + .2 * p.sway, 8 * p.sway, 'gold'); a.star(8, -20 - p.sway, 'sand', 1); a.star(-8, -8 + p.sway, 'sand', 1)
    def weapon(self, a, p):
        rod(a, 24, 18, 'white', 3.6, (-14, -2, 7), 'gold'); ring(a, 0, -33, 9, 9, 'gold', 1, 4.4); ring(a, 0, -33, 9, 9, 'gold', 3, 2.2); hourglass(a, 0, -33, .66, .5, 0, 'gold')


class Chasy(Chrono):
    id, name, tier = 'hero_mag_chasy', 'Остановивший часы', 4
    robe_, lap, sleeve, cape_, trim, cuff, hair = 'navy', 'ice', 'navy', 'black', 'silver', 'silver', 'white'; turn = 0; smear = 'ice'; wlen = 34
    look = 'За спиной огромные часы, и стрелки на них стоят. Корона из шестерни, иней на бороде. Посох — часовая стрелка, снятая с башни.'
    def back(self, a, p):
        dial(a, 31, 15, 29, 'silver', 'navy', getattr(p, 'hh', -52), getattr(p, 'mm', 24), 'ice'); Chrono.back(self, a, p)
    def neck(self, a, p): furcollar(a, 'white', 14.6, 35, 4)
    def head(self, a, p):
        Chrono.mane(self, a, p); face(a, p, 'skin', 'white', glow='ice'); self.whiskers(a, p)
        a.S('white', 18.6, 20, 21, 13, 31, 10, 41, 13, 44, 20, 37, 17, 31, 18.6, 25, 17, vol=2)
        for i, h in ((-2, 5), (-1, 7), (0, 10), (1, 7), (2, 5)): x = 31.4 + i * 5.6; a.P('silver', x - 2.6, 10 + abs(i), x + i * .8, 8 - h * 1.1 + abs(i), x + 2.6, 10 + abs(i), vol=1)
        a.S('silver', 17.6, 15, 24, 11.4, 31, 10.4, 39, 11.4, 45, 15, 44.4, 10.4, 31, 6, 18.4, 10.4, vol=2); a.gem('ice', 31.4, 9, 2.8)
    def offhand(self, a, p): self.palm(a); [a.P('ice', x, -7 - h, x + 2.4, -4 - h * .3, x, -1, x - 2.4, -4 - h * .3, vol=1) for x, h in ((-5, 3), (5, 4), (0, 8))]
    def weapon(self, a, p):
        a.L('silver', 3.4, 0, 17, 0, -26, vol=1); ring(a, 0, -20, 4.6, 4.6, 'silver', 1, 4); ring(a, 0, -20, 4.6, 4.6, 'silver', 3, 2); a.P('silver', 0, -45, 6, -32, 1.6, -33.4, 1.6, -26, -1.6, -26, -1.6, -33.4, -6, -32, vol=2); a.l('ice', 3, 1.6, 0, -40, 0, -30); a.gem('ice', 0, 17, 2)
    def aura(self, a, p):
        for i in range(6): x, y = d(i * 60 + 20); a.star(31 + x * 29, 30 + y * 27, 'ice', 1)      # пылинки застыли в воздухе
        Chrono.aura(self, a, p)


class Vspyat(Chrono):
    id, name, tier = 'hero_mag_vspyat', 'Идущий вспять', 3
    robe_, lap, sleeve, cape_, trim, cuff, hair = 'plum', 'copper', 'plum', 'chrono', 'copper', 'copper', 'hair'; beard_ = 1; turn = -1; up = True; q = .3
    look = 'Идёт против времени и молодеет: борода снова тёмная. Дорожный плащ, часы без стрелок на груди, песок в посохе сыплется вверх, а следом тянется его вчерашняя тень.'
    def ghost(self, a, p, k, w):
        x = k - p.sway * 1.4; m = a.img[..., 3] > 0; a.S('aqua', 18 + x, 58, 17 + x, 38, 20 + x, 30, 13 + x, 18, 27 + x, 12, 33 + x, -4, 38 + x, 12, 49 + x, 19, 42 + x, 30, 46 + x, 40, 46 + x, 58, vol=0, ink=False, lift=w); a.img[(a.img[..., 3] > 0) & ~m, 3] = 120 if w else 70
    def aura(self, a, p):
        self.ghost(a, p, -7, 1); self.ghost(a, p, -13, 0); Chrono.aura(self, a, p)
    def back(self, a, p): cape(a, p, self.cape_, 20, 59, trim='copper'); a.L('leath', 6, 12, 33, 20, 30, vol=2)
    def neck(self, a, p): a.S('chrono', 16, 37, 21, 31, 31, 33.4, 41, 31, 46, 37, 39, 41, 31, 42.6, 23, 41, vol=3); dial(a, 31, 41.6, 4.6, 'copper', 'linen', 0, 0, 'linen', n=4)
    def hat(self, a, p):
        s = p.sway; a.S('plum', 20, 14, 22, 1, 28, -6, 24 - s, -13, 15 - s * 2, -14 + s, 20 - s, -8, 22, -2, 21, 6, vol=3); a.S('plum', 20.6, 14, 23, 1, 30, -5, 37, 1, 42, 14, vol=4)
        a.S('plum', 11, 18, 20, 11.6, 31, 10.4, 42, 11.4, 53, 17, 44, 20.4, 31, 18.4, 19, 21, vol=3); a.S('copper', 20.6, 12.6, 31, 9.8, 42, 12, 41.4, 8, 31, 5.6, 21.4, 8.4, vol=1); cog(a, 38, 9.4, 4.4, 'copper', -s * 14)


class Minuvshee(Chrono):
    id, name, tier = 'hero_mag_minuvshee', 'Хозяин минувшего', 4
    robe_, lap, sleeve, cape_, trim, cuff, hair = 'dusk', 'white', 'dusk', 'plum', 'gold', 'gold', 'white'; beard_ = 0; turn = -1; up = True; q = .2; smear = 'aqua'; wlen = 33
    look = 'Отмотал собственные годы: лицо молодое, а волосы остались седыми. Вокруг плывёт кольцо часов, стрелки бегут назад. Большие песочные часы в посохе перевёрнуты, песок летит вверх.'
    def back(self, a, p):
        ring(a, 31, 19, 26, 26, 'gold', 1, 5); ring(a, 31, 19, 26, 26, 'gold', 3, 2.4)
        for i in range(12): u, v = d(i * 30 - p.t * 30); a.L('gold', 2.4 if i % 3 else 4, 31 + u * 23, 19 + v * 23, 31 + u * 28, 19 + v * 28, vol=0)
        for q, L in ((getattr(p, 'mm', -p.t * 360), 21), (getattr(p, 'hh', 40 - p.t * 30), 15)): u, v = d(q); a.L('aqua', 2.4, 31, 19, 31 + u * L * 1.1, 19 + v * L * 1.1, vol=0)
        Chrono.back(self, a, p)
    def neck(self, a, p):
        a.S('gold', 15, 37, 14, 29, 20, 32, 31, 35, 42, 32, 48, 29, 47, 37, 39, 40, 31, 42, 23, 40, vol=2); a.gem('aqua', 31, 38, 2.8)
    def mane(self, a, p): s = p.sway; a.S('white', 15 - s, 44, 16, 26, 17, 13, 24, 6, 33, 4.6, 42, 8, 46.6, 17, 46, 30, 48 - s, 43, 42 - s * .5, 40, 38, 36, 24, 36, 20 - s * .5, 42, vol=4)
    def head(self, a, p): self.mane(a, p); face(a, p, 'skin', 'dusk', glow='aqua'); self.hat(a, p)
    def hat(self, a, p):
        a.S('white', 18, 23, 19, 12, 26, 6, 35, 5.4, 43, 10, 45, 21, 41, 16.6, 36, 14.6, 30, 19, 25, 16, vol=3); a.L('gold', 2.4, 17.6, 15.4, 24, 11.6, 31.6, 10.6, 39, 11.4, 45, 14.6, vol=1); hourglass(a, 31.6, 5, .6, .3, 0, 'gold', 'aqua')
    def offhand(self, a, p): self.palm(a); dial(a, 0, -11 - p.sway, 8, 'gold', 'navy', 60 - p.sway * 30, -p.t * 360, 'aqua', n=4)
    def weapon(self, a, p):
        rod(a, 22, 18, 'gold', 3.4, (-10, 4), 'dusk'); a.S('gold', -3, -19, 3, -19, 7, -24, -7, -24, vol=1); hourglass(a, 0, -35, 1.16, self.q, 0, 'gold', 'aqua', up=True); [a.star(k * 9, -38 - p.sway * k * 2, 'aqua', 1) for k in (-1, 1)]
    def aura(self, a, p): motes(a, p, 'aqua', 9, 27, 32, -1, 44); Chrono.aura(self, a, p)


ALL = [Vremya, Mgnoveniya, Chasy, Vspyat, Minuvshee]


# ------------------------------------------------------------------ критические удары
def P(u, *ks, pose='attack'):
    """ks — чем кадр отличается от стойки"""
    import rig; r = rig.rest(u); out = []
    for i, k in enumerate(ks): q = dict(r); q.update(th=90, smear=None, pose=pose, shot=0, stride=0, k=1, charge=0); q.update(k); q.update(hang=k.get('hang', q['wa'] if 'wa' in k else 180), f=i, t=i / 9); out.append(q)
    return out
SHOT = dict(hand=(54, 37), wa=58, lean=8, dx=5, bob=1, mouth=1, stride=.6)
def spinback(u):
    """Повелитель времени: свободной рукой заводит часы за спиной, как ключом, и посох бьёт накопленным временем"""
    L = leads
    return P(u, L(.3, (9, 38), 0, hand=(48, 34), bob=1), L(.7, (3, 27), -14, hand=(47, 26), lean=-4, charge=.4), L(1, (5, 14), -26, hand=(46, 18), lean=-8, bob=2, charge=.8, away=True), L(1.06, (11, 7), -30, hand=(46, 16), lean=-9, bob=2, charge=1.2, away=True, mouth=1),
             dict(SHOT, shot=1, **{k: v for k, v in L(1.1, (9, 30), 58).items()}), dict(SHOT, **dict(L(.95, (9, 33), 58), hand=(52, 36), wa=54)), L(.5, (14, 36), 30, hand=(50, 38), lean=3, dx=2), L(.2, (12, 40), 10, hand=(50, 41)), {})
def giftblow(u):
    """Дарящий мгновения: подбрасывает часы с ладони, успевает ударить дважды, пока они падают"""
    return P(u, dict(off=(14, 40), bob=2), dict(off=(12, 28), hand=(48, 36), wa=0, lean=-3, bob=-1, charge=.4), dict(off=(9, 16), hand=(47, 26), wa=-14, lean=-7, charge=.9, away=True, mouth=1), dict(SHOT, hand=(52, 32), wa=48, off=(8, 14), charge=1.1, away=True, dial=.7, hh=-20, mm=48), dict(SHOT, off=(8, 18), shot=1, dial=.9, hh=0, mm=58),
             dict(hand=(48, 28), wa=-8, off=(8, 20), lean=-4, charge=.9, dial=.9, hh=-10, mm=-8), dict(SHOT, hand=(55, 36), wa=62, off=(9, 24), charge=1.3, dial=1, hh=20, mm=62), dict(hand=(51, 39), wa=26, off=(12, 38), lean=2, bob=1), {})
def stopblow(u):
    """Остановивший часы: удар посохом о землю, и всё замирает вместе с ним. Врага посохом не тычет: бьют сами часы"""
    z = lambda k, m: dict(dial=k, hh=m * .1, mm=m)
    return P(u, dict(hand=(49, 34), wa=4, lean=-2), dict(hand=(48, 24), wa=0, off=(9, 26), lean=-6, bob=-1, away=True, **z(.5, -60)), dict(hand=(48, 17), wa=0, off=(6, 17), lean=-8, bob=-2, dy=-3, away=True, mouth=1, charge=.6, **z(1, -30)), dict(hand=(51, 44), wa=4, off=(7, 30), lean=6, bob=4, **z(1.12, 0)),
             dict(hand=(51, 45), wa=4, off=(6, 22), lean=5, bob=5, charge=1., mouth=1, **z(1.12, 0)), dict(hand=(51, 45), wa=4, off=(5, 17), lean=4, bob=5, charge=1.4, mouth=1, **z(1.12, 0)), dict(hand=(51, 45), wa=4, off=(5, 17), lean=4, bob=5, charge=.8, **z(1.12, 0)), dict(hand=(50, 42), wa=2, off=(9, 30), lean=2, bob=2, **z(.5, 0)), {})
def ghostblow(u):
    """Идущий вспять: отступает во вчерашний день, крутит посохом стрелки назад, а бьёт его вчерашняя тень"""
    return P(u, dict(lean=4, dx=2, stride=.4), dict(hand=(46, 38), wa=-12, lean=-8, dx=-8, stride=-.6, bob=1, spin=0), dict(hand=(43, 32), wa=-26, off=(11, 34), lean=-12, dx=-16, stride=-1, bob=2, charge=.6, sheer=.5, dial=.7, hh=-40, mm=-26), dict(hand=(44, 26), wa=-24, off=(9, 28), lean=-8, dx=-20, charge=1.1, sheer=.8, mouth=1, dial=1, hh=-90, mm=-60),
             dict(hand=(47, 14), wa=-10, off=(5, 15), lean=-7, dx=-14, dy=-2, charge=1.5, sheer=.4, mouth=1, away=True, dial=1.1, hh=-170, mm=-300), dict(hand=(48, 13), wa=2, off=(4, 14), lean=-6, dx=-10, dy=-2, charge=1.2, sheer=.2, mouth=1, away=True, dial=1.05, hh=-220, mm=-520), dict(hand=(48, 20), wa=2, off=(7, 22), lean=-3, dx=-6, charge=.5, dial=.7, hh=-240, mm=-640), dict(hand=(49, 34), wa=0, dx=-2), {})
def rewind(u):
    """Хозяин минувшего: взлетает, держит часы над собой, стрелки несутся назад, и прошлое само обрушивается на врага"""
    z = lambda k, h, m: dict(dial=k, hh=h, mm=m)
    return P(u, dict(hand=(48, 34), wa=2, off=(13, 36), bob=2), dict(hand=(48, 22), wa=-4, off=(9, 24), dy=-3, lean=-4, charge=.5, away=True, **z(.6, -20, -90)), dict(hand=(49, 14), wa=8, off=(5, 17), dy=-7, lean=-6, charge=1, away=True, mouth=1, **z(1.05, -60, -260)), dict(hand=(50, 13), wa=16, off=(3, 14), dy=-9, lean=-6, charge=1.3, away=True, mouth=1, **z(1.15, -110, -500)),
             dict(hand=(50, 13), wa=20, off=(3, 13), dy=-9, lean=-6, charge=1.6, away=True, mouth=1, **z(1.2, -170, -760)), dict(hand=(52, 11), wa=24, off=(2, 11), dy=-11, lean=-8, charge=1.8, away=True, mouth=1, **z(1.25, -230, -980)), dict(hand=(52, 13), wa=20, off=(3, 14), dy=-9, lean=-6, charge=1.2, away=True, **z(1.15, -260, -1080)), dict(hand=(50, 26), wa=8, off=(8, 28), dy=-4, lean=-2, charge=.4, **z(.6, -270, -1100)), {})
def wind(u, *ks):
    """10 кадров умения. Стрелки идут за руками: минутная — за посохом, часовая — за свободной рукой"""
    import rig; out = []
    for i, k in enumerate(ks): q = dict(rig.rest(u)); q.update(pose='skill', shot=0, smear=None, k=min(1, i / 3) if i < 7 else .4, charge=0, sway=math.sin(i * .9)); q.update(k); q.update(hang=k.get('hang', q['wa']), f=i, t=i / 9); out.append(q)
    return out
def leads(k, off, wa, **o): h = math.degrees(math.atan2(off[0] - 18, 37 - off[1])); return dict(dict(dial=k, off=off, wa=wa, hh=h, mm=wa), **o)
def slowing(u):
    """Вязкое время: свободная рука ведёт часовую стрелку по кругу, посох — минутную; к концу всё идёт еле-еле"""
    L = leads; return wind(u, L(.3, (10, 40), -6, hand=(48, 37)), L(.62, (5, 30), -26, hand=(46, 28), lean=-4, charge=.4), L(.92, (4, 19), -34, hand=(46, 22), lean=-7, bob=1, charge=.8), L(1.04, (8, 11), -8, hand=(48, 20), lean=-3, bob=-1, mouth=1, charge=1.1),
                L(1., (12, 8), 46, hand=(54, 30), lean=6, dx=2, mouth=1, charge=1.2), L(1., (13, 8), 54, hand=(54, 32), lean=7, dx=2, mouth=1, charge=.8), L(1., (13, 9), 58, hand=(54, 33), lean=7, dx=2, charge=.5), L(.9, (12, 14), 60, hand=(54, 34), lean=6, dx=2), L(.5, (11, 30), 30, hand=(51, 38), lean=2), {})
def giving(u):
    """Лишний миг: поднимает часы на ладони над головой и отпускает их своему"""
    L = leads; return wind(u, L(.3, (12, 42), 0, bob=2), L(.6, (9, 32), -8, hand=(48, 36), lean=-2, bob=2, charge=.3), L(.9, (6, 20), -14, hand=(47, 30), lean=-5, bob=-1, charge=.6), L(1.05, (8, 9), -4, hand=(48, 26), lean=-2, bob=-3, mouth=1, charge=1.), L(1.05, (13, 4), 18, hand=(50, 28), lean=3, bob=-3, mouth=1, charge=1.1),
                L(1., (14, 5), 30, hand=(51, 31), lean=4, bob=-2, charge=.6), L(1., (13, 7), 34, hand=(51, 32), lean=3, bob=-1), L(.8, (11, 18), 24, hand=(50, 35), lean=2), L(.4, (12, 32), 10, hand=(50, 39)), {})
def stopping(u):
    """Застывший миг: раскручивает стрелки, бьёт посохом оземь, и всё встаёт: последние кадры не движутся"""
    L = leads; top = L(1, (6, 22), 0, hand=(50, 45), lean=5, bob=4, sway=0, mouth=1, hh=0, mm=0); return wind(u, L(.5, (9, 34), 0, hand=(48, 38), mm=60, hh=-40), L(1, (6, 24), 0, hand=(48, 28), lean=-4, bob=-1, mm=190, hh=-20, charge=.5), L(1, (5, 15), 0, hand=(48, 18), lean=-7, bob=-2, dy=-3, mm=320, hh=-8, mouth=1, charge=.9), L(1, (5, 13), 0, hand=(48, 15), lean=-8, bob=-2, dy=-5, mm=348, hh=-2, mouth=1, charge=1.2),
                top, top, top, dict(top, mouth=0), L(1, (9, 32), 0, hand=(50, 42), lean=2, bob=2, hh=0, mm=0), {})
def backing(u):
    """Шаг в прошлое и Откат: посох проводит стрелку назад, от врага за плечо"""
    L = leads; return wind(u, L(.3, (12, 38), 20, hand=(51, 38), lean=2), L(.6, (12, 28), 44, hand=(54, 33), lean=5, dx=1, charge=.4), L(.9, (12, 14), 50, hand=(54, 30), lean=6, dx=2, charge=.8, mouth=1), L(1.05, (8, 9), 14, hand=(50, 20), lean=-1, bob=-2, mouth=1, charge=1.2),
                L(1.05, (4, 15), -20, hand=(47, 19), lean=-7, dx=-2, bob=-1, mouth=1, charge=1.2), L(1.05, (2, 24), -28, hand=(47, 22), lean=-8, dx=-3, charge=.8), L(1., (2, 29), -30, hand=(47, 23), lean=-8, dx=-3, charge=.4), L(.8, (6, 34), -22, hand=(47, 28), lean=-6, dx=-2), L(.4, (12, 39), -8, hand=(48, 36), lean=-2), {})
for U, f in zip(ALL, (slowing, giving, stopping, backing, backing)): U.act = staticmethod(f)
CRIT = dict(hero_mag_vremya=(spinback, 4), hero_mag_mgnoveniya=(giftblow, 4), hero_mag_chasy=(stopblow, 5), hero_mag_vspyat=(ghostblow, 4), hero_mag_minuvshee=(rewind, 5))
