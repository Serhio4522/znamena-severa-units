"""Критические и вторые удары богов (art/gods). Крит — только удар оружием, одно движение. Здесь же движения их способностей: ACTS, имя строки листа -> (позы, кадр удара)."""
import engine, gods, sorcerers
from kit import d
from crits_two import butt, backhand, sweep as sweep2
from crits_giant import poke
from crits_op import rays, two
from crits_kr import molotoboets, side
from crits_ce import bash, verdict
from crits_col import P, H, ball, palm, spin, sweep, ringed
from crits_zvale import bolt
from crits_ske import shot
MOVES = {}; FX = {}; KICKS = {}


# ---------------- страж
def hurl(u):
    """отвёл копьё за голову и метнул всем телом. Рука пуста, пока оно не вернётся"""
    return P(u, H(44, 36, 30, lean=-3, bob=1), H(36, 30, 62, lean=-9, dx=-3, away=True, stride=-.3), H(32, 27, 78, lean=-14, dx=-6, bob=1, away=True, stride=-.5), H(33, 27, 80, lean=-15, dx=-6, bob=1, away=True, stride=-.5),
             H(58, 32, 92, lean=14, dx=10, bob=1, stride=1, mouth=1, gone=1), H(60, 40, 110, lean=17, dx=11, bob=2, stride=1, gone=1), H(56, 38, 70, lean=8, dx=7, stride=.6, gone=1), H(51, 32, 20, lean=-2, dx=3, stride=.3, gone=1, extra=rays(52, 26, 'bolt', 3, 9, 6)), H(50, 36, 12, lean=-1, dx=1), {})
def lance(u):
    """крит: перехватил копьё двумя руками, присел и вогнал его во врага всем телом"""
    t = lambda x, y, q, **k: two((x, y), q, **k)
    return P(u, t(46, 42, 60, lean=-3, bob=1), t(38, 40, 78, lean=-10, dx=-4, bob=3, stride=-.5), t(33, 39, 84, lean=-15, dx=-7, bob=4, stride=-.7), t(32, 39, 85, lean=-16, dx=-8, bob=4, stride=-.7, mouth=1), t(46, 39, 90, lean=6, dx=5, bob=3, stride=.8, mouth=1),
             t(57, 40, 94, lean=15, dx=8, bob=4, stride=1.1, mouth=1, extra=rays(92, 42, 'glow', 4, 13, 8)), t(57, 40, 94, lean=15, dx=8, bob=4, stride=1.1, mouth=1), t(54, 40, 88, lean=10, dx=9, bob=2, stride=.7), t(49, 40, 40, lean=3, dx=3, stride=.3), {})
def sky(u):
    """поднял копьё к небу, по древку пробежала молния, и указал им на врага"""
    def zap(x, y, k): return lambda a, p, u: [a.l('bolt', 4 if i % 2 else 3, 2, x, y, x + (i - 1.5) * 4, y - 6 * k, x + (i - 1.5) * 3 + 3, y - 10 * k, x + (i - 1.5) * 7, y - 16 * k) for i in range(4)]
    return P(u, H(48, 34, 4, lean=-2), H(46, 26, 0, lean=-5, away=True, bob=-1), H(45, 20, -2, lean=-8, away=True, bob=-2, mouth=1, extra=zap(44, -6, .5)), H(45, 18, -2, lean=-9, away=True, bob=-2, mouth=1, extra=zap(44, -8, .9)),
             H(45, 18, -2, lean=-10, away=True, bob=-2, mouth=1, extra=rays(44, -8, 'bolt', 4, 13, 8)), H(56, 34, 78, lean=12, dx=8, bob=2, stride=.8, mouth=1), H(56, 35, 82, lean=12, dx=8, bob=2, stride=.8), H(52, 38, 40, lean=4, dx=4, stride=.4), {})


# ---------------- провидица
def threads(x0, y0, x1, y1, k=1): return lambda a, p, u: [a.l('doom' if u.line == 'rok' else 'thr', 4 if i % 2 else 3, 1.6, x0, y0, (x0 * 2 + x1) / 3, y0 + (i - 1.5) * 6 * k + 4, (x0 + x1 * 2) / 3, y1 - (i - 1.5) * 6 * k - 4, x1, y1) for i in range(4)]
def weave(u):
    """развела руки, между ладонями натянулись нити, и перекрестила их"""
    return P(u, H(50, 36, 8, off=(14, 38)), H(53, 30, 14, off=(8, 30), lean=-4, extra=threads(8, 27, 52, 22, .5)), H(56, 25, 20, off=(4, 24), lean=-7, mouth=1, extra=threads(4, 21, 55, 14)), H(56, 24, 20, off=(4, 23), lean=-8, mouth=1, extra=threads(4, 20, 55, 13, 1.5)),
             H(40, 32, -12, off=(25, 32), away=False, lean=6, dx=3, mouth=1, extra=threads(25, 29, 40, 20, -2)), H(41, 33, -10, off=(24, 33), lean=7, dx=3, extra=threads(24, 30, 41, 21, -1)), H(46, 37, 4, off=(18, 38), lean=3, dx=1), {})
