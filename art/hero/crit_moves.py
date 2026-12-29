"""Критические удары веток героев: у каждого облика своё движение. MOVE: id без «hero_ветка_» -> (функция поз, кадр удара). looks.py ставит их поверх общих.
Что видно у цели — hero/crit_fx.py и critacts.js, звук — hero/voices.py."""
import math
import crits_ce as ce, rig, bows
from looks_time import P, SHOT, stopblow, ghostblow, rewind
from looks_arc import shot
from looks_mag import pound, whirl, pact
from looks_pal import spin, ram, plant, ray
from arms import lunge
z = lambda x, y, wa=None, **k: dict(hand=(x, y), **({} if wa is None else dict(wa=wa)), **k)
MOVE = {}
def at(names, hit=4):
    def deco(f):
        for n in names.split(): MOVE[n] = (f, hit)
        return f
    return deco
# ================================================================== маги: посох и свободная рука
@at('rushitel_gor sotryasatel', 5)
def bringdown(u):
    """обе руки к небу, держит тяжесть над собой и обрушивает её вниз. Второго броска нет"""
    return P(u, z(48, 34, 0, off=(12, 38), lean=-2), z(47, 20, -6, off=(9, 22), lean=-5, bob=-1, away=True, charge=.4, power=.4), z(46, 12, -8, off=(8, 12), lean=-8, bob=-2, dy=-3, away=True, charge=.9, mouth=1, power=.7), z(46, 10, -8, off=(8, 9), lean=-9, bob=-2, dy=-4, away=True, charge=1.3, mouth=1, power=.9), z(49, 24, 20, off=(20, 22), lean=2, dx=3, away=True, charge=.8),
             z(53, 45, 62, off=(40, 47), lean=13, dx=6, bob=3, stride=.8, mouth=1), z(53, 46, 64, off=(40, 48), lean=13, dx=6, bob=3, stride=.8), z(51, 42, 30, off=(24, 44), lean=5, dx=3), {})
@at('pov_prostranstva')
def clench(u):
    """протянул открытую ладонь, взял кусок пространства вместе с врагом и сжал кулак"""
    return P(u, z(47, 38, 0, off=(24, 40), lean=1), z(44, 34, -10, off=(44, 30), lean=6, dx=3, power=.5, stride=.4), z(43, 32, -14, off=(54, 27), lean=9, dx=5, power=.9, charge=.4, stride=.6, mouth=1), z(43, 32, -14, off=(55, 24), lean=8, dx=5, power=1.2, charge=1, stride=.6, mouth=1), z(42, 28, -22, off=(30, 30), lean=-9, dx=-3, power=.3, stride=-.4, mouth=1), z(42, 28, -22, off=(26, 32), lean=-11, dx=-4, stride=-.4), z(45, 34, -8, off=(20, 38), lean=-4), z(49, 39, 6), {})
@at('skovyvayushchiy')
def lash(u):
    """выбрасывает цепь из рукава и рвёт её на себя"""
    return P(u, z(46, 40, -4, off=(12, 40), lean=-3), z(44, 40, -10, off=(4, 30), lean=-8, dx=-3, bob=1, stride=-.3), z(43, 40, -14, off=(1, 20), lean=-12, dx=-5, bob=1, stride=-.5, mouth=1), z(43, 41, -10, off=(40, 22), lean=6, dx=4, stride=.6), z(42, 42, -8, off=(60, 34), lean=15, dx=9, stride=1, mouth=1), z(42, 42, -8, off=(60, 34), lean=14, dx=9, stride=1), z(41, 40, -18, off=(26, 36), lean=-12, dx=-4, stride=-.5, mouth=1), z(42, 40, -14, off=(18, 38), lean=-9, dx=-3), {})
@at('okovy')
def yank(u):
    """обе руки снизу вверх: цепи поднимаются из земли, потом сжимает их над головой"""
    return P(u, z(48, 42, 14, off=(18, 46), lean=4), z(50, 46, 26, off=(30, 50), lean=9, bob=2, charge=.3), z(51, 44, 22, off=(38, 47), lean=8, bob=1, charge=.6, mouth=1), z(51, 26, 6, off=(42, 28), lean=0, bob=-1, away=True, charge=1), z(49, 11, -6, off=(36, 10), lean=-8, bob=-2, dy=-3, away=True, charge=1.2, mouth=1), z(48, 10, -8, off=(34, 9), lean=-9, bob=-2, dy=-3, away=True, charge=1), z(48, 20, -4, off=(26, 24), lean=-4, away=True), z(49, 34, 6), {})
@at('okean')
def trident(u):
    """вонзает трезубец в землю, а потом рвёт его вверх обеими руками: следом из лужи под врагом вырывается вода"""
    return P(u, z(48, 30, 0, off=(12, 34), lean=-3), z(47, 17, 0, off=(9, 22), lean=-6, bob=-1, dy=-3, away=True, charge=.4), z(48, 13, 2, off=(8, 16), lean=-7, bob=-1, dy=-6, away=True, charge=.9, mouth=1), z(53, 43, 5, off=(22, 44), lean=11, dx=4, bob=5, stride=.7, power=.9), z(52, 12, 4, off=(8, 9), lean=-8, dy=-5, away=True, charge=1.3, power=1.2, mouth=1), z(52, 11, 4, off=(8, 8), lean=-9, dy=-6, away=True, charge=1, power=1), z(51, 28, 2, off=(11, 28), lean=-2, dy=-2, power=.4), z(50, 38, 2), {})
