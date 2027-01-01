"""Общий скелет для веток Скелета и Духа: ближний бой, лук, бросок; скелеты рассыпаются на кости, духи тают."""
import math, sys
from pathlib import Path
from types import SimpleNamespace as NS
import numpy as np
from PIL import ImageChops, ImageOps
ART = Path(__file__).resolve().parent
for _d in ('merchant', 'archer'): sys.path.insert(0, str(ART / _d))
import rig, bows
from rig import SH, SO
from kit import Art, d, ramp, M, INK, N, OX, OY, blur

M.update(jred=ramp('4a1024', '8c1c30', 'd8323c', 'fa6a50', 'ffb090'), jyel=ramp('6a3a1c', 'b4701e', 'f0b432', 'ffde6a', 'fffbd0'), jgre=ramp('0c3830', '146448', '2ca25a', '6cd070', 'c4f8a0'), jblu=ramp('16245c', '2442a0', '3c7ae4', '74b4fc', 'c4ecff'), pink=ramp('5a1c4c', '9c3074', 'e05ca0', 'ff9cc4', 'ffe0ec'),
         cream=ramp('6a5450', 'a88c78', 'e0c8a0', 'f8e8c4', 'ffffff'), paint=ramp('7080a0', 'a8b8d0', 'e4ecf6', 'ffffff', 'ffffff'), antler=ramp('5a3c30', '946a48', 'cca470', 'ecd09c', 'fff2cc'), mirror=ramp('2c5478', '4c94b8', '8cd4e4', 'd0f8fc', 'ffffff'),
    bone=ramp('4a3640', '8a7068', 'cdbb98', 'efe4c4', 'ffffff'), obone=ramp('3a2a34', '6e5450', 'a48c70', 'cfb990', 'f4e6c0'), dbone=ramp('241f34', '474260', '7c7894', 'adaabe', 'e2e0ec'),
    rust=ramp('2e1a26', '5e2e28', '964a2c', 'c87a40', 'eab070'), rag=ramp('231f30', '3e3848', '645a66', '8e8288', 'bcb0ac'),
    flame=ramp('7c1c28', 'd0441c', 'ff8c24', 'ffcc48', 'fffbd8'), ecto=ramp('0e4a44', '1c8468', '4cd08c', 'a2f8b0', 'f4ffe4'),
    mist=ramp('2a4478', '4c7cb8', '8cc4ec', 'cceeff', 'ffffff'), lilac=ramp('3a2468', '6446a4', 'a084dc', 'd6c2fa', 'ffffff'),
    storm=ramp('161c40', '2a3870', '4a64ac', '7ca0e0', 'c8e4ff'), slime=ramp('26401c', '4a7420', '88b42c', 'c4e84c', 'f6ffa8'),
    wrath=ramp('38102c', '701c34', 'b83438', 'f0704c', 'ffc890'), amber=ramp('6c3418', 'b06c20', 'eeb044', 'ffe28c', 'fffbe0'), teal=ramp('0c3440', '146068', '2c9c98', '74dcc8', 'd8fff0'))
HIT = 4
DIRS = ('side', 'up', 'down', 'upl', 'downl')
MORE = ('up2', 'down2')
def more(u): return MORE + ('up3', 'down3') if u.id.startswith('hero_luchnik') else MORE if u.kind in ('bow', 'xbow') else ()      # up3 и down3: точно вверх и вниз
#                                    # только у луков и арбалетов: под 60°, чтобы стрела сразу смотрела на дальнюю цель
ROWS = [('idle', 7, True), ('walk', 11, True), ('attack_side', 12, False), ('attack_up', 12, False), ('attack_down', 12, False), ('skill', 9, False), ('hurt', 12, False), ('death', 11, False), ('attack_upl', 12, False), ('attack_downl', 12, False), ('turn', 18, False)]      # turn у зверей не рисуется: их картинку игра отражает сразу


# ------------------------------------------------------------------ позы
MAGE = dict(side=((54, 37), 58), up=((50, 21), 24), down=((50, 46), 122), upl=((34, 7), -34), downl=((26, 45), 216))      # куда вытянут посох в миг чар


def tip(u, p):
    """конец посоха: отсюда вылетают чары"""
    x, y = d(p['wa'] if isinstance(p, dict) else p.wa); h = p['hand'] if isinstance(p, dict) else p.hand; return h[0] + x * u.wlen, h[1] + y * u.wlen


