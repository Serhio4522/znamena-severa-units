"""Tiny pixel-art kit for Severa 64x64 field sprites: masks, patterns, top-left light shading, ink outline."""
import math
from PIL import Image

W = H = 64
K = (17, 19, 37)
MAT = {
    'skin':   ((176, 98, 66), (230, 172, 137), (255, 208, 174)),
    'hair':   ((140, 52, 28), (214, 98, 43), (255, 158, 84)),
    'dhair':  ((40, 30, 40), (80, 55, 60), (125, 90, 85)),
    'yel':    ((176, 104, 22), (242, 170, 67), (255, 218, 109)),
    'grn':    ((21, 66, 57), (48, 136, 87), (112, 186, 96)),
    'red':    ((112, 26, 48), (205, 52, 60), (255, 128, 112)),
    'blue':   ((33, 50, 115), (55, 100, 215), (130, 190, 255)),
    'purple': ((60, 33, 100), (120, 66, 196), (186, 140, 255)),
    'teal':   ((9, 84, 86), (29, 170, 160), (150, 240, 210)),
    'white':  ((170, 190, 215), (245, 245, 240), (255, 255, 255)),
    'lav':    ((115, 105, 155), (175, 165, 212), (222, 216, 244)),
    'black':  ((24, 24, 38), (52, 52, 74), (92, 92, 120)),
    'suit':   ((28, 28, 46), (58, 58, 84), (104, 104, 136)),
    'orange': ((176, 60, 20), (240, 122, 40), (255, 196, 96)),
    'navy':   ((22, 30, 72), (40, 58, 130), (86, 118, 200)),
    'smoke':  ((170, 176, 196), (222, 226, 236), (250, 250, 255)),
    'grey':   ((70, 75, 100), (122, 130, 160), (190, 200, 222)),
    'brown':  ((94, 50, 34), (152, 98, 58), (214, 168, 120)),
    'leather':((80, 40, 30), (130, 72, 45), (186, 120, 80)),
    'tan':    ((150, 110, 70), (222, 184, 132), (250, 224, 184)),
    'gold':   ((176, 104, 22), (255, 204, 80), (255, 243, 176)),
    'silver': ((100, 110, 140), (200, 210, 230), (255, 255, 255)),
    'mouth':  ((128, 24, 55),) * 3,
    'tongue': ((236, 89, 52),) * 3,
    'nose':   ((150, 20, 40), (225, 40, 50), (255, 140, 130)),
    'eye':    (K, K, K),
    'shine':  ((255, 255, 255),) * 3,
    'string': ((235, 235, 245),) * 3,
    'glow':   ((255, 236, 140),) * 3,
}


def capsule(x1, y1, x2, y2, r1, r2=None):
    r2 = r1 if r2 is None else r2
    S = set()
    for y in range(H):
        for x in range(W):
            px, py = x + .5, y + .5
            dx, dy = x2 - x1, y2 - y1
            L = dx * dx + dy * dy or 1
            t = max(0, min(1, ((px - x1) * dx + (py - y1) * dy) / L))
            if math.hypot(px - (x1 + t * dx), py - (y1 + t * dy)) <= r1 + (r2 - r1) * t:
                S.add((x, y))
    return S


def limb(pts, r1, r2=None):
    r2 = r1 if r2 is None else r2
    S = set(); n = len(pts) - 1
    for i in range(n):
        a, b = pts[i], pts[i + 1]
        S |= capsule(a[0], a[1], b[0], b[1], r1 + (r2 - r1) * i / n, r1 + (r2 - r1) * (i + 1) / n)
    return S


def ellipse(cx, cy, rx, ry=None):
    ry = rx if ry is None else ry
    return {(x, y) for y in range(H) for x in range(W)
            if ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1}


def poly(pts):
    S = set()
    for y in range(H):
        for x in range(W):
            px, py, inside = x + .5, y + .5, False
            j = len(pts) - 1
            for i in range(len(pts)):
                xi, yi = pts[i]; xj, yj = pts[j]
                if (yi > py) != (yj > py) and px < (xj - xi) * (py - yi) / (yj - yi) + xi:
                    inside = not inside
                j = i
            if inside:
                S.add((x, y))
    return S


def line(x1, y1, x2, y2):
    pts = []; n = int(max(abs(x2 - x1), abs(y2 - y1))) + 1
    for i in range(n + 1):
        t = i / n
        pts.append((int(round(x1 + (x2 - x1) * t)), int(round(y1 + (y2 - y1) * t))))
    return set(pts)


# ---- patterns: callables (x, y) -> material ----
def split(xcut, l, r):
    return lambda x, y: l if x < xcut else r

