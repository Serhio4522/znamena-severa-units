"""Боссы: Страж врат держит вход в Долину великанов, Скованный Вожак — выход из неё к Олимпу (просьба автора 31.12). Кроме стойки, ходьбы, двух ударов,
крита и смерти у каждого свои движения способностей: словарь acts, строки листа с теми же именами. Правила способностей — scripts/bosses.gd игры. Оружие огромное и всегда в обеих руках, как у великанов с молотами."""
import sys
from pathlib import Path
_A = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(_A), str(_A / 'giant')]
from giants import *
from giants import K, M, OWN
M.update(granite=ramp('1a1e2c', '39404f', '646c78', '969c9e', 'cdd0c6'), rune=ramp('0c2a44', '14607e', '27a4bc', '6fe4e6', 'e6fffb'), oldiron=ramp('14161f', '2e3440', '565c66', '868c90', 'c2c6bc'), ashen=ramp('1e2030', '3e4458', '6c7488', '9ca6b2', 'd4dcdc'),
         marble=ramp('4a4a5c', '8a8894', 'bcb8b8', 'e2ded6', 'fffcf2'), storm=ramp('14307a', '2c68c8', '5cb0f4', 'b4e8ff', 'ffffff'), blood=ramp('22101c', '4c1624', '7c2028', 'a83a34', 'd8705a'), lichen=ramp('141c1a', '26362a', '3e5434', '5e7442', '8a9a5c'), mantle=ramp('2c2e3e', '5c6072', '949aa6', 'c8ccd0', 'f6f6f0'))
OWN.update({k: M[k] for k in 'granite rune oldiron ashen marble storm blood mantle lichen'.split()})


def glyph(a, p, *pts, w=1.5):
    """знак светится ровно: в глубине тёмный, посередине яркий"""
    a.l(K, 0, w + 2, *pts); a.l('rune', 2, w + .5, *pts); a.l('rune', 3 if p.t % 1 < .5 else 4, max(1, w - .4), *pts)


# ---------------- движения способностей: имя строки -> (позы, кадр удара)
def H(x, y, q, **k): return dict(hand=(x, y), wa=q, **k)
def slam(u):
    """поднял оружие над головой, подпрыгнул и всем весом вбил его в землю перед собой"""
    from crits_giant import _two
    return _two(u, H(45, 45, 50, lean=6, bob=6), H(45, 30, 0, lean=-3, bob=2, away=True), H(44, 21, -34, lean=-8, dy=-5, away=True, mouth=1), H(44, 19, -42, lean=-10, dy=-12, dx=3, away=True, mouth=1), H(46, 21, 0, lean=3, dy=-8, dx=7, away=True, mouth=1, smear=(-42, 0)),
                H(51, 48, 124, lean=18, dx=11, bob=10, stride=1, mouth=1, smear=(-20, 122)), H(51, 49, 126, lean=18, dx=11, bob=11, stride=1, mouth=1), H(51, 48, 122, lean=16, dx=11, bob=9, stride=1), H(48, 43, 84, lean=8, dx=6, bob=4, stride=.5), {})
def call(u):
    """поднял ключ стоймя к небу и держит: скалы наверху отвечают"""
    from crits_giant import _two
    return _two(u, H(45, 42, 30, lean=3, bob=4), H(44, 33, 8, lean=-2, bob=1, away=True), H(43, 24, 0, lean=-5, bob=-1, away=True, mouth=1), H(43, 20, -3, lean=-7, bob=-2, away=True, mouth=1), H(44, 21, 2, lean=-6, bob=-2, away=True, mouth=1),
                H(43, 20, -3, lean=-8, bob=-3, away=True, mouth=1), H(44, 21, 2, lean=-7, bob=-2, away=True, mouth=1), H(43, 21, -2, lean=-6, bob=-2, away=True, mouth=1), H(45, 32, 20, lean=0, bob=0, away=True), {})