def magic(u, way):
    """колдун: поднимает посох, на конце растёт шар, на кадре HIT посылает его во врага"""
    r = rig.rest(u); th = bows.DIRS[way]; fx, fy = d(th); h, wa = MAGE[way]
    def pose(h, wa, **kw): o = dict(r); o.update(hand=h, wa=wa, hang=wa, pose='attack'); o.update(kw); return o
    a = pose((u.hand[0] - 2, u.hand[1] - 7), u.wa - 10, lean=-3 * fx, bob=.6, charge=.45); b = pose((u.hand[0] - 3, u.hand[1] - 12), u.wa - 18, lean=-5 * fx, dx=-2 * fx, bob=1.4, charge=1)
    e = pose(h, wa, lean=6 * fx, dx=4 * fx, dy=2 * max(0, fy), bob=1, mouth=1, shot=1); m = rig.mix(b, e, .5); m['charge'] = 1; f = dict(e, hand=(h[0] - 2 * fx, h[1] - 2 * fy), wa=wa - 5 * (1 if fx > 0 else -1), shot=0)
    ks = [dict(k) for k in (rig.mix(r, a, .6), a, b, m, e, f, rig.mix(f, r, .55), r)]
    for i, k in enumerate(ks):
        k.update(t=i / 7, f=i, th=th, smear=None, pose='attack', stride=[0, -.2, -.3, .3, .6, .6, .2, 0][i] * abs(fx))
        if way == 'upl' and i in (3, 4, 5): k.update(away=True, headx=1.5)
    if way == 'upl': rig.clear(u, ks[6])
    return ks


BOWL = dict(side=(54, 46), up=(50, 38), down=(48, 48), upl=(20, 38), downl=(16, 48))


def bowl(u, way):
    """бросок с низа: камень катится по земле"""
    r = rig.rest(u); th = bows.DIRS[way]; fx, fy = d(th); s = 1 if fx > 0 else -1; low = u.long * .6
    def pose(h, wa, **kw): o = dict(r); o.update(hand=h, wa=wa, hang=wa, pose='attack'); o.update(kw); return o
    a = pose((44 - 14 * s, 46), 0, lean=4 * s, bob=2); b = pose((44 - 11 * s, 42), 0, lean=9 * s, dx=-3 * s, bob=4); h = BOWL[way]
    e = pose(h, 0, lean=12 * s, dx=5 * s, bob=2 + low, mouth=1, shot=1); f = pose((h[0] + 4 * s, h[1] - 12), 0, lean=7 * s, dx=4 * s, bob=2)
    ks = [dict(k) for k in (rig.mix(r, a, .6), a, b, rig.mix(b, e, .6), e, f, rig.mix(f, r, .6), r)]
    for i, k in enumerate(ks): k.update(t=i / 7, f=i, th=th, smear=None, gone=4 <= i < 7, stride=[0, -.3, -.5, .4, .9, .8, .3, 0][i])
    return ks


def lob(u, way):
    """баскетбольный бросок: берёт камень двумя руками, приседает, выпрямляется и посылает его вверх, навесом. two — насколько камень уже в обеих руках"""
    r = rig.rest(u); fx = d(bows.DIRS[way])[0]; w = u.r * .72; up = u.long
    def pose(x, y, **kw): o = dict(r); o.update(hand=(x + w, y), off=(x - w, y), wa=0, hang=0, two=1, pose='attack'); o.update(kw); return o
    a = pose(35, 48, bob=3, lean=2 * fx); b = pose(33, 47, bob=6, lean=-4 * fx); c = pose(32, 24, bob=2, lean=-3 * fx, away=True, mouth=1)
    e = pose(33 + 5 * fx, 5, bob=-3, dy=-5, lean=4 * fx, away=True, mouth=1, shot=1); f = pose(34 + 9 * fx, 10, bob=-1, dy=-1, lean=5 * fx, away=True, mouth=1); m = rig.mix(r, a, .55); m['two'] = .55; q = rig.mix(f, r, .6); q.update(two=1, off=(r['off'][0] - 1, r['off'][1] - 8))
    ks = [dict(k) for k in (m, a, b, c, e, f, q, r)]; ks[7]['two'] = 0
    for i, k in enumerate(ks): k.update(t=i / 7, f=i, th=bows.DIRS[way], smear=None, pose='attack', gone=4 <= i < 7, stride=0)
    return ks


def bare(u):
    """камень ещё летит: великан опустил пустые руки, дышит и переминается, а не замирает (просьба автора 30.12)"""
    ks = [dict(k) for k in bows.idle(u)]
    for i, k in enumerate(ks): q = math.sin(i / len(ks) * math.tau); k.update(gone=True, two=0, blink=False, hand=(u.hand[0] + 1.4 + .6 * q, 47 + 1.2 * q), off=(u.off[0] - .6 * q, u.off[1] + 1.2 * q), wa=0, hang=0, lean=k.get('lean', 0) + 1.4 * q, bob=k.get('bob', 0) + .8 * abs(q))
    return ks


def attack(u, way):
    if u.own: return u.own(u, way)                              # свой замах: праща, кнут, аркан (folk.py)
    if u.kind == 'throw' and u.lob: return lob(u, way)
    if u.kind == 'bow': return bows.attack(u, way)
    if u.kind == 'magic': return magic(u, way)
    if u.kind == 'throw' and u.roll: return bowl(u, way)
    if u.kind == 'beat': return beat(u, way)
    if u.kind != 'throw': return rig.attack(u, way)
    th, sgn = rig.DIRS[way]; ks = rig.swing_keys(u, th, sgn)
    for i, k in enumerate(ks):
        k.update(th=th, t=i / 7, f=i, smear=None, behind=way == 'side' and i in (1, 2), gone=4 <= i < 7, shot=int(i == HIT), stride=0)
        if way == 'upl' and i < 6: s = rig.OVER['swing'][i]; k.update(hand=(k['hand'][0] + s[0], k['hand'][1] + s[1]), away=i >= 3, headx=1.5 if i >= 3 else 0)
        if way == 'upl' and i == 6: rig.clear(u, k)
    return ks


