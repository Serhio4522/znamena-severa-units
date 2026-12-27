"""Критические удары ветки Духа и Катапульты. Ног у духов нет: они ныряют, раздуваются, проходят насквозь. Кадр 2 — вершина замаха, FX — что происходит у цели."""
import math
import engine, rig, spirits, anyone, fire, folk
from crits_pa import K, back
from crits_op import two, rays, done
from crits_col import ball, ringed, many, H, S, end
from kit import d
anyone.dress(spirits, legs=False)
KICKS = {}
puff = lambda x, y, m, R=16, n=7, q=0: lambda a, p, u: [a.E(m, x + d(q + i * 360 / n)[0] * R, y + d(q + i * 360 / n)[1] * R * .6, 3.4 - i % 3, 3 - i % 3 * .8, vol=1, ink=False) for i in range(n)]
howl = lambda m, x=48, y=24, k=1.: lambda a, p, u: [a.l(m, 4 - i % 2, 2.4, *[v for q in range(-48, 49, 16) for v in (x + math.cos(math.radians(q)) * (8 + i * 8) * k, y + math.sin(math.radians(q)) * (8 + i * 8) * k)]) for i in range(4)]      # волны крика изо рта
tears = lambda n=6, f=0: lambda a, p, u: [a.E('ice', 24 + i * 3.4, 30 + (i * 7 + f * 9) % 30, 1.4, 2.2, vol=0, ink=False, lift=1) for i in range(n)]


def ogonyok(u):
    """раздулся вдвое, крутнулся и прошил врага насквозь"""
    w = K(u, lean=-9, dx=-6, sq=1.3, sv=1.16, mouth=1, extra=ball(31, 40, 11, 'aqua', 9, 20))
    return end(u, [K(u, lean=-4, sq=1.1, sv=1.06), dict(w, sq=1.2, extra=ball(31, 40, 7, 'aqua', 7)), w, K(u, lean=12, dx=8, sq=.82, sv=1.22, mouth=1), K(u, lean=30, dx=24, dy=-4, sq=1.2, sv=.9, mouth=1, extra=rays(66, 34, 'aqua', 6, 20, 10)), K(u, lean=22, dx=25, dy=-2, sq=1.1), K(u, lean=6, dx=12)], 4)
def prizrak(u):
    """тает, возникает вплотную и продевает обе руки врагу сквозь грудь"""
    w = K(u, hand=(40, 44), off=(20, 46), lean=-6, dx=-5, diss=.55, extra=puff(31, 50, 'ice'))
    return end(u, [K(u, hand=(44, 46), lean=-2, diss=.2), dict(w, diss=.4), w, K(u, hand=(46, 34), off=(26, 34), lean=2, dx=6, dy=-6, diss=.5), K(u, hand=(64, 34), off=(56, 38), lean=17, dx=17, mouth=1, away=True, extra=rays(76, 36, 'ice', 5, 16, 8)), K(u, hand=(65, 35), off=(57, 39), lean=16, dx=17, mouth=1), K(u, hand=(54, 40), off=(34, 44), lean=5, dx=9, diss=.25)], 4)
def moroznyy_prizrak(u):
    """намораживает сосульку длиннее руки и всаживает её сверху"""
    w = K(u, **H(44, 4, -24), off=(9, 32), away=True, lean=-11, dy=-5, mouth=1, extra=many(ball(44, -14, 5, 'ice', 7, 10), rays(44, -14, 'ice', 8, 16, 8)))
    return end(u, [K(u, **H(50, 30, 0), lean=-4), dict(w, extra=ball(44, -12, 3, 'ice', 5)), w, dict(w, dy=-11, lean=-14), K(u, **H(60, 44, 128), off=(8, 36), lean=22, dx=13, bob=3, mouth=1, arcs=[S('ice', -70, 118, 44, 13)]), K(u, **H(59, 46, 132), off=(9, 38), lean=20, dx=13, bob=4), K(u, **H(53, 44, 60), lean=6, dx=6)], 4)
