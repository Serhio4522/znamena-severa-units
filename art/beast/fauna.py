"""Рисование четвероногих в проекции катапульты. Координаты лап в пространстве
(поперёк, высота, вдоль спины). Морда, уши и доспехи нарисованы в три четверти.
Размах и момент попадания задаёт прежняя хореография Beast.motion.
"""
from math import sin, cos, radians
from kit import INK as K, M, YY, smooth
from units import ring
from wyrm import path, tube, mask

C, S = cos(radians(31)), sin(radians(31))


def ground(x, h, z):
    return 29 + x*C + z*S, 55 - .93*h + .14*(z*C - x*S)


def draw(a, p, u):
    with a.at(0, 4.5):
        quadruped(a, p, u)


def quadruped(a, p, u):
    from beasts import Wolf, Boar, Bear, Elk
    wolf, boar, bear, elk = [isinstance(u, kind) for kind in (Wolf, Boar, Bear, Elk)]
    name = u.id.partition('-')[0]
    m, dark, pale = u.mat, u.dark, u.pale
    # Высота в холке, объём грудной клетки, ширина поставленных лап.
    h, r, w = ((36, 10, 9) if wolf else (39, 13, 10) if boar else
               (44+u.hump, 15, 11) if bear else (44, 10, 8))
    f = p.fall
    tilt = p.tilt*(1-f)
    dy = p.bob+p.lo
    lift = max(0, -tilt-8) if p.pose in ('attack', 'skill') else 0
    reach = max(0, p.dx / 9)
    # При падении корпус упирается в землю, ноги расходятся в стороны.
    def trunk(x, y):
        return x + f*(y-29)*.17, y + dy + (x-28)*sin(radians(tilt)) + f*(52-y)*.77
    back_y = 54 - h + r + (5 if bear else 1)
    chest_y = 54 - h + r + 5
    if bear:
        back_y = 33
        chest_y = 29-u.hump*.45
    elif elk:
        back_y, chest_y = 29, 25
    def leg(i):
        rear, far = i < 2, i%2 == 0
        sign = 1 if far else -1
        z = -14 if rear else 13
        x, y = ground(sign*w, 0, z+p.st[i]*u.wide)
        x += p.st[i]*2
        if bear:
            # Передние лапы разведены. Задние под крупом, пятка не торчит вбок.
            if rear: x += 2 if not far else -3
            else: x += 1.5 if far else -1
        if rear and (boar or elk):
            x -= 1 if far else 2.5
        y -= p.up[i]*5
        if not rear:
            x += lift*.25
            y -= lift*.38
        topx, _ = ground(sign*(w-1), 0, z)
        tx, ty = trunk(topx, (back_y+4 if rear else chest_y+4) - sign*1.6)
        if f:
            x += (sign*5+5)*f
            y += (57+2*(not far)-y)*f
        if i == 3:
            x += 6*max(0,p.st[i]-1)
            p.paw = a.tr(x, y)
        # Скакательный сустав, тёмная внутренняя сторона и свет по запястью.
        mx = (tx+x)*.5 + (-3.5 if rear else 1)
        my = (ty+y)*.5
        mat, sh = m, -1 if far else 0      # дальняя лапа той же масти, просто в тени
        if bear:
            tx += (3 if not far else -2) if rear else (1 if far else -1)
            mx = tx*.42 + x*.58 - (.8 if rear else 0)
            my = ty*.52 + y*.48
        thick, thin = u.lw
        if wolf or bear:
            up = i == 3 and p.pose == 'attack' and p.up[3] >= 1.5      # занесённая лапа: плечо, локоть вниз и вперёд, кисть перед мордой
            p.elbow = None
            if up:
                hi = y < ty + 8                                  # замах: локоть вниз, кисть вверх. Удар: рука тянется вперёд
                if hi: x += 3; y = min(y, ty) - 3
                else: x += 5; y += 1
                p.elbow = (tx+(5 if bear else 3), ty+(9 if bear else 7)) if hi else ((tx+x)/2-1, (ty+y)/2+3)
            paw(a, u, u.sock or mat, sh, rear, far, bear, tx, ty, x, y, p.elbow)
            u.foot(a, p, i, (x, y), far)
            return
        thick += 1.5*rear
        if rear and (elk or boar):
            # Колено под животом, пятка позади колена, плюсна почти вертикальна.
            kx, ky = tx + 1.7 + .25*(x-tx), ty + .31*(y-ty)
            mx, my = x-1.1-.18*(x-tx), ty + .59*(y-ty)
            a.L(mat, thick, tx, ty, kx, ky, vol=2, lift=sh)
            a.L(mat, thin+1, kx, ky, mx, my, vol=2, lift=sh)
            a.E(mat, kx, ky, thick*.46, thick*.49, vol=2, ink=False, lift=sh)
            thick = thin + 1
        else:
            a.L(mat, thick, tx, ty, mx, my, vol=2, lift=sh)
        a.L(u.sock or mat, thin, mx, my, x, y-2, vol=1, lift=sh)
        a.E(mat, mx, my-.7, thick*.49, thick*.49, vol=2, ink=False, lift=sh)
        if not far:
            a.E(mat, tx, ty, thick*.53, thick*.57, vol=2, ink=False)
            if rear and (elk or boar):
                a.l(mat, 3, 1.4, tx-2, ty, kx-2, ky)
            else:
                a.l(mat, 3, 1.5, tx-thick*.28, ty, mx-thin*.29, my)
        u.foot(a, p, i, (x, y), far)

    a.use('back')
    leg(0)
    leg(2)
    a.use('body')
    with a.at(28, 35+dy+f*13, tilt, 1, 1-f*.41), a.at(-28,-35):
        # Хвост за бедром, переднее плечо ближе к зрителю.
        with a.at(14,back_y-2,p.tail):
            if wolf:
                high = name in ('vozhak','belyy_vozhak')
                with a.at(0, 0, 9 if high else -8, 1, -1 if high else 1):
                    q = p.sway
                    a.S(m, 5,-3, -3,-6, -10,-3, -14,5, -16+q,17, -10+q*.6,14, -5,8, 3,5, vol=3)
                    a.flat(pale,3,-15,8,-11,9,-12+q*.6,12,-16+q,17, sm=True)
            elif boar:
                a.L(dark, 2, 1,0,-6,-3,-9,0,-7,3,-4,1,-7,-3,-11,-4,-12,1,vol=1)
            elif elk:
                a.P(pale,0,-2,-4,-1,-5,5,0,3,vol=1)
        y, t = back_y, chest_y
        if bear or elk:
            # Низкий округлый круп плавно переходит в холку под шеей.
            rump = y - r + (3 if bear else 1)
            ridge = t - r + (2 if bear else 0)
            a.S(m,10,y+5,9,y-3,13,rump+2,20,rump,30,ridge,38,ridge+2,
                44,t,41,t+r,28,t+r+1,19,y+r-2,11,y+9,vol=4)
            a.flat(m,2,10,y-2,15,rump+3,23,rump+1,32,ridge+2,26,t-1,18,y-5,13,y)
            a.l(m,4,1.5,12,y-4,15,rump+3,21,rump+1,26,ridge+3)
        else:
            a.S(m, 10,y-4, 17,y-r, 26,t-r-4, 36,t-r-4, 45,t-6,
                46,t+5, 39,t+r+2, 26,t+r-1, 14,y+r, 9,y+4,vol=4)
            wolf and a.flat(dark,2, 11,y-4,17,y-r+1,27,t-r-3,38,t-r-2,32,t-7,23,y-6, sm=True)
            boar and a.l(m,4,1.4,13,y-5,17,y-r+2)
        if boar:                                              # щетина одним гребнем из четырёх крупных прядей
            k = u.ridge; w_ = [12,y-r+7]
            for j in range(4):
                x, b = 15+5.4*j, y-r+3-j*1.5
                w_ += [x-5,b-k-2, x+2,b-1]
            a.P(u.bristle,*w_,38,t-r+2,26,t-r+4,vol=2)
        if name in ('staryy_volk','medved_shatun'):
            for j in range(2+int(bear)):
                with a.at(15+5*j,y-r-j+5*bear+1,-30+14*j):
                    a.L('wood',1.8,0,2,0,-10,vol=1)
                    a.P('red' if wolf else 'wood',-2,-7,-2,-12,0,-10,2,-13,2,-7,vol=1)
        if name=='boevoy_medved':
            a.L('wood',2,21,26,21,3,vol=1)
            a.P('red',21,3,10,1+p.sway,4,5,9,8,5,12,21,12,vol=2)
            a.gem('gold',15,7)
    leg(1)
    if p.up[3] < 1 or p.pose != 'attack':
        leg(3)
    with a.at(28, 35+dy+f*13, tilt, 1, 1-f*.41), a.at(-28,-35):
        mantle(a,p,u,name,back_y)
    # Голова следует за шеей, опорные лапы остаются на земле.
    hx, hy = trunk(39 if not elk else 37, 27 if wolf else 34 if boar else 28 if bear else 19)
    hx += p.hx + reach*5 + f*3
    hy += p.hy + p.ha*.11 + f*5
    neck = trunk(32,chest_y+1)
    a.L(m, 16 if elk else 19, *neck,hx-2,hy+2, vol=3, ink=False)
    a.use('head')
    with a.at(hx,hy,tilt*.46+p.ha*.75+18*f - (7 if elk else 0)*(1-f)):
        if wolf:
            canine(a,p,u,name)
        elif boar:
            tusks(a,p,u,name)
        elif bear:
            ursine(a,p,u,name)
        else:
            moose(a,p,u,name)
    if name == 'medved_shatun':
        # Ошейник лежит на холке. Цепь висит на скобе и качается независимо от челюсти.
        with a.at(*trunk(24,35),tilt*.28):
            a.L('leath',5,-3,-12,-4,-5,0,0,8,5,vol=2)
            for x,y in ((-3,-10),(-4,-5),(5,3)):
                a.E('gold',x,y,1.3,1.3,vol=2)
            with a.at(0, 0, -8 + p.sway*4 + 56*f):
                for i in (0, 8, 16):
                    a.E('iron_',0,i,3.4,4.2,vol=2)
                    a.E(K,0,i,1.65,2.35,vol=0,ink=False)
                    a.l('silver',3,1.2,-2,i,-2,i-2,0,i-3)
                    if i < 16:
                        a.L('steel',2,0,i+2,0,i+6,vol=2)
    if p.up[3] >= 1 and p.pose == 'attack':      # бьющая лапа поверх морды
        leg(3)