@at('zima')
def blizz(u):
    """поднимается над землёй, раскинув руки, и сводит их: метель смыкается"""
    return P(u, z(50, 36, 6, off=(10, 38), dy=-2), z(54, 26, 24, off=(5, 26), dy=-6, lean=-2, away=True, charge=.4, power=.5), z(56, 18, 34, off=(3, 16), dy=-9, lean=-5, away=True, charge=.8, power=.8, mouth=1), z(56, 15, 36, off=(3, 13), dy=-11, lean=-6, away=True, charge=1.3, power=1.1, mouth=1), z(51, 33, 42, off=(44, 33), dy=-6, lean=8, dx=4, power=1.2, shot=1, mouth=1), z(51, 34, 42, off=(44, 34), dy=-5, lean=8, dx=4, power=.8), z(50, 36, 20, off=(26, 38), dy=-3, lean=3), z(50, 38, 8, dy=-1), {})
@at('tyagotenie')
def press(u):
    """ладонь над врагом: давит вниз, пока не прижмёт к земле"""
    return P(u, z(47, 36, -4, off=(18, 34), lean=-2), z(46, 32, -10, off=(34, 18), lean=-5, away=True, power=.4), z(45, 30, -14, off=(44, 9), lean=-7, bob=-1, away=True, power=.8, charge=.8, mouth=1), z(45, 31, -14, off=(50, 16), lean=-1, dx=2, power=1.1, charge=1.2), z(44, 34, -14, off=(56, 40), lean=12, dx=7, bob=2, stride=.8, power=.9, mouth=1), z(44, 34, -14, off=(56, 44), lean=14, dx=7, bob=2, stride=.8, power=.5), z(46, 36, -6, off=(40, 42), lean=7, dx=4), z(49, 39, 5), {})
@at('portaly')
def reach(u):
    """суёт руку в портал перед собой, а выходит она у врага за спиной"""
    return P(u, z(48, 36, 0, off=(20, 38)), z(45, 28, -14, off=(12, 26), lean=-6, power=.6, away=True), z(44, 25, -18, off=(6, 24), lean=-10, dx=-3, power=1, charge=.9, away=True, mouth=1), z(44, 30, -14, off=(38, 30), lean=4, dx=4, stride=.5, power=.6), z(43, 34, -14, off=(60, 34), lean=16, dx=10, stride=1, shot=1, mouth=1), z(43, 34, -14, off=(60, 33), lean=16, dx=10, stride=1), z(46, 34, -8, off=(34, 36), lean=4, dx=4), z(49, 38, 4), {})
@at('vrata tot_svet')
def opengate(u):
    """разводит тяжёлые створки в стороны"""
    return P(u, z(46, 34, 0, off=(36, 34), lean=2), z(48, 30, 4, off=(40, 30), lean=5, bob=1, power=.5), z(48, 30, 4, off=(40, 30), lean=7, bob=2, power=.9, charge=.8, mouth=1), z(52, 26, 14, off=(24, 27), lean=0, power=1, charge=1, away=True), z(57, 24, 30, off=(3, 25), lean=-7, bob=-1, dy=-2, power=1.2, away=True, mouth=1), z(57, 24, 32, off=(2, 25), lean=-8, bob=-1, dy=-2, power=.8, away=True), z(53, 32, 16, off=(9, 34), lean=-3), z(50, 38, 6), {})
@at('zemletryaseniya khran_gor golemy proklyatiya')
def aloft(u):
    """посох и ладонь к небу и держит, пока сила сама бьёт врага; в миг удара сжимает ладонь. Посохом во врага не тычет: колдует он издалека"""
    return P(u, z(49, 36, 0, off=(12, 38), lean=-1, bob=1), z(48, 25, -2, off=(8, 28), lean=-4, away=True, charge=.4, power=.4), z(48, 15, 2, off=(5, 17), lean=-7, bob=-1, dy=-3, away=True, charge=.9, power=.8, mouth=1), z(48, 11, 4, off=(4, 11), lean=-8, bob=-1, dy=-6, away=True, charge=1.3, power=1.1, mouth=1),
             z(48, 13, 6, off=(7, 20), lean=-4, bob=1, dy=-4, away=True, charge=1.6, power=1.2, mouth=1), z(48, 14, 5, off=(8, 22), lean=-4, bob=1, dy=-3, away=True, charge=1., power=1), z(49, 24, 2, off=(10, 30), lean=-2, away=True, charge=.3, power=.5), z(49, 36, 0, power=.2), {})
@at('prostranstvo glyby')
def hurl(u):
    """тянет вес вверх двумя руками и толкает его вперёд"""
    return P(u, z(49, 45, 14, off=(16, 48), lean=6, bob=1, power=.2), z(48, 38, 6, off=(14, 40), lean=3, bob=1, power=.5), z(47, 24, -8, off=(9, 22), lean=-5, power=.9, charge=.6, away=True, mouth=1), z(46, 13, -14, off=(8, 10), lean=-9, bob=-1, dy=-3, power=1.2, charge=1.2, away=True, mouth=1), z(55, 33, 62, off=(48, 26), lean=12, dx=8, stride=1, power=.7, mouth=1), z(55, 34, 64, off=(48, 28), lean=12, dx=8, stride=1), z(51, 37, 34, off=(28, 36), lean=5, dx=4), z(50, 39, 10), {})
@at('stikhii')
def triple(u):
    """три коротких броска подряд: левой, посохом, левой"""
    return P(u, z(47, 34, -6, off=(10, 30), lean=-4, power=.6), z(46, 32, -10, off=(5, 24), lean=-7, power=.9, charge=.5, away=True), z(45, 28, -16, off=(50, 26), lean=5, dx=3, stride=.5), z(44, 22, -22, off=(30, 32), lean=-4, away=True, charge=.7, mouth=1), z(55, 36, 60, off=(10, 34), lean=9, dx=6, stride=.9, shot=1, mouth=1), z(50, 36, 30, off=(8, 22), lean=0, dx=4, away=True, power=.8), z(46, 38, 0, off=(55, 28), lean=10, dx=7, stride=.9, mouth=1), z(48, 38, 4, off=(36, 34), lean=4, dx=3), {})
