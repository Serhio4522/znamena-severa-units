#!/usr/bin/env python3
"""Animate the jester-branch sprites in the same sheet format as the merchant branch:
8x6 grid of 64x64 frames, rows idle 4 / walk 6 / attack 6 / skill 8 / hurt 3 / death 6, plus JSON.

Sprites are rebuilt from their layers with body parts moved: each layer is tagged as
body, arm_l, arm_r, leg_l or leg_r (by patching the drawing helpers), props near a hand follow it,
and the ink outline is recomputed for every frame, so nothing tears."""
import math, json, os, sys
from PIL import Image
import pxkit
from pxkit import Sprite, MAT, K, W, H, ellipse, poly, limb, capsule, halves, diamonds
import mocker_branch as MB
import magician_branch as GB
import pickpocket_branch as PB
if __name__ == '__main__':                      # unit files do `from anim import *`: reuse this module, never load it twice
    sys.modules.setdefault('anim', sys.modules[__name__])

# ------------------------------------------------------------------ tagging
_orig_add = getattr(Sprite, '_orig_add', Sprite.add); Sprite._orig_add = _orig_add
def _add(self, mat, S, flat=False):
    _orig_add(self, mat, S, flat)
    self.__dict__.setdefault('tags', [])
    while len(self.tags) < len(self.layers) - 1:
        self.tags.append('body')
    self.tags.append(getattr(self, '_tag', 'body'))
    return self
Sprite.add = _add

def _side(x): return 'l' if x < 32 else 'r'

def _wrap(fn, tagger, hand=False):
    def w(s, *a, **k):
        t = tagger(*a, **k); old = getattr(s, '_tag', 'body')
        s._tag = t
        r = fn(s, *a, **k)
        s._tag = old
        if hand:
            s.__dict__.setdefault('hands', {})[t] = a[1][-1]
        return r
    return w

T_ARM = lambda mat, pts, *a, **k: 'arm_' + _side(pts[0][0])
T_LEG = lambda mat, pts, *a, **k: 'leg_' + _side(pts[0][0])
T_FOOT = lambda mat, x, y, d, *a, **k: 'leg_' + _side(x)
if not hasattr(pxkit, '_raw'):
    pxkit._raw = (pxkit.arm, pxkit.leg, pxkit.shoe, pxkit.boot)
_arm, _leg, _shoe, _boot = pxkit._raw
for M in (pxkit, MB, GB, PB):
    M.arm = _wrap(_arm, T_ARM, hand=True); M.leg = _wrap(_leg, T_LEG)
    M.shoe = _wrap(_shoe, T_FOOT); M.boot = _wrap(_boot, T_FOOT)

TAGS = ('body', 'arm_l', 'arm_r', 'leg_l', 'leg_r')


def attach_props(s):
    """untagged small layers touching a hand go with that arm"""
    s.__dict__.setdefault('tags', ['body'] * len(s.layers))
    while len(s.tags) < len(s.layers):
        s.tags.append('body')
    hands = getattr(s, 'hands', {})
    for i, ((mat, S, flat), tag) in enumerate(zip(s.layers, s.tags)):
        if tag != 'body' or not S:
            continue
        P = [p for p in S if 0 <= p[0] < W and 0 <= p[1] < H]
        if not P or len(P) > 420 or max(p[1] for p in P) >= 58 or max(p[0] for p in P) - min(p[0] for p in P) > 18:
            continue
        cx = sum(p[0] for p in P) / len(P); cy = sum(p[1] for p in P) / len(P)
        if math.hypot(cx - 33, cy - 24) < 9 or math.hypot(cx - 32, cy - 41) < 8:
            continue
        best = None
        for t, (hx, hy) in hands.items():
            d = min(math.hypot(x - hx, y - hy) for x, y in P)
            if d <= 3.6 and (best is None or d < best[0]):
                best = (d, t)
        if best:
            s.tags[i] = best[1]


def owner_map(s, offs):
    owner = {}
    for i, ((mat, S, flat), tag) in enumerate(zip(s.layers, s.tags)):
        dx, dy = offs(tag)
        for (x, y) in S:
            p = (x + dx, y + dy)
            if 0 <= p[0] < W and 0 <= p[1] < H:
                owner[p] = i
    return owner