def paw(a, u, m, sh, rear, far, bear, tx, ty, x, y, up=None):
    """нога одной фигурой от бедра до пальцев: сужается к запястью и сразу переходит в стопу, без шаров на суставах"""
    w, b = u.lw; h = y - ty
    if bear:
        P = [(tx, ty, w+3.4), (tx*.6+x*.4 + (1 if rear else 0), ty+h*.4, w+1), (x-.8, y-4.2, b+.6), (x-.2, y-2.6, b-1)]
        sole = (-4.6,-3.4, -1,-5.6, 3.6,-4.8, 6.2,-2.2, 6,.4, 0,.8, -4.4,.4)
    elif rear:                                                  # у волка колено вперёд, скакательный сустав назад
        P = [(tx-.4, ty, w+3), (tx+1.6+.2*(x-tx), ty+h*.34, w+.6), (x-2.2, y-h*.36, b), (x-1, y-3, b-1)]
        sole = (-3,-2.4, -.6,-4, 2.4,-3.4, 4.8,-1.4, 4.4,.4, 0,.6, -2.8,.4)
    else:
        P = [(tx, ty, w+1), (tx*.55+x*.45-.4, ty+h*.42, w-1.4), (x-.8, y-h*.24, b-.2), (x-.6, y-2.8, b-.6)]
        sole = (-3,-2.4, -.6,-4, 2.4,-3.4, 4.8,-1.4, 4.4,.4, 0,.6, -2.8,.4)
    if up: P = [(tx, ty, w+2), (*up, w), (x*.7+up[0]*.3, y*.7+up[1]*.3-1.6, b+.4), (x+.6, y-2.6, b+.8)]
    im = a.img; was = im.copy()
    s = [(x+sole[k], y+sole[k+1]) for k in range(0, len(sole), 2)]
    g = mask(a, path(P, 7)) | a._poly(smooth(s))
    a.put(m, g, vol=3 if bear else 2, lift=sh)
    if far: return
    # Верх ноги врастает в туловище: контур там, где под ним уже есть тело, стирается у плеча и смягчается у локтя
    if up: return
    e = (was[..., 3] > 0) & (im[..., 3] > 0) & ~g & (im != was).any(-1)
    top = a.tr(tx, ty)[1]; low = a.tr(x, y)[1]; Y = YY + .5
    k = e & (Y < top + (low-top)*.16); im[k] = was[k]
    k = e & (Y >= top + (low-top)*.16) & (Y < top + (low-top)*.5); im[k, :3] = M[m][0]