@at('lyod')
def javelin(u):
    """метает лёд с размаху, как копьё"""
    return P(u, z(47, 38, 0, off=(14, 34), lean=-3), z(48, 38, 6, off=(5, 20), lean=-9, dx=-3, stride=-.4, power=.6, away=True), z(49, 38, 10, off=(1, 13), lean=-14, dx=-6, stride=-.6, power=1.1, charge=1, away=True, mouth=1), z(46, 40, 0, off=(34, 8), lean=2, dx=4, stride=.5, power=.7, away=True), z(42, 43, -10, off=(60, 28), lean=16, dx=11, stride=1, shot=1, mouth=1), z(42, 44, -10, off=(58, 38), lean=17, dx=11, stride=1), z(45, 41, -4, off=(36, 42), lean=8, dx=6), z(49, 39, 4), {})
@at('provodnik')
def lantern(u):
    """высоко поднимает фонарь и манит к себе"""
    return P(u, z(49, 32, 0, lean=-1), z(50, 20, 2, off=(24, 34), lean=-3, away=True, charge=.4), z(51, 12, 4, off=(44, 30), lean=-3, bob=-1, away=True, charge=1, power=.6), z(51, 10, 4, off=(54, 32), lean=1, bob=-1, away=True, charge=1.2, power=1, mouth=1), z(51, 11, 6, off=(34, 24), lean=-5, bob=-1, away=True, charge=.9, power=.8), z(51, 12, 6, off=(24, 22), lean=-7, away=True, charge=.6), z(50, 22, 4, off=(18, 32), lean=-3, away=True), z(49, 34, 4), {})
@at('poglotitel')
def devour(u):
    """раскрывает грудь: души вырываются из-под рёбер"""
    return P(u, z(46, 40, 0, off=(24, 40), lean=5), z(44, 40, -4, off=(28, 38), lean=9, bob=1, charge=.4), z(46, 38, -4, off=(26, 36), lean=6, charge=.9), z(55, 32, 30, off=(3, 32), lean=-13, dx=-3, bob=-1, charge=1.4, mouth=1), z(57, 30, 36, off=(1, 29), lean=-15, dx=-4, bob=-1, charge=1.5, mouth=1), z(56, 31, 36, off=(2, 30), lean=-14, dx=-4, bob=-1, charge=1, mouth=1), z(53, 36, 20, off=(9, 37), lean=-6), z(50, 39, 6), {})
@at('sosud_bezdny')
def sink(u):
    """всплывает, руки опущены: бездна открывается сама"""
    return P(u, z(50, 42, 8, off=(12, 44), dy=-2), z(53, 44, 16, off=(7, 46), dy=-6, lean=-2, charge=.4), z(56, 44, 26, off=(3, 46), dy=-10, lean=-5, charge=.9, mouth=1), z(57, 43, 30, off=(2, 44), dy=-13, lean=-7, charge=1.4, mouth=1), z(57, 34, 34, off=(2, 34), dy=-14, lean=-9, charge=1.5, mouth=1, headx=-1), z(57, 33, 34, off=(2, 33), dy=-13, lean=-8, charge=1.1, mouth=1), z(53, 38, 16, off=(8, 40), dy=-7, lean=-3), z(50, 40, 6, dy=-2), {})
@at('pov_voli')
def puppet(u):
    """пальцы на нитях: вздёрнул врага вверх и уронил"""
    return P(u, z(46, 38, -4, off=(26, 38), lean=2), z(45, 38, -8, off=(44, 40), lean=7, dx=3, power=.4), z(45, 37, -8, off=(52, 40), lean=8, dx=4, power=.7, charge=.5, mouth=1), z(44, 34, -12, off=(46, 10), lean=-6, bob=-1, dy=-2, away=True, charge=1.1, mouth=1), z(44, 34, -12, off=(45, 7), lean=-8, bob=-2, dy=-2, away=True, charge=1.2), z(44, 36, -12, off=(50, 46), lean=12, dx=5, bob=2, stride=.7, mouth=1), z(44, 37, -10, off=(50, 48), lean=12, dx=5, bob=2, stride=.7), z(48, 39, 2, off=(26, 42), lean=4), {})
@at('lom_volya')
def wrench(u):
    """тянется к чужой груди и вырывает силу к себе"""
    return P(u, z(47, 40, 2, off=(22, 38)), z(45, 40, -4, off=(46, 32), lean=8, dx=4, stride=.5, power=.3), z(44, 40, -6, off=(56, 30), lean=12, dx=7, stride=.8, power=.6, charge=.7, mouth=1), z(44, 40, -6, off=(57, 30), lean=12, dx=7, stride=.8, power=.9, charge=1), z(42, 36, -20, off=(16, 26), lean=-12, dx=-5, stride=-.6, power=1.3, mouth=1), z(42, 36, -20, off=(13, 22), lean=-13, dx=-5, stride=-.6, power=1.4, away=True), z(46, 38, -6, off=(12, 30), lean=-5, power=.7), z(49, 39, 5), {})
