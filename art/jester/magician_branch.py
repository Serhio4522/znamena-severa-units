#!/usr/bin/env python3
"""Jester branch, line of Фокусник: 3 variants per unit, 64x64."""
from pxkit import *
from PIL import Image
from mocker_branch import (rod, face_std, face_finish, tophat, bowtie, stage_legs, CX)

TORSO = [(22, 34), (42, 34), (43, 44), (41, 49), (23, 49), (21, 44)]


def legs_std(s, lm, rm, shoe_m=None, stance=0, bell=False, curl=True):
    leg(s, lm, [(27, 46), (24 - stance, 52), (23 - stance, 58)])
    leg(s, rm, [(37, 46), (40 + stance, 52), (41 + stance, 58)])
    shoe(s, shoe_m or lm, 23 - stance, 61, -1, curl, bell)
    shoe(s, shoe_m or rm, 41 + stance, 61, 1, curl, bell)


def cape(s, outer, lining='red', w0=20, w1=30, top=33, bot=58):
    cx = 32
    s.add(lining, poly([(cx - w0 / 2, top), (cx + w0 / 2, top), (cx + w1 / 2, bot), (cx - w1 / 2, bot)]))
    s.add(outer, poly([(cx - w0 / 2, top), (cx - w0 / 2 + 4, top), (cx - w1 / 2 + 4, bot), (cx - w1 / 2, bot)]) |
          poly([(cx + w0 / 2 - 4, top), (cx + w0 / 2, top), (cx + w1 / 2, bot), (cx + w1 / 2 - 4, bot)]))


def hair_sides(s, mat='dhair', y=21):
    s.add(mat, ellipse(25, y, 2.3, 3.5) | ellipse(41, y, 2.3, 3.5))


def wand(s, x1, y1, x2, y2):
    rod(s, 'black', x1, y1, x2, y2)
    s.add('white', ellipse(x2, y2, 1.2), flat=True)


def sparkle(s, x, y, mat='glow'):
    s.thin(mat, [(x, y), (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)])


def smoke(s, x, y, r=3.5):
    s.add('smoke', ellipse(x, y, r) | ellipse(x + r * .9, y + 1, r * .8) | ellipse(x - r * .9, y + 1, r * .75))


def knife(s, x, y, dx, dy, L=6):
    n = math.hypot(dx, dy); dx, dy = dx / n, dy / n
    s.add('brown', capsule(x, y, x + dx * 2, y + dy * 2, 0.9), flat=True)
    rod(s, 'silver', x + dx * 2, y + dy * 2, x + dx * L, y + dy * L, 0.8)


def club(s, x, y):
    s.add('white', ellipse(x, y + 1, 2, 3.2) | ellipse(x, y - 3, 1.2, 1.6))
    s.dots('red', [(x - 1, y), (x, y), (x + 1, y)], 1)


def flame(s, x, y, h=7, w=3):
    s.add('red', poly([(x - w, y), (x + w, y), (x + w * .6, y - h * .55), (x, y - h), (x - w * .6, y - h * .55)]), flat=True)
    s.add('orange', poly([(x - w * .6, y), (x + w * .6, y), (x, y - h * .65)]), flat=True)
    s.add('yel', poly([(x - w * .3, y), (x + w * .3, y), (x, y - h * .35)]), flat=True)


def fire_cone(s, x0, y0, L=18, spread=7):
    s.add('red', poly([(x0, y0 - 1), (x0 + L, y0 - spread), (x0 + L + 2, y0), (x0 + L, y0 + spread), (x0, y0 + 1)]), flat=True)
    s.add('orange', poly([(x0, y0 - .5), (x0 + L * .75, y0 - spread * .6), (x0 + L * .8, y0), (x0 + L * .75, y0 + spread * .6), (x0, y0 + .5)]), flat=True)
    s.add('yel', poly([(x0, y0 - .3), (x0 + L * .45, y0 - 2), (x0 + L * .5, y0), (x0 + L * .45, y0 + 2), (x0, y0 + .3)]), flat=True)


def burst(s, x, y, r, mats=('glow', 'red', 'white')):
    pts = {m: [] for m in mats}
    for k in range(12):
        a = k * math.pi / 6
        for i, rr in enumerate((r * .45, r * .75, r)):
            pts[mats[(k + i) % len(mats)]].append((int(round(x + rr * math.cos(a))), int(round(y + rr * math.sin(a)))))
    for m, p in pts.items():
        s.thin(m, p)


class Ghosted:
    """main sprite plus translucent doubles (illusions) shifted sideways"""
    def __init__(self, fn, offsets, tint=(130, 210, 255), alpha=0.5, main_shift=0):
        self.fn, self.offsets, self.tint, self.alpha, self.main_shift = fn, offsets, tint, alpha, main_shift

    def build(self):
        main = self.fn().build()
        out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        for dx in self.offsets:
            g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gp = g.load(); mp = main.load()
            for x in range(W):
                for y in range(H):
                    r, gg, b, a = mp[x, y]
                    if a and 0 <= x + dx < W:
                        lum = (r + gg + b) / 765
                        t = self.tint
                        gp[x + dx, y] = (int(t[0] * (.45 + .55 * lum)), int(t[1] * (.45 + .55 * lum)), int(t[2] * (.45 + .55 * lum)), int(255 * self.alpha))
            out.alpha_composite(g)
        shifted = Image.new('RGBA', (W, H), (0, 0, 0, 0)); shifted.alpha_composite(main, (self.main_shift, 0))
        out.alpha_composite(shifted)
        return out


# ===================== Фокусник (тир 1): подмена =====================
def magician_1():
    """Синий фрак без шляпы на голове: в руке синяя шляпа с кроликом, в другой палочка с искрами."""
    s = Sprite()
    s.add('navy', poly([(21, 40), (27, 40), (24, 55), (19, 53)]) | poly([(37, 40), (43, 40), (45, 53), (40, 55)]))
    legs_std(s, 'navy', 'navy', 'black', curl=False)
    s.add('white', poly([(27, 33), (37, 33), (36, 47), (28, 47)]))
    s.add('blue', poly([(21, 33), (28, 33), (29, 48), (22, 47)]) | poly([(36, 33), (43, 33), (42, 47), (35, 48)]))
    s.dots('gold', [(25, 38), (25, 42), (39, 38), (39, 42)], 1)
    arm(s, 'blue', [(23, 36), (17, 40), (12, 41)], 'white')
    s.add('navy', poly([(5, 38), (17, 38), (15, 47), (7, 47)]) | poly([(4, 37), (18, 37), (18, 39), (4, 39)]))   # upturned blue hat
    s.add('red', poly([(6, 41), (16, 41), (16, 43), (6, 43)]))
    s.add('white', limb([(9, 37), (8, 30)], 1.5) | limb([(13, 37), (14, 30)], 1.5) | ellipse(11, 37, 3, 1.6))   # rabbit
    s.dots('red', [(8, 32), (14, 32)], 2)
    s.dots('eye', [(10, 36), (12, 36)])
    wand(s, 44, 38, 54, 28)
    arm(s, 'blue', [(41, 36), (45, 40), (45, 38)], 'white')
    f = face_std(s, eye='open', mth='grin', x=33, y=23)
    s.add('dhair', ellipse(33, 16.5, 9, 4.2) | ellipse(25, 20, 2.4, 3.6) | ellipse(41, 20, 2.4, 3.6))
    s.add('dhair', limb([(36, 14), (40, 11), (42, 13)], 1.4, 0.9))           # a stylish curl
    face_finish(s, f); bowtie(s, 33, 31, 'blue')
    sparkle(s, 57, 25); sparkle(s, 52, 22, 'white'); sparkle(s, 59, 30, 'white')
    return s


def magician_2():
    """Пуф! Подмена: плащ взмахом, вокруг дым и летящие карты."""
    s = Sprite()
    cape(s, 'navy', 'red', 18, 44, 32, 57)
    legs_std(s, 'suit', 'suit', 'black', stance=2, curl=False)
    s.add('navy', poly(TORSO))
    s.add('gold', {(32, 37), (32, 40), (32, 43)})
    arm(s, 'navy', [(23, 35), (15, 30), (9, 25)], 'white')
    arm(s, 'navy', [(41, 35), (49, 30), (55, 25)], 'white')
    smoke(s, 14, 58, 3.5); smoke(s, 50, 58, 3.5); smoke(s, 32, 60, 3)
    for (x, y) in [(6, 16), (58, 15), (50, 10)]:
        s.add('white', poly([(x - 2, y - 3), (x + 2, y - 3), (x + 2, y + 3), (x - 2, y + 3)]))
        s.dots('red', [(x, y)], 1)
    f = face_std(s, eye='wink', mth='grin', x=33, y=23); hair_sides(s)
    tophat(s, 33, 16, 11, 'gold')
    face_finish(s, f); bowtie(s, 33, 31, 'gold')
    sparkle(s, 20, 12); sparkle(s, 44, 8)
    return s