def mantle(a,p,u,name,y):
    if name in ('sekach','medved_shatun','lyutyy_volk','belyy_vozhak'):
        for x in (13,17,21):
            a.l('ice' if name=='belyy_vozhak' else 'ruby' if 'volk' in name or 'medved' in name else 'snout',
                3,1.4,x,y-5,x+3,y+1)
    elif name=='lovchiy_volk':
        a.L('leath',3,13,y-5,23,y,30,y-5,vol=1)
        a.L('leath',3,23,y-8,23,y,26,y+9,vol=1)
        ring(a,23,y,2,2,'gold',3,1.5)
    elif name in ('buryy_velikan','staryy_los'):
        if name=='buryy_velikan': y -= 3
        a.S('green',11,y-6,17,y-13,28,y-16,25,y-9,19,y-4,18,y-7,13,y-3,vol=1)
        if name=='buryy_velikan':
            a.L('wood',2,18,y-11,18,y-18,vol=1)
            for i in range(3):
                w=5-i
                a.P('green',18-w,y-10-3*i,18,y-18-3*i,18+w,y-10-3*i,vol=2)
    elif name in ('medved_strazh','boevoy_los','boevoy_medved','boevoy_kaban','zhelezny_klyk','volkodav'):
        cloth = {'medved_strazh':'blue','boevoy_los':'emer','zhelezny_klyk':'iron_','volkodav':'coal'}.get(name,'leath')
        trim = 'gold' if cloth in ('blue','emer') else 'steel'
        with a.at(0,y):
            a.P(cloth,10,-6,16,-11,28,-14,34,-8,32,8,21,11,10,7,vol=3)
            a.l(trim,3,1.7,11,5,21,9,31,6)
            a.P('iron_',21,-9,28,-12,34,-7,33,3,29,9,23,6,20,0,vol=3)
            a.l(trim,3,1.5,21,0,24,6,29,8)
            if name=='medved_strazh':
                from beasts import pawprint
                pawprint(a,16,0,'gold',.75)
            else:
                for x in (14,19,24):
                    a.E(trim,x,-5,1.4,1.5,vol=1)
            if name in ('zhelezny_klyk','volkodav'):
                for x in (14,20,26):
                    a.P('steel',x-2,-9,x-3,-17,x+3,-11,vol=1)


