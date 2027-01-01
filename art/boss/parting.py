"""Сцены ухода хозяев (просьба автора 01.01.2027): их не добивают. Дракон взлетает с поля боя, у стража врат ключ сам выходит из руки и отпирает створы.
python -B parting.py: лист ../znamena-severa-game/art/parting.png и data/parting.json. Кадр: x, y, ширина, высота, точка опоры"""
import importlib, json, math, os, sys
from pathlib import Path
from types import SimpleNamespace as NS
_A = Path(__file__).resolve().parent.parent; GAME = Path(os.environ.get('ZGAME') or _A.parent.parent / 'znamena-severa-game')
sys.path[:0] = [str(_A), *(str(_A / x) for x in 'archer merchant skeleton giant boss sorcerer spirit beast mammoth elder'.split())]
from PIL import Image
import branch, engine, beasts, bosses
from kit import Art, OX, OY

pics = {}
def put(n, im, ax, ay):
    b = im.getbbox(); pics[n] = (im.crop(b), ax - b[0], ay - b[1])


def dragons():
    fr = branch.FRAME.get('beast', engine.frame)
    for U in beasts.ALL:
        if U.id not in ('ognennyy_drakon', 'ledyanoy_drakon'): continue
        for i in range(8):
            q = i / 8 * math.tau; u = U()
            p = beasts.P0(pose='walk', f=i, t=i / 7, k=0, dy=0, lo=-2, big=1.45, up=(1.6, 1.6, 1.6, 1.6), st=(-.9, -.9, -.7, -.7), wing=2.3 * math.cos(q) - .5, tilt=-13 + 2 * math.sin(q), tail=-20 + 8 * math.sin(q + .8), hx=5, hy=3 + 1.5 * math.sin(q), ha=-4, air=1)
            put(f'{U.id}{i}', fr(u, p).compose(), OX + 30, OY + 60)


class Bare(bosses.StrazhVrat):
    """страж отдал ключ: руки те же, в руках пусто"""
    def weapon(self, a, p): pass