def death(u):
    if getattr(u, 'steed', None) or getattr(u, 'steed_', None): import horse; return horse.death(u)
    if u.dies == 'fall': return rig.death(u)
    ks = []
    for i, k in enumerate((0, .1, .3, .6, .86, 1, .95, 1) if u.dies == 'crumble' else (0, .12, .28, .44, .6, .76, .9, 1)):
        r = rig.rest(u); r.update(hurt=True, pose='death', t=i / 7, f=i, hand=(u.hand[0] - 2 * min(1, 3 * k), u.hand[1] + 2 * k), **{'crumb' if u.dies == 'crumble' else 'diss': k})
        if u.dies != 'crumble': r['lean'] = -9 * k; r['off'] = (u.off[0] - 2, u.off[1] - 8 * k)
        ks.append(r)
    return ks


def beat(u, way):
    """бубен впереди, колотушка бьёт в него, на кадре HIT к врагу летят звуковые волны"""
    th = rig.DIRS[way][0]; fx, fy = d(th); r = rig.rest(u); up = way in ('up', 'upl')
    drum = (30 + 7 * fx, 42 + (-9 if up else 6 if way in ('down', 'downl') else 0)); far = (drum[0] + 17, drum[1] - 17); hit = (drum[0] + 2 + .79 * u.wlen, drum[1] - 1 - .62 * u.wlen)      # головка колотушки приходит в середину бубна
    def pose(h, wa, **kw): o = dict(r); o.update(hand=h, wa=wa, off=drum, pose='attack', th=th); o.update(kw); return o
    a = pose((far[0] - 3, far[1] + 6), 15, lean=-2 * fx); b = pose(far, 35, lean=-5 * fx, bob=1); c = pose((far[0] + 1, far[1] - 2), 48, lean=-6 * fx, bob=1.5)
    m = pose((far[0] - 1, far[1] + 2), -50, lean=2 * fx); e = pose(hit, -128, lean=6 * fx, dx=4 * fx, dy=2 * fy, mouth=1, bob=1); f = pose((hit[0] + 2, hit[1] - 4), -96, lean=4 * fx, dx=2 * fx, mouth=1)
    ks = [a, b, c, m, e, f, rig.mix(f, r, .6), r]; ks = [dict(k) for k in ks]
    for i, k in enumerate(ks): k.update(t=i / 7, f=i, th=th, smear=None, pose='attack')
    return ks


def shoot(u, way='side'):
    """умение-выстрел колдуна или великана (sk = 'shot'): замах подольше, снаряд вылетает на кадре 5, в цели на кадре bows.LAND"""
    if u.kind == 'bow': return bows.skill(u, way)
    ks = attack(u, way); out = []; o = tip(u, ks[HIT]) if u.kind == 'magic' else ks[HIT]['hand']
    for i, j in enumerate((0, 1, 2, 2, 3, 4, 5, 5, 6, 7)):
        k = dict(ks[j]); k.update(pose='skill', f=i, t=i / 9, k=1 if 2 <= i <= 7 else .4, shot=0, charge=min(1, i / 3) if i < 5 else 0, sway=math.sin(i * .9))
        if i == 3: k['bob'] += .8
        if i >= 5: k['aim'] = (o, bows.DIRS[way])
        out.append(k)
    return out


def skill(u):
    ks = u.act(u) if u.act else shoot(u) if u.kind == 'bow' or u.sk == 'shot' else rig.skill(u)
    for k in ks: u.tweak(k)
    return ks


CRITS = None
KICKS = {}
def kicks(): crits(); return KICKS                          # второй вариант обычного удара: id -> (функция поз, кадр удара), строка kick в листе
def crits():
    """критические удары: id бойца -> (функция поз, кадр удара). Пишутся в folk/crits_*.py, каждая ветка в своём файле"""
    global CRITS
    if CRITS is None:
        import importlib; CRITS = {}
        for f in sorted((ART / 'folk').glob('crits_*.py')): m = importlib.import_module(f.stem); CRITS.update(m.MOVES); KICKS.update(getattr(m, 'KICKS', {}))
    return CRITS


