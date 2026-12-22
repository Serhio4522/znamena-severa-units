#!/usr/bin/env python3
"""Jester branch, line of Карманник: 3 variants per unit, 64x64. Each picture shows the unit's ability."""
from pxkit import *
from mocker_branch import rod, face_std, face_finish, tophat, bowtie, CX
from magician_branch import TORSO, legs_std, cape, hair_sides, sparkle, smoke, knife, big_knife


# ---------------- props ----------------
def coin(s, x, y, r=1.7):
    s.add('gold', ellipse(x, y, r))


def coins(s, pts, r=1.5):
    for x, y in pts:
        coin(s, x, y, r)


def purse(s, x, y, mat='brown', r=3.2, tie='gold'):
    s.add(mat, ellipse(x, y + 1, r, r * 1.05) | poly([(x - 1.5, y - r), (x + 1.5, y - r), (x + 2.5, y - r - 2), (x - 2.5, y - r - 2)]))
    s.add(tie, poly([(x - 2, y - r + .2), (x + 2, y - r + .2), (x + 2, y - r + 1.4), (x - 2, y - r + 1.4)]))
    s.dots('gold', [(int(x), int(y + 1))], 1)


def card(s, x, y, suit='red', w=4, h=6, back=False):
    s.add('red' if back else 'white', poly([(x - w / 2, y - h / 2), (x + w / 2, y - h / 2), (x + w / 2, y + h / 2), (x - w / 2, y + h / 2)]), flat=True)
    if back:
        s.dots('white', [(int(x), int(y))], 1)
    else:
        s.dots('red' if suit == 'red' else 'black', [(int(x), int(y)), (int(x), int(y) - 1)], 1)


def flatcap(s, cx, y, mat='grey', d=1):
    s.add(mat, ellipse(cx, y, 9, 4) | poly([(cx, y + 1), (cx + 11 * d, y + 1.5), (cx + 11 * d, y + 3), (cx, y + 3)]))
    s.dots(mat, [(cx - 3, y - 2), (cx + 2, y - 2)], 2)


def visor(s, cx, y, mat='grn'):
    """dealer's green eyeshade"""
    s.add(mat, poly([(cx - 9, y), (cx + 9, y), (cx + 13, y + 3.5), (cx - 4, y + 3.5)]))
    s.add('white', poly([(cx - 9, y - 1.5), (cx + 9, y - 1.5), (cx + 9, y), (cx - 9, y)]))


def domino(s, x=33, y=24, mat='black'):
    """eye mask over the face; call before face_finish, then eyes_white()"""
    s.add(mat, poly([(x - 9, y - 1.5), (x + 8, y - 1.5), (x + 8, y + 2.2), (x + 2, y + 2.5), (x, y + 1), (x - 2, y + 2.5), (x - 9, y + 2.2)]))


def eyes_white(s, x=33, y=24):
    s.dots('shine', [(x - 4, y), (x - 4, y + 1), (x + 2, y), (x + 2, y + 1)])


def sleeve_garter(s, pts, mat='red'):
    s.dots(mat, pts, 1)


def crown(s, cx, y, w=12, mat='gold', gem='red'):
    s.add(mat, poly([(cx - w / 2, y), (cx + w / 2, y), (cx + w / 2, y - 5), (cx + w / 4, y - 2.5), (cx, y - 6), (cx - w / 4, y - 2.5), (cx - w / 2, y - 5)]))
    s.dots(gem, [(int(cx), int(y - 2))], 1)


def lockpicks(s, x, y):
    s.add('silver', limb([(x, y), (x + 5, y - 3)], .6), flat=True)
    s.add('silver', limb([(x, y + 1), (x + 6, y)], .6), flat=True)
    s.add('gold', ellipse(x, y + .5, 1.8))


def safe(s, x, y, w=14, h=13):
    s.add('grey', poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)]))
    s.add('black', poly([(x + 2, y + 2), (x + w - 2, y + 2), (x + w - 2, y + h - 2), (x + 2, y + h - 2)]))
    s.add('silver', ellipse(x + w / 2, y + h / 2, 3.2))
    s.dots('black', [(int(x + w / 2), int(y + h / 2) - 2), (int(x + w / 2), int(y + h / 2))], 0)
    s.add('silver', poly([(x + w - 4, y + h / 2 - 1), (x + w - 2.5, y + h / 2 - 1), (x + w - 2.5, y + h / 2 + 3), (x + w - 4, y + h / 2 + 3)]))


def chest(s, x, y, w=16, h=10, open_=True):
    s.add('brown', poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)]))
    s.add('gold', poly([(x, y + 3), (x + w, y + 3), (x + w, y + 4.5), (x, y + 4.5)]))
    s.add('gold', poly([(x + w / 2 - 1.5, y + 3), (x + w / 2 + 1.5, y + 3), (x + w / 2 + 1.5, y + 7), (x + w / 2 - 1.5, y + 7)]))
    if open_:
        s.add('brown', poly([(x, y), (x + w, y), (x + w + 1, y - 6), (x + 1, y - 6)]))
        coins(s, [(x + 3, y - 1), (x + 6, y - 2), (x + 9, y - 1), (x + 12, y - 2), (x + 7.5, y - 4)], 1.8)


def potion(s, x, y, mat='red'):
    s.add(mat, ellipse(x, y + 1, 2.6))
    s.add('white', poly([(x - 1, y - 4), (x + 1, y - 4), (x + 1, y - 1), (x - 1, y - 1)]))
    s.add('brown', poly([(x - 1.2, y - 5.5), (x + 1.2, y - 5.5), (x + 1.2, y - 4), (x - 1.2, y - 4)]))
    s.dots('shine', [(int(x - 1), int(y))])


def sack(s, x, y, mat='tan', r=6):
    s.add(mat, ellipse(x, y, r, r * .95) | poly([(x - 2, y - r), (x + 2, y - r), (x + 3, y - r - 3), (x - 3, y - r - 3)]))
    s.add('brown', poly([(x - 2.5, y - r + .5), (x + 2.5, y - r + .5), (x + 2.5, y - r + 1.8), (x - 2.5, y - r + 1.8)]))
    s.dots(mat, [(int(x - 2), int(y + 1)), (int(x + 1), int(y + 3))], 0)


def aura(s, x, y, r, mat='teal'):
    pts = [(int(round(x + r * math.cos(a / 10))), int(round(y + r * math.sin(a / 10)))) for a in range(0, 63, 3)]
    s.thin(mat, pts)


# ---------- bodies ----------
def street_body(s, coat='brown', pants='grey', shoes='black', long_coat=True):
    if long_coat:
        s.add(coat, poly([(21, 40), (27, 40), (25, 56), (18, 55)]) | poly([(37, 40), (43, 40), (46, 55), (39, 56)]))
    legs_std(s, pants, pants, shoes, curl=False)
    s.add(coat, poly(TORSO))


