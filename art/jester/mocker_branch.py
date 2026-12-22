#!/usr/bin/env python3
"""Jester branch, line of Насмешник: several 64x64 variants per unit."""
from pxkit import *

CX = 32


def rod(s, mat, x1, y1, x2, y2, r=0.75):
    s.add(mat, capsule(x1, y1, x2, y2, r), flat=True)


def base_legs(s, lm, rm, shoe_m=None, r=(3.4, 3.0), stance=0):
    leg(s, lm, [(27, 46), (24 - stance, 52), (23 - stance, 58)], r)
    leg(s, rm, [(37, 46), (40 + stance, 52), (41 + stance, 58)], r)
    shoe(s, shoe_m or lm, 23 - stance, 61, -1)
    shoe(s, shoe_m or rm, 41 + stance, 61, 1)


def face_std(s, paint=False, eye='open', mth='grin', nose=False, x=33, y=24, cheek=True):
    head(s, x, y, paint=paint)
    return (x - 1, y, eye, mth, nose, paint, cheek)


def face_finish(s, f):
    ex, ey, eye, mth, nose, paint, cheek = f
    eyes(s, ex, ey, eye, paint)
    if cheek and not paint:
        cheeks(s, ex, ey)
    mouth(s, ex, ey + 5, mth)
    if nose:
        s.add('nose', ellipse(ex + .5, ey + 3, 1.9))


# ============ Насмешник (тир 1): насмешка, враг бьёт только его ============
def mocker_1():
    """Клоун-дразнила: грим, красный нос, жабо, мешковатый костюм, тычет пальцем во врага."""
    s = Sprite()
    leg(s, 'grn', [(27, 45), (25, 51), (24, 56)], (4.4, 3.8)); leg(s, 'yel', [(37, 45), (39, 51), (40, 56)], (4.4, 3.8))
    boot(s, 'brown', 24, 61, -1, 5); boot(s, 'brown', 40, 61, 1, 5)
    s.add(halves(CX, 'grn', 'yel'), poly([(22, 33), (42, 33), (44, 42), (42, 48), (22, 48), (20, 42)]))
    for y in (37, 41, 45):
        s.add('red', ellipse(32, y, 1.7))
    arm(s, 'grn', [(23, 36), (18, 41), (25, 43)], r=(3.2, 2.8))            # hand on belly, laughing
    arm(s, 'yel', [(41, 36), (48, 35), (54, 33)], r=(3.2, 2.8))            # pointing at the enemy
    s.add('skin', {(57, 32), (58, 32), (59, 32)})
    ruff(s, 32, 31, 24, 4)
    s.add('hair', ellipse(23, 22, 4.5, 3.8) | ellipse(43, 22, 4.5, 3.8))
    f = face_std(s, paint=True, mth='big', nose=True)
    s.add('hair', ellipse(33, 16.5, 7, 2.6))
    s.add('red', poly([(27, 16), (38, 15), (38.5, 5)]))                       # tilted little cone hat
    s.add('gold', ellipse(38.5, 4.5, 2))
    face_finish(s, f)
    return s


def mocker_2():
    """Шут с жабо: капюшон как у уличного шута, красный нос, показывает «нос» и язык."""
    s = Sprite()
    leg(s, 'grn', [(28, 46), (31, 52), (35, 58)]); leg(s, 'yel', [(36, 46), (33, 52), (28, 58)])   # crossed legs
    shoe(s, 'yel', 28, 61, -1); shoe(s, 'grn', 36, 61, 1)
    s.add(halves(CX, 'grn', 'yel'), poly([(22, 34), (42, 34), (43, 44), (41, 49), (23, 49), (21, 44)]))
    s.add('brown', poly([(22, 44), (42, 44), (42, 46.5), (22, 46.5)]))
    arm(s, 'grn', [(23, 36), (17, 41), (21, 45)])                              # hand on hip
    hood(s, 32, 20, ('grn', 'yel'), tip=-1)
    ruff(s, 32, 31.5, 22, 4)
    f = face_std(s, eye='wink', mth='tongue', nose=True)
    fringe(s, 32, 20)
    arm(s, 'yel', [(41, 36), (47, 33), (42, 27)])                              # thumb on the nose
    s.add('skin', {(44, 25), (45, 24), (46, 25), (46, 23), (47, 24), (48, 25), (47, 22)})
    face_finish(s, f)
    s.thin('white', [(50, 22), (51, 20), (50, 26)])
    return s


# ============ Скоморох (тир 2): кривляние, уклонение ============
def skomoroh_1():
    """На моноцикле: ромбы, красный колпак с бубенцом, руки в стороны для равновесия."""
    s = Sprite()
    s.add('black', ellipse(32, 54, 8.5) - ellipse(32, 54, 6.3))
    for p in [((32, 54), (32, 48)), ((32, 54), (37, 57)), ((32, 54), (27, 57))]:
        s.thin('grey', line(*p[0], *p[1]))
    s.add('grey', limb([(32, 43), (32, 54)], 1.2))
    s.add('grey', ellipse(32, 54, 1.6))
    leg(s, 'lav', [(28, 40), (22, 44), (28, 49)], (3.2, 2.7)); shoe(s, 'red', 27, 52, 1, curl=True)
    leg(s, 'lav', [(36, 40), (39, 46), (35, 54)], (3.2, 2.7)); shoe(s, 'red', 34, 58, 1)
    s.add('red', ellipse(32, 42, 5, 2.2))                                       # seat
    s.add(diamonds('blue', 'yel', 4, 24, 28), poly([(24, 28), (40, 28), (41, 40), (23, 40)]))
    arm(s, diamonds('blue', 'yel', 3), [(25, 31), (17, 29), (10, 31)])
    arm(s, diamonds('yel', 'blue', 3), [(39, 31), (47, 29), (54, 31)])
    f = face_std(s, x=33, y=20)
    s.add('red', ellipse(32, 12, 10, 6.5) | limb([(28, 8), (22, 3), (15, 6)], 3.2, 1.4))
    s.add('gold', ellipse(13, 7.5, 2.1))
    fringe(s, 32, 16, low=True)
    face_finish(s, f[:3] + ('smirk',) + f[4:])
    return s


def skomoroh_2():
    """Полосатый: колпак о трёх рогах, жабо, пышные штаны, показывает пальцем вверх и хохочет."""
    s = Sprite()
    st = hstripes(['red', 'yel'], 2)
    leg(s, st, [(28, 46), (31, 52), (35, 57)], (3.2, 2.8)); leg(s, st, [(36, 46), (33, 52), (28, 57)], (3.2, 2.8))
    shoe(s, 'red', 28, 61, -1, bell=True); shoe(s, 'red', 36, 61, 1, bell=True)
    s.add(vstripes(['blue', 'yel'], 3), ellipse(32, 45, 11, 5))                # puffy shorts
    s.add(vstripes(['red', 'yel'], 3, 1), poly([(23, 33), (41, 33), (42, 42), (22, 42)]))
    bells_on(s, [(24, 49), (28, 50), (32, 50.5), (36, 50), (40, 49)])
    arm(s, vstripes(['red', 'yel'], 2), [(23, 35), (16, 33), (13, 26)], 'yel')  # pointing up
    s.add('yel', {(12, 22), (12, 21), (12, 20)})
    arm(s, vstripes(['yel', 'red'], 2), [(41, 35), (45, 40), (37, 41)], 'yel')  # hand on belly
    ruff(s, 32, 31, 22, 4)
    cap(s, 32, 19, [(-16, -8, 'blue', -11, -13), (16, -8, 'red', 11, -13), (4, -17, 'yel', 1, -13)], dome=('yel', 'blue'), band='blue')
    f = face_std(s, x=33, y=24)
    face_finish(s, f[:3] + ('big',) + f[4:])
    return s