def keeper():
    u = Bare(); ps = branch.poses('boss', u, 'idle'); fr = branch.FRAME.get('boss', engine.frame)
    for i, q in enumerate(engine.death(u)): put(f'fall{i}', fr(u, q).compose(), OX + 30, OY + 60)      # падает уже без ключа: ключ вылетел из рук
    k = bosses.StrazhVrat(); a = Art(); a.layers.clear(); a.order.clear(); a.use('weapon')
    with a.at(64 - 0, 70, 0, k.size): k.weapon(a, NS(**{**dict(t=.6, blink=False, hurt=False), **ps[0]}))
    im = a.compose(); b = im.getbbox(); put('key', im, (b[0] + b[2]) // 2, (b[1] + b[3]) // 2)
    def part(n, draw):
        a = Art(); a.layers.clear(); a.order.clear(); a.use('weapon')
        with a.at(64, 70, 0, k.size): draw(a)
        im = a.compose(); b = im.getbbox(); put(n, im, (b[0] + b[2]) // 2, (b[1] + b[3]) // 2)
    for i, z in enumerate((.74, .46)):                                       # ключ разворачивается бородкой к створам: виден всё короче
        def flat(a, z=z):
            with a.at(0, 0, 0, 1, z): k.weapon(a, NS(**{**dict(t=.6, blink=False, hurt=False), **ps[0]}))
        part(f'key{i + 1}', flat)
    for i in range(0):                                                       # мелкий поворот больше не нужен: поворот показан вблизи, close()
        def turn(a, i=i):
            a.E('oldiron', 0, 0, 5.4, 5.4, vol=2); a.E('bronze', 0, 0, 3.6, 3.6, vol=1)
            with a.at(0, 0, i * 15): bosses.ring(a, 0, 0, 3.6, 12, 'oldiron', 1, 6); bosses.ring(a, 0, 0, 3.4, 11.8, 'oldiron', 3, 2.8); bosses.ring(a, -.6, -.6, 3.4, 11.6, 'oldiron', 4, 1)
        part(f'turn{i}', turn)
    def lock(a):                                                             # личина замка на створах
        a.P('oldiron', -13, -17, 13, -17, 15, -12, 15, 11, 9, 18, 0, 21, -9, 18, -15, 11, -15, -12, vol=3); a.l('bronze', 3, 1.8, -11, -14.6, 11, -14.6, 12.6, -11, 12.6, 10, 8, 15.6, 0, 18, -8, 15.6, -12.6, 10, -12.6, -11, -11, -14.6)
        [a.E('bronze', x, y, 1.6, 1.6, vol=1) for x, y in ((-10.6, -12), (10.6, -12), (-10.6, 8), (10.6, 8))]; a.E('oldiron', 0, -1, 8.4, 8.4, vol=2); a.E('rune', 0, -3.4, 3.4, 3.4, vol=0, lift=-2); a.P('rune', -1.8, -2, 1.8, -2, 2.8, 5.4, -2.8, 5.4, vol=0, lift=-2); a.E(bosses.K, 0, -3.4, 2.4, 2.4, vol=0, ink=False); a.P(bosses.K, -1.1, -2, 1.1, -2, 1.9, 4.6, -1.9, 4.6, vol=0, ink=False)
    part('lock', lock)
    close()


def close():
    """замок вблизи: створы из досок, рунный диск со скважиной, засовы, ключ с торца (просьба автора 02.01.2027: сцена была дешёвой)"""
    R = bosses.ring; K = bosses.K; import random; rnd = random.Random(7)
    def big(n, draw, cx=80 - OX, cy=80 - OY, pivot=None):
        a = Art(); a.layers.clear(); a.order.clear(); a.use('weapon')
        with a.at(cx, cy): draw(a)
        im = a.compose(); b = im.getbbox(); put(n, im, *(pivot or ((b[0] + b[2]) // 2, (b[1] + b[3]) // 2)))
    bosses.M['gwood'] = bosses.OWN['gwood'] = bosses.ramp('10131c', '232a38', '38435a', '505e78', '72829c')
    def door(a):                                                             # шесть досок, щель посередине, железные полосы сверху и снизу
        for i in range(4):
            x = -75.6 + i * 37.4 + (1.2 if i > 1 else -1.2); a.P("gwood", x, -76, x + 36.4, -76, x + 36.4, 76, x, 76, vol=3)
            for _ in range(8): y = rnd.randint(-70, 48); u = x + rnd.uniform(4, 32); a.l('gwood', rnd.choice((1, 1, 3)), 1.2, u, y, u + rnd.uniform(-1.4, 1.4), y + rnd.randint(8, 22))
            y = (-30, 38, 30, -34)[i]; a.E('gwood', x + 14, y, 3.4, 5, vol=0, lift=-1); a.E('gwood', x + 14, y, 1.6, 2.6, vol=0, lift=-2)
        a.P(K, -1.8, -76, 1.8, -76, 1.8, 76, -1.8, 76, vol=0, ink=False)
    big('door', door)
    def disc(a):                                                             # диск: обод, восемь рунных камней, посередине скважина
        a.E('oldiron', 0, 0, 44, 44, vol=5); R(a, 0, 0, 41, 41, 'oldiron', 3, 2); R(a, 0, 0, 27, 27, 'oldiron', 1, 3); R(a, 0, 0, 25.6, 25.6, 'bronze', 3, 2.2)
        for i in range(8): x, y = bosses.d(i * 45 + 22.5); a.E('oldiron', x * 34, y * 34, 2.2, 2.2, vol=1)
        for i in range(8): x, y = bosses.d(i * 45); a.E(K, x * 34, y * 34, 5.4, 5.4, vol=0, ink=False); a.E('granite', x * 34, y * 34, 4.4, 4.4, vol=1, ink=False)
        a.E('oldiron', 0, 0, 20, 20, vol=4); R(a, 0, 0, 17.6, 17.6, 'oldiron', 4, 1)
        a.E('bronze', 0, -4, 9.4, 9.4, vol=2); a.P('bronze', -5.4, 0, 5.4, 0, 7.6, 16, -7.6, 16, vol=2); a.E(K, 0, -4, 6, 6, vol=0, ink=False); a.P(K, -3, -2, 3, -2, 4.8, 13.4, -4.8, 13.4, vol=0, ink=False)
    big('disc', disc, pivot=(80, 80))
    def rune(a): a.E('rune', 0, 0, 4.4, 4.4, vol=0, lift=1, ink=False); a.E('rune', 0, 0, 2.4, 2.4, vol=0, lift=2, ink=False)
    big('rune', rune)
    def runeg(a): a.E('gold', 0, 0, 4.4, 4.4, vol=0, lift=1, ink=False); a.E('gold', 0, 0, 2.4, 2.4, vol=0, lift=2, ink=False)
    big('runeg', runeg)
    def bolt(a):                                                             # засов: толстый брус с набалдашником
        a.P('oldiron', -42, -6, 40, -6, 45, 0, 40, 6, -42, 6, vol=4); a.l('oldiron', 4, 1.4, -40, -3.4, 39, -3.4); [a.L('bronze', 3, x, -6.6, x, 6.6, vol=1) for x in (-30, 24)]; a.E('oldiron', -44, 0, 7, 9, vol=4); a.tone('oldiron', 4, -47, -4)
    big('bolt', bolt, pivot=(80, 80))
    def hasp(a): a.P('oldiron', -8, -12, 8, -12, 9, -7, 9, 7, 8, 12, -8, 12, -9, 7, -9, -7, vol=3); [a.E('bronze', 0, y, 1.9, 1.9, vol=1) for y in (-9, 9)]; a.P('oldiron', -9, -6, 9, -6, 9, 6, -9, 6, vol=2, lift=1)
    big('hasp', hasp)
    def bow(a, q, l, tip=0):                                                 # ключ с торца: кольцо к зрителю, q — поворот, l — сколько стержня ещё снаружи
        if tip: a.P('oldiron', -3.4, -2, 3.4, -2, 4.4, -l, -4.4, -l, vol=2)
        with a.at(0, 0, q):
            a.E('oldiron', 0, 0, 7, 7, vol=3); R(a, 0, 0, 7.6, 19, 'oldiron', 1, 8); R(a, 0, 0, 7.4, 18.8, 'oldiron', 3, 4.4); R(a, -.8, -.8, 7.2, 18.4, 'oldiron', 4, 1.4)
            a.E('bronze', 0, 0, 4.4, 4.4, vol=2); a.E('rune', 0, 0, 2.2, 2.2, vol=0, lift=1, ink=False)
    for i in range(7): big(f'bow{i}', lambda a, i=i: bow(a, i * 15, 0), pivot=(80, 80))


def leaves():
    """створы врат — то, чем закрытая картинка отличается от открытой"""
    L = json.loads((GAME / 'data' / 'land.json').read_text(encoding='utf8')); im = Image.open(GAME / 'art' / 'land.png').convert('RGBA')
    c, o = (im.crop((a[0], a[1], a[0] + a[2], a[1] + a[3])) for a in (L['v_gates'], L['v_gates_'])); import numpy as np
    A, B = np.array(c), np.array(o); m = (A != B).any(axis=2); ys, xs = np.where(m); x0, x1, y0, y1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1; A[~m] = 0; mid = (x0 + x1) // 2; d = Image.fromarray(A); ax, ay = L['v_gates'][4:6]
    for n, u, v in (('leafl', x0, mid), ('leafr', mid, x1)): pics[n] = (d.crop((u, y0, v, y1)), ax - u, ay - y0)
    print('створы', x0 - ax, mid - ax, x1 - ax, y0 - ay, y1 - ay)


if __name__ == '__main__':
    dragons(); keeper(); leaves(); W = 1024; x = y = h = 0; out = {}; O = Image.new('RGBA', (W, 1024))
    for n, (im, ax, ay) in pics.items():
        if x + im.width + 2 > W: x, y, h = 0, y + h + 2, 0
        O.paste(im, (x, y)); out[n] = [x, y, im.width, im.height, ax, ay]; x += im.width + 2; h = max(h, im.height)
    O = O.crop((0, 0, W, y + h)); O.save(GAME / 'art' / 'parting.png', optimize=True); (GAME / 'data' / 'parting.json').write_text(json.dumps(out, default=int), encoding='utf8'); print(O.size, {k: v for k, v in out.items() if k[-1] not in '1234567'})
    b = Image.new('RGB', O.size, (74, 80, 76)); b.paste(O, (0, 0), O); len(sys.argv) > 1 and b.save(sys.argv[1])