def diamonds(a, b, size=4, ox=0, oy=0):
    return lambda x, y: a if (((x - ox) + (y - oy)) // size + ((x - ox) - (y - oy) + 400) // size) % 2 == 0 else b

def vstripes(mats, w=2, ox=0):
    return lambda x, y: mats[((x - ox) // w) % len(mats)]

def hstripes(mats, w=2, oy=0):
    return lambda x, y: mats[((y - oy) // w) % len(mats)]

def halves(xcut, left, right):
    """each half can itself be a pattern"""
    f = lambda m, x, y: m(x, y) if callable(m) else m
    return lambda x, y: f(left, x, y) if x < xcut else f(right, x, y)


class Sprite:
    def __init__(self):
        self.layers = []
        self.post = []      # drawn after outline (strings, sparkles)
        self.dotq = []      # drawn after shading, before outline

    def add(self, mat, S, flat=False):
        self.layers.append((mat, set(S), flat)); return self

    def dots(self, mat, pts, shade=1):
        self.dotq.append((mat, list(pts), shade)); return self

    def thin(self, mat, pts):
        self.post.append((mat, list(pts))); return self

    def build(self):
        owner = {}
        for i, (mat, S, flat) in enumerate(self.layers):
            for p in S:
                if 0 <= p[0] < W and 0 <= p[1] < H:
                    owner[p] = i
        parts = {}
        for p, i in owner.items():
            parts.setdefault(i, set()).add(p)
        img = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        px = img.load()
        for (x, y), i in owner.items():
            mat, S, flat = self.layers[i]
            m = mat(x, y) if callable(mat) else mat
            dark, base, light = MAT[m]
            c = base
            if not flat:
                part = parts[i]
                if (x + 1, y) not in part or (x, y + 1) not in part:
                    c = dark
                elif (x, y - 1) not in part or ((x - 1, y) not in part and (x - 1, y - 1) not in part):
                    c = light
            px[x, y] = c + (255,)
        for mat, pts, shade in self.dotq:
            for p in pts:
                if 0 <= p[0] < W and 0 <= p[1] < H:
                    px[p] = MAT[mat][shade] + (255,)
        filled = {(x, y) for x in range(W) for y in range(H) if px[x, y][3]}
        for x in range(W):
            for y in range(H):
                if (x, y) not in filled and any((x + dx, y + dy) in filled for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    px[x, y] = K + (255,)
        if getattr(self, 'shift', 0):
            sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sh.alpha_composite(img, (self.shift, 0)); img = sh; px = img.load()
        for mat, pts in self.post:
            for p in pts:
                if 0 <= p[0] < W and 0 <= p[1] < H:
                    px[p] = MAT[mat][1] + (255,)
        if getattr(self, 'fx', None):
            self.fx(px)
        return img


# ---------------- costume parts ----------------
def shoe(s, mat, x, y, d, curl=True, bell=False):
    """pointed shoe; (x,y) heel bottom, d=+1 toe right, -1 left"""
    S = poly([(x - 2 * d, y), (x - 2 * d, y - 3), (x + 2 * d, y - 3.5), (x + 6 * d, y - 2), (x + 6 * d, y)])
    if curl:
        S |= {(int(x + 6.5 * d), int(y - 3)), (int(x + 6.5 * d), int(y - 4))}
    s.add(mat, S)
    if bell:
        s.add('gold', ellipse(x + 7 * d, y - 5, 1.5))


def boot(s, mat, x, y, d, top=6):
    S = poly([(x - 2.5 * d, y), (x - 2.5 * d, y - top), (x + 2.5 * d, y - top), (x + 2.5 * d, y - 3), (x + 6 * d, y - 2), (x + 6 * d, y)])
    s.add(mat, S)


def leg(s, mat, pts, r=(3.4, 3.0)):
    s.add(mat, limb(pts, r[0], r[1]))


def arm(s, mat, pts, hand='skin', r=(2.8, 2.4), hr=2.6):
    s.add(mat, limb(pts, r[0], r[1]))
    if hand:
        x, y = pts[-1]
        s.add(hand, ellipse(x, y, hr))


def ruff(s, cx, y, w=20, h=4.5):
    """white frilled collar with scalloped rim"""
    S = ellipse(cx, y, w / 2, h)
    n = int(w // 3)
    for i in range(n + 1):
        S |= ellipse(cx - w / 2 + i * w / n, y + h - 1, 1.8)
    s.add('white', S)
    for i in range(n):
        x = int(cx - w / 2 + (i + .5) * w / n)
        s.dots('white', [(x, int(y + 1)), (x, int(y + 2)), (x, int(y + 3))], 0)


def head(s, cx, cy, r=11, paint=False):
    s.add('white' if paint else 'skin', ellipse(cx, cy, r * .72, r * .68))


def cap(s, cx, cy, horns, dome=('grn', 'yel'), band=None, r=11):
    """horns: list of (end_dx, end_dy, mat, mid_dx, mid_dy); each ends in a bell"""
    for hx, hy, mat, mx, my in horns:
        start = (cx + hx * .25, cy - r * .55)
        s.add(mat, limb([start, (cx + mx, cy + my), (cx + hx, cy + hy)], 3.2, 1.4))
    s.add(halves(cx, dome[0], dome[1]) if isinstance(dome, tuple) else dome, ellipse(cx, cy - 2, r, r * .78))
    for hx, hy, mat, mx, my in horns:
        s.add('gold', ellipse(cx + hx + (1 if hx > 0 else -1 if hx < 0 else 0), cy + hy + 1.5, 2.0))
    if band:
        s.add(band, poly([(cx - r, cy + 1), (cx + r, cy + 1), (cx + r, cy + 4), (cx - r, cy + 4)]))


def hood(s, cx, cy, mats=('grn', 'yel'), tip=1, r=12, tipmat=None):
    S = ellipse(cx, cy, r, r) | poly([(cx - r + 2, cy + 5), (cx + r - 2, cy + 5), (cx + r, cy + 11), (cx - r, cy + 11)])
    s.add(halves(cx, mats[0], mats[1]), S)
    if tip:
        tm = tipmat or (mats[1] if tip > 0 else mats[0])
        s.add(tm, limb([(cx + 4 * tip, cy - 10), (cx + 11 * tip, cy - 14), (cx + 16 * tip, cy - 10)], 3.0, 1.4))
        s.add('gold', ellipse(cx + 16.5 * tip, cy - 8, 2.1))


def fringe(s, cx, cy, mat='hair', low=False):
    o = 3 if low else 0
    s.add(mat, poly([(cx - 7, cy + 1 + o), (cx - 5, cy - 3 + o), (cx + 1, cy - 4 + o), (cx + 7, cy - 3 + o), (cx + 8.5, cy + 1 + o),
                     (cx + 6, cy - .5 + o), (cx + 4, cy + 1.5 + o), (cx + 1.5, cy - .5 + o), (cx - 1, cy + 1.5 + o), (cx - 3.5, cy - .5 + o)]))


def eyes(s, ex, ey, kind='open', paint=False):
    if paint:   # clown paint: little blue diamonds over the eyes
        s.dots('blue', [(ex - 3, ey - 2), (ex + 3, ey - 2)], 1)
    if kind == 'wink':
        s.dots('eye', [(ex - 3, ey), (ex - 3, ey + 1), (ex + 2, ey + 1), (ex + 3, ey + 1), (ex + 4, ey + 1)])
    elif kind == 'sly':
        s.dots('eye', [(ex - 4, ey + 1), (ex - 3, ey + 1), (ex - 3, ey), (ex + 3, ey), (ex + 3, ey + 1), (ex + 4, ey + 1)])
        s.dots('shine', [(ex - 2, ey + 1), (ex + 2, ey + 1)])
    else:
        s.dots('eye', [(ex - 3, ey), (ex - 3, ey + 1), (ex + 3, ey), (ex + 3, ey + 1)])
        s.dots('shine', [(ex - 2, ey), (ex + 4, ey)])


def mouth(s, ex, ey, kind='grin'):
    if kind == 'grin':
        s.dots('mouth', [(ex - 3, ey), (ex - 2, ey + 1), (ex - 1, ey + 1), (ex, ey + 1), (ex + 1, ey + 1), (ex + 2, ey + 1), (ex + 3, ey), (ex - 1, ey + 2), (ex, ey + 2)])
        s.dots('shine', [(ex - 1, ey + 1), (ex, ey + 1)])
    elif kind == 'big':     # wide clown laugh
        s.dots('mouth', [(ex - 4, ey - 1), (ex - 3, ey), (ex + 3, ey), (ex + 4, ey - 1)] + [(x, ey + 1) for x in range(ex - 3, ex + 4)] + [(x, ey + 2) for x in range(ex - 2, ex + 3)])
        s.dots('shine', [(x, ey + 1) for x in range(ex - 2, ex + 3)])
        s.dots('tongue', [(ex - 1, ey + 2), (ex, ey + 2)])
    elif kind == 'smirk':
        s.dots('mouth', [(ex - 2, ey + 1), (ex - 1, ey + 1), (ex, ey + 1), (ex + 1, ey + 1), (ex + 2, ey), (ex + 3, ey - 1)])
    elif kind == 'tongue':
        s.dots('mouth', [(x, ey + 1) for x in range(ex - 2, ex + 3)])
        s.dots('tongue', [(ex, ey + 2), (ex + 1, ey + 2), (ex, ey + 3), (ex + 1, ey + 3)])
    elif kind == 'oh':
        s.dots('mouth', [(ex, ey + 1), (ex + 1, ey + 1), (ex, ey + 2), (ex + 1, ey + 2)])


def cheeks(s, ex, ey):
    s.dots('red', [(ex - 5, ey + 3), (ex + 5, ey + 3)], 2)


def ball(s, mat, x, y, r=3.3):
    s.add(mat, ellipse(x, y, r))
    s.dots('shine', [(int(x - r / 2), int(y - r / 2))])


def bells_on(s, pts):
    for x, y in pts:
        s.add('gold', ellipse(x, y, 1.6))