def skomoroh_3():
    """Русский скоморох: красная рубаха с поясом, полосатые штаны, балалайка, мягкий колпак."""
    s = Sprite()
    st = vstripes(['blue', 'yel'], 2)
    leg(s, st, [(27, 46), (25, 52), (24, 57)], (3.6, 3.2)); leg(s, st, [(37, 46), (41, 51), (45, 55)], (3.6, 3.2))
    boot(s, 'red', 24, 61, -1, 5); boot(s, 'red', 45, 59, 1, 5)
    s.add('red', poly([(22, 32), (42, 32), (44, 48), (20, 48)]))
    s.add('yel', poly([(21, 41), (43, 41), (43, 43.5), (21, 43.5)]))
    s.add('gold', {(31, 33), (31, 35), (31, 37), (31, 39)})
    # balalaika across the body
    s.add('brown', poly([(16, 46), (28, 36), (31, 46)]))
    s.add('leather', limb([(28, 39), (43, 27)], 1.2))
    s.add('black', ellipse(25, 42, 1.4))
    arm(s, 'red', [(23, 35), (20, 40), (24, 43)])
    arm(s, 'red', [(41, 35), (44, 32), (41, 28)])
    f = face_std(s, x=33, y=22)
    s.add('grn', ellipse(32, 14, 10, 5.5) | limb([(30, 10), (37, 4), (45, 7)], 3.4, 1.6))
    s.add('gold', ellipse(46.5, 9, 2.1))
    s.add('white', poly([(22, 16), (42, 16), (42, 19), (22, 19)]))           # fur band
    face_finish(s, f[:3] + ('grin',) + f[4:])
    s.dots('hair', [(30, 29), (31, 29), (32, 30), (33, 30), (34, 29), (35, 29)], 1)   # moustache
    return s


# ============ Провокатор (тир 3): провокация ============
RB = halves(CX, 'red', 'blue')


def provoc_1():
    """С рапирой: красно-синий, жабо, колпак о трёх рогах, манит рукой, одна нога в танце."""
    s = Sprite()
    leg(s, diamonds('black', 'grey', 3), [(27, 46), (26, 52), (26, 58)]); shoe(s, 'red', 26, 61, -1, bell=True)
    leg(s, 'red', [(37, 46), (44, 49), (41, 54)]); shoe(s, 'red', 40, 57, 1, bell=True)
    s.add(halves(CX, vstripes(['blue', 'red'], 3), vstripes(['red', 'blue'], 3)), ellipse(32, 45, 10.5, 5))
    s.add(RB, poly([(23, 33), (41, 33), (42, 42), (22, 42)]))
    bells_on(s, [(23, 41), (28, 42), (36, 42), (41, 41)])
    arm(s, 'black', [(23, 35), (16, 34), (10, 30)], 'skin')                    # beckoning palm
    s.add('skin', {(7, 28), (8, 27), (9, 27)})
    rod(s, 'silver', 52, 30, 60, 5)
    arm(s, 'black', [(41, 35), (47, 34), (51, 31)], 'skin')
    s.add('gold', limb([(48, 33), (54, 29)], 1.2))
    ruff(s, 32, 31, 24, 4.5)
    cap(s, 32, 19, [(-16, -8, 'red', -11, -13), (16, -8, 'blue', 11, -13), (5, -17, 'red', 2, -13)], dome=('blue', 'red'), band='gold')
    f = face_std(s, eye='sly', mth='smirk', x=33, y=24)
    fringe(s, 32, 19, 'dhair')
    face_finish(s, f)
    return s


def provoc_2():
    """Выпад: стойка фехтовальщика, рапира вперёд, вторая рука за спиной поднята."""
    s = Sprite()
    leg(s, 'blue', [(29, 46), (22, 51), (17, 57)]); shoe(s, 'blue', 17, 61, -1, bell=True)
    leg(s, 'red', [(37, 46), (43, 51), (45, 57)]); shoe(s, 'red', 45, 61, 1, bell=True)
    arm(s, 'black', [(24, 36), (17, 31), (15, 24)], 'skin')
    s.add(RB, poly([(24, 33), (42, 34), (42, 47), (23, 47)]))
    s.add('gold', poly([(23, 43), (42, 43), (42, 45), (23, 45)]))
    rod(s, 'silver', 55, 37.5, 63, 37.5)
    arm(s, 'black', [(41, 37), (47, 38), (53, 37)], 'skin')
    s.add('gold', limb([(54, 34), (54, 40)], 1.1))
    ruff(s, 33, 31.5, 22, 4)
    cap(s, 33, 19, [(-16, -8, 'red', -11, -13), (16, -8, 'blue', 11, -13), (5, -17, 'red', 2, -13)], dome=('blue', 'red'), band='gold')
    s.shift = -3                          # make room on the right for a longer blade
    def longer_blade(px, y=37, extra=2):
        xs = [x for x in range(W) if px[x, y][3] and px[x, y][:3] == MAT['silver'][1]]
        end = max(xs)
        for x in range(end + 1, end + 1 + extra):
            px[x, y] = MAT['silver'][1] + (255,); px[x, y - 1] = K + (255,); px[x, y + 1] = K + (255,)
        px[end + 1 + extra, y] = K + (255,)
    s.fx = longer_blade
    f = face_std(s, eye='sly', mth='grin', x=35, y=24)
    fringe(s, 34, 19, 'dhair')
    face_finish(s, f)
    return s


# ============ Королевский шут (тир 4): правда в лицо ============
def king_1():
    """С маротой: жезл с головкой шута, зубчатый воротник с бубенцами, колпак-корона."""
    s = Sprite()
    leg(s, 'blue', [(28, 46), (27, 52), (27, 58)]); shoe(s, 'red', 27, 61, -1, bell=True)
    leg(s, 'red', [(36, 46), (38, 52), (39, 58)]); shoe(s, 'red', 39, 61, 1, bell=True)
    s.add(halves(CX, 'blue', 'red'), poly([(22, 34), (42, 34), (44, 49), (20, 49)]))
    s.add('gold', poly([(20, 46), (44, 46), (44, 48.5), (20, 48.5)]))
    rod(s, 'gold', 11.5, 60, 11.5, 20)
    arm(s, 'blue', [(23, 37), (17, 40), (12, 38)])
    s.add('skin', ellipse(11, 17, 3)); s.add('red', poly([(7, 15), (15, 15), (13, 9), (11, 13), (9, 9)]))
    s.add('gold', ellipse(9, 8.5, 1.3) | ellipse(13, 8.5, 1.3))
    arm(s, 'red', [(41, 37), (44, 41), (37, 42)])                               # hand on chest
    pts = [(18, 33), (46, 33), (44, 38), (40, 35), (36, 39), (32, 35), (28, 39), (24, 35), (20, 38)]
    s.add('red', poly(pts))
    bells_on(s, [(20, 39), (28, 40), (36, 40), (44, 39)])
    cap(s, 32, 19, [(-16, -8, 'red', -11, -13), (16, -8, 'red', 11, -13), (-7, -17, 'blue', -4, -13), (7, -17, 'blue', 4, -13)],
        dome=('red', 'red'), band='gold')
    f = face_std(s, eye='sly', mth='smirk', x=33, y=24)
    fringe(s, 32, 19, 'dhair')
    face_finish(s, f)
    return s


