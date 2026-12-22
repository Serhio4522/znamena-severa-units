"""Choreography for the 29 travelling players. All coordinates in native pixels."""
import copy
from math import sin, cos, pi, tau
import anim as A
from anim import over, move, fade, tint, fx, ellipse, capsule, impact, MAT, pxkit

# gait, stride, knee, shoulder swing, head lead, expression, exit, stage direction
CAST = {
 'ulichny_shut': ('skip',4,6,5,-2,'wink','bounce','Отбивает мяч коленом и подмигивает'),
 'nasmeshnik': ('wheel',0,0,0,0,'tongue','tumble','Дразнит из стойки на одной руке'),
 'skomorokh': ('ride',3,4,6,4,'laugh','wheel','Ловит равновесие на моноцикле'),
 'provokator': ('march',6,8,2,-2,'angry','back','Вызывает на дуэль взмахом шпаги'),
 'korolevsky_shut': ('march',4,5,2,-1,'smirk','bow','Отвешивает придворный поклон'),
 'zadira': ('skip',6,5,4,2,'angry','pie','Задирает подбородок и грозит кулаком'),
 'zuboskal': ('strut',5,4,3,3,'laugh','pie','Хохочет и едва удерживает торт'),
 'peresmeshnik': ('strut',5,7,3,-2,'tongue','bow','Корчит рожицу за маской'),
 'chrevoveshchatel': ('tip',4,4,1,1,'wink','bow','Кукла перебивает хозяина'),
 'kukolnik': ('march',4,6,3,-2,'smirk','strings','Марионетки кланяются по очереди'),
 'fokusnik': ('strut',5,5,4,2,'wink','magic','Кролик выглядывает из шляпы'),
 'illyuzionist': ('glide',3,2,2,-1,'smirk','mirror','Показывает зрителю отражение'),
 'fantom': ('phase',3,4,3,0,'blink','ghost','Двойники расходятся веером'),
 'master_mirazhey': ('float',0,0,4,0,'blink','magic','Взмывает над золотой плитой'),
 'naperstochnik': ('tip',3,5,3,3,'wink','bow','Прячет шарик под стаканом'),
 'zhonglyor': ('skip',5,6,3,1,'laugh','clubs','Ускоряет каскад булав'),
 'zhonglyor_klinkov': ('strut',6,5,3,1,'smirk','blade','Салютует веером ножей'),
 'shtorm_klinkov': ('glide',6,3,3,2,'angry','blade','Стягивает вихрь клинков'),
 'ogneglotatel': ('stomp',6,5,4,2,'oh','smoke','Икает дымом и искрами'),
 'feyerverker': ('skip',5,8,2,-2,'oh','burst','Вздрагивает от собственной петарды'),
 'karmannik': ('tip',6,7,4,4,'wink','coins','Оглядывается и прячет монету'),
 'plut': ('tip',5,6,3,3,'smirk','magic','Любуется украденной руной'),
 'shuler': ('strut',5,4,3,-2,'wink','cards','Прячет козырь за спиной'),
 'korol_shulerov': ('glide',4,3,2,0,'laugh','cards','Пускает карты дугой над головой'),
 'akrobat': ('spring',0,0,0,0,'laugh','tumble','Замирает в шпагате и кланяется'),
 'kanatokhodets': ('wire',2,5,1,3,'oh','tumble','Чуть не срывается с каната'),
 'medvezhatnik': ('stomp',4,4,2,4,'laugh','coins','Звенит связкой ключей'),
 'master_vor': ('stomp',5,4,2,3,'smirk','coins','Проверяет тяжесть добычи'),
 'korol_vorov': ('march',5,7,2,-2,'laugh','coins','Поднимает фонарь и отдаёт приказ')
}

def clamp(v):
    return min(1,max(0,v))

