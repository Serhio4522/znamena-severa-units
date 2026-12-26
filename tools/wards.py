"""Обереги боя: щиты Бастиона, пыль, цепи и кандалы, печать молчания. art/wards.png и data/wards.json, рисует scripts/magic.gd (piece).
Посмотреть: python -B wards.py out.png. Собрать: python -B wards.py, потом bash tools/import.sh."""
import sys, json, math
from pathlib import Path
import numpy as np
from PIL import Image
ROOT = Path(__file__).resolve().parent.parent
h = lambda s: (*(int(s[i:i + 2], 16) for i in (0, 2, 4)), 255)
INK = h('120e1c'); STEEL = [h(c) for c in ('2a3346', '43506a', '64748e', '8c9db4', 'b9c8d8', 'e6eff6')]
RIM = [h(c) for c in ('33231c', '5a3f2a', '8a653a', 'c0934c', 'ecc878')]; BLUE = [h(c) for c in ('14234a', '1f3a78', '3560ac', '5c8cd4')]
GOLD = [h(c) for c in ('7a4a1c', 'c48a2c', 'f2c14a', 'fff0a8')]; VIO = [h(c) for c in ('2a1048', '5a2a94', '9454dc', 'c892ff', 'f2e2ff')]
DUST = [h(c) for c in ('3a2c26', '5e4a3c', '8a7058', 'b59a7a', 'd8c4a2')]
new = lambda w, H: np.zeros((H, w, 4), np.uint8)
def rnd(*k): v = math.sin(sum((i + 1) * 12.9898 * q for i, q in enumerate(k)) + 4.1) * 43758.5453; return v - math.floor(v)
def rim(a, c=INK):
    """тёмная кромка вокруг"""
    m = a[..., 3] > 0; q = np.zeros_like(m); q[1:] |= m[:-1]; q[:-1] |= m[1:]; q[:, 1:] |= m[:, :-1]; q[:, :-1] |= m[:, 1:]; a[q & ~m] = c; return a


def inside(x, y, W, H):
    """контур башенного щита: верх с пологим горбом, прямые бока, низ сходится углом"""
    c = (W - 1) / 2; d = abs(x - c) / (c + .01); top = 2.4 * d * d; low = H - 1 - 7.5 * d ** 1.7; return top <= y <= low