def render(s, pose):
    """pose: dict with 'body' (dx,dy) for body+arms, and per-part extra offsets"""
    B = pose.get('body', (0, 0))
    def offs(tag):
        o = pose.get(tag, (0, 0))
        if tag.startswith('leg'):
            return o
        return (B[0] + o[0], B[1] + o[1]) if tag != 'body' else B
    if not hasattr(s, '_base_owner'):
        s._base_owner = owner_map(s, lambda t: (0, 0))
    owner = owner_map(s, offs)
    parts = {}
    for p, i in owner.items():
        parts.setdefault(i, set()).add(p)
    img = Image.new('RGBA', (W, H), (0, 0, 0, 0)); px = img.load()
    for (x, y), i in owner.items():
        mat, S, flat = s.layers[i]
        m = mat(x - offs(s.tags[i])[0], y - offs(s.tags[i])[1]) if callable(mat) else mat
        dark, base, light = MAT[m]; c = base
        if not flat:
            part = parts[i]
            if (x + 1, y) not in part or (x, y + 1) not in part:
                c = dark
            elif (x, y - 1) not in part or ((x - 1, y) not in part and (x - 1, y - 1) not in part):
                c = light
        px[x, y] = c + (255,)
    for mat, pts, shade in s.dotq:
        for p in pts:
            i = s._base_owner.get(tuple(p))
            dx, dy = offs(s.tags[i]) if i is not None else B
            q = (p[0] + dx, p[1] + dy)
            if 0 <= q[0] < W and 0 <= q[1] < H:
                px[q] = MAT[mat][shade] + (255,)
    filled = {(x, y) for x in range(W) for y in range(H) if px[x, y][3]}
    for x in range(W):
        for y in range(H):
            if (x, y) not in filled and any((x + a, y + b) in filled for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                px[x, y] = K + (255,)
    for mat, pts in s.post:
        for p in pts:
            near = [s._base_owner.get((p[0] + a, p[1] + b)) for a in (-1, 0, 1) for b in (-1, 0, 1)]
            near = [i for i in near if i is not None]
            dx, dy = offs(s.tags[near[0]]) if near else B
            q = (p[0] + dx, p[1] + dy)
            if 0 <= q[0] < W and 0 <= q[1] < H:
                px[q] = MAT[mat][1] + (255,)
    return img


# ------------------------------------------------------------------ image helpers
def blank(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))

def over(*imgs):
    out = blank()
    for im in imgs:
        if im is not None:
            out.alpha_composite(im)
    return out

def move(img, dx, dy):
    if (dx, dy) == (0, 0):
        return img.copy()
    out = blank(); out.paste(img, (dx, dy), img)
    return out

def tint(img, rgb, k, alpha=1.0):
    out = img.copy(); p = out.load()
    for x in range(W):
        for y in range(H):
            r, g, b, a = p[x, y]
            if a:
                p[x, y] = (int(r + (rgb[0] - r) * k), int(g + (rgb[1] - g) * k), int(b + (rgb[2] - b) * k), int(a * alpha))
    return out

def fade(img, alpha):
    out = img.copy(); p = out.load()
    for x in range(W):
        for y in range(H):
            r, g, b, a = p[x, y]
            if a:
                p[x, y] = (r, g, b, int(a * alpha))
    return out

def squash(img, k):
    bb = img.getbbox()
    if not bb:
        return img
    crop = img.crop(bb); w, h = crop.size; nh = max(1, round(h * k))
    out = blank(); out.alpha_composite(crop.resize((w, nh), Image.NEAREST), (bb[0], bb[3] - nh))
    return out