def face(s, mood):
    eyes = next((p for m,p,_ in s.dotq if m=='eye' and len(p)>=4 and 16<=p[0][1]<=28),None)
    if not eyes or not mood: return
    x = round((min(a for a,b in eyes)+max(a for a,b in eyes))/2)
    y = min(b for a,b in eyes)
    if not 26 <= x <= 38: return
    s.dotq = [(m,p,sh) for m,p,sh in s.dotq if not (p and (
        (m in ('eye','shine') and abs(p[0][1]-y)<2) or
        (mood!='blink' and m in ('mouth','tongue') and y+4<=p[0][1]<=y+8)))]
    for sign in (-1,1):
        cx=x+sign*3
        if mood in ('blink','laugh','ouch','out') or (mood=='wink' and sign==1):
            h = -1 if mood=='laugh' else 1
            s.dots('eye',[(cx-1,y+1),(cx,y+1-h),(cx+1,y+1)])
            if mood=='out': s.dots('eye',[(cx-1,y-1),(cx+1,y-1)])
        else:
            s.dots('eye',[(cx,y),(cx,y+1)])
            if mood in ('angry','smirk'): s.dots('eye',[(cx+sign,y-2),(cx,y-1),(cx-sign,y)])
            if mood=='oh': s.dots('shine',[(cx-1,y),(cx-1,y+1)])
    if mood!='blink':
        pxkit.mouth(s,x,y+5,dict(wink='smirk',laugh='big',angry='oh',ouch='oh',out='oh').get(mood,mood))