# =================== Карманник (тир 1): каждый удар крадёт золото ===================
def pick_1():
    """Уличный мальчишка: сюртук не по росту, кепи набок, тянет срезанный кошель, монеты сыплются."""
    s = Sprite()
    street_body(s, 'brown', 'grey', 'black')
    s.add('white', poly([(29, 34), (35, 34), (34, 42), (30, 42)]))
    s.add('red', poly([(27, 33), (38, 33), (37, 35.5), (28, 35.5)]))                 # scarf
    s.add('red', limb([(30, 35), (26, 41)], 1.2, .8))
    s.dots('tan', [(25, 47), (26, 47), (39, 44), (40, 44)], 1)                          # patches
    arm(s, 'brown', [(23, 36), (18, 41), (17, 46)], r=(3.2, 2.9))                       # sleeve too long
    arm(s, 'brown', [(41, 36), (47, 35), (52, 31)], r=(3.2, 2.9))
    purse(s, 55, 27, 'purple', 3.6)
    s.thin('tan', [(55, 31), (56, 33), (56, 34)])                                       # cut string
    coins(s, [(58, 35), (60, 39), (57, 41)], 1.5)
    knife(s, 15, 47, -1, 1, 5)
    f = face_std(s, eye='sly', mth='smirk', x=33, y=24)
    flatcap(s, 33, 16.5, 'grey', 1)
    s.add('hair', poly([(25, 19), (31, 19), (28, 22)]) | poly([(30, 19), (36, 19), (33, 21.5)]))
    face_finish(s, f)
    s.dots('brown', [(29, 28), (37, 27)], 1)                                            # freckle/dirt
    return s


def pick_2():
    """Ловкач в капюшоне: длинные пальцы, крадёт монету прямо в прыжке, на поясе гроздь чужих кошельков."""
    s = Sprite()
    s.add('grn', poly([(20, 34), (44, 34), (47, 52), (17, 52)]))                        # short cloak
    legs_std(s, 'brown', 'brown', 'leather', stance=2, curl=False)
    s.add('leather', poly(TORSO))
    s.add('brown', poly([(21, 44), (43, 44), (43, 46.5), (21, 46.5)]))
    for i, m in enumerate(['red', 'blue', 'purple']):
        purse(s, 24 + i * 5, 50, m, 2.2, 'gold')
    arm(s, 'leather', [(23, 36), (16, 33), (12, 28)], r=(2.7, 2.3))
    coin(s, 10, 22, 2)
    s.thin('glow', [(9, 19), (11, 18), (13, 20)])
    arm(s, 'leather', [(41, 36), (47, 41), (53, 41)], r=(2.7, 2.3))
    s.add('skin', {(56, 40), (57, 40), (56, 42), (57, 42)})                             # long fingers
    f = face_std(s, eye='sly', mth='grin', x=33, y=25)
    hood(s, 33, 21, ('grn', 'grn'), tip=0, r=11)
    s.add('skin', ellipse(33, 25, 7.4, 6.8))
    face_finish(s, f)
    return s


def pick_3():
    """Карманница: косынка, кольца-серьги, подбрасывает монету; украденная нитка жемчуга на пальце."""
    s = Sprite()
    s.add('dhair', poly([(23, 22), (43, 22), (45, 40), (21, 40)]))                      # long hair behind
    s.add('red', poly([(22, 44), (42, 44), (47, 58), (17, 58)]))                        # skirt
    s.add('yel', poly([(24, 50), (26, 50), (24, 58), (21, 58)]) | poly([(36, 50), (38, 50), (42, 58), (39, 58)]))
    shoe(s, 'black', 25, 61, -1, False); shoe(s, 'black', 39, 61, 1, False)
    s.add('white', poly([(23, 34), (41, 34), (42, 45), (22, 45)]))
    s.add('black', poly([(25, 36), (39, 36), (38, 45), (26, 45)]))                      # bodice
    s.dots('gold', [(32, 38), (32, 41)], 1)
    arm(s, 'white', [(23, 36), (18, 40), (21, 44)], r=(2.7, 2.3))                       # hand on hip
    arm(s, 'white', [(41, 36), (47, 32), (49, 27)], r=(2.7, 2.3))
    coin(s, 49, 18, 2.1); s.thin('glow', [(47, 21), (51, 21), (49, 15)])
    for x, y in [(50, 29), (52, 31), (53, 34), (55, 35), (56, 33), (56, 30)]:
        s.add('white', ellipse(x, y, 1.1))                                              # pearls
    f = face_std(s, eye='wink', mth='grin', x=33, y=24)
    s.add('purple', ellipse(33, 17.5, 9.5, 4.5) | poly([(24, 18), (42, 18), (44, 21), (22, 21)]))
    s.add('purple', limb([(41, 19), (46, 23)], 1.3, .8))
    s.dots('yel', [(30, 16), (36, 17), (27, 19)], 1)
    face_finish(s, f)
    s.add('gold', {(24, 29), (42, 29)})
    return s


# =================== Плут (тир 2): снимает с врага усиление и забирает себе ===================
def rogue_1():
    """Плут в маске-домино: тянет к себе светящийся знак-усиление, по нему уже идёт сияние."""
    s = Sprite()
    street_body(s, 'purple', 'suit', 'black', long_coat=False)
    s.add('yel', poly([(29, 34), (35, 34), (34, 46), (30, 46)]))
    s.add('black', poly([(21, 44), (43, 44), (43, 46.5), (21, 46.5)]))
    arm(s, 'purple', [(41, 36), (47, 33), (52, 30)], r=(2.8, 2.4))
    s.thin('teal', [(54, 29), (56, 28), (58, 27), (59, 25)])
    s.add('teal', poly([(56, 18), (61, 18), (61, 22), (58.5, 25), (56, 22)]), flat=True)  # stolen shield-rune
    s.dots('white', [(58, 20), (59, 20), (58, 21)], 1)
    arm(s, 'purple', [(23, 36), (17, 40), (15, 45)], r=(2.8, 2.4))
    knife(s, 15, 46, -1, 1.4, 6)
    aura(s, 32, 40, 15, 'teal')
    f = face_std(s, eye='open', mth='smirk', x=33, y=24)
    s.add('dhair', ellipse(33, 16.5, 9, 4.2) | ellipse(25, 19, 2.2, 3.5))
    s.add('purple', poly([(23, 16), (43, 16), (41, 12), (25, 12)]) | ellipse(33, 11, 6, 2.5))
    s.add('red', limb([(41, 13), (47, 7), (50, 8)], 1.6, .8))
    domino(s, 33, 24); face_finish(s, f); eyes_white(s)
    return s