def omen(u):
    """коснулась повязки на глазах и протянула ладонь: над ней открылось око"""
    def eye(x, y, r): return lambda a, p, u: (a.S('aur', x - r * 1.7, y, x, y - r, x + r * 1.7, y, x, y + r, vol=1, ink=False), a.E('white', x, y, r * .8, r * .66, vol=0, ink=False, lift=1), a.E('bolt', x, y, r * .42, r * .5, vol=0, ink=False))
    b = dict(hand=u.hand, wa=u.wa)
    return P(u, dict(b, off=(17, 34)), dict(b, off=(23, 24), lean=-3), dict(b, off=(25, 21), lean=-5), dict(b, off=(24, 21), lean=-5), dict(b, off=(8, 28), lean=2, mouth=1, extra=eye(6, 16, 3)), dict(b, off=(6, 27), lean=3, mouth=1, extra=eye(5, 12, 5)), dict(b, off=(6, 28), lean=3, extra=eye(5, 11, 5.6)), dict(b, off=(10, 36), lean=1, extra=eye(7, 15, 3)), {})
def knell(u):
    """подняла чёрное солнце, оно разрослось и погасло"""
    w = lambda q, r, k, **o: H(47, 20, q, off=(10, 26), lean=k, away=True, extra=ringed(46, -6, r, 'doom', r * 9), **o)
    return P(u, H(49, 34, 2, lean=-2), w(0, 8, -4), w(-3, 12, -6, mouth=1), w(-5, 16, -8, dy=-2, mouth=1), w(-5, 20, -9, dy=-3, mouth=1), H(48, 46, 0, off=(12, 40), lean=6, bob=3, mouth=1, extra=rays(48, 14, 'doom', 9, 20, 10)), H(48, 45, 0, off=(12, 40), lean=5, bob=2), H(49, 42, 4, lean=1), {})
def snip(u):
    """протянула ножницы и щёлкнула: нить лопнула"""
    cut = lambda k: lambda a, p, u: [a.l('thr', 4, 1.8, 76 + s * (3 + 7 * k), 22 - 4 * k * s, 76 + s * (12 + 6 * k), 25 + 5 * k, 76 + s * (20 + 4 * k), 20 + 8 * k) for s in (-1, 1)]
    return P(u, H(47, 38, 14, lean=-2), H(44, 34, 24, lean=-7, dx=-3, extra=cut(-.4)), H(43, 33, 30, lean=-9, dx=-4, extra=cut(-.4)), H(50, 33, 52, lean=4, dx=5, stride=.5, extra=cut(-.4)), H(57, 33, 68, lean=14, dx=10, stride=1, mouth=1, extra=cut(.6)), H(57, 34, 68, lean=14, dx=10, stride=1, extra=cut(1.1)), H(53, 38, 36, lean=5, dx=5, stride=.4), {})


# ---------------- кузнец
def smash(u):
    """занёс молот обеими руками и вбил его во врага сверху"""
    t = lambda x, y, q, **k: two((x, y), q, **k)
    return P(u, t(46, 38, 20, lean=-3), t(42, 24, -14, lean=-9, away=True), t(39, 16, -38, lean=-14, dx=-4, bob=-2, away=True, mouth=1), t(39, 15, -42, lean=-15, dx=-4, bob=-2, away=True, mouth=1), t(54, 40, 104, lean=17, dx=10, bob=5, stride=1, mouth=1, smear=(-20, 104), extra=rays(78, 44, 'hot', 5, 15, 10)),
             t(54, 41, 108, lean=17, dx=10, bob=6, stride=1, mouth=1), t(53, 41, 104, lean=14, dx=9, bob=5, stride=.9), t(49, 40, 50, lean=5, dx=4, bob=2, stride=.4), {})