# кому тесно в кадре: сдвиги лежат в hero/crit_moves.py, FIT
WIDE = 'pa_kochevnik vechny_strazh rytsar_smerti op_knyazhiy_znamenosets povelitel_plameni ub_fekhtovalshchik ub_master_klinka ub_tantsuyushchiy kostyanoy_golem kostyanoy_koloss kostyanoy_strazh kostyanoy_titan kr_master_oruzheynik kr_stenolom kr_khuskarl op_master_pik op_verkhovnyy_palach lov_titanov'.split()
def poses(u, a):
    ks = _poses(u, a)
    if getattr(u, 'steed', None) or getattr(u, 'steed_', None): import horse; horse.seat(u, ks)
    if getattr(u, 'haft', 0) and a[:4] not in ('atta', 'crit', 'kick', 'deat'):         # двумя руками за одно древко и в стойке, и на ходу
        for k in ks: x, y = d(k['wa']); k['off'] = (k['hand'][0] - x * u.haft, k['hand'][1] - y * u.haft)
    if getattr(u, 'haft', 0) and a[:4] in ('atta', 'crit', 'kick'):                      # замахиваясь, перехватывает древко ближе к лезвию
        for i, k in enumerate(ks): k['slide'] = u.slip * min(1, i / 2, (len(ks) - 1 - i) / 2)
    if (u.id.startswith('hero_') or u.id in ('ce_svyatoy_voitel', 'ce_magistr_ordena', *WIDE)) and a[:4] in ('atta', 'crit', 'kick', 'deat', 'rush'): crits(); import crit_moves; crit_moves.fit(u, a, ks)
    return ks
def _poses(u, a):
    if hasattr(u, 'motion') and a != 'kick': return u.motion(a)                # у зверей свой скелет
    if a.startswith('attack_'):
        ks = attack(u, a[7:]); [u.wind(k) for k in ks]; far = getattr(u, 'reach_', 0)
        for i, k in enumerate(ks):                               # длинному оружию не хватает кадра: боец бьёт с чуть большего расстояния, шаг к врагу пересчитает step
            if far and 3 <= i <= 6: v = d(rig.DIRS[a[7:]][0]); z = far * (1 if i < 6 else .5); k['dx'] = k.get('dx', 0) - v[0] * z / .6 * .6; k['dy'] = k.get('dy', 0) - v[1] * z
        return ks
    if a == 'crit': ks = crits()[u.id][0](u); [u.wind(k) for k in ks if hasattr(u, 'wind')]; return ks
    if a.startswith('crit_'): import crit_moves; ks = crit_moves.aimed(u, a[5:], crits()); [u.wind(k) for k in ks]; return ks
    if a == 'kick': return kicks()[u.id][0](u)
    if a in getattr(u, 'acts', ()): return u.acts[a][0](u)      # движение способности: своя строка листа у боссов и богов
    if a == 'bare': return bare(u)
    if a == 'rush': return u.rush()                       # всадник скачет сквозь строй: hero/riders.py
    if a in ('hay', 'rake'): import hay; return hay.ACTS[u.id][a][0](u)      # крестьянин и стог сена: folk/hay.py
    if a == 'kick2': return kicks()[u.id + '+'][0](u)      # третий обычный удар у мастеров меча
    if a == 'stab': return kicks()[u.id + '='][0](u)      # метатель копья бьёт им в упор, а не бросает
    if a == 'idle': return u.still() if hasattr(u, 'still') else bows.idle(u)      # still: своя стойка, до 10 кадров (Ястребник)
    return dict(turn=rig.turn, walk=bows.walk, hurt=bows.hurt, death=death, skill=skill)[a](u)


# ------------------------------------------------------------------ руки
def elbow(s, h, h0=None, stretch=0, L=9):
    """Локоть. Пока кисть рядом с местом покоя h0, он закреплён и едет вместе с кистью, а не гуляет туда-сюда.
    Далеко от покоя гнётся вниз и наружу; сторону меняет плавно, через прямую руку, без скачка."""
    def bend(h):
        dx, dy = h[0] - s[0], h[1] - s[1]; q = math.hypot(dx, dy) or 1
        k = math.sqrt(max(0, L * L - q * q / 4)) * (.5 - .32 * stretch); return (s[0] + h[0]) / 2, (s[1] + h[1]) / 2, -dy / q, dx / q, k
    side = 1 if s[0] > 30 else -1; x, y, ax, ay, k = bend(h); v = max(-1, min(1, (ay + .6 * side * ax) * 2.5)); far = (x + ax * k * v, y + ay * k * v)
    if h0 is None: return far
    x0, y0, bx, by, k0 = bend(h0); near = max(((x0 + bx * k0 * z, y0 + by * k0 * z) for z in (-1, 1)), key=lambda e: side * (e[0] - s[0]) + .5 * (e[1] - s[1]) - 9 * (e[1] < s[1] - .5))
    near = near[0] + (h[0] - h0[0]) / 2, near[1] + (h[1] - h0[1]) / 2
    w = max(0, min(1, (10 - math.dist(h, h0)) / 7)); return near[0] * w + far[0] * (1 - w), near[1] * w + far[1] * (1 - w)