def rogue_2():
    """Плут в краденом рыцарском шлеме не по размеру и с чужим щитом, довольно ухмыляется."""
    s = Sprite()
    street_body(s, 'grn', 'brown', 'leather', long_coat=False)
    s.dots('tan', [(25, 40), (26, 41), (38, 46)], 1)
    arm(s, 'grn', [(41, 36), (47, 39), (51, 37)], r=(2.8, 2.4))
    s.add('blue', poly([(46, 32), (58, 32), (58, 42), (52, 48), (46, 42)]))              # stolen shield
    s.add('gold', poly([(51, 33), (53, 33), (53, 46), (51, 46)]) | poly([(47, 37), (57, 37), (57, 39), (47, 39)]))
    arm(s, 'grn', [(23, 36), (17, 32), (14, 27)], r=(2.8, 2.4))
    s.thin('glow', [(12, 22), (14, 20), (16, 22), (11, 25)])
    f = face_std(s, eye='sly', mth='grin', x=33, y=26)
    s.add('silver', ellipse(32, 19, 11, 8) | poly([(21, 19), (43, 19), (43, 22), (21, 22)]))   # helmet too big, tilted
    s.add('grey', poly([(21, 21.5), (43, 21.5), (43, 23), (21, 23)]))
    s.add('red', limb([(30, 11), (25, 5), (20, 6)], 2.2, 1))                            # plume
    face_finish(s, f)
    return s


def rogue_3():
    """Плут-ловец: сачком поймал чужое сияние-усиление, оно светится в сетке."""
    s = Sprite()
    street_body(s, 'yel', 'navy', 'black', long_coat=False)
    s.add('red', poly([(22, 34), (42, 34), (42, 37), (22, 37)]))
    s.dots('red', [(26, 41), (32, 43), (38, 41)], 1)
    rod(s, 'brown', 20, 47, 46, 18, .9)                                                 # net pole
    s.add('white', ellipse(51, 13, 7, 6))                                               # net
    s.add('glow', ellipse(51, 13, 4, 3.6), flat=True)
    s.dots('white', [(48, 11), (50, 14), (53, 11), (51, 16), (54, 14)], 0)
    sparkle(s, 58, 6); sparkle(s, 44, 5, 'white')
    arm(s, 'yel', [(23, 36), (20, 42), (22, 45)], r=(2.8, 2.4))
    arm(s, 'yel', [(41, 36), (40, 31), (40, 26)], r=(2.8, 2.4))
    f = face_std(s, eye='open', mth='big', x=32, y=24)
    s.add('hair', ellipse(32, 16.5, 9, 4) | ellipse(24, 20, 2.4, 3.5) | ellipse(40, 20, 2.4, 3.5))
    s.add('hair', limb([(30, 13), (28, 9)], 1.2, .7))
    face_finish(s, f)
    return s


# =================== Шулер (тир 3): меняется с врагом местами в очереди ходов ===================
def sharp_body(s, vest='red', shirt='white', pants='suit'):
    legs_std(s, pants, pants, 'black', curl=False)
    s.add(shirt, poly(TORSO))
    s.add(vest, poly([(23, 34), (29, 34), (32, 47), (32, 49), (23, 49), (21, 44)]) | poly([(35, 34), (41, 34), (43, 44), (41, 49), (32, 49), (32, 47)]))
    s.dots('gold', [(30, 40), (31, 43), (34, 40), (33, 43)], 1)
    s.thin('gold', [(36, 44), (38, 45), (40, 44)])                                       # watch chain


def sharp_1():
    """Шулер-крупье: зелёный козырёк, нарукавники, веер карт; туз выглядывает из рукава."""
    s = Sprite()
    sharp_body(s, 'red', 'white')
    arm(s, 'white', [(41, 36), (47, 34), (51, 31)], r=(2.8, 2.4))
    sleeve_garter(s, [(45, 34), (46, 34), (46, 35)], 'black')
    for k, (x, y) in enumerate([(49, 25), (52, 24), (55, 25), (57, 27)]):
        card(s, x, y, 'red' if k % 2 else 'black')
    arm(s, 'white', [(23, 36), (18, 40), (16, 45)], r=(2.8, 2.4))
    sleeve_garter(s, [(19, 39), (20, 39), (19, 40)], 'black')
    card(s, 14, 40, 'black', 3, 5)                                                      # ace up the sleeve
    f = face_std(s, eye='sly', mth='smirk', x=33, y=24)
    s.add('dhair', ellipse(33, 17, 9, 4) | ellipse(25, 20, 2.3, 3.5) | ellipse(41, 20, 2.3, 3.5))
    visor(s, 32, 16.5, 'grn')
    face_finish(s, f)
    s.dots('dhair', [(30, 28), (31, 28), (34, 28), (35, 28)], 1)                        # thin moustache
    bowtie(s, 32, 32, 'black')
    return s


def sharp_2():
    """Ловкость рук: карты летят лентой из руки в руку над головой; часы на цепочке (очередь ходов)."""
    s = Sprite()
    sharp_body(s, 'grn', 'white', 'suit')
    s.add('suit', poly([(21, 34), (25, 34), (24, 50), (19, 52)]) | poly([(39, 34), (43, 34), (45, 52), (40, 50)]))
    arm(s, 'suit', [(23, 36), (16, 32), (12, 26)], 'white', r=(2.8, 2.4))
    arm(s, 'suit', [(41, 36), (48, 32), (52, 26)], 'white', r=(2.8, 2.4))
    for k in range(7):                                                                  # arc of springing cards
        a = math.pi * (1 - k / 6)
        card(s, 32 + 22 * math.cos(a), 22 - 14 * math.sin(a), 'red' if k % 2 else 'black', 5, 7)
    f = face_std(s, eye='open', mth='grin', x=33, y=25)
    s.add('dhair', ellipse(33, 18, 9, 4) | ellipse(25, 21, 2.3, 3.5) | ellipse(41, 21, 2.3, 3.5))
    s.add('dhair', limb([(36, 15), (39, 13)], 1, .7))
    face_finish(s, f)
    bowtie(s, 33, 33, 'red')
    return s


def sharp_3():
    """Шулер в треуголке и камзоле с колодой: подменяет карту, крапленая (с меткой) уже летит во врага."""
    s = Sprite()
    s.add('navy', poly([(20, 40), (27, 40), (24, 57), (17, 55)]) | poly([(37, 40), (44, 40), (47, 55), (40, 57)]))
    legs_std(s, 'white', 'white', 'black', curl=False)
    s.add('navy', poly(TORSO))
    s.add('white', poly([(29, 33), (35, 33), (34, 44), (30, 44)]))
    s.dots('gold', [(27, 38), (27, 42), (37, 38), (37, 42)], 1)
    arm(s, 'navy', [(23, 36), (19, 41), (23, 44)], r=(3, 2.6))
    s.add('red', poly([(22, 41), (27, 41), (27, 46), (22, 46)]))                         # deck
    s.add('white', poly([(22, 41), (27, 41), (27, 42), (22, 42)]))
    arm(s, 'navy', [(41, 36), (47, 34), (51, 33)], r=(3, 2.6))
    s.add('white', ellipse(48, 34, 2.4, 2.2))                                            # lace cuff
    card(s, 58, 28, 'red', 5, 7)
    s.dots('purple', [(60, 25), (59, 25)], 1)                                            # the mark
    s.thin('white', [(54, 31), (55, 30)])
    f = face_std(s, eye='sly', mth='smirk', x=33, y=24)
    s.add('white', ellipse(25, 22, 2.6, 4) | ellipse(41, 22, 2.6, 4))                    # powdered wig
    s.add('suit', poly([(20, 17), (46, 17), (42, 12), (33, 9), (24, 12)]))
    s.add('gold', poly([(20, 17), (46, 17), (46, 18.5), (20, 18.5)]))
    face_finish(s, f)
    s.add('black', {(31, 28)})                                                          # beauty mark
    return s