def ledyanoy_prizrak(u):
    """заносит ледяной клинок двумя руками и опускает на врага вместе с собой"""
    w = K(u, **two((36, 1), -40), away=True, behind=True, lean=-13, dx=-3, dy=-7, mouth=1)
    return end(u, [K(u, **two((46, 26), -10), lean=-5), dict(w, dy=-3, lean=-9), w, K(u, **two((46, 6), 4), away=True, lean=-4, dx=7, dy=-15, mouth=1), K(u, **two((58, 45), 116), lean=25, dx=13, bob=4, mouth=1, arcs=[S('ice', -78, 116, 56, 19), S('white', -30, 100, 42, 6)]), K(u, **two((57, 47), 122), lean=22, dx=13, bob=5), K(u, **two((50, 42), 50), lean=6, dx=7)], 4)
def dukh_zimy(u):
    """поднял посох, вокруг закружилась вьюга, и вся она сорвалась с посоха"""
    fl = lambda R, q: lambda a, p, u: [spirits.flake(a, 31 + d(q + i * 60)[0] * R, 26 + d(q + i * 60)[1] * R * .8, 4.4 - i % 2, q + i * 20, 'ice', 1.8) for i in range(6)]
    w = K(u, **H(46, 10, -2), off=(12, 18), away=True, lean=-7, dy=-7, mouth=1, extra=many(fl(38, 40), ringed(46, -20, 12, 'ice', 10)))
    return end(u, [K(u, **H(50, 30, 0), off=(12, 36), extra=fl(26, 0)), dict(w, dy=-3, extra=many(fl(34, 20), ringed(46, -20, 8, 'ice'))), w, dict(w, dy=-10, lean=-10, extra=many(fl(30, 70), ball(46, -20, 9, 'ice', 9))), K(u, **H(61, 40, 96), off=(52, 48), lean=18, dx=12, bob=2, mouth=1, arcs=[S('ice', -70, 100, 58, 20)], extra=fl(48, 100)), K(u, **H(60, 41, 100), off=(50, 48), lean=16, dx=12, extra=fl(54, 120)), K(u, **H(53, 42, 30), lean=5, dx=6)], 4)
def plakalshchitsa(u):
    """закрыла лицо и рыдает, потом отняла руки: крик вместе со слезами"""
    c = dict(hand=(38, 30), off=(26, 31), lean=11, bob=3, blink=True)
    return end(u, [K(u, hand=(38, 38), off=(24, 38), lean=5), K(u, **c, extra=tears(6, 0)), K(u, **dict(c, bob=5), extra=tears(7, 1)), K(u, **dict(c, bob=4), extra=tears(8, 2)), K(u, hand=(56, 26), off=(10, 26), lean=-7, dx=7, dy=-6, mouth=1, away=True, extra=howl('lilac')), K(u, hand=(57, 24), off=(9, 24), lean=-9, dx=8, dy=-7, mouth=1, away=True, extra=howl('lilac', k=1.2)), K(u, hand=(46, 40), off=(18, 42), lean=2, dx=4)], 4)
def banshi(u):
    """запрокинула голову, набрала воздуха и закричала врагу в лицо"""
    w = K(u, hand=(54, 14), off=(8, 14), away=True, lean=-17, dx=-5, dy=-8, headx=-3, mouth=1, extra=many(ball(40, 14, 6, 'ecto', 9, 30), rays(40, 14, 'ecto', 12, 22, 9, 10)))
    return end(u, [K(u, hand=(48, 34), off=(14, 34), lean=-7), dict(w, dy=-4, extra=ball(40, 16, 3, 'ecto', 6)), w, dict(w, lean=-21, dy=-10), K(u, hand=(42, 50), off=(4, 40), lean=23, dx=11, headx=5, mouth=1, extra=howl('ecto', 54, 26, 1.25)), K(u, hand=(41, 51), off=(3, 40), lean=24, dx=12, headx=5, mouth=1, extra=howl('ecto', 56, 26, 1.5)), K(u, hand=(46, 47), lean=7, dx=6)], 4)
def vestnitsa_smerti(u):
    """взмыла и скосила врага полным кругом косы"""
    w = K(u, **H(28, 30, -110), off=(38, 38), behind=True, lean=-13, dx=-7, dy=-6, mouth=1)
    return end(u, [K(u, **H(42, 34, -40), off=(20, 42), lean=-6), dict(w, lean=-9, dy=-3), w, K(u, **H(30, 14, -50), off=(22, 24), behind=True, away=True, lean=-6, dx=2, dy=-15, mouth=1, arcs=[S('ruby', -150, -40, 54, 12)]), K(u, **H(60, 38, 104), off=(8, 32), lean=20, dx=14, bob=2, mouth=1, arcs=[S('ruby', -70, 112, 60, 22), S('glow', -20, 100, 44, 7)]), K(u, **H(56, 47, 138), off=(8, 36), lean=17, dx=13, bob=4, arcs=[S('ruby', 60, 140, 50, 10)]), K(u, **H(50, 42, 60), lean=5, dx=6)], 4)


