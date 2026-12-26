"""Горящий знак Инквизитора: над целью загорается раскалённый знак суда и остаётся наверху; под ногами цели проступает такой же круг, и огонь поднимается снизу вверх, через цель к знаку (удар на 7-м кадре). Знак гаснет последним.
15 кадров для fx.png (собирает tools/flame.py в игре, как ангела). Посмотреть: python -B brand.py out.png. Точка опоры — ноги цели."""
import sys, math
from pathlib import Path
ART = Path(__file__).resolve().parent
sys.path[:0] = [str(ART), str(ART / 'merchant'), str(ART / 'archer')]
import numpy as np
from kit import Art, N
W, H = 96, 176                                               # размер кадра, опора внизу посередине
CX, GY = W // 2, H - 14                                      # ноги цели
HEX = lambda s: tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
FIRE = [HEX(c) for c in ('3a0e1a', '8a2020', 'd8481f', 'f98a2a', 'ffc94e', 'fff4c4')]      # те же ступени жара, что у огня в бою
HOT = [HEX(c) for c in ('2a0c18', '5e1420', 'a8281e', 'ee6a22', 'ffc24a', 'fff6d0')]       # как остывает и раскаляется железо
SMOKE = [HEX(c) for c in ('241c26', '3c323e', '5a4c58')]
rnd = lambda *k: (lambda v: v - math.floor(v))(math.sin(sum((i + 1) * 12.9898 * q for i, q in enumerate(k)) + 4.1) * 43758.5453)
YY, XX = np.mgrid[0:H, 0:W] + .5


def grow(m): g = m.copy(); g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]; return g


def seal(out, cy, s, hot, part=1., flat=1.):
    """знак суда: кольцо с зубцами и расширенный крест одним куском. s — размер, hot 1..5 — раскал, part — какая доля кольца уже прочерчена, flat — сплющен ударом"""
    o = max(0, int(cy) - 80); a = Art(); a.mat = (s, 0, 0, s * flat, CX, cy - o); m = np.zeros((N, N), bool)      # холст бойцов ниже кадра: знак рисуем повыше и опускаем на o
    p = [(13 * math.sin(i / 40 * math.tau), -13 * math.cos(i / 40 * math.tau)) for i in range(int(40 * part) + 1)]
    m |= a._line(2.6, p)
    if part >= 1:
        for i in range(8): x, y = math.sin(i * math.tau / 8), -math.cos(i * math.tau / 8); r = 19.5 if i % 2 == 0 else 17; m |= a._poly([(x * 13.6 - y * 2.8, y * 13.6 + x * 2.8), (x * r, y * r), (x * 13.6 + y * 2.8, y * 13.6 - x * 2.8)])
    if part > .5:
        for x, y in ((0, -1), (0, 1), (1, 0), (-1, 0)): m |= a._poly([(-y * 1.5, x * 1.5), (x * 9.4 - y * 4, y * 9.4 + x * 4), (x * 9.4 + y * 4, y * 9.4 - x * 4), (y * 1.5, -x * 1.5)])
        m |= a._line(3.4, [(0, 0), (.1, 0)])
    m = np.vstack([np.zeros((o, W), bool), m[:, :W], np.zeros((H, W), bool)])[:H]; e = grow(m) & ~m; out[e] = HOT[0] + (255,); core = m & ~grow(~m)
    out[m] = HOT[max(1, hot - 1)] + (255,); out[core] = HOT[hot] + (255,); up = m & ~np.roll(m, 1, 0); out[up] = HOT[min(5, hot + 0)] + (255,)


def pillar(out, f, w, top, heat):
    """столб огня из земли: кверху он сужается и рвётся на острые языки, сгустки жара бегут вверх и тают, не дойдя до top. Плоского края нет нигде"""
    h = GY - top; t = f * .23; v = (GY - YY) / h; vv = np.clip(v, 0, 1); sway = (1.5 + 4 * vv) * np.sin(YY * .085 + f * 1.9) * vv; F = np.full((H, W), -1.)
    wide = w * (1.02 - .42 * vv) * np.clip(1 - vv, 0, 1) ** .42 * (1 + .13 * np.sin(YY * .23 + f * 2.1)) + .01; F = np.where((v < 1) & (YY < GY + 3), 1 - np.abs(XX - CX - sway) / wide, F)      # тело столба сходит на нет в острие
    for i in range(18):                                        # языки: капли жара с длинным острым верхом
        q = (t + i / 18 + rnd(i, 2) * .05) % 1; r = w * .74 * (1 - q) ** .7 * (.7 + .45 * rnd(i, 3)) + .6; y = GY - 3 - h * .86 * q; x = CX + (rnd(i, 5) - .5) * w * 1.75 * (1 - .55 * q) + (1.5 + 4 * q) * math.sin(y * .085 + f * 1.9) * q
        up = np.clip((y - YY) / r, 0, 9); F = np.maximum(F, 1 - np.sqrt(((XX - x) / r * (1 + up * .55)) ** 2 + (np.where(YY < y, (YY - y) / 2.9, (YY - y) * 1.1) / r) ** 2) - .1 * q)
    Q = F + heat + .13 * np.sin(YY * .19 + f * 2.4 + 1.6 * np.sin(XX * .31)) + .10 * np.sin(XX * .75 + YY * .11 - f) + .16 * np.clip((YY - GY + 46) / 46, 0, 1) - .22 * vv      # у земли горячее, кверху остывает
    lv = np.zeros((H, W), int)
    for i, z in enumerate((-9, .24, .44, .72)): lv[(F > .02) & (Q > z)] = i + 2
    lv[F <= 0] = 0; lv[YY > GY + 1.6 - ((XX - CX) / 16) ** 2 * 3] = 0; m = lv > 0; n = sum(np.roll(m, k, (0, 1)) for k in ((1, 0), (-1, 0), (0, 1), (0, -1))); lv[m & (n < 2)] = 0; m = lv > 0; lv[grow(m) & ~m] = 1
    for i, c in enumerate(FIRE[:6]): out[lv == i + 1] = c + (238 if i else 200,)