def king_2():
    """Пурпур и золото: горностаевый воротник, указывает маротой на врага: «правда в лицо»."""
    s = Sprite()
    leg(s, 'gold', [(28, 46), (26, 52), (24, 58)]); shoe(s, 'purple', 24, 61, -1, bell=True)
    leg(s, 'purple', [(36, 46), (39, 52), (41, 58)]); shoe(s, 'gold', 41, 61, 1, bell=True)
    s.add(halves(CX, diamonds('purple', 'gold', 4), 'purple'), poly([(22, 34), (42, 34), (44, 49), (20, 49)]))
    arm(s, 'purple', [(23, 37), (18, 42), (23, 45)])
    s.add('white', ellipse(32, 34, 13, 4.5))
    s.dots('black', [(23, 34), (28, 36), (34, 35), (39, 34), (42, 35)], 0)
    rod(s, 'gold', 45, 36, 59, 29)
    arm(s, 'gold', [(41, 37), (46, 37), (49, 34)])
    s.add('skin', ellipse(60, 26, 2.8)); s.add('purple', poly([(57, 25), (63, 25), (62, 20), (60, 23), (58, 20)]))
    cap(s, 32, 19, [(-16, -8, 'purple', -11, -13), (16, -8, 'gold', 11, -13), (4, -17, 'purple', 1, -13)], dome=('purple', 'gold'), band='white')
    f = face_std(s, eye='open', mth='smirk', x=33, y=24)
    fringe(s, 32, 19, 'hair')
    face_finish(s, f)
    s.thin('glow', [(62, 21), (63, 27), (58, 30)])
    return s


# ============ Задира (тир 3): отвечает на каждый удар ============
def bully_1():
    """С пузырём на палке: пляшет, колено вверх, бьёт пузырём-погремушкой."""
    s = Sprite()
    leg(s, 'yel', [(28, 46), (27, 52), (27, 58)]); shoe(s, 'red', 27, 61, -1, bell=True)
    leg(s, 'red', [(37, 46), (44, 45), (45, 52)]); shoe(s, 'red', 44, 55.5, 1, bell=True)
    s.add(halves(CX, hstripes(['red', 'black'], 2), hstripes(['yel', 'black'], 2)), poly([(23, 33), (41, 33), (42, 47), (22, 47)]))
    rod(s, 'brown', 16, 26, 6.5, 10.5)
    s.add('tan', ellipse(5, 7, 3.6, 4.2)); s.dots('red', [(4, 6), (5, 8), (6, 6)], 1)
    arm(s, 'red', [(23, 36), (18, 32), (16, 27)])
    arm(s, 'yel', [(41, 35), (48, 31), (52, 24)])
    hood(s, 32, 20, ('red', 'yel'), tip=1)
    collar(s, 32, 31, ('red', 'yel'))
    f = face_std(s, eye='open', mth='grin', x=33, y=24)
    fringe(s, 32, 20)
    face_finish(s, f)
    return s


def collar(s, cx, y, mats, n=5, w=20):
    x0 = cx - w / 2; step = w / n
    for i in range(n):
        a = x0 + i * step
        s.add(mats[i % 2], poly([(a, y), (a + step, y), (a + step / 2, y + 5)]))
        s.add('gold', ellipse(a + step / 2, y + 5.5, 1.3))


def bully_2():
    """Акробат: стойка на одной руке, ноги в стороны, ромбы, бубенцы."""
    s = Sprite()
    dm = diamonds('red', 'black', 3)
    leg(s, dm, [(29, 30), (21, 22), (13, 15)], (3.2, 2.8)); s.add('purple', poly([(8, 13), (13, 10), (15, 15), (11, 17)]))
    leg(s, 'purple', [(35, 30), (43, 21), (50, 13)], (3.4, 3.0)); s.add('red', poly([(48, 10), (55, 8), (54, 14), (51, 15)]))
    s.add('gold', ellipse(7, 12, 1.6) | ellipse(56, 7, 1.6))
    arm(s, 'purple', [(31, 44), (30, 52), (29, 58)], 'skin')                    # supporting arm
    s.add('yel', poly([(26, 56), (32, 56), (32, 58.5), (26, 58.5)]))
    s.add(halves(32, 'purple', 'red'), poly([(25, 28), (39, 28), (40, 44), (26, 46)]))
    bells_on(s, [(26, 30), (39, 30)])
    arm(s, 'purple', [(38, 40), (46, 38), (54, 34)])
    s.add('yel', poly([(52, 31), (57, 31), (57, 36), (52, 36)]))
    s.add('skin', ellipse(58, 33, 2.4))
    # head upside-down, tucked by the arm
    s.add(dm, ellipse(42, 52, 9, 7))
    s.add('red', limb([(46, 57), (52, 60), (56, 56)], 2.6, 1.3)); s.add('gold', ellipse(57, 55, 1.6))
    s.add('white', ellipse(42, 49, 6, 5.5))
    s.dots('eye', [(40, 48), (40, 49), (45, 48), (45, 49)])
    s.dots('mouth', [(41, 46), (42, 45), (43, 45), (44, 46)])
    s.add('nose', ellipse(42.5, 47, 1.3))
    return s


def bully_3():
    """Венецианец: бирюзовая маска-грим, листья-воротник, лютня и фонарь, высокие сапоги."""
    s = Sprite()
    tp = diamonds('teal', 'blue', 3)
    leg(s, tp, [(28, 45), (25, 50), (23, 53)], (3.6, 3.2)); leg(s, tp, [(36, 45), (39, 50), (41, 53)], (3.6, 3.2))
    boot(s, 'leather', 23, 61, -1, 8); boot(s, 'leather', 41, 61, 1, 8)
    s.add('black', poly([(17, 61), (25, 61), (25, 58), (17, 58)]) | {(16, 57), (16, 56)})
    s.add('black', poly([(39, 61), (48, 61), (48, 58), (39, 58)]) | {(48, 57), (48, 56)})
    s.add('leather', poly([(23, 33), (41, 33), (42, 46), (22, 46)]))
    s.dots('gold', [(31, 37), (32, 37), (33, 37), (31, 40), (32, 40), (33, 40)], 1)
    s.add('brown', poly([(22, 43), (42, 43), (42, 45), (22, 45)]))
    # lute on the left
    s.add('brown', ellipse(12, 44, 4.5, 5.5)); s.add('leather', limb([(12, 39), (12, 30)], 1.2)); s.add('black', ellipse(12, 44, 1.3))
    arm(s, 'teal', [(23, 36), (18, 39), (15, 41)], 'purple')
    # lantern on the right
    s.thin('gold', line(53, 33, 53, 37))
    s.add('gold', poly([(50, 38), (56, 38), (56, 45), (50, 45)])); s.add('glow', poly([(51.5, 39.5), (54.5, 39.5), (54.5, 43.5), (51.5, 43.5)]), True)
    arm(s, 'purple', [(41, 36), (47, 35), (52, 32)], 'purple')
    for i, (x, m) in enumerate([(21, 'red'), (25, 'teal'), (29, 'yel'), (35, 'teal'), (39, 'red'), (43, 'yel')]):
        s.add(m, ellipse(x, 33 + (i % 2), 3, 2.5))
    s.add(halves(32, 'blue', 'teal'), ellipse(32, 17, 10.5, 8) | limb([(26, 12), (19, 8), (17, 15)], 3, 1.4) | limb([(37, 11), (44, 4), (49, 9)], 3, 1.4))
    s.add('gold', ellipse(16.5, 17, 1.8) | ellipse(50, 11, 1.8))
    f = face_std(s, paint=True, eye='open', mth='smirk', x=33, y=24, cheek=False)
    face_finish(s, f)
    s.dots('teal', [(28, 22), (29, 22), (30, 23), (34, 22), (35, 22), (36, 23), (28, 25), (36, 25)], 1)
    s.thin('glow', [(48, 41), (58, 41), (53, 47)])
    return s