def limb(a, mat, s, e, h, w0, w1, vol=2, lift=0):
    """рука одним гибким рукавом, без шариков на плече и локте"""
    c = (2 * e[0] - (s[0] + h[0]) / 2, 2 * e[1] - (s[1] + h[1]) / 2); L, R = [], []
    for i in range(9):
        t = i / 8; x = (1 - t) ** 2 * s[0] + 2 * t * (1 - t) * c[0] + t * t * h[0]; y = (1 - t) ** 2 * s[1] + 2 * t * (1 - t) * c[1] + t * t * h[1]
        dx = 2 * (1 - t) * (c[0] - s[0]) + 2 * t * (h[0] - c[0]); dy = 2 * (1 - t) * (c[1] - s[1]) + 2 * t * (h[1] - c[1]); q = math.hypot(dx, dy) or 1; w = (w0 + (w1 - w0) * t) / 2
        if i == 0: x -= dx / q * w * .5; y -= dy / q * w * .5; w *= .8
        L.append((x - dy / q * w, y + dx / q * w)); R.append((x + dy / q * w, y - dx / q * w))
    a.P(mat, *[v for p in L + R[::-1] for v in p], vol=vol, lift=lift)


def arm(a, u, s, h, h0, stretch=0, hold=True, away=False):
    """рисует руку, возвращает направление предплечья. С вещью (hold) рука из двух округлых частей, пустая гладкая.
    Плечо лежит в слое под головой, чтобы рука не росла из бороды или груди"""
    if u.arm == 'none': return 180                              # рук нет: огонёк
    e = elbow(s, h, h0, stretch); w = u.aw; right = s[0] > 30; sl = getattr(u, 'sleeve_r', u.sleeve) if right else u.sleeve; same = sl == u.glove; top = a.img; up = a.layers['armR' if right else 'armL']
    if away: a.img = up                                         # рука поднята: идёт за головой, кисть и лук перед ней
    if u.arm == 'bone':
        a.img = up; a.L(sl, w * .5, *s, *e, vol=1); a.E(sl, *s, w * .42, w * .42, vol=1); a.img = up if away else top; a.L(sl, w * .46, *e, *h, vol=1); a.E(sl, *e, w * .33, w * .33, vol=1)      # плечо уходит под наплечник
    elif u.arm == 'mitt':                                      # один кружок и варежка
        a.img = up; q = math.dist(s, h) or 1; t = max(.35, 1 - 5 / q); a.L(sl, w, *s, s[0] + (h[0] - s[0]) * t, s[1] + (h[1] - s[1]) * t, vol=2)
    elif hold: a.img = up; a.L(sl, w, *s, *e, vol=2); a.img = up if away else top; a.L(sl, w - 1, *e, *h, vol=2)
    else: a.img = up if h[1] > 36 else top; limb(a, sl, s, e, h, w, w * (.72 if same else .9))
    a.img = top
    ux, uy = h[0] - e[0], h[1] - e[1]; q = math.hypot(ux, uy) or 1; ux, uy = ux / q, uy / q
    if u.cuff:
        c = (h[0] - ux * 2.6, h[1] - uy * 2.6); hw = w * .5
        a.L(u.cuff, 2.6, c[0] - uy * hw, c[1] + ux * hw, c[0] + uy * hw, c[1] - ux * hw, vol=1)
    return math.degrees(math.atan2(ux, -uy))


def loosebone(a, mat='bone', L=8, w=2.4):
    a.L(mat, w, -L / 2, 0, L / 2, 0, vol=1)
    for k in (-1, 1):
        for j in (-1, 1): a.E(mat, k * L / 2, j * 1.1, 1.4, 1.4, vol=0, ink=False, lift=1)


# ------------------------------------------------------------------ кадр
DEF = dict(f=0, th=90, k=0, hold=False, nock=False, bolt=False, vib=0, shot=0, pull=False, away=False, crumb=0, diss=0, gone=False, fo=180, fh=180, tilt=0, sv=1, cast=0, two=0, spin=0, sheer=0, orb=None, seat=(0, 0), roll=0, lay=0, loose=0, whip=0, ring_=0)


HEX = (62, 54)                                              # шаг клетки поля: вправо и между рядами (ряды сдвинуты на полклетки)


def cell(col, row=0):
    """место в кадре, где стоят ноги бойца из соседней клетки: cell(1) справа, cell(.5, -1) справа сверху, cell(-.5, 1) слева снизу"""
    return 31 + col * HEX[0], 60 + row * HEX[1]


def moody(sat, val, *names):
    """те же материалы, но глуше и темнее: краски ночи и старой ткани. Боец с полем mood рисуется ими"""
    out = {}
    for n in names:
        out[n] = [tuple(int(max(0, min(255, (g + (c - g) * sat) * v))) for c in t) for t in M[n] for g, v in ((t[0] * .3 + t[1] * .55 + t[2] * .15, val),)]
    return out


def frame(u, p, arrows=True, view=0):
    g = getattr(u, 'mood', None)
    if not g: return _frame(u, p, arrows, view)
    old = {k: M[k] for k in g}; M.update(g)
    try: return _frame(u, p, arrows, view)
    finally: M.update(old)


