"""Ловушки на поле. Рисуются отдельно от бойцов: стоит (открыта) -> щёлкнула -> держит цель.
python -B trapper/traps.py  ->  trapper/traps.png и traps.json: строка — ловушка, столбцы — кадры. Ноги цели в точке anchor"""
import math, sys, json
from pathlib import Path
_A = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(_A), str(_A / 'merchant'), str(_A / 'archer'), str(_A / 'skeleton'), str(_A / 'spirit'), str(_A / 'sorcerer')]
from kit import Art, d, ramp, M, INK, N, OX, OY
from units import ring, burst
import archers, skeletons                                                 # отсюда цвета листьев и костей
K = INK
M.update(iron=ramp('1c2030', '3a4256', '66718a', '9cabc0', 'e0e8f4'), rusty=ramp('32182a', '6a3428', '9c5a38', 'cc8a54', 'f0c08a'), rope=ramp('4a3230', '80583c', 'bc8c54', 'e4bc7c', 'fae4ae'), titan=ramp('241832', '4c2a58', '7c4a86', 'b884b8', 'ecccf0'))


def leaf(a, x, y, q, m='olive', s=1):
    with a.at(x, y, q, s): a.S(m, -5, 0, 0, -2.4, 5, 0, 0, 2.4, vol=1); a.l(m, 1, 1, -4, 0, 4, 0)


def jaws(a, x, y, mat, r, ry, h, shut, teeth=5, trim=None, w=3.6, back=True, front=True):
    """две зубастые дуги: лежат кольцом на земле, при щелчке встают и сходятся вокруг ног"""
    def arc(side):
        lift = shut * h; P = []; T = []
        for i in range(13):
            t = math.pi * i / 12; X = x - r * math.cos(t) * (1 - .12 * shut); g = math.sin(t); Y = y + side * ry * g * (1 - shut * .8) - lift * g * (1 if side > 0 else 1.12); P += [X, Y]
            if 0 < i < 12 and (i + 1) % 2 == 0 or teeth > 5 and 0 < i < 12: T.append((X, Y))
        for X, Y in T:                                          # зубья: у открытого торчат вверх, у закрытого друг другу навстречу
            z = (4.4 if teeth < 7 else 5.4) * (1 - .25 * shut); a.P(mat, X - 1.7, Y, X + 1.7, Y, X + (x - X) * .05, Y - z if shut < .5 or side > 0 else Y + z, vol=0, lift=1)
        a.L(mat, w, *P, vol=1); trim and a.l(trim, 3, 1.2, *P[4:-4])
    if back: arc(-1)
    if front: arc(1)


def bite(a, x, y, mat, r, h, shut, n=4, tooth=6, tmat=None, w=4, glow=None):
    """щёлкнул: две дуги поднялись с боков и зубами внутрь сжали ноги"""
    g = (1 - shut) * r * .9                                     # на среднем кадре челюсти ещё не сошлись
    for k in (-1, 1):
        P = [(x + k * 1, y + 3), (x + k * r * .7, y + 1), (x + k * r, y - h * .3), (x + k * (r * .82 + g * .6), y - h * .72), (x + k * (r * .34 + g), y - h * (1 - .2 * (1 - shut)))]
        for i in range(n):
            t = (i + .7) / n * 3 + .9; j = min(3, int(t)); q = t - j; X = P[j][0] + (P[j + 1][0] - P[j][0]) * q; Y = P[j][1] + (P[j + 1][1] - P[j][1]) * q
            a.P(tmat or 'silver', X + k, Y - 3, X + k, Y + 3, X - k * (tooth + w * .5), Y + (1 if i % 2 else -1), vol=1)
        a.L(mat, w, *[c for p in P for c in p], vol=2); glow and [a.l(glow, 3, 1.6, P[i][0] - 1, P[i][1] - 1.4, P[i][0] + 1, P[i][1] + 1.4) for i in (1, 2, 3)]


def stake(a, x, y, mat='wood', h=9): a.P(mat, x - 2, y - h, x + 2, y - h, x + 1.4, y + 2, x - 1.4, y + 2, vol=1); a.E(mat, x, y - h, 2.6, 1.4, vol=0, lift=1)


def links(a, x0, y0, x1, y1, mat='iron', n=5, r=2):
    for i in range(n): t = (i + .5) / n; a.E(mat, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + 2 * math.sin(math.pi * t), r if i % 2 else r * .7, r * .7 if i % 2 else r, vol=0, lift=i % 2)


