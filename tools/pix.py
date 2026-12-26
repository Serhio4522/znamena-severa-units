"""Значки точка в точку: большие (i_) и маленькие (s_). Маленькие игра не сжимает, рисует как есть."""
import numpy as np
K3 = (16, 14, 32)
def h(s): return tuple(int(s[i:i + 2], 16) for i in (0, 2, 4))
C = {'W': h('ffffff'), 'S': h('c8d6e6'), 's': h('8494b8'), 'i': h('55608a'), 'Y': h('fff0a8'), 'G': h('f0b440'), 'g': h('b4702c'), 'n': h('7a4424'),
     'L': h('c88a54'), 'M': h('9a5c36'), 'D': h('6e3c2c'), 'k': h('3e2430'), 'A': h('86baf6'), 'B': h('4278d0'), 'b': h('2a4c96'), 'R': h('e0484c'), 'r': h('a02840'), 'P': h('ff9c8c'),
     'E': h('b4e070'), 'e': h('62ac48'), 'v': h('2f7440'), 'O': h('ff8a3c'), 'q': h('24203c')}


def outline(a):
    h0, w = a.shape[:2]; b = np.zeros((h0 + 2, w + 2, 4), np.uint8); b[1:-1, 1:-1] = a; m = b[..., 3] > 0; q = np.zeros_like(m); q[1:] |= m[:-1]; q[:-1] |= m[1:]; q[:, 1:] |= m[:, :-1]; q[:, :-1] |= m[:, 1:]; b[q & ~m] = (*K3, 255); return b
def draw(t):
    L = [r for r in t.split('\n') if r.strip()]; w = max(map(len, L)); a = np.zeros((len(L), w, 4), np.uint8)
    for y, r in enumerate(L):
        for x, c in enumerate(r):
            if c in C: a[y, x] = (*C[c], 255)
    return outline(a)