# ============ Кукольник (тир 4): управляет врагом ============
def puppet(s, x, yb, mat, helmet='grey', sword=False):
    leg(s, mat, [(x - 1, yb - 6), (x - 2, yb)], (1.2, 1.0)); leg(s, mat, [(x + 1, yb - 6), (x + 2, yb)], (1.2, 1.0))
    s.add(mat, poly([(x - 2.5, yb - 12), (x + 2.5, yb - 12), (x + 3, yb - 5), (x - 3, yb - 5)]))
    arm(s, mat, [(x - 2, yb - 11), (x - 5, yb - 8)], 'tan', (1.1, 1.0), 1.4)
    arm(s, mat, [(x + 2, yb - 11), (x + 5, yb - 9)], 'tan', (1.1, 1.0), 1.4)
    s.add('tan', ellipse(x, yb - 15, 2.6))
    if helmet:
        s.add(helmet, ellipse(x, yb - 16.5, 3, 2) | {(x, yb - 19)})
    s.dots('eye', [(x - 1, yb - 15), (x + 1, yb - 15)])
    if sword:
        s.thin('silver', line(x + 5, yb - 10, x + 9, yb - 19))
    return (x, yb - 19), (x - 5, yb - 8), (x + 5, yb - 9)


def puppeteer_1():
    """Кукловод: длинные хвосты колпака, руки над двумя марионетками-солдатами."""
    s = Sprite()
    ls = puppet(s, 9, 62, 'red', 'grey', True)
    rs = puppet(s, 55, 62, 'blue', 'grey', True)
    leg(s, hstripes(['lav', 'yel'], 2), [(28, 45), (27, 52), (27, 57)], (3.2, 2.8)); boot(s, 'tan', 27, 61, -1, 4)
    leg(s, hstripes(['lav', 'yel'], 2), [(36, 45), (37, 52), (37, 57)], (3.2, 2.8)); boot(s, 'tan', 37, 61, 1, 4)
    s.add('lav', poly([(23, 32), (41, 32), (43, 46), (37, 50), (33, 46), (28, 50), (21, 46)]))
    s.add('red', poly([(22, 39), (42, 39), (42, 42), (22, 42)]))
    arm(s, 'lav', [(23, 34), (15, 31), (9, 33)], 'skin', (3.0, 2.4))
    arm(s, 'lav', [(41, 34), (49, 31), (55, 33)], 'skin', (3.0, 2.4))
    for hx, targets in ((9, (ls[0], ls[1])), (55, (rs[0], rs[2]))):
        for i, t in enumerate(targets):
            s.thin('string', line(hx - 1 + 2 * i, 36, t[0], t[1] - 1))
    s.add('red', limb([(26, 14), (22, 22), (21, 32)], 2.8, 1.6) | limb([(38, 14), (42, 22), (43, 32)], 2.8, 1.6))
    s.add('gold', ellipse(21, 33.5, 1.8) | ellipse(43, 33.5, 1.8))
    s.add('red', ellipse(32, 15, 10, 7))
    f = face_std(s, mth='grin', x=33, y=22)
    fringe(s, 32, 17, 'dhair')
    face_finish(s, f)
    s.add('skin', set())
    s.dots('skin', [(33, 24), (34, 24), (35, 25), (36, 25)], 0)   # long nose
    return s


def puppeteer_2():
    """С крестовиной: шут слева, держит вагу над большой марионеткой-рыцарем справа."""
    s = Sprite()
    # big marionette knight
    kx = 47
    leg(s, 'grey', [(kx - 2, 48), (kx - 4, 56), (kx - 4, 61)], (1.8, 1.6)); leg(s, 'grey', [(kx + 2, 48), (kx + 4, 55), (kx + 6, 60)], (1.8, 1.6))
    s.add('blue', poly([(kx - 5, 35), (kx + 5, 35), (kx + 6, 49), (kx - 6, 49)]))
    s.add('gold', poly([(kx - 1, 37), (kx + 1, 37), (kx + 1, 47), (kx - 1, 47)]))
    arm(s, 'grey', [(kx - 5, 37), (kx - 9, 43)], 'grey', (1.6, 1.4), 1.8)
    arm(s, 'grey', [(kx + 5, 37), (kx + 10, 34)], 'grey', (1.6, 1.4), 1.8)
    s.thin('silver', line(kx + 11, 33, kx + 15, 22))
    s.add('grey', ellipse(kx, 29, 5, 5.5)); s.add('black', poly([(kx - 3, 29), (kx + 3, 29), (kx + 3, 30.5), (kx - 3, 30.5)]))
    s.add('red', limb([(kx, 24), (kx + 3, 20), (kx + 7, 21)], 1.6, 1.0))
    # jester
    leg(s, 'red', [(14, 46), (12, 52), (11, 58)]); shoe(s, 'red', 11, 61, -1, bell=True)
    leg(s, 'yel', [(22, 46), (24, 52), (25, 58)]); shoe(s, 'yel', 25, 61, 1, bell=True)
    s.add(halves(18, 'red', 'yel'), poly([(9, 34), (27, 34), (28, 48), (8, 48)]))
    arm(s, 'red', [(10, 37), (7, 42), (11, 45)])
    arm(s, 'yel', [(26, 36), (32, 30), (36, 22)])
    s.add('brown', limb([(31, 19), (42, 19)], 1.3) | limb([(36, 15), (37, 24)], 1.3))     # control bar
    for t in [(kx - 9, 43), (kx + 10, 34), (kx, 24), (kx - 5, 35)]:
        s.thin('string', line(min(max(t[0], 31), 42), 19, t[0], t[1]))
    hood(s, 18, 20, ('red', 'yel'), tip=-1, r=11)
    f = face_std(s, eye='sly', mth='grin', x=19, y=24)
    fringe(s, 18, 20, 'dhair')
    face_finish(s, f)
    return s


# ============ Пересмешник (тир 2): передразнить, повторяет умение врага ============
def mimic_1():
    """С маской на палочке: ромбы чёрно-белые, прячет лицо за чужой маской, в которую «перевоплощается»."""
    s = Sprite()
    leg(s, 'black', [(28, 46), (26, 52), (25, 58)]); shoe(s, 'black', 25, 61, -1, bell=True)
    leg(s, 'white', [(36, 46), (38, 52), (39, 58)]); shoe(s, 'white', 39, 61, 1, bell=True)
    s.add(diamonds('white', 'black', 4, 22, 34), poly([(22, 34), (42, 34), (43, 44), (41, 49), (23, 49), (21, 44)]))
    arm(s, 'black', [(41, 36), (46, 41), (40, 45)])                             # hand on hip
    rod(s, 'brown', 14, 44, 11, 31)
    arm(s, 'white', [(23, 36), (17, 40), (14, 43)])
    ruff(s, 32, 31, 22, 4)
    cap(s, 32, 19, [(-16, -8, 'black', -11, -13), (16, -8, 'teal', 11, -13)], dome=('black', 'teal'), band='white')
    f = face_std(s, eye='sly', mth='smirk', x=33, y=24)
    fringe(s, 32, 19, 'dhair')
    # the borrowed mask: ivory theatre mask with a gold rim and a ribbon
    s.add('red', limb([(16, 20), (19, 23), (18, 27)], 1.0, 0.8))
    s.add('gold', ellipse(10, 23.5, 7, 8.2))
    s.add('white', ellipse(10, 23.5, 5.6, 6.8), flat=True)
    face_finish(s, f)
    s.dots('white', [(6, 18), (7, 17), (8, 17), (12, 17), (13, 17), (14, 18), (5, 22), (15, 22)], 0)       # soft shading
    s.dots('eye', [(6, 21), (7, 21), (8, 21), (7, 20), (12, 21), (13, 21), (14, 21), (13, 20)])           # almond eye holes
    s.dots('gold', [(6, 19), (7, 18), (8, 18), (12, 18), (13, 18), (14, 19)], 0)                          # arched brows
    s.dots('red', [(6, 26), (7, 27), (8, 28), (9, 28), (10, 28), (11, 28), (12, 27), (13, 26)], 1)        # smile
    s.dots('red', [(5, 24), (15, 24)], 2)
    return s