# =================== Король шулеров (тир 4): раз за бой забирает ход врага ===================
def king_sharp_1():
    """Король в короне из карт, мантия с мастями, огромный туз в руке, из рукава ещё козырь."""
    s = Sprite()
    s.add('red', poly([(19, 34), (45, 34), (50, 59), (14, 59)]))
    s.add('white', poly([(14, 57), (50, 57), (50, 59), (14, 59)]))
    s.dots('black', [(18, 54), (25, 55), (39, 55), (46, 54)], 1)
    legs_std(s, 'suit', 'suit', 'black', curl=False)
    s.add('black', poly(TORSO))
    s.add('gold', poly([(31, 34), (33, 34), (33, 49), (31, 49)]))
    s.dots('red', [(27, 39), (37, 39), (27, 44), (37, 44)], 1)
    arm(s, 'red', [(41, 36), (48, 33), (52, 29)], 'white', r=(3.2, 2.8))
    card(s, 56, 21, 'black', 9, 13)                                                     # the huge ace
    s.add('black', poly([(56, 17), (59, 22), (56, 24), (53, 22)]), flat=True)
    arm(s, 'red', [(23, 36), (18, 41), (17, 46)], 'white', r=(3.2, 2.8))
    card(s, 14, 49, 'red', 3, 5)
    f = face_std(s, eye='sly', mth='smirk', x=33, y=24)
    s.add('dhair', ellipse(25, 21, 2.4, 3.8) | ellipse(41, 21, 2.4, 3.8))
    for k, x in enumerate([24, 29, 34, 39]):                                             # crown of cards
        card(s, x + 2, 13 - (1 if k in (1, 2) else 0), 'red' if k % 2 else 'black', 4, 7)
    s.add('gold', poly([(23, 16), (43, 16), (43, 18), (23, 18)]))
    face_finish(s, f)
    s.dots('dhair', [(29, 28), (30, 29), (35, 29), (36, 28)], 1)
    return s


def king_sharp_2():
    """Король-джокер: полукостюм чёрно-красный как карта, трость, над рукой часы — он забирает ход."""
    s = Sprite()
    legs_std(s, 'black', 'red', 'black', curl=False)
    s.add(halves(CX, 'black', 'red'), poly(TORSO))
    s.add(halves(CX, 'red', 'black'), poly([(21, 34), (43, 34), (42, 37), (22, 37)]))
    s.dots('gold', [(32, 40), (32, 43), (32, 46)], 1)
    rod(s, 'black', 14, 60, 18, 42, 1)
    s.add('gold', ellipse(18, 41, 2))
    arm(s, 'black', [(23, 36), (19, 40), (18, 42)], 'white', r=(3, 2.6))
    arm(s, 'red', [(41, 36), (47, 32), (50, 27)], 'white', r=(3, 2.6))
    s.add('gold', ellipse(51, 17, 6)); s.add('white', ellipse(51, 17, 4.6))             # pocket watch held up
    s.thin('black', [(51, 17), (51, 14), (51, 13), (52, 17), (53, 18)])
    s.thin('gold', [(50, 23), (50, 25)])
    f = face_std(s, eye='open', mth='grin', x=33, y=25)
    s.add('dhair', ellipse(25, 22, 2.4, 3.4) | ellipse(41, 22, 2.4, 3.4))
    tophat(s, 33, 18, 10, 'red')
    crown(s, 33, 8, 10)
    face_finish(s, f)
    s.dots('red', [(29, 22), (36, 22)], 1)                                              # diamond face marks
    return s


def king_sharp_3():
    """Старый магнат-шулер в цилиндре и с моноклем, сидит за столом с фишками и раскладом: «козырь мой»."""
    s = Sprite()
    s.add('suit', poly([(22, 33), (42, 33), (44, 46), (20, 46)]))
    s.add('white', poly([(29, 33), (35, 33), (34, 42), (30, 42)]))
    s.add('purple', poly([(26, 33), (29, 33), (30, 44), (26, 44)]) | poly([(35, 33), (38, 33), (38, 44), (34, 44)]))
    arm(s, 'suit', [(23, 36), (17, 40), (16, 43)], 'white', r=(3, 2.6))
    arm(s, 'suit', [(41, 36), (47, 33), (50, 29)], 'white', r=(3, 2.6))
    card(s, 51, 23, 'red', 6, 9); s.dots('red', [(51, 21), (50, 22), (52, 22)], 1)
    s.add('grn', poly([(6, 45), (58, 45), (58, 50), (6, 50)]))                          # card table
    s.add('brown', poly([(6, 50), (58, 50), (58, 53), (6, 53)]) | poly([(10, 53), (13, 53), (13, 62), (10, 62)]) | poly([(51, 53), (54, 53), (54, 62), (51, 62)]))
    for k, m in enumerate(['red', 'blue', 'white', 'red', 'gold']):
        s.add(m, ellipse(10 + k % 2, 43 - k * 1.6, 2.4, 1.1))                            # chip stack
    card(s, 22, 46.5, 'black', 4, 3); card(s, 27, 46.5, 'red', 4, 3); card(s, 43, 46.5, 'black', 4, 3)
    f = face_std(s, eye='sly', mth='smirk', x=33, y=24)
    s.add('white', ellipse(25, 22, 2.6, 4) | ellipse(41, 22, 2.6, 4))
    s.add('white', poly([(28, 28), (38, 28), (36, 32), (30, 32)]))                       # white beard
    tophat(s, 33, 17, 11, 'gold')
    face_finish(s, f)
    s.thin('gold', [(34, 23), (36, 23), (37, 24), (37, 26), (34, 26), (33, 25), (38, 27), (39, 29)])   # monocle
    return s


# =================== Акробат (тир 2): прыжок через юнита и сквозь зону контроля ===================
def acro_1():
    """Акробат в шпагате в воздухе над головой врага: тень внизу, пунктир дуги прыжка."""
    s = Sprite()
    s.add('black', ellipse(32, 61, 9, 1.6), flat=True)                                  # shadow far below
    s.thin('white', [(4, 52), (6, 46), (9, 41), (13, 37), (17, 34)])                    # jump arc
    s.add('teal', limb([(29, 40), (21, 41), (11, 44)], 3.2, 2.8))                       # split legs
    s.add('teal', limb([(35, 40), (44, 39), (54, 36)], 3.2, 2.8))
    shoe(s, 'yel', 9, 46, -1, False); shoe(s, 'yel', 55, 38, 1, False)
    s.add(diamonds('teal', 'yel', 4, 32, 30), poly([(24, 24), (40, 24), (41, 34), (38, 41), (26, 41), (23, 34)]))
    arm(s, 'teal', [(25, 26), (19, 20), (16, 13)], r=(2.6, 2.2))
    arm(s, 'teal', [(39, 26), (45, 20), (48, 13)], r=(2.6, 2.2))
    f = face_std(s, eye='open', mth='big', x=33, y=15)
    s.add('dhair', ellipse(33, 8.5, 8, 3.4))
    s.add('red', poly([(25, 10), (41, 10), (41, 12), (25, 12)]) | limb([(25, 11), (20, 13), (18, 17)], 1.1, .7))
    face_finish(s, f)
    return s