def hurl(u):
    """Полтергейст: поднял вещь над собой, вокруг взлетела вся утварь, и всё разом полетело во врага"""
    th = lambda R, q: lambda a, p, u: [spirits.thing(a, i, 31 + d(q + i * 72)[0] * R, 24 + d(q + i * 72)[1] * R * .7, q + i * 60, .9) for i in range(5)]
    w = K(u, **H(40, 6, -10), off=(18, 8), away=True, lean=-8, dy=-8, mouth=1, extra=th(36, 30))
    return end(u, [K(u, **H(46, 30, 0), off=(14, 34), lean=-3, extra=th(26, 0)), dict(w, dy=-4, extra=th(32, 15)), w, dict(w, lean=-13, dy=-11, dx=-4, extra=th(34, 55)), K(u, **H(60, 34, 90), off=(48, 30), lean=17, dx=9, mouth=1, gone=True, shot=1), K(u, **H(59, 38, 100), off=(46, 36), lean=16, dx=9, mouth=1, gone=True), K(u, **H(52, 40, 40), off=(24, 42), lean=5, dx=4, gone=True)], 4)
def buynyy_dukh(u):
    """развёл сковороду и крышку во всю ширь и хлопнул ими по ушам"""
    w = K(u, **H(58, 22, 20), off=(3, 22), away=True, lean=-13, dx=-5, dy=-5, mouth=1)
    return end(u, [K(u, **H(52, 34, 10), off=(8, 36), lean=-5), dict(w, lean=-9), w, dict(w, lean=-4, dx=8, dy=-9), K(u, **H(60, 28, 74), off=(55, 38), lean=15, dx=16, mouth=1, away=True, extra=rays(72, 30, 'glow', 7, 23, 12)), K(u, **H(58, 27, 66), off=(52, 38), lean=12, dx=15, mouth=1, away=True, extra=rays(72, 30, 'glow', 15, 27, 12, 15)), K(u, **H(52, 36, 30), off=(18, 40), lean=4, dx=7)], 4)
def neupokoennyy(u):
    """раскрутил ядро над головой: два оборота, третий пришёлся во врага"""
    r = lambda q, y=-4: K(u, **H(42, 8, q), off=(12, 30), away=True, lean=-5, dy=y, mouth=1, arcs=[('mist', 42, 4, 36, q - 130, q - 6, 9)])
    return end(u, [K(u, **H(48, 30, 0), lean=-4), r(100, -2), r(300), r(500, -8), K(u, **H(61, 41, 104), off=(7, 34), lean=21, dx=13, bob=3, mouth=1, arcs=[S('mist', -80, 110, 56, 18)]), K(u, **H(60, 44, 112), off=(8, 36), lean=19, dx=13, bob=4), K(u, **H(52, 42, 50), lean=6, dx=6)], 4)
def oderzhimyy_dukh(u):
    """то, что внутри, вырвалось наружу: вырос, раскинул лапы и сомкнул их, как пасть"""
    w = K(u, hand=(56, 10), off=(5, 8), away=True, lean=-10, dx=-4, dy=-7, sq=1.12, sv=1.1, mouth=1, extra=ball(31, 30, 9, 'viol', 9, 20))
    return end(u, [K(u, hand=(46, 38), off=(18, 38), lean=9, bob=4, blink=True), dict(w, dy=-2, sq=1.04, sv=1.03, extra=ball(31, 32, 5, 'viol', 6)), w, dict(w, lean=-14, dy=-11, sq=1.17, sv=1.14), K(u, hand=(61, 44), off=(52, 24), lean=23, dx=16, sq=1.12, sv=1.04, mouth=1, away=True, arcs=[S('viol', -60, 100, 48, 14), S('ruby', 150, 20, 40, 8)]), K(u, hand=(58, 38), off=(54, 34), lean=20, dx=16, sq=1.08, mouth=1, away=True), K(u, hand=(50, 44), off=(20, 44), lean=6, dx=8)], 4)