def mimic_2():
    """С птицей-пересмешником на плече: передразнивает, рот «о», показывает на врага."""
    s = Sprite()
    leg(s, vstripes(['purple', 'grn'], 2), [(28, 46), (26, 52), (25, 58)]); shoe(s, 'purple', 25, 61, -1, bell=True)
    leg(s, vstripes(['grn', 'purple'], 2), [(36, 46), (38, 52), (39, 58)]); shoe(s, 'grn', 39, 61, 1, bell=True)
    s.add(halves(CX, 'purple', 'grn'), poly([(22, 34), (42, 34), (43, 44), (41, 49), (23, 49), (21, 44)]))
    s.add('gold', poly([(22, 44), (42, 44), (42, 46.5), (22, 46.5)]))
    arm(s, 'purple', [(23, 36), (15, 35), (9, 33)])
    s.add('skin', {(5, 32), (6, 32), (7, 32)})
    arm(s, 'grn', [(41, 36), (46, 41), (40, 45)])
    hood(s, 32, 20, ('purple', 'grn'), tip=-1)
    ruff(s, 32, 31.5, 22, 4)
    f = face_std(s, eye='open', mth='oh', x=33, y=24)
    fringe(s, 32, 20)
    # mockingbird on the right shoulder
    s.add('grey', limb([(44, 31), (40, 36)], 1.6, 0.9))
    s.add('grey', ellipse(46, 29, 4.2, 3.2))
    s.add('grey', ellipse(49, 25.5, 2.6))
    s.add('yel', {(52, 25), (53, 25), (52, 26)})
    face_finish(s, f)
    s.dots('white', [(44, 29), (45, 29), (46, 30), (47, 30)], 1)
    s.dots('eye', [(49, 25)])
    s.thin('white', [(55, 22), (56, 24), (55, 26)])
    return s


# ============ Чревовещатель (тир 3): ложный приказ ============
def dummy(s, x, y, hat='red', crown=False):
    """wooden ventriloquist doll; (x, y) = head centre"""
    s.add(hat if not crown else 'red', poly([(x - 4, y + 4), (x + 4, y + 4), (x + 5, y + 12), (x - 5, y + 12)]))
    s.add('tan', ellipse(x, y, 4.2, 4.6))
    if crown:
        s.add('gold', poly([(x - 4, y - 3), (x + 4, y - 3), (x + 4, y - 7), (x + 2, y - 5), (x, y - 8), (x - 2, y - 5), (x - 4, y - 7)]))
    else:
        s.add(hat, limb([(x - 1, y - 4), (x - 5, y - 8), (x - 8, y - 6)], 2.2, 1.1)); s.add('gold', ellipse(x - 8.5, y - 5, 1.5))
    return (x, y)


def dummy_face(s, x, y):
    """painted wooden face: big eyes, round red cheeks, hinged jaw lines"""
    kind = getattr(s, 'doll', (0, 0, ''))[2]
    if kind:
        s.dots('dhair', [(x - 3, y - 3), (x - 2, y - 3), (x + 2, y - 3), (x + 3, y - 3)], 1)     # painted brows
        s.dots('shine', [(x - 3, y - 1), (x + 3, y - 1), (x - 3, y - 2), (x + 3, y - 2)])        # eye whites
        s.dots('eye', [(x - 2, y - 1), (x + 2, y - 1), (x - 2, y - 2), (x + 2, y - 2)])          # pupils
        s.dots('red', [(x - 4, y + 1), (x - 3, y + 1), (x + 3, y + 1), (x + 4, y + 1)], 1)       # cheeks
        s.dots('mouth', [(x - 1, y + 2), (x, y + 2), (x + 1, y + 2)])
        s.dots('eye', [(x - 2, y + 2), (x - 2, y + 3), (x - 2, y + 4), (x + 2, y + 2), (x + 2, y + 3), (x + 2, y + 4)])   # jaw hinge lines
        s.dots('red', [(x, y - 7)], 1) if kind == 'king' else None
        s.dots('gold', [(x, y + 7), (x, y + 9)], 2)                                              # buttons
        return
    s.dots('eye', [(x - 2, y - 1), (x + 1, y - 1)])
    s.dots('red', [(x - 3, y + 1), (x + 2, y + 1)], 2)
    s.dots('eye', [(x - 1, y + 2), (x, y + 2), (x - 1, y + 3), (x, y + 3)])
    s.dots('tan', [(x - 1, y + 4), (x, y + 4)], 0)


def ventro_1():
    """С куклой-шутом на руке: кукла «кричит» приказ, сам он молчит и указывает, куда идти врагу."""
    s = Sprite()
    leg(s, 'purple', [(28, 46), (27, 52), (26, 58)]); shoe(s, 'purple', 26, 61, -1, bell=True)
    leg(s, 'teal', [(36, 46), (38, 52), (39, 58)]); shoe(s, 'teal', 39, 61, 1, bell=True)
    s.add(halves(CX, 'purple', 'teal'), poly([(22, 34), (42, 34), (43, 44), (41, 49), (23, 49), (21, 44)]))
    s.add('gold', {(32, 37), (32, 40), (32, 43)})
    arm(s, 'purple', [(23, 36), (17, 42), (13, 46)], hand=None)
    d = dummy(s, 12, 39, 'red')
    arm(s, 'teal', [(41, 36), (48, 35), (54, 33)])
    s.add('skin', {(57, 32), (58, 32), (59, 32)})
    ruff(s, 32, 31, 22, 4)
    cap(s, 32, 19, [(-16, -8, 'purple', -11, -13), (16, -8, 'teal', 11, -13), (4, -17, 'gold', 1, -13)], dome=('purple', 'teal'), band='gold')
    f = face_std(s, eye='sly', mth='smirk', x=34, y=24)
    fringe(s, 33, 19, 'dhair')
    face_finish(s, f)
    dummy_face(s, *d)
    s.thin('white', [(5, 33), (4, 35), (5, 37)])
    s.thin('glow', [(61, 30), (62, 32), (61, 34)])
    return s


def ventro_2():
    """Маэстро в цилиндре: кукла-король на руке отдаёт приказ, сам поднимает палец."""
    s = Sprite()
    leg(s, 'black', [(28, 46), (27, 52), (26, 58)]); shoe(s, 'black', 26, 61, -1)
    leg(s, 'black', [(36, 46), (38, 52), (39, 58)]); shoe(s, 'black', 39, 61, 1)
    s.add('red', poly([(22, 34), (42, 34), (44, 50), (38, 47), (32, 50), (26, 47), (20, 50)]))   # tailcoat
    s.add('white', poly([(29, 34), (35, 34), (34, 44), (30, 44)]))
    s.add('gold', {(32, 38), (32, 41)})
    arm(s, 'red', [(23, 36), (17, 33), (14, 27)])
    s.add('skin', {(13, 23), (13, 22), (13, 21)})
    arm(s, 'red', [(41, 36), (47, 41), (51, 45)], hand=None)
    d = dummy(s, 52, 38, crown=True)
    ruff(s, 32, 31, 18, 3.5)
    f = face_std(s, eye='open', mth='smirk', x=33, y=24)
    s.add('black', poly([(24, 17.5), (42, 17.5), (42, 19.5), (24, 19.5)]) | poly([(26.5, 4), (39.5, 4), (39, 18), (27, 18)]))
    s.add('gold', poly([(27, 14), (39, 14), (39, 16), (27, 16)]))
    s.add('gold', ellipse(41, 6, 1.7))
    face_finish(s, f)
    s.dots('hair', [(28, 21), (29, 21), (37, 21), (38, 21)], 1)
    dummy_face(s, *d)
    s.thin('white', [(58, 30), (59, 28), (60, 31), (59, 33)])
    return s