def acro_2():
    """Кувырок-шар через юнита: свёрнут в клубок, дуга прыжка, внизу перепрыгнутый шлем врага."""
    s = Sprite()
    s.add('grey', ellipse(32, 59, 7, 5) | poly([(25, 59), (39, 59), (39, 62), (25, 62)]))   # enemy helmet below
    s.add('black', poly([(27, 58), (37, 58), (37, 59.5), (27, 59.5)]))
    for k in range(9):
        a = math.pi * (1 - k / 8)
        s.thin('white', [(int(32 + 27 * math.cos(a)), int(48 - 22 * math.sin(a)))])
    s.add('yel', ellipse(32, 30, 12.5))                                                 # curled body
    s.add(diamonds('red', 'yel', 4), ellipse(30, 33, 9.5, 8))
    s.add('red', limb([(24, 30), (33, 24), (40, 28)], 3.2, 3))                          # knees
    shoe(s, 'black', 41, 31, 1, False)
    arm(s, 'yel', [(22, 33), (27, 27), (34, 25)], r=(2.4, 2.2))
    f = face_std(s, eye='open', mth='grin', x=31, y=22)
    s.add('hair', ellipse(31, 15, 8, 3.4) | limb([(26, 15), (21, 12)], 1.5, .8))
    face_finish(s, f)
    s.thin('white', [(10, 20), (8, 22)]); s.thin('white', [(54, 20), (56, 22)])
    return s


def acro_3():
    """Вор-паркурщик: прыжок вперёд, колено вверх, шарф развевается, в руке кинжал."""
    s = Sprite()
    s.add('red', limb([(28, 33), (18, 30), (8, 33), (3, 29)], 2.2, 1.2))                # flying scarf
    leg(s, 'suit', [(28, 46), (22, 51), (14, 54)])
    boot(s, 'black', 12, 57, -1, 4)
    leg(s, 'suit', [(36, 46), (43, 43), (45, 51)])
    boot(s, 'black', 46, 55, 1, 4)
    s.add('grey', poly([(23, 34), (41, 33), (44, 45), (40, 49), (24, 49), (21, 44)]))
    s.add('black', poly([(22, 44), (43, 44), (43, 46.5), (22, 46.5)]))
    arm(s, 'grey', [(24, 36), (18, 41), (12, 43)], 'leather', r=(2.6, 2.3))
    arm(s, 'grey', [(40, 35), (47, 30), (53, 28)], 'leather', r=(2.6, 2.3))
    knife(s, 54, 28, 1, -.8, 7)
    f = face_std(s, eye='sly', mth='grin', x=34, y=24)
    s.add('red', poly([(26, 27), (42, 27), (41, 32), (27, 32)]))                         # scarf over mouth
    s.add('dhair', ellipse(34, 17, 9, 4) | limb([(26, 18), (21, 16), (17, 18)], 1.6, .8))
    face_finish(s, f)
    s.add('red', poly([(26, 27.5), (42, 27.5), (41, 32), (27, 32)]))
    return s


# =================== Канатоходец (тир 3): сальто через юнита с ударом на лету ===================
def rope(s, y=60):
    s.thin('tan', [(x, y) for x in range(64)])
    s.thin('brown', [(x, y + 1) for x in range(0, 64, 3)])


def rope_1():
    """На канате на одной ноге, с длинным балансиром, вторая нога в воздухе."""
    s = Sprite()
    rope(s, 61)
    rod(s, 'brown', 2, 42, 62, 38, .9)
    s.add('red', ellipse(2, 42, 1.8)); s.add('red', ellipse(62, 38, 1.8))
    leg(s, 'white', [(31, 46), (31, 53), (31, 58)])
    shoe(s, 'red', 31, 61, 1, False)
    leg(s, 'white', [(36, 46), (43, 48), (49, 46)])
    shoe(s, 'red', 50, 47, 1, False)
    s.add(vstripes(['red', 'white'], 3), poly(TORSO))
    arm(s, 'red', [(23, 36), (18, 40), (14, 41)], r=(2.6, 2.2))
    arm(s, 'red', [(41, 36), (46, 40), (50, 39)], r=(2.6, 2.2))
    f = face_std(s, eye='open', mth='grin', x=33, y=24)
    s.add('dhair', ellipse(33, 16.5, 9, 4) | ellipse(25, 19, 2.2, 3.4))
    s.add('black', ellipse(33, 12, 4.5, 3) | poly([(27, 14), (39, 14), (39, 15.5), (27, 15.5)]))   # tiny bowler
    face_finish(s, f)
    s.dots('dhair', [(30, 28), (31, 29), (35, 29), (36, 28)], 1)                         # curled moustache
    return s


def rope_2():
    """Канатоходица с зонтиком в одной руке и кинжалом в другой, на носочке."""
    s = Sprite()
    rope(s, 61)
    s.add('pink' if 'pink' in MAT else 'red', poly([(5, 14), (25, 14), (21, 8), (15, 6), (9, 8)]))   # parasol
    s.dots('white', [(8, 12), (15, 9), (22, 12)], 1)
    rod(s, 'black', 15, 14, 17, 34, .7)
    s.add('purple', poly([(22, 43), (42, 43), (47, 50), (17, 50)]))                     # tutu
    s.dots('lav', [(19, 48), (25, 49), (32, 49), (39, 49), (45, 48)], 2)
    leg(s, 'white', [(30, 48), (31, 54), (32, 58)], (2.6, 2.2))
    leg(s, 'white', [(35, 48), (41, 52), (46, 52)], (2.6, 2.2))
    shoe(s, 'purple', 33, 61, 1, False); shoe(s, 'purple', 47, 54, 1, False)
    s.add('purple', poly([(24, 34), (40, 34), (41, 44), (23, 44)]))
    s.dots('gold', [(32, 37), (32, 40)], 1)
    arm(s, 'white', [(24, 36), (20, 36), (17, 34)], r=(2.4, 2))
    arm(s, 'white', [(40, 36), (46, 37), (51, 37)], r=(2.4, 2))
    knife(s, 52, 37, 1, -.3, 8)
    f = face_std(s, eye='wink', mth='grin', x=32, y=24)
    s.add('hair', ellipse(32, 17, 9, 4.2) | ellipse(32, 11, 4.5))                       # bun
    s.add('purple', limb([(36, 11), (40, 9)], 1, .6))
    face_finish(s, f)
    return s


