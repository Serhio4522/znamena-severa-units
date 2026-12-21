# Pixel-art unit sprites for «Знамёна Севера».
# Every unit is built from parts (build, clothes, hat, held item) and animated by poses.
# Output per unit: <id>.png sprite sheet (rows = animations, 48x48 frames), <id>.json frame data,
# gif/<id>_<anim>.gif previews (x3). Front view turned 3/4 to the right, 64x64.  Run:  python art/tools/pixel_units.py merchant
import json, math, os, sys
from PIL import Image

FW = FH = 64          # frame size
GROUND = 58           # y of the soles
OUTLINE = (28, 20, 34, 255)

def C(h, a=255):
    h = h.lstrip('#'); return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)

def mix(c, d, t):
    return tuple(int(round(c[i] * (1 - t) + d[i] * t)) for i in range(3)) + (c[3],)

def dark(c): return mix(c, (40, 26, 60), 0.38)
def light(c): return mix(c, (255, 244, 210), 0.28)

GOLD, GOLD_D, GOLD_L = C('#e8b83a'), C('#a8741e'), C('#fff1a0')
WHITE = C('#f4f0e6')

# ---------------------------------------------------------------- layers
class Layer:
    """sparse pixel layer; auto shading (rim light/shadow) + 1px outline when composed"""
    def __init__(self, shade=True, outline=True):
        self.p, self.flat, self.shade, self.outline = {}, set(), shade, outline

    def px(self, x, y, c, flat=False):
        k = (int(round(x)), int(round(y)))
        self.p[k] = c
        if flat: self.flat.add(k)
        else: self.flat.discard(k)

    def rect(self, x, y, w, h, c, flat=False):
        for i in range(int(w)):
            for j in range(int(h)): self.px(x + i, y + j, c, flat)

    def line(self, x0, y0, x1, y1, c, w=1, flat=False):
        n = int(max(abs(x1 - x0), abs(y1 - y0)) * 2) + 1
        offs = {1: [0], 2: [0, 1], 3: [-1, 0, 1], 4: [-1, 0, 1, 2], 5: [-2, -1, 0, 1, 2]}[w]
        for t in range(n + 1):
            x = x0 + (x1 - x0) * t / n; y = y0 + (y1 - y0) * t / n
            for i in offs:
                for j in offs: self.px(x + i, y + j, c, flat)

    def disc(self, cx, cy, r, c, flat=False):
        for i in range(-int(r) - 1, int(r) + 2):
            for j in range(-int(r) - 1, int(r) + 2):
                if i * i + j * j <= r * r + 0.3: self.px(cx + i, cy + j, c, flat)

    def pattern(self, x, y, rows, pal, flat=True):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in pal: self.px(x + i, y + j, pal[ch], flat)

def compose(layers, tint=None):
    img = Image.new('RGBA', (FW, FH), (0, 0, 0, 0)); P = img.load()
    for L in layers:
        out = {}
        for (x, y), c in L.p.items():
            if L.shade and (x, y) not in L.flat and c[3] == 255:
                if (x - 1, y) not in L.p or (x, y + 1) not in L.p: c = dark(c)
                elif (x + 1, y) not in L.p or (x, y - 1) not in L.p: c = light(c)
            out[(x, y)] = c
        if L.outline:
            for (x, y) in list(L.p):
                for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                    k = (x + dx, y + dy)
                    if k not in L.p: out.setdefault(k, OUTLINE)
        for (x, y), c in out.items():
            if 0 <= x < FW and 0 <= y < FH:
                if c[3] == 255: P[x, y] = c
                elif c[3] > 0:
                    b = P[x, y]
                    a = c[3] / 255
                    P[x, y] = tuple(int(b[i] * (1 - a) + c[i] * a) for i in range(3)) + (max(b[3], c[3]),)
    if tint:
        col, t = tint
        for x in range(FW):
            for y in range(FH):
                q = P[x, y]
                if q[3]: P[x, y] = mix(q, col, t)
    return img

# ---------------------------------------------------------------- body (front view, turned 3/4 to the right)
BUILD = {  # torso width, leg length, arm length, belly per side, arm width, torso height
    'thin': (10, 14, 13, 0, 3, 14), 'normal': (12, 14, 13, 0, 3, 14), 'fat': (14, 13, 12, 2, 4, 15), 'vfat': (16, 13, 12, 4, 4, 15)}
ANCHOR_X = 30

def pol(x, y, ang, ln):
    """angle 0 = straight down, 90 = to the right, 180 = up"""
    a = math.radians(ang)
    return x + math.sin(a) * ln, y + math.cos(a) * ln

def leg(L, x, hy, step, col, boot, air=0, right=True):
    """front view leg: a column from hip to sole; step > 0 lifts the foot and moves it outward"""
    lift = max(0.0, step) / 9.0 + air
    out = (1 if right else -1) * max(0.0, step) / 12.0
    fy = GROUND - lift
    L.line(x, hy, x + out, fy - 3, col, 4)
    L.rect(x + out - 1, fy - 3, 2, 1, dark(col), True)                       # knee/boot top fold
    L.rect(x + out - 1, fy - 2, 5 + (1 if right else 0), 3, boot)
    L.rect(x + out - 1, fy, 5 + (1 if right else 0), 1, dark(dark(boot)), True)  # sole