def spark(out, x, y, c, z=2):
    x, y = int(round(x)), int(round(y))
    if 0 <= x < W - z and 0 <= y < H - z: out[y:y + z, x:x + z] = c + (255,)


def disk(out, r, c, al):
    """жар на земле под целью"""
    q = ((XX - CX) / r) ** 2 + ((YY - GY) / (r * .4)) ** 2; free = out[..., 3] == 0
    for v, k in ((1, .4), (.66, .7), (.36, 1)): out[(q < v) & free] = c + (int(al * k),)


def seal_ground(out, hot, part=1., k=1.):
    """раскалённый круг суда под ногами цели: тот же знак, что наверху, лежит на земле"""
    disk(out, 27 * k, FIRE[2 if hot < 4 else 3], 34 * hot); seal(out, GY, 1.5 * k, hot, part, .42)


BIG, SMALL = dict(k=1., up=108), dict(k=.68, up=77)          # Великий инквизитор и Инквизитор: k — размер огня и знака, up — на какой высоте висит знак
def frame(f, k=1., up=108):
    """0–3 знак чертится огнём и повисает, 4–5 под ногами проступает раскалённый круг, 6–7 огонь вырывается из-под земли вверх (удар), 8–10 столб бьёт к самому знаку,
    11–12 огонь оседает, 13–14 знак наверху гаснет последним. Знак всегда рисуется поверх огня"""
    out = np.zeros((H, W, 4), np.uint8); UP = GY - up; R0 = .45 + .55 * k; top = UP + 21 * R0      # top — нижний зубец знака: острие огня чуть не достаёт до него
    ground = (0, 0, 0, 1, 3, 5, 5, 5, 5, 5, 4, 4, 3, 2, 0)[f]
    if ground: seal_ground(out, ground, .5 if f == 3 else 1, (.62 + .38 * k) * (0, 0, 0, .8, 1, 1.06, 1.1, 1.08, 1.04, 1, 1, 1, 1, .96, 0)[f])
    if f in (4, 5):                                            # земля дышит жаром: язычки по краю круга, искры уходят вверх
        for i in range(6): x = (i - 2.5) * 9 * R0; tongue(out, CX + x, ((7, 13)[f - 4] - i % 2 * 3) * R0, i + f)
    if 6 <= f <= 10: pillar(out, f, (12.5, 14.5, 15, 13.5, 10)[f - 6] * k, GY - (GY - top) * (.5, .86, 1, 1, .84)[f - 6], (.26, .26, .22, .16, .02)[f - 6])
    if f in (6, 7):                                            # комья огня летят из земли в стороны
        for i in range(9): q = (i / 8 - .5) * 2.4; r = ((17, 28)[f - 6] + i % 3 * 4) * R0; x, y = CX + math.sin(q) * r * 1.2, GY - 4 - abs(math.cos(q)) * r * .9; spark(out, x, y, FIRE[4], 3 if k == 1 else 2); spark(out, x + 1, y + 3, FIRE[2], 2)
    if f in (11, 12):
        for i, (x, h) in enumerate(((-13, 15), (-6, 27), (1, 37), (8, 24), (14, 13))): tongue(out, CX + x * R0, h * (1, .55)[f - 11] * k, i + f)
    if f == 13: [tongue(out, CX + x, 8 * R0, x) for x in (-8, 6)]
    if f > 10:                                                 # дым
        for i in range(5): q = (f - 11) / 4 + i * .1; r = (5 + 2 * q - i % 2 * 1.6) * R0; x, y = CX + ((i - 2) * 6 + 3 * math.sin(i * 2 + f)) * R0, GY - (40 + 30 * q + i * 7 % 13) * R0; m = ((XX - x) / 1.25) ** 2 + (YY - y) ** 2 < r * r * (1 - .45 * np.clip(np.sin(XX * 1.1 + i) * np.sin(YY * .9 + f), 0, 1)); m &= out[..., 3] == 0; out[m] = SMOKE[1 + (i * 3 % 5 > 1)] + ((150, 140, 110, 70)[f - 11],)
    n = round((0, 0, 0, 0, 7, 10, 12, 16, 18, 17, 14, 9, 7, 5, 3)[f] * R0)
    for i in range(n): q = (f * .21 + rnd(i, 9)) % 1; spark(out, CX + (rnd(i, 7) - .5) * (50 - 30 * q) * R0, GY - 4 - (up - 8) * q, FIRE[5 - int(q * 2)], 2 if q < .7 and f < 12 else 1)      # искры тянутся от земли к знаку
    if 7 <= f <= 10:                                           # с острия огня срываются искры и гаснут за знаком
        for i in range(6): q = (f * .37 + i / 6) % 1; spark(out, CX + (rnd(i, f) - .5) * 17 * R0, top + 9 - 17 * q, FIRE[4 - int(q * 2)], 2 if q < .5 else 1)
    # --- знак наверху
    if f < 3:
        for i in range(12): q = (i * 30 + f * 34) * math.pi / 180; r = ((30, 26, 25)[f] - (i * 7 % 5) * (2, 2, 1)[f]) * R0; spark(out, CX + math.sin(q) * r, UP - math.cos(q) * r * .9, FIRE[3 + (i + f) % 3], 2 if i % 3 else 1)
    hot = (3, 3, 4, 5, 4, 4, 5, 5, 5, 5, 5, 5, 4, 3, 2)[f]
    if f in (3, 7, 8, 9, 10): glow(out, UP, (24, 0, 0, 0, 22, 28, 30, 28)[f - 3] * R0, (60, 0, 0, 0, 50, 90, 100, 80)[f - 3])
    seal(out, UP, R0 * (.8, .92, 1, 1.1, 1.04, 1.02, 1.04, 1.06, 1.1, 1.1, 1.08, 1.04, 1, .98, .94)[f], hot, (.34, .74, 1)[f] if f < 3 else 1)
    if f in (8, 9) and k == 1: [spark(out, CX + math.sin(i * math.tau / 12) * r, UP - math.cos(i * math.tau / 12) * r, FIRE[5 if r < 27 else 4], 2) for i in range(12) for r in ((24, 27) if i % 2 else (24, 27, 30, 33)) if math.cos(i * math.tau / 12) > -.3]
    if f == 14: out[..., 3] = (out[..., 3] * .6).astype(np.uint8)
    return out