def temper(u):
    """трижды ударил молотом по клинку на ладони: искры до неба"""
    o = (38, 46); f = lambda x, y, q, e=None, **k: H(x, y, q, off=o, **k, **(dict(extra=e) if e else {}))
    s = rays(41, 38, 'bolt' if u.line == 'grom' else 'hot', 4, 13, 9)
    def blade(a, p, u): a.L('hot', 3.4, 30, 44, 56, 40, vol=1); a.l('hot', 4, 1.4, 31, 43, 55, 39.4)
    def both(a, p, u): blade(a, p, u); s(a, p, u)
    return P(u, f(50, 30, 10, blade), f(52, 20, -6, blade, lean=-4, away=True), f(50, 34, -52, both, lean=5, bob=2, mouth=1), f(52, 21, -4, blade, lean=-3, away=True), f(50, 34, -52, both, lean=6, bob=2, mouth=1), f(53, 18, -4, blade, lean=-5, away=True), f(50, 35, -54, both, lean=8, bob=3, mouth=1), f(51, 36, 4, blade, lean=1), {})
def gild(u):
    """поднял над головой золотой нагрудник и отдал его"""
    def plate(x, y, k): return lambda a, p, u: (a.S('aur', x - 9 * k, y - 8 * k, x, y - 6 * k, x + 9 * k, y - 8 * k, x + 8 * k, y + 4 * k, x, y + 10 * k, x - 8 * k, y + 4 * k, vol=4), a.l('aur', 1, 1.3, x, y - 5 * k, x, y + 8 * k), a.gem('ruby', x, y - 1, 2 * k))
    b = dict(hand=(49, 44), wa=12)
    return P(u, dict(b, off=(16, 42), extra=plate(14, 36, .5)), dict(b, off=(16, 30), lean=-3, extra=plate(14, 20, .8)), dict(b, off=(20, 14), lean=-6, away=True, mouth=1, extra=plate(20, 2, 1)), dict(b, off=(20, 13), lean=-7, away=True, mouth=1, extra=plate(20, 0, 1.1)), dict(b, off=(40, 26), lean=8, dx=5, stride=.6, mouth=1, extra=plate(50, 20, 1)),
             dict(b, off=(44, 30), lean=10, dx=7, stride=.8, mouth=1, extra=rays(62, 24, 'aur', 4, 12, 8)), dict(b, off=(30, 38), lean=4, dx=3, stride=.3), {})
def melt(u):
    """тот же замах, но молот уходит в землю, и она течёт огнём"""
    t = lambda x, y, q, **k: two((x, y), q, **k)
    def flow(k): return lambda a, p, u: [a.P('hot', 58 + i * 7, 59, 62 + i * 7, 59 - (9 - i % 3 * 3) * k, 66 + i * 7, 59, vol=0, ink=False, lift=i % 2) for i in range(4)]
    return P(u, t(46, 38, 20, lean=-3), t(42, 23, -14, lean=-9, away=True), t(38, 14, -40, lean=-15, dx=-4, dy=-4, away=True, mouth=1), t(38, 13, -44, lean=-16, dx=-3, dy=-7, away=True, mouth=1), t(55, 40, 122, lean=18, dx=9, bob=6, stride=1, mouth=1, smear=(-20, 126), extra=flow(1)), t(55, 41, 124, lean=18, dx=9, bob=7, stride=1, mouth=1, extra=flow(1.5)),
             t(55, 40, 122, lean=16, dx=9, bob=6, stride=1, extra=flow(1)), t(49, 42, 70, lean=7, dx=4, bob=3, stride=.5), {})


# ---------------- горгона
def glare(u):
    """опустила лук, подалась вперёд, и глаза вспыхнули"""
    b = dict(hand=(46, 50), wa=-24)
    def beam(k): return lambda a, p, u: [a.l(u.gl, 4, 1.5, x + d(q)[0] * 4, 18 + d(q)[1] * 3, x + d(q)[0] * (5 + 5 * k), 18 + d(q)[1] * (4 + 4 * k)) for x in (27, 38) for q in range(20, 380, 60)]
    return P(u, dict(b, hand=(47, 46), wa=-10, lean=-2), dict(b, off=(10, 38), lean=-8, dx=-3, sway=-2), dict(b, off=(8, 34), lean=-11, dx=-4, sway=2), dict(b, off=(7, 32), lean=-12, dx=-4, sway=-2), dict(b, off=(9, 36), lean=10, dx=5, mouth=1, sway=3, extra=beam(.4)), dict(b, off=(9, 36), lean=12, dx=6, mouth=1, sway=-3, extra=beam(1)),
             dict(b, off=(9, 36), lean=12, dx=6, mouth=1, sway=3, extra=beam(.7)), dict(b, off=(12, 40), lean=4, dx=2), {})