def gaze(a,p,u,x,y,side=1,blind=False,look=None):
    # Надбровье, узкая радужка и холодная точка блика.
    with a.at(x,y,0,side,1):
        if p.hurt or p.fall>.5 or p.blink:
            a.l(K,0,1.5,-2,0,2,1)
            return
        a.flat(K,0,-4,-2,3,-.4,2,2,-1,2,-3,1)
        if look is None: a.l('swolf' if blind else u.eyes,3,1.8,-1,0,1,1); a.tone('white',4,-1,0)
        else: s=1 if side>0 else -1; a.l(u.eyes,3,1.8,.2*s-.4,.2,.2*s+1.2,.6); a.tone('white',4,look*s,0)      # зрачок смотрит туда же, куда морда
        a.l(u.mat,0,1.6,-4,-3,2,-1)
        a.l(u.mat,3,1.3,-4,-4,1,-2)


def muzzle(a,p,u,x,y,w,fur):
    """морда хищника: закрытая пасть одной линией, открытая показывает зев, язык и клыки"""
    j=p.jaw
    with a.at(x,y,0,w,1):
        if j>.15:
            a.S(fur,-6,1,5,1,5.4,5+j*8,1,8.4+j*8,-5,5+j*5,vol=2)
            a.flat(K,0,-5.4,0,5,0,4.4,3+j*7,0,5.4+j*7,-4.4,3+j*4)
            a.flat('ruby',2,-3,3+j*3.4,3,4+j*4.4,1.4,4+j*7,-3,3.6+j*5.4)
        else:
            a.S(fur,-5,2,5,2,4,6,-1,7,-5,5,vol=1)
        a.S(fur,-9,-3,-4,-5.4,2,-5.4,6.4,-3,7,1,3,3.4,-3,3.4,-8,2,vol=2)
        if j<=.15:
            a.l(K,0,1.1,-6,2.8,-1,4.2,5,2.6)
        for k in (-3.6,3.6):
            a.P('white',k-1.2,2.6,k+1.2,2.6,k+.2,5+2.4*j,vol=0,ink=False)
        a.E(K,3,-3.4,3.1,2.2,vol=0,ink=False)
        a.l('steel',3,1,1.8,-4.4,3.2,-4.4)
        p.muz=a.tr(6,2)