def rope_3():
    """Сальто над канатом: перевёрнут в воздухе и полосует клинком по дуге — удар на лету."""
    s = Sprite()
    rope(s, 61)
    s.thin('white', [(int(32 + 26 * math.cos(a / 10)), int(30 + 24 * math.sin(a / 10))) for a in range(-20, 22)])   # slash arc
    s.thin('silver', [(int(32 + 24 * math.cos(a / 10)), int(30 + 22 * math.sin(a / 10))) for a in range(-16, 18)])
    leg(s, 'navy', [(30, 26), (25, 17), (22, 9)], (3, 2.6))                              # legs up (upside down)
    leg(s, 'navy', [(36, 26), (42, 18), (47, 13)], (3, 2.6))
    shoe(s, 'black', 22, 6, -1, False); shoe(s, 'black', 48, 10, 1, False)
    s.add(hstripes(['navy', 'yel'], 3), poly([(23, 25), (41, 25), (42, 38), (22, 38)]))
    arm(s, 'yel', [(24, 35), (17, 40), (14, 46)], r=(2.6, 2.2))
    arm(s, 'yel', [(40, 35), (48, 36), (54, 33)], r=(2.6, 2.2))
    big_knife(s, 55, 32, 1, -1, 9)
    head(s, 32, 46)
    s.add('red', ellipse(32, 51.5, 7.6, 2.4) | limb([(37, 52), (40, 56), (38, 59)], 1.4, .8))   # bandana and its tail hang down
    s.dots('white', [(29, 51), (34, 52)], 1)
    eyes(s, 31, 45, 'open'); mouth(s, 31, 40, 'oh')
    return s


# =================== Медвежатник (тир 2): снимает щит или барьер, вскрывает сундуки ===================
def safe_1():
    """Медвежатник со стетоскопом у сейфа, крутит диск, в зубах отмычка."""
    s = Sprite()
    safe(s, 44, 41, 17, 20)
    legs_std(s, 'brown', 'brown', 'black', curl=False)
    s.add('grey', poly(TORSO))
    s.add('brown', poly([(25, 34), (29, 34), (29, 49), (25, 49)]) | poly([(35, 34), (39, 34), (39, 49), (35, 49)]))   # braces
    arm(s, 'white', [(23, 36), (18, 41), (19, 46)], r=(2.8, 2.4))
    arm(s, 'white', [(41, 36), (47, 44), (51, 49)], r=(2.8, 2.4))
    s.add('red', limb([(26, 28), (26, 33), (30, 37), (38, 38), (44, 42), (49, 46)], .8), flat=True)   # stethoscope
    s.add('silver', ellipse(50, 46, 1.9))
    s.add('silver', {(25, 26), (41, 26)})
    f = face_std(s, eye='sly', mth='smirk', x=33, y=24)
    s.add('black', ellipse(33, 17, 9.5, 4.5) | poly([(23, 18), (43, 18), (43, 20), (23, 20)]))   # knit cap
    s.add('red', poly([(23, 18), (43, 18), (43, 20), (23, 20)]))
    face_finish(s, f)
    s.thin('silver', [(36, 30), (38, 30), (40, 29)])                                     # pick in teeth
    s.dots('dhair', [(29, 30), (31, 31), (34, 31), (36, 30), (32, 32)], 0)               # stubble
    return s


def safe_2():
    """Громила с фомкой: только что сломал вражеский щит-барьер, синие осколки летят."""
    s = Sprite()
    leg(s, 'navy', [(27, 46), (23, 52), (21, 58)], (4, 3.6)); boot(s, 'black', 21, 61, -1, 5)
    leg(s, 'navy', [(37, 46), (41, 52), (43, 58)], (4, 3.6)); boot(s, 'black', 43, 61, 1, 5)
    s.add(hstripes(['white', 'navy'], 3), poly([(20, 33), (44, 33), (46, 44), (42, 50), (22, 50), (18, 44)]))
    for x, y, a in [(51, 30, 1), (57, 38, -1), (54, 46, 1), (60, 26, -1), (47, 22, 1)]:   # barrier shards
        s.add('blue', poly([(x, y - 3), (x + 2 * a, y), (x, y + 3), (x - 1.5 * a, y)]), flat=True)
        s.dots('white', [(x, y - 1)], 1)
    rod(s, 'grey', 40, 40, 51, 16, 1.2)                                                  # crowbar
    s.add('grey', limb([(51, 16), (54, 14), (56, 16)], 1.2))
    arm(s, 'navy', [(41, 36), (45, 33), (46, 29)], r=(3.6, 3))
    arm(s, 'navy', [(23, 36), (18, 41), (18, 46)], r=(3.6, 3))
    f = face_std(s, eye='open', mth='grin', x=33, y=24)
    s.add('dhair', ellipse(33, 16.5, 8.5, 3.6))
    s.add('brown', poly([(26, 27), (40, 27), (38, 32), (28, 32)]))                       # beard
    face_finish(s, f)
    s.dots('red', [(36, 20), (37, 21), (38, 22)], 1)                                     # scar
    return s


def safe_3():
    """Мастер замков: монокль-лупа, связка ключей и отмычек, рядом раскрытый сундук с золотом."""
    s = Sprite()
    chest(s, 44, 49, 17, 11, True)
    legs_std(s, 'leather', 'leather', 'black', curl=False)
    s.add('leather', poly(TORSO))
    s.add('tan', poly([(25, 38), (39, 38), (40, 49), (24, 49)]))                         # apron
    for i in range(3):
        rod(s, 'silver', 27 + i * 3, 41, 27 + i * 3, 46, .6)
    arm(s, 'leather', [(23, 36), (17, 39), (13, 37)], r=(2.8, 2.4))
    s.add('gold', ellipse(10, 40, 3.2)); s.add('leather', ellipse(10, 40, 1.8))          # key ring
    s.add('gold', limb([(8, 42), (6, 49)], .8) | limb([(10, 43), (10, 51)], .8) | limb([(12, 42), (14, 49)], .8))
    s.dots('gold', [(5, 48), (7, 48), (9, 50), (11, 50), (14, 48), (15, 48)], 1)
    arm(s, 'leather', [(41, 36), (46, 40), (48, 44)], r=(2.8, 2.4))
    lockpicks(s, 48, 45)
    f = face_std(s, eye='open', mth='smirk', x=33, y=24)
    s.add('grey', ellipse(33, 16.5, 9, 3.8) | ellipse(25, 20, 2, 3))
    face_finish(s, f)
    s.thin('brown', [(26, 21), (30, 21), (33, 21)])                                    # strap
    s.add('gold', poly([(33, 22), (39, 21), (39, 28), (33, 27)]))                       # brass loupe tube
    s.add('smoke', ellipse(39.5, 24.5, 1.4, 3), flat=True)                              # glass
    s.dots('shine', [(39, 23), (39, 24)])
    return s