def gnevnyy_dukh(u):
    """вспыхнул до потолка и обрушился огненным кулаком"""
    fl = lambda s, m='flame': lambda a, p, u: fire.fire(a, 31, 62, 46 * s, 50 * s, p.f / 7, m, 5, arch=.7, cup=True)
    w = K(u, **H(44, 4, -20), off=(8, 14), away=True, lean=-11, dy=-6, mouth=1, extra=fl(1.15))
    return end(u, [K(u, **H(50, 38, 0), lean=6, bob=4, extra=fl(.6)), dict(w, dy=-2, extra=fl(.9)), w, dict(w, lean=-15, dy=-12, extra=fl(1.3)), K(u, **H(60, 46, 120), off=(8, 34), lean=25, dx=15, bob=4, mouth=1, arcs=[S('flame', -84, 114, 56, 21), S('glow', -30, 104, 42, 7)]), K(u, **H(59, 48, 124), off=(9, 36), lean=22, dx=15, bob=5), K(u, **H(52, 43, 50), lean=6, dx=7)], 4)
def dukh_buri(u):
    """ловит молнию с неба, закручивается смерчем и вонзает её"""
    zap = lambda a, p, u: spirits.zigzag(a, 48, -22, 48, 2, 'glow', 5, 3, p.f)
    w = K(u, **H(48, 10, 0), off=(10, 14), away=True, lean=-6, dy=-6, mouth=1, extra=many(zap, rays(48, -2, 'glow', 9, 20, 10)))
    return end(u, [K(u, **H(50, 30, 0), off=(10, 36), lean=-3), dict(w, dy=-3, extra=rays(48, -4, 'glow', 4, 12, 8)), w, dict(w, dy=-9, lean=-10, extra=many(zap, ball(48, -4, 7, 'glow', 9))), K(u, **H(52, 37, 96), off=(8, 28), lean=18, dx=7, mouth=1, extra=rays(72, 40, 'glow', 6, 17, 12)), K(u, **H(51, 38, 98), off=(9, 30), lean=16, dx=7, mouth=1, extra=rays(72, 40, 'glow', 9, 17, 12, 15)), K(u, **H(53, 40, 40), lean=5, dx=7)], 4)


def drummer(u, m, high):
    """бубен над головой, частая дробь и последний удар в полную силу"""
    dr = (34, 26 if high else 34); c = lambda x, y, q, **k: K(u, **H(x, y, q), off=dr, **k)
    w = c(58, 8, 44, lean=-9, dy=-6, away=True, mouth=1)
    return end(u, [c(50, 24, 20, lean=-2), c(46, 18, -80, lean=2, extra=rays(36, 24, m, 14, 19, 8)), dict(w, dy=-3, lean=-5), dict(w, dy=-10, lean=-13), c(46, 16, -112, lean=9, dx=7, mouth=1, extra=many(rays(36, 24, m, 16, 34, 12), howl(m, 52, 30, 1.1))), c(48, 14, -98, lean=7, dx=7, mouth=1, extra=howl(m, 54, 30, 1.4)), c(50, 26, 0, lean=2, dx=3)], 4)
def dukh_khranitel(u): return drummer(u, 'amber', 0)
def dukh_roda(u): return drummer(u, 'glow', 1)
def predok(u):
    """бьёт посохом в землю и указывает на врага: из-за его спины выходит волк рода"""
    w = K(u, **H(48, 14, 0), off=(12, 22), away=True, lean=-8, dy=-7, mouth=1, extra=ball(48, -12, 5, 'amber', 8, 15))
    return end(u, [K(u, **H(49, 34, 2), lean=-3), dict(w, dy=-3, extra=ball(48, -10, 3, 'amber', 5)), w, dict(w, lean=-11, dy=-10), K(u, **H(52, 47, 4), off=(8, 26), lean=10, dx=5, bob=4, mouth=1, extra=many(rays(52, 60, 'amber', 6, 22, 10), rays(66, 32, 'glow', 4, 10, 8))), K(u, **H(52, 47, 4), off=(8, 25), lean=11, dx=5, bob=4, mouth=1), K(u, **H(50, 43, 4), lean=4, dx=2)], 4)