def _frame(u, p, arrows=True, view=0):
    if hasattr(u, 'picture'): return u.picture(p, arrows, view)
    p = NS(**p); p.u = u
    for k, v in DEF.items():
        if not hasattr(p, k): setattr(p, k, v)
    if not hasattr(p, 'draw'): p.draw = 0
    if p.hang is None: p.hang = 180
    if u.kind == 'bow' and p.hold:
        x, y = d(p.wa); g = u.bd + u.pull * p.draw; p.off = (p.hand[0] - x * g, p.hand[1] - y * g)
    a = (GhostArt if u.hover else Art)(); a.nofolk = getattr(p, 'cast', 0); a.layers.clear(); a.order.clear()
    for n in ('fxback', 'hfire', 'wback', 'back', 'legs', 'body', 'armL', 'armR', 'pads', 'wmid', 'head', 'off', 'smear', 'arm', 'weapon', 'hand', 'fx', 'fxfront'): a.use(n)
    c, sc = p.crumb, u.size; hov = 0; tl = getattr(u, 'tall', 0)      # tall: насколько выше обычного само туловище (великаны), голова, плечи и руки поднимаются вместе с ним
    if tl: p.hand = (p.hand[0], p.hand[1] - tl * .5 * (1 - c)); p.off = (p.off[0], p.off[1] - tl * .5 * (1 - c)); up = lambda q: (q[0] + (1.4 if q[0] > 30 else -1.4), q[1] - tl * .8)
    else: up = lambda q: q
    if u.hover: hov = u.hover + (1.6 * math.sin(p.t * math.tau) if p.pose in ('idle', 'walk') else 0) + 5 * p.diss
    st = 1 if u.kind == 'bow' and (p.hold or p.shot) else 0; fall = p.fall
    sx, sy = 30 + p.dx * .6, 36 + p.dy
    with a.at(-view, 0), a.at(sx, sy, p.spin), a.at(-sx, -sy), a.at(30 + p.dx * .6 + 9 * fall, 60 + p.dy - hov - u.fat * min(1, fall), p.tilt - 88 * fall, sc * getattr(p, 'sq', 1), sc * p.sv), a.at(-30, -60):
        a.pose_ = p; a.use('legs')
        with a.at(30, 60, 0, 1 + .25 * c, 1 - .7 * c), a.at(-30, -60): u.legs(a, p)
        rs = getattr(u, 'rs', 1); hs = getattr(u, 'hs', 1 if rs == 1 else .92); lean = a.at(30 + p.dx * .4 + p.seat[0], 47 + p.bob - u.long + p.seat[1], p.lean * .8 + p.roll, rs, rs)      # rs: всадник меньше коня
        with lean, a.at(-30, -47):
            with a.at(30, 61 - p.bob, -7 * c, 1 + .22 * c, 1 - .62 * c), a.at(-30, -61 + p.bob):
                
                with a.at(31, 51, 0, 1 + tl * .012, 1 + tl / 24) if tl else a.at(0, 0), a.at(-31, -51) if tl else a.at(0, 0): a.use('back'); u.back(a, p); a.use('body'); u.body(a, p)
            with a.at(31 + p.headx - 10 * c, 33 - tl * (1 - c) + p.bob * .25 + 21 * c * c, -p.lean * .35 + (6 if p.hurt and not c else 0) - 62 * c, hs, hs), a.at(-31, -33):
                if c < .9 and p.diss < .3: a.use('hfire'); u.headfire(a, p, 1 - c)          # огонь короны ходит вместе с головой
                a.use('head'); u.head(a, p)
            a.use('off')
            if c < .25: p.fo = arm(a, u, up(u.so), p.off, u.off, .7 if u.offfree else 0, not u.offfree, p.away)
            with a.at(p.off[0] - 5 * c, p.off[1] + (55 - p.off[1]) * c * c, p.oa - 55 * c): u.off_at = a.tr(0, 0); u.offhand(a, p)
            a.use('arm')
            if c < .25: p.fh = arm(a, u, up(u.sh), p.hand, u.hand, st, u.kind != 'punch' or not u.hover, p.away)
            if not (p.drop or p.gone):
                a.use('wback' if p.behind else 'weapon')
                with a.at(p.hand[0] + 5 * c, p.hand[1] + (56 - p.hand[1]) * c * c, p.wa + ((92 if u.kind != 'bow' else 176) - p.wa) * c): u.weapon(a, p)
            if c < .25:
                a.use('hand')
                with a.at(*p.hand, p.wa): u.hand_ = a.tr(0, 0); u.end_ = a.tr(0, -u.wlen); u.fist(a, p)      # где на картинке кисть и конец посоха: оттуда летят чары второго удара и крита
            if p.smear: a.use('smear'); rig.smear(a, u, p)
            a.use('fx')
            if p.pose == 'skill' and (p.f < 9 or u.far):
                if not u.long and not u.ground: u.fx(a, p)
            elif u.kind == 'magic' and p.pose == 'attack':
                x, y = tip(u, p)
                if p.shot:
                    for q in range(0, 360, 60): v, w = d(q + 15); a.l(u.smear, 4 if q % 120 else 3, 1.3, x + v * 4, y + w * 4, x + v * 9, y + w * 9)
                    if arrows:
                        with a.at(x, y, p.th): u.arrow(a, -u.alen - 3)
                elif p.charge > .2: orb(a, x, y, 5 * p.charge, u.smear, p.f)
            elif p.shot:
                if not u.roll and not u.lob and (not u.own or u.kind == 'bow'): bows.flash(a, u, p)
                if arrows:
                    with a.at((p.hand[0] + p.off[0]) / 2, p.hand[1]) if u.lob else a.at(*p.hand, p.th if u.kind == 'throw' else p.wa): u.arrow(a, -u.muzzle - u.alen - 3)
            elif u.kind == 'beat': u.beatfx(a, p) if p.pose == 'attack' else None
            elif p.pose == 'attack' and p.f == HIT and not getattr(p, 'quiet', 0) and (not u.own or u.kind == 'swing' or getattr(u, 'steel_', 0)): rig.spark(a, u, p)
        if c > .2:                                                 # кости раскатываются
            a.use('fx')
            for i in range(3 + u.tier):
                x = 4 + (i * 23 + 7) % 54; h = max(0, 1 - c) * (14 + i % 3 * 8)
                with a.at(30 + (x - 30) * (.5 + .5 * c), 60 - i % 2 * 2 - h, i * 47 + c * 90): loosebone(a, u.bonemat, 7 + i % 3)
    if (u.long or u.ground) and p.pose == 'skill' and (p.f < 9 or u.far):          # у великана эффект стоит на земле и не крутится вместе с ним в прыжке
        q = NS(**p.__dict__); v = lambda h: (h[0] + p.dx, h[1] - u.long + p.bob + p.dy); q.hand = v(p.hand); a.use('fx')
        if hasattr(p, 'aim'): q.aim = (v(p.aim[0]), p.aim[1])
        with a.at(30 - view, 60, 0, sc), a.at(-30, -60): u.fx(a, q)
    if p.drop and p.lay: import horse; a.use('weapon'); horse.dropped(a, p, u, sc)
    elif p.drop and u.dies == 'fall':                                  # оружие выпало из руки и лежит рядом
        a.use('weapon'); q = p.drop
        with a.at(44 + 6 * q, 44 + 14 * q - 14 * math.sin(math.pi * min(1, q)), u.wa + (u.lie - u.wa) * q, sc): u.weapon(a, p)
    a.use('fxback')
    if not c and fall < .1 and p.diss < .15 and not view: u.aura(a, NS(**{**p.__dict__, 't': p.f / 8}) if p.pose in ('attack', 'skill') else p)    # дымка и снег не замирают во время удара
    if u.hover: ghostly(a, u, p)
    if p.sheer:                                                  # невидимка: сам боец просвечивает, эффект нет
        for n, L in a.layers.items():
            if not n.startswith('fx'): L[..., 3] = (L[..., 3] * (1 - .8 * p.sheer)).astype(np.uint8)
    if getattr(p, 'mir', 0):                                      # боец повернулся в другую сторону: весь кадр зеркально
        plain = a.compose; a.compose = lambda *z: ImageChops.offset(ImageOps.mirror(plain(*z)), 2 * (OX + 30) - N, 0)
    return a


