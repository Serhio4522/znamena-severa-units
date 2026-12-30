"""Второй обычный удар тем, у кого своего ещё не было. Файл читается последним: у кого строка kick уже есть, того он не трогает.
Маги бьют посохом иначе, ближние — наотмашь, метатели — в прыжке или с колена, звонари — двойным ударом, звери — лапами или рогами. Луки вместо этого натягивают тетиву до упора (страница и игра сами)."""
import engine, giants, beasts, spirits, trappers, skeletons, looks, folk, anyone, arms
from beasts import P0, mixp
from crits_two import backhand, butt, shove, ram, fist
from crits_col import palm, spin, sweep, P
MOVES = {}; FX = {}; KICKS = {}
anyone.dress(spirits, legs=False)


def again(u, idx, fix):
    """тот же бросок, но другим движением: кадры обычного удара idx, поправка fix(i, кадр) -> чем отличается"""
    ks = engine._poses(u, 'attack_side'); out = []
    for i, j in enumerate(idx): k = dict(ks[min(j, len(ks) - 1)]); k.update({n: (k.get(n) or 0) + v for n, v in fix(i, k).items()}); k.update(f=j, t=i / 9); out.append(k)
    return out
def leap(u):
    """бросок в прыжке: присел, взлетел и бросил с верхней точки"""
    h = getattr(u, 'hit', engine.HIT); n = len(engine._poses(u, 'attack_side')); Y = {h - 3: (0, 3), h - 2: (0, 6), h - 1: (-9, -1), h: (-15, -2), h + 1: (-12, -1), h + 2: (0, 4)}
    return again(u, range(n), lambda i, k: dict(dy=Y.get(i, (0, 0))[0], bob=Y.get(i, (0, 0))[1], lean=(-3 if i < h else 4) * (i in Y), dx=3 * (i >= h) * (i in Y)))
def low(u):
    """с колена: широкий шаг, корпус вниз, бросок над самой землёй"""
    h = getattr(u, 'hit', engine.HIT); n = len(engine._poses(u, 'attack_side')); Z = lambda i: max(0, 1 - max(0, h - 1 - i, i - h - 1) / 3)
    return again(u, range(n), lambda i, k: dict(bob=8 * Z(i), stride=1.1 * Z(i), lean=5 * Z(i), dx=4 * Z(i)))
def twice(u):
    """двойной удар: первый пробный, второй в полную силу"""
    h = getattr(u, 'hit', engine.HIT); return again(u, [0, 2, h, h - 1, h - 2, h - 1, h, h + 1, h + 2, 7], lambda i, k: dict(lean=0 if i < 4 else 5 if i in (6, 7) else -4 if i in (4, 5) else 0, bob=2 * (i in (4, 5)), dx=4 * (i in (6, 7))))
twice.at = 6
def paws(u):
    """зверь: встал на дыбы и обрушил обе передние лапы"""
    r = u.reach; a = P0(dx=-3, lo=3, tilt=-3, ha=6, tail=-8, st=(.3, .3, -.2, -.2)); b = P0(dx=-5, lo=1, tilt=-17, ha=8, jaw=.4, tail=-16, st=(.3, .3, .4, .5), up=(0, 0, 1.4, 1.8), wing=.7)
    c = P0(dx=3 * r, dy=-4, tilt=-24, ha=16, jaw=.8, tail=4, st=(-.3, -.3, .9, 1.2), up=(0, 0, 2, 2.6), wing=1); e = P0(dx=9 * r, dy=0, tilt=9, ha=-4, jaw=.5, tail=16, st=(-1, -1, 1.3, 1.6), up=(.1, .1, .3, .5), bite=0, mouth=1, wing=-.4)
    return beastly([mixp(P0(), a, .7), a, b, c, e, dict(e, tilt=11, lo=2), mixp(e, P0(), .6), P0()])
def claw(u):
    """волк: привстал, занёс ближнюю лапу и полоснул когтями"""
    r = u.reach; a = P0(dx=-3, lo=2, tilt=-4, ha=4, tail=-8, st=(.3, .3, -.2, -.3), up=(0, 0, 0, .6)); b = P0(dx=-5, lo=1, tilt=-15, ha=8, jaw=.3, tail=-16, st=(.3, .3, .1, -.6), up=(0, 0, .3, 3), wing=.6, charge=1)
    c = P0(dx=3 * r, dy=-2, tilt=-12, ha=4, jaw=.6, tail=6, st=(-.4, -.4, .5, 1.2), up=(0, 0, .5, 4), wing=.8); e = P0(dx=8 * r, tilt=-3, ha=2, jaw=.4, tail=16, st=(-.7, -.7, .4, 3), up=(0, 0, .2, 2), mouth=1, wing=-.3)
    ks = beastly([mixp(P0(), a, .7), a, b, c, e, dict(e, up=(0, 0, 0, 1.2), st=(-.6, -.6, .4, 2.6), tilt=1), mixp(e, P0(), .6), P0()]); ks[4].update(bite=1, claw=1)
    return ks
def jawbite(u):
    """медведь: вместо лапы бросок и укус"""
    ks = beasts.Beast.strike(u, 'side', False); ks[4]['fang'] = 1; return ks