def sword(n, w=1, arm=None):
    """меч наискось: рукоять внизу слева, остриё вверху справа. w — полуширина клинка"""
    a = np.zeros((n, n, 4), np.uint8); g = -n // 3 + (0 if n > 14 else -1); arm = arm or (4 if n < 14 else 6)
    for y in range(n):
        for x in range(n):
            u = x - y; v = x + y - (n - 1); c = None
            if u > g and abs(v) <= w and u + abs(v) <= n - 1: c = 'W' if v < 0 else 'S' if v == 0 else 's'
            if abs(u - g) <= 1 and abs(v) <= arm: c = 'Y' if v < 0 and u >= g else 'G' if u >= g else 'g'
            if u < g - 1 and abs(v) <= 1: c = 'L' if v < 0 else 'M' if (u // 2) % 2 else 'D'
            if u <= -(n - 1) + (2 if n < 14 else 3): c = 'Y' if v < 0 else 'G' if v == 0 else 'g'
            if c: a[y, x] = (*C[c], 255)
    return outline(a)
def over(a, b):
    m = b[..., 3] > 0; a[m] = b[m]; return a
def crossed(n, w=1, arm=None):
    s = sword(n, w, arm); f = s[:, ::-1].copy(); q = sword(n, w, arm); L = f.copy(); m = (f[..., 3] > 0); lit = {C['W']: C['S'], C['S']: C['s'], C['s']: C['W']}
    for y in range(L.shape[0]):  # свет всё равно сверху слева
        for x in range(L.shape[1]):
            if m[y, x] and tuple(int(v) for v in L[y, x, :3]) == C['W']: L[y, x, :3] = C['S']
    return over(L, q)


def shield(w, H):
    a = np.zeros((H, w, 4), np.uint8); c = w // 2; k = int(H * .52); bar = int(H * .36); t = 0 if w < 14 else 1
    for y in range(H):
        q = c if y < k else round(c * (1 - ((y - k + 1) / (H - k)) ** 1.9)); q2 = c - 1 if y + 1 < k else round(c * (1 - ((y - k + 2) / (H - k)) ** 1.9)) - 1
        for x in range(w):
            u = x - c
            if abs(u) > q: continue
            rim = abs(u) >= q or y == 0 or abs(u) > q2
            col = ('S' if u < 0 or y == 0 else 's') if rim else 'G' if (abs(u) <= t and u <= 0) or abs(y - bar) <= t and y <= bar else 'g' if (abs(u) <= t or abs(y - bar) <= t) else 'A' if u < 0 and y < bar else 'B' if u < 0 or y < bar else 'b'
            a[y, x] = (*C[col], 255)
    return outline(a)


BOOT = '''
.YGGGGGGG.......
.GGGGGGGg.......
.ggggggggg......
..LMMMMMD.......
..LMMMMMD.......
..LMMMMMD.......
..LMMMMMDD......
..LLMMMMMDD.....
..GGGYGGGGg.....
..LMMMMMMMMLLL..
.LLMMMMMMMMMMML.
.LMMMMMMMMMMMMMD
.MMMMMMMMMMMMMDD
.DDDDDDDDDDDDDDD
.kkkkkkkkkkkkkkk
.kkkkk...kkkkkk.
'''
SBOOT = '''
.GGGGGG....
.ggggggg...
..LMMMD....
..LMMMD....
..LMMMD....
..GGGGg....
.LMMMMMLL..
.LMMMMMMMMD
.MMMMMMMMDD
.kkkkkkkkkk
.kkk..kkkk.
'''
HEART = '''
.PPP..RRR.
PWWPRRRRRr
PWPRRRRRRr
PPRRRRRRRr
RRRRRRRRRr
.RRRRRRRr.
..RRRRRr..
...RRRr...
....Rr....
'''
BOLT = '''
....YYYYY
...YYYYg.
..YYYYg..
..YYYg...
.YYYYYYY.
.gGGYYYg.
...YYYg..
..YYYg...
..YYg....
.YYg.....
.Yg......
'''
FEATHER = '''
.......WWWW
.....WWWWSS
....WWWWsS.
...WWWWsSS.
..WWWWsSS..
..WWWsSSs..
..WWsSSs...
..WsSSs....
..sSs......
.s.........
s..........
'''
ARROW = '''
..LLL.......
..SgMM......
..S..MM.....
..S...ML.s..
..S...MLSSs.
RWWWWWWWWWSs
..S...MLSSs.
..S...MD.s..
..S..MD.....
..SgMD......
..DDD.......
'''
COIN = '''
...GGGGG...
..GYYYYYg..
.GYGGGGGgg.
GYGGgggGYgg
GYGgGGGYGgn
GYGgGGGYGgn
GYGgGGGYGgn
GYGGYYYGGgn
.GgGGGGGgn.
..ggggggn..
...nnnnn...
'''
STAR = '''
.....Y.....
.....Y.....
....YYG....
....YYG....
YYYYYYGGGGG
.YYYYYGGGg.
..YYYYGGg..
..YYYGGGg..
..YYGggGg..
.YYg...ggg.
.g.......g.
'''
FLAG = '''
LL.........
LAAAA......
LAABBBBBB..
LAABBBBBb..
LABBBBBb...
LABBBBBb...
LBBBBBBBb..
Lbb.bbbbb..
L..........
L..........
M..........
'''
UP = '''
.....E.....
....EEe....
...EEEee...
..EEEEeee..
.EEEEEeeee.
vvvEEEevvvv
...EEEe....
...EEEe....
...EEEe....
...vvvv....
'''
CROWN = '''
G....Y....G
YG..YGg..Gg
YGG.YGg.GGg
YGGGYGgGGGg
YGGGGGGGGGg
YGRGGAGGRGg
GgggggggggG
'''
LOCK = '''
...SSSSS...
..Ss...Ss..
..S.....s..
..S.....s..
.YYYYYYYYg.
.YGGGqGGGg.
.YGGqqqGGg.
.YGGGqGGGg.
.YGGGqGGGg.
.ggggggggg.
'''
SKULL = '''
..WWWWWWW..
.WWWWWWWSS.
WWWWWWWWSSs
WWqqWWWqqSs
WqqqWWqqqSs
WWqqWqWqqSs
.WWWWqWWSs.
..WSWSWSs..
..WqSqSqs..
...s.s.s...
'''
DICE = '''
.WWWWWWWWWWWWWW.
WWWWWWWWWWWWWWWS
WWRRWWWWWWWWRRWS
WWRRrWWWWWWWRRrS
WWWrrWWWWWWWWrrS
WWWWWWWWWWWWWWWS
WWWWWWWRRWWWWWWS
WWWWWWWRRrWWWWWS
WWWWWWWWrrWWWWWS
WWWWWWWWWWWWWWWS
WWWWWWWWWWWWWWWS
WWRRWWWWWWWWRRWS
WWRRrWWWWWWWRRrS
WWWrrWWWWWWWWrrS
WWWWWWWWWWWWWWSs
.SSSSSSSSSSSSSs.
'''
BIGCOIN = '''
.....GGGGGG.....
...GGYYYYYYgg...
..GYYYYYYYYGgg..
.GYYGGGGGGGGGgg.
.GYGGGGGGGGGGgg.
GYYGGGggggGYGggn
GYGGGgGGGGYGGggn
GYGGGgGGGGYGGggn
GYGGGgGGGGYGGggn
GYGGGgGGGGYGGggn
GGGGGGYYYYGGGggn
.GGGGGGGGGGGggn.
.GgGGGGGGGGgggn.
..ggggggggggnn..
...nnggggggnn...
.....nnnnnn.....
'''
LEFT = '''
......YG
....YYGG
..YYGGGg
YYGGGGGg
.gGGGGGg
...gGGGg
.....gGg
.......g
'''
HAMMER = '''
...SSSSSSS......
..SWWWWWWSs.....
..SSSSSSSss.....
..sSSSSSsssi....
....siLMi.......
......LMD.......
......LMD.......
......LMD.......
SSSSSSSSSSSSSS..
sSWWWWWWWWWSSSSS
.isSSSSSSSSSsi..
...isSSSSSsi....
.....sSSSs......
....sSSSSSs.....
...SSSSSSSSs....
...iiiiiiiii....
'''
def tint(a, m):
    b = a.copy()
    for p, q in m.items(): k = (a[..., :3] == C[p]).all(-1); b[k, :3] = C[q]
    return b


def all_():
    f = draw(FLAG); red = tint(f, {'A': 'P', 'B': 'R', 'b': 'r'}); le = draw(LEFT)
    big = dict(battle=crossed(23, 2, 7), atk=sword(17, 1, 5), sword=sword(21, 2, 6), move=draw(BOOT), dice=draw(DICE), gold=draw(BIGCOIN), left=le, right=le[:, ::-1].copy(), smith=draw(HAMMER))
    big['def'] = shield(17, 19); c = shield(23, 26); s = sword(25, 2, 7); t = np.zeros((30, 30, 4), np.uint8); t[1:1 + c.shape[0], 1:1 + c.shape[1]] = c; over(t[3:30, 3:30], s); big['continue'] = t
    small = dict(atk=sword(11, 1, 4), battle=crossed(13, 1, 4), move=draw(SBOOT), heart=draw(HEART), ini=draw(BOLT), agi=draw(FEATHER), range=draw(ARROW), gold=draw(COIN), xp=draw(STAR), flagme=f, flagfoe=red, up=draw(UP), crown=draw(CROWN), lock=draw(LOCK), skull=draw(SKULL)); small['def'] = shield(11, 12)
    return big, small