def rotated(img, quarter, ground=61, cx=32):
    """exact quarter-turn rotation (no jaggies), placed on the ground"""
    bb = img.getbbox(); crop = img.crop(bb)
    for _ in range(quarter % 4):
        crop = crop.transpose(Image.ROTATE_90)
    w, h = crop.size; out = blank()
    out.alpha_composite(crop, (max(0, min(W - w, cx - w // 2)), max(0, ground - h)))
    return out

def fx(draw):
    s = Sprite(); s.tags = []
    draw(s)
    return s.build()


# ------------------------------------------------------------------ effects
def p_card(s, x, y): PB.card(s, x, y, 'red', 4, 6)
def p_ball(s, x, y): pxkit.ball(s, 'red', x, y, 3)
def p_bball(s, x, y): pxkit.ball(s, 'blue', x, y, 3.2)
def p_pie(s, x, y):
    s.add('tan', ellipse(x, y + 1, 4.5, 2.2)); s.add('white', ellipse(x, y - .5, 3.8, 2.2)); s.add('red', ellipse(x + .5, y - 2.5, 1.2))
def p_knife(s, x, y): GB.knife(s, x - 4, y, 1, 0, 8)
def p_kunai(s, x, y): GB.big_knife(s, x - 5, y, 1, 0, 10)
def p_fire(s, x, y):
    s.add('red', ellipse(x - 3, y, 3, 2) | ellipse(x, y, 3.3), flat=True); s.add('orange', ellipse(x, y, 2.4), flat=True); s.add('yel', ellipse(x + .5, y, 1.2), flat=True)
def p_bomb(s, x, y):
    s.add('red', poly([(x - 4, y - 1.5), (x + 3, y - 1.5), (x + 3, y + 1.5), (x - 4, y + 1.5)])); s.add('gold', poly([(x + 3, y - 1.5), (x + 4.5, y - 1.5), (x + 4.5, y + 1.5), (x + 3, y + 1.5)]))
    s.thin('glow', [(x - 5, y - 1), (x - 6, y - 2), (x - 7, y - 1)])
def p_spark(s, x, y):
    s.add('teal', ellipse(x, y, 2.6), flat=True); s.add('white', ellipse(x, y, 1.2), flat=True); s.thin('white', [(x - 4, y), (x - 6, y + 1)])
def p_coin(s, x, y): PB.coin(s, x, y, 1.9)


# ---------------- spinning projectiles (angle in radians) ----------------
def rot_pts(x, y, pts, ang):
    c, s_ = math.cos(ang), math.sin(ang)
    return [(x + px_ * c - py_ * s_, y + px_ * s_ + py_ * c) for px_, py_ in pts]

def spin_card(s, x, y, ang, face='red', w=4, h=6):
    s.add('white', poly(rot_pts(x, y, [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], ang)), flat=True)
    s.dots(face, [(round(x), round(y))], 1)

def spin_club(s, x, y, ang, L=11):
    """juggling club: white body, red stripe, knob; L = full length"""
    a = rot_pts(x, y, [(-L / 2, 0), (L / 2, 0)], ang)
    s.add('white', capsule(a[0][0], a[0][1], a[1][0], a[1][1], 1.2, 2.8))
    m = rot_pts(x, y, [(L * .05, 0)], ang)[0]
    s.add('red', ellipse(m[0], m[1], 1.4))
    k = rot_pts(x, y, [(-L / 2 - .8, 0)], ang)[0]
    s.add('red', ellipse(k[0], k[1], 1.3))

def spin_knife(s, x, y, ang, L=9):
    GB.big_knife(s, x - math.cos(ang) * L / 2, y - math.sin(ang) * L / 2, math.cos(ang), math.sin(ang), L)

PROJ = dict(card=p_card, ball=p_ball, bball=p_bball, pie=p_pie, knife=p_knife, kunai=p_kunai, fire=p_fire, bomb=p_bomb, spark=p_spark, coin=p_coin)


def impact(x, y, big=False):
    def d(s):
        r = 6 if big else 4
        pts_w = [(x + round(r * math.cos(a * math.pi / 4)), y + round(r * math.sin(a * math.pi / 4))) for a in range(8)]
        pts_y = [(x + round(r * .5 * math.cos(a * math.pi / 4 + .4)), y + round(r * .5 * math.sin(a * math.pi / 4 + .4))) for a in range(8)]
        s.thin('white', pts_w); s.thin('glow', pts_y + [(x, y)])
    return fx(d)

def slash(cx, cy, r, a0, a1, mat='white'):
    def d(s):
        pts = [(round(cx + r * math.cos(a)), round(cy + r * math.sin(a))) for a in [a0 + (a1 - a0) * i / 24 for i in range(25)]]
        s.thin(mat, pts); s.thin('silver', [(round(cx + (r - 1) * math.cos(a)), round(cy + (r - 1) * math.sin(a))) for a in [a0 + (a1 - a0) * i / 24 for i in range(3, 22)]])
    return fx(d)

def dagger_at(hx, hy, ang=-0.5):
    return fx(lambda s: GB.knife(s, hx + 1, hy, math.cos(ang), math.sin(ang), 8))

def bubble(x, y, mark='!', col='red'):
    def d(s):
        s.add('white', ellipse(x, y, 6.5, 5) | poly([(x - 3, y + 3), (x - 1, y + 3), (x - 5, y + 8)]))
        if mark == '!':
            s.add(col, poly([(x - .8, y - 3), (x + .8, y - 3), (x + .6, y + .8), (x - .6, y + .8)]), flat=True); s.add(col, ellipse(x, y + 2.4, .9), flat=True)
        else:
            s.dots(col, [(x - 3, y), (x, y), (x + 3, y)], 1)
    return fx(d)

def ring(cx, cy, r, mat='white', step=2):
    return fx(lambda s: s.thin(mat, [(round(cx + r * math.cos(a / 10)), round(cy + r * math.sin(a / 10))) for a in range(0, 63, step)]))

def ghosts(img, offs, tint_rgb=(150, 200, 255), alpha=.45):
    out = blank()
    for dx in offs:
        out.alpha_composite(move(tint(img, tint_rgb, .55, alpha), dx, 0))
    return out

def shards(x, y, k, mat='blue'):
    def d(s):
        for i, a in enumerate(range(0, 360, 60)):
            r = 2 + k * 4; ax = math.radians(a + 15)
            px_, py_ = x + r * math.cos(ax), y + r * math.sin(ax)
            s.add(mat, poly([(px_, py_ - 2), (px_ + 1.5, py_), (px_, py_ + 2), (px_ - 1.5, py_)]), flat=True)
    return fx(d)

def shield_icon(x, y, cracked=False):
    def d(s):
        s.add('blue', poly([(x - 5, y - 6), (x + 5, y - 6), (x + 5, y + 1), (x, y + 6), (x - 5, y + 1)]))
        s.add('white', poly([(x - 1, y - 5), (x + 1, y - 5), (x + 1, y + 4), (x - 1, y + 4)]))
        if cracked:
            s.thin('black', [(x - 3, y - 6), (x - 1, y - 3), (x - 2, y), (x + 1, y + 2), (x, y + 5)])
    return fx(d)

def clock_icon(x, y, k):
    def d(s):
        s.add('gold', ellipse(x, y, 6)); s.add('white', ellipse(x, y, 4.6))
        a = k * math.pi / 2 - math.pi / 2
        s.thin('black', [(x, y), (round(x + 3 * math.cos(a)), round(y + 3 * math.sin(a))), (round(x + 2 * math.cos(a)), round(y + 2 * math.sin(a)))])
        s.thin('red', [(x, y - 1), (x, y - 2)])
    return fx(d)


# ------------------------------------------------------------------ the six animations
def anim_idle(u):
    s = u.s
    return [u.frame({'body': (0, dy)}) for dy in (0, 0, 1, 1)]

def anim_walk(u):
    fr = []
    for k in range(6):
        ph = math.sin(k / 6 * 2 * math.pi)
        L = round(2 * ph)
        fr.append(u.frame({'body': (0, -1 if k in (1, 4) else 0),
                           'leg_l': (L, -max(0, L)), 'leg_r': (-L, -max(0, -L)),
                           'arm_l': (-round(ph), 0), 'arm_r': (round(ph), 0)}))
    return fr

def anim_attack(u):
    hx, hy = u.hand
    kind, proj = u.attack
    if kind == 'throw':
        poses = [{'body': (-1, 0), 'arm_r': (-2, -1)}, {'body': (-1, 0), 'arm_r': (-3, -2)}, {'body': (1, 0), 'arm_r': (2, 0)},
                 {'body': (2, 0), 'arm_r': (3, 0)}, {'body': (1, 0), 'arm_r': (1, 0)}, {}]
        fr = [u.frame(p) for p in poses]
        path = [None, None, (hx + 6, hy - 1), (min(58, hx + 16), hy - 2), (61, hy - 1), None]
        for i, pt in enumerate(path):
            if pt:
                fr[i] = over(fr[i], fx(lambda s, pt=pt: PROJ[proj](s, round(pt[0]), round(pt[1]))))
        fr[4] = over(fr[4], impact(60, hy - 1))
        return fr
    if kind == 'lunge':
        offs = [(-1, 0), (-2, 1), (2, 0), (4, 0), (2, 0), (0, 0)]
        fr = [u.frame({'body': o, 'leg_l': (o[0] // 2, 0), 'leg_r': (o[0], 0)}) for o in offs]
        fr[3] = over(fr[3], impact(58, 36, True))
        return fr
    # melee: swing the weapon in the right hand, optional dagger drawn from the belt
    poses = [{'body': (-1, 0), 'arm_r': (-2, -1)}, {'body': (-1, 0), 'arm_r': (-2, -3)}, {'body': (1, 0), 'arm_r': (2, -1)},
             {'body': (2, 0), 'arm_r': (3, 1)}, {'body': (1, 0), 'arm_r': (1, 0)}, {}]
    fr = []
    for i, p in enumerate(poses):
        im = u.frame(p)
        if proj == 'dagger' and 1 <= i <= 4:
            b = p.get('body', (0, 0)); a = p.get('arm_r', (0, 0))
            im = over(im, dagger_at(hx + b[0] + a[0], hy + b[1] + a[1], [-1.2, -1.0, -0.3, 0.1][i - 1]))
        fr.append(im)
    fr[3] = over(fr[3], slash(hx + 2, hy - 2, 11, -1.4, 1.0), impact(min(60, hx + 13), hy, False))
    return fr

def anim_hurt(u):
    base = u.bare({}); g = lambda im: over(u.ground, im)
    return [g(tint(move(base, -1, 0), (255, 255, 255), .75)), g(tint(move(base, -2, 0), (230, 40, 50), .4)), g(move(base, -1, 0))]

def anim_death(u):
    base = u.bare({})
    lying = rotated(base, 1)
    g = lambda im: over(u.ground, im)
    return [g(tint(base, (255, 255, 255), .7)), g(squash(move(base, -1, 0), .9)), g(squash(move(base, -1, 0), .78)),
            g(move(lying, 0, -2)), g(lying), g(tint(lying, (40, 40, 60), .25))]


# ---------------- skills ----------------
def sk_pose(u, k):
    """charge up 0-3, big effect 4, settle 5-7"""
    lift = [0, -1, -2, -2, -3, -1, 0, 0][k]
    return u.frame({'arm_l': (0, lift), 'arm_r': (0, lift), 'body': (0, 1 if k in (2, 3) else 0)})

def glow_dots(k, mat='glow'):
    return fx(lambda s: [GB.sparkle(s, round(32 + 20 * math.cos(a + k)), round(34 + 22 * math.sin(a + k)), mat) for a in (0, 2.1, 4.2)])

def skill_frames(u):
    kind, arg = u.skill
    hx, hy = u.hand
    fr = []
    for k in range(8):
        im = sk_pose(u, k)
        e = []
        if kind == 'taunt':
            if 1 <= k <= 6:
                e.append(bubble(52, 9 - (1 if k == 4 else 0), '!' if k >= 3 else '.', 'red'))
            if k == 4:
                e.append(fx(lambda s: [s.thin('red', [(x, y) for x in range(44, 63, 2)]) for y in (24, 30, 36)]))
        elif kind == 'dodge':
            dx = [0, -2, -5, -6, -6, -4, -2, 0][k]
            im = move(u.frame({}), dx, 0)
            if 2 <= k <= 5:
                im = over(ghosts(u.frame({}), [0], (255, 255, 255), .35), im)
        elif kind == 'dispel':
            e.append(shield_icon(56, 24, k >= 3) if k <= 4 else shards(56, 24, (k - 4) / 3))
        elif kind == 'counter':
            e.append(ring(32, 36, 22 - abs(4 - k), 'teal' if k != 4 else 'white'))
            if k == 4:
                e.append(impact(58, 34, True))
        elif kind == 'echo':
            for r in range(3):
                rr = (k * 4 + r * 9) % 30
                if rr > 3:
                    e.append(fx(lambda s, rr=rr: s.thin('lav', [(round(hx + rr * math.cos(a / 8)), round(hy + rr * math.sin(a / 8))) for a in range(-8, 9)])))
        elif kind == 'puppet':
            if k >= 2:
                e.append(fx(lambda s: s.thin('purple', [(x, round(hy - 6 + 3 * math.sin(x / 3 + k))) for x in range(hx, 64)] +
                                                [(x, round(hy + 2 + 3 * math.sin(x / 3 + k + 1.5))) for x in range(hx, 64)])))
            if k == 4:
                e.append(fx(lambda s: s.thin('purple', [(round(58 + r * math.cos(a)), round(30 + r * math.sin(a))) for r, a in [(t / 4, t / 2) for t in range(20)]])))
        elif kind == 'swap':
            if k in (2, 3, 4):
                im = fade(im, [1, .5, 0][k - 2]) if k < 4 else blank()
            if k == 5:
                im = fade(im, .5)
            if 2 <= k <= 6:
                e.append(fx(lambda s: [GB.smoke(s, x, y, 3.5) for x, y in ((22, 50), (42, 50), (32, 40), (32, 58))]))
        elif kind == 'illusion':
            n = arg
            offs = [-12, 12, -22, 22][:n]
            a = [0, .1, .2, .3, .5, .45, .45, .4][k]
            im = over(ghosts(u.frame({}), offs, (170, 160, 255), a), im)
            if k == 4:
                e.append(fx(lambda s: [GB.sparkle(s, 32 + o, 14, 'white') for o in offs]))
        elif kind in ('fan', 'ring'):
            n = arg
            if k >= 4:
                t = (k - 4) * 7 + 6
                if kind == 'fan':
                    angs = [0] if n == 1 else [-.35, 0, .35][:n]
                    for a in angs:
                        e.append(fx(lambda s, a=a: GB.big_knife(s, round(hx + t * math.cos(a)), round(hy + t * math.sin(a)), math.cos(a), math.sin(a), 9)))
                else:
                    for a in range(6):
                        ax = a * math.pi / 3
                        e.append(fx(lambda s, ax=ax: GB.big_knife(s, round(32 + t * math.cos(ax)), round(34 + t * math.sin(ax)), math.cos(ax), math.sin(ax), 8)))
        elif kind == 'cone':
            if 3 <= k <= 6:
                L = [10, 20, 22, 14][k - 3]
                e.append(fx(lambda s, L=L: GB.fire_cone(s, 41, 29, L, 3 + L // 3)))
        elif kind == 'salvo':
            if 1 <= k <= 3:
                e.append(fx(lambda s: [p_bomb(s, hx + 2 + i * 3, hy - 4 - k * 5) for i in range(2)]))
            if k >= 4:
                r = [5, 8, 9, 6][k - 4]
                e.append(fx(lambda s, r=r: (GB.burst(s, 14, 10, r, ('red', 'glow', 'white')), GB.burst(s, 50, 7, r - 1, ('blue', 'white', 'glow')))))
        elif kind == 'steal':
            if k <= 4:
                x = round(62 - (62 - hx) * k / 4); y = round(hy - 8 + (8 * k / 4))
                e.append(fx(lambda s, x=x, y=y: (PROJ[arg](s, x, y) if arg in PROJ else PB.potion(s, x, y, arg))))
                e.append(fx(lambda s, x=x, y=y: s.thin('glow', [(x + 4, y), (x + 6, y + 1), (x + 8, y)])))
            if k == 4:
                e.append(impact(hx, hy - 3))
        elif kind == 'jump':
            dy = [0, 2, -6, -12, -14, -10, -4, 0][k]
            im = over(u.ground, squash(u.bare({}), .88) if k in (1, 7) else move(u.bare({'arm_l': (0, -2), 'arm_r': (0, -2)}), 0, dy))
            if k in (3, 4, 5):
                e.append(fx(lambda s: s.add('black', ellipse(32, 61, 8 - abs(4 - k), 1.4), flat=True)))
        elif kind == 'flip':
            dy = [0, 2, -8, -12, -12, -8, -2, 0][k]
            base = u.bare({})
            if k in (1, 7):
                im = over(u.ground, squash(base, .88))
            elif 2 <= k <= 5:
                im = over(u.ground, move(rotated(base, [3, 2, 1, 0][k - 2], 61), 0, dy))
            if k == 4:
                e.append(slash(40, 34 + dy, 14, -1.2, 1.2))
        elif kind == 'shield_break':
            e.append(shield_icon(55, 30, k >= 3) if k <= 3 else shards(55, 30, (k - 3) / 3))
            if k == 4:
                e.append(impact(55, 30, True))
        elif kind == 'gold':
            for i in range(6):
                x = 8 + i * 10; y = (k * 6 + i * 11) % 44 + 4
                e.append(fx(lambda s, x=x, y=y: PB.coin(s, x, y, 1.8)))
            if k == 4:
                e.append(ring(32, 34, 24, 'glow'))
        elif kind == 'time':
            if k >= 1:
                e.append(clock_icon(54, 10, k))
            if k == 4:
                e.append(fx(lambda s: [PB.card(s, 40 + i * 6, 22 - i * 2, 'red' if i % 2 else 'black', 4, 6) for i in range(3)]))
        elif kind == 'toss':     # street jester: ball up and back down
            y = [hy - 6, hy - 12, hy - 20, hy - 26, hy - 28, hy - 22, hy - 14, hy - 6][k]
            e.append(fx(lambda s, y=y: pxkit.ball(s, 'blue', hx, max(4, y), 3.2)))
            if k == 4:
                e.append(fx(lambda s: [GB.sparkle(s, hx + d, 4, 'white') for d in (-6, 6)]))
        if k in (2, 3, 4) and kind not in ('swap', 'jump', 'flip', 'dodge'):
            e.append(glow_dots(k))
        fr.append(over(im, *e))
    return fr


# ------------------------------------------------------------------ units
class Unit:
    def __init__(self, uid, name, skill_name, build, attack, skill, ghost=None):
        self.uid, self.name, self.skill_name = uid, name, skill_name
        self.attack, self.skill, self.ghost = attack, skill, ghost
        self.s = build()
        if hasattr(self.s, 'fn'):                  # Ghosted: animate the base, add doubles to every frame
            g = self.s; self.ghost = (g.offsets, g.tint, g.alpha, g.main_shift); self.s = g.fn()
        attach_props(self.s)
        # ground details (rope, shadow) stay on the ground: never moved or rotated with the unit
        gp = [(m, P) for m, P in self.s.post if P and min(p[1] for p in P) >= 59]
        self.s.post = [(m, P) for m, P in self.s.post if not (P and min(p[1] for p in P) >= 59)]
        keep = [i for i, (m, S, f) in enumerate(self.s.layers) if not (S and min(p[1] for p in S) >= 59 and not self.s.tags[i].startswith('leg'))]
        gl = [self.s.layers[i] for i in range(len(self.s.layers)) if i not in keep]
        self.s.layers = [self.s.layers[i] for i in keep]; self.s.tags = [self.s.tags[i] for i in keep]
        g = Sprite(); g.tags = []
        for m, S, f in gl:
            g.add(m, S, f)
        for m, P in gp:
            g.thin(m, P)
        self.ground = g.build() if (gl or gp) else None
        self.hand = tuple(round(v) for v in getattr(self.s, 'hands', {}).get('arm_r', (46, 36)))
        self.shift = getattr(self.s, 'shift', 0)

    def frame(self, pose):
        return over(self.ground, self.bare(pose))

    def bare(self, pose):
        im = render(self.s, pose)
        if self.shift:
            im = move(im, self.shift, 0)
        if self.ghost:
            offs, t, a, ms = self.ghost
            im = over(ghosts(im, offs, t, a * .9), move(im, ms, 0))
        return im


def provoc():
    s = MB.provoc_2(); s.fx = None; s.shift = 0
    s.layers = [(m, {(x - 3, y) for x, y in S}, f) for m, S, f in s.layers]
    s.dotq = [(m, [(x - 3, y) for x, y in P], sh) for m, P, sh in s.dotq]
    s.post = [(m, [(x - 3, y) for x, y in P]) for m, P in s.post]
    s.hands = {k: (v[0] - 3, v[1]) for k, v in s.hands.items()}
    s._tag = 'arm_r'; MB.rod(s, 'silver', 52, 37.5, 62, 37.5); s._tag = 'body'
    return s


def street_b():
    """Уличный шут, вариант B (Хитрец на одной ноге), перенесён из jester2.py на общий набор."""
    s = Sprite(); cx = 31
    pxkit.leg(s, 'grn', [(27, 46), (27, 53), (27, 58)], (3.4, 3.0)); pxkit.shoe(s, 'grn', 27, 61, -1)
    pxkit.leg(s, 'yel', [(36, 46), (44, 49), (46, 53)], (3.4, 3.0)); pxkit.shoe(s, 'yel', 45, 56.5, 1)
    s._tag = 'leg_r'; pxkit.ball(s, 'red', 54, 50); s._tag = 'body'
    s.add(halves(cx, 'grn', 'yel'), poly([(22, 42), (40, 42), (40, 48), (22, 48)]))
    s.add('skin', poly([(22.5, 33), (39.5, 33), (39, 42.5), (23, 42.5)]))
    pxkit.arm(s, 'skin', [(23, 35), (16, 37), (9, 35)], 'skin', r=(2.7, 2.3), hr=2.6)
    pxkit.arm(s, 'skin', [(39, 35), (46, 31), (48, 24)], 'skin', r=(2.7, 2.3), hr=2.5)
    s._tag = 'arm_r'; s.add('skin', capsule(48.5, 19, 48.5, 16, .8)); pxkit.ball(s, 'blue', 48.5, 12, 3.4); s._tag = 'body'
    cy = 19
    s.add(halves(cx, 'grn', 'yel'), ellipse(cx, cy, 12, 12) | poly([(cx - 10, cy + 5), (cx + 10, cy + 5), (cx + 12, cy + 11), (cx - 12, cy + 11)]))
    s.add('grn', limb([(cx - 4, cy - 10), (cx - 11, cy - 14), (cx - 16, cy - 10)], 3.0, 1.4))
    s.add('gold', ellipse(cx - 16.5, cy - 8, 2.1))
    s.add('skin', ellipse(cx + 1, cy + 4, 8, 7.5))
    s.add('hair', poly([(cx - 7, cy + 1), (cx - 5, cy - 3), (cx + 1, cy - 4), (cx + 7, cy - 3), (cx + 8.5, cy + 1),
                        (cx + 6, cy - .5), (cx + 4, cy + 1.5), (cx + 1.5, cy - .5), (cx - 1, cy + 1.5), (cx - 3.5, cy - .5)]))
    x0 = cx - 10; step = 4
    for i in range(5):
        a = x0 + i * step
        s.add('yel' if i % 2 else 'grn', poly([(a, 30), (a + step, 30), (a + step / 2, 35)]))
    s.dots('skin', [(27, 37), (28, 37), (34, 37), (35, 37), (31, 39), (31, 40)], 0)
    ex, ey = cx, cy + 4
    s.dots('eye', [(ex - 4, ey), (ex - 4, ey + 1), (ex + 2, ey + 1), (ex + 3, ey + 1), (ex + 4, ey + 1)])
    s.dots('red', [(ex - 5, ey + 3), (ex + 5, ey + 3)], 2)
    s.dots('mouth', [(ex - 2, ey + 5), (ex - 1, ey + 5), (ex, ey + 5), (ex + 1, ey + 5), (ex + 2, ey + 4), (ex - 3, ey + 4), (ex - 1, ey + 6), (ex, ey + 6)])
    s.dots('shine', [(ex - 1, ey + 5), (ex, ey + 5), (47, 10), (53, 52)])
    return s


def pick(mod, name, k):
    for nm, tier, par, sk, refs, vars_ in mod.UNITS:
        if nm == name:
            for kk, lab, fn in vars_:
                if kk == k:
                    return fn
    raise KeyError((name, k))


UNITS = [
    # uid, name, skill, builder, attack (kind, projectile/weapon), skill effect
    ('ulichny_shut', 'Уличный шут', 'Без навыка (жонглирует)', street_b, ('throw', 'bball'), ('toss', None)),
    ('nasmeshnik', 'Насмешник', 'Насмешка', pick(MB, 'Насмешник', '1'), ('lunge', None), ('taunt', None)),
    ('skomorokh', 'Скоморох', 'Кривляние', pick(MB, 'Скоморох', '1'), ('throw', 'ball'), ('dodge', None)),
    ('provokator', 'Провокатор', 'Провокация', provoc, ('melee', None), ('taunt', None)),
    ('korolevsky_shut', 'Королевский шут', 'Правда в лицо', pick(MB, 'Королевский шут', '1'), ('melee', None), ('dispel', None)),
    ('zadira', 'Задира', 'Ответ на удар', pick(MB, 'Задира', '1'), ('throw', 'pie'), ('counter', None)),
    ('zuboskal', 'Зубоскал', 'Злая шутка', pick(MB, 'Зубоскал', '1'), ('throw', 'pie'), ('dodge', None)),
    ('peresmeshnik', 'Пересмешник', 'Передразнить', pick(MB, 'Пересмешник', '1'), ('melee', 'dagger'), ('echo', None)),
    ('chrevoveshchatel', 'Чревовещатель', 'Ложный приказ', pick(MB, 'Чревовещатель', '2'), ('lunge', None), ('puppet', None)),
    ('kukolnik', 'Кукольник', 'Марионетка', pick(MB, 'Кукольник', '3'), ('lunge', None), ('puppet', None)),
    ('fokusnik', 'Фокусник', 'Подмена', pick(GB, 'Фокусник', '1'), ('throw', 'card'), ('swap', None)),
    ('illyuzionist', 'Иллюзионист', 'Двойник', pick(GB, 'Иллюзионист', '2'), ('throw', 'card'), ('illusion', 1)),
    ('fantom', 'Фантом', 'Два двойника', pick(GB, 'Фантом', '1'), ('throw', 'card'), ('illusion', 2)),
    ('master_mirazhey', 'Мастер миражей', 'Мираж', pick(GB, 'Мастер миражей', '1'), ('throw', 'spark'), ('illusion', 4)),
    ('naperstochnik', 'Напёрсточник', 'Кручу-верчу', pick(GB, 'Напёрсточник', '1'), ('throw', 'ball'), ('swap', None)),
    ('zhonglyor', 'Жонглёр', 'Бросок ножа', pick(GB, 'Жонглёр', '1'), ('throw', 'knife'), ('fan', 1)),
    ('zhonglyor_klinkov', 'Жонглёр клинков', 'Веер ножей', pick(GB, 'Жонглёр клинков', '3'), ('throw', 'kunai'), ('fan', 3)),
    ('shtorm_klinkov', 'Шторм клинков', 'Шторм клинков', pick(GB, 'Шторм клинков', '1'), ('throw', 'kunai'), ('ring', 6)),
    ('ogneglotatel', 'Огнеглотатель', 'Огненный плевок', pick(GB, 'Огнеглотатель', '1'), ('throw', 'fire'), ('cone', None)),
    ('feyerverker', 'Фейерверкер', 'Салют', pick(GB, 'Фейерверкер', '2'), ('throw', 'bomb'), ('salvo', None)),
    ('karmannik', 'Карманник', 'Ловкие руки', pick(PB, 'Карманник', '1'), ('melee', 'dagger'), ('steal', 'coin')),
    ('plut', 'Плут', 'Украсть усиление', pick(PB, 'Плут', '1'), ('melee', 'dagger'), ('steal', 'spark')),
    ('shuler', 'Шулер', 'Краплёная карта', pick(PB, 'Шулер', '1'), ('throw', 'card'), ('time', None)),
    ('korol_shulerov', 'Король шулеров', 'Козырь в рукаве', pick(PB, 'Шулер', '2'), ('throw', 'card'), ('time', None)),
    ('akrobat', 'Акробат', 'Прыжок', pick(PB, 'Акробат', '1'), ('lunge', None), ('jump', None)),
    ('kanatokhodets', 'Канатоходец', 'Сальто', pick(PB, 'Канатоходец', '1'), ('melee', 'dagger'), ('flip', None)),
    ('medvezhatnik', 'Медвежатник', 'Вскрыть замок', pick(PB, 'Медвежатник', '3'), ('melee', 'dagger'), ('shield_break', None)),
    ('master_vor', 'Мастер-вор', 'Обчистить', pick(PB, 'Мастер-вор', '1'), ('melee', 'dagger'), ('steal', 'red')),
    ('korol_vorov', 'Король воров', 'Воровская гильдия', pick(PB, 'Король воров', '3'), ('melee', 'dagger'), ('gold', None)),
]

ROWS = [('idle', 4, 4, True, {}), ('walk', 6, 8, True, {}), ('attack', 6, 12, False, {'hit_frame': 3}),
        ('skill', 8, 10, False, {'effect_frame': 4}), ('hurt', 3, 10, False, {}), ('death', 6, 8, False, {'hold_last': True})]


def override(uid):
    import importlib, importlib.util
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'anim_units', uid + '.py')
    if not os.path.exists(path):
        return None
    spec = importlib.util.spec_from_file_location('anim_units.' + uid, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod


def build_unit(row, out):
    uid, name, skill_name, builder, attack, skill = row
    ov = override(uid)
    if ov and hasattr(ov, 'build'):
        builder = ov.build
    u = Unit(uid, name, skill_name, builder, attack, skill)
    default = {'idle': anim_idle, 'walk': anim_walk, 'attack': anim_attack, 'skill': skill_frames, 'hurt': anim_hurt, 'death': anim_death}
    anims = {a: (getattr(ov, a) if ov and hasattr(ov, a) else f)(u) for a, f in default.items()}
    sheet = Image.new('RGBA', (8 * W, 6 * H), (0, 0, 0, 0))
    meta = {'unit': name, 'id': uid, 'frame_w': W, 'frame_h': H, 'facing': 'right',
            'anchor': {'x': 32, 'y': 61, 'note': 'точка между ступнями: ставится в центр гекса'}, 'skill': skill_name, 'animations': {}}
    os.makedirs(f'{out}/gif', exist_ok=True)
    for r, (a, n, fps, loop, extra) in enumerate(ROWS):
        fr = anims[a]; assert len(fr) == n, (uid, a, len(fr))
        for i, im in enumerate(fr):
            sheet.alpha_composite(im, (i * W, r * H))
        meta['animations'][a] = dict(row=r, frames=n, fps=fps, loop=loop, **extra)
        big = []
        for im in fr:
            bg = Image.new('RGBA', (W, H), (236, 230, 214, 255)); bg.alpha_composite(im)
            big.append(bg.convert('RGB').resize((W * 3, H * 3), Image.NEAREST))
        big[0].save(f'{out}/gif/{uid}_{a}.gif', save_all=True, append_images=big[1:], duration=int(1000 / fps), loop=0)
    sheet.save(f'{out}/{uid}.png')
    json.dump(meta, open(f'{out}/{uid}.json', 'w'), ensure_ascii=False, indent=1)
    return meta


if __name__ == '__main__':
    out = sys.argv[1]; only = sys.argv[2].split(',') if len(sys.argv) > 2 else None
    os.makedirs(out, exist_ok=True)
    for row in UNITS:
        if only and row[0] not in only:
            continue
        build_unit(row, out); print('ok', row[0], flush=True)