def nags(u):
    """выхватила из волос клубок змей и швырнула"""
    def knot(x, y, r): return lambda a, p, u: [a.L(m, 3.2, x + d(q)[0] * r * .4, y + d(q)[1] * r * .4, x + d(q + 30)[0] * r, y + d(q + 30)[1] * r, x + d(q + 70)[0] * r * 1.1, y + d(q + 70)[1] * r * 1.1, vol=2, lift=i % 2) for i, (q, m) in enumerate(zip(range(0, 360, 60), ('snaker', 'snake', 'snaker', 'snakep', 'snaker', 'snake')))]
    b = dict(hand=(48, 46), wa=-8)
    return P(u, dict(b, off=(18, 30), lean=-2), dict(b, off=(20, 14), lean=-5, away=True, extra=knot(20, 6, 5)), dict(b, off=(10, 14), lean=-10, dx=-4, away=True, extra=knot(8, 5, 7)), dict(b, off=(8, 16), lean=-12, dx=-5, away=True, extra=knot(5, 7, 8)), dict(b, off=(44, 22), lean=12, dx=8, mouth=1, away=True), dict(b, off=(46, 34), lean=15, dx=9, mouth=1), dict(b, off=(34, 40), lean=8, dx=5), {})


ACTS = dict(nebesny_strazh=dict(hurl=(hurl, 4)), shchit_bogov={}, desnitsa_groma=dict(sky=(sky, 5)), sudya_pavshikh=dict(hurl=(hurl, 4)),
            providitsa=dict(weave=(weave, 4), omen=(omen, 4)), starshaya_pryakha=dict(weave=(weave, 4), omen=(omen, 4)), golos_roka=dict(weave=(weave, 4), omen=(omen, 4), knell=(knell, 5)), pererezayushchaya=dict(weave=(weave, 4), omen=(omen, 4), snip=(snip, 4)),
            kuznets_bogov=dict(smash=(smash, 4), temper=(temper, 6)), kuyushchiy_molnii=dict(smash=(smash, 4), temper=(temper, 6)), bronnik_chertoga=dict(smash=(smash, 4), temper=(temper, 6), gild=(gild, 5)), razduvshiy_gorn=dict(melt=(melt, 4), temper=(temper, 6)),
            gorgona=dict(glare=(glare, 5)), tsaritsa_gorgon=dict(glare=(glare, 5)), mat_zmey=dict(glare=(glare, 5), nags=(nags, 4)), kamennaya_luchnitsa=dict(glare=(glare, 5)))
ACTS['shchit_bogov'] = dict(hurl=(hurl, 4))
HUE = dict(nit='star_gold', rok='star_red', nozh='star_steel')
for U in gods.ALL:
    i = U.id; U.acts = {**getattr(U, 'acts', {}), **ACTS.get(i, {})}
    fx = lambda n, s, w=340: dict(w=w, k=[['fx', 0, n], ['snd', 0, s]])
    if U in gods.GUARD:
        MOVES[i] = {'porog': (molotoboets, 4), 'sud': (verdict, 5)}.get(U.line, (lance, 5)); KICKS[i] = {'porog': (bash, 4), 'sud': (backhand, 4)}.get(U.line, (butt, 4)); FX[i] = fx('star_steel', 'blunt_hit*.6+armor_hit*.5@.8')
    elif U in gods.SEER: MOVES[i] = (bolt, 4); KICKS[i] = ({'rok': spin, 'nozh': sweep}.get(U.line, palm), engine.HIT); FX[i] = dict(w=380, k=[['fx', 0, HUE[U.line]], ['fling', 0, 'nudge', 380], ['snd', 0, 'mg_spark*.6+stone_hit*.5@1.2']], shot=dict(big=1.7, trail='f090a0' if U.line == 'rok' else 'fff0b0'), size=.9)
    elif U in gods.GRIF: MOVES[i] = (lambda u: u.crush(), 6); KICKS[i] = (lambda u: u.stomp(), 4); FX[i] = fx('star_steel', 'hawk*.5@.7+claw_hit*.8')
    elif U in gods.FORGE: MOVES[i] = (molotoboets, 4); KICKS[i] = (side, 4); FX[i] = fx('star_red', 'blunt_hit*.8@.8+fire_hit*.4')
    else: f = shot(hold=3, bob=3, lean=-5); MOVES[i] = (f, f.hit); FX[i] = dict(fx('star_gold' if U.line == 'tsaritsa' else 'star_steel', 'snake_strike*.6+arrow_impact'), shot=dict(big=1.3, trail='c0f060'))      # второй обычный удар лучниц — выстрел с натяжкой до упора, его делают страница и игра