def magician_3():
    """Уличный фокусник: капюшон шута, плащ в звёздах, волшебная палочка: видно, что вырос из уличного шута."""
    s = Sprite()
    cape(s, 'navy', 'navy', 20, 32, 33, 56)
    legs_std(s, 'grn', 'yel', bell=True)
    s.add(halves(CX, 'grn', 'yel'), poly(TORSO))
    s.add('brown', poly([(22, 44), (42, 44), (42, 46.5), (22, 46.5)]))
    arm(s, 'navy', [(23, 36), (17, 41), (21, 45)])
    wand(s, 44, 34, 52, 20)
    arm(s, 'navy', [(41, 36), (46, 34), (45, 31)])
    hood(s, 32, 20, ('grn', 'yel'), tip=-1)
    f = face_std(s, eye='sly', mth='smirk', x=33, y=24)
    fringe(s, 32, 20)
    face_finish(s, f)
    s.dots('gold', [(19, 40), (23, 52), (45, 41), (44, 53), (17, 48)], 2)
    sparkle(s, 53, 16); sparkle(s, 56, 22, 'white'); sparkle(s, 48, 14, 'white')
    return s


# ===================== Иллюзионист (тир 2): двойник =====================
def _illus_body(s, hat=True):
    cape(s, 'purple', 'gold', 20, 30, 33, 57)
    legs_std(s, 'suit', 'suit', 'purple', curl=True)
    s.add(diamonds('purple', 'navy', 4), poly(TORSO))
    s.add('gold', poly([(22, 44), (42, 44), (42, 46), (22, 46)]))


def illusionist_1_base():
    s = Sprite()
    _illus_body(s)
    arm(s, 'purple', [(23, 36), (17, 40), (21, 45)], 'white')
    arm(s, 'purple', [(41, 36), (48, 33), (52, 28)], 'white')
    s.add('teal', ellipse(53, 24, 2.6)); s.dots('shine', [(52, 23)])
    f = face_std(s, eye='sly', mth='smirk', x=33, y=23); hair_sides(s, 'dhair')
    tophat(s, 33, 16, 10, 'teal')
    s.add('gold', ellipse(37, 9, 1.3))
    face_finish(s, f)
    return s


def illusionist_1():
    """Пурпурный цилиндр и плащ: рядом стоит его двойник-иллюзия."""
    return Ghosted(illusionist_1_base, [11], (150, 220, 255), 0.5, main_shift=-7)


def illusionist_2():
    """С зеркалом: в зеркале его отражение, которое шагнёт на поле двойником."""
    s = Sprite()
    _illus_body(s)
    arm(s, 'purple', [(23, 36), (17, 40), (21, 45)], 'white')
    s.add('gold', ellipse(52, 30, 6.5, 8.5) | limb([(52, 38), (50, 45)], 1.3))
    s.add('teal', ellipse(52, 30, 5, 7), flat=True)
    s.add('skin', ellipse(52, 31, 2.8, 2.8), flat=True)
    s.add('purple', poly([(49, 29), (55, 29), (55, 30), (49, 30)]) | poly([(50, 24), (54, 24), (54, 29), (50, 29)]), flat=True)
    s.dots('eye', [(51, 32), (53, 32)])
    s.dots('shine', [(48, 26), (48, 27), (49, 25)])
    arm(s, 'purple', [(41, 36), (46, 41), (49, 44)], 'white')
    f = face_std(s, eye='open', mth='smirk', x=33, y=23); hair_sides(s, 'dhair')
    tophat(s, 33, 16, 10, 'teal')
    face_finish(s, f)
    return s


def illusionist_3_base():
    s = Sprite()
    s.add('purple', poly([(20, 32), (44, 32), (48, 60), (16, 60)]))           # long robe
    s.add('gold', poly([(30, 32), (34, 32), (34, 60), (30, 60)]))
    s.dots('gold', [(22, 46), (26, 54), (40, 50), (43, 57), (21, 57)], 2)
    arm(s, 'purple', [(23, 36), (17, 41), (15, 45)], 'white')
    s.add('teal', ellipse(14, 49, 4)); s.dots('shine', [(12, 47), (13, 47)])
    arm(s, 'purple', [(41, 36), (47, 32), (50, 27)], 'white')
    s.add('purple', ellipse(32, 19, 12.5, 12) | poly([(19, 24), (45, 24), (46, 32), (18, 32)]))   # hood
    s.add('gold', poly([(20, 30), (44, 30), (44, 32), (20, 32)]))
    f = face_std(s, eye='sly', mth='smirk', x=33, y=24)
    s.add('dhair', poly([(26, 18), (40, 18), (40, 21), (26, 21)]))
    face_finish(s, f)
    sparkle(s, 50, 22, 'white'); sparkle(s, 14, 42, 'white')
    return s


def illusionist_3():
    """Чародей в капюшоне с хрустальным шаром, за ним — тень-двойник."""
    return Ghosted(illusionist_3_base, [-9], (190, 150, 255), 0.45, main_shift=4)


# ===================== Фантом (тир 3): два двойника =====================
def phantom_1_base():
    s = Sprite()
    cape(s, 'suit', 'red', 20, 40, 32, 59)
    legs_std(s, 'suit', 'suit', 'black', curl=False)
    s.add('white', poly([(27, 33), (37, 33), (36, 47), (28, 47)]))
    s.add('suit', poly([(21, 33), (28, 33), (29, 48), (22, 47)]) | poly([(36, 33), (43, 33), (42, 47), (35, 48)]))
    arm(s, 'suit', [(23, 35), (15, 33), (10, 28)], 'white')
    arm(s, 'suit', [(41, 36), (45, 41), (39, 44)], 'white')
    f = face_std(s, eye='open', mth='smirk', x=33, y=23); hair_sides(s, 'dhair')
    s.add('dhair', ellipse(33, 17, 8, 3))
    face_finish(s, f)
    s.add('white', poly([(33, 16), (41, 17), (41, 26), (36, 30), (33, 28)]))   # opera half-mask
    s.dots('eye', [(36, 23), (37, 23)])
    s.dots('white', [(35, 27), (36, 28)], 0)
    bowtie(s, 33, 31, 'red')
    return s


def phantom_1():
    """Полумаска «призрака оперы», плащ с красной подкладкой; два двойника по бокам."""
    return Ghosted(phantom_1_base, [-12, 12], (200, 170, 255), 0.42)


def phantom_2_base():
    s = Sprite()
    s.add('purple', poly([(18, 30), (46, 30), (52, 60), (12, 60)]))
    s.add('navy', poly([(26, 34), (38, 34), (40, 60), (24, 60)]))
    arm(s, 'purple', [(22, 34), (13, 37), (7, 33)], 'white')
    arm(s, 'purple', [(42, 34), (51, 37), (57, 33)], 'white')
    s.add('purple', ellipse(32, 19, 12.5, 12.5) | poly([(19, 24), (45, 24), (47, 32), (17, 32)]))
    s.add('suit', ellipse(32, 23, 8, 7.5))
    s.dots('teal', [(28, 22), (29, 22), (35, 22), (36, 22)], 2)
    s.dots('teal', [(28, 23), (29, 23), (35, 23), (36, 23)], 1)
    s.thin('teal', [(5, 30), (59, 30), (4, 34), (60, 34)])
    return s


def phantom_2():
    """Капюшон без лица, светятся только глаза, руки в стороны; два двойника расходятся в стороны."""
    return Ghosted(phantom_2_base, [-11, 11], (120, 240, 220), 0.4)


def phantom_3_base():
    s = Sprite()
    cape(s, 'navy', 'teal', 20, 34, 32, 58)
    legs_std(s, 'navy', 'navy', 'black', stance=1, curl=True)
    s.add(diamonds('navy', 'teal', 4), poly(TORSO))
    arm(s, 'navy', [(23, 36), (16, 33), (12, 27)], 'white')
    arm(s, 'navy', [(41, 36), (48, 33), (52, 27)], 'white')
    for (x, y) in [(10, 22), (54, 22)]:
        s.add('white', poly([(x - 2, y - 3), (x + 2, y - 3), (x + 2, y + 3), (x - 2, y + 3)]))
        s.dots('red', [(x, y)], 1)
    f = face_std(s, eye='sly', mth='grin', x=33, y=23); hair_sides(s, 'dhair')
    tophat(s, 33, 16, 11, 'teal')
    face_finish(s, f)
    s.dots('suit', [(27, 22), (28, 22), (29, 22), (30, 22), (31, 22), (34, 22), (35, 22), (36, 22), (37, 22), (38, 22), (32, 23), (33, 23)], 1)  # domino mask
    s.dots('shine', [(29, 22), (36, 22)])
    return s