def silok(a, x, y, shut=0):
    """верёвочная петля на колышке; сработала — затянулась на ногах, согнутая ветка дёрнула вверх"""
    stake(a, x + 25, y + 1); q = shut
    a.L('wood', 2.4, x + 25, y - 6, x + 24 - 2 * q, y - 14 - 9 * q, x + 15 + 6 * q, y - 18 - 13 * q, vol=1); a.L('rope', 1.6, x + 15 + 6 * q, y - 18 - 13 * q, x + 13, y - 6, x + 15 * (1 - q) + 9 * q, y - q * 5, vol=0)
    r = 17 - 6 * q; yy = y - 5 * q
    ring(a, x, yy, r, 5.4 - 1.4 * q, 'rope', 1, 3.6); ring(a, x, yy - .8, r, 5.4 - 1.4 * q, 'rope', 3, 1.8)
    if q > .5: ring(a, x, yy - 4, r - 1, 3.6, 'rope', 1, 3); ring(a, x, yy - 4.6, r - 1, 3.6, 'rope', 3, 1.6); a.E('rope', x + 9, yy - 1, 3, 2.6, vol=1)
    else: leaf(a, x - 15, y + 5, 20, 'green'); leaf(a, x + 6, y + 7, -14, 'olive')


def kapkan(a, x, y, shut=0):
    """охотничий капкан: ржавая сталь, тарелка с приманкой, цепь к колышку"""
    stake(a, x - 26, y + 2); links(a, x - 25, y, x - 17, y + 1, 'iron', 4, 1.7)
    shut < .5 and (a.E('rusty', x, y, 5, 2.4, vol=1), a.E('ruby', x, y - 1, 2.4, 1.6, vol=1), jaws(a, x, y, 'iron', 17, 6.4, 0, 0, 5), [a.E('rusty', x + k * 17, y, 2.8, 2.6, vol=1) for k in (-1, 1)])
    if shut: bite(a, x, y, 'iron', 14, 13, shut, 3, 7); a.E('rusty', x, y + 3, 4, 2.6, vol=1)


def rossyp(a, x, y, shut=0):
    """капкан браконьера: поменьше, вымазан зелёным и присыпан листьями"""
    if shut: bite(a, x, y + 1, 'green', 13, 11.5, shut, 3, 6.4, 'silver', 3.4)
    else: jaws(a, x, y + 1, 'green', 14, 5.4, 0, 0, 5, None, 3.2); [a.E('rusty', x + k * 14, y + 1, 2.4, 2.2, vol=1) for k in (-1, 1)]
    for i, (u, v, q) in enumerate(((-15, 4, 24), (-7, 7, -12), (5, 7.6, 16), (14, 4, -26), (-3, 1.4, 6), (8, 0, 40))):
        if shut > .5 and i > 3: continue
        leaf(a, x + u * (1 + .25 * shut), y + v, q + 60 * shut, ('olive', 'green', 'ginger')[i % 3], .92)


def zhelezny(a, x, y, shut=0):
    """железный капкан: толстые дуги, двойной ряд зубьев, две пружины и гиря на цепи"""
    a.E('iron', x - 27, y + 1, 5, 5, vol=2); a.tone('white', 4, x - 29, y - 1); links(a, x - 23, y + 1, x - 18, y + 1, 'iron', 3, 2.2)
    a.S('iron', x + 18, y - 3, x + 27, y - 4 - 3 * (1 - shut), x + 28, y + 1, x + 18, y + 4, vol=2)
    if shut: bite(a, x, y, 'steel', 18, 16, shut, 4, 8, 'silver', 5.4); a.S('gold', x - 6, y, x + 6, y, x + 5, y + 5, x - 5, y + 5, vol=2); return
    (a.S('rusty', x - 7, y, x, y - 3.4, x + 7, y, x, y + 3.4, vol=1), a.gem('ruby', x, y - .6, 2)); jaws(a, x, y, 'steel', 19, 7.4, 0, 0, 9, None, 5); [a.E('gold', x + k * 19, y, 3.4, 3.2, vol=1) for k in (-1, 1)]