# =================== Мастер-вор (тир 3): крадёт у врага зелье или щит, +35% добычи ===================
def mthief_1():
    """Ночной вор в чёрном с маской: мешок добычи на плече, в руке только что украденное зелье."""
    s = Sprite()
    sack(s, 16, 30, 'tan', 7)
    coins(s, [(12, 21), (20, 21), (15, 19)], 1.6)
    s.add('gold', ellipse(12, 33, 2.2)); s.dots('red', [(12, 33)], 1)                 # goblet peeking from the sack
    legs_std(s, 'black', 'black', 'black', curl=False)
    s.add('black', poly(TORSO))
    s.add('leather', limb([(39, 34), (25, 47)], 1.3) | poly([(22, 44), (42, 44), (42, 46.5), (22, 46.5)]))
    s.add('gold', ellipse(32, 45, 1.4))
    arm(s, 'black', [(23, 36), (19, 32), (18, 27)], 'leather', r=(2.8, 2.4))
    arm(s, 'black', [(41, 36), (47, 33), (51, 29)], 'leather', r=(2.8, 2.4))
    chain = [(49, 29), (48, 31), (48, 33), (49, 35), (50, 37), (52, 37.5), (54, 37), (55, 35), (55, 33), (54, 31), (53, 29)]
    for x, y in chain:
        s.add('gold', ellipse(x, y, .9), flat=True)                                    # stolen gold necklace
    s.add('gold', ellipse(52, 41, 3.2)); s.add('red', ellipse(52, 41, 2.1))           # big ruby pendant
    s.dots('shine', [(51, 40)])
    sparkle(s, 58, 39); sparkle(s, 46, 41, 'white'); sparkle(s, 56, 24)
    f = face_std(s, eye='sly', mth='smirk', x=33, y=24)
    s.add('black', ellipse(33, 18, 10, 6.5) | poly([(23, 18), (43, 18), (43, 22), (23, 22)]))   # hood-cowl
    s.add('black', poly([(24, 27), (42, 27), (41, 33), (25, 33)]))                       # face cloth
    face_finish(s, f)
    s.add('black', poly([(24, 27.5), (42, 27.5), (41, 33), (25, 33)]))
    return s


def mthief_2():
    """Верхолаз-вор: кошка-крюк на верёвке через плечо, держит украденный щит и показывает «тсс»."""
    s = Sprite()
    s.thin('tan', [(18, 34), (16, 38), (17, 43), (21, 46), (26, 46), (29, 44)])
    legs_std(s, 'grey', 'grey', 'leather', curl=False)
    s.add('suit', poly(TORSO))
    s.add('tan', limb([(23, 34), (40, 48)], 1.6))                                        # rope over shoulder
    s.add('silver', limb([(14, 30), (12, 26)], .9) | limb([(14, 30), (17, 27)], .9) | limb([(14, 30), (13, 35)], .9))   # grapnel
    arm(s, 'suit', [(41, 36), (47, 40), (50, 41)], 'leather', r=(2.8, 2.4))
    s.add('red', ellipse(53, 40, 6, 7))                                                  # stolen round shield
    s.add('gold', ellipse(53, 40, 2.2)); s.dots('gold', [(53, 34), (53, 46), (48, 40), (58, 40)], 1)
    arm(s, 'suit', [(23, 36), (25, 32), (29, 30)], 'leather', r=(2.8, 2.4))
    f = face_std(s, eye='sly', mth='smirk', x=33, y=24)
    s.add('dhair', ellipse(33, 16.5, 9, 4.2) | ellipse(25, 20, 2.3, 3.6))
    s.add('red', poly([(24, 17), (42, 17), (42, 19), (24, 19)]) | limb([(24, 18), (19, 21)], 1, .6))
    domino(s, 33, 24); face_finish(s, f); eyes_white(s)
    rod(s, 'leather', 30, 31, 30, 26, .8)                                                # finger "shh"
    return s


def mthief_3():
    """Вор-джентльмен: цилиндр, полумаска, плащ, монокль; в одной руке камень, в другой украденное зелье."""
    s = Sprite()
    cape(s, 'black', 'red', 20, 36, 32, 58)
    legs_std(s, 'suit', 'suit', 'black', curl=False)
    s.add('suit', poly(TORSO))
    s.add('white', poly([(29, 34), (35, 34), (34, 45), (30, 45)]))
    arm(s, 'suit', [(23, 36), (17, 33), (13, 28)], 'white', r=(2.8, 2.4))
    s.add('teal', poly([(13, 20), (16, 23), (13, 27), (10, 23)]))                        # gem
    s.dots('white', [(12, 22)], 1); sparkle(s, 8, 18); sparkle(s, 18, 17, 'white')
    arm(s, 'suit', [(41, 36), (47, 38), (51, 36)], 'white', r=(2.8, 2.4))
    potion(s, 53, 31, 'blue')
    f = face_std(s, eye='open', mth='smirk', x=33, y=24)
    hair_sides(s, 'dhair', 21)
    tophat(s, 33, 17, 11, 'red')
    s.add('white', poly([(24, 22.5), (42, 22.5), (42, 26), (34, 26.5), (33, 25), (32, 26.5), (24, 26)]))   # white half mask
    face_finish(s, f)
    s.dots('eye', [(29, 24), (29, 25), (35, 24), (35, 25)])
    bowtie(s, 33, 32, 'red')
    return s


# =================== Король воров (тир 4): воровская гильдия, тайный торговец, +15% золота ===================
def kthief_1():
    """Король воров: корона поверх капюшона, плащ с мехом, кинжал, у ног раскрытый сундук золота."""
    s = Sprite()
    chest(s, 44, 50, 17, 10, True)
    s.add('purple', poly([(19, 33), (45, 33), (49, 59), (15, 59)]))
    s.add('white', poly([(19, 33), (45, 33), (44, 37), (20, 37)]))
    s.dots('black', [(23, 35), (29, 35), (35, 35), (41, 35)], 1)                         # ermine
    legs_std(s, 'black', 'black', 'black', curl=False)
    s.add('black', poly([(23, 37), (41, 37), (41, 49), (23, 49)]))
    s.add('gold', poly([(23, 44), (41, 44), (41, 46), (23, 46)]))
    arm(s, 'purple', [(41, 36), (46, 41), (48, 45)], 'leather', r=(3, 2.6))
    arm(s, 'purple', [(23, 36), (17, 32), (13, 27)], 'leather', r=(3, 2.6))
    big_knife(s, 12, 25, -.3, -1, 10)
    f = face_std(s, eye='sly', mth='smirk', x=33, y=25)
    s.add('suit', ellipse(33, 21, 11, 10) | poly([(22, 21), (44, 21), (44, 31), (22, 31)]))
    s.add('skin', ellipse(33, 25.5, 7.4, 6.8))
    crown(s, 33, 13, 13)
    face_finish(s, f)
    s.dots('dhair', [(29, 29), (30, 30), (35, 30), (36, 29)], 1)
    return s


