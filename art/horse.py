"""Один конь на всех: степняки (folk/steppe.py), рыцари (hero/riders.py), мёртвые (hero/deathride.py).
Стоит вполоборота к игроку: спереди грудь, две передние ноги и длинная морда, круп уходит назад влево.
Ног седока не видно. Оружие в левой от игрока руке: это ближний к игроку бок, поэтому и рука, и клинок всегда поверх шеи коня.
Вторая рука держит повод перед седлом, повод идёт от неё к уздечке: seat()."""
import math
from kit import INK as K, d

# шаг: у каждой ноги свой черёд (ближняя задняя, ближняя передняя, дальняя задняя, дальняя передняя), три ноги всегда на земле
STEP = {(-1, -1): 0, (1, -1): .25, (-1, 1): .5, (1, 1): .75}
# галоп по четырём кадрам: (вынос вперёд, высота копыта)
RUN = {1: ((13, 7), (10, 0), (-5, 0), (-10, 11)), -1: ((-12, 5), (-8, 9), (8, 7), (5, 0))}


def steed(coat='brown', mane='coal', cloth='red', trim='gold', plate=None, full=False, eye=None, blaze=None, sock=None, plume=None, spike=False, dead=False, sign=None):
    """full — попона до колен, plate — налобник и нагрудник, dead — вместо морды череп, на боку рёбра"""
    def draw(a, p, u):
        S = getattr(p, 'steed', None) or {}; flip = S.get('flip')
        with a.at(60 if flip else 0, 0, 0, -1 if flip else 1, 1): horse(a, p, u, S)
        a.use('legs')

    def horse(a, p, u, S):
        gait, run = S.get('legs'), S.get('stride'); walk = p.pose == 'walk'; moving = walk or gait or run is not None; dn = getattr(p, 'down', 0); Y = 54 - u.long + p.bob * .5; Y += (43 - Y) * dn; sw = p.sway; rear = gait in ('rear', 'kick')
        view = (.55, 0, 0, .55)[p.f % 4] if p.pose == 'turn' else 1      # на развороте конь смотрит прямо на игрока

        def leg(q, side):
            front, near = q > 0, side < 0; lo = 0 if near else -1; fw = up = 0
            if walk:
                t = (p.t + STEP[q, side]) % 1
                if t < .62: fw = 1 - t / .31
                else: v = (t - .62) / .38; fw = -1 + 2 * v; up = math.sin(math.pi * v) * 5
                fw *= 5.5
            if run is not None: fw, up = RUN[q][run if near else run - 1]
            if gait == 'out': fw, up = q * (12 if near else 8), 4 if near else 6
            if gait == 'tuck': fw, up = -q * (6 if near else 3), 5 if near else 3
            if rear and front: fw, up = (7 if near else 11), (13 if near else 17) + (3 if gait == 'kick' else 0)
            x0 = 30 + view * (3 if front and near else 13.5 if front else -20 if near else -9) + (0 if view > .9 else (1 - view) * side * 8); gy = (60 if near else 58.4) if front else (57.4 if near else 56)
            hx, hy = x0 - view * .5, Y + (15 if front else 11); x, y = x0 + fw * .9 * max(view, .3), gy + fw * .12 - up; bend = min(1, up / 7)
            if front: kx, ky = (hx + x) / 2 + 1 + 4.6 * bend, hy + (gy - hy) * .47 - 3.4 * bend
            else:                                                 # задняя: бедро вперёд до коленной чашки, скакательный сустав углом к хвосту, ниже него нога почти отвесная
                x -= 1.6 * bend; kx, ky = x0 + (x - x0) * .72 - 3 - 1.4 * bend, hy + (gy - hy) * .56 - 2.6 * bend; sx, sy = x0 + 4.2 + (x - x0) * .3, hy + 4.4 - bend
            w = 1.12 if full else 1
            if dn: kx, ky, sx, sy = fold(hx, hy, x, y, front)      # гибель: ноги подламываются, колено уходит вперёд
            if front: a.L(coat, 7.4 * w, hx, hy, kx, ky, vol=2, lift=lo)
            else: a.S(coat, hx - 5.4, hy - 2, hx + 4, hy - 3, sx + 1.6, sy, kx + 3, ky - .6, kx - 1.8, ky + 1.4, kx - 2.4, ky - 1.6, hx - 5, hy + 3, vol=3, lift=lo)
            a.L(sock if sock and near else coat, 4.3 * w, kx, ky, x - (.4 if front else 1), y - 3, vol=2, lift=lo); a.E(coat, kx, ky, (2.7 if front else 2.3) * w, (2.7 if front else 2.4) * w, vol=1, ink=False, lift=lo)
            if full: a.P(mane, x - 3.6, y - 5.4, x + 2.6, y - 5.6, x + 3.6, y - 1.6, x + .4, y - 2.8, x - 4, y - 1.4, vol=1, lift=lo)      # щётки над копытом у тяжёлого коня
            with a.at(x, y, -bend * (26 if front else -20)): a.P('coal', -2.7, -4, 2.2, -4, 4.2, .2, -3.2, .4, vol=1, lift=lo); near and a.l('iron', 3, 1, -1.6, -3.2, 1.4, -3.2)

        # хвост: тонкий у репицы, книзу шире, концы прядями
        tx, ty = 30 - 23 * view, Y + 4; fl = sw * 1.3 + (7 if moving else 0)
        with a.at(tx, ty, 14 * dn, 1, 1 - .5 * dn), a.at(-tx, -ty): a.S(mane, tx + 4, ty, tx + 1, ty - 5, tx - 5, ty - 6, tx - 10 - fl * .4, ty, tx - 11 - fl * .8, ty + 11, tx - 8 - fl, ty + 20, tx - 11 - fl * 1.1, ty + 28, tx - 4 - fl * .9, ty + 25, tx - 1 - fl * .6, ty + 16, tx - 3 - fl * .3, ty + 6, tx + 3, ty + 5, vol=3); a.l(mane, 4, 1.2, tx - 1, ty - 3, tx - 6, ty - 2, tx - 8 - fl * .5, ty + 7, tx - 6 - fl * .8, ty + 17); a.l(mane, 1, 1.2, tx - 2, ty + 1, tx - 5 - fl * .4, ty + 9, tx - 4 - fl * .7, ty + 18)      # высоко посаженный хвост дугой
        for q, side in ((-1, 1), (-1, -1), (1, 1)): leg(q, side)
        with a.at(0, 61, 0, 1, 1 - .2 * dn), a.at(0, -61): barrel(a, p, u, Y, view, sw)
        front_(a, p, u, S, leg, Y, view, sw, dn, walk, run, gait, rear, moving)

    def barrel(a, p, u, Y, view, sw):
        # корпус: круп, бок с подтянутым животом
        b = 30 - 24 * view; a.S(coat, b - .6, Y + 7, b + 3.6, Y - 1.6, b + 11, Y - 2.4, 26, Y + 1, 44, Y + 1, 46.6, Y + 12, 36, Y + 19.4, 25, Y + 14.6, b + 10, Y + 15.6, b + 2, Y + 14.6, vol=4)
        a.l(coat, 1, 1.3, b + 12, Y + 9, b + 11, Y + 13, b + 8, Y + 16)
        if dead:                                                  # шкура лопнула, под ней рёбра
            a.S(K, 13, Y + 8, 27, Y + 7, 28, Y + 15.4, 14, Y + 15, vol=0, ink=False)
            for i in range(4): a.l(dead, 3 - i % 2, 1.9, 14 + i * 3.8, Y + 7.6, 16.4 + i * 3.8, Y + 12.4, 14.6 + i * 3.8, Y + 15.4)
        h = [b - 1 - sw * .5, Y + (22 if full else 13)]
        if full:
            hem = [b - 1 - sw * .5, Y + 15, b + 5 - sw * .5, Y + 20.6, b + 9, Y + 16.6, b + 14 - sw * .3, Y + 21, b + 18, Y + 16.6, 27, Y + 19.6, 29, Y + 15]
            (a.P if dead else a.S)(cloth, *hem, 31, Y + 1, b + 8, Y - 1.4, b, Y + 5, vol=4); a.l(trim, 3, 1.5, *hem) if trim else None; sign and a.gem(sign, b + 9, Y + 11, 2.4); a.l(cloth, 1, 1.3, b + 6, Y + 8, b + 6, Y + 16); a.l(cloth, 1, 1.3, b + 14, Y + 8, b + 14, Y + 16)
        else:
            hem = [b + 7, Y + 11, b + 13, Y + 14.4, 27, Y + 12]; a.S(cloth, *hem, 31, Y, b + 9, Y - 1.4, vol=3); a.l(trim, 3, 1.5, *hem) if trim else None
        a.S('leath', 17, Y + 1, 19, Y - 4, 23, Y - 3, 31, Y - 2, 42, Y - 3, 43, Y + 4, 31, Y + 7, 20, Y + 5, vol=2)                      # седло

    def front_(a, p, u, S, leg, Y, view, sw, dn, walk, run, gait, rear, moving):
        leg(1, -1)
        # грудь, шея, голова: в отдельном слое поверх рук
        a.use('head'); cx = 30 + 9 * view; hx = 30 + 23.4 * view + sw * .2; hy = Y - 18.6 + (.8 * math.sin(p.t * 4 * math.pi) if walk else .3 * sw) + (3 if run is not None or gait == 'out' else 0) - (2 if rear else 0) - (3 if p.pose not in ('idle', 'walk', 'turn', 'death') else 0); hx += 2 if run is not None or gait == 'out' else 0
        if dn: hx += (47 - hx) * dn; hy += (52 - hy) * dn ** 1.5; Y -= 5 * dn      # голова опускается последней и ложится на землю
        neck = [cx - 11, Y + 12, cx - 8.6, Y + 2, hx - 15.4, hy + 7, hx - 12, hy - 2, hx - 5, hy - 7.4, hx + 2, hy - 5, hx + 5, hy + 3, hx + 1.4, hy + 13, cx + 11.6, Y + 4, cx + 13, Y + 9, cx + 11, Y + 15, cx + 5.4, Y + 20, cx - 1, Y + 21.4, cx - 8.6, Y + 18]      # шея крутой дугой, грудь колесом
        if dn: neck = [v + (w - v) * dn for v, w in zip(neck, LAID)]
        a.S(coat, *neck, vol=4)
        a.l(coat, 4, 1.3, hx - 13, hy + 9, cx - 7, Y + 2, cx - 8, Y + 8); a.l(coat, 1, 1.3, hx + 1, hy + 13, cx + 6, Y + 3)          # свет по шее и желоб под горлом
        a.l(coat, 1, 1.3, cx + 1, Y + 11, cx, Y + 19); a.l(coat, 3, 1.3, cx - 6, Y + 9, cx - 5, Y + 14)                            # две мышцы груди
        if full:
            hem = [cx - 11, Y + 16, cx - 6, Y + 21.6, cx - 1, Y + 18, cx + 4, Y + 22, cx + 11, Y + 15]
            (a.P if dead else a.S)(cloth, *hem, cx + 11.6, Y + 6, hx + 4, hy + 12, hx - 10, hy + 6, cx - 8, Y + 6, vol=4); trim and a.l(trim, 3, 1.5, *hem)
        if plate: a.S(plate, cx - 9.6, Y + 7, cx + 1, Y + 10.6, cx + 10.6, Y + 7, cx + 8, Y + 13, cx + .6, Y + 16.6, cx - 7, Y + 13, vol=4); trim and a.l(trim, 3, 1.5, cx - 9, Y + 7.4, cx + 1, Y + 11, cx + 10, Y + 7.4); a.l('white', 4, 1, cx + .6, Y + 12.6, cx + .6, Y + 15)
        else: a.L('leath', 2.4, cx - 9, Y + 7, cx + .6, Y + 12, cx + 10, Y + 8, vol=1); trim and a.gem(trim, cx + .6, Y + 12.6, 2)
        # грива: узкая полоса вдоль верха шеи, пряди острые и лежат на шее. У мёртвого вместо неё позвонки и редкие рваные клочья
        fly = sw * .8 + (2.4 if moving else 0); at = lambda t: (cx - 8 + (hx - 9.6 - cx + 8) * t - 3.4 * math.sin(math.pi * t), Y + 3 + (hy - 4 - Y - 3) * t - 2 * math.sin(math.pi * t))
        if dead:
            for i in range(6): x, y = at(.02 + i * .17); a.P(dead, x + 2.6, y + 2.6, x - 3.4, y - 1.2 + i % 2, x + 1.6, y - 2, vol=1); a.E(dead, x + 1.6, y + .6, 1.9, 1.8, vol=1)
        else:
            top = [v for i in range(6) for v in at(i / 5)]; low = []
            for i in range(5, 0, -1): (x, y), (X, Z) = at(i / 5), at(i / 5 - .1); low += [x + 5, y + 3, X + 5.4 - fly * .5, Z + 11 + i % 2 * 2.4, X + 3, Z + 3.4]
            a.P(mane, *[v - (3.4 if k % 2 == 0 else 2.6) for k, v in enumerate(top)], *low, vol=3)
            for i in range(1, 6): x, y = at(i / 5 - .06); a.l(mane, (0, 4)[i % 2], 1.1, x - .4, y - .4, x + 1.6, y + 3, x + 3.6 - fly * .4, y + 6)
        ang = -40 * dn - 21 * view - (6 if rear else 0) - (7 if run is not None else 0) - (8 if p.pose in ('attack', 'crit', 'skill') else 0)      # в бою голова вскинута, морда смотрит вперёд, а не в землю
        if dn < .3: rein(a, p, u, hx, hy, ang, cx, Y)
        with a.at(hx, hy, ang, 1.06, 1): (skull if dead else face)(a, p, u, sw)

    def rein(a, p, u, hx, hy, ang, cx, Y):
        """повод от кулака седока к кольцу уздечки. Кулак свободен от поводьев (лук, разворот) — повод лежит на холке"""
        q = math.radians(ang); bx, by = hx - 5.2 * math.cos(q) - 15.4 * math.sin(q), hy - 5.2 * math.sin(q) + 15.4 * math.cos(q); x, y = cx - 6, Y - 1
        if abs(p.off[0] - REIN[0]) + abs(p.off[1] - REIN[1]) < 9 and not (getattr(p, 'steed', None) or {}).get('flip'):
            l = math.radians(p.lean * .8); s = getattr(u, 'rs', 1); X, Z = (p.off[0] - 30) * s, (p.off[1] - 47) * s; x, y = 30 + p.dx * .4 + X * math.cos(l) - Z * math.sin(l), 47 + p.bob - u.long + X * math.sin(l) + Z * math.cos(l)
        a.l(K, 0, 3, x, y + 1, (x + bx) / 2, (y + by) / 2 + 3.4, bx, by); a.l(trim or 'leath', 3, 1.4, x, y + 1, (x + bx) / 2, (y + by) / 2 + 3.4, bx, by)

    def ears(a, sw):
        """дальнее ухо меньше и наполовину за лбом, ближнее целиком, внутри тёмное"""
        a.P(coat, 1.4, -4, 4.4, -13 + sw * .4, 6, -3.4, vol=2, lift=-1); a.P(coat, -7, -3.4, -5.4, -14.6, -.8, -4.6, vol=2); a.l(coat, 0, 1.3, -5, -10, -4.2, -5.4)

    def face(a, p, u, sw):
        """голова в три четверти: ближняя щека круглая и широкая, дальняя сторона уходит за спинку носа, дальний глаз виден краешком под надбровьем"""
        ears(a, sw)
        a.S(coat, -7.4, -2.4, -3.4, -6.4, 2, -6.6, 5, -3.6, 6.2, .4, 5.6, 4.4, 4, 8, 3.8, 14, 5.6, 18.6, 5, 23, 1.4, 25.6, -3.4, 24.8, -5.4, 20.6, -4.8, 15.4, -7.4, 12, -9.4, 7, -9, 1.6, vol=4)
        a.l(coat, 1, 1.4, -8, 8.6, -5.6, 12.4, -3.2, 12.4, -2, 9); a.l(coat, 3, 1.6, .4, -3, 1, 6, .8, 14.6)                     # край круглой щеки и светлая спинка носа
        if blaze: a.P(blaze, -.8, -4.4, 2.6, -4.4, 2.2, 6, 2.6, 16.6, -.6, 16.6, 0, 6, vol=1, ink=False)
        a.S('coal' if coat not in ('white', 'grey', 'silver') else 'grey', -4.8, 19.4, 0, 17.8, 4.8, 18.4, 5.2, 21.6, 3.4, 24.6, .4, 25.6, -3.4, 24.6, vol=2, ink=False, lift=1)
        a.S(K, -3.4, 20.6, -1.2, 19.4, -.6, 21.4, -2.4, 22.6, vol=0, ink=False); a.l(K, 0, 1.2, 3.8, 19.8, 3.4, 21.6)                # ближняя ноздря целиком, дальняя чертой
        a.l(K, 0, 1, -3, 23.6, 0, 24.6, 3.6, 23.6)
        forelock(a, p, sw)
        a.S(K, -6.6, 1.6, -3.6, .4, -1.2, 2.8, -2, 5.4, -5, 5.6, vol=0, ink=False); a.P(K, 3.2, 1.4, 5.6, .8, 5.4, 4, 3.6, 4.6, vol=0, ink=False)
        if p.blink: a.l(coat, 1, 2.6, -6, 3.4, -2, 4); a.l(coat, 1, 2, 3.4, 3, 5.2, 2.8)
        else: a.E(eye or 'amber', -3.6, 3.6, 1.4 if eye else 1.2, 1.3 if eye else 1.1, vol=0, ink=False); a.tone('white', 4, -4.2, 2.6); a.tone(eye or 'amber', 3, 4.4, 3)
        a.l(coat, 3, 1.8, -7, -.2, -3.4, -1, -.8, 1); a.l(coat, 3, 1.6, 2.8, 0, 5.6, -.8)
        a.L('leath', 1.8, -5, 15.6, 0, 16.6, 4, 15, vol=1); a.L('leath', 1.8, -7.8, -1.6, -8, 6, -4.8, 15, vol=1); a.L('leath', 1.8, -7.4, -2, 0, -3.6, 5, -2.6, vol=1)      # уздечка
        if trim: a.tone(trim, 4, 3.4, 15); a.gem(trim, -5.4, 15.6, 1.2)
        if plate:
            a.S(plate, -5, -4.4, 0, -7.2, 4.4, -4.6, 3.6, 0, 2.6, 3, 1.4, 10, -.6, 9, -1.2, 2.4, -3, -1, vol=3); a.l('white', 4, 1, -.6, -4, .4, 5); a.gem(eye or 'ruby', .6, -2.6, 1.6)
        if spike: a.P(trim or plate, -1.4, -4, 2.2, -4, 3.4, -17, vol=1); a.l('white', 4, 1, 1, -5, 2.8, -13)

    def forelock(a, p, sw):
        if plume: a.S(plume, 0, -5, -4, -12, -10 - sw, -16, -14 - sw, -12, -9 - sw, -10, -4, -3, vol=3)
        elif not plate: a.P(mane, -3.4, -7.6, 3, -8.4, 4, -3.4, 2.6, 1.6 + sw * .3, 1, -2, -.8, .6 + sw * .2, -1.6, -2.6, -4, -1.4, vol=2)

    def skull(a, p, u, sw):
        """череп коня: широкий лоб, глубокие круглые глазницы с огоньком в глубине, скулы, долгая узкая спинка носа и провал ноздрей. Пасть всегда закрыта"""
        m = dead; ears(a, sw)
        a.S(m, -4.4, 12, 0, 14, 4.8, 12, 5, 20, 3.6, 25, .2, 26, -3.4, 25, -5, 20, vol=2, lift=-1)                             # нижняя челюсть
        a.S(m, -7.8, -2.4, -4, -6.8, 0, -7.4, 3.6, -6, 5.8, -2, 6.2, 2.6, 5, 7, 3.8, 9.4, 3.8, 15, 5, 19.4, 3.8, 22.4, .2, 23.4, -3.8, 22.4, -5.4, 19.4, -4.2, 15, -5.4, 10.4, -8.6, 7.4, -9, 3, vol=4)
        a.E(K, -4.6, 2.4, 3.2, 3.4, vol=0, ink=False); a.S(K, 3, .2, 5.4, -.4, 5.6, 4, 4, 5.4, 2.8, 3.4, vol=0, ink=False)       # ближняя глазница круглая, дальняя уходит за край
        if not p.blink: a.E(eye, -4.2, 2.9, 1.5, 1.6, vol=0, ink=False, lift=1); a.tone('white', 4, -4.2, 2.4); a.E(eye, 4.2, 2.6, 1, 1.2, vol=0, ink=False, lift=1)
        a.l(m, 4, 1.4, -8, -1.2, -4.6, -2, -1.6, 0); a.l(m, 4, 1.2, 2.4, -.8, 5.4, -2); a.l(m, 1, 1.3, -8, 7.6, -5, 9.8, -3.4, 13)
        for k in (-1, 1): a.S(K, k * .7, 16, k * 2.8, 17.4, k * 2.6, 20, k * .8, 19.6, vol=0, ink=False)                         # ноздри
        a.l(m, 4, 1.4, 0, -4, 0, 13); a.l(m, 1, 1, -4.4, 22.2, 0, 23.6, 4.4, 22.2)
        a.l(m, 0, 1, 2, -6.4, 1.2, -3.8, 2.4, -2)
        if plate: a.P(plate, -5.6, -4.4, 0, -8.4, 5.6, -4.4, 2.4, -1.4, 0, 5, -2.4, -1.4, vol=3); trim and a.l(trim, 3, 1.2, -4.8, -4.4, 0, -7, 4.8, -4.4); a.gem(eye, 0, -3, 1.5)
        if spike: a.P(plate or m, -2, -5, 1.6, -5, 2.6, -17, vol=1)
    return draw