def head(L, s, hx, hy):
    sk = C(s['skin']); hc = C(s['hair']); dk = dark(sk)
    # skull 12x12 with rounded top and narrower jaw
    for j in range(12):
        inset = {0: 2, 1: 1, 10: 1, 11: 2}.get(j, 0)
        L.rect(hx + inset, hy + j, 12 - 2 * inset, 1, sk)
    L.px(hx - 1, hy + 6, sk); L.px(hx - 1, hy + 7, dk, True)                  # ear (left)
    L.px(hx + 12, hy + 6, sk); L.px(hx + 12, hy + 7, dk, True)               # ear (right)
    eye_w = C('#f4f0e6'); pup = C('#1c1420')
    for ex in (hx + 3, hx + 7):
        L.px(ex, hy + 6, eye_w, True); L.px(ex + 1, hy + 6, pup, True)         # looks right
        L.px(ex, hy + 5, dark(hc), True); L.px(ex + 1, hy + 5, dark(hc), True)  # brows
    L.px(hx + 7, hy + 7, dk, True); L.px(hx + 7, hy + 8, dk, True); L.px(hx + 8, hy + 8, light(sk), True)  # nose
    blush = mix(sk, C('#e06060'), 0.3)
    L.px(hx + 2, hy + 8, blush, True); L.px(hx + 10, hy + 8, blush, True)
    L.rect(hx + 6, hy + 10, 3, 1, C('#8a3a3a'), True)                         # mouth
    hs = s.get('hairstyle', 'short')
    if hs in ('short', 'long'):
        L.rect(hx + 1, hy, 10, 3, hc); L.rect(hx, hy + 1, 2, 5, hc); L.rect(hx + 10, hy + 1, 2, 4, hc)
        for x in range(hx + 3, hx + 10, 3): L.px(x, hy + 3, hc, True)       # fringe
        L.px(hx + 4, hy + 1, light(hc), True); L.px(hx + 5, hy + 1, light(hc), True)
        if hs == 'long': L.rect(hx - 1, hy + 3, 2, 10, hc); L.rect(hx + 11, hy + 3, 2, 10, hc)
    elif hs == 'bald':
        L.rect(hx, hy + 4, 1, 4, hc); L.rect(hx + 11, hy + 4, 1, 4, hc); L.px(hx + 5, hy + 1, light(sk), True)
    b = s.get('beard')
    if b == 'stubble':
        for x in range(hx + 2, hx + 10, 2):
            L.px(x, hy + 10, mix(sk, hc, 0.45), True); L.px(x + 1, hy + 11, mix(sk, hc, 0.45), True)
    elif b == 'mustache':
        L.rect(hx + 4, hy + 9, 7, 1, hc); L.px(hx + 4, hy + 10, hc); L.px(hx + 10, hy + 10, hc)
    elif b in ('beard', 'long'):
        L.rect(hx + 1, hy + 9, 10, 4, hc); L.rect(hx + 2, hy + 13, 8, 1 if b == 'beard' else 4, hc)
        if b == 'long': L.rect(hx + 3, hy + 17, 6, 2, hc); L.rect(hx + 4, hy + 19, 4, 1, hc)
        L.rect(hx + 6, hy + 10, 3, 1, C('#5a2a2a'), True)
        L.rect(hx + 4, hy + 9, 7, 1, dark(hc), True)                          # mustache line
    if 'spectacles' in s.get('acc', []):
        g = GOLD_D
        for x in (hx + 2, hx + 5, hx + 6, hx + 9): L.px(x, hy + 6, g, True)
        L.px(hx + 3, hy + 7, g, True); L.px(hx + 4, hy + 7, g, True); L.px(hx + 7, hy + 7, g, True); L.px(hx + 8, hy + 7, g, True)
    hat = s.get('hat'); h1 = C(s.get('hatc', '#3a2a20')); h2 = C(s.get('hatc2', '#c9a060'))
    if hat == 'cap':
        L.rect(hx, hy - 2, 12, 5, h1); L.rect(hx + 2, hy - 3, 8, 1, h1)
        L.rect(hx + 3, hy + 3, 10, 1, dark(h1)); L.px(hx + 6, hy - 3, light(h1), True)
    elif hat == 'beret':
        L.rect(hx - 1, hy - 2, 15, 3, h1); L.rect(hx + 2, hy - 4, 11, 2, h1); L.px(hx + 7, hy - 5, h1)
        L.rect(hx - 1, hy + 1, 13, 1, dark(h1), True)
    elif hat == 'tophat':
        L.rect(hx - 2, hy + 1, 16, 2, h1); L.rect(hx + 1, hy - 8, 10, 9, h1); L.rect(hx + 1, hy - 1, 10, 2, h2, True)
        L.px(hx + 3, hy - 7, light(h1), True); L.px(hx + 3, hy - 6, light(h1), True)
    elif hat == 'feather':
        L.rect(hx - 3, hy + 1, 18, 2, h1); L.rect(hx + 1, hy - 3, 10, 4, h1); L.rect(hx + 1, hy, 10, 1, h2, True)
        fc = C(s.get('feather', '#d03030'))
        for dx, dy in ((10, -3), (11, -4), (12, -5), (12, -6), (13, -7), (13, -8), (14, -9), (11, -5), (12, -7)): L.px(hx + dx, hy + dy, fc)
    elif hat == 'hood':
        L.rect(hx + 2, hy - 3, 8, 1, h1); L.rect(hx, hy - 2, 12, 1, h1); L.rect(hx - 1, hy - 1, 14, 3, h1)
        for j in range(2, 13):
            w = 2 if j < 10 else 3
            L.rect(hx - 1 - (1 if j >= 4 else 0), hy + j, w, 1, h1); L.rect(hx + 12 - (w - 2) + (1 if j >= 4 else 0) - (1 if w == 3 else 0), hy + j, w, 1, h1)
        L.rect(hx + 1, hy + 2, 10, 1, dark(h1), True)                       # shadow on the forehead
        L.px(hx + 1, hy + 3, dark(h1), True); L.px(hx + 10, hy + 3, dark(h1), True)
    elif hat == 'fur':
        L.rect(hx - 2, hy - 2, 16, 5, h1); L.rect(hx + 1, hy - 6, 10, 4, h2)
        for x in range(hx - 2, hx + 14, 2): L.px(x, hy + 2, light(h1), True); L.px(x + 1, hy - 1, dark(h1), True)
    elif hat == 'circlet':
        L.rect(hx, hy + 3, 12, 1, GOLD, True)
        for x in (hx + 2, hx + 6, hx + 9): L.px(x, hy + 2, GOLD, True)
        L.px(hx + 6, hy + 3, C('#d02040'), True)