def glow(out, cy, r, al):
    free = out[..., 3] == 0                                    # сияние только по пустому месту: огонь оно не стирает
    for k, v in ((1, .45), (.78, .7), (.56, 1)): out[((XX - CX) ** 2 + (YY - cy) ** 2 < (r * k) ** 2) & free] = FIRE[4] + (int(al * v),)


def tongue(out, x, h, k):
    """догорающий язычок у ног"""
    F = 1 - np.sqrt(((XX - x - 1.5 * np.sin(YY * .3 + k)) / 5 * (1 + np.clip((GY - 5 - YY) / h, 0, 9) * 1.5)) ** 2 + (np.where(YY < GY - 5, (YY - GY + 5) / h, (YY - GY + 5) / 5)) ** 2); lv = np.zeros((H, W), int)
    for i, v in enumerate((.02, .3, .55)): lv[F > v] = i + 3
    m = lv > 0; e = grow(m) & ~m
    for i in (3, 4, 5): out[lv == i] = FIRE[i - 1] + (235,)
    out[e] = FIRE[0] + (200,)


def sheet(**k): return [frame(f, **(k or BIG)) for f in range(15)], (W // 2, GY), 16.5      # удар на 455-й миллисекунде, как и раньше
def small(): return sheet(**SMALL)


if __name__ == '__main__':
    from PIL import Image
    S = Image.new('RGBA', (W * 15, H * 2), (58, 74, 52, 255)); foe = ART / 'folk' / 'sheets' / 'op_latnik.png'
    for j, l in enumerate((small()[0], sheet()[0])):
        for i, q in enumerate(l):
            if foe.exists() and '-foe' in sys.argv: b = Image.open(foe).crop((0, 0, 160, 160)); S.paste(b, (i * W + CX - 76, j * H + GY - 108), b)
            S.alpha_composite(Image.fromarray(q, 'RGBA'), (i * W, j * H))
    S = S.crop((W * 4, 0, W * 11, H * 2)) if '-fire' in sys.argv else S; z = 4 if '-fire' in sys.argv else 2; S.resize((S.width * z, S.height * z), 0).convert('RGB').save(sys.argv[1])