# ------------------------------------------------------------------ гибель
LAID = [27, 58, 27, 48, 33, 45, 38, 44.4, 43, 46, 47, 49, 50, 54, 48, 60, 45, 61, 42, 61.6, 38, 61.8, 34, 61.8, 30, 61.6, 27.4, 60.4]      # шея лежащего коня
def fold(hx, hy, x, y, front, L=10.6):
    """подломленная нога: копыто стоит, бедро опускается, колено выходит вперёд"""
    vx, vy = x - hx, y - hy; q = math.hypot(vx, vy) or 1; h = math.sqrt(max(0, L * L - q * q / 4)); kx, ky = (hx + x) / 2 + vy / q * h, min(58.6, (hy + y) / 2 - vx / q * h); return kx, ky, (hx + kx) / 2, (hy + ky) / 2 + 2
def death(u):
    """у коня подламываются ноги, он оседает на брюхо и роняет голову на землю; седок валится ему на круп. Всё вместе занимает одну клетку (просьба автора 31.12)"""
    import rig; ks = []; low = 17.4 + u.long - 30
    for i, (k, r) in enumerate(((0, 0), (.12, .02), (.34, .08), (.62, .26), (.86, .6), (1, 1.05), (1, .97), (1, 1))):
        q = rig.rest(u); q.update(down=k, hurt=True, blink=i > 1, pose='death', t=i / 7, f=i, tilt=(0, 0, 4, 5, 2, 0, 0, 0)[i], seat=(2 * r, (low + 7) * (.45 * k + .55 * r)), roll=-74 * r, headx=0,
                              hand=(u.hand[0] + 2 * r, u.hand[1] + 3 * r), off=(REIN[0] + 9 * r, REIN[1] - 2 * r), drop=max(0, min(1, (k - .2) * 1.6)), lay=1); ks.append(q)
    return ks