def orb(a, x, y, r, mat, f=0):
    """шар чар на конце посоха"""
    a.E(mat, x, y, r, r, vol=0, ink=False, lift=0); a.E(mat, x, y, r * .66, r * .66, vol=0, ink=False, lift=1); a.E(mat, x, y, r * .3, r * .3, vol=0, ink=False, lift=2)
    for i in range(3): v, w = d(i * 120 + f * 40); a.star(x + v * (r + 3), y + w * (r + 3), mat, 1)


NOISE = None
def noise():
    global NOISE
    if NOISE is None:
        r = np.random.default_rng(7); n = blur(r.random((N, N)), 1); n = (n - n.min()) / (n.max() - n.min()); NOISE = .72 * n + .28 * r.random((N, N))
        q = np.argsort(np.argsort(NOISE.ravel())).reshape(N, N); NOISE = q / N / N
    return NOISE


class GhostArt(Art):
    """у духов контур не чернильный, а тёмный оттенок самой дымки"""
    def put(self, mat, m, ink=True, vol=2, lift=0):
        if ink is True and m.any() and isinstance(mat, str):
            g = m.copy(); g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
            self.img[g & ~m] = tuple(int(x * .62 + y * .38) for x, y in zip(M[mat][0], INK)) + (255,); ink = False
        return Art.put(self, mat, m, ink=ink, vol=vol, lift=lift)


