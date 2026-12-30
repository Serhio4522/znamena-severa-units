"""Набросок карты «Долина великанов»: только картинка, в игре её нет"""
import sys, json, math, random, os
sys.path[:0] = ['.']
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import vale_kit as VK
G = '../../znamena-severa-game/'; W, H = 900, 1700; rnd = random.Random(7); R = np.random.default_rng(7); K = (11, 13, 22)
# ---------------------------------------------------------------- земля
def noise(cell):
    g = R.random((H // cell + 3, W // cell + 3)); im = Image.fromarray((g * 255).astype('uint8')).resize(((W // cell + 3) * cell, (H // cell + 3) * cell), Image.BICUBIC); return np.asarray(im, float)[:H, :W] / 255
n = noise(90) * .45 + noise(34) * .3 + noise(12) * .17 + noise(4) * .08; Y, X = np.mgrid[0:H, 0:W]
def ramp(v, C): v = np.clip(v, 0, .999) * (len(C) - 1); i = v.astype(int); f = (v - i)[..., None]; C = np.array(C, float); return C[i] * (1 - f) + C[i + 1] * f
land = ramp((n - .25) * 1.9, [(33, 34, 37), (47, 47, 46), (62, 60, 53), (77, 73, 60), (88, 86, 68)]); moss = np.clip((noise(60) - .5) * 4, 0, 1)[..., None] * .5; land = land * (1 - moss) + np.array((50, 63, 48.)) * moss
snow = np.clip((600 - Y + (n - .5) * 420) / 90, 0, 1)[..., None]; land = land * (1 - snow) + ramp((n - .2) * 1.6, [(74, 88, 108), (112, 128, 146), (156, 170, 182)]) * snow
def path(pts, step=1.5):
    out = []; P = [pts[0]] + pts + [pts[-1]]
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        k = max(2, int(math.dist(b, c) / step))
        for i in range(k): t = i / k; out.append(tuple(.5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t ** 3) for j in (0, 1)))
    return out
def dist(pts):
    D = np.full((H, W), 999.)
    for x, y in pts[::3]:
        x0, x1, y0, y1 = max(0, int(x) - 60), min(W, int(x) + 60), max(0, int(y) - 60), min(H, int(y) + 60)
        if x1 > x0 and y1 > y0: D[y0:y1, x0:x1] = np.minimum(D[y0:y1, x0:x1], np.hypot(X[y0:y1, x0:x1] - x, Y[y0:y1, x0:x1] - y))
    return D

AT = dict(gates=(450, 1540), market=(226, 1392), house=(694, 1316), house2=(810, 1262), house3=(806, 1386), house4=(612, 1420), lodge=(108, 1524), kettle=(450, 1232), forge=(172, 1196), pen=(720, 1150), quarry=(752, 968), bridge=(450, 985), arena=(214, 874), castle=(690, 800), watch=(486, 806), barrow=(150, 690), circle=(420, 640), cave=(772, 556), fallen=(196, 520), stars=(560, 468), nest=(388, 452), icecastle=(150, 356), icehouse=(742, 392), throne=(450, 290))
P_ = AT; J1, J2, J3, J4 = (450, 1420), (452, 1130), (450, 880), (452, 700)
roads = [path(p) for p in ([(450, 1699), (450, 1620), P_['gates'], J1, (470, 1330), P_['kettle'], J2, (450, 1050), J3, (466, 830), J4, (330, 610), (300, 540), (330, 480), (430, 380), P_['throne']],
    [J1, (330, 1440), P_['market']], [P_['market'], (170, 1470), P_['lodge']], [J1, (540, 1428), P_['house4'], P_['house'], P_['house2']], [P_['house'], P_['house3']], [P_['kettle'], (330, 1250), P_['forge']], [P_['kettle'], (590, 1220), P_['pen']], [P_['pen'], (640, 1060), P_['quarry']], [J2, (300, 1150), P_['forge']],
    [J3, (340, 910), P_['arena']], [J3, (570, 860), P_['castle']], [P_['arena'], (90, 800), P_['barrow']], [J4, P_['circle']], [(330, 610), (240, 660), P_['barrow']], [J4, (600, 660), P_['cave']], [(300, 540), P_['fallen']], [P_['cave'], (680, 480), P_['icehouse']], [(330, 480), P_['nest']], [(430, 380), (530, 420), P_['stars']], [P_['stars'], P_['icehouse']], [P_['fallen'], (110, 440), P_['icecastle']], [P_['icecastle'], (290, 370), (430, 380)])]
dr = np.minimum.reduce([dist(p) for p in roads]) + (n - .5) * 18; w = np.clip((12 - dr) / 4, 0, 1)[..., None]; land = land * (1 - w * .85) + ramp((noise(5) * .5 + n * .5), [(74, 62, 52), (104, 88, 70), (124, 108, 86)]) * w * .85
# пропасть с ледяной рекой на дне делит долину пополам
rift = path([(-20, 1050), (90, 1062), (220, 1012), (450, 985), (600, 1040), (700, 1034), (920, 1010)]); dq = dist(rift) + (n - .5) * 22; e = dq - 27
land[(e < 6) & (e >= 0)] = land[(e < 6) & (e >= 0)] * .5 + np.array((92, 90, 88)) * .5; deep = e < 0; v = np.clip(-e / 27, 0, 1); land[deep] = ramp(v, [(46, 44, 50), (24, 25, 36), (14, 17, 30), (20, 46, 70), (42, 92, 118)])[deep]
wall = deep & (np.roll(e, 10, 0) >= 0); land[wall] = (ramp((noise(4) + (X % 9 < 2) * -.35), [(28, 28, 36), (58, 57, 62), (90, 88, 90)]))[wall]
for p in ([(-5, 1090), (34, 1124), (20, 1170), (60, 1230), (120, 1246)], [(-5, 1210), (30, 1216), (60, 1230)]):      # лава ползёт от кузни и у логова
    q = dist(path(p)) + (n - .5) * 9; land[q < 8] = (34, 24, 28); land[q < 5] = (190, 62, 24); land[q < 2.4] = (255, 176, 66)
lk = np.hypot((X - 196) / 74, (Y - 1580) / 34) + (n - .5) * .6; land[lk < 1.08] = (26, 30, 34); land[lk < 1] = ramp(1 - lk + noise(6) * .2, [(34, 62, 72), (22, 42, 58), (14, 26, 42)])[lk < 1]
land = (land // 7 * 7); im = Image.fromarray(np.clip(land, 0, 255).astype('uint8')).convert('RGBA')
# ---------------------------------------------------------------- готовые горы, деревья и камни игры: их размер прежний
J = json.load(open(G + 'data/land.json', encoding='utf8')); L = Image.open(G + 'art/land.png').convert('RGBA'); items = []; glow = []
def dim(p, k=(.70, .72, .84)): a = np.asarray(p, float).copy(); a[..., :3] *= np.array(k); return Image.fromarray(a.astype('uint8'), 'RGBA')
def put(name, x, y, k=(.70, .72, .84), flip=0):
    a = J[name]; p = L.crop((a[0], a[1], a[0] + a[2], a[1] + a[3])); ax = a[4]
    if flip: p = p.transpose(Image.FLIP_LEFT_RIGHT); ax = a[2] - ax
    items.append((y, dim(p, k), round(x - ax), round(y - a[5])))
# каждое место занимает столько, сколько его картинка
busy = []; built = []; KIND = dict(house4='house2', icehouse='house')
for name, (x, y) in AT.items():
    s, ax, ay = VK.PLACES[KIND.get(name, name)](); p = s.image(); built.append((name, x, y, s, ax, ay))
    if name == 'bridge': y0 = y - 60; items.append((y0, p, x - ax, y - ay)); busy.append((x - 40, y - 90, x + 40, y + 90))
    else: items.append((y - 6, p, x - ax, y - ay)); busy.append((x - ax - 4, y - ay + 6, x - ax + s.w + 4, y + 26))
    glow += [(x - ax + a, y - ay + b, r, k) for a, b, r, k in s.glow]
BOSS = 'zhelezny_titan'; GIANTS = [('vozhak_velikanov', 478, 388), ('zhelezny_velikan', 268, 1256), ('velikan', 580, 1246), ('ogromny_velikan', 386, 1170), ('metatel_valunov', 640, 1010), ('goliaf', 316, 944), ('kostolom', 334, 850), ('syn_gor', 330, 560), ('zemlekrushitel', 582, 900), ('lavina', 640, 610), ('stalnoy_titan', 246, 420), ('buyan', 340, 1500), ('skalolom', 690, 1480)]
SQUAD = [('hero_paladin', 450, 1642), ('kr_dvuruchnik', 424, 1656), ('kr_khuskarl', 476, 1656), ('pa_pastukh', 450, 1672)]
busy += [(x - 34, y - 50, x + 34, y + 6) for _, x, y in GIANTS] + [(396, 1540, 504, 1699)]
at = lambda a, x, y: a[min(H - 1, max(0, int(y))), min(W - 1, max(0, int(x)))]
free = lambda x, y, up=0, r=0: at(dr, x, y) > 15 + r and at(dq, x, y) > 40 + r and at(lk, x, y) > 1.15 and not any(a - r < x < c + r and b < y < d + up for a, b, c, d in busy)
PK = [(-10, 150), (70, 118), (190, 128), (320, 104), (450, 92), (590, 104), (710, 126), (830, 118), (905, 160), (300, 220), (606, 226), (880, 300), (-20, 500), (930, 420), (930, 520), (-30, 620), (935, 730), (-30, 780), (930, 880), (-30, 930), (935, 1120), (-40, 1320), (936, 1230), (940, 1480), (-30, 1450), (300, 1580), (600, 1580), (706, 1546), (800, 1580), (890, 1600), (30, 1650), (330, 1690), (580, 1694), (690, 1670), (790, 1690)]
for i, (x, y) in enumerate(PK): put(('speak%d' if y < 560 else 'peak%d') % (i % 8), x, y, flip=i % 2)
pk = lambda x, y: any(abs(x - a) < 48 and -52 < y - b < 6 for a, b in PK)
for i in range(4200):
    x, y = rnd.uniform(-5, W + 5), rnd.uniform(170, H + 10); wood = min(x, W - x) < 70 or at(n, x, y) > .56
    if wood and free(x, y, 34, 4) and not pk(x, y) and rnd.random() < .5: put(rnd.choice(['spine%d', 'spine%d', 'sdead%d'] if y < 600 else ['pine%d', 'pine%d', 'pine%d', 'dead%d']) % rnd.randrange(4), x, y, (.52, .58, .70))
for i in range(420):
    x, y = rnd.uniform(0, W), rnd.uniform(200, H)
    if free(x, y): put('rock%d' % rnd.randrange(5) if rnd.random() < .7 else 'stump', x, y)
# ---------------------------------------------------------------- хозяева долины и маленький отряд игрока
def body(folder, i, x, y, tall, flip=0):
    """боец ростом tall точек карты"""
    q = Image.open('%s/sheets/%s.png' % (folder, i)).convert('RGBA'); f = json.load(open('%s/sheets/%s.json' % (folder, i), encoding='utf8'))['frame']; p = q.crop((0, 0, f, f)); a = np.asarray(p); foot = np.nonzero(a[..., 3].max(1) > 90)[0].max(); p = p.crop(p.getbbox()); k = tall / 66
    p = p.resize((round(p.width * k), round(p.height * k)), Image.LANCZOS); a = np.asarray(p).copy(); a[..., 3] = np.where(a[..., 3] > 110, 255, 0); p = Image.fromarray(a); p = p.transpose(Image.FLIP_LEFT_RIGHT) if flip else p
    sh = Image.new('RGBA', (p.width + 8, 12)); ImageDraw.Draw(sh).ellipse((2, 1, p.width + 5, 11), fill=(8, 9, 16, 120)); items.append((y - 1, sh, x - p.width // 2 - 2, y - 7)); items.append((y, p, x - p.width // 2, y - p.height))
for i, x, y in GIANTS: body('giant', i, x, y, 46)
body('giant', BOSS, 450, 1600, 74)
for i, x, y in SQUAD: body('hero' if i.startswith('hero') else 'folk', i, x, y, 25)
for y, p, px, py in sorted(items, key=lambda t: t[0]):
    x0, y0 = max(0, px), max(0, py); p = p.crop((x0 - px, y0 - py, p.width, p.height))
    if x0 < W and y0 < H and p.width > 0 and p.height > 0: im.alpha_composite(p.crop((0, 0, min(p.width, W - x0), min(p.height, H - y0))), (x0, y0))
# ---------------------------------------------------------------- свет, дым, туман по краям
A = np.asarray(im.convert('RGB'), float); A *= np.array((.84, .88, 1.0)); lit = np.zeros((H, W, 3))
for x, y, r, k in glow:
    r *= 1.25; x0, x1, y0, y1 = max(0, int(x - r)), min(W, int(x + r) + 1), max(0, int(y - r)), min(H, int(y + r) + 1)
    if x1 > x0 and y1 > y0: q = np.clip(1 - np.hypot(X[y0:y1, x0:x1] - x, (Y[y0:y1, x0:x1] - y) * 1.15) / r, 0, 1) ** 1.7; lit[y0:y1, x0:x1] += np.round(q * 9)[..., None] / 9 * np.array((255, 135, 55) if k > 0 else (60, 200, 210)) * abs(k) * .8
A = A * (1 + lit / 255 * .5) + lit * .18
for x, y, m in ((AT['forge'][0] + 47, AT['forge'][1] - 150, 1.2), (AT['kettle'][0], AT['kettle'][1] - 70, .7), (AT['house'][0], AT['house'][1] - 110, .6)):      # дым клубами
    for i in range(15): r = (4 + i * 1.5) * (m * .5 + .5); q = np.hypot(X - x - i * 5 * m - math.sin(i * 1.3) * 4, Y - y + i * 7 * m) < r; A[q] = A[q] * .74 + np.array((52, 52, 62)) * .26
ed = np.clip(1 - np.minimum(np.minimum(X, W - X) / 60, np.minimum(Y / 90, (H - Y) / 50)) + (noise(40) - .5) * .7, 0, 1)[..., None]; A = A * (1 - ed * .55) + np.array((26, 30, 42)) * ed * .55
im = Image.fromarray(np.clip(A, 0, 255).astype('uint8')).resize((W * 2, H * 2), Image.NEAREST)
# ---------------------------------------------------------------- подписи
D = ImageDraw.Draw(im); F = ImageFont.truetype('C:/Windows/Fonts/georgiab.ttf', 27); T = ImageFont.truetype('C:/Windows/Fonts/georgiab.ttf', 64)
def tag(s, x, y, f=F, c=(233, 214, 170), o=(150, 116, 62)):
    w_ = D.textlength(s, font=f); x, y = min(W * 2 - w_ / 2 - 26, max(w_ / 2 + 26, x * 2)), y * 2; h = f.size; D.rectangle((x - w_ / 2 - 13, y - 5, x + w_ / 2 + 13, y + h + 9), fill=(22, 21, 28), outline=o, width=3); D.text((x - w_ / 2, y), s, font=f, fill=c)
tag('Долина великанов', W / 2, 14, T)
NAMES = dict(gates='', market='Торжище', house='Стойбище', lodge='Дом рыбака', kettle='Великий котёл', forge='Кузня титанов', pen='Загон мамонтов', quarry='Каменоломня', bridge='', arena='Арена', castle='Чёрная твердыня', watch='Дозорная башня', barrow='Курганы предков', circle='Круг шаманов', cave='Логово людоеда', fallen='Поле павших', stars='Башня звездочёта', nest='Гнездо каменного орла', icecastle='Ледяной замок', icehouse='Горный хутор', throne='Трон Вожака')
for k, s in NAMES.items(): s and tag(s, AT[k][0], AT[k][1] + 14)
tag('Врата великанов', 322, 1566); tag('Страж врат', 578, 1572, c=(255, 190, 170), o=(150, 50, 46)); tag('Вы', 520, 1650, c=(190, 230, 255), o=(70, 110, 150))
im.save(sys.argv[1]); print(im.size, len(AT))