# ============ Зубоскал (тир 4): злая шутка, уклонение и оторопь врага ============
def grinner_1():
    """Хохочет во весь рот, держится за живот и тычет пальцем: ромбы, золото, колпак о трёх рогах."""
    s = Sprite()
    dm = diamonds('purple', 'red', 4, 22, 34)
    leg(s, 'red', [(28, 46), (26, 52), (25, 58)]); shoe(s, 'purple', 25, 61, -1, bell=True)
    leg(s, 'purple', [(36, 46), (38, 52), (39, 58)]); shoe(s, 'red', 39, 61, 1, bell=True)
    s.add(dm, poly([(22, 34), (42, 34), (44, 49), (20, 49)]))
    s.add('gold', poly([(20, 45), (44, 45), (44, 47.5), (20, 47.5)]))
    arm(s, 'red', [(23, 36), (18, 42), (25, 44)])
    arm(s, 'purple', [(41, 36), (48, 34), (54, 31)])
    s.add('skin', {(57, 30), (58, 30), (59, 29)})
    ruff(s, 32, 31.5, 24, 4)
    cap(s, 32, 19, [(-16, -8, 'purple', -11, -13), (16, -8, 'red', 11, -13), (4, -17, 'gold', 1, -13)], dome=('red', 'purple'), band='gold')
    f = face_std(s, eye='sly', mth='big', x=33, y=24)
    fringe(s, 32, 19, 'hair')
    face_finish(s, f)
    s.dots('white', [(30, 29), (31, 29), (32, 29), (33, 29), (34, 29)], 1)      # teeth
    s.thin('white', [(46, 18), (48, 16), (50, 19), (18, 17), (16, 15)])
    return s


def grinner_2():
    """Уворот: откинулся назад, удар проходит мимо, а он показывает язык."""
    s = Sprite()
    dm = diamonds('purple', 'red', 4)
    leg(s, 'red', [(31, 46), (37, 51), (33, 58)]); shoe(s, 'purple', 33, 61, -1, bell=True)
    leg(s, 'purple', [(36, 45), (43, 50), (45, 57)]); shoe(s, 'red', 45, 61, 1, bell=True)
    s.add(dm, poly([(19, 31), (31, 27), (40, 46), (29, 49)]))
    s.add('gold', poly([(28, 44), (39, 41), (40, 44), (29, 47)]))
    arm(s, 'red', [(21, 33), (13, 38), (7, 44)])
    arm(s, 'purple', [(29, 30), (37, 24), (45, 22)])
    ruff(s, 22, 28, 16, 3.5)
    cap(s, 19, 17, [(-14, -6, 'purple', -10, -11), (13, -11, 'red', 8, -14), (2, -16, 'gold', 0, -12)], dome=('red', 'purple'), band='gold', r=10)
    f = face_std(s, eye='wink', mth='tongue', x=20, y=21)
    fringe(s, 19, 16, 'hair')
    face_finish(s, f)
    s.thin('white', [(50, 30), (53, 31), (56, 32), (59, 33), (52, 36), (56, 37)])   # the miss: blade whoosh
    return s

def grinner_3():
    """Клоун-зубоскал: вырос из клоуна-дразнилы. Грим, красный нос, зубастая ухмылка, торт для злой шутки, пурпур и золото."""
    s = Sprite()
    dm = diamonds('purple', 'gold', 4, 20, 44)
    leg(s, dm, [(27, 45), (25, 51), (24, 56)], (4.6, 4.0)); leg(s, dm, [(37, 45), (39, 51), (40, 56)], (4.6, 4.0))
    boot(s, 'red', 24, 61, -1, 5); boot(s, 'red', 40, 61, 1, 5)
    s.add(halves(CX, 'purple', 'gold'), poly([(21, 33), (43, 33), (45, 42), (43, 48), (21, 48), (19, 42)]))
    for y in (37, 41, 45):
        s.add('red', ellipse(32, y, 1.8))
    arm(s, 'gold', [(42, 36), (47, 41), (40, 43)], r=(3.2, 2.8))                 # hand on belly
    arm(s, 'purple', [(22, 36), (15, 33), (12, 27)], r=(3.2, 2.8))               # pie held high
    s.add('grey', ellipse(11, 24.5, 6.5, 1.8))
    s.add('white', ellipse(11, 21.5, 5.5, 3))
    s.add('red', ellipse(11, 18, 1.6))
    s.add('gold', ellipse(32, 33.5, 13, 2.5))
    ruff(s, 32, 31, 26, 4)
    s.add('hair', ellipse(22, 22, 5, 4.2) | ellipse(44, 22, 5, 4.2))
    f = face_std(s, paint=True, mth='big', nose=True)
    s.add('hair', ellipse(33, 16.5, 7.5, 2.8))
    s.add('purple', poly([(26, 16.5), (40, 15.5), (39, 2)]))                     # tall cone hat
    s.add('gold', ellipse(39, 2.5, 2.2))
    face_finish(s, f)
    mo = [(27, 28), (37, 28)] + [(x, 29) for x in range(28, 37)] + [(28, 30), (36, 30)] + [(x, 31) for x in range(29, 36)]
    s.dots('mouth', mo)
    s.dots('white', [(x, 30) for x in range(29, 36)], 1)                       # toothy grin
    s.dots('white', [(31, 30), (33, 30)], 0)
    s.dots('gold', [(33, 10), (35, 13), (31, 13)], 2)                           # stars on the hat
    s.dots('white', [(8, 20), (10, 20), (13, 20)], 0)
    s.thin('white', [(48, 19), (50, 17), (52, 20)])
    return s


# ---------- stage line: Пересмешник (ч/б) -> Чревовещатель (полукостюм) -> Кукольник (костюм) ----------
def held_doll(s, x, y, kind='jester'):
    """ventriloquist doll held on the belly; (x, y) = doll head centre. kind: jester / king / mini"""
    body = {'jester': 'red', 'king': 'red', 'mini': diamonds('white', 'black', 2)}[kind]
    jacket = poly([(x - 5, y + 4), (x + 5, y + 4), (x + 5.5, y + 12), (x - 5.5, y + 12)])
    head = ellipse(x, y, 4.8, 5.2)
    # dark backing so the doll reads against the dark suit
    back = ellipse(x, y, 5.9, 6.3) | poly([(x - 6.5, y + 3), (x + 6.5, y + 3), (x + 7, y + 13), (x - 7, y + 13)])
    s.add('eye', back, flat=True)
    s.add(body, jacket)
    s.add('white', poly([(x - 3, y + 4), (x + 3, y + 4), (x, y + 8)]))           # collar
    s.add('tan', head)
    if kind == 'king':
        s.add('gold', poly([(x - 4.5, y - 3), (x + 4.5, y - 3), (x + 4.5, y - 8), (x + 2.2, y - 5.5), (x, y - 9), (x - 2.2, y - 5.5), (x - 4.5, y - 8)]))
    elif kind == 'mini':
        s.add('white', limb([(x - 1, y - 4), (x - 5, y - 8), (x - 8, y - 6)], 2.1, 1.1)); s.add('red', limb([(x + 1, y - 4), (x + 5, y - 8), (x + 8, y - 6)], 2.1, 1.1))
        s.add('gold', ellipse(x - 8.5, y - 5, 1.4) | ellipse(x + 8.5, y - 5, 1.4))
    else:
        s.add('red', limb([(x, y - 4), (x + 4, y - 8), (x + 8, y - 6)], 2.2, 1.1)); s.add('gold', ellipse(x + 8.5, y - 5, 1.5))
    s.doll = (x, y, kind)
    return (x, y)