def velikiy_predok(u):
    """воздел обе руки: за врагом встают предки рода и бьют все вместе"""
    halo = lambda R, q: lambda a, p, u: [a.star(31 + d(q + i * 45)[0] * R, 14 + d(q + i * 45)[1] * R * .8, 'amber', 2 - i % 2) for i in range(8)]
    w = K(u, **H(54, 8, 8), off=(6, 10), away=True, lean=-6, dy=-9, mouth=1, extra=many(halo(38, 20), ringed(31, 12, 24, 'amber', 20)))
    return end(u, [K(u, **H(50, 34, 4), off=(12, 40), extra=halo(24, 0)), dict(w, dy=-4, extra=halo(32, 10)), w, dict(w, dy=-13, lean=-10, extra=many(halo(42, 45), ringed(31, 12, 30, 'amber', 50))), K(u, **H(60, 40, 84), off=(6, 26), lean=16, dx=8, bob=2, mouth=1, extra=rays(74, 36, 'amber', 6, 24, 12)), K(u, **H(60, 41, 86), off=(6, 27), lean=15, dx=8, bob=2, mouth=1), K(u, **H(52, 42, 20), lean=4, dx=4)], 4)


def katapulta(u):
    """ложка оттянута до скрипа, машина подпрыгивает и бьёт горящей глыбой"""
    ks = [dict(k) for k in engine._poses(u, 'attack_side')]; out = []; hop = {4: -7, 5: -4, 6: 1}
    for i, j in enumerate((0, 1, 2, 3, 4, 5, 6, 7)):
        k = ks[min(j, len(ks) - 1)]; k.update(dy=(k.get('dy') or 0) + hop.get(i, 0), dx=(k.get('dx') or 0) - (3 if i in (1, 2, 3) else 0), f=j, t=i / 9); out.append(k)
    return out


MOVES = {f.__name__: (f, 4) for f in (ogonyok, prizrak, moroznyy_prizrak, ledyanoy_prizrak, dukh_zimy, plakalshchitsa, banshi, vestnitsa_smerti, buynyy_dukh, neupokoennyy, oderzhimyy_dukh, gnevnyy_dukh, dukh_buri, dukh_khranitel, dukh_roda, predok, velikiy_predok)}
MOVES.update(poltergeyst=(hurl, 4), katapulta=(katapulta, engine.HIT))