def canine(a,p,u,n):
    """волчья голова: ворот крупными прядями, гладкий лоб, светлые скулы, длинная морда"""
    m,d,b=u.mat,u.dark,u.pale
    k=u.mane
    ruff=[]
    for i in range(17):
        q=radians(-96-i*12.2); r=(13.4+k*.5) if i%2==0 else (18.4+k*1.35)
        ruff+=[-1.6+r*cos(q),1.4+r*sin(q)*1.04]
    a.P(m,*ruff,8,8,vol=3)
    a.P(b,-9,7,-9,13,-5,13,-2,19+k,2,14,6,14,8,7,vol=2,ink=False)
    if n in ('lovchiy_volk','vozhak','belyy_vozhak','volkodav'):
        band={'vozhak':'wine','belyy_vozhak':'navy','volkodav':'iron_'}.get(n,'leath')
        a.L(band,4,-14,5,-10,12,-3,15,7,13,vol=1)
        for x,y in ((-13,8),(-8,13),(-2,15),(4,14)):
            if n=='volkodav':
                a.P('steel',x-1.6,y-1,x-3,y+6,x+2,y,vol=1)
            else:
                a.gem('gold',x,y,1)
        if n=='vozhak':
            a.P('wine',-10,10,-27,6+p.sway,-23,10,-28,13,-12,14,vol=1)
            a.P('linen',-9,12,-17,12,-23,2,-17,5,vol=2)
        elif n=='belyy_vozhak':
            a.P('silver',-5,14,3,14,2,21,-1,24,-4,21,vol=2)
            a.gem('aqua',-1,18,2)
        elif n=='lovchiy_volk':
            ring(a,0,18,2.4,2.5,'dgold',3,1.6)
    a.P(m,3,-7,12,-21,14,-5,vol=2,lift=-1)
    a.P('snout',7,-9,11,-16,11.6,-7,vol=0,ink=False,lift=-1)
    a.S(m,-13,-1,-9,-9,-2,-12,6,-11.6,12,-7,14,0,12,6,4,10,-6,10,-12,6,vol=4)
    a.P(b,-13,3,-15.6,8,-10.6,7.4,-10,11.6,-5,9.4,-1,10.4,1,6,-5,5.4,vol=1,ink=False)      # светлая скула двумя прядями
    if u.earcut:
        a.P(m,-13,-3,-15,-17,-10.6,-13,-9,-18,-2,-9,vol=2)
    else:
        a.P(m,-13,-3,-14.6,-21,-2,-9,vol=2)
    a.P('snout',-11,-6,-12.4,-15,-5.4,-8.4,vol=0,ink=False,lift=-1)
    a.S(m,-1,-5,4,-8,9,-7,16,1,14,6,6,6,1,3,vol=2,ink=False)
    a.l(m,4,1.3,4,-5,9,-1)
    if n in ('materyy_volk','staryy_volk','lyutyy_volk'):
        a.l('snout',3,1.4,-5,-8,1,5)
    if n=='belyy_vozhak':
        a.gem('ice',3,-7,2)
    gaze(a,p,u,-2,-.6,1.1,n=='staryy_volk')
    gaze(a,p,u,10,-2.4,-.8)
    muzzle(a,p,u,11.4,6,.92,u.snoutm or b)
    if u.blood:                                               # пасть в крови
        a.l('ruby',2,1.5,8,10+3*p.jaw,8,12.4+3*p.jaw); a.l('ruby',3,1.5,12,11+5*p.jaw,12,14+5*p.jaw)