@at('sosud_demona')
def clawarm(u):
    """чужая рука рвётся сама и дерёт когтями сверху вниз"""
    return P(u, z(46, 41, 0, off=(18, 40), lean=3, hurt=False), z(44, 42, -8, off=(6, 26), lean=-7, dx=-3, power=.6), z(43, 42, -12, off=(3, 10), lean=-12, dx=-5, dy=-2, power=1.2, charge=1, away=True, mouth=1), z(43, 42, -12, off=(34, 6), lean=1, dx=5, power=1.2, away=True, stride=.5, mouth=1), z(41, 43, -14, off=(59, 40), lean=17, dx=13, bob=1, stride=1, mouth=1, power=.6), z(41, 43, -14, off=(52, 50), lean=18, dx=13, bob=2, stride=1), z(45, 41, -6, off=(30, 44), lean=8, dx=6), z(49, 40, 4), {})
@at('voploshchenie', 5)
def hellrise(u):
    """взмывает на крыльях, разводит руки и бросает под врага весь ад"""
    return P(u, z(49, 42, 8, off=(14, 44), lean=5, bob=2), z(53, 30, 20, off=(6, 30), lean=-3, dy=-9, away=True, charge=.5, power=.5), z(56, 18, 32, off=(3, 17), lean=-8, dy=-17, away=True, charge=1, power=.9, mouth=1), z(57, 13, 36, off=(3, 11), lean=-10, dy=-21, away=True, charge=1.5, power=1.2, mouth=1), z(52, 14, 14, off=(20, 8), lean=-4, dy=-21, dx=3, away=True, charge=1.3, power=1.1, mouth=1), z(55, 44, 84, off=(50, 46), lean=17, dx=9, dy=-13, stride=.7, mouth=1), z(55, 45, 84, off=(50, 47), lean=17, dx=9, dy=-11, stride=.7, mouth=1), z(51, 40, 30, off=(24, 42), lean=5, dx=4, dy=-5), {})
MOVE.update(voda=(whirl, 4), prilivy=(whirl, 4), zhnets=(whirl, 4), chernoknizhnik=(pact, 4), zemlya_hoz=(yank, 4))
# ================================================================== лучники
def bow(names, way='side', hold=2, dx=0, dy=0, bob=0, lean=0, sheer=0, seq=None, turn=0, flip=0, back=0):
    """turn — первые кадры стоит спиной к цели; flip — сальто; back — отдача после выстрела; seq — свой порядок кадров (4 — выстрел)"""
    def build(u, w):
        ks = bows.attack(u, w); s = seq or ([0, 1, 2] + [3] * (1 + hold) + [4, 5, 6, 7])[-10:]; n = len(s); a = s.index(4); out = []
        for i, j in enumerate(s):
            q = dict(ks[j]); k = min(1, (i + 1) / a) if i <= a else max(0, 1 - (i - a) / (n - 1 - a)); q.update(f=i, t=i / 9, dx=q['dx'] + dx * k - (back * k if i > a else 0), dy=q['dy'] + dy * math.sin(math.pi / 2 * k), bob=q['bob'] + bob * k, lean=q['lean'] + lean * k - (back * .5 * k if i > a else 0), power=.5 + .5 * k if 1 < i <= a else 0)
            if sheer and 0 < i < a: q['sheer'] = sheer
            if i < turn: q['mir'] = 1
            if flip and 0 < i < a: q['spin'] = -360 * i / a
            out.append(q)
        return out
    f = lambda u: build(u, way); f.way = None if way != 'side' else build; f.hold = 0
    for n in names.split(): MOVE[n] = (f, None)
bow('metkiy_glaz', bob=5, dx=-2, lean=-2); bow('dalniy', 'up', 2, bob=1, lean=-5); bow('golovy', hold=1, dx=9, lean=8, bob=1); bow('oko', hold=2, dy=-4); bow('naskvoz', hold=2, lean=-3, back=14, bob=1); bow('sudba', hold=2, dy=-11, lean=-2)
bow('bystraya', seq=[0, 2, 3, 4, 2, 3, 4, 5, 6, 7], dx=4, lean=4); bow('skorostrel', seq=[0, 2, 3, 4, 3, 4, 3, 4, 3, 4], dx=3, lean=5); bow('steregushchiy', hold=2, bob=2, lean=6, dx=2); bow('nacheku', seq=[0, 1, 2, 3, 3, 3, 4, 5, 6, 7], turn=4, lean=3)
bow('drug_zverey', hold=1, dx=-3, lean=-5); bow('volchiy staya', hold=1, dx=4, lean=6); bow('sokoly', hold=1, dx=3, dy=-13, bob=-1, lean=4); bow('nebo', hold=2, dx=2, dy=-16, lean=2)
bow('groza', 'up', 1, bob=3, lean=-4); bow('zvyozdy', 'up', 2, dy=-9, lean=-3)
bow('lesnoy', hold=1, dx=-12, dy=-7, lean=-7); bow('dymnyy', hold=1, dx=-13, lean=-5, sheer=.6); bow('nevidimyy', hold=2, dx=6, lean=6, sheer=.92); bow('prizrak_chashchi', hold=2, dy=-5, sheer=.5); bow('lis', hold=1, dx=-6, dy=-20, flip=1); bow('tuman', hold=2, dx=-7, lean=2, sheer=.4); bow('podryvnik', hold=1, lean=4, back=18)
bow('zacharovannyy', hold=2, dy=-7, lean=-3); bow('ognennyy', hold=1, dx=8, dy=-6, lean=10); bow('feniks', hold=1, dy=-18, lean=4); bow('krylya', hold=2, dy=-22, lean=6, dx=4); bow('lunnyy', hold=2, lean=-9, dx=-3); bow('ledyanoy', hold=2, bob=3, lean=3, back=6); bow('dyhanie_luny', hold=2, dy=-12, dx=-5); bow('svyazuyushchiy', hold=1, dx=5, lean=-6, back=-6); bow('tkach', hold=2, dy=-6, lean=5, dx=5)
# ================================================================== скелеты: стоят в рост, на корточки больше никто не садится
C = P
@at('merzlota vechnyy_knyaz')
def overhead(u):
    """клинок двумя руками из-за головы, шаг и полный вес сверху"""
    up = lambda x, y, wa, **k: z(x, y, wa, off=(x - rig.d(wa)[0] * 9, y - rig.d(wa)[1] * 9), away=True, **k)
    return C(u, up(47, 30, -16, lean=-3), up(41, 14, -36, lean=-7, dx=-2, light=.4, behind=True), up(37, 8, -58, lean=-11, dx=-4, light=.9, behind=True, mouth=1), up(46, 9, 4, lean=1, dx=4, light=1, stride=.5, smear=(-60, 4)), z(54, 39, 108, off=(45, 36), lean=13, dx=11, bob=1, light=1.2, smear=(-20, 106), stride=1, mouth=1), z(53, 41, 112, off=(44, 38), lean=13, dx=11, bob=1, light=.7, stride=1), z(51, 40, 74, lean=6, dx=6, stride=.5), z(50, 38, 24, lean=2), {})