_ = lambda w, *k, **o: dict(w=w, k=[list(z) for z in k], **o)
FX = dict(
    ogonyok=_(260, ['ghosts', -200, 420], ['fx', 0, 'star_aqua'], ['fx', 50, 'burst'], ['wave', 30, 'wave_soul'], ['fling', 0, 'hop', 460], ['quake', 0, 5], ['snd', -260, 'blow_in*.6@1.4'], ['snd', 0, 'fire_hit@1.2+ghost_boo*.6@1.4'], size=.8, push=1.6),
    prizrak=_(300, ['ghosts', -300, 360], ['fx', 0, 'star_ice'], ['fx', 60, 'soul_n', 1, 0, -6], ['fling', 0, 'shiver', 620], ['quake', 0, 4], ['snd', -300, 'ghost_boo*.8'], ['snd', 0, 'ghost_touch+ice_hit*.6'], size=.85, push=1.5),
    moroznyy_prizrak=_(340, ['fx', 0, 'star_ice'], ['fx', 40, 'ice'], ['fx', 420, 'shards_ice'], ['wave', 40, 'wave_ice'], ['fling', 0, 'shiver', 420], ['fling', 420, 'back', 360], ['quake', 0, 7], ['snd', -340, 'frost_crack*.6@1.3'], ['snd', 0, 'ice_pierce+frost_crack'], ['snd', 420, 'ice_hit'], size=.9),
    ledyanoy_prizrak=_(380, ['fx', -30, 'slash_ice'], ['fx', 0, 'star_ice'], ['fx', 60, 'ice'], ['fx', 90, 'ice', -1, -18, 4], ['fx', 480, 'shards_ice'], ['wave', 40, 'wave_ice'], ['fling', 0, 'shiver', 480], ['fling', 480, 'back', 420], ['quake', 0, 12], ['snd', -380, 'choirdark*.5+melee_swing*.5@.7'], ['snd', 0, 'ice_hit@.8+sword_clash*.6@.8'], ['snd', 480, 'ice_hit+frost_crack*.7']),
    dukh_zimy=_(520, ['loop', -40, 'twist_aqua', 820], ['fx', 0, 'star_ice'], ['fx', 60, 'ice', 1, -20, 4], ['fx', 130, 'ice', -1, 20, 6], ['fx', 200, 'ice'], ['fx', 720, 'shards_ice'], ['wave', 0, 'wave_ice'], ['wave', 720, 'wave_ice'], ['fling', 0, 'spin', 460], ['fling', 700, 'back', 440], ['quake', 0, 10], ['quake', 720, 18], ['snd', -520, 'ice_blizzard'], ['snd', 0, 'ice_pierce@.8+frost_crack'], ['snd', 720, 'ice_hit@.7+frost_crack@.8']),
    plakalshchitsa=_(420, ['toll', 0, 2, 'c0a8f0'], ['fx', 40, 'puddle', 1, 0, 26], ['fx', 80, 'soul_n', 1, 0, -10], ['fling', 0, 'shiver', 640], ['quake', 0, 6], ['snd', -420, 'ghost_hurt*.7@1.2'], ['snd', 0, 'ghost_death@1.2+ghost_touch'], size=.95),
    banshi=_(460, ['toll', 0, 4, '9cf4b8'], ['fx', 40, 'shards_glass'], ['fx', 100, 'slash_soul', 1, 0, -10], ['wave', 80, 'wave_soul'], ['fling', 0, 'back', 700], ['quake', 0, 13], ['snd', -460, 'blow_in@1.3'], ['snd', 0, 'ghost_death@1.35+ghost_hurt@1.4+pot_break*.5@1.3']),
    vestnitsa_smerti=_(520, ['fx', -40, 'slash_red'], ['fx', 0, 'star_red'], ['fx', 110, 'claws_red', -1], ['fx', 190, 'slash_viol', -1], ['fx', 260, 'soul_n', 1, 0, -26], ['wave', 40, 'wave_viol'], ['fling', 0, 'lift', 620], ['quake', 0, 9], ['quake', 580, 14], ['snd', -520, 'choirdark+bell_dark*.6'], ['snd', 0, 'claw_hit@.7+sword_clash*.6@.8+flesh_hit'], ['snd', 200, 'ghost_death@.7']),
    poltergeyst=_(360, ['more', 0, 3, 100], ['fx', 0, 'star_steel'], ['fx', 100, 'shards_stone'], ['fx', 200, 'star_steel', -1, -8, 6], ['fx', 300, 'shards_glass'], ['fling', 0, 'nudge', 100], ['fling', 100, 'nudge', 100], ['fling', 200, 'nudge', 100], ['fling', 300, 'back', 420], ['quake', 300, 7], ['snd', -360, 'laugh*.6@1.4'], ['snd', 0, 'pot_break'], ['snd', 100, 'pan_hit*.8@1.2'], ['snd', 200, 'wood_hit@1.1'], ['snd', 300, 'pot_break@.8+pan_hit*.7'], shot=dict(big=1.2, trail='9cf4b8'), size=.85),
    buynyy_dukh=_(340, ['fx', 0, 'star_steel', 1, -14, -10], ['fx', 0, 'star_steel', -1, 14, -10], ['toll', 20, 3, 'd8e0f0'], ['fx', 60, 'star_gold', 1, 0, -18], ['fling', 0, 'shiver', 760], ['quake', 0, 9], ['snd', -340, 'laugh*.6@.9'], ['snd', 0, 'pan_hit@.7+gong*.6@1.2'], ['snd', 90, 'pan_hit*.6@.9'], size=.9),
    neupokoennyy=_(380, ['fx', 0, 'star_steel'], ['fx', 40, 'shards_stone'], ['fx', 100, 'claws_bone'], ['wave', 40, 'wave_dust'], ['fling', 0, 'drag', 680], ['quake', 0, 14], ['snd', -420, 'chain'], ['snd', -180, 'chain@1.2+melee_swing*.6@.7'], ['snd', 0, 'stone_hit@.8+chain+blunt_hit']),
    oderzhimyy_dukh=_(520, ['fx', 0, 'jaws_big'], ['fx', 60, 'slash_viol'], ['fx', 130, 'claws_red', -1], ['fx', 190, 'star_viol'], ['fx', 260, 'viol_n', 1, 0, 0], ['wave', 60, 'wave_viol'], ['fling', 0, 'shiver', 260], ['fling', 260, 'lift', 560], ['quake', 0, 12], ['quake', 760, 14], ['snd', -520, 'choirdark*.8+roar_bear*.4@.6'], ['snd', 0, 'bite@.6+claw_hit'], ['snd', 200, 'ghost_death@.75+curse_hit']),
    gnevnyy_dukh=_(420, ['fx', 0, 'burst'], ['fx', 0, 'star_fire'], ['loop', 40, 'fire_l', 720], ['fx', 90, 'shards_fire'], ['fx', 300, 'scorch', 1, 0, 24], ['wave', 0, 'wave_gold'], ['wave', 100, 'wave_dust'], ['burn', 260], ['fling', 0, 'trip', 620], ['quake', 0, 17], ['snd', -420, 'inferno*.7@.8'], ['snd', 0, 'explosion_big+fire_hit']),
    dukh_buri=_(520, ['act', 0], ['loop', -20, 'twist_dust', 900], ['fx', 0, 'star_gold'], ['fx', 260, 'star_aqua'], ['fx', 540, 'star_gold', -1], ['wave', 540, 'wave_gold'], ['fling', 0, 'spin', 520], ['fling', 540, 'lift', 560], ['quake', 0, 9], ['quake', 540, 18], ['snd', -520, 'ice_blizzard*.6@.7+zap*.5'], ['snd', 0, 'lightning_strike'], ['snd', 260, 'lightning_strike*.8@1.15'], ['snd', 540, 'lightning_strike@.8+explosion_big*.5']),
    dukh_khranitel=_(340, ['toll', 0, 3, 'ffd866'], ['fx', 0, 'star_gold'], ['fx', 80, 'spark_gold', -1, 0, -12], ['fling', 0, 'back', 520], ['quake', 0, 7], ['snd', -520, 'drum*.7@1.2'], ['snd', -260, 'drum*.8@1.1'], ['snd', 0, 'drum@.7+blunt_hit*.6'], size=.9),
    predok=_(360, ['beast', 0, 'materyy_volk', -1], ['fx', 0, 'claws_gold'], ['fx', 90, 'star_gold'], ['wave', 0, 'wave_gold'], ['fling', 0, 'back', 480], ['quake', 0, 9], ['snd', -420, 'howl'], ['snd', 0, 'claws+wood_hit*.5'], late=360),
    dukh_roda=_(420, ['toll', -360, 2, 'fff0a0'], ['beast', 0, 'los', -1], ['fx', 0, 'claws_gold'], ['fx', 60, 'star_gold'], ['toll', 40, 3, 'ffd866'], ['wave', 40, 'wave_gold'], ['fling', 0, 'lift', 600], ['quake', 0, 11], ['snd', -640, 'drum@1.1'], ['snd', -420, 'drum'], ['snd', 0, 'drum@.6+blunt_hit@.7+claw_hit*.6'], late=380),
    velikiy_predok=_(540, ['act', 0], ['fx', 0, 'star_gold'], ['fx', 150, 'cross_gold'], ['fx', 300, 'burst'], ['wave', 0, 'wave_gold'], ['wave', 300, 'wave_gold'], ['fling', 0, 'shiver', 280], ['fling', 300, 'trip', 700], ['quake', 0, 9], ['quake', 300, 20], ['snd', -540, 'choirdark*.6@1.3+drum*.7'], ['snd', 0, 'drum+wood_hit'], ['snd', 150, 'drum@.9+wood_hit@.9'], ['snd', 300, 'drum@.6+gold_heavy*.7+quake*.6'], late=260),
    katapulta=_(420, ['meteor', 0, 'rock_fire'], ['fx', 0, 'burst'], ['fx', 40, 'shards_stone'], ['fx', 80, 'shards_fire', -1], ['wave', 0, 'wave_dust'], ['wave', 120, 'wave_dust'], ['loop', 60, 'fire_m', 520], ['fling', 0, 'trip', 640], ['quake', 0, 24], ['snd', -420, 'crank@.7+wood_hit*.5'], ['snd', 0, 'explosion_big*.8+stone_hit@.6+debris'], late=200, shot=dict(hide=1, fast=1.5)))
for _i, _q in FX.items():      # общая золотая вспышка над головой духам холода, огня и смерти не к лицу: сила и так видна в позе
    if _i not in ('dukh_khranitel', 'predok', 'dukh_roda', 'velikiy_predok', 'katapulta'): _q['calm'] = 1