def charge(u):
    """кабан: пригнул голову и боднул с разбега всем весом"""
    r = u.reach; a = P0(dx=-4, lo=2, tilt=2, ha=10, hy=1, tail=-6, st=(.4, .4, -.3, -.3)); b = P0(dx=-8, lo=3.4, tilt=4, ha=14, hy=2, tail=-12, st=(.7, .7, -.5, -.5), charge=1)
    c = P0(dx=4 * r, dy=-4, tilt=3, ha=12, hx=2, tail=10, st=(-1, -1, 1, 1), up=(.3, .3, 1, 1)); e = P0(dx=12 * r, tilt=4, ha=8, hx=4, jaw=.2, tail=18, st=(-1.2, -1.2, .7, .7), mouth=1)
    ks = beastly([mixp(P0(), a, .7), a, b, c, e, dict(e, dx=10 * r, lo=1), mixp(e, P0(), .6), P0()]); ks[4]['bite'] = 1; return ks
def toss(u):
    """зверь: опустил голову к земле и поддел снизу вверх"""
    r = u.reach; a = P0(dx=-3, lo=2, tilt=4, ha=16, hy=2, tail=-6, st=(.3, .3, -.2, -.2)); b = P0(dx=-6, lo=4, tilt=9, ha=26, hy=4, tail=-12, st=(.6, .6, -.4, -.4), charge=1)
    c = P0(dx=5 * r, lo=3, tilt=8, ha=22, hy=3, hx=2, tail=8, st=(-.7, -.7, .6, .6)); e = P0(dx=10 * r, dy=-2, tilt=-13, ha=-26, hx=3, hy=-2, jaw=.3, tail=18, st=(-1, -1, .5, .7), up=(0, 0, .7, .9), mouth=1)
    return beastly([mixp(P0(), a, .7), a, b, c, e, dict(e, tilt=-10, ha=-20), mixp(e, P0(), .6), P0()])
def swipe(u):
    """дух: рука взлетела над головой и рвёт когтями сверху вниз"""
    m = u.smear; b = dict(off=(u.off[0], u.off[1] - 2))
    return P(u, dict(b, hand=(49, 30), lean=-3, bob=-1), dict(b, hand=(43, 18), lean=-8, dx=-3, away=True), dict(b, hand=(38, 13), lean=-12, dx=-5, away=True, mouth=1), dict(b, hand=(56, 20), lean=4, dx=5, mouth=1), dict(b, hand=(60, 42), lean=14, dx=11, bob=2, mouth=1, arcs=[(m, 40, 34, r, 20, 112, 5) for r in (24, 30, 36)]), dict(b, hand=(56, 48), lean=13, dx=10, bob=2), dict(b, hand=(52, 40), lean=4, dx=4), {})
def beastly(ks):
    for i, k in enumerate(ks): k.update(pose='attack', f=i, t=i / 7, th=90, bite=0)
    return ks


LOW = 'pa_prashchnik pa_kamnemyot pa_kamneboy pa_gradoboy pa_master_grada pa_podzhigatel pa_pastukh pa_psar pa_povelitel_stai pa_khozyain_chudovishch pa_konnyy_zagonshchik pa_boevoy_metatel pa_kryuchnik pa_sryvatel poltergeyst lov_zverolov lov_setochnik lov_zhelezny lov_titanov'.split()
MAGE = (palm, spin, sweep)
def hurl(u):
    """Громовержец: отвёл руку и швырнул саму шаровую молнию"""
    return again(u, range(len(engine._poses(u, 'attack_side'))), lambda i, k: dict(throw=1, lean=(0, -4, -7, -5, 7, 6, 3, 0, 0, 0)[i], dx=(0, -2, -3, 0, 6, 6, 3, 0, 0, 0)[i], bob=(0, 1, 2, 0, 1, 1, 0, 0, 0, 0)[i]))
def pick(U, n):
    u = U(); k = u.kind; how = getattr(getattr(u, 'wpn', None), 'how', '')
    if k in ('bow', 'xbow') or U.id in ('katapulta',): return
    if k == 'bite':
        if isinstance(u, beasts.Dragon): return                  # дракон вблизи только кусает
        if isinstance(u, beasts.Gidra): return lambda q: q.second()
        return charge if isinstance(u, beasts.Boar) else jawbite if isinstance(u, beasts.Bear) else paws if isinstance(u, beasts.Elk) else claw
    if U.id == 'ogonyok': return ram
    if k == 'magic': return MAGE[n % 3]
    if k == 'beat': return twice
    if k == 'throw': return low if U.id in LOW else leap
    if k == 'punch': return swipe
    return backhand if how in ('cut', 'smash') and not getattr(u, 'two', 0) else arms.backhand if getattr(u, 'two', 0) else backhand
n = 0
for m in (giants, beasts, spirits, trappers, skeletons, looks, folk):
    for U in m.ALL:
        if m is giants:
            if U.kind == 'throw': KICKS[U.id] = (leap if U.roll else low, engine.HIT)      # катящий камень прыгает с ним, метатель бросает с колена
            continue
        if U.tier > 2 and U.kind in ('swing', 'thrust') and getattr(engine.KICKS.get(U.id, (0,))[0], '__name__', '') in ('boot', 'shove'): KICKS[U.id] = (arms.backhand if getattr(U, 'two', 0) or m is not folk and U.id == 'rytsar_smerti' else backhand, 4); continue      # с третьего тира бьют оружием: пинок и толчок щитом до врага не доставали
        if U.id.startswith('hero_mag'):                         # у героев-магов один понятный удар; второй только у Громовержца
            engine.KICKS.pop(U.id, 0)
            if U.id == 'hero_mag_kamen': KICKS[U.id] = (hurl, engine.HIT)
            continue
        if U.id in engine.KICKS: continue
        f = pick(U, n); n += 1
        if f: KICKS[U.id] = (f, getattr(f, 'at', getattr(U, 'hit', engine.HIT) if f in (low, leap) else engine.HIT))