def wake(u):
    """согнулся от боли, упёрся оружием и рывком выпрямился с рёвом"""
    from crits_giant import _two
    return _two(u, H(47, 45, 60, lean=6, bob=4), H(48, 48, 84, lean=14, bob=9), H(48, 50, 92, lean=18, bob=12), H(48, 50, 94, lean=18, bob=12), H(47, 47, 78, lean=12, bob=7, mouth=1),
                H(45, 34, 26, lean=-8, bob=-2, stride=.5, mouth=1), H(45, 32, 22, lean=-11, bob=-3, stride=.6, mouth=1), H(45, 33, 26, lean=-10, bob=-3, stride=.6, mouth=1), H(46, 37, 36, lean=-5, bob=-1, stride=.4, mouth=1), {})
def yank(u):
    """подался вперёд, бросил цепь и всем телом рванул её на себя"""
    from crits_giant import _two
    return _two(u, H(44, 40, 30, lean=-5, dx=-3, bob=2), H(42, 38, 10, lean=-10, dx=-6, bob=3, stride=-.4), H(49, 41, 60, lean=10, dx=8, bob=3, stride=.8, mouth=1), H(50, 42, 66, lean=14, dx=12, bob=5, stride=1, mouth=1), H(50, 42, 64, lean=13, dx=12, bob=5, stride=1),
                H(46, 40, 36, lean=-4, dx=4, bob=4, stride=.6, mouth=1), H(43, 39, 16, lean=-15, dx=-5, bob=6, stride=.7, mouth=1), H(43, 39, 12, lean=-17, dx=-7, bob=7, stride=.7, mouth=1), H(45, 41, 30, lean=-7, dx=-3, bob=3, stride=.3), {})
def lash(u):
    """крутится на месте, обрывки цепей летят по кругу"""
    from crits_giant import _two
    return _two(u, H(44, 43, 34, lean=-4, bob=5), H(42, 40, 6, lean=-9, bob=8, stride=-.4), H(46, 38, 40, lean=6, bob=5, stride=.5, mouth=1), H(46, 38, 40, lean=6, bob=5, stride=-.5, mouth=1, mir=1), H(46, 37, 36, lean=6, bob=3, stride=.5, mouth=1),
                H(46, 37, 36, lean=6, bob=3, stride=-.5, mouth=1, mir=1), H(46, 38, 40, lean=6, bob=4, stride=.5, mouth=1), H(46, 39, 44, lean=4, bob=5, stride=-.5, mir=1), H(46, 41, 50, lean=8, bob=6, stride=.5), {})