def pose(u,lean=0,dip=0,left=0,right=0,steps=((0,0),(0,0)),mood='',swing=0,beat=0):
    """Pose the original vector layers before shading. Feet pivot below the hip.
    Knee bend and hand reach are independent of the shoulder line."""
    uid=u.uid
    src=u.s
    s=copy.copy(src)
    s.__dict__.pop('_base_owner',None)
    s.dotq=list(src.dotq)
    face(s,mood)
    s.layers=[]; s.tags=[]
    if not hasattr(src,'_base_owner'): src._base_owner=A.owner_map(src,lambda _: (0,0))
    owners=src._base_owner
    ignore={'zhonglyor':range(11,14),'korol_shulerov':range(11,18),'shtorm_klinkov':range(30),
            'naperstochnik':range(12,15),'ulichny_shut':(12,)}.get(uid,())
    def joint(i,x,y):
        tag=src.tags[i] if i>=0 else 'body'
        if uid=='kukolnik' and 0<=i<18:
            return x,y+round(min(0,left if i<9 else right))
        if uid=='chrevoveshchatel' and 8<=i<=12: return x+round(beat),y+round(dip-abs(beat))
        if uid=='naperstochnik' and i==11: return x,y
        if uid=='skomorokh' and 0<=i<3: return x,y
        if tag.startswith('leg'):
            dx,dy=steps[tag=='leg_r']
            t=clamp((y-(38 if uid=='skomorokh' else 44))/(10 if uid=='skomorokh' else 14))
            return x+round(dx*t+max(0,-dy)*t*(1-t)*1.6), y+round(dip*(1-t)+dy*t)
        if tag.startswith('arm'):
            d=1 if tag=='arm_r' else -1
            weight=clamp((d*(x-32)-8)/9 + max(0,y-37)/15)
            return x+round(lean*.36+d*swing*weight), y+round(dip+(right if d>0 else left)*weight)
        weight=clamp((47-y)/26)
        return x+round(lean*weight), y+round(dip*clamp((58-y)/13))
    # Rasterize each stroke. Bridge split scanlines where a bent limb stretches.
    for i,((mat,points,flat),tag) in enumerate(zip(src.layers,src.tags)):
        if i in ignore: continue
        new=set()
        for x,y in points:
            a,b=joint(i,x,y)
            new.add((a,b))
            if tag!='body' or lean:
                if (x,y-1) in points:
                    c,d=joint(i,x,y-1)
                    if b-d>1: new.add((a,b-1))
                if (x-1,y) in points:
                    c,d=joint(i,x-1,y)
                    if a-c>1: new.add((a-1,b))
                    if abs(d-b)>1:new.add((a,(b+d)//2))
        s.layers.append((mat,new,flat)); s.tags.append(tag)
    def remap(P):
        return [joint(owners.get((x,y),-1),x,y) for x,y in P if owners.get((x,y),-1) not in ignore]
    s.dotq=[(m,remap(p),sh) for m,p,sh in s.dotq]
    s.post=[(m,remap(p)) for m,p in src.post]
    if uid=='kukolnik':
        s.post=[]
        for x,h in ((9,left),(56,right)):
            for d in (-1,1):
                s.thin('string',[(x+round(d*(4-2*j/20)),round(26+min(0,h)+j)) for j in range(20)])
    return A.render(s,{})

def dust(x,k):
    return fx(lambda s:[s.add('tan',ellipse(x+d*(3+3*k),59-k,2-k*.55,1),flat=True) for d in (-1,1)])

def arc(t,throw=0):
    """Three alternating parabolas, catches just outside the throwing hand."""
    t=(t+throw/3)%1
    d=1 if t<.5 else -1
    z=(2*t)%1
    return round(32+d*(z*36-18)),round(22-60*z*(1-z)),d*z*tau

def balance(u,v,t,act):
    q=sin(t*tau)
    stride=act=='walk'
    if u.uid=='nasmeshnik':
        if stride: return v.place(dict(v.WHEEL,phi=v.contact('B')+360*t),hub=(32,30)).build()
        a=(10 if act=='emotion' else 5)*q
        return v.place(dict(v.IDLE,phi=180+a,la=139-2*a,lb=222+a,ab=-104-3*a,head=-52+a),fix=('aA',30)).build()
    if u.uid=='kanatokhodets':
        amp=26 if act=='emotion' else 13 if stride else 6
        lean=round(4*q)
        b=v.body_only()
        face(b,'oh' if abs(q)>.8 else '')
        if stride:
            # One foot reaches along the wire as the trailing foot comes up.
            z=(1-cos(t*tau))*.5
            b.layers=b.layers[:2]+b.layers[4:]
            b.tags=b.tags[:2]+b.tags[4:]
            b._tag='leg_r'
            x,y=48-17*z,45+13*z
            pxkit.leg(b,'white',[(36,46),(44-z*4,48+z*4),(x,y)],(3.4,3))
            pxkit.shoe(b,'red',x,y+3,1,False)
        la,pole,ra,_=v.pole_arms(lean,(36,39+round(2*q)),q*amp,26)
        return over(u.ground,A.render(b,{'body':(lean,0),'leg_l':(-round(4*q),0)}),la,pole,ra)
    if act=='idle':
        return over(v.shadow(10),v.draw(7+round(2*abs(q)),'crouch' if abs(q)>.5 else 'down','wide' if q>0 else 'side','grin').build())
    h=sin(pi*t)**2
    dy=round(9-12*h)
    legs='crouch' if h<.14 else 'down' if h<.37 else 'open' if h<.66 else 'split'
    return over(v.shadow(10-4*h),v.draw(dy,legs,'up' if q>.2 else 'wide' if h>.6 else 'side','big' if h>.3 else 'grin').build(),dust(31,0) if t==0 else None)

def costume(u,v,im,t,dip,act):
    uid=u.uid
    q=sin(t*tau)
    extra=[]
    def d(s):
        if uid=='ulichny_shut':
            pxkit.ball(s,'blue',48+round(q*2),max(4,12+round(dip-7*abs(q))),3.4)
        if uid=='skomorokh':
            for j in range(3):
                a=t*tau+j*tau/3
                s.thin('grey',[(round(32+r*cos(a)),round(54+r*sin(a))) for r in range(1,6)])
        if uid=='zhonglyor':
            for i in range(3): A.spin_club(s,*arc(t,i),9)
        if uid=='korol_shulerov':
            for i in range(7):
                x,y=v.arc_pt((i+t*2)/7%1)
                A.spin_card(s,x,y,t*tau+i,'red' if i%2 else 'black',5,7)
        if uid=='naperstochnik':
            hold=round(7*max(0,q))
            if hold>2: pxkit.ball(s,'glow',32,45,1.3)
            for x,h in ((21,0),(32,hold),(43,0)): A.GB.cups(s,[x],47-h)
        if uid=='chrevoveshchatel' and q>0:
            s.add('mouth',ellipse(32+round(2*q),42+dip-round(abs(2*q)),2,1.6),True)
        if uid in ('plut','illyuzionist','master_vor','zhonglyor_klinkov','korol_vorov','medvezhatnik','shuler'):
            x,y={'plut':(53,21),'illyuzionist':(53,26),'master_vor':(53,33),'zhonglyor_klinkov':(9,12),'korol_vorov':(12,48),'medvezhatnik':(12,30),'shuler':(54,24)}[uid]
            if q>.18: A.GB.sparkle(s,x+round(4*cos(t*tau)),y+dip,'glow')
        if uid=='feyerverker' and act!='emotion':
            for i in range(3):
                a=(t*2+i/3)%1
                s.thin('glow',[(round(46-9*a),round(10-6*a+2*sin(12*a)))])
    if uid=='shtorm_klinkov':
        phase=t*tau*.3
        im=over(v.orbit(32,33,24+q*2,22,phase,'back'),im,v.orbit(32,33,24+q*2,22,phase,'front'))
    if uid=='ogneglotatel':
        extra.append(v.flame_fx(9+round(q*4),4,0,dip))
    if u.ghost:
        offsets,col,alpha,shift=u.ghost
        im=over(A.ghosts(im,[round(x*(1+q*.25)) for x in offsets],col,alpha),move(im,shift,0))
    return over(u.ground,im,fx(d),*extra)

def acting(u,v,act,t):
    uid=u.uid
    gait,stride,knee,arms,lead,mood,exit,_=CAST[uid]
    a=t*tau; q=sin(a); c=cos(a); h=(1-c)*.5
    emph=act=='emotion'
    blink='blink' if .69<t<.77 else ''
    if gait in ('wheel','spring','wire'):
        im=balance(u,v,t,act)
    elif gait=='phase' and act=='walk':
        im=v.walk(u)[int(t*6)]
    else:
        steps=((0,0),(0,0)); swing=0
        if act=='walk':
            dip=round(2-2*abs(q))
            lean=round(lead+1.5*c)
            if gait=='tip': dip=3+round(c*c*2)
            if gait=='stomp': dip=round(4*abs(c)**5)
            if gait=='glide': dip=round(q*q)
            if gait=='skip': dip=round(2*c*c-2*q*q)
            steps=tuple((round(d*stride*c),-round(knee*max(0,q*d))) for d in (-1,1))
            left,right=round(arms*c),-round(arms*c)
            swing=round(2*q)
            if gait=='ride':
                steps=((-round(3*q),round(3+3*c)),(round(3*q),-round(3+3*c)))
                dip=1; lean=round(4*c)
            if uid=='ulichny_shut': steps=((round(-4*c),0),(round(2*c),round(-4*q)))
        else:
            lean=round((lead or 2)*q)
            dip=round((1-c)*.8)
            left,right=round(arms*q*.7),round(-arms*q*.7)
            if emph:
                blink=mood if .12<t<.86 else ''
                lean=round((lead or 2)*h*1.6)
                dip=round((4 if mood=='laugh' else 2)*h*abs(cos(2*a)))
                left,right=round(-arms*h),round(-6*h)
                if uid in ('peresmeshnik','korolevsky_shut'):
                    lean,dip=round(5*h),round(6*h)
                if uid in ('master_vor','medvezhatnik','korol_vorov'): left,right=round(-6*h),round(2*h)
                if uid=='zadira': left=round(-8*h)
        if uid=='kukolnik': left,right=min(0,round(8*q)),min(0,-round(8*q))
        if uid=='korolevsky_shut': left=0
        if uid=='fokusnik':
            actor=copy.copy(u);actor.s=v._rabbit_sprite(u,round(5*h-2),h>.07)
            u=actor;left=0
        if gait=='float': dip=round(3*h); lean=round(q*2)
        if uid=='ulichny_shut': right=0
        if uid=='ogneglotatel': lean=0
        im=pose(u,lean,dip,left,right,steps,blink,swing,2*q)
        im=costume(u,v,im,t,dip,act)
        if uid=='medvezhatnik': im=v.with_chest([im])[0]
        if gait=='stomp' and act=='walk' and abs(c)>.95: im=over(im,dust(22 if c>0 else 42,0))
    if emph and .16<t<.84:
        if uid=='feyerverker': im=over(im,fx(lambda s:A.GB.burst(s,12,11,round(10*h),('red','white','glow'))))
        elif uid=='ogneglotatel': im=over(im,v.wisp((51,round(32-18*t)),(56,round(36-20*t))))
        elif mood in ('laugh','tongue','angry','oh'):
            x,y=(12,15) if uid!='nasmeshnik' else (49,44)
            im=over(im,fx(lambda s:[s.add('glow' if mood!='angry' else 'red',capsule(x,y+j*4,x-3-round(4*h),y+j*7,1)) for j in (-1,0,1)]))
        elif mood=='wink': im=over(im,impact(46,19-round(h*4)))
    return im

def hit(u,v):
    out=[]
    for i,k in enumerate((.3,1,.95,.6,.35,.15,0)):
        im=pose(u,-round(5*k),round(4*k),round(-4*k),round(4*k),mood='ouch' if k>.2 else '')
        if u.uid=='nasmeshnik': im=balance(u,v,k*.25,'idle')
        im=costume(u,v,im,i/8,round(k*4),'hurt')
        if u.uid=='medvezhatnik': im=v.with_chest([im])[0]
        if i<3: im=tint(im,(255,192,147),(.27,.44,.17)[i])
        out.append(over(im,impact(48+i*3,32-i*3,i==1) if i<3 else None))
    return out

def roll(im,angle,y=62,x=32):
    # Rotate the articulated pose on a padded plane before making ground contact.
    box=im.crop(im.getbbox()).rotate(angle,resample=A.Image.NEAREST,expand=True)
    box=box.crop(box.getbbox())
    w,h=box.size
    out=A.blank()
    out.alpha_composite(box,(min(max(0,x-w//2),64-w) if w<=64 else (64-w)//2,y-h))
    return out

def fall(u,v):
    uid=u.uid
    exit=CAST[uid][6]
    out=[]
    for k in range(14):
        t=clamp((k-2)/7)
        im=pose(u,-round(3*sin(pi*t)+3*t),round(4*sin(pi*t)),round(6*t),round(5*t),
                ((round(5*t),-round(6*t)),(-round(2*t),-round(2*t))),mood='out' if k>=4 else 'oh',
                swing=-round(4*t))
        if t and exit not in ('ghost','magic','mirror'):
            # Relax the limbs toward the ground after impact, preserving the head.
            im=roll(im,0)
            x0,y0,x1,y1=im.getbbox()
            w,h=x1-x0,y1-y0
            folded=A.blank()
            for y in range(y0,y1):
                line=im.crop((x0,y,x1,y+1))
                ratio=clamp((y-y0)/h)
                target=round(w*(1-t*(.09+.48*clamp((ratio-.34)*4))))
                offset=round(1.5*t*sin(ratio*tau))
                folded.alpha_composite(line.resize((target,1),A.Image.NEAREST),(32-target//2+offset,y))
            im=folded
        parts=[]
        if exit in ('ghost','magic','mirror'):
            if exit=='mirror':
                parts.extend([A.shards(46,27,t),A.shards(21,27,t)] if 3<=k<12 else [])
            if exit=='ghost': im=over(A.ghosts(im,[-k,k],(146,198,255),.4),im)
            # Rim of vanishing light descends through the costume.
            cut=round(t*62)
            if cut: im.paste((0,0,0,0),(0,0,64,cut))
            if 1<k<11:
                parts.append(fx(lambda s:[A.GB.sparkle(s,round(32+19*sin(k+i*4)),max(4,cut-3*i),'lav') for i in range(4)]))
            if k>=9:
                im=fx(lambda s:s.add('purple' if exit!='ghost' else 'suit',ellipse(32,59,12,2)))
                if uid=='fokusnik': parts.append(fx(lambda s:(s.add('black',ellipse(32,56,8,2)|A.poly([(27,56),(26,48),(38,48),(37,56)])),s.add('red',ellipse(32,54,5,1)))))
        else:
            direction=-1 if exit in ('bow','pie','strings') else 1
            if exit=='tumble':
                angle=270*t
                y=62-round(6*sin(pi*t))
            elif exit=='bow':
                angle=-90*clamp((k-5)/4)**1.6
                y=62
                im=A.squash(im,1-.28*min(1,k/5)*(1-clamp((k-5)/4)))
            else:
                angle=direction*(90*t*t-9*sin(pi*t))
                y=62-round((6 if exit in ('bounce','wheel') else 2)*sin(pi*t))
            if k>=9:
                angle=round(angle/90)*90
                y=(62,59 if exit in ('bounce','tumble') else 61,61,62,62)[k-9]
            im=roll(im,angle,y)
            if k in (9,10,11): parts.extend(dust(x,k-9) for x in (13,48))
            if k>=10: im=tint(im,(45,39,61),.065*(k-9))
        if k>=3:
            def scatter(s):
                for i in range(5):
                    b=clamp((k-3-i%3)/7)
                    x=round(32+(i-2)*12*b+3*sin(i*4.3)*b)
                    y=round(30+(26+2*sin(8*i))*b-(10+i*2)*4*b*(1-b))
                    if exit=='coins': A.PB.coin(s,x,y,2)
                    if exit=='cards': A.spin_card(s,x,y,b*4+i,'red' if i%2 else 'black')
                    if exit=='clubs' and i%2==0:A.spin_club(s,x,y,pi*b*2,8)
                    if exit=='blade' and i%2==0:A.spin_knife(s,x,y,pi*b*3,8)
                    if exit=='bounce' and i in (0,4):pxkit.ball(s,'blue' if i==0 else 'red',x,y,3)
                    if exit=='pie':s.add('white',ellipse(x,y,2,1.3))
                    if exit=='smoke' and k<12:A.GB.smoke(s,x,round(38-29*b),1+i%3)
                if exit=='burst' and k<11:A.GB.burst(s,27,17,3+(k-3)*1.6,('red','white','glow'))
            parts.append(fx(scatter))
        out.append(over(u.ground,im,*parts))
    return out

def spells(u,v,original):
    uid=u.uid
    if uid in ('akrobat','kanatokhodets','ulichny_shut','nasmeshnik','kukolnik','chrevoveshchatel','naperstochnik','skomorokh','provokator','korol_vorov'):
        seq=[]
        for i in range(16):
            t=i/15
            a=sin(pi*t)
            if uid=='kanatokhodets':
                im=over(u.ground,roll(v.body_only().build(),-360*t,62-round(7*a)))
                if 6<=i<=10: im=over(im,A.slash(33,32,28,-1.7+i*.15,1+i*.15))
            elif uid=='ulichny_shut':
                im=pose(u,round(3*sin(t*tau)),round(2*a),-round(5*a),0)
                def toss(s):
                    for j in (0,1,2):
                        x,y,_=arc(t,j)
                        pxkit.ball(s,('red','blue','yel')[j],x,y,2.6)
                im=over(im,fx(toss))
            else:
                im=acting(u,v,'walk' if uid in ('nasmeshnik','akrobat') else 'emotion',t)
                if uid in ('kukolnik','chrevoveshchatel','provokator') and 4<=i<=12:
                    im=over(im,A.bubble(52,12,'!' if i>=7 else '.','red' if uid=='provokator' else 'purple'))
                if uid=='korol_vorov':
                    im=over(im,fx(lambda s:[A.PB.coin(s,8+j*10,round((t*64+13*j)%56)+3,2) for j in range(6)]))
                if uid=='skomorokh': im=over(A.ghosts(im,[-6,6],(167,208,255),.3*a),move(im,-round(4*a),0))
            seq.append(im)
        return seq
    return original

def compose(u,v,original):
    idle=[acting(u,v,'idle',i/16) for i in range(16)]
    walk=[acting(u,v,'walk',i/12) for i in range(12)]
    emote=[acting(u,v,'emotion',i/12) for i in range(12)]
    attack=original['attack']
    if u.uid=='nasmeshnik':
        attack=[balance(u,v,i/6,'walk') for i in range(6)]
    return dict(idle=idle,walk=walk,attack=attack,skill=spells(u,v,original['skill']),hurt=hit(u,v),death=fall(u,v),emotion=emote)