def stage_legs(s, lm='suit', rm='suit', shoes='black'):
    leg(s, lm, [(28, 47), (27, 53), (27, 58)], (3.2, 2.9)); leg(s, rm, [(36, 47), (37, 53), (37, 58)], (3.2, 2.9))
    shoe(s, shoes, 27, 61, -1, curl=False); shoe(s, shoes, 37, 61, 1, curl=False)


def tophat(s, cx, y_brim, h=12, band='red'):
    s.add('suit', poly([(cx - 9, y_brim), (cx + 9, y_brim), (cx + 9, y_brim + 2), (cx - 9, y_brim + 2)]) |
          poly([(cx - 6, y_brim - h), (cx + 6, y_brim - h), (cx + 6, y_brim + 1), (cx - 6, y_brim + 1)]))
    s.add(band, poly([(cx - 6, y_brim - 3), (cx + 6, y_brim - 3), (cx + 6, y_brim - 1), (cx - 6, y_brim - 1)]))


def bowtie(s, cx, y, mat='red'):
    s.dots(mat, [(cx - 2, y), (cx - 1, y), (cx + 1, y), (cx + 2, y), (cx - 2, y + 1), (cx + 2, y + 1), (cx, y)], 1)


def ventro_s1():
    """Чревовещатель 1: чёрно-белый шут, кукла-шут двумя руками на животе, жабо, колпак ч/б."""
    s = Sprite()
    stage_legs(s, 'black', 'white', 'black')
    s.add(halves(CX, 'black', 'white'), poly([(22, 33), (42, 33), (43, 44), (41, 49), (23, 49), (21, 44)]))
    ruff(s, 32, 31, 22, 4)
    d = held_doll(s, 32, 40, 'jester')
    arm(s, 'black', [(23, 36), (19, 43), (26, 47)], 'white')
    arm(s, 'white', [(41, 36), (45, 43), (38, 47)], 'white')
    cap(s, 32, 19, [(-16, -8, 'black', -11, -13), (16, -8, 'white', 11, -13)], dome=('black', 'white'), band='red')
    f = face_std(s, eye='sly', mth='smirk', x=33, y=24)
    fringe(s, 32, 19, 'dhair')
    face_finish(s, f)
    dummy_face(s, *d)
    s.thin('glow', [(22, 36), (20, 34), (44, 36)])
    return s


def ventro_s2():
    """Чревовещатель 2: фрак поверх жилета в ромбах, жабо и маленький колпак, кукла-король на животе."""
    s = Sprite()
    s.add('suit', poly([(21, 40), (27, 40), (24, 55), (19, 53)]) | poly([(37, 40), (43, 40), (45, 53), (40, 55)]))   # coat tails
    stage_legs(s)
    s.add(diamonds('white', 'black', 3, 0, 0), poly([(26, 33), (38, 33), (38, 47), (26, 47)]))
    s.add('suit', poly([(21, 33), (27, 33), (28, 47), (22, 45)]) | poly([(37, 33), (43, 33), (42, 45), (36, 47)]))
    ruff(s, 32, 31, 20, 3.5)
    d = held_doll(s, 32, 40, 'king')
    arm(s, 'suit', [(23, 36), (19, 43), (26, 47)], 'white')
    arm(s, 'suit', [(41, 36), (45, 43), (38, 47)], 'white')
    cap(s, 32, 19, [(-15, -7, 'black', -10, -12), (15, -7, 'white', 10, -12)], dome=('black', 'white'), band='gold', r=10)
    f = face_std(s, eye='open', mth='smirk', x=33, y=24)
    fringe(s, 32, 19, 'dhair')
    face_finish(s, f)
    dummy_face(s, *d)
    return s


def ventro_s3():
    """Чревовещатель 3: строгий сценический костюм, цилиндр с бубенцом, монокль, кукла — его маленькая копия в ч/б колпаке."""
    s = Sprite()
    stage_legs(s)
    s.add('white', poly([(27, 33), (37, 33), (36, 47), (28, 47)]))
    s.add('suit', poly([(21, 33), (28, 33), (29, 48), (22, 47)]) | poly([(36, 33), (43, 33), (42, 47), (35, 48)]))
    d = held_doll(s, 32, 41, 'mini')
    arm(s, 'suit', [(23, 36), (19, 43), (26, 48)], 'white')
    arm(s, 'suit', [(41, 36), (45, 43), (38, 48)], 'white')
    f = face_std(s, eye='open', mth='smirk', x=33, y=23)
    s.add('dhair', ellipse(25, 21, 2.3, 3.5) | ellipse(41, 21, 2.3, 3.5))
    tophat(s, 33, 16, 12, 'red')
    s.add('gold', ellipse(41, 5, 1.7))
    face_finish(s, f)
    bowtie(s, 33, 31)
    s.dots('gold', [(34, 21), (35, 22), (36, 23), (37, 24)], 1)                 # monocle chain
    s.dots('eye', [(28, 21), (29, 21), (34, 21), (35, 21)])
    dummy_face(s, *d)
    return s


def archer_puppet(s, x, yb, cloak='grn'):
    """small marionette archer with a bow; returns string anchor points"""
    leg(s, 'brown', [(x - 1, yb - 6), (x - 2, yb)], (1.2, 1.0)); leg(s, 'brown', [(x + 1, yb - 6), (x + 2, yb)], (1.2, 1.0))
    s.add(cloak, poly([(x - 3, yb - 12), (x + 3, yb - 12), (x + 3.5, yb - 5), (x - 3.5, yb - 5)]))
    arm(s, cloak, [(x - 2, yb - 11), (x - 5, yb - 11)], 'tan', (1.1, 1.0), 1.3)
    arm(s, cloak, [(x + 2, yb - 11), (x + 4, yb - 9)], 'tan', (1.1, 1.0), 1.3)
    s.add('tan', ellipse(x, yb - 15, 2.6))
    s.add(cloak, ellipse(x, yb - 16.5, 3.1, 2.4) | {(x + 2, yb - 19), (x + 3, yb - 18)})
    bow = [(x - 6, yb - 16), (x - 7, yb - 15), (x - 7, yb - 14), (x - 7, yb - 13), (x - 7, yb - 12), (x - 7, yb - 11), (x - 7, yb - 10), (x - 7, yb - 9), (x - 6, yb - 8)]
    s.thin('brown', bow); s.thin('white', [(x - 6, yb - 15 + i) for i in range(7)])
    s.dots('eye', [(x - 1, yb - 15), (x + 1, yb - 15)])
    return (x, yb - 19), (x - 5, yb - 11), (x + 4, yb - 9)


def knight_puppet(s, x, yb):
    return puppet(s, x, yb, 'blue', 'grey', True)


def cross_bar(s, x, y):
    s.add('brown', limb([(x - 5, y), (x + 5, y)], 1.2) | limb([(x, y - 3), (x, y + 4)], 1.2))


def strings(s, bar, targets):
    bx, by = bar
    for i, t in enumerate(targets):
        s.thin('string', line(bx - 4 + 8 * i / max(1, len(targets) - 1), by + 1, t[0], t[1] - 1))