class StrazhVrat(Mauler):
    id, name, tier, skill = 'strazh_vrat', 'Страж врат', 4, ''
    scale = 1.62; size = .92; tall = 9; long = 6; aw = 14.6; fs = 1.36; skin = glove = sleeve = 'granite'; smear = 'ice'; hand = (48, 41); off = (33, 52); sh = (47, 32); so = (14, 32); wlen = 30; swidth = 14; haft = 17
    look = 'Первые великаны высекли его из той же скалы, что и врата, и вложили в руки ключ. С тех пор он не спал ни одной ночи.'

    acts = dict(slam=(slam, 5), call=(call, 4), wake=(wake, 5))

    def legs(self, a, p):
        glegs(a, p, 'granite', 'granite', plate='granite', w=14, wide=9.6)
        for k in (-1, 1): x = 30 + k * 9.6 + p.stride * k * 7; a.S('lichen', x - 6, 55, x - 2, 52.6, x + 3, 54, x + 1, 57, x - 4, 57.6, vol=1, ink=False)
    def body(self, a, p):
        a.S('granite', 9, 34, 14, 26.6, 24, 23.6, 38, 23.6, 48, 26.6, 53, 34, 50, 44, 43, 52.6, 31, 55, 19, 52.6, 12, 44, vol=7)
        a.l('granite', 0, 1.5, 12, 41, 20, 43.6); a.l('granite', 0, 1.5, 50, 40, 42, 43); a.l('granite', 1, 1.3, 15, 47, 21, 48.6); a.l('granite', 1, 1.3, 46, 47, 41, 48)
        a.P('oldiron', 18.6, 53, 18.6, 34, 23, 28, 31, 25.6, 39, 28, 43.4, 34, 43.4, 53, vol=3); a.P('rune', 21.4, 51, 21.4, 35, 25, 30.4, 31, 28.4, 37, 30.4, 40.6, 35, 40.6, 51, vol=0, ink=False, lift=-2)      # в груди такие же створки, как на вратах
        a.P('granite', 22.2, 50.6, 22.2, 35.6, 25.4, 31.4, 30.2, 29.8, 30.2, 50.6, vol=2, ink=False); a.P('granite', 39.8, 50.6, 39.8, 35.6, 36.6, 31.4, 31.8, 29.8, 31.8, 50.6, vol=2, ink=False)
        for k in (-1, 1): x = 31 + k * 4.8; glyph(a, p, x, 34.4, x + k * 2.2, 37, x, 39.6, x - k * 2, 37, x, 34.4, w=1.2); glyph(a, p, x, 42.4, x, 48, w=1.2); a.L('oldiron', 1.6, 31 + k * 12, 38, 31 + k * 8.4, 38, vol=1); a.L('oldiron', 1.6, 31 + k * 12, 47, 31 + k * 8.4, 47, vol=1)
        a.L('oldiron', 4.4, 15, 51.6, 31, 53.4, 47, 51.6, vol=2); a.E('oldiron', 31, 53.4, 4.6, 4.2, vol=3); a.l('oldiron', 4, 1.3, 28.4, 52, 31, 50.6); a.l('rune', 3, 1.2, 31, 51.6, 31, 55)
        for k in (-1, 1):                                                     # плечи — неотёсанные глыбы, поросшие мхом
            with over(a), a.at(31 + k * 19.6, 29.6, 0, k, 1):
                a.P('granite', -9, 5, -10, -4, -4, -10.6, 5, -10, 11, -3.6, 11.4, 5, 5, 9.6, -4, 9, vol=6); a.l('granite', 1, 1.5, -5, -6, 1, -2, 0, 5); a.l('granite', 1, 1.3, 1, -2, 8, -4); a.l('granite', 4, 1.4, -7, -5, -3, -9, 4, -8.6)
                a.S('lichen', -9, -4, -4, -11.4, 4, -11.2, 8, -7, 3, -6.4, 1, -3.4, -2, -6, -5, -2.6, vol=2, ink=False); a.l('lichen', 4, 1.3, -5, -8.6, -1, -10, 3, -9.6); a.L('oldiron', 2.2, -8, 6.6, 3, 8.6, 10.6, 5, vol=1)
    def head(self, a, p):
        with hd(a, .84, 1):
            a.P('granite', 15, 36, 14, 14, 19, 5, 31, 1.6, 43, 5, 48, 14, 47, 36, 40, 43.6, 31, 46, 22, 43.6, vol=6)      # голова — тёсаный столб с прорезью для глаз
            a.P(K, 18.4, 18.8, 31, 21, 45, 18.6, 44.4, 26.4, 31, 28.6, 19, 26.6, vol=0, ink=False)
            for x in (24.8, 38.4): p.blink or p.hurt or (a.S('rune', x - 3.6, 21.6, x + 3.4, 22.2, x + 3, 25.6, x - 3, 25.2, vol=0, ink=False, lift=1), a.tone('rune', 4, x, 22.6), a.tone('rune', 4, x - 1, 22.6))
            a.P('granite', 14, 19.4, 15, 13, 31, 16.4, 47.4, 13, 48.4, 19.4, 31, 22.6, vol=4); a.L('granite', 5.6, 31.4, 24, 31.4, 32.6, vol=3)      # тяжёлый лоб и нос
            a.l(K, 0, 1.8, 24, 37, 31, 36, 39, 37); [a.l('granite', 0, 1.3, x, 37.4, x, 42) for x in (26.6, 31, 35.6)]; p.mouth and a.P(K, 24, 36, 39, 36, 37, 41.6, 26, 41.6, vol=0, ink=False)
            a.S('lichen', 15, 9.6, 20, 2, 31, -1.6, 42, 1.6, 47.6, 10, 42, 8, 39, 12, 34, 7, 29, 10, 25, 6.4, 21, 11, vol=2, ink=False); a.l('lichen', 4, 1.5, 22, 3.4, 31, .6, 39, 2.4)
            glyph(a, p, 27.4, 13, 31.4, 7.6, 35.4, 13, w=1.4)
            for k in (-1, 1):
                with a.at(31.4 + k * 15, 12, 0, k, 1): a.P('oldiron', -2, -3, 4, -6, 6, 3, 0, 7, vol=2); a.P('granite', 3, -4, 8, -9, 9.6, -20, 13, -8, 9, 3, 4, 4, vol=3)
    def weapon(self, a, p):                                                   # ключ от врат: кольцо у рук, бородка наверху
        ring(a, 0, 25, 8.4, 8.4, 'oldiron', 1, 6.6); ring(a, 0, 25, 8.2, 8.2, 'oldiron', 3, 3); ring(a, -.8, 24.2, 8, 8, 'oldiron', 4, 1)
        a.L('oldiron', 6.4, 0, 17, 0, -40, vol=3); [a.L('bronze', 3, -4, y, 4, y, vol=1) for y in (16, -13, -17)]
        a.P('oldiron', 2, -44, 23, -44, 23, -37, 15, -37, 15, -33, 21, -33, 21, -28, 15, -28, 15, -24, 23, -24, 23, -17, 2, -17, vol=3); [a.l('oldiron', 4, 1.4, 5, y, 21, y) for y in (-42.4, -22.4)]      # бородка с тремя зубцами
        a.P('oldiron', -5, -47, 5, -47, 5, -14, -5, -14, vol=3); a.l('oldiron', 4, 1.3, -3, -45, -3, -16); glyph(a, p, 0, -41, 0, -33, w=1.2); glyph(a, p, 0, -28, 0, -20, w=1.2)
    def fx(self, a, p): pass                                                  # способностей ещё нет