@at('pyushchiy kamen_vzor')
def skewer(u):
    """отвёл остриё к бедру и вогнал по самую рукоять"""
    return C(u, z(44, 40, 70, lean=-3), z(36, 40, 86, off=(22, 36), lean=-8, dx=-4, stride=-.4, light=.3), z(32, 39, 90, off=(28, 34), lean=-11, dx=-7, stride=-.6, light=.7, mouth=1), z(48, 38, 90, off=(12, 38), lean=6, dx=7, stride=.6, smear='line'), z(60, 37, 91, off=(5, 38), lean=14, dx=15, stride=1, smear='line', light=1, mouth=1), z(60, 37, 91, off=(5, 38), lean=15, dx=16, stride=1, light=1.2, mouth=1), z(56, 37, 88, off=(9, 40), lean=8, dx=11, stride=.7), z(50, 39, 50, lean=2, dx=4), {})
@at('nenasytnyy')
def feast(u):
    """колет и тут же подставляет кубок"""
    k = skewer(u); k[5] = dict(k[5], off=(56, 28), headx=2); k[6] = dict(k[6], off=(40, 24), lean=0, dx=7); k[7] = dict(k[7], off=(36, 20), lean=-8, dx=2, mouth=1, headx=-1, hand=(48, 42), wa=60); return k
@at('polkovodets drakon drakon_bez', 5)
def command(u):
    """меч к небу, потом остриём на врага"""
    return ce.verdict(u)
@at('druzhina budyashchiy')
def summon(u):
    """ладонью вверх поднимает своих из земли"""
    return C(u, z(48, 42, 24, off=(18, 44)), z(47, 43, 30, off=(26, 48), lean=6, light=.2), z(47, 42, 30, off=(30, 48), lean=6, light=.5, mouth=1), z(46, 40, 26, off=(34, 32), lean=0, light=.9), z(45, 40, 24, off=(36, 9), lean=-7, bob=-1, dy=-2, away=True, light=1.3, mouth=1), z(45, 40, 24, off=(36, 7), lean=-8, bob=-1, dy=-2, away=True, light=1.1, mouth=1), z(47, 40, 22, off=(26, 24), lean=-3, away=True), z(49, 40, 18), {})
@at('korol sobiratel hor')
def conduct(u):
    """взмах обеими руками, как у хора: всё, что кружит вокруг, летит вперёд"""
    return C(u, z(48, 34, 0, off=(12, 36)), z(46, 20, -14, off=(6, 22), lean=-5, away=True, light=.4), z(44, 11, -26, off=(3, 11), lean=-10, bob=-1, away=True, light=.9, mouth=1), z(46, 10, -12, off=(16, 6), lean=-6, bob=-1, away=True, light=1.2, mouth=1), z(56, 30, 74, off=(50, 26), lean=11, dx=8, stride=.9, light=1.2, mouth=1), z(56, 32, 78, off=(50, 29), lean=11, dx=8, stride=.9, light=.8), z(52, 36, 44, off=(30, 36), lean=5, dx=4), z(50, 39, 22), {})
@at('sklep')
def gravekeeper(u):
    """чертит клинком в воздухе крест, и над врагом встаёт могила"""
    return C(u, z(48, 26, 0, lean=-2), z(48, 12, 2, lean=-4, away=True, light=.4), z(52, 42, 20, lean=4, smear=(-10, 30), light=.7), z(38, 28, -80, off=(10, 40), lean=-6, light=.9, behind=True), z(57, 30, 86, off=(6, 36), lean=8, dx=6, smear=(-30, 86), stride=.7, light=1.2, mouth=1), z(57, 31, 90, off=(6, 36), lean=8, dx=6, stride=.7, light=1), z(53, 34, 50, lean=4, dx=3), z(50, 38, 20), {})
@at('vechnyy_holod')
def palm(u):
    """выставляет ладонь с ледяным черепом, и тот выдыхает стужу"""
    return C(u, z(46, 42, 24, off=(18, 36)), z(44, 44, 40, off=(12, 26), lean=-6, light=.4, away=True), z(43, 45, 50, off=(9, 20), lean=-10, dx=-3, light=.9, away=True, mouth=1), z(42, 45, 60, off=(36, 24), lean=3, dx=4, stride=.5, light=1), z(40, 45, 70, off=(57, 29), lean=11, dx=9, stride=1, light=1.4, mouth=1), z(40, 45, 70, off=(58, 29), lean=11, dx=9, stride=1, light=1.3, mouth=1), z(44, 43, 44, off=(38, 32), lean=5, dx=5), z(48, 40, 24), {})