def ghostly(a, u, p):
    """хвост духа тает в воздухе; при гибели так же тает весь дух"""
    yy, xx = np.mgrid[0:N, 0:N]; y0 = u.fade + OY
    for n in ('back', 'legs', 'body'):
        L = a.layers[n]; al = L[..., 3] > 0
        for k, v in enumerate((205, 150, 95, 55)): L[..., 3][al & (yy >= y0 + k * 2.4)] = v
    if not p.diss:                                                       # мягкое сияние вокруг
        m = np.zeros((N, N), bool)
        for n in ('back', 'legs', 'body', 'head', 'armL', 'armR', 'off', 'arm', 'hand'): m |= a.layers[n][..., 3] > 0
        b = a.layers['fxback']; col = M[u.halo or u.mat][3]
        for v in (70, 34):
            g = m.copy(); g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]
            q = g & ~m & (b[..., 3] == 0) & (yy < y0 + 4); b[q] = col + (v,); m = g
    if p.diss:
        q = np.clip(noise() * .75 + .25 * (1 - (yy - OY) / 64), 0, 1)       # снизу вверх
        k = p.diss * 1.12
        for n in ('wback', 'back', 'legs', 'body', 'wmid', 'head', 'armL', 'armR', 'off', 'arm', 'weapon', 'hand'):
            L = a.layers[n]; al = L[..., 3] > 0
            edge = al & (q < k + .07) & (q >= k); L[edge, :3] = M[u.smear][4 if p.f % 2 else 3]
            L[..., 3][q < k] = 0
        a.use('fx')
        for i in range(10):                                              # искры души улетают вверх
            t = p.diss * 1.3 - i * .05
            if 0 < t < 1:
                x = 14 + (i * 13) % 34 + 4 * math.sin(t * 7 + i); a.E(u.smear, x, 46 - 44 * t - i % 3 * 5, 2.6 * (1 - t) + .6, 2.6 * (1 - t) + .6, ink=False, vol=0, lift=1)
        if p.diss > .4:                                                  # на земле остаётся светлая пыль
            w = min(1, (p.diss - .4) * 2)
            for i in range(9): a.E(u.smear, 30 + (i - 4) * 4.2 * w, 59 - (i * 5 % 3), 1.9, 1.3, ink=False, vol=0, lift=i % 2)
            for i in range(3): a.star(20 + i * 10, 55 - i % 2 * 4, u.smear, 1)


# ------------------------------------------------------------------ база бойца
class Fighter:
    tier = 0; size = 1.0; scale = 1; kind = 'swing'; dies = 'crumble'; roll = False; lob = False; long = 0; fat = 13; lie = 86; hover = 0; fade = 99; halo = None; offfree = False; bonemat = 'bone'; ground = False      # ground — эффект умения стоит на земле, даже когда боец в прыжке
    sh = SH; so = SO; arm = 'sleeve'; aw = 7; reach = 12; hand = (47, 42); wa = 8; off = (14, 43); far = ()
    wlen = 22; swidth = 9; smear = 'linen'; sleeve = 'bone'; cuff = None; glove = 'bone'
    sk = 'cast'; cast = dict(hand=(49, 30), wa=-4, off=(10, 36), lean=-2, bob=-1)
    bd = 8; pull = 16; alen = 30; muzzle = 4; rest_draw = 0; fore = 9        # лук
    folk = False; own = None; act = None; hit = HIT
    def hand_free(self, th): return (16, 33) if th < 150 else (15, 38)
    def wind(self, k): pass                                  # поправить замах
    def tweak(self, k): self.wind(k)                         # поправить кадры умения
    def legs(self, a, p): pass
    def back(self, a, p): pass
    def weapon(self, a, p): pass
    def fx(self, a, p): pass
    def aura(self, a, p): pass
    def arrow(self, a, y0, y1=None): pass
    def headfire(self, a, p, k=1): pass
    def offhand(self, a, p): self.openhand(a, p.fo - p.oa) if self.offfree else self.palm(a)
    def fist(self, a, p): self.palm(a)
    def openhand(self, a, ang):
        """пустая ладонь продолжает руку, пальцы свободно смотрят от локтя"""
        with a.at(0, 0, ang):
            g = self.glove; a.S(g, 2, 1.6, 4.4, .4, 4.6, -2, 3, -2.4, vol=0); a.S(g, -2.8, 3, -3.2, -1, -2.6, -4.6, 0, -5.6, 2.4, -4.6, 3, -1, 2.6, 3, vol=1); a.l(g, 1, 1, -.9, -5, -.9, -2.4); a.l(g, 1, 1, .9, -5, .9, -2.4)
            if g == self.sleeve and not self.cuff: a.E(g, 0, 3, 2.2, 2.6, ink=False, vol=0)
    def palm(self, a):
        a.S(self.glove, -3.5, -3, 0, -3.8, 3.5, -3, 4, 1, 2.5, 3.5, -2.5, 3.5, -4, 1, vol=2)


def launch(u, way, frame=None):
    """откуда вылетает снаряд, от точки ног"""
    if hasattr(u, 'start_'): return u.start_
    if u.own: return muzzle(u, way)
    from PIL import ImageChops
    p = attack(u, way)[HIT]; f = lambda q: (frame or globals()['frame'])(u, p, q).compose().convert('RGB'); b = ImageChops.difference(f(True), f(False)).getbbox(); return [round((b[0] + b[2]) // 2 - OX - 30), round((b[1] + b[3]) // 2 - OY - 60)]


def muzzle(u, way):
    """откуда вылетает снаряд у бойцов со своим замахом, от точки ног"""
    if hasattr(u, 'start_'): return u.start_
    p = attack(u, way)[u.hit]; x, y = d(p['th']); m = u.muzzle; return [round((p['hand'][0] + x * m - 30) * u.size + p['dx']), round((p['hand'][1] + y * m - 60 - u.long + p['bob']) * u.size + p['dy'])]