def dropped(a, p, u, sc):
    """оружие лежит вдоль туловища, а не торчит в соседнюю клетку"""
    q = p.drop; e = 4 if u.kind == 'bow' else -86; L = 0 if u.kind == 'bow' else min(26, (u.wlen - 14) / 2)
    with a.at(u.hand[0] + (31 + L - u.hand[0]) * q, 36 + (22 if u.kind == 'bow' else 24.6) * q - 9 * math.sin(math.pi * q), u.wa + (e - u.wa) * q, sc): u.weapon(a, p)


# ------------------------------------------------------------------ посадка
REIN = (38, 48)
def saddle(U, hand=(11, 42), wa=None):
    """боец садится в седло: оружие в левой от игрока руке, другая держит повод"""
    U.sh, U.so, U.hand, U.off, U.off_, U.size, U.rs, U.hs = (20, 37), (41, 37), hand, REIN, None, .9, .9, .92
    if wa is not None: U.wa = wa


def seat(u, ks):
    """все позы написаны для правой руки: кисть подтягивается к седоку, свободная остаётся на поводе"""
    for k in ks:
        if u.kind == 'bow' and k.get('pose') not in ('idle', 'walk', 'hurt', 'death'):      # стреляет поверх головы коня: лук поднят и виден целиком, морда открыта
            k['hand'] = (k['hand'][0] + 5, min(26, k['hand'][1] - 16)); k['off'] = (k['off'][0], k['off'][1] - 11) if k.get('off') else REIN; continue
        x, y = k['hand']; far = max(0, x - 31); wa = k.get('wa', u.wa); low = 0; busy = k.get('pose') not in ('idle', 'walk', 'hurt', 'death')
        if busy and u.kind != 'throw' and 55 <= wa <= 135: low = 10 if u.kind == 'thrust' else 10 * min(1, far / 9)      # клинок и древко идут под мордой коня, вдоль груди
        if busy and u.kind == 'throw' and y < 34 and x > 16: x, y, far = max(x, 45), y - 5, 8      # аркан крутится над мордой коня, лицо седока открыто
        if k.get('pose') == 'skill' and u.kind != 'bow' and abs(wa) < 60 and x > 30: k.update(hand=(9, y + 4), wa=-abs(wa) * .4, off=REIN); continue      # призыв: оружие поднято с открытой стороны, а не перед лицом
        k['hand'] = (x - far * (.5 if wa >= 55 else -.1), y + low); bow = u.kind == 'bow' and (k.get('hold') or k.get('shot'))
        if k.get('pose') in ('attack', 'skill') and far > 3: k['dx'] = k.get('dx', 0) + far * .22
        if not bow: k['off'] = REIN
    return ks