@at('krov_knyaz')
def cloak(u):
    """распахивает плащ, и из-под него вырывается стая"""
    return C(u, z(46, 40, 10, off=(24, 38), lean=2), z(40, 38, -10, off=(36, 34), lean=7, light=.3), z(38, 36, -20, off=(40, 32), lean=9, light=.7), z(50, 28, 30, off=(20, 26), lean=-2, light=1), z(57, 22, 50, off=(2, 22), lean=-9, bob=-1, dy=-3, light=1.3, mouth=1), z(57, 21, 52, off=(1, 21), lean=-10, bob=-1, dy=-3, light=1, mouth=1), z(53, 32, 34, off=(9, 34), lean=-4), z(50, 38, 20), {})
@at('knyaz')
def curse(u):
    """указывает на врага пальцем: приговор"""
    return C(u, z(47, 42, 26, off=(16, 36), lean=-2), z(46, 43, 32, off=(10, 24), lean=-7, light=.4, away=True), z(46, 43, 34, off=(9, 14), lean=-9, light=.9, away=True, mouth=1), z(45, 43, 36, off=(34, 16), lean=0, dx=3, light=1, away=True), z(44, 44, 40, off=(60, 28), lean=10, dx=8, stride=.8, light=1.3, mouth=1), z(44, 44, 40, off=(60, 28), lean=10, dx=8, stride=.8, light=1.2, mouth=1), z(46, 42, 30, off=(36, 34), lean=4, dx=4), z(49, 40, 20), {})
@at('uzhas')
def loom(u):
    """вырастает над землёй, плащ в стороны, и нависает"""
    return C(u, z(48, 40, 16, off=(14, 40), dy=-1), z(52, 32, 24, off=(7, 32), dy=-6, lean=-4, light=.4), z(56, 22, 36, off=(3, 22), dy=-12, lean=-9, light=.8, away=True), z(57, 16, 42, off=(2, 15), dy=-16, lean=-10, light=1.2, away=True, mouth=1), z(58, 18, 50, off=(30, 13), dy=-13, lean=9, dx=8, light=1.4, away=True, mouth=1, headx=3), z(58, 20, 52, off=(30, 15), dy=-12, lean=9, dx=8, light=1.1, away=True, mouth=1, headx=3), z(53, 32, 30, off=(14, 32), dy=-5, lean=3, dx=4), z(50, 38, 20, dy=-1), {})
@at('vopyashchiy')
def blow(u):
    """набирает воздух и трубит в боевой рог прямо во врага"""
    return C(u, z(48, 42, 26, off=(24, 40), lean=-2), z(47, 44, 34, off=(38, 36), lean=-7, bob=1, light=.2), z(46, 45, 46, off=(43, 33), lean=-11, bob=2, light=.5, blow=.6), z(46, 45, 50, off=(44, 31), lean=-9, bob=1, light=.9, blow=.3), z(45, 45, 60, off=(46, 31), lean=9, dx=6, stride=.7, light=1.3, headx=2, blow=-2.6), z(45, 45, 60, off=(46, 31), lean=11, dx=6, stride=.7, light=1.3, headx=2, blow=-3), z(45, 45, 56, off=(46, 31), lean=8, dx=5, stride=.6, light=.9, headx=2, blow=-2), z(47, 43, 34, off=(30, 38), lean=2), {})
@at('koshmar')
def grasp(u):
    """все руки вверх, пальцы сгибаются, и снизу врага хватают такие же"""
    return C(u, z(48, 42, 24, off=(16, 44)), z(50, 34, 20, off=(20, 32), lean=-3, light=.3, reach=.3), z(51, 20, 12, off=(24, 16), lean=-7, dy=-4, light=.8, away=True, mouth=1, reach=.8), z(51, 13, 10, off=(30, 8), lean=-8, dy=-7, light=1.2, away=True, mouth=1, reach=1.2), z(52, 26, 24, off=(52, 26), lean=8, dx=6, dy=-3, light=1.4, mouth=1, reach=.4), z(52, 28, 26, off=(50, 34), lean=9, dx=6, dy=-2, light=1.1), z(51, 36, 24, off=(32, 38), lean=4, dx=3), z(49, 40, 20), {})
@at('vzglyad')
def stare(u):
    """отводит капюшон рукой и смотрит"""
    return C(u, z(48, 41, 22, off=(20, 34)), z(47, 42, 24, off=(28, 22), lean=-2, light=.2), z(47, 42, 26, off=(24, 15), lean=-5, light=.6, away=True), z(47, 42, 26, off=(14, 14), lean=-3, light=1, away=True, headx=1), z(46, 43, 30, off=(8, 22), lean=8, dx=5, stride=.5, light=1.5, headx=4, mouth=1), z(46, 43, 30, off=(8, 23), lean=9, dx=5, stride=.5, light=1.5, headx=4, mouth=1), z(46, 43, 30, off=(9, 26), lean=8, dx=4, stride=.4, light=1.2, headx=3), z(48, 41, 24, off=(13, 36), lean=3), {})
@at('pokoy', 5)
def shove(u):
    """щитом сбил, мечом добил"""
    return C(u, dict(off=(14, 38), lean=-5, hand=(44, 40), wa=10), dict(off=(12, 36), lean=-10, dx=-4, hand=(41, 32), wa=-20, stride=-.4), dict(off=(50, 33), lean=11, dx=10, hand=(36, 24), wa=-50, stride=.8, behind=True, mouth=1), dict(off=(44, 36), lean=4, dx=9, hand=(38, 12), wa=-52, stride=.7, away=True, light=.6), dict(off=(16, 40), lean=3, dx=11, hand=(50, 14), wa=20, smear=(-54, 20), away=True, stride=.8, light=1), dict(off=(9, 42), lean=14, dx=16, bob=1, hand=(55, 39), wa=104, smear=(-20, 102), stride=1, mouth=1, light=1), dict(lean=13, dx=15, bob=1, hand=(53, 42), wa=116, stride=1), dict(lean=5, dx=7, hand=(50, 40), wa=50), {})