def tusks(a,p,u,n):
    m,d=u.mat,u.bristle
    steel=n=='zhelezny_klyk'
    a.P(m,-14,2,-13,-10,-5,-15,6,-14,13,-9,15,0,13,10,5,14,-5,13,-14,7,vol=4)
    a.P(d,-14,-7,-19,-16,-10,-13,-14,-20,-5,-15,-6,-22,-1,-16,3,-20,7,-13,11,-11,3,-6,vol=2)
    a.P(m,6,-10,15,-16,14,-9,11,-6,vol=1)
    a.P(m,-8,-7,-17,-11,-14,-3,-9,0,vol=2)
    a.flat('snout',1,-14,-8,-9,-6,-10,-2)
    if n=='boevoy_kaban':
        a.P('iron_',-11,-9,-4,-15,5,-14,11,-10,7,-8,5,-1,0,-6,vol=2)
        a.l('steel',3,1.6,-9,-10,-4,-12,6,-12)
        a.gem('ruby',3,-9,1.6)
    elif n=='sekach' or steel:
        a.l('snout',3,1.5,2,-9,-4,4)
    gaze(a,p,u,-2,-2)
    gaze(a,p,u,10,-4,-.78)
    a.P(m,2,-4,7,-5,15,4,13,9,3,9,-3,5,vol=2,ink=False)
    a.E(d,6,9+3*p.jaw,7,4,vol=1)
    for side in (1,-1):
        with a.at(7+5*side,9-side*1.6,0,side*(.8 if side==1 else 1),1):
            t=11 if steel else u.tusk
            q=path([(0,2,4.6),(5,2,4.4),(7.8,-1.6,3.8),(8.2,-t*.6-1,2.8),(7,-t-1,1.2)],6); tube(a,'steel' if steel else 'antler',q,vol=1)      # один клык одной дугой
    a.S('snout',3,4,8,2,14,2,16,6,14,10,7,11,3,9,vol=2)
    for x in (7,13):
        a.l(K,0,2,x,6,x+.4,8)
    if steel or n=='sekach':
        pts=(8.2,8.6,7.8,11.6,10.4,13.8,13,11.4,12.6,8.2)          # кольцо продето в ноздри: видна только нижняя дуга
        a.l(K,0,3.4,*pts); a.l('iron_' if steel else 'dgold',3 if steel else 2,1.5,*pts); a.tone('steel' if steel else 'dgold',4,8,12)
    p.muz=a.tr(16,6)


def ursine(a,p,u,n):
    m,b=u.mat,u.pale
    # Скруглённые уши и широкая переносица вместо волчьих скул.
    for x,y in ((-11,-10),(10,-13)):
        a.E(m,x,y,5.4,5.4,vol=2)
        a.E(u.dark,x,y,2.7,2.6,vol=1,ink=False)
    a.S(m,-15,-1,-10,-10,-3,-14,7,-13,13,-8,15,2,11,11,2,15,-9,12,-14,7,vol=4)
    if n=='medved_strazh':
        a.P('steel',-15,-6,-10,-14,0,-18,11,-14,14,-8,7,-8,6,-3,1,-6,-7,-6,-9,7,-15,4,vol=3)
        a.l('gold',3,1.8,-10,5,-8,-7,1,-8,5,-6,9,-10,13,-9)
        a.L('gold',3,-4,-16,-6,-22,vol=1)
        a.P('navy',-5,-21,-14,-24+p.sway,-21,-17,-17,-18,-17,-14,-10,-19,-5,-18,vol=2)
        a.gem('blue',2,-12,2.5)
    elif n=='boevoy_medved':
        a.P('iron_',-11,-9,-5,-15,6,-15,12,-10,6,-7,3,-4,-2,-7,vol=2)
        a.gem('silver',3,-10)
    if n in ('buryy_velikan','medved_shatun'):
        a.l('snout',3,1.4,-7,-8,-2,7)
        a.l('snout',2,1.4,-4,-9,1,6)
    beareye(a,p,u,-1.6,-1.6)
    beareye(a,p,u,10.2,-4.8,-.86)
    with a.at(0,1.7): bearsnout(a,p,u,b)


def beareye(a,p,u,x,y,side=1):
    """маленький круглый глаз под тяжёлой бровью: тёмное веко, цветная радужка, один блик"""
    with a.at(x,y,0,side,1):
        if p.hurt or p.fall>.5 or p.blink:
            a.l(K,0,1.5,-2.2,.2,0,1,2.2,.4)
            return
        a.E(K,0,.2,2.9,2.5,vol=0,ink=False)
        a.E(u.eyes,.3,.5,1.7,1.6,vol=0,ink=False)
        a.tone('white',4,-.4 if side>0 else .8,-.2)
        a.l(u.dark,0,1.7,-3.4,-2.6,0,-2.4,3,-.9)