def shield(shine=-9, melt=0.):
    """стальной щит 30 на 42: выпуклая сталь, кованый обод с заклёпками, синее поле с золотой башней"""
    W, H = 28, 40; a = new(W + 2, H + 2)
    for y in range(H):
        for x in range(W):
            if not inside(x, y, W, H): continue
            edge = not all(inside(x + i, y + j, W, H) for i, j in ((3, 0), (-3, 0), (0, 3), (0, -3))); outer = not all(inside(x + i, y + j, W, H) for i, j in ((1, 0), (-1, 0), (0, 1), (0, -1)))
            u = x / (W - 1); lit = 1 - abs(u - .34) * 1.65 - y / H * .22  # свет слева сверху, щит выгнут
            if edge:
                a[y + 1, x + 1] = RIM[int(np.clip(1 + lit * 3 - outer, 0, 4))]
            else:
                v = lit * 4.6 + .7 + (.5 if (x * 7 + y * 3) % 11 == 0 else 0) - (.6 if (x * 5 + y * 13) % 17 == 0 else 0); a[y + 1, x + 1] = STEEL[int(np.clip(v, 0, 4))]
    def px(x, y, c): a[y + 1, x + 1] = c
    inner = lambda x, y: all(inside(x + i, y + j, W, H) for i, j in ((4, 0), (-4, 0), (0, 4), (0, -4)))
    for y in range(H):  # обод отбрасывает тень на сталь
        for x in range(W):
            if inside(x, y, W, H) and not inner(x, y) and all(inside(x + i, y + j, W, H) for i, j in ((3, 0), (-3, 0), (0, 3), (0, -3))) and (x < W / 2 or y < 8): px(x, y, STEEL[0])
    # поле герба
    fld = ["..bbbbbbbbbb..", ".bbbbbbbbbbbb."] + ["bbbbbbbbbbbbbb"] * 11 + [".bbbbbbbbbbbb.", "..bbbbbbbbbb..", "...bbbbbbbb...", "....bbbbbb....", ".....bbbb.....", "......bb......"]
    for j, r in enumerate(fld):
        for i, c in enumerate(r):
            if c == 'b':
                brd = j == 0 or i == 0 or i == len(r) - 1 or r[i - 1] == '.' or r[i + 1] == '.' or j == len(fld) - 1 or fld[j + 1][i] == '.' or fld[j - 1][i] == '.'
                px(7 + i, 8 + j, GOLD[1 if i > 7 or j > 12 else 2] if brd else BLUE[2 if i < 6 and j < 9 else 1])
    tower = ["g.gg.g", "gggggg", ".gggg.", ".gkkg.", ".gggg.", ".gggg.", ".gkkg.", "ggkkgg", "ggkkgg"]
    for j, r in enumerate(tower):
        for i, c in enumerate(r):
            if c == 'g': px(11 + i, 11 + j, GOLD[3 if i < 2 else 2 if i < 4 else 1])
            if c == 'k': px(11 + i, 11 + j, BLUE[0])
    for y in (30, 31): # поперечная полоса внизу
        for x in range(5, 23):
            if inner(x, y): px(x, y, STEEL[4 if y == 30 and x < 15 else 1 if y == 31 else 3])
    for x, y in ((2, 5), (25, 5), (1, 14), (26, 14), (1, 23), (26, 23), (4, 31), (23, 31), (8, 2), (19, 2), (13, 36)):  # заклёпки
        px(x, y, RIM[4]); px(x + 1 if x < 26 else x - 1, y, RIM[0]); px(x, y + 1, RIM[0])
    if shine > -9:  # блик пробегает наискось
        for y in range(H):
            for x in range(W):
                if inside(x, y, W, H) and 0 <= x + y * .5 - shine < 5: q = a[y + 1, x + 1].astype(int); a[y + 1, x + 1] = (*np.clip(q[:3] + (70 if x + y * .5 - shine < 3 else 34), 0, 255), 255)
    rim(a)
    if melt:  # гаснет: рассыпается крупными точками снизу вверх
        for y in range(H + 2):
            for x in range(W + 2):
                if rnd(x // 2, y // 2, 3) < melt * 1.5 - (1 - y / H) * .5: a[y, x] = 0
                elif a[y, x, 3] and melt > .3: a[y, x, :3] = (a[y, x, :3] * .55 + np.array(STEEL[5][:3]) * .45).astype(np.uint8)
    return a


def dust(f, N=7, w=48, H=22):
    """пыль и комья, когда щит выходит из земли: клубы расходятся в стороны"""
    a = new(w, H); p = f / (N - 1); lv = np.zeros((H, w))
    for i in range(12):
        s = -1 if i % 2 else 1; x = w / 2 + s * (4 + (i // 2) * 2.2 + 12 * p ** .7 * (.5 + rnd(i))); y = H - 5 - 9 * p * rnd(i, 2) ; r = (3.2 + 3.4 * rnd(i, 4)) * (1 - p) ** .6 * min(1, .5 + p * 4)
        for yy in range(H):
            for xx in range(w):
                d = 1 - math.hypot(xx + .5 - x, (yy + .5 - y) * 1.25) / max(.4, r)
                if d > 0: lv[yy, xx] = max(lv[yy, xx], .3 + d + (y - yy) * .05)
    for yy in range(H):
        for xx in range(w):
            if lv[yy, xx] > 0: a[yy, xx] = DUST[int(np.clip(lv[yy, xx] * 4 - p * 1.2, 0, 4))]
    for i in range(7):
        x = int(w / 2 + (rnd(i, 9) - .5) * 22 + (rnd(i, 9) - .5) * 26 * p); y = int(H - 5 - 34 * p * (.4 + .6 * rnd(i, 7)) + 38 * p * p)
        if 0 <= y < H - 1 and 0 <= x < w - 1 and p < .9: a[y:y + 2, x:x + 2] = DUST[1]; a[y, x] = DUST[3]
    return rim(a) if p < .7 else a


def puff(f, N=6, w=26, H=24):
    """клуб пыли из-под копыт: растёт, рвётся, тает"""
    a = new(w, H); p = f / (N - 1); lv = np.zeros((H, w))
    for i in range(7):
        t = i / 7 * math.tau; q = 5.5 * p + 1.5; x = w / 2 + math.cos(t) * q * 1.1; y = H - 8 - 5 * p + math.sin(t) * q * .7; r = (4.4 + 2.2 * rnd(i, 5)) * (min(1, .55 + p * 2) if p < .5 else (1 - p) * 1.9)
        for yy in range(H):
            for xx in range(w):
                d = 1 - math.hypot(xx + .5 - x, yy + .5 - y) / max(.3, r)
                if d > 0: lv[yy, xx] = max(lv[yy, xx], d + .35 + (y - yy) * .06 - (xx - w / 2) * .015)
    for yy in range(H):
        for xx in range(w):
            if lv[yy, xx] > 0: a[yy, xx] = DUST[int(np.clip(lv[yy, xx] * 3.6 - p, 0, 4))]
    return rim(a) if p < .8 else a


def link(kind):
    """звено цепи: лежит плашмя или стоит ребром"""
    g = [".hhhhh.", "hmmmmmd", "hm...md", "hm...md", "mmmmmmd", ".ddddd."] if kind == 0 else [".......", ".hhhhh.", "hhmmmmd", "mmmmddd", ".ddddd.", "......."]
    a = new(9, 8); C = dict(h=STEEL[5], m=STEEL[3], d=STEEL[1])
    for j, r in enumerate(g):
        for i, c in enumerate(r):
            if c in C: a[j + 1, i + 1] = C[c]
    return rim(a)


def cuff(side):
    """кандал на щиколотках: половина обруча позади ног (0) и половина с замком спереди (1)"""
    a = new(44, 20)
    for i in range(400):
        t = i / 400 * math.tau; s = math.sin(t)
        if (s < 0) == (side == 0):
            x = int(round(21.5 + math.cos(t) * 17)); y = int(round(9 + s * 5))
            for j in range(4): a[min(19, y + j), x] = STEEL[(5, 4, 3, 1)[j] if side else (3, 2, 1, 0)[j]] if math.cos(t) < .5 else STEEL[(4, 3, 2, 0)[j] if side else (2, 1, 1, 0)[j]]
    if side:
        for y in range(9, 19):
            for x in range(17, 27): a[y, x] = STEEL[4 if y == 9 or x == 17 else 1 if y == 18 or x == 26 else 3]
        a[12:15, 21:23] = INK; a[15:17, 21] = INK; a[15:17, 22] = INK
        for x in (8, 35): a[12:14, x:x + 2] = RIM[4]; a[14, x:x + 2] = RIM[1]
    return rim(a)


RUNES = [["101", "111", "101"], ["110", "011", "110"], ["010", "111", "010"], ["111", "100", "111"], ["011", "110", "011"], ["101", "010", "111"], ["111", "010", "111"], ["100", "111", "001"]]
def seal(f, lock=False, N=6):
    """печать: два рубленых кольца, между ними руны, медленно крутится; lock — закрыта и перечёркнута цепью накрест"""
    W = 52; a = new(W, W); c = (W - 1) / 2
    for y in range(W):
        for x in range(W):
            d = math.hypot(x - c, y - c)
            if 22 <= d < 24.6: a[y, x] = VIO[3 if x + y < W else 2]
            elif 13 <= d < 15: a[y, x] = VIO[2]
            elif 15 <= d < 22: a[y, x] = VIO[0]
            elif d < 13 and lock: a[y, x] = VIO[0]
    for i, r in enumerate(RUNES):
        t = (i + f / N) / 8 * math.tau; x0 = int(round(c + math.cos(t) * 18.5 - 2.5)); y0 = int(round(c + math.sin(t) * 18.5 - 2.5))
        for j, q in enumerate(r):
            for k, b in enumerate(q):
                if b == '1': a[y0 + j * 2:y0 + j * 2 + 2, x0 + k * 2:x0 + k * 2 + 2] = VIO[4]
    if lock:
        for i in range(-9, 10):
            for s in (1, -1):
                x, y = int(round(c + i)), int(round(c + i * s)); a[y - 1:y + 3, x - 1:x + 3] = VIO[1]
        for i in range(-9, 10):
            for s in (1, -1): x, y = int(round(c + i)), int(round(c + i * s)); a[y:y + 2, x:x + 2] = VIO[4 if i % 3 else 3]
        a[21:31, 21:31] = GOLD[1]; a[21, 21:31] = GOLD[3]; a[21:31, 21] = GOLD[3]; a[30, 21:31] = GOLD[0]; a[21:31, 30] = GOLD[0]; a[24:27, 25:27] = INK; a[27:29, 25:27] = INK
        for x in (20, 31): a[21:31, x] = INK
        for y in (20, 31): a[y, 21:31] = INK
    a = rim(a); m = np.hypot(*np.mgrid[-c:c + 1, -c:c + 1]) < 12.5
    if not lock: a[m] = 0  # лицо видно сквозь печать
    return a


def arrow():
    """золотая стрелка вверх: набат зовёт быстрее"""
    a = new(26, 16)
    for i in range(12):
        for j in range(5): a[2 + i // 1 * 9 // 11 + j, 12 - i] = GOLD[3 if j == 0 else 2 if j < 3 else 1]; a[2 + i * 9 // 11 + j, 13 + i] = GOLD[2 if j < 2 else 1]
    return rim(a)


SETS = dict(shield=([shield()] + [shield(s) for s in (-4, 3, 10, 17, 24, 31, 38)] + [shield(melt=m) for m in (.2, .4, .6, .8)], (15, 40)), dust=([dust(f) for f in range(7)], (24, 18)), puff=([puff(f) for f in range(6)], (13, 20)),
            link=([link(0), link(1)], (4, 4)), cuff=([cuff(0), cuff(1)], (22, 12)), seal=([seal(f) for f in range(6)] + [seal(0, True)], (26, 26)), arrow=([arrow()], (13, 4)))
def build():
    W = 512; x = y = low = 0; put = []; js = {}
    for n, (l, at) in SETS.items():
        H, w = l[0].shape[:2]; js[n] = dict(w=w, h=H, x=at[0], y=at[1], at=[])
        for a in l:
            if x + w > W: x = 0; y += low + 1; low = 0
            put.append((a, x, y)); js[n]['at'].append([x, y]); x += w + 1; low = max(low, H)
    S = Image.new('RGBA', (W, y + low + 1))
    for a, X, Y in put: S.paste(Image.fromarray(a), (X, Y))
    return S, js
if __name__ == '__main__':
    S, js = build()
    if len(sys.argv) > 1: B = Image.new('RGBA', S.size, (86, 92, 74, 255)); B.alpha_composite(S); B.resize((S.width * 3, S.height * 3), 0).convert('RGB').save(sys.argv[1])
    else: S.save(ROOT / 'art' / 'wards.png'); (ROOT / 'data' / 'wards.json').write_text(json.dumps(js, separators=(',', ':')), encoding='utf-8'); print(S.size)