def torso(L, s, cx, sy, hy, lean, tw, belly):
    coat = C(s['coat']); trim = C(s['trim']) if s.get('trim') else dark(coat)
    shirt = C(s.get('shirt', '#e8e0c8')); style = s.get('style', 'long'); th = hy - sy
    left = cx - tw // 2
    def off(y): return int(round(lean * (hy - y) / max(th, 1)))
    def bw(y): # belly extra per side at row y
        if not belly or y < sy + 5: return 0
        return belly - (1 if y in (sy + 5, hy - 1) else 0)
    for y in range(sy, hy):
        o = off(y); b = bw(y); ins = 1 if y == sy else 0
        L.rect(left + o - b + ins, y, tw + 2 * b - 2 * ins, 1, coat)
    # collar: shirt V at the neck
    for j in range(4): L.rect(cx + off(sy + j) - 2 + j // 2, sy + j, 4 - j, 1, shirt, True)
    # front opening (3/4: slightly right of centre)
    ox = cx + 1
    if style == 'vest':
        for y in range(sy, hy): L.rect(ox + off(y) - 2, y, 4, 1, shirt, True)
    else:
        for y in range(sy + 4, hy): L.px(ox + off(y), y, trim, True)
    # skirt
    if style in ('long', 'robe'):
        ln = 7 if style == 'long' else GROUND - hy - 2
        for j in range(ln):
            w = tw + 2 * belly + 1 + (j * 2) // 3
            L.rect(cx - w // 2, hy + j, w, 1, coat)
            if j % 3 == 1: L.px(cx - w // 2 + 3, hy + j, dark(coat), True); L.px(cx + w // 2 - 4, hy + j, dark(coat), True)  # folds
        w = tw + 2 * belly + 1 + ((ln - 1) * 2) // 3
        L.rect(cx - w // 2, hy + ln - 1, w, 1, dark(coat), True)
        for j in range(ln): L.px(ox, hy + j, trim, True)
    else:
        L.rect(left - belly, hy, tw + 2 * belly, 2, coat)
    acc = s.get('acc', [])
    belt = C(s.get('belt', '#3a2418'))
    by = hy - 2; L.rect(left + off(by) - bw(by), by, tw + 2 * bw(by), 2, belt, True)
    L.rect(ox + off(by) - 1, by, 3, 2, GOLD, True); L.px(ox + off(by), by, dark(belt), True)
    if 'buttons' in acc:
        for y in range(sy + 5, hy - 2, 2): L.px(ox + off(y) + 1, y, GOLD, True)
    if 'breastplate' in acc:
        st = C('#8f9aa8')
        for y in range(sy + 3, sy + 10):
            w = tw - 4 + (2 * bw(y))
            L.rect(cx + off(y) - w // 2, y, w, 1, st, True)
        L.px(cx + off(sy + 4) + 2, sy + 4, C('#dfe6ee'), True); L.px(cx + off(sy + 5) + 3, sy + 5, C('#dfe6ee'), True)
        L.rect(cx + off(sy + 9) - (tw - 4) // 2, sy + 9, tw - 4 + 2 * bw(sy + 9), 1, dark(st), True)
    if 'fur_collar' in acc:
        fc = C(s.get('furc', '#e8e0d0'))
        L.rect(left + off(sy) - 2, sy - 1, tw + 4, 3, fc)
        for x in range(left + off(sy) - 2, left + off(sy) + tw + 2, 2): L.px(x, sy + 1, dark(fc), True)
    if 'chain' in acc:
        for i in range(6):
            L.px(left + off(sy + 1 + i) + 2 + i // 1 * 0 + i, sy + 1 + i, GOLD, True)
            L.px(left + off(sy + 1 + i) + tw - 3 - i, sy + 1 + i, GOLD, True)
        L.rect(cx + off(sy + 7) - 1, sy + 7, 3, 3, GOLD, True); L.px(cx + off(sy + 8), sy + 8, C('#d02040'), True)
    if 'purse_belt' in acc:
        x0 = left + off(hy) - bw(hy - 1) + 1
        L.rect(x0, hy - 1, 4, 5, C('#9a6a3a')); L.px(x0 + 1, hy - 2, GOLD, True); L.px(x0 + 2, hy - 2, GOLD, True)
        L.px(x0 + 1, hy + 1, light(C('#9a6a3a')), True)
    if 'bigpurse' in acc:
        x0 = left + off(hy) - bw(hy - 1)
        L.rect(x0, hy - 2, 6, 7, C('#b08040')); L.rect(x0 + 1, hy - 3, 4, 1, GOLD, True); L.px(x0 + 2, hy + 1, GOLD_L, True)
    if 'backpack' in acc:
        for y in range(sy, sy + 10):
            L.px(cx + off(y) - 4, y, C('#4a3020'), True); L.px(cx + off(y) + 4, y, C('#4a3020'), True)
    return off

# ---------------------------------------------------------------- held items
def item(L, kind, x, y, ang, s):
    """x, y = hand; ang = arm angle"""
    if kind in ('cane', 'cane_gold', 'club', 'staff_gold'):
        ln = {'cane': 14, 'cane_gold': 14, 'club': 11, 'staff_gold': 21}[kind]
        d = ang + 25
        bx, by = pol(x, y, d + 180, 4 if kind != 'staff_gold' else 7)
        ex, ey = pol(x, y, d, ln)
        wood = C('#6a4426') if kind != 'staff_gold' else C('#3a2418')
        L.line(bx, by, ex, ey, wood, 3 if kind == 'club' else 2)
        if kind == 'club': L.disc(ex, ey, 2.3, C('#7a5030')); L.px(ex + 1, ey - 1, C('#9a7048'), True)
        if kind in ('cane_gold', 'staff_gold'):
            L.disc(bx, by, 1.6 if kind == 'cane_gold' else 2.2, GOLD, True); L.px(bx + 1, by - 1, GOLD_L, True)
            if kind == 'staff_gold': L.px(bx, by - 2, C('#40c0e0'), True); L.px(bx, by - 3, C('#a0f0ff'), True)
        return pol(x, y, d, ln)
    if kind in ('dagger', 'rapier'):
        ln = 8 if kind == 'dagger' else 18
        d = ang
        gx, gy = pol(x, y, d, 2)
        L.line(x, y, gx, gy, C('#5a3a20'), 2)
        L.line(*pol(gx, gy, d + 90, 2.5), *pol(gx, gy, d - 90, 2.5), GOLD, 1, True)
        ex, ey = pol(x, y, d, ln)
        L.line(gx, gy, ex, ey, C('#d8e0e8'), 2 if kind == 'dagger' else 1, True)
        L.px(*pol(gx, gy, d, 2), WHITE, True)
        return ex, ey
    if kind == 'ledger':
        L.rect(x - 2, y - 2, 7, 9, C('#6a2a2a')); L.rect(x + 4, y - 1, 1, 8, C('#e8dcc0'), True)
        L.rect(x, y + 1, 3, 3, GOLD, True); L.px(x + 1, y + 2, C('#6a2a2a'), True)
        return x + 2, y + 2
    if kind == 'pouch':
        L.rect(x - 2, y + 1, 6, 6, C('#a07040')); L.rect(x - 1, y + 7, 4, 1, C('#a07040'))
        L.rect(x - 1, y, 4, 1, GOLD, True); L.px(x, y + 3, GOLD_L, True)
        return x, y
    if kind == 'bigsack':
        sk = C('#b89060')
        dx, dy = pol(x, y, ang, 6)
        L.line(x, y, dx, dy, C('#6a4a2a'), 2)
        L.disc(dx, dy + 3, 6, sk); L.rect(dx - 2, dy - 4, 5, 3, dark(sk))
        L.rect(dx - 1, dy + 1, 3, 1, GOLD, True); L.rect(dx - 1, dy + 3, 3, 1, GOLD, True); L.rect(dx - 1, dy + 5, 3, 1, GOLD, True)
        L.px(dx, dy, GOLD, True); L.px(dx, dy + 6, GOLD, True); L.px(dx - 1, dy + 2, GOLD, True); L.px(dx + 1, dy + 4, GOLD, True)
        return dx, dy + 3
    if kind == 'gauntlet':
        L.rect(x - 3, y - 3, 6, 6, GOLD); L.rect(x - 2, y - 3, 2, 1, GOLD_L, True); L.rect(x - 3, y + 2, 6, 1, GOLD_D, True)
        return x, y
    if kind == 'scroll':
        L.rect(x - 1, y - 5, 3, 9, C('#efe0b8')); L.rect(x - 2, y - 6, 5, 1, C('#c8b080')); L.rect(x - 2, y + 4, 5, 1, C('#c8b080'))
        L.px(x, y, C('#a02828'), True)
        return x, y
    if kind == 'scale':
        rod = C('#8a6a30')
        L.line(x, y, x, y - 10, rod, 1); L.line(x - 6, y - 10, x + 6, y - 10, rod, 1); L.px(x, y - 11, GOLD, True)
        for px_ in (x - 6, x + 6):
            L.line(px_, y - 9, px_, y - 6, rod, 1); L.rect(px_ - 2, y - 5, 5, 1, GOLD); L.rect(px_ - 1, y - 4, 3, 1, GOLD_D)
        return x, y - 10
    if kind == 'abacus':
        L.rect(x - 2, y - 8, 10, 9, C('#6a4426'))
        for r in range(3): L.rect(x - 1, y - 7 + 3 * r, 8, 1, C('#d8c8a0'), True)
        return x + 3, y - 4
    if kind == 'gem':
        L.pattern(x - 2, y - 6, ['  c  ', ' cCc ', 'cccCc', ' ccc ', '  c  '], {'c': C('#40b0e0'), 'C': C('#c0f4ff')})
        return x, y - 4
    return x, y

# ---------------------------------------------------------------- effects (drawn on top, outlined)
def coin(L, x, y, ph=0):
    if ph % 2 == 0:
        L.pattern(x - 2, y - 2, [' gg ', 'gGgg', 'ggdg', ' gg '], {'g': GOLD, 'G': GOLD_L, 'd': GOLD_D})
    else:
        L.pattern(x, y - 2, ['g', 'G', 'G', 'g'], {'g': GOLD_D, 'G': GOLD})

def sparkle(L, x, y, r=1, c=None):
    c = c or GOLD_L
    L.px(x, y, WHITE, True)
    for i in range(1, r + 2):
        for dx, dy in ((i, 0), (-i, 0), (0, i), (0, -i)): L.px(x + dx, y + dy, c, True)

def dice(L, x, y, face=6):
    L.rect(x, y, 6, 6, WHITE); L.rect(x, y + 5, 6, 1, C('#c8c0b0'), True)
    dots = {1: [(2.5, 2.5)], 3: [(1, 1), (2.5, 2.5), (4, 4)], 6: [(1, 1), (1, 2.5), (1, 4), (4, 1), (4, 2.5), (4, 4)], 5: [(1, 1), (4, 1), (2.5, 2.5), (1, 4), (4, 4)]}
    for dx, dy in dots.get(face, dots[6]):
        L.px(x + round(dx), y + round(dy), C('#b02020'), True)

def card(L, x, y, red=True):
    col = C('#c02020') if red else C('#202030')
    L.rect(x, y, 5, 7, WHITE); L.px(x + 2, y + 2, col, True); L.px(x + 1, y + 3, col, True); L.px(x + 3, y + 3, col, True); L.px(x + 2, y + 4, col, True)

def smear(L, pts, c=None):
    c = c or C('#fff8e0', 200)
    for x, y in pts: L.px(x, y, c, True); L.px(x, y + 1, C('#fff8e0', 110), True)

def arc_pts(cx, cy, r, a0, a1, n=14):
    return [pol(cx, cy, a0 + (a1 - a0) * i / n, r) for i in range(n + 1)]

# ---------------------------------------------------------------- one frame
def frame(s, pose):
    tw, LL, AL, belly, aw, TH = BUILD[s.get('build', 'normal')]
    p = dict(x=0, y=0, lean=0, fa=15, ba=-12, fl=0, bl=0, item=s.get('item'), air=0, fx=None, tint=None, hide_item=False)
    p.update(pose)
    cx = ANCHOR_X + p['x']; hy = GROUND - LL + p['y'] - p['air']; sy = hy - TH
    coat = C(s['coat']); pants = C(s.get('pants', '#4a3a30')); boot = C(s.get('boots', '#3a2418')); sk = C(s['skin'])
    trim = C(s['trim']) if s.get('trim') else dark(coat)
    lean = p['lean']
    back, body, hd, front, fxl = Layer(), Layer(), Layer(), Layer(), Layer(shade=False)
    acc = s.get('acc', [])
    if 'cape' in acc:
        cc = C(s.get('capec', '#2a6a6a'))
        for y in range(sy, hy + 9):
            w = tw + 2 * belly + 4 + (y - sy) // 3
            back.rect(cx - w // 2 + int(lean * (hy - y) / TH), y, w, 1, cc)
    if 'backpack' in acc:
        bp = C('#7a5a3a')
        back.rect(cx - tw // 2 - 3 + lean, sy + 1, tw + 6, 11, bp); back.rect(cx - tw // 2 - 2 + lean, sy - 3, tw + 4, 4, C('#a08050'))
        back.px(cx - tw // 2 - 2 + lean, sy + 6, GOLD, True)
    # legs
    sp = 3 + belly // 2
    leg(body, cx - sp - 1, hy, p['bl'], dark(pants), dark(boot), p['air'], right=False)
    leg(body, cx + sp - 1, hy, p['fl'], pants, boot, p['air'], right=True)
    # left arm behind (3/4 turn), right arm in front
    la = 10 + 0.3 * abs(p['ba'])
    lsx, lsy = cx - tw // 2 - belly // 2 + lean, sy + 2
    lx, ly = lsx - math.sin(math.radians(la)) * AL, lsy + math.cos(math.radians(la)) * AL
    back.line(lsx, lsy, lx, ly, dark(coat), aw); back.rect(lx - 1, ly - 1, 1 + aw - 1, 1, dark(trim), True); back.rect(lx - 1, ly, 3, 3, dark(sk))
    torso(body, s, cx, sy, hy, lean, tw, belly)
    hx0 = cx - 6 + lean
    head(hd, s, hx0, sy - 11)
    if belly >= 2 and s.get('beard') not in ('beard', 'long'): hd.rect(hx0 + 3, sy + 1, 6, 1, dark(sk))  # double chin
    rsx, rsy = cx + tw // 2 + belly // 2 + lean - 1, sy + 2
    fx_, fy_ = pol(rsx, rsy, p['fa'], AL)
    front.line(rsx, rsy, fx_, fy_, coat, aw)
    cfx, cfy = pol(rsx, rsy, p['fa'], AL - 2); front.line(cfx, cfy, *pol(rsx, rsy, p['fa'], AL - 1), trim, aw, True)  # cuff
    it = p['item']
    if it == 'gauntlet':
        mx, my = pol(rsx, rsy, p['fa'], AL - 5)
        front.line(mx, my, fx_, fy_, GOLD, aw)
    front.rect(fx_ - 1, fy_ - 1, 3, 3, sk)
    if 'rings' in acc: front.px(fx_ + 1, fy_ - 1, GOLD, True); front.px(fx_ - 1, fy_ - 1, GOLD, True)
    tip = (fx_, fy_)
    if it and not p['hide_item']:
        tip = item(front, it, fx_, fy_, p['fa'], s)
    if p['fx']: p['fx'](fxl, dict(cx=cx, sy=sy, hy=hy, hand=(fx_, fy_), tip=tip, head=(cx + lean, sy - 6)))
    return compose([back, body, hd, front, fxl], p['tint'])

# ---------------------------------------------------------------- animations
def phase(i, n): return 2 * math.pi * i / n

def anim_idle(s):
    fat = s.get('build') in ('fat', 'vfat')
    return [dict(y=b, fa=15 + b * 2, ba=-12 - b * 2) for b in (0, 0, 1, 1)]

def anim_walk(s):
    amp = 16 if s.get('build') in ('fat', 'vfat') else 24
    out = []
    for i in range(6):
        f = math.sin(phase(i, 6))
        out.append(dict(fl=amp * f * 1.15, bl=-amp * f * 1.15, fa=15 - 24 * f, ba=-12 + 24 * f, y=0 if abs(f) > 0.6 else -1))
    return out

def anim_attack(s):
    t = s['attack']
    if t == 'swing':      # windup back, strike over the top
        return [dict(fa=40), dict(fa=150, lean=-1, x=-1), dict(fa=175, lean=-1, x=-1),
                dict(fa=95, lean=2, x=2, fl=20, fx=lambda L, g: smear(L, arc_pts(g['cx'] + 8, g['sy'] + 2, 17, 175, 100))),
                dict(fa=55, lean=2, x=2, fl=20), dict(fa=25, lean=1, x=1)]
    if t == 'stab':
        return [dict(fa=40), dict(fa=60, lean=-1, x=-2, bl=-14), dict(fa=70, lean=-2, x=-2, bl=-14),
                dict(fa=92, lean=2, x=3, fl=24, fx=lambda L, g: smear(L, [(g['tip'][0] + 1 + i, g['tip'][1]) for i in range(5)])),
                dict(fa=90, lean=2, x=3, fl=24), dict(fa=35, lean=1, x=1)]
    if t == 'punch':
        def hit(L, g): sparkle(L, g['hand'][0] + 3, g['hand'][1], 2, WHITE)
        return [dict(fa=30), dict(fa=55, lean=-2, x=-2, ba=20), dict(fa=60, lean=-2, x=-2, ba=25),
                dict(fa=90, lean=3, x=3, fl=22, ba=-30, fx=hit), dict(fa=88, lean=2, x=2, fl=22, ba=-25), dict(fa=30, lean=1, x=1)]
    if t == 'slam':
        def dust(L, g):
            for dx in (14, 19, 24): L.rect(g['cx'] + dx, GROUND - 1, 2, 2, C('#c8b090'), True); L.px(g['cx'] + dx + 2, GROUND - 3, C('#c8b090'), True)
        return [dict(fa=40), dict(fa=150, lean=-2, x=-1, y=-1), dict(fa=180, lean=-2, x=-1, y=-1),
                dict(fa=70, lean=3, x=2, y=1, fl=18, fx=lambda L, g: smear(L, arc_pts(g['cx'] + 8, g['sy'], 19, 180, 75))),
                dict(fa=55, lean=3, x=2, y=1, fl=18, fx=dust), dict(fa=25, lean=1, x=1)]
    if t == 'throw':      # pouch flies forward
        def fly(k):
            def f(L, g):
                x = g['cx'] + 14 + k * 9; y = g['sy'] + 1 + (k - 1.2) ** 2 * 2
                item(L, 'pouch', x, y, 0, s)
            return f
        return [dict(fa=30), dict(fa=150, lean=-1, x=-1), dict(fa=170, lean=-2, x=-1),
                dict(fa=95, lean=2, x=1, fl=18, hide_item=True, fx=fly(0)), dict(fa=70, lean=1, x=1, hide_item=True, fx=fly(1)),
                dict(fa=30, hide_item=True, fx=fly(2))]
    raise ValueError(t)

def anim_hurt(s):
    return [dict(lean=-2, x=-1, fa=40, ba=10, tint=(WHITE, 0.7)), dict(lean=-2, x=-2, fa=45, ba=15, tint=((220, 40, 40, 255), 0.25)), dict(lean=-1, x=-1, fa=25)]

def death_frames(s):
    poses = [dict(lean=-2, x=-1, fa=40, ba=10, tint=(WHITE, 0.6)), dict(lean=-3, x=-2, y=2, fa=120, ba=60), dict(lean=-2, x=-2, y=5, fa=20, ba=-20, fl=30, bl=-30)]
    imgs = [frame(s, p) for p in poses]
    base = frame(s, dict(lean=-1, x=-2, y=2, fa=25, ba=-5))
    def lay(img, ang, drop_coins=False):
        pad = Image.new('RGBA', (FW * 2, FH * 2)); pad.paste(img, (FW // 2, FH // 2))
        r = pad.rotate(ang, resample=Image.NEAREST, center=(ANCHOR_X + FW // 2, GROUND + FH // 2))
        bb = r.getbbox(); body = r.crop(bb)
        out = Image.new('RGBA', (FW, FH))
        x = max(0, min(FW - body.width, ANCHOR_X + 2 - body.width // 2))
        out.paste(body, (x, GROUND + 1 - body.height), body)
        if drop_coins:
            L = Layer(shade=False)
            for x, y, ph in ((40, GROUND, 0), (45, GROUND - 1, 1), (36, GROUND + 1, 0)): coin(L, x, y, ph)
            out = Image.alpha_composite(out, compose([L]))
        return out
    imgs += [lay(base, 45), lay(base, 90), lay(base, 90, True)]
    return imgs

# ---- unit skills (8 frames each) ----
def skill_frames(s):
    k = s['skill']; F = []
    def add(**kw): F.append(kw)
    if k == 'coinflip':        # Купец: подбрасывает монету, ловит
        hs = [None, 0, -5, -10, -12, -9, -3, None]
        for i, h in enumerate(hs):
            def fx(L, g, h=h, i=i):
                if h is not None: coin(L, g['hand'][0] + 1, g['hand'][1] - 3 + h * 1.4, i)
                if i == 7: sparkle(L, g['hand'][0] + 3, g['hand'][1] - 6, 2)
            add(fa=70 if i in (1, 2) else 60, item=None, fx=fx, y=1 if i == 1 else 0)
    elif k == 'scale':         # Торговец: весы, монета падает на чашу
        for i in range(8):
            def fx(L, g, i=i):
                x, y = g['hand']
                if 2 <= i <= 4: coin(L, x + 6, y - 20 + (i - 2) * 4, 0)
                if i >= 5: coin(L, x + 6, y - 8, 0); sparkle(L, x + 6, y - 14, 1 if i % 2 else 2)
            add(fa=60, item='scale', fx=fx, y=-1 if i == 5 else 0)
    elif k == 'abacus':        # Счетовод: стучит на счётах, налог уходит
        for i in range(8):
            def fx(L, g, i=i):
                x, y = g['hand']
                for r in range(3): L.rect(x - 1 + (i + r * 2) % 7, y - 7 + 3 * r, 2, 1, C('#c03030'), True)
                if i >= 4:
                    coin(L, x + 13 + (i - 4) * 3, y - 10 - (i - 4) * 3, i)
            add(fa=55, item='abacus', fx=fx, ba=20 + (i % 2) * 10)
    elif k == 'invest':        # Инвестор: кладёт монету, вырастает стопка
        for i in range(8):
            def fx(L, g, i=i):
                n = max(0, i - 2)
                for j in range(min(n, 5)): L.rect(g['cx'] + 16, GROUND - 2 - j * 2, 6, 2, GOLD if j % 2 else GOLD_D)
                if i >= 6: sparkle(L, g['cx'] + 19, GROUND - 15, 2)
            bend = i in (1, 2, 3)
            add(fa=110 if bend else 40, lean=3 if bend else 0, y=2 if bend else 0, fx=fx)
    elif k == 'coinrain':      # Главный инвестор: дождь монет на отряд
        for i in range(8):
            def fx(L, g, i=i):
                for j, x in enumerate((8, 18, 28, 40, 52)):
                    y = (i * 7 + j * 11) % 52 + 2
                    if i >= 1: coin(L, x, y, i + j)
                if i >= 2: sparkle(L, g['hand'][0], g['hand'][1] - 2, 2)
            add(fa=170 if i >= 1 else 120, lean=-1, fx=fx)
    elif k == 'dice':          # Любитель ставок: бросок костей
        for i in range(8):
            def fx(L, g, i=i):
                if i == 2: dice(L, g['hand'][0] - 2, g['hand'][1] - 5, 3)
                if i >= 3:
                    t = i - 3; x = g['cx'] + 12 + t * 4; y = GROUND - 6 - [8, 11, 5, 1, 0][t]
                    dice(L, x, y, [3, 5, 1, 6, 6][t])
                    if i == 7: sparkle(L, x + 2, y - 3, 2)
            add(fa=[40, 150, 165, 95, 70, 40, 35, 35][i], lean=[0, -1, -1, 2, 1, 0, 0, 0][i], item=None, fx=fx)
    elif k == 'cards':         # Азартный игрок: веер карт летит во врага
        for i in range(8):
            def fx(L, g, i=i):
                if 1 <= i <= 2:
                    for j in range(3): card(L, g['hand'][0] + j * 3 - 2, g['hand'][1] - 8 - j, j % 2 == 0)
                if i >= 3:
                    for j in range(3):
                        card(L, g['cx'] + 12 + (i - 3) * 7 + j, g['sy'] - 2 + j * 6 + (j - 1) * (i - 3), j % 2 == 0)
            add(fa=[40, 120, 160, 95, 80, 60, 40, 35][i], lean=[0, -1, -1, 2, 2, 1, 0, 0][i], item=None, fx=fx)
    elif k == 'luck':          # Везунчик: монета, клевер, искры
        for i in range(8):
            def fx(L, g, i=i):
                x, y = g['head']
                if i >= 2:
                    L.pattern(x - 2, y - 14 - min(i, 5), [' g g ', 'ggGgg', ' gGg ', '  d  '], {'g': C('#40b040'), 'G': C('#a0f080'), 'd': C('#2a6a2a')})
                if i >= 4: sparkle(L, x - 8 + (i % 3) * 8, y - 10 + (i % 2) * 5, 1, C('#a0f080'))
            add(fa=150 if i in (2, 3, 4, 5) else 30, ba=-12, fx=fx, y=-1 if i in (3, 4) else 0)
    elif k == 'offer':         # Перекупщик: достаёт редкий товар из котомки
        for i in range(8):
            def fx(L, g, i=i):
                x, y = g['hand']
                if i >= 3:
                    L.pattern(x - 2, y - 9, [' ww ', ' pp ', 'pPpp', 'pPpp', 'pppp', ' pp '], {'w': C('#d8c8a0'), 'p': C('#8030a0'), 'P': C('#c070e0')})
                if i >= 5: sparkle(L, x + 5, y - 11, 1 + i % 2)
            add(fa=[20, -40, -60, 90, 120, 130, 130, 120][i], ba=-12, item=None, fx=fx)
    elif k == 'bigluck':       # Счастливчик: золотые звёзды вокруг
        for i in range(8):
            def fx(L, g, i=i):
                cx, cy = g['cx'] + 1, g['sy'] + 2
                for j in range(4):
                    a = j * 90 + i * 25; r = 15 + (i % 2)
                    x, y = pol(cx, cy, a, r)
                    sparkle(L, x, y, 1 + (i + j) % 2)
            add(fa=160 if 2 <= i <= 5 else 60, lean=-1 if 2 <= i <= 5 else 0, fx=fx)
    elif k == 'rare':          # Глава гильдии: поднимает драгоценный камень, лучи
        for i in range(8):
            def fx(L, g, i=i):
                x, y = g['hand']
                if i >= 2: item(L, 'gem', x, y - 1, 0, s)
                if i >= 3:
                    for a in range(0, 360, 45):
                        r0, r1 = 6, 6 + min(i - 2, 5)
                        x0, y0 = pol(x, y - 5, a, r0); x1, y1 = pol(x, y - 5, a, r1)
                        L.line(x0, y0, x1, y1, C('#a0f0ff', 200), 1, True)
            add(fa=165 if i >= 2 else 100, lean=-1, item=None, ba=-20, fx=fx)
    elif k == 'goldarmor':     # Богач: золото превращается в броню (золотое сияние)
        for i in range(8):
            def fx(L, g, i=i):
                if 1 <= i <= 3: coin(L, g['cx'] - 6, g['hy'] - 3 - (i - 1) * 5, i)
                if i >= 3:
                    for y in range(g['sy'] - 12, GROUND + 1, 3):
                        L.px(g['cx'] - 13 + (y + i) % 2, y, C('#ffe060', 170), True)
                        L.px(g['cx'] + 14 - (y + i) % 2, y, C('#ffe060', 170), True)
                    sparkle(L, g['cx'], g['sy'] - 15, 1 + i % 2)
            add(fa=10 if i < 3 else 30, ba=-5, fx=fx)
    elif k == 'bribe':         # Подкупщик: бросает кошель врагу (по дуге)
        for i in range(8):
            def fx(L, g, i=i):
                if i >= 3:
                    t = i - 3; x = g['cx'] + 14 + t * 5; y = g['sy'] - 2 - [4, 7, 6, 2, -4][t]
                    item(L, 'pouch', x, y, 0, s)
                    if i == 7: sparkle(L, x + 1, y - 2, 2)
            add(fa=[40, 140, 160, 100, 80, 60, 40, 30][i], lean=[0, -1, -2, 2, 1, 0, 0, 0][i], hide_item=i >= 3, fx=fx)
    elif k == 'treason':       # Тайный советник: шёпот, фиолетовый морок ползёт к врагу
        for i in range(8):
            def fx(L, g, i=i):
                hx, hy_ = g['head']
                for j in range(min(i, 5)):
                    x = hx + 9 + j * 5; y = hy_ + 2 + math.sin(j + i) * 2
                    L.disc(x, y, 1.6 + (j % 2) * 0.8, C('#9a50d0', 210 - j * 25), True)
            add(fa=100, item='scroll', lean=1 if i % 4 < 2 else 2, fx=fx)
    elif k == 'goldhand':      # Толстосум: удар кулаком с кольцами, золотые искры
        for i in range(8):
            def fx(L, g, i=i):
                x, y = g['hand']
                if i in (1, 2): sparkle(L, x, y - 1, 1)
                if i in (4, 5):
                    for a in range(30, 160, 40):
                        coin(L, *pol(x + 4, y, a, 4 + (i - 3) * 4), i)
            add(fa=[30, 50, 60, 60, 92, 90, 60, 30][i], lean=[0, -2, -2, -2, 3, 2, 1, 0][i], x=[0, -2, -2, -2, 3, 2, 1, 0][i], fl=22 if i in (4, 5) else 6, ba=20 if i in (1, 2, 3) else -25, fx=fx)
    elif k == 'goldstrike':    # Денежный мешок: удар мешком сверху, монеты разлетаются
        for i in range(8):
            def fx(L, g, i=i):
                x, y = g['tip']
                if i in (1, 2, 3): sparkle(L, x, y - 5, 1 + i % 2)
                if i >= 5:
                    for j, (dx, dy) in enumerate(((5, -5), (10, -9), (15, -4), (3, -10), (13, -13))):
                        t = i - 4
                        coin(L, x + dx * t / 2, GROUND - 2 + dy * t / 2 + t * t, i + j)
            add(fa=[40, 150, 175, 180, 75, 60, 55, 40][i], lean=[0, -2, -2, -2, 3, 3, 2, 0][i], y=[0, -1, -1, -1, 1, 1, 0, 0][i], x=[0, -1, -1, -1, 2, 2, 1, 0][i], fl=18 if i >= 4 else 6, fx=fx)
    elif k == 'goldfist':      # Золотой барон: заряжает кулак, удар с золотой волной
        for i in range(8):
            def fx(L, g, i=i):
                x, y = g['hand']
                if 1 <= i <= 3:
                    for a in range(0, 360, 45): L.px(*pol(x, y, a + i * 20, 6 - i % 2), C('#ffe060', 220), True)
                if i in (4, 5, 6):
                    r = 4 + (i - 4) * 6
                    for p_ in arc_pts(x + 2, y, r, 20, 160, 10): L.px(*p_, GOLD_L if i < 6 else C('#ffe060', 140), True)
                    if i == 4: sparkle(L, x + 3, y, 3, GOLD_L)
            add(fa=[30, 50, 55, 55, 92, 90, 80, 35][i], lean=[0, -2, -2, -3, 3, 3, 2, 0][i], x=[0, -2, -2, -2, 3, 3, 2, 0][i], ba=20 if i in (1, 2, 3) else -25, fl=22 if i >= 4 else 6, fx=fx)
    else:
        raise ValueError(k)
    return [frame(s, p) for p in F]

ANIMS = [  # name, fps, loop, frames builder
    ('idle', 4, True), ('walk', 8, True), ('attack', 12, False), ('skill', 10, False), ('hurt', 10, False), ('death', 8, False)]

def build_unit(s):
    fr = {
        'idle': [frame(s, p) for p in anim_idle(s)],
        'walk': [frame(s, p) for p in anim_walk(s)],
        'attack': [frame(s, p) for p in anim_attack(s)],
        'skill': skill_frames(s),
        'hurt': [frame(s, p) for p in anim_hurt(s)],
        'death': death_frames(s),
    }
    return fr

def save_unit(s, fr, outdir):
    cols = max(len(v) for v in fr.values())
    sheet = Image.new('RGBA', (cols * FW, len(ANIMS) * FH), (0, 0, 0, 0))
    meta = {'unit': s['name'], 'id': s['id'], 'frame_w': FW, 'frame_h': FH, 'facing': 'right',
            'anchor': {'x': ANCHOR_X, 'y': GROUND, 'note': 'точка между ступнями: ставится в центр гекса'},
            'skill': s.get('skill_name', ''), 'animations': {}}
    for r, (name, fps, loop) in enumerate(ANIMS):
        for c, im in enumerate(fr[name]): sheet.paste(im, (c * FW, r * FH))
        a = {'row': r, 'frames': len(fr[name]), 'fps': fps, 'loop': loop}
        if name == 'attack': a['hit_frame'] = 3
        if name == 'skill': a['effect_frame'] = s.get('effect_frame', 4)
        if name == 'death': a['hold_last'] = True
        meta['animations'][name] = a
    sheet.save(os.path.join(outdir, s['id'] + '.png'))
    json.dump(meta, open(os.path.join(outdir, s['id'] + '.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
    gd = os.path.join(outdir, 'gif'); os.makedirs(gd, exist_ok=True)
    for name, fps, loop in ANIMS:
        ims = [big(im, 3) for im in fr[name]]
        dur = [int(1000 / fps)] * len(ims)
        if not loop: dur[-1] = 700
        ims[0].save(os.path.join(gd, f"{s['id']}_{name}.gif"), save_all=True, append_images=ims[1:], duration=dur, loop=0, disposal=2)
    return sheet

def big(im, k, bg=(236, 230, 214)):
    b = Image.new('RGBA', im.size, bg + (255,)); b = Image.alpha_composite(b, im)
    return b.resize((im.width * k, im.height * k), Image.NEAREST).convert('P', palette=Image.ADAPTIVE)

if __name__ == '__main__':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    branch = sys.argv[1] if len(sys.argv) > 1 else 'merchant'
    mod = __import__('units_' + branch)
    root = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), branch)
    os.makedirs(root, exist_ok=True)
    index = []
    for s in mod.UNITS:
        fr = build_unit(s); save_unit(s, fr, root)
        index.append({'id': s['id'], 'name': s['name'], 'tier': s['tier'], 'line': s['line'], 'skill': s.get('skill_name', ''), 'look': s.get('look', '')})
        print('ok', s['id'])
    json.dump(index, open(os.path.join(root, 'units.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)