def titanov(a, x, y, shut=0):
    """капкан на титана: огромная пасть с клыками из кости, руны горят, две цепи прибиты к земле"""
    for k in (-1, 1): links(a, x + k * 24, y + 1, x + k * 31, y + 4, 'iron', 3, 2.4); a.P('iron', x + k * 32 - 3, y - 6, x + k * 32 + 3, y - 6, x + k * 32, y + 8, vol=1); a.L('gold', 2, x + k * 32 - 3.6, y - 6, x + k * 32 + 3.6, y - 6, vol=0)
    if shut: bite(a, x, y, 'titan', 24, 23, shut, 4, 11, 'bone', 7, 'glow'); a.E('gold', x, y + 2, 7, 5, vol=2); a.gem('ruby', x, y + 2, 2.4); return
    if shut < .5: a.E('titan', x, y, 12, 4.6, vol=1); ring(a, x, y, 8, 3, 'glow', 3, 1.4); a.gem('ruby', x, y - .6, 2.4)
    r, ry, h = 24, 9, 28
    for side in (-1, 1):
        P = []; Q = []
        for i in range(13):
            t = math.pi * i / 12; g = math.sin(t); X = x - r * math.cos(t) * (1 - .1 * shut); Y = y + side * ry * g * (1 - .8 * shut) - shut * h * g * (1 if side > 0 else 1.1); P += [X, Y]
            if i in (2, 4, 6, 8, 10): Q.append((X, Y, 11 if i == 6 else 8.4))
        for X, Y, z in Q: s = -1 if shut < .5 or side > 0 else 1; a.S('bone', X - 2.6, Y, X + 2.6, Y, X + (x - X) * .16 + .6, Y + s * z, X + (x - X) * .16 - .6, Y + s * z, vol=2)
        a.L('titan', 6, *P, vol=2); [a.l('glow', 3, 1.6, P[2 * i], P[2 * i + 1] - 1, P[2 * i] + 1.6, P[2 * i + 1] + 1) for i in (3, 6, 9)]
    for k in (-1, 1): a.E('gold', x + k * 24 * (1 - .1 * shut), y, 4.6, 4.4, vol=2); a.tone(K, 0, x + k * 24 * (1 - .1 * shut), y)


def netmesh(a, x, y, w, h, top, sag=0, mat='rope', tw=.55):
    """сеть, накинутая на цель: сужается кверху, по краю грузики"""
    def pt(u, v): r = w * (tw + (1 - tw) * v); return x + u * r, y - h * (1 - v) + top * u * u + 3.6 * v * (1 - u * u) + sag * v
    for i in range(-3, 4): a.l(mat, 1, 2.6, *[c for j in range(9) for c in pt(i / 3, j / 8)])
    for j in range(5): a.l(mat, 1, 2.6, *[c for i in range(-6, 7) for c in pt(i / 6, j / 4)])
    for i in range(-3, 4): a.l(mat, 3, 1.3, *[c for j in range(9) for c in pt(i / 3, j / 8)])
    for j in range(5): a.l(mat, 3, 1.3, *[c for i in range(-6, 7) for c in pt(i / 6, j / 4)])
    for i in range(-3, 4): X, Y = pt(i / 3, 1); a.E('iron', X, Y + 1, 2.5, 2.5, vol=1)


def set_(a, x, y, shut=0):
    """сеть Сеточника: упала на клетку, на пойманном сидит колпаком"""
    if shut < .3: netmesh(a, x, y + 5, 25, 11, 0, 0, tw=.72)
    else: netmesh(a, x, y + 2, 25, 52 * min(1, shut), 11, tw=.8)


def snap(a, x, y, f, big=1):
    """щелчок: вспышка и земля в стороны"""
    if f > 3: return
    burst(a, x, y - 8, (13 + f * 6) * big, 'glow', 9, f * 11, max(1, 3 - f)); [a.E('dfur', x + k * (14 + f * 6) * big, y - 2 - (f * 5 - f * f * 2), 3.4 - f * .6, 2.8 - f * .5, vol=1, ink=False, lift=1) for k in (-1, 1)]


KINDS = dict(silok=silok, kapkan=kapkan, rossyp=rossyp, zhelezny=zhelezny, titan=titanov, set=set_)
FRAMES = (0, .45, 1, 1, 1)                                     # стоит, щёлкает, держит (последний кадр остаётся, пока цель поймана)
W, H, AX, AY = 96, 88, 48, 72


def picture(kind, f):
    a = Art(); a.layers.clear(); a.order.clear(); a.use('body'); s = FRAMES[f]; KINDS[kind](a, 31, 60, s)
    if 0 < f < 4 and kind != 'set': a.use('fx'); snap(a, 31, 60, f - 1, 1.4 if kind == 'titan' else 1.15 if kind == 'zhelezny' else 1)
    im = a.compose(); return im.crop((OX + 31 - AX, OY + 60 - AY, OX + 31 - AX + W, OY + 60 - AY + H))


if __name__ == '__main__':
    from PIL import Image
    HERE = Path(__file__).resolve().parent; S = Image.new('RGBA', (W * len(FRAMES), H * len(KINDS)))
    for r, k in enumerate(KINDS): [S.paste(picture(k, f), (f * W, r * H)) for f in range(len(FRAMES))]
    S.save(HERE / 'traps.png', optimize=True); (HERE / 'traps.json').write_text(json.dumps(dict(w=W, h=H, anchor=[AX, AY], rows=list(KINDS), frames=len(FRAMES), fps=14)), encoding='utf8'); print('ловушки:', ', '.join(KINDS))