def puppeteer_s1():
    """Кукольник 1: фрак и цилиндр, белые перчатки, обе руки вверх: слева рыцарь, справа лучник."""
    s = Sprite()
    kp = knight_puppet(s, 9, 62); ap = archer_puppet(s, 56, 62)
    s.add('suit', poly([(21, 40), (27, 40), (24, 56), (19, 54)]) | poly([(37, 40), (43, 40), (45, 54), (40, 56)]))
    stage_legs(s)
    s.add('white', poly([(27, 33), (37, 33), (36, 47), (28, 47)]))
    s.add('suit', poly([(21, 33), (28, 33), (29, 48), (22, 47)]) | poly([(36, 33), (43, 33), (42, 47), (35, 48)]))
    s.add('red', {(32, 37), (32, 40), (32, 43)})
    arm(s, 'suit', [(23, 35), (16, 30), (11, 23)], 'white')
    arm(s, 'suit', [(41, 35), (48, 30), (53, 23)], 'white')
    cross_bar(s, 10, 19); cross_bar(s, 54, 19)
    strings(s, (10, 21), [kp[1], kp[0], kp[2]]); strings(s, (54, 21), [ap[1], ap[0], ap[2]])
    f = face_std(s, eye='sly', mth='smirk', x=33, y=23)
    s.add('dhair', ellipse(25, 21, 2.3, 3.5) | ellipse(41, 21, 2.3, 3.5))
    tophat(s, 33, 16, 12, 'red')
    face_finish(s, f)
    bowtie(s, 33, 31)
    return s


def puppeteer_s2():
    """Кукольник 2: фрак пополам чёрный и белый, жабо, ч/б колпак с золотыми бубенцами, марионетки висят над сценой."""
    s = Sprite()
    kp = knight_puppet(s, 9, 57); ap = archer_puppet(s, 56, 57)
    s.add(halves(CX, 'suit', 'white'), poly([(21, 40), (27, 40), (24, 56), (19, 54)]) | poly([(37, 40), (43, 40), (45, 54), (40, 56)]))
    stage_legs(s, 'suit', 'white', 'black')
    s.add(halves(CX, 'suit', 'white'), poly([(21, 33), (43, 33), (42, 48), (22, 48)]))
    s.add('gold', {(32, 37), (32, 40), (32, 43)})
    arm(s, 'suit', [(23, 35), (16, 30), (11, 23)], 'white')
    arm(s, 'white', [(41, 35), (48, 30), (53, 23)], 'white')
    cross_bar(s, 10, 19); cross_bar(s, 54, 19)
    strings(s, (10, 21), [kp[1], kp[0], kp[2]]); strings(s, (54, 21), [ap[1], ap[0], ap[2]])
    ruff(s, 32, 31, 20, 3.5)
    cap(s, 32, 18, [(-14, -8, 'suit', -9, -13), (14, -8, 'white', 9, -13)], dome=('suit', 'white'), band='gold', r=10)
    f = face_std(s, eye='sly', mth='smirk', x=33, y=24)
    fringe(s, 32, 19, 'dhair')
    face_finish(s, f)
    return s


def puppeteer_s3():
    """Кукольник 3: директор театра: длинный сюртук, плащ с красной подкладкой, жилет в ромбах, цилиндр; рыцарь в одной руке, лучник в другой."""
    s = Sprite()
    kp = knight_puppet(s, 9, 62); ap = archer_puppet(s, 56, 62)
    s.add('red', poly([(18, 34), (46, 34), (49, 58), (15, 58)]))                     # cape lining
    s.add('suit', poly([(18, 34), (22, 34), (19, 58), (15, 58)]) | poly([(42, 34), (46, 34), (49, 58), (45, 58)]))
    stage_legs(s)
    s.add(diamonds('white', 'black', 3), poly([(27, 33), (37, 33), (36, 47), (28, 47)]))
    s.add('suit', poly([(21, 33), (28, 33), (29, 50), (22, 50)]) | poly([(36, 33), (43, 33), (42, 50), (35, 50)]))
    arm(s, 'suit', [(23, 35), (17, 32), (12, 27)], 'white')
    arm(s, 'suit', [(41, 35), (48, 33), (53, 29)], 'white')
    cross_bar(s, 11, 23); cross_bar(s, 54, 25)
    strings(s, (11, 25), [kp[1], kp[0], kp[2]]); strings(s, (54, 27), [ap[1], ap[0], ap[2]])
    s.add('white', ellipse(32, 32.5, 6.5, 2.5))
    f = face_std(s, eye='open', mth='grin', x=33, y=23)
    s.add('dhair', ellipse(25, 21, 2.3, 3.5) | ellipse(41, 21, 2.3, 3.5))
    tophat(s, 33, 16, 13, 'gold')
    face_finish(s, f)
    s.dots('dhair', [(30, 28), (31, 28), (35, 28), (36, 28)], 1)
    return s


UNITS = [
    ('Насмешник', 1, 'Уличный шут', 'Насмешка: один враг в радиусе 3 следующий ход бьёт только шута.',
     ['Задира2.png'],
     [('1', 'Акробат на одной руке', bully_2), ('2', 'Шут с жабо: «нос» и язык', mocker_2)]),
    ('Скоморох', 2, 'Насмешник', 'Кривляние: уклонение +15%, промахнувшийся теряет урон.',
     ['Скоморох.png', 'Скоморох2.png'],
     [('1', 'На моноцикле', skomoroh_1), ('2', 'Полосатый хохотун', skomoroh_2), ('3', 'Русский скоморох с балалайкой', skomoroh_3)]),
    ('Провокатор', 3, 'Скоморох', 'Провокация: враги вокруг бьют только его.',
     ['правокатор.png'],
     [('1', 'С рапирой, манит рукой', provoc_1), ('2', 'Выпад рапирой', provoc_2)]),
    ('Королевский шут', 4, 'Провокатор', 'Правда в лицо: снимает с врага все усиления.',
     ['Королевский шут.png'],
     [('1', 'Красно-синий с маротой', king_1), ('2', 'Пурпур и золото, марота на врага', king_2)]),
    ('Задира', 3, 'Скоморох', 'Ответ на удар: отвечает на каждую атаку вплотную.',
     ['Screenshot from 2026-12-20 16-37-25.png', 'задира.png', 'Задира .png'],
     [('1', 'Клоун-дразнила', mocker_1), ('2', 'Пляшет с пузырём на палке', bully_1), ('3', 'Венецианец с лютней и фонарём', bully_3)]),
    ('Зубоскал', 4, 'Задира', 'Злая шутка: уклонение +20%, промахнувшийся с шансом 30% пропускает ход.',
     [],
     [('1', 'Клоун-зубоскал с тортом', grinner_3), ('2', 'Хохочет во весь рот', grinner_1), ('3', 'Уворот с языком', grinner_2)]),
    ('Пересмешник', 2, 'Насмешник', 'Передразнить: повторяет последнее умение врага с силой 70%.',
     [],
     [('1', 'С чужой маской на палочке', mimic_1), ('2', 'С птицей-пересмешником', mimic_2)]),
    ('Чревовещатель', 3, 'Пересмешник', 'Ложный приказ: враг делает 2 шага туда, куда укажет шут.',
     [],
     [('1', 'Ч/б шут, кукла-шут на животе', ventro_s1), ('2', 'Фрак и жилет в ромбах, кукла-король', ventro_s2), ('3', 'Цилиндр и монокль, кукла-копия', ventro_s3), ('4', 'Прежний: кукла на одной руке', ventro_1)]),
    ('Кукольник', 4, 'Чревовещатель', 'Кукловод: берёт врага под управление.',
     ['Кукольник.png'],
     [('1', 'Фрак и цилиндр: рыцарь и лучник', puppeteer_s1), ('2', 'Ч/б фрак с жабо и колпаком', puppeteer_s2), ('3', 'Директор театра в плаще', puppeteer_s3), ('4', 'Прежний: вага над рыцарем', puppeteer_2)]),
]