def bearsnout(a,p,u,b):
    """морда медведя одной фигурой: широкая, круглая, нос на конце, под ним складка и рот. Второго контура внутри нет"""
    j=p.jaw
    if j>.15:
        a.S(b,0,8,12,8,13.4,10+j*7,9,14+j*8,3,12.4+j*6,vol=2)
        a.flat(K,0,1.4,8,12.4,8,12,10+j*6,8.4,12.4+j*7,3.6,11+j*5)
        a.flat('ruby',2,4,11+j*3.4,10.6,11.4+j*4,9,12+j*6.4,5,11.6+j*5)
        for k in (4,11): a.P('white',k-1.2,11.4+j*4.6,k+1.2,11.4+j*4.6,k,8.8+j*4,vol=0,ink=False)
    a.S(b,-3.4,7,-1.4,2,4,-1.2,10,-1.8,14.4,.6,16,5,14,9.4,8,11.4 if j<=.15 else 10,1,10.6 if j<=.15 else 9.4,vol=3)
    if j>.15:
        for k in (3.6,12): a.P('white',k-1.4,8.8,k+1.4,8.8,k+.2,12+1.6*j,vol=0,ink=False)
    else:
        a.l(b,0,1.3,11.6,2.6,11.4,6.6)
        a.l(b,0,1.4,3.4,7.6,7.4,8.8,11.4,6.8,14.4,7.4)
    a.S(K,8.2,-1.6,14,-1.6,14.6,1,11.6,3.4,8.6,1.4,vol=0,ink=False)
    a.l('steel',3,1,9.6,-.6,11.4,-.7)
    p.muz=a.tr(15,9)


def moose(a,p,u,n):
    m,b=u.mat,u.pale
    old=n=='staryy_los'
    battle=n=='boevoy_los'
    # Рога порознь, дальняя лопата выше и немного уже ближней.
    for side in (1,-1):
        with a.at(side*4,-5-side*1.3,-4*side,side*u.horns*(.83 if side==1 else 1),u.horns):
            a.P('antler',-1,2,3,-5,5,-15,8,-7,11,-9,12,-19,15,-11,
                18,-12,20,-21,22,-12,27,-16,24,-7,18,-4,10,-3,4,2,vol=2)
            a.l('antler',4,1.6,1,0,7,-5,16,-7,21,-10)
            if battle:
                for x,y in ((5,-14),(12,-18),(20,-20)):
                    a.P('steel',x-1,y+6,x,y-3,x+4,y+6,vol=1)
                    a.l('gold',3,1.3,x,y+6,x+3,y+6)
            if old:
                for x in (10,16,22):
                    a.P('green',x-2,-7,x+2,-8,x+p.sway,-1+x%5,vol=1)
                if side<0:
                    a.E('wood',14,-11,6,2,vol=1)
                    a.E('wine',14,-15,3.8,3,vol=2)
                    a.tone('white',4,12,-16)
                    a.P('gold',11,-16,8,-14,11,-14,vol=0)
    a.P(m,-6,-4,-17,-6,-13,0,-7,2,vol=2)
    a.P(m,7,-6,15,-10,13,-4,8,-1,vol=2)
    a.P(b,-10,1,-11,10,-8,9,-8,17,-4,15,-2,22,3,13,5,6,vol=2)
    a.S(m,-8,-3,-5,-9,5,-10,10,-6,11,1,15,8,13,14,5,15,1,9,-6,5,vol=3)
    if battle:
        a.P('iron_',-8,-5,-5,-10,5,-11,10,-7,6,-5,5,3,0,-4,vol=2)
        a.gem('ruby',2,-7,1.8)
    gaze(a,p,u,-2,0,look=1)
    gaze(a,p,u,8,-2,-.68,look=1)
    a.S(b,2,8,7,5,14,6,16,12,12,15,6,15,vol=2)
    a.l(m,3,2,3,1,8,7)
    a.l(K,0,1.6,7,13,14,12)
    a.l(K,0,1.7,8,9,9,10)
    a.l(K,0,1.7,14,8,14,9)
    p.muz=a.tr(15,10)
    p.head=a.tr(6,-9)