def kthief_2():
    """Старый лис гильдии: длинная шуба, перстни, огромный золотой ключ «от всех дверей»."""
    s = Sprite()
    s.add('grn', poly([(20, 34), (44, 34), (48, 59), (16, 59)]))
    s.add('brown', poly([(16, 56), (48, 56), (48, 59), (16, 59)]) | poly([(30, 34), (34, 34), (34, 59), (30, 59)]))
    shoe(s, 'black', 26, 62, -1, False); shoe(s, 'black', 38, 62, 1, False)
    s.add('brown', ellipse(32, 34, 11, 3.2))                                               # fur collar
    s.add('gold', limb([(46, 12), (46, 48)], 1.3))                                       # big key
    s.add('gold', ellipse(46, 10, 4.5)); s.add('brown', ellipse(46, 10, 2.2))
    s.add('gold', poly([(46, 42), (52, 42), (52, 44), (46, 44)]) | poly([(46, 46), (51, 46), (51, 48), (46, 48)]))
    arm(s, 'grn', [(41, 37), (45, 33), (45, 30)], r=(3, 2.6))
    arm(s, 'grn', [(23, 37), (19, 42), (20, 47)], r=(3, 2.6))
    s.dots('red', [(46, 30), (21, 48)], 1); s.dots('teal', [(44, 31)], 1)                # rings
    f = face_std(s, eye='sly', mth='grin', x=32, y=24)
    s.add('grey', poly([(27, 28), (37, 28), (33, 35), (31, 35)]))                         # pointed grey goatee
    s.add('black', ellipse(32, 15, 9, 4) | poly([(22, 16), (42, 16), (44, 18), (20, 18)]))     # black hat
    s.add('gold', poly([(23, 15.5), (41, 15.5), (41, 16.8), (23, 16.8)]))
    s.add('red', limb([(39, 13), (45, 7), (48, 8)], 1.4, .7))
    face_finish(s, f)
    s.add('gold', {(24, 27)})
    return s


def kthief_3():
    """Хозяин тайного рынка: тёмный плащ с гербом гильдии, фонарь в руке, мешок золота, ворон на плече."""
    s = Sprite()
    cape(s, 'grn', 'black', 20, 38, 32, 59)
    legs_std(s, 'suit', 'suit', 'leather', curl=False)
    s.add('grn', poly(TORSO))
    s.add('gold', ellipse(32, 41, 3.6)); s.add('black', poly([(31, 38), (33, 38), (33, 44), (31, 44)]))   # guild emblem: dagger on coin
    arm(s, 'grn', [(23, 36), (17, 41), (14, 44)], 'leather', r=(3, 2.6))
    rod(s, 'black', 14, 45, 14, 49, .6)
    s.add('gold', poly([(10, 49), (18, 49), (17, 57), (11, 57)]))                        # lantern
    s.add('glow', poly([(11.5, 50.5), (16.5, 50.5), (15.8, 55.5), (12.2, 55.5)]), flat=True)
    arm(s, 'grn', [(41, 36), (46, 41), (49, 44)], 'leather', r=(3, 2.6))
    s.add('tan', ellipse(51, 51, 5.5)); s.dots('gold', [(51, 50)], 1)
    s.add('gold', poly([(49, 44), (53, 44), (53, 46), (49, 46)]))
    s.add('black', ellipse(43, 28, 3.6, 3) | ellipse(46, 25, 2.2))                       # raven
    s.add('black', poly([(40, 29), (36, 32), (41, 31)]))
    s.add('yel', {(48, 25), (49, 25)}); s.dots('shine', [(46, 24)])
    f = face_std(s, eye='sly', mth='smirk', x=31, y=24)
    s.add('grn', ellipse(31, 19, 10.5, 8) | poly([(21, 19), (41, 19), (40, 28), (22, 28)]))
    s.add('skin', ellipse(31, 25, 7.2, 6.4))
    s.add('gold', poly([(25, 13), (37, 13), (37, 14.5), (25, 14.5)]))
    face_finish(s, f)
    s.dots('dhair', [(27, 29), (28, 30), (33, 30), (34, 29), (30, 31), (31, 31)], 1)
    return s


UNITS = [
    ('Карманник', 1, 'Уличный шут', 'Ловкие руки: каждый удар крадёт 3 золота, до 30 за бой.', [],
     [('1', 'Уличный мальчишка: кепи, сюртук не по росту, срезанный кошель', pick_1), ('2', 'Ловкач в капюшоне с гроздью чужих кошельков', pick_2), ('3', 'Карманница: монета и украденный жемчуг', pick_3)]),
    ('Плут', 2, 'Карманник', 'Украсть усиление: снимает с врага одно усиление и забирает себе.', [],
     [('1', 'Маска-домино: тянет к себе сияющий знак врага', rogue_1), ('2', 'В краденом шлеме не по размеру и с чужим щитом', rogue_2), ('3', 'Поймал сачком чужое сияние', rogue_3)]),
    ('Шулер', 3, 'Плут', 'Краплёная карта: меняется с врагом местами в очереди ходов.', [],
     [('1', 'Крупье: зелёный козырёк, веер карт, туз в рукаве', sharp_1), ('2', 'Ловкость рук: карты летят дугой из руки в руку', sharp_2), ('3', 'Шулер XVIII века: колода и краплёная карта', sharp_3)]),
    ('Король шулеров', 4, 'Шулер', 'Козырь в рукаве: раз за бой забирает ход врага.', [],
     [('1', 'Корона из карт и огромный туз', king_sharp_1), ('2', 'Король-джокер с часами: «твой ход теперь мой»', king_sharp_2), ('3', 'Старый магнат за игорным столом', king_sharp_3)]),
    ('Акробат', 2, 'Карманник', 'Прыжок: через одного юнита и сквозь зону контроля, уклонение +10%.', [],
     [('1', 'Шпагат в воздухе, дуга прыжка и тень внизу', acro_1), ('2', 'Кувырок клубком над шлемом врага', acro_2), ('3', 'Вор-паркурщик с шарфом и кинжалом', acro_3)]),
    ('Канатоходец', 3, 'Акробат', 'Сальто: перепрыгивает через юнита и бьёт его на лету 60%, уклонение +15%.', [],
     [('1', 'На одной ноге с балансиром', rope_1), ('2', 'Канатоходица с зонтиком и кинжалом', rope_2), ('3', 'Сальто вниз головой, удар клинком по дуге', rope_3)]),
    ('Медвежатник', 2, 'Карманник', 'Вскрыть замок: снимает с врага щит или барьер; после победы +20% добычи из сундука.', [],
     [('1', 'Стетоскоп у сейфа, отмычка в зубах', safe_1), ('2', 'Громила с фомкой: щит-барьер разбит', safe_2), ('3', 'Мастер замков: лупа, ключи, открытый сундук', safe_3)]),
    ('Мастер-вор', 3, 'Медвежатник', 'Обчистить: крадёт у врага зелье или щит на этот бой; после победы +35% добычи.', [],
     [('1', 'Ночной вор: мешок добычи и украденное зелье', mthief_1), ('2', 'Верхолаз с кошкой-крюком и чужим щитом', mthief_2), ('3', 'Вор-джентльмен: цилиндр, полумаска, камень и зелье', mthief_3)]),
    ('Король воров', 4, 'Мастер-вор', 'Воровская гильдия: в городах тайный торговец, после боя +15% золота.', [],
     [('1', 'Корона поверх капюшона, кинжал, сундук золота', kthief_1), ('2', 'Старый лис гильдии с ключом от всех дверей', kthief_2), ('3', 'Хозяин тайного рынка: фонарь, ворон, мешок золота', kthief_3)]),
]