def phantom_3():
    """Фокусник в маске-домино с картами в обеих руках; двойники мерцают сзади."""
    return Ghosted(phantom_3_base, [-8, 8], (150, 255, 230), 0.38)


# ===================== Мастер миражей (тир 4): мираж для всего отряда =====================
def mirage_1():
    """Пустынный маг: тюрбан с камнем, золото и бирюза, вокруг дрожит знойное марево."""
    s = Sprite()
    s.add('teal', poly([(19, 33), (45, 33), (49, 60), (15, 60)]))
    s.add('gold', poly([(30, 33), (34, 33), (35, 60), (29, 60)]))
    s.add('gold', poly([(15, 57), (49, 57), (49, 60), (15, 60)]))
    arm(s, 'teal', [(22, 36), (14, 33), (8, 28)], 'skin')
    arm(s, 'teal', [(42, 36), (50, 33), (56, 28)], 'skin')
    s.add('white', ellipse(32, 31.5, 7, 2.5))
    f = face_std(s, eye='sly', mth='smirk', x=33, y=24)
    s.add('white', ellipse(32, 14, 11, 6.5) | ellipse(32, 18, 10, 3))            # turban
    s.add('gold', ellipse(32, 14, 2.4)); s.add('red', ellipse(32, 14, 1.3))
    s.add('teal', limb([(33, 9), (37, 3), (41, 4)], 1.2, 0.8))
    face_finish(s, f)
    s.dots('dhair', [(30, 28), (31, 29), (32, 29), (33, 29), (34, 28)], 1)
    for yy in (8, 44, 52):
        s.thin('glow', [(4 + i, yy + (1 if (i // 3) % 2 else 0)) for i in range(0, 9)])
        s.thin('glow', [(51 + i, yy + 2 + (1 if (i // 3) % 2 else 0)) for i in range(0, 9)])
    return s


def mirage_2():
    """Магистр с призмой: золотой цилиндр со звездой, длинный фрак, посох-призма рассыпает радугу."""
    s = Sprite()
    s.add('purple', poly([(20, 40), (27, 40), (24, 57), (18, 55)]) | poly([(37, 40), (44, 40), (46, 55), (40, 57)]))
    legs_std(s, 'suit', 'suit', 'gold', curl=True, bell=False)
    s.add(diamonds('gold', 'purple', 3), poly([(27, 33), (37, 33), (36, 47), (28, 47)]))
    s.add('purple', poly([(21, 33), (28, 33), (29, 48), (22, 47)]) | poly([(36, 33), (43, 33), (42, 47), (35, 48)]))
    rod(s, 'gold', 52, 60, 52, 20)
    arm(s, 'purple', [(23, 36), (17, 41), (21, 45)], 'white')
    arm(s, 'purple', [(41, 36), (47, 38), (51, 38)], 'white')
    s.add('teal', poly([(52, 10), (56, 17), (52, 21), (48, 17)]))
    for i, m in enumerate(['red', 'orange', 'yel', 'grn', 'blue', 'purple']):
        s.thin(m, [(57 + j, 14 + i - j // 2) for j in range(0, 6)])
    f = face_std(s, eye='open', mth='smirk', x=33, y=23); hair_sides(s, 'white')
    tophat(s, 33, 16, 11, 'purple')
    s.add('gold', poly([(27, 5), (39, 5), (39, 17), (27, 17)]))
    s.add('purple', poly([(27, 13), (39, 13), (39, 15), (27, 15)]))
    face_finish(s, f)
    s.dots('white', [(30, 28), (31, 29), (32, 30), (33, 30), (34, 29), (35, 28)], 1)   # white goatee & moustache
    s.dots('teal', [(33, 7), (33, 8), (31, 9), (32, 9), (33, 9), (34, 9), (35, 9), (32, 10), (34, 10), (31, 11), (35, 11)], 1)   # star
    return s


def mirage_3():
    """Великий маг масок: плащ в звёздах, вокруг него парят маски-иллюзии для каждого союзника."""
    s = Sprite()
    cape(s, 'navy', 'purple', 22, 44, 32, 60)
    s.dots('gold', [(14, 50), (18, 56), (47, 52), (50, 57), (16, 44), (48, 45)], 2)
    legs_std(s, 'suit', 'suit', 'gold', curl=True)
    s.add(diamonds('gold', 'navy', 4), poly(TORSO))
    arm(s, 'navy', [(23, 36), (16, 31), (12, 25)], 'white')
    arm(s, 'navy', [(41, 36), (48, 31), (52, 25)], 'white')
    for (x, y, m) in [(8, 15, 'white'), (56, 15, 'gold'), (32, 3, 'teal')]:
        s.add(m, ellipse(x, y, 4, 4.6))
    cap(s, 32, 19, [(-16, -8, 'navy', -11, -13), (16, -8, 'purple', 11, -13)], dome=('navy', 'purple'), band='gold')
    f = face_std(s, eye='sly', mth='smirk', x=33, y=24)
    face_finish(s, f)
    for (x, y) in [(8, 15), (56, 15), (32, 3)]:
        s.dots('eye', [(x - 2, y - 1), (x + 1, y - 1)]); s.dots('red', [(x - 1, y + 2), (x, y + 2)], 1)
    s.dots('white', [(10, 15), (11, 16)], 0) if False else None
    return s


# ===================== Напёрсточник (тир 3): кручу-верчу =====================
def cups(s, xs, y, mat='red'):
    for x in xs:
        s.add(mat, poly([(x - 2.5, y), (x + 2.5, y), (x + 1.8, y - 5), (x - 1.8, y - 5)]))


def shell_1():
    """За ящиком с тремя напёрстками: кепка, жилетка, хитрая ухмылка, шарик в пальцах."""
    s = Sprite()
    legs_std(s, 'brown', 'brown', 'black', curl=False)
    s.add(hstripes(['white', 'red'], 2), poly(TORSO))
    s.add('leather', poly([(22, 34), (28, 34), (28, 49), (23, 49)]) | poly([(36, 34), (42, 34), (41, 49), (36, 49)]))
    arm(s, hstripes(['white', 'red'], 2), [(23, 36), (19, 42), (22, 47)])
    arm(s, hstripes(['red', 'white'], 2), [(41, 36), (46, 34), (49, 29)])
    s.add('white', ellipse(50, 25.5, 1.6))
    s.add('brown', poly([(12, 47), (52, 47), (52, 50), (12, 50)]) | poly([(16, 50), (48, 50), (48, 58), (16, 58)]))
    s.dots('leather', [(x, 54) for x in range(17, 48)], 0)
    cups(s, [21, 32, 43], 47)
    f = face_std(s, eye='sly', mth='smirk', x=33, y=24)
    s.add('grey', ellipse(32, 17, 10, 5) | poly([(32, 18), (45, 17), (45, 20), (32, 21)]))   # flat cap
    face_finish(s, f)
    s.dots('dhair', [(30, 28), (31, 28), (35, 28), (36, 28)], 1)
    return s


def shell_2():
    """Руки в работе: два напёрстка в руках, третий на бочке, полосатая рубаха, шут в колпаке."""
    s = Sprite()
    s.add('brown', poly([(24, 48), (40, 48), (41, 60), (23, 60)]))
    s.dots('leather', [(x, 52) for x in range(24, 41)] + [(x, 57) for x in range(24, 41)], 0)
    leg(s, 'purple', [(27, 46), (22, 52), (20, 58)]); shoe(s, 'purple', 20, 61, -1, bell=True)
    leg(s, 'yel', [(37, 46), (42, 52), (44, 58)]); shoe(s, 'yel', 44, 61, 1, bell=True)
    s.add(halves(CX, 'purple', 'yel'), poly(TORSO))
    cups(s, [32], 48, 'red'); s.add('white', ellipse(32, 46, 1.3))
    arm(s, 'purple', [(23, 36), (15, 38), (11, 36)])
    arm(s, 'yel', [(41, 36), (49, 38), (53, 36)])
    cups(s, [11], 34, 'red'); cups(s, [53], 34, 'red')
    s.thin('white', [(16, 30), (20, 28), (44, 28), (48, 30)])
    cap(s, 32, 19, [(-16, -8, 'purple', -11, -13), (16, -8, 'yel', 11, -13)], dome=('purple', 'yel'), band='red')
    f = face_std(s, eye='wink', mth='grin', x=33, y=24)
    fringe(s, 32, 19, 'hair')
    face_finish(s, f)
    return s


def shell_3_base():
    s = Sprite()
    legs_std(s, 'navy', 'navy', 'black', curl=True)
    s.add(diamonds('purple', 'red', 4), poly(TORSO))
    arm(s, 'purple', [(23, 36), (17, 33), (13, 28)], 'white')
    arm(s, 'purple', [(41, 36), (47, 33), (51, 28)], 'white')
    cups(s, [12, 52], 26, 'gold'); cups(s, [32], 6, 'gold')
    s.thin('glow', [(16, 14), (20, 10), (25, 7), (39, 7), (44, 10), (48, 14)])
    f = face_std(s, eye='sly', mth='smirk', x=33, y=24)
    s.add('red', ellipse(32, 16.5, 10.5, 5) | poly([(22, 16), (42, 16), (43, 19), (21, 19)]))   # fez-like cap
    s.add('gold', limb([(36, 12), (40, 13)], 0.8))
    face_finish(s, f)
    return s


def shell_3():
    """Кручу-верчу: напёрстки летают по кругу над головой, а рядом мелькает подменённый двойник."""
    return Ghosted(shell_3_base, [10], (255, 200, 150), 0.35, main_shift=-4)


# ===================== Жонглёр (тир 2): бросок ножа =====================
def juggler_1():
    """С булавами: три булавы по дуге, красно-жёлтый трико, колпак."""
    s = Sprite()
    legs_std(s, 'red', 'yel', bell=True)
    s.add(halves(CX, diamonds('red', 'yel', 4), diamonds('yel', 'red', 4)), poly(TORSO))
    arm(s, 'red', [(23, 36), (17, 32), (15, 26)])
    arm(s, 'yel', [(41, 36), (47, 32), (49, 26)])
    club(s, 10, 14); club(s, 32, 4); club(s, 54, 14)
    hood(s, 32, 20, ('red', 'yel'), tip=0)
    f = face_std(s, eye='open', mth='grin', x=33, y=24); fringe(s, 32, 20)
    face_finish(s, f)
    return s


def juggler_2():
    """С ножами: три ножа в воздухе, на поясе ещё запас, улыбка во весь рот."""
    s = Sprite()
    legs_std(s, 'red', 'red', 'black', bell=False)
    s.add('yel', poly(TORSO))
    s.add('leather', limb([(23, 35), (41, 48)], 1.6))
    for i in range(4):
        s.dots('silver', [(26 + i * 4, 38 + i * 3)], 2)
    s.add('red', poly([(22, 44), (42, 44), (42, 46.5), (22, 46.5)]))
    arm(s, 'red', [(23, 36), (17, 32), (15, 27)])
    arm(s, 'red', [(41, 36), (47, 32), (49, 27)])
    knife(s, 10, 18, 1, -2, 7); knife(s, 30, 9, 2, -1, 7); knife(s, 52, 15, 1, 2, 7)
    cap(s, 32, 19, [(-15, -7, 'red', -10, -12), (15, -7, 'yel', 10, -12)], dome=('red', 'yel'), band='red', r=10)
    f = face_std(s, eye='open', mth='big', x=33, y=24); fringe(s, 32, 19)
    face_finish(s, f)
    return s


def juggler_3():
    """Метатель: полумаска, перевязь с ножами, замах для броска."""
    s = Sprite()
    leg(s, 'navy', [(28, 46), (23, 52), (19, 58)]); shoe(s, 'red', 19, 61, -1)
    leg(s, 'navy', [(36, 46), (41, 52), (45, 58)]); shoe(s, 'red', 45, 61, 1)
    s.add(halves(CX, 'red', 'navy'), poly(TORSO))
    s.add('leather', limb([(41, 35), (24, 48)], 1.7))
    for i in range(4):
        knife(s, 39 - i * 4, 36 + i * 3, 0, -1, 4)
    arm(s, 'red', [(23, 36), (15, 32), (9, 26)])
    knife(s, 8, 25, -1, -1, 7)
    arm(s, 'navy', [(41, 36), (48, 40), (53, 42)])
    hood(s, 32, 20, ('red', 'navy'), tip=1)
    f = face_std(s, eye='sly', mth='smirk', x=33, y=24); fringe(s, 32, 20)
    face_finish(s, f)
    s.dots('suit', [(27, 22), (28, 22), (29, 22), (30, 22), (31, 22), (34, 22), (35, 22), (36, 22), (37, 22), (38, 22), (32, 23), (33, 23)], 1)
    s.dots('shine', [(29, 22), (36, 22)])
    return s


# ===================== Жонглёр клинков (тир 3): веер ножей =====================
def blades_1():
    """Веер ножей в руке, как веер карт; второй рукой уже бросает."""
    s = Sprite()
    legs_std(s, 'suit', 'red', 'red', stance=2, bell=True)
    s.add(diamonds('red', 'suit', 4), poly(TORSO))
    s.add('gold', poly([(22, 44), (42, 44), (42, 46.5), (22, 46.5)]))
    arm(s, 'red', [(23, 36), (17, 40), (14, 42)])
    for a in (-60, -35, -10, 15, 40):
        r = math.radians(a - 90)
        knife(s, 14, 41, math.cos(r), math.sin(r), 9)
    arm(s, 'suit', [(41, 36), (48, 32), (53, 27)])
    knife(s, 56, 21, 1, -1, 7)
    s.thin('white', [(49, 20), (51, 18), (46, 22)])
    cap(s, 32, 19, [(-16, -8, 'red', -11, -13), (16, -8, 'suit', 11, -13), (4, -17, 'red', 1, -13)], dome=('suit', 'red'), band='gold')
    f = face_std(s, eye='sly', mth='grin', x=33, y=24); fringe(s, 32, 19, 'dhair')
    face_finish(s, f)
    return s


def blades_2():
    """Пять ножей кружат над головой, ловит их обеими руками."""
    s = Sprite()
    legs_std(s, 'red', 'suit', 'red', bell=True)
    s.add(halves(CX, 'red', 'suit'), poly(TORSO))
    s.add('leather', limb([(23, 35), (41, 48)], 1.6))
    arm(s, 'red', [(23, 36), (17, 31), (14, 25)])
    arm(s, 'suit', [(41, 36), (47, 31), (50, 25)])
    for k, (x, y) in enumerate([(9, 16), (18, 7), (32, 3), (46, 7), (55, 16)]):
        a = math.atan2(y - 30, x - 32) + math.pi / 2
        knife(s, x, y, math.cos(a), math.sin(a), 6)
    s.thin('white', [(13, 11), (25, 4), (39, 4), (51, 11)])
    hood(s, 32, 21, ('red', 'suit'), tip=0)
    f = face_std(s, eye='open', mth='grin', x=33, y=25); fringe(s, 32, 21)
    face_finish(s, f)
    return s


def blades_3():
    """Когти: ножи между пальцами обеих рук, низкая стойка, хищная улыбка."""
    s = Sprite()
    leg(s, 'suit', [(28, 46), (21, 50), (19, 58)]); shoe(s, 'red', 19, 61, -1, bell=True)
    leg(s, 'suit', [(36, 46), (43, 50), (45, 58)]); shoe(s, 'red', 45, 61, 1, bell=True)
    s.add(diamonds('suit', 'red', 4), poly(TORSO))
    arm(s, 'red', [(23, 36), (15, 40), (10, 44)])
    arm(s, 'red', [(41, 36), (49, 40), (54, 44)])
    for d in (-1, 0, 1):
        knife(s, 10 + d, 44, -1 + d * .4, -1, 7)
        knife(s, 54 + d, 44, 1 + d * .4, -1, 7)
    cap(s, 32, 20, [(-16, -8, 'suit', -11, -13), (16, -8, 'red', 11, -13)], dome=('red', 'suit'), band='gold')
    f = face_std(s, eye='sly', mth='grin', x=33, y=25); fringe(s, 32, 20, 'dhair')
    face_finish(s, f)
    return s


# ===================== Шторм клинков (тир 4): ножи во все 6 сторон =====================
def storm_1():
    """Кружится на носке, шесть ножей разлетаются во все стороны."""
    s = Sprite()
    leg(s, 'red', [(30, 46), (31, 53), (32, 58)]); shoe(s, 'gold', 32, 61, -1)
    leg(s, 'suit', [(35, 46), (41, 47), (44, 51)])
    s.add(diamonds('red', 'gold', 4), poly(TORSO))
    arm(s, 'red', [(23, 36), (14, 35), (8, 33)])
    arm(s, 'suit', [(41, 36), (50, 35), (56, 33)])
    for k in range(6):
        a = math.radians(k * 60 + 30)
        knife(s, 32 + 20 * math.cos(a), 32 + 22 * math.sin(a), math.cos(a), math.sin(a), 6)
    s.thin('white', [(x, 30 + int(3 * math.sin(x / 3))) for x in range(10, 22)] + [(x, 30 + int(3 * math.sin(x / 3))) for x in range(43, 55)])
    cap(s, 32, 19, [(-16, -8, 'red', -11, -13), (16, -8, 'gold', 11, -13), (4, -17, 'suit', 1, -13)], dome=('gold', 'red'), band='suit')
    f = face_std(s, eye='sly', mth='grin', x=33, y=24); fringe(s, 32, 19, 'dhair')
    face_finish(s, f)
    return s


def storm_2():
    """Нимб из клинков: золотая маска, за спиной парит кольцо ножей."""
    s = Sprite()
    for k in range(10):
        a = math.radians(k * 36)
        knife(s, 32 + 12 * math.cos(a), 22 + 12 * math.sin(a), math.cos(a), math.sin(a), 7)
    legs_std(s, 'suit', 'suit', 'gold', bell=True)
    s.add(diamonds('suit', 'gold', 4), poly(TORSO))
    s.add('red', poly([(22, 44), (42, 44), (42, 46.5), (22, 46.5)]))
    arm(s, 'suit', [(23, 36), (17, 41), (20, 45)])
    arm(s, 'suit', [(41, 36), (48, 39), (54, 37)])
    knife(s, 54, 36, 1, 0, 7)
    f = face_std(s, eye='open', mth='smirk', x=33, y=24)
    s.add('dhair', ellipse(33, 17, 8, 3))
    face_finish(s, f)
    s.add('gold', poly([(25, 19), (41, 19), (41, 25), (36, 25), (33, 23), (30, 25), (25, 25)]))
    s.dots('eye', [(29, 22), (30, 22), (35, 22), (36, 22)])
    return s


def storm_3():
    """Вихрь: сам в прыжке-волчке, вокруг белый смерч с клинками."""
    s = Sprite()
    for k in range(1):
        r = 23
        s.thin('white', [(int(32 + r * math.cos(t / 10)), int(34 + r * .45 * math.sin(t / 10))) for t in range(0, 63, 2)])
    leg(s, 'red', [(29, 46), (25, 51), (28, 55)]); shoe(s, 'gold', 29, 58, 1)
    leg(s, 'suit', [(36, 46), (42, 49), (40, 55)]); shoe(s, 'gold', 40, 58, 1)
    s.add(halves(CX, 'red', 'suit'), poly(TORSO))
    arm(s, 'red', [(23, 36), (15, 38), (9, 42)])
    arm(s, 'suit', [(41, 36), (49, 32), (55, 27)])
    for (x, y, dx, dy) in [(6, 44, -1, .5), (58, 24, 1, -.5), (14, 26, -1, -1), (50, 46, 1, 1), (32, 58, 0, 1), (32, 5, 0, -1)]:
        knife(s, x, y, dx, dy, 6)
    hood(s, 32, 20, ('red', 'suit'), tip=1, tipmat='gold')
    f = face_std(s, eye='sly', mth='grin', x=33, y=24); fringe(s, 32, 20, 'dhair')
    face_finish(s, f)
    return s


# ===================== Огнеглотатель (тир 3): огненный плевок =====================
def fire_1():
    """Факир: голый торс, красный кушак, шаровары, факел в руке, выдыхает конус огня."""
    s = Sprite()
    leg(s, 'orange', [(27, 46), (24, 52), (24, 57)], (4.3, 3.6)); leg(s, 'orange', [(37, 46), (40, 52), (40, 57)], (4.3, 3.6))
    shoe(s, 'red', 24, 61, -1); shoe(s, 'red', 40, 61, 1)
    s.add('skin', poly([(23, 33), (40, 33), (40, 44), (23, 44)]))
    s.add('red', poly([(22, 43), (41, 43), (41, 47), (22, 47)]) | limb([(23, 46), (19, 52)], 1.3))
    arm(s, 'skin', [(24, 35), (17, 38), (12, 34)])
    rod(s, 'brown', 12, 36, 10, 24)
    flame(s, 10, 24, 8, 3)
    arm(s, 'skin', [(39, 35), (44, 40), (40, 43)])
    f = face_std(s, eye='open', mth='oh', x=32, y=24)
    s.add('dhair', ellipse(31, 17.5, 8, 3.5))
    s.add('red', ellipse(31, 16.5, 8.5, 3) | limb([(23, 17), (19, 22)], 1.3))     # headband
    face_finish(s, f)
    s.dots('skin', [(27, 37), (28, 37), (34, 37), (35, 37), (31, 39), (31, 40)], 0)
    fire_cone(s, 35, 30, 23, 8)
    return s


def fire_2():
    """С двумя факелами: жонглирует огнём, искры летят."""
    s = Sprite()
    legs_std(s, 'red', 'orange', bell=True)
    s.add(halves(CX, diamonds('red', 'orange', 4), diamonds('orange', 'red', 4)), poly(TORSO))
    arm(s, 'red', [(23, 36), (17, 32), (15, 27)])
    arm(s, 'orange', [(41, 36), (47, 32), (49, 27)])
    rod(s, 'brown', 15, 28, 12, 18); flame(s, 12, 18, 9, 3.2)
    rod(s, 'brown', 49, 28, 52, 18); flame(s, 52, 18, 9, 3.2)
    rod(s, 'brown', 31, 9, 34, 3); flame(s, 31, 10, 6, 2.4)
    cap(s, 32, 20, [(-15, -7, 'red', -10, -12), (15, -7, 'orange', 10, -12)], dome=('red', 'orange'), band='yel', r=10)
    f = face_std(s, eye='open', mth='grin', x=33, y=25); fringe(s, 32, 20)
    face_finish(s, f)
    s.thin('glow', [(6, 10), (20, 8), (44, 8), (58, 10), (24, 14), (40, 14)])
    return s


def fire_3():
    """Шут-огнеглотатель: красно-оранжевый капюшон, обожжённый колпак, пламя изо рта вверх, бутыль горючего."""
    s = Sprite()
    legs_std(s, 'red', 'orange', bell=True)
    s.add(halves(CX, 'red', 'orange'), poly(TORSO))
    s.add('leather', poly([(22, 44), (42, 44), (42, 46.5), (22, 46.5)]))
    arm(s, 'red', [(23, 36), (17, 41), (14, 45)])
    s.add('grn', poly([(11, 44), (17, 44), (17, 52), (11, 52)]) | limb([(14, 44), (14, 40)], 1.2))
    s.dots('white', [(12, 46), (12, 47)], 2)
    arm(s, 'orange', [(41, 36), (47, 34), (50, 30)])
    rod(s, 'brown', 50, 31, 52, 20); flame(s, 52, 21, 7, 2.6)
    hood(s, 32, 21, ('red', 'orange'), tip=-1)
    f = face_std(s, eye='open', mth='oh', x=33, y=25); fringe(s, 32, 21)
    face_finish(s, f)
    fire_cone(s, 35, 30, 16, 6)
    return s


# ===================== Фейерверкер (тир 4): салют =====================
def fw_1():
    """С огненной трубой на плече: очки-гогглы, кожаный фартук, салют уже рвётся в небе."""
    s = Sprite()
    burst(s, 12, 10, 8, ('red', 'glow', 'white'))
    legs_std(s, 'leather', 'leather', 'black', curl=False)
    s.add('orange', poly(TORSO))
    s.add('leather', poly([(25, 36), (39, 36), (40, 50), (24, 50)]))
    arm(s, 'orange', [(23, 36), (17, 41), (21, 45)])
    f = face_std(s, eye='open', mth='grin', x=33, y=24)
    s.add('dhair', ellipse(33, 17, 8.5, 3.6))
    s.add('red', capsule(38, 37, 57, 19, 3.3))
    s.add('gold', capsule(55.5, 20.5, 58, 18, 3.5) | capsule(38, 37, 39.5, 35.5, 3.5))
    arm(s, 'orange', [(41, 38), (47, 36), (48, 30)])
    s.thin('glow', [(60, 15), (61, 13), (62, 16), (59, 12)])
    face_finish(s, f)
    s.add('grey', ellipse(29, 22, 2.6) | ellipse(37, 22, 2.6)); s.add('leather', poly([(25, 21), (41, 21), (41, 22), (25, 22)]), flat=True)
    s.dots('teal', [(29, 22), (37, 22)], 2)
    return s


def fw_2():
    """С ракетами за спиной: в руке ракета с горящим фитилём, колпак с бубенцами."""
    s = Sprite()
    for x, m in [(18, 'red'), (24, 'blue'), (40, 'grn'), (46, 'red')]:
        s.add(m, poly([(x - 2, 26), (x + 2, 26), (x + 2, 42), (x - 2, 42)]))
        s.add('yel', poly([(x - 2, 26), (x + 2, 26), (x, 21)]))
    legs_std(s, 'red', 'yel', bell=True)
    s.add(halves(CX, 'red', 'yel'), poly(TORSO))
    s.add('leather', limb([(23, 35), (41, 48)], 1.6))
    arm(s, 'red', [(23, 36), (17, 41), (21, 45)])
    arm(s, 'yel', [(41, 36), (48, 33), (51, 28)])
    s.add('blue', capsule(51, 27, 55, 13, 2.2)); s.add('yel', poly([(53, 11), (57, 11), (56, 7)]))
    rod(s, 'brown', 50, 29, 47, 38)
    s.thin('glow', [(46, 40), (45, 41), (47, 41), (44, 39)])
    cap(s, 32, 19, [(-15, -7, 'red', -10, -12), (15, -7, 'yel', 10, -12)], dome=('red', 'yel'), band='gold', r=10)
    f = face_std(s, eye='open', mth='big', x=33, y=24); fringe(s, 32, 19)
    face_finish(s, f)
    return s


def fw_3():
    """Главный пиротехник: золотой камзол, палочка-запал, над ним три цветных салюта."""
    s = Sprite()
    burst(s, 10, 9, 7, ('red', 'glow')); burst(s, 54, 8, 7, ('blue', 'white')); burst(s, 32, 4, 5, ('grn', 'glow'))
    cape(s, 'red', 'gold', 20, 36, 33, 58)
    legs_std(s, 'suit', 'suit', 'gold', bell=True)
    s.add(diamonds('gold', 'red', 4), poly(TORSO))
    arm(s, 'red', [(23, 36), (17, 41), (21, 45)])
    arm(s, 'red', [(41, 36), (48, 32), (52, 26)])
    rod(s, 'black', 52, 27, 56, 18); s.add('orange', ellipse(56.5, 17, 1.5)); s.thin('glow', [(58, 15), (55, 15), (58, 18)])
    cap(s, 32, 21, [(-15, -7, 'gold', -10, -12), (15, -7, 'red', 10, -12)], dome=('red', 'gold'), band='suit', r=10)
    f = face_std(s, eye='open', mth='grin', x=33, y=26); fringe(s, 32, 21)
    face_finish(s, f)
    s.add('grey', set())
    return s


# ---------- уход от шута: мастера ножей и огня ----------
def ponytail_head(s, x=33, y=24, hair='dhair', band='red', eye='sly', mth='grin'):
    s.add(hair, limb([(x - 6, y - 6), (x - 13, y - 4), (x - 15, y + 3)], 2.6, 1.4))     # ponytail
    f = face_std(s, eye=eye, mth=mth, x=x, y=y)
    s.add(hair, ellipse(x - 1, y - 7.5, 9, 4.2) | ellipse(x - 8, y - 3, 2.4, 3.6) | ellipse(x + 7, y - 3, 2.2, 3.4))
    if band:
        s.add(band, poly([(x - 10, y - 6), (x + 8, y - 6), (x + 8, y - 4), (x - 10, y - 4)]))
        s.add(band, limb([(x - 10, y - 5), (x - 14, y - 1)], 1.0, 0.7))
    return f


def big_knife(s, x, y, dx, dy, L=11):
    n = math.hypot(dx, dy); dx, dy = dx / n, dy / n
    s.add('brown', capsule(x, y, x + dx * 3, y + dy * 3, 1.1), flat=True)
    s.add('gold', capsule(x + dx * 3 - dy * 1.8, y + dy * 3 + dx * 1.8, x + dx * 3 + dy * 1.8, y + dy * 3 - dx * 1.8, 0.7), flat=True)
    s.add('silver', capsule(x + dx * 3.5, y + dy * 3.5, x + dx * L, y + dy * L, 1.2, 0.5))


def knives_master_1():
    """Метатель ножей из цирка: повязка и хвост, жилет с перевязью, веер из пяти больших ножей и бросок."""
    s = Sprite()
    leg(s, 'suit', [(28, 46), (23, 52), (20, 58)]); boot(s, 'leather', 20, 61, -1, 6)
    leg(s, 'suit', [(36, 46), (41, 52), (44, 58)]); boot(s, 'leather', 44, 61, 1, 6)
    s.add('white', poly(TORSO))
    s.add('red', poly([(22, 34), (28, 34), (28, 49), (23, 49)]) | poly([(36, 34), (42, 34), (41, 49), (36, 49)]))
    s.add('leather', limb([(24, 35), (40, 48)], 1.7))
    for i in range(4):
        s.dots('silver', [(27 + i * 4, 38 + i * 3), (27 + i * 4, 37 + i * 3)], 2)
    s.add('red', poly([(22, 44), (42, 44), (42, 47), (22, 47)]) | limb([(23, 46), (19, 52)], 1.3))
    arm(s, 'white', [(23, 36), (17, 40), (13, 41)])
    for a in (-70, -42, -14, 14, 42):
        r = math.radians(a - 90)
        big_knife(s, 13, 40, math.cos(r), math.sin(r), 13)
    arm(s, 'white', [(41, 36), (48, 32), (52, 27)])
    big_knife(s, 54, 25, 1, -1, 11)
    f = ponytail_head(s)
    face_finish(s, f)
    s.thin('white', [(49, 18), (47, 20), (45, 22)])
    return s


def knives_master_2():
    """Ловкач в длинном красном камзоле: ножи на бёдрах и на груди, в каждой руке по вееру клинков."""
    s = Sprite()
    s.add('red', poly([(20, 40), (27, 40), (24, 58), (17, 56)]) | poly([(37, 40), (44, 40), (47, 56), (40, 58)]))
    leg(s, 'suit', [(28, 46), (26, 52), (25, 58)]); boot(s, 'suit', 25, 61, -1, 6)
    leg(s, 'suit', [(36, 46), (38, 52), (39, 58)]); boot(s, 'suit', 39, 61, 1, 6)
    s.add('suit', poly([(27, 34), (37, 34), (36, 47), (28, 47)]))
    s.add('red', poly([(21, 34), (28, 34), (29, 48), (22, 47)]) | poly([(36, 34), (43, 34), (42, 47), (35, 48)]))
    s.add('gold', poly([(21, 44), (43, 44), (43, 46), (21, 46)]))
    for y in (37, 40):
        s.dots('silver', [(30, y), (31, y), (33, y), (34, y)], 2)
    arm(s, 'red', [(23, 36), (16, 39), (11, 37)])
    arm(s, 'red', [(41, 36), (48, 39), (53, 37)])
    for a in (-40, -15, 10):
        r = math.radians(a - 90); big_knife(s, 11, 36, -abs(math.cos(r)) - .2, math.sin(r), 11)
        big_knife(s, 53, 36, abs(math.cos(r)) + .2, math.sin(r), 11)
    f = face_std(s, eye='sly', mth='smirk', x=33, y=24)
    s.add('suit', ellipse(33, 16.5, 12, 3) | poly([(26, 10), (40, 10), (40, 17), (26, 17)]))   # flat-brim hat
    s.add('red', poly([(26, 14), (40, 14), (40, 16), (26, 16)]))
    face_finish(s, f)
    s.dots('suit', [(27, 22), (28, 22), (29, 22), (30, 22), (31, 22), (34, 22), (35, 22), (36, 22), (37, 22), (38, 22), (32, 23), (33, 23)], 1)
    s.dots('shine', [(29, 22), (36, 22)])
    return s


def knives_master_3():
    """Восточный мастер клинков: пучок волос, безрукавка, обмотки на руках, большие ножи-кунаи веером."""
    s = Sprite()
    leg(s, 'navy', [(28, 46), (22, 51), (20, 58)], (3.8, 3.2)); shoe(s, 'black', 20, 61, -1, curl=False)
    leg(s, 'navy', [(36, 46), (42, 51), (44, 58)], (3.8, 3.2)); shoe(s, 'black', 44, 61, 1, curl=False)
    s.add('red', poly(TORSO))
    s.add('gold', poly([(30, 34), (34, 34), (34, 44), (30, 44)]))
    s.add('suit', poly([(21, 43), (43, 43), (43, 47), (21, 47)]) | limb([(40, 46), (44, 53)], 1.3))
    arm(s, 'skin', [(23, 36), (16, 33), (12, 28)])
    arm(s, 'skin', [(41, 36), (48, 39), (53, 42)])
    s.dots('white', [(15, 31), (14, 30), (16, 32), (49, 39), (50, 40), (51, 41)], 1)
    for a in (-30, 0, 30):
        r = math.radians(a - 90); big_knife(s, 12, 27, math.cos(r), math.sin(r), 12)
    big_knife(s, 54, 42, 1, 0.3, 10)
    f = face_std(s, eye='sly', mth='smirk', x=33, y=24)
    s.add('suit', ellipse(33, 16.5, 9, 4) | ellipse(33, 10.5, 3.4) | ellipse(25, 20, 2.3, 3.5) | ellipse(41, 20, 2.3, 3.5))
    s.add('red', poly([(30, 13), (36, 13), (36, 14.5), (30, 14.5)]))
    face_finish(s, f)
    return s


def storm_master_1():
    """Танцовщица клинков: шёлковые ленты, золото и красный, кольцо из шести больших ножей вокруг."""
    s = Sprite()
    s.add('red', limb([(22, 44), (12, 50), (6, 46)], 1.3, 0.8) | limb([(42, 44), (52, 50), (58, 46)], 1.3, 0.8))   # silk ribbons
    leg(s, 'white', [(30, 46), (31, 53), (32, 58)]); shoe(s, 'gold', 32, 61, -1, curl=False)
    leg(s, 'white', [(35, 46), (41, 47), (45, 51)]); shoe(s, 'gold', 45, 54, 1, curl=False)
    s.add('red', poly([(23, 42), (41, 42), (44, 50), (20, 50)]))
    s.add('gold', poly(TORSO[:2] + [(42, 43), (22, 43)]))
    arm(s, 'red', [(23, 36), (15, 32), (10, 26)])
    arm(s, 'red', [(41, 36), (49, 40), (54, 45)])
    for k in range(6):
        a = math.radians(k * 60)
        big_knife(s, 32 + 19 * math.cos(a), 33 + 17 * math.sin(a), math.cos(a), math.sin(a), 11)
    s.thin('white', [(int(32 + 21 * math.cos(t / 12)), int(33 + 19 * math.sin(t / 12))) for t in range(0, 76, 3)])
    f = face_std(s, eye='sly', mth='smirk', x=33, y=24)
    s.add('dhair', ellipse(33, 16.5, 9, 4.2) | ellipse(33, 10.5, 4) | ellipse(25, 20, 2.3, 3.5) | ellipse(41, 20, 2.3, 3.5))
    s.add('gold', limb([(30, 11), (36, 9)], 0.8))
    face_finish(s, f)
    return s


def storm_master_2():
    """Мастер в маске и длинном плаще: плащ распахнут, внутри ряды ножей; над ним кружат клинки."""
    s = Sprite()
    s.add('suit', poly([(17, 32), (47, 32), (53, 60), (11, 60)]))
    s.add('red', poly([(22, 36), (42, 36), (46, 60), (18, 60)]))
    for col in (21, 25, 39, 43):
        for row in (40, 46, 52):
            big_knife(s, col, row, 0, 1, 5)
    s.add('suit', poly([(27, 34), (37, 34), (37, 56), (27, 56)]))
    s.add('gold', poly([(27, 44), (37, 44), (37, 46), (27, 46)]))
    arm(s, 'suit', [(22, 34), (14, 30), (10, 24)], 'white')
    arm(s, 'suit', [(42, 34), (50, 30), (54, 24)], 'white')
    for (x, y, dx, dy) in [(4, 14, 1, -1), (16, 6, 1, 0), (46, 6, 1, 0), (58, 14, -1, -1)]:
        big_knife(s, x, y, dx, dy, 9)
    f = face_std(s, eye='open', mth='smirk', x=33, y=24)
    s.add('suit', ellipse(33, 16, 12, 4) | ellipse(33, 12, 8, 5))                # hood-hat
    face_finish(s, f)
    s.add('white', poly([(25, 19), (41, 19), (41, 26), (36, 28), (33, 26), (30, 28), (25, 26)]))   # white mask
    s.dots('eye', [(29, 22), (30, 22), (35, 22), (36, 22)])
    s.dots('red', [(28, 24), (37, 24)], 1)
    return s


def storm_master_3():
    """Пустынный вихрь: тюрбан с вуалью, широкие шаровары, крутится — шесть клинков оставляют дуги."""
    s = Sprite()
    for k in range(6):
        a = math.radians(k * 60)
        s.thin('white', [(int(32 + 22 * math.cos(a + t / 10)), int(34 + 20 * math.sin(a + t / 10))) for t in range(0, 6)])
        big_knife(s, 32 + 22 * math.cos(a + .6), 34 + 20 * math.sin(a + .6), -math.sin(a + .6), math.cos(a + .6), 8)
    leg(s, 'teal', [(28, 46), (25, 52), (25, 57)], (4.4, 3.6)); leg(s, 'teal', [(36, 46), (39, 52), (39, 57)], (4.4, 3.6))
    shoe(s, 'gold', 25, 61, -1); shoe(s, 'gold', 39, 61, 1)
    s.add('gold', poly(TORSO))
    s.add('red', poly([(21, 43), (43, 43), (43, 47), (21, 47)]))
    arm(s, 'teal', [(23, 36), (15, 38), (9, 36)])
    arm(s, 'teal', [(41, 36), (49, 34), (55, 36)])
    f = face_std(s, eye='sly', mth='smirk', x=33, y=24)
    s.add('red', ellipse(33, 15, 10.5, 6) | ellipse(33, 18.5, 9.5, 2.6))
    s.add('gold', ellipse(33, 14, 1.8))
    face_finish(s, f)
    s.add('teal', poly([(26, 26), (40, 26), (40, 31), (33, 33), (26, 31)]), flat=True)   # veil
    return s


def fw_master_1():
    """Пиротехник-мастеровой: кожаный фартук, очки на лбу, короб ракет за спиной, запускает ракету из трубы."""
    s = Sprite()
    burst(s, 52, 7, 7, ('red', 'glow', 'white'))
    s.add('leather', poly([(19, 26), (31, 26), (31, 44), (19, 44)]))           # rocket rack
    for x, m in [(21, 'red'), (25, 'blue'), (29, 'grn')]:
        s.add(m, poly([(x - 1.5, 18), (x + 1.5, 18), (x + 1.5, 27), (x - 1.5, 27)]))
        s.add('yel', poly([(x - 1.5, 18), (x + 1.5, 18), (x, 15)]))
    legs_std(s, 'leather', 'leather', 'black', curl=False)
    s.add('orange', poly(TORSO))
    s.add('leather', poly([(25, 36), (39, 36), (40, 51), (24, 51)]))
    s.dots('gold', [(28, 40), (36, 40)], 2)
    arm(s, 'orange', [(23, 36), (19, 41), (24, 44)])
    f = face_std(s, eye='open', mth='grin', x=33, y=24)
    s.add('dhair', ellipse(33, 16.5, 9, 4.2) | ellipse(25, 20, 2.3, 3.5) | ellipse(41, 20, 2.3, 3.5))
    s.add('grey', ellipse(29, 16, 2.6) | ellipse(37, 16, 2.6)); s.add('leather', poly([(24, 15), (42, 15), (42, 16), (24, 16)]), flat=True)
    s.add('red', capsule(40, 37, 52, 19, 3.0))
    s.add('gold', capsule(51, 20.5, 53, 18, 3.2))
    arm(s, 'orange', [(41, 37), (47, 35), (47, 30)])
    face_finish(s, f)
    s.dots('teal', [(29, 16), (37, 16)], 2)
    s.dots('dhair', [(30, 29), (31, 30), (32, 30), (33, 30), (34, 30), (35, 29)], 1)   # beard line
    s.thin('glow', [(54, 15), (53, 13), (55, 12)])
    return s


def fw_master_3():
    """Мастер огненных потех: красно-золотой халат, круглая шапка, посох «римская свеча» сыплет искрами, салют в небе."""
    s = Sprite()
    burst(s, 10, 9, 7, ('red', 'glow')); burst(s, 52, 6, 6, ('grn', 'white'))
    s.add('red', poly([(20, 33), (44, 33), (47, 60), (17, 60)]))
    s.add('gold', poly([(30, 33), (34, 33), (35, 60), (29, 60)]) | poly([(17, 56), (47, 56), (47, 60), (17, 60)]))
    s.dots('gold', [(22, 44), (24, 51), (40, 45), (42, 52)], 2)
    rod(s, 'brown', 48, 60, 48, 22)
    s.add('red', capsule(48, 22, 48, 16, 1.6)); s.add('gold', ellipse(48, 15, 1.5))
    arm(s, 'red', [(23, 36), (17, 41), (21, 45)])
    arm(s, 'red', [(41, 36), (45, 38), (47, 36)])
    f = face_std(s, eye='open', mth='smirk', x=33, y=24)
    s.add('suit', ellipse(33, 15.5, 9.5, 4.5)); s.add('red', ellipse(33, 11, 1.6))
    face_finish(s, f)
    s.dots('suit', [(29, 29), (30, 30), (36, 30), (37, 29)], 1)               # long moustache
    s.thin('glow', [(49, 12), (51, 10), (46, 10), (53, 13), (44, 12), (50, 7)])
    s.thin('orange', [(47, 9), (52, 8), (45, 14)])
    return s


def storm_east():
    """Шторм клинков: восточный мастер вырос; золотая кайма, лента на голове, вокруг него вихрем летает множество кунаев."""
    s = Sprite()
    for k in range(10):                                     # orbit of kunai
        a = math.radians(k * 36 + 10)
        rx, ry = 27, 25
        x, y = 32 + rx * math.cos(a), 33 + ry * math.sin(a)
        big_knife(s, x, y, -math.sin(a), math.cos(a), 9)
    s.thin('white', [(int(32 + 24 * math.cos(t / 14)), int(33 + 22 * math.sin(t / 14))) for t in range(0, 88, 2)])
    leg(s, 'navy', [(28, 46), (22, 51), (20, 58)], (3.8, 3.2)); shoe(s, 'black', 20, 61, -1, curl=False)
    leg(s, 'navy', [(36, 46), (42, 51), (44, 58)], (3.8, 3.2)); shoe(s, 'black', 44, 61, 1, curl=False)
    s.dots('white', [(19, 52), (20, 53), (45, 52), (44, 53)], 1)
    s.add('red', poly(TORSO))
    s.add('gold', poly([(29, 34), (35, 34), (35, 44), (29, 44)]) | poly([(21, 41), (43, 41), (43, 43), (21, 43)]))
    s.add('suit', poly([(21, 43), (43, 43), (43, 47), (21, 47)]) | limb([(40, 46), (45, 54)], 1.3))
    s.add('gold', ellipse(32, 45, 1.8))
    arm(s, 'skin', [(23, 36), (16, 32), (13, 26)])
    arm(s, 'skin', [(41, 36), (47, 36), (51, 33)])
    s.dots('white', [(15, 31), (14, 30), (16, 32), (47, 36), (48, 36), (49, 35)], 1)
    f = face_std(s, eye='sly', mth='smirk', x=33, y=24)
    s.add('suit', ellipse(33, 16.5, 9, 4) | ellipse(33, 10.5, 3.4) | ellipse(25, 20, 2.3, 3.5) | ellipse(41, 20, 2.3, 3.5))
    s.add('red', poly([(24, 15), (42, 15), (42, 17), (24, 17)]) | limb([(24, 16), (17, 19), (13, 17)], 1.1, 0.7))   # headband ribbon
    s.add('gold', poly([(30, 13), (36, 13), (36, 14.5), (30, 14.5)]))
    face_finish(s, f)
    return s


def fw_master_2():
    """Бомбардир: синий камзол, треуголка с пером, перевязь крупных петард, в одной руке горящая связка, в другой фитиль-пальник."""
    s = Sprite()
    burst(s, 52, 8, 7, ('red', 'glow', 'white')); burst(s, 10, 7, 5, ('blue', 'white'))
    s.add('navy', poly([(20, 40), (27, 40), (24, 58), (17, 56)]) | poly([(37, 40), (44, 40), (47, 56), (40, 58)]))
    leg(s, 'suit', [(28, 46), (26, 52), (25, 57)]); boot(s, 'leather', 25, 61, -1, 6)
    leg(s, 'suit', [(36, 46), (38, 52), (39, 57)]); boot(s, 'leather', 39, 61, 1, 6)
    s.add('navy', poly(TORSO))
    s.add('gold', {(32, 36), (32, 39), (32, 42)})
    s.add('leather', poly([(22, 44), (42, 44), (42, 47), (22, 47)]) | poly([(36, 45), (41, 45), (41, 50), (36, 50)]))
    s.add('leather', limb([(23, 34), (41, 46)], 2.2))                            # bandolier
    for i, m in enumerate(['red', 'yel', 'blue', 'red']):
        x, y = 25 + i * 4.3, 34.5 + i * 3
        s.add(m, poly([(x - 1.2, y - 2.5), (x + 1.2, y - 2.5), (x + 1.2, y + 2.5), (x - 1.2, y + 2.5)]))
        s.dots('white', [(int(x), int(y - 3))], 1)
    # left hand: linstock (slow match) with a glowing ember
    rod(s, 'brown', 15, 46, 9, 30)
    s.add('orange', ellipse(9, 29, 1.6)); s.thin('glow', [(8, 27), (10, 26), (7, 29)])
    arm(s, 'navy', [(23, 36), (17, 40), (14, 43)], 'white')
    s.add('red', ellipse(16, 40.5, 2.4, 2))                                     # red cuff
    # right hand: big bundle of three firecrackers, tied, fuse burning
    arm(s, 'navy', [(41, 36), (47, 31), (50, 25)], 'white')
    s.add('red', ellipse(47, 32.5, 2.4, 2))
    for k in range(3):
        x = 47 + k * 2.6
        s.add('red', poly([(x - 1.2, 11), (x + 1.2, 11), (x + 1.2, 23), (x - 1.2, 23)]))
        s.add('gold', poly([(x - 1.2, 10), (x + 1.2, 10), (x + 1.2, 12), (x - 1.2, 12)]))
    s.add('white', poly([(45.5, 17), (54, 17), (54, 18.5), (45.5, 18.5)]))
    s.thin('brown', [(50, 9), (50, 8), (51, 7)]); s.thin('glow', [(52, 6), (51, 5), (53, 5), (52, 4)])
    f = face_std(s, eye='open', mth='grin', x=33, y=24)
    s.add('suit', poly([(20, 17), (46, 17), (42, 13), (33, 9), (24, 13)]))      # tricorne
    s.add('gold', poly([(20, 17), (46, 17), (46, 18.5), (20, 18.5)]))
    s.add('red', limb([(27, 11), (21, 6), (17, 7)], 1.6, 0.8))                   # feather
    face_finish(s, f)
    s.dots('dhair', [(29, 28), (30, 28), (31, 28), (35, 28), (36, 28), (37, 28)], 1)   # moustache
    return s


UNITS = [
    ('Фокусник', 1, 'Уличный шут', 'Подмена: вместо движения меняется местами с союзником в радиусе 3.', [],
     [('1', 'Синий фрак, синяя шляпа с кроликом в руке', magician_1), ('2', 'Пуф! Плащ, дым и карты', magician_2), ('3', 'Уличный фокусник в капюшоне шута', magician_3)]),
    ('Иллюзионист', 2, 'Фокусник', 'Двойник: иллюзия себя на соседней клетке, враг её не отличает.', [],
     [('1', 'Пурпурный цилиндр и двойник рядом', illusionist_1), ('2', 'С зеркалом-отражением', illusionist_2), ('3', 'В капюшоне с шаром, тень-двойник', illusionist_3)]),
    ('Фантом', 3, 'Иллюзионист', 'Два двойника: пока жив хоть один, фантом получает −40% урона.', [],
     [('1', 'Полумаска «призрака оперы», два двойника', phantom_1), ('2', 'Капюшон без лица, светятся глаза', phantom_2), ('3', 'Маска-домино и карты', phantom_3)]),
    ('Мастер миражей', 4, 'Фантом', 'Мираж: раз за бой у каждого союзника появляется двойник на 2 хода.', [],
     [('1', 'Пустынный маг в тюрбане, марево', mirage_1), ('2', 'Магистр с призмой и радугой', mirage_2), ('3', 'Маг масок: маски парят вокруг', mirage_3)]),
    ('Напёрсточник', 3, 'Иллюзионист', 'Кручу-верчу: меняет местами до 3 своих юнитов и иллюзий, враги теряют цель.', [],
     [('1', 'За ящиком с тремя напёрстками', shell_1), ('2', 'Напёрстки в руках, шут в колпаке', shell_2), ('3', 'Напёрстки летают по кругу', shell_3)]),
    ('Жонглёр', 2, 'Фокусник', 'Бросок ножа: на 3 клетки, без штрафа вплотную.', [],
     [('1', 'Три булавы', juggler_1), ('2', 'Три ножа в воздухе', juggler_2), ('3', 'Метатель в полумаске, замах', juggler_3)]),
    ('Жонглёр клинков', 3, 'Жонглёр', 'Веер ножей: 3 ножа в разные цели, по 60%.', [],
     [('1', 'Цирковой метатель: веер из пяти больших ножей', knives_master_1), ('2', 'Ловкач в камзоле: веер в каждой руке', knives_master_2), ('3', 'Восточный мастер с кунаями', knives_master_3)]),
    ('Шторм клинков', 4, 'Жонглёр клинков', 'Шторм клинков: ножи во все 6 сторон.', [],
     [('1', 'Восточный мастер в вихре кунаев', storm_east), ('2', 'Танцовщица клинков', storm_master_1), ('3', 'Плащ в ножах и белая маска', storm_master_2), ('4', 'Пустынный вихрь в тюрбане', storm_master_3)]),
    ('Огнеглотатель', 3, 'Жонглёр', 'Огненный плевок: конус на 2 клетки, горение.', [],
     [('1', 'Факир с факелом, конус огня', fire_1), ('2', 'Жонглирует тремя факелами', fire_2), ('3', 'Шут-огнеглотатель с бутылью', fire_3)]),
    ('Фейерверкер', 4, 'Огнеглотатель', 'Салют: залп в область, горение и ослепление.', [],
     [('1', 'Мастеровой с коробом ракет и трубой', fw_master_1), ('2', 'Бомбардир: связка петард и фитиль', fw_master_2), ('3', 'Мастер потех с «римской свечой»', fw_master_3)]),
]