@at('ne_umiraet', 5)
def rekindle(u):
    """роняет голову, вспыхивает заново и обрушивается сверху"""
    k = ce.leap(u); k[0] = dict(k[0], hand=(48, 43), wa=60, off=(10, 45), lean=8, headx=2, bob=0, behind=False, away=False); k[1] = dict(k[1], hand=(48, 43), wa=64, off=(9, 46), lean=11, headx=4, bob=1, behind=False, away=False, light=.2)
    for i in (5, 6, 7): k[i] = dict(k[i], bob=1)
    return k
from looks_ske import toss
MOVE.update(mechnik=(ce.crosscut, 4), stuzha=(ce.crosscut, 4), cherep=(toss, 4))
# ================================================================== паладины
MOVE.update(solntse=(ce.verdict, 5), rassvet=(ce.verdict, 5), zarya=(ce.lowmace, 4), svetonosets=(ce.crosscut, 4))
@at('zastupnik')
def skewer2(u): return skewer(u)
SHORT = lambda i: i.split('_', 2)[2]
def install(ALL, CRIT):
    bow('luchnik', bob=1, dx=-2, lean=-4); CRIT['hero_luchnik'] = (MOVE.pop('luchnik')[0], next(j for j, q in enumerate(MOVE['oko'][0](ALL[2]())) if q.get('shot')))
    for U in ALL:
        s = U.id.split('_', 2)[2:]; m = MOVE.get(s[0]) if s else None
        if not m: continue
        f, h = m; CRIT[U.id] = (f, h if h is not None else next(j for j, q in enumerate(f(U())) if q.get('shot')))
# ---- удар вверх и вниз: замах тот же, а рука и оружие в миг удара смотрят на цель
SOFT = {clench, yank, blizz, press, opengate, lantern, devour, sink, puppet, summon, cloak, loom, grasp, toss, curse, wrench, conduct}      # жест не клинком: к цели тянутся руки и весь корпус
STILL = {stopblow, ghostblow, rewind, aloft}      # колдует не на врага, а над собой: одинаково, где бы враг ни стоял
def ways(u, CRIT):
    f, h = CRIT[u.id]
    if u.kind == 'bow': return ('up', 'down', 'up2', 'down2', 'up3', 'down3') if getattr(f, 'way', None) else ()
    return ('up', 'down') if u.id.startswith('hero_') else ()
def aimed(u, way, CRIT):
    import engine
    f, h = CRIT[u.id]
    if u.kind == 'bow': return f.way(u, way)
    if f in STILL: return f(u)
    ks = f(u); at_ = engine.attack(u, way); dy = -1 if way == 'up' else 1; off = any(abs(k['off'][0] - 50) < 12 and k['off'][0] > 46 for k in ks[h:h + 1])
    if f in SOFT:
        for i, k in enumerate(ks):
            m = (0, .35, .8, 1, 1, .7, .3)[max(0, min(6, i - h + 3))]; k['lean'] *= 1 - .5 * m; k['dy'] += dy * 5 * m; k['wa'] += ((25 if dy < 0 else 140) - k['wa']) * .45 * m
            for n in ('hand', 'off'): x, y = k[n]; e = m * (1 if x > 42 else .3); k[n] = (x - 7 * e * (abs(x - 30) > 12), y + dy * (13 if dy < 0 else 9) * e if dy > 0 or y > 14 else y)
            k['hang'] = k['wa']; k['headx'] = k.get('headx', 0) - m
        return ks
    for i, k in enumerate(ks):
        j = i - h
        if j < -1 or j > 2: continue
        b = at_[min(7, 4 + j)]; k['th'] = b['th']
        if off:
            k['off'] = (k['off'][0] - 5, k['off'][1] + (-15 if dy < 0 else 11)); k['lean'] *= .6
            if k['hand'][0] > 50: k['hand'] = b['hand']; k['wa'] = k['hang'] = b['wa']
            continue      # бьёт свободной рукой
        for n in ('hand', 'wa', 'hang', 'smear', 'behind', 'away', 'lean', 'dx', 'dy', 'headx'):
            if n in b: k[n] = b[n]
        if 'off' in b and getattr(u, 'two', 0): k['off'] = b['off']
    return ks

# ---- чтобы длинное древко и высокий прыжок помещались в кадр: id -> начало движения -> сдвиг выпада и прыжка
_r = dict(attack_side=(-9, 0)); _rc = dict(attack_side=(-9, 0), crit=(-9, 4)); _u = dict(crit_up3=(0, 9))
FIT = dict(khran_gor=dict(crit=(0, 4), kick=(-6, 0)), kamen=dict(kick=(-6, 0)), zemletryaseniya=dict(kick=(-6, 0), crit=(0, 6)), istinnyy=dict(kick=(-8, 0)), styag=_r, znamya={'attack_side': (-13, 0), 'attack_upl': (0, 4), 'crit': (0, 5), 'crit_down': (0, -4)}, zastupnik=dict(crit=(-9, 0)), solntse=dict(attack_side=(-9, 0), crit=(-12, 7)), **{k: dict(attack_upl=(0, 8)) for k in 'natisk stroy burya poedinshchik nepobezhdyonny nosyashchiy kurgan krepost yozh oskolki'.split()}, vikhr={'attack_side': (-9, 0), 'attack_up': (-7, 0), 'attack_downl': (0, -5), 'attack_down': (0, -6), 'attack_upl': (0, 7), 'crit': (-12, 0), 'kick': (-10, 0), 'crit_up': (-7, 0), 'crit_down': (0, -7)}, rassekayushchiy=dict(attack_side=(-6, 0), attack_up=(-6, 0), attack_down=(0, -4), attack_upl=(0, 5), crit=(-9, 0), kick=(-8, 0), crit_up=(-6, 0)), sokrushitel=dict(kick=(-5, 0)), sudba=_u, lis=dict(crit_up=(0, 7), crit_up3=(0, 14)), sokoly=_u, nebo=_u, feniks=dict(crit_up3=(0, 14)),
           krylya=dict(crit_up=(0, 6), crit_up3=(0, 14)), dyhanie_luny=_u, vechnyy_holod=_r, pyushchiy=dict(crit=(-9, 0)), nenasytnyy=dict(crit=(-12, 0)), druzhina=_r, drakon=dict(attack_side=(-9, 0), crit=(-12, 7)), drakon_bez=dict(attack_side=(-9, 0), crit=(-12, 7)), kamen_vzor=dict(attack_side=(-9, 0), crit=(-17, 0)), hor=dict(crit=(-9, 0)))