class SkovannyVozhak(Mauler):
    id, name, tier, skill = 'skovanny_vozhak', 'Скованный Вожак', 4, ''
    scale = 1.78; size = .9; tall = 11; long = 8; aw = 13.6; fs = 1.42; skin = sleeve = glove = 'ashen'; cuff = 'gold'; smear = 'gold'; hand = (48, 41); off = (33, 52); sh = (46, 32); so = (15, 32); wlen = 31; swidth = 17; haft = 17
    look = 'Он первым повёл великанов на Олимп и вырвал колонну из храма богов. За это боги приковали его к собственному трону: через него на гору больше никто не пройдёт.'

    acts = dict(slam=(slam, 5), yank=(yank, 4), lash=(lash, 4), wake=(wake, 5))

    def legs(self, a, p):
        glegs(a, p, 'ashen', 'ashen', w=12.6, wide=9.4)
        for k in (-1, 1): x = 30 + k * 9.4 + p.stride * k * 7; a.L('gold', 4, x - 6, 51.4, x + 6, 51.4, vol=2); a.l('gold', 4, 1.2, x - 4.6, 50.4, x + 2, 50.4)      # кандалы богов
        x = 30 + 9.4 + p.stride * 7; chain(a, x + 5, 53, x + 10 + p.sway, 58.6); chain(a, x + 10 + p.sway, 58.6, x + 17 + p.sway, 60)
    def back(self, a, p): tatter(a, p, 'blood', 25, 60, n=8, tw=19)
    def body(self, a, p):
        trunk(a, 'ashen', 19, 2, navel=True)
        for q in ((20, 34, 24, 37, 23, 41, 28, 45), (41, 45, 39, 41, 43, 39)): a.l(K, 0, 3, *q); a.l('storm', 1, 2.4, *q); a.l('storm', 4, 1, *q)      # шрамы от молний светятся
        loin(a, p, 'blood', 16, top=48, hem=57, belt='gold'); smallskull(a, 31.4, 50, 1.02, 0, 'bone')
        a.l(K, 0, 4.6, 14, 33, 31, 45.4, 47, 48); chain(a, 14, 33, 31, 45, 'gold'); chain(a, 31, 45, 47, 47.6, 'gold'); chain(a, 14.6, 34.6, 30.6, 46.6, 'gold')
        for k in (-1, 1):
          with over(a): a.S('mantle', 31 + k * 5, 30, 31 + k * 9, 22, 31 + k * 20, 20.4, 31 + k * 27, 29, 31 + k * 24, 39, 31 + k * 19, 35.6, 31 + k * 15, 39.6, 31 + k * 11, 35, vol=5); [a.l('mantle', 1, 1.3, 31 + k * x, 28, 31 + k * (x + 1.4), 33.4) for x in (11, 16, 21)]; a.l('mantle', 4, 1.4, 31 + k * 10, 24, 31 + k * 19, 22.6)
    def head(self, a, p):
        with hd(a, .84, 2):
            for k, L in ((-1, 1), (1, .62)):                                  # второй рог сломан в бою с богами
                with a.at(31.4 + k * 14, 2, 0, k, 1):
                    if L == 1: a.S('obone', -3, 4, 4, 6, 14, 2, 20, -8, 18, -20, 13, -27, 14, -15, 10, -7, 2, -4, -3, -4, vol=4); a.L('gold', 3, 5, -5, 7, 5.6, vol=1); a.l('obone', 1, 1.3, 14, -5, 18, -4); a.l('obone', 1, 1.3, 15, -13, 19, -13)
                    else: a.P('obone', -3, 4, 4, 6, 13, 2.6, 16, -2, 13, -3, 13.6, -7, 9, -5, 2, -4, -3, -4, vol=4); a.L('gold', 3, 5, -5, 7, 5.6, vol=1)
            mug(a, p, 'ashen', 'mantle', eye='storm', mad=True); bigbeard(a, 'mantle', 54, 14, p.sway); [a.L('gold', 2.6, 26 + q * 9, 43 - q, 30 + q * 9, 43 + q, vol=1) for q in (0, 1)]; p.mouth and a.S(K, 28, 32, 38, 32, 37, 37, 29, 37, vol=0, ink=False)
            a.S('bone', 14.6, 17.4, 14.6, 4, 20, -7, 31.4, -11, 43, -7, 48.4, 4, 48.4, 17.4, 40, 13.6, 31.4, 18, 23, 13.6, vol=5); a.l('bone', 1, 1.4, 31, -10, 29, -4, 32, 0); a.l('bone', 1, 1.2, 40, -6, 38, -1)
            [a.S(K, 31.4 + k * 5, 7, 31.4 + k * 8, 1, 31.4 + k * 13, 2, 31.4 + k * 12, 9, 31.4 + k * 8, 11, vol=0, ink=False) for k in (-1, 1)]; a.S(K, 29.4, 11, 31.4, 7.6, 33.6, 11, 31.4, 14, vol=0, ink=False); [p.blink or a.tone('storm', 3, 31.4 + k * 9, 5) for k in (-1, 1)]
            a.L('gold', 3.4, 15, 16.8, 23, 13, 31.4, 17.4, 40, 13, 48, 16.8, vol=2)
    def fist(self, a, p): self.palm(a); a.L('gold', 4, -7.4, -6, 7.4, -6, vol=1)
    def weapon(self, a, p):                                                   # колонна из храма Олимпа: каннелюры, капитель, низ обломан
        a.P('marble', -5.4, 20, -6, -24, 6, -24, 5.4, 20, 2, 25, -1, 21, -3.6, 24, vol=4); [a.l('marble', 1, 1.3, x, 18, x, -23) for x in (-3, 0, 3)]
        a.L('gold', 3.4, -6.4, 6, 6.4, 6, vol=1); a.L('gold', 3.4, -6.4, -10, 6.4, -10, vol=1)
        a.P('marble', -7, -23, -11, -30, 11, -30, 7, -23, vol=3); a.R('marble', -13, -37, 26, 7, vol=4); a.R('marble', -11, -43, 22, 6, vol=3); [ring(a, k * 10, -29, 3.4, 3.4, 'marble', 3, 1.8) for k in (-1, 1)]
        a.l(K, 0, 1.4, 4, -43, 2, -37, 6, -31, 3, -25); a.l('storm', 3, 1, 4, -42, 2, -37, 6, -31); a.L('gold', 2.4, -13, -36.4, 13, -36.4, vol=0)
    def fx(self, a, p): pass                                                  # способностей ещё нет


ALL = [StrazhVrat, SkovannyVozhak]
PARENT = {}
TITLE, START = 'Боссы', 'strazh_vrat'
LINES = [('Боссы долины', 'strazh_vrat skovanny_vozhak')]      # без этого на страницу попадал список обычных великанов из giants.py