for _k, _y in dict(zima=6, zemletryaseniya=6, khran_gor=7, znamya=5, solntse=8, drakon=8, drakon_bez=8, uzhas=6).items(): FIT.setdefault(_k, {}).update({q: (0, _y) for q in ('crit_up', 'crit_down')})
FIT['znamya']['crit_down'] = (0, 5); FIT['smert'] = dict(attack_upl=(0, 5), crit=(-9, 0), crit_down=(-6, -5))
VOIN = dict(attack_down=(0, -5), attack_downl=(0, -5), attack_upl=(-7, 9), crit=(-9, 0))
MAGISTR = dict(attack_upl=(-8, 0), crit=(0, 6))
# новые удары оружием шире прежних; полный id — бойцы веток, у которых древко или клинок выходили за кадр
for _k, _m in dict(styag=dict(crit=-15), znamya=dict(crit=-15), desnitsa=dict(crit=-10, kick=-10), voskresenie=dict(crit=-17), solntse=dict(crit=-19), rassvet=dict(crit=-8), nepreklonny=dict(crit=-8), sokrushitel=dict(crit_up=-8), vershitel=dict(crit_up=-8), vechnyy_holod=dict(crit=-15),
                   smert=dict(kick=-8), druzhina=dict(crit=-18), drakon=dict(crit=-18), drakon_bez=dict(crit=-18), hor=dict(kick=-9), vechny_strazh=dict(attack_side=-8), rytsar_smerti=dict(crit=-10, kick=-10, death=-8), op_knyazhiy_znamenosets=dict(attack_side=-10, crit=-10),
                   ub_fekhtovalshchik=dict(crit=-6), ub_master_klinka=dict(crit=-6), ub_tantsuyushchiy=dict(crit=-8), kostyanoy_golem=dict(crit=-8), kostyanoy_koloss=dict(crit=-13), kostyanoy_strazh=dict(crit=-9), kostyanoy_titan=dict(crit=-9), kr_master_oruzheynik=dict(crit=-7), kr_stenolom=dict(crit=-16), op_verkhovnyy_palach=dict(attack_upl=-9), lov_titanov=dict(attack_side=-13, crit=-9, kick=-13)).items():
    for _a, _x in _m.items(): _q = FIT.setdefault(_k, {}); _q[_a] = (_x, _q.get(_a, (0, 0))[1])
FIT['rytsar_smerti']['attack_down'] = (0, -6); FIT['op_knyazhiy_znamenosets'].update(attack_down=(0, -7), attack_downl=(0, -7), attack_upl=(0, 7), kick=(0, 7)); FIT['povelitel_plameni'] = dict(crit=(0, 6)); FIT['kr_khuskarl'] = dict(attack_down=(0, -6), attack_upl=(0, 7)); FIT['op_master_pik'] = dict(attack_upl=(0, 7)); FIT['op_verkhovnyy_palach'] = dict(attack_upl=(-9, 7))
FIT['lov_titanov'].update(attack_down=(0, -7), attack_downl=(0, -7), attack_upl=(0, 7)); FIT['ub_tantsuyushchiy']['crit'] = (-16, 6); FIT['kostyanoy_titan']['crit'] = (-9, 7); FIT['pa_kochevnik'] = dict(crit=(0, 5))
FIT['desnitsa']['attack_upl'] = (-5, 0); FIT['poedinshchik']['death'] = (7, 0); FIT['op_knyazhiy_znamenosets']['death'] = (-9, 0); FIT['pa_kamneboy'] = FIT['pa_master_grada'] = dict(kick=(-4, 0))
def fit(u, a, ks):
    m = FIT.get(u.id.split('_', 2)[-1]) if u.id.startswith('hero_') else VOIN if u.id == 'ce_svyatoy_voitel' else MAGISTR if u.id == 'ce_magistr_ordena' else FIT.get(u.id)
    if m and a in m:
        x, y = m[a]
        for i, k in enumerate(ks):
            if a == 'death': k['dx'] = k.get('dx', 0) + x * min(1, i / 4); continue
            if x and k['dx'] > 2: k['dx'] += x
            if a == 'crit_down' and k['hand'][1] > 45: k['dy'] = min(k['dy'], -1)
            if y < 0: k['dy'] += y * min(1, max(0, (k['hand'][1] - 38) / 7))
            elif x and u.id[:3] == 'ce_' and a != 'crit' and k['hand'][0] > 45: k['dx'] += x; k['dy'] += y * (k['hand'][1] < 24)
            elif y: k['dy'] += y * min(1, max(0, (24 - k['hand'][1]) / 14) if u.kind != 'bow' else 1)
    return ks
