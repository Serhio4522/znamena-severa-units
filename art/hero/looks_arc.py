"""Лучник: точный выстрел, лес и звери, зачарованные стрелы"""
from gearkit import *
from gearkit import _at
from heroes import Luchnik, fface, locks
from archers import owl
import bows, engine

# ---- головы
def ahood(m='emer', trim='lime', hair='ginger', mask=None, glow=None, tail=True, dark=False, braid=False, free=True):
    """капюшон, лицо видно; mask — платок до глаз; dark — только глаза в тени; free — видны длинные волосы"""
    def f(a, p, u):
        s = p.sway; a.S(m, 13.6, 35, 13, 20, 18, 9.4, 29, 4, 40, 7, 46.6, 17, 47, 31, 41, 38, 23, 38.6, vol=4)
        if tail: a.S(m, 17, 13, 9, 13 + s * .5, 4, 20 + s, 10, 21 + s * .4, 14.6, 23, vol=2)
        a.S(K, 19, 27, 21.6, 18.4, 31, 14.6, 41.6, 17.4, 45, 26, 42, 33.6, 31, 36.4, 22, 34.4, vol=0, ink=False)
        if dark:
            if not (p.blink or p.hurt): [a.l(glow or 'glow', 3, 2.4, x, 25, x + 3, 25) or a.tone('white', 4, x + 1, 24.6) for x in (26, 36)]
        else:
            with a.at(1, 1): fface(a, p, hair, glow)
            a.S(hair, 21, 22, 23, 17, 32, 15.4, 42, 17.6, 44, 22, 38, 19.6, 33, 22.4, 28, 19.6, vol=2)
        a.l(trim, 3, 1.8, 17.4, 30, 18.4, 20, 24, 14.4, 32, 12.6, 41, 15, 45, 21); q = mask or m; y = 28 if mask else 33
        a.S(q, 21, y, 31, y + 2, 43, y - .4, 41, 38.6, 31, 41, 22, 39, vol=2); locks(a, p, hair, tie=trim, braid=braid) if free else None
    return f
def ahat(m='brown', band='leath', hair='ginger', fold=True, braid=False, glow=None):
    """охотничья шляпа с загнутым полем"""
    def f(a, p, u):
        a.S(hair, 18, 33, 18, 16, 42, 16, 44.6, 33, 40, 36, 22, 36, vol=2); fface(a, p, hair, glow); locks(a, p, hair, 28, 26, tie=band, braid=braid)
        a.S(m, 19, 14, 21, 3, 30, 1, 36, 4, 41, 2, 43.6, 14, vol=4); a.S(m, 8, 16 - 4 * fold, 18, 11.6, 31, 10.4, 43, 11.4, 55, 15, 45, 20, 31, 17.8, 17, 20.6, vol=3); a.L(band, 2.8, 20, 11.6, 31, 9.8, 43, 11.6, vol=1)
    return f
def ahair(m='white', glow=None, elf=True, band=None, gem=None, long=True, braid=False, lips=False):
    """без капюшона: длинные волосы и острые уши"""
    def f(a, p, u):
        s = p.sway; b = 43; a.S(m, 15 - s, b, 16, 22, 19, 9, 31, 4, 43, 9, 46.6, 21, 47 - s, b, 41, 36, 22, 36, vol=4)
        if elf: a.P('fair', 21, 24, 11, 18, 19, 29, vol=1); a.P('fair', 43, 23, 51, 17.6, 45, 28, vol=1)
        fface(a, p, m, glow, lips=lips); locks(a, p, m, 27, 28, tie=band or 'gold', braid=braid); a.S(m, 18, 25, 18.6, 13, 26, 6.6, 36, 6, 43.6, 12, 45, 25, 41, 17.4, 35, 15, 30, 19.6, 24, 17, vol=3)
        if band: a.L(band, 2.4, 17.6, 16, 24, 12.6, 32, 11.6, 40, 12.4, 45, 15.6, vol=1)
        if gem: a.gem(gem, 32, 11.6, 2.2)
    return f
def apelt(m='grey', eye='amber', hair='hair', kind='wolf', glow=None):
    """шкура зверя на голове: морда над лицом, уши"""
    def f(a, p, u):
        ahood(m, m, hair, None, glow, False)(a, p, u)
        for k in (-1, 1):
            if kind == 'fox': a.P(m, 31 + k * 6, 8, 31 + k * 13, -8, 31 + k * 17, 11, vol=2); a.P(K, 31 + k * 10, 5, 31 + k * 13, -3, 31 + k * 14.6, 7, vol=0, ink=False)
            else: a.P(m, 31 + k * 5, 7, 31 + k * 11, -5, 31 + k * 15, 9, vol=2)
        a.S(m, 23, 13, 26, 4, 33, 2, 40, 5, 43, 13, 39, 18, 33, 20.6, 27, 18, vol=3); a.S('white' if kind == 'fox' else 'fur', 28, 16, 33, 14, 38, 16, 36, 20, 33, 21, 30, 20, vol=1, ink=False); a.E(K, 33, 19.6, 2, 1.5, vol=0, ink=False)
        for x in (28, 37.6): a.tone(eye, 3, x, 11, x + 1, 11); a.tone(eye, 4, x, 10.4)
        [a.P('white', x, 20, x + 2.4, 20, x + 1.2, 23.4, vol=0) for x in (28.6, 35)]
    return f
def acrown(m='gold', gem='ruby', sp=THREE, dy=-3): return lambda a, p, u: _at(a, p, u, 0, dy, circlet(m, gem, sp))
def antlers(m='wood', L=1.):
    """рога растут из самой макушки и ненамного выше головы: корень толстый, на каждом три коротких отростка"""
    def f(a, p, u):
        for k in (-1, 1):
            X = lambda x: 31 + k * (x if x < 9 else 8 + (x - 8) * L); Y = lambda y: 9 + (y - 9) * L
            a.L(m, 4.2, X(8), Y(9), X(12), Y(3.4), vol=1); a.L(m, 3.2, X(12), Y(3.4), X(16.6), Y(-1), X(16.4), Y(-6), vol=1); a.L(m, 2.4, X(12), Y(3.4), X(10), Y(-2.6), vol=1); a.L(m, 2.4, X(16), Y(-.6), X(20.4), Y(-3.4), vol=1)
    return f
def plume(m='red', L=26, s=1.05, pin='gold'): return lambda a, p, u: (_at(a, p, u, 20, 10, lambda a, p, u: feather(a, 0, 0, L, m, s, p.sway)), a.E(pin, 21.6, 11.4, 3.2, 3.2, vol=1)) and None
def lens(m='gold', col='ruby'): return lambda a, p, u: (a.E(m, 38, 24.6, 5, 5, vol=1), a.E(col, 38, 24.6, 3, 3, vol=0, ink=False, lift=1), a.tone('white', 4, 37, 23.6), a.l(m, 1, 1.4, 43, 23, 47, 20)) and None
# ---- звери рядом
def bird(m='dfur', eye='gold', x=12, y=25, s=1.):
    def f(a, p, u):
        with a.at(x, y + p.sway * .6, 0, s): a.S(m, -5, -7, 0, -10, 4, -7, 5, 0, 3, 8, -1, 12, -5, 7, -6, 0, vol=2); a.S('fur', -1, -3, 3, -3, 3, 5, 0, 6, vol=0, ink=False); a.P('gold', 3.6, -7, 8, -5.4, 3.6, -3.6, vol=0); a.tone(K, 0, 1.4, -6.6); a.tone(eye, 4, 1.4, -7.4); a.S(m, -5, -4, -1, -3, -2, 6, -7, 9, vol=1)
    return f
# ---- луки и стрелы
import fire as _fire
def abow(m='wood', tips='steel', gem=None, L=24, D=9.4, w=4, string='linen', extra=None, under=None):
    def f(a, p, u):
        q = L * (1 - .13 * p.draw)
        if under: under(a, p, u, q, D)
        bow(a, p, L, D, m, w, 3, 'leath', None, string)
        for s in (-1, 1): a.P(tips, s * (q - 5), 4.4, s * (q + 1), 6.4, s * (q + 3), .6, s * (q - 1), 2.6, vol=1)
        if gem: a.gem(gem, 0, -.4, 2.2)
        if extra: extra(a, p, u, q)
    return f
def burning(m='flame'):
    """огонь по всей дуге: языки растут из-за дерева, поэтому низ у них закрыт луком и ничего не срезано. К концам дуги выше, у руки его нет"""
    def f(a, p, u, L, D):
        T = (-.98, -.8, -.6, -.4, -.22, .22, .4, .6, .8, .98)
        for i, k in enumerate(T):
            z = abs(k); x, y = L * k, -D * .5 * (1 - z * z) + 5.4 * z ** 3 + 2.4; _fire.fire(a, x, y, 7, {.98: 10, .8: 12, .6: 12, .4: 10, .22: 7}[z], (p.t + i * .37) % 1, m, i, cup=True)
    return f
def ember(m='amber'): return lambda a, p, u, L: [a.l(m, 4, 1, s * L * .34, -1.4, s * L * .6, .2, s * L * .86, 2.8) for s in (-1, 1)] and None      # угольная жила по плечам лука
def exice(m='ice'): return lambda a, p, u, L: [a.P(m, s * L * k, -1, s * L * (k + .1), -7 - 3 * (k > .6), s * L * (k + .2), 0, vol=1) for s in (-1, 1) for k in (.35, .65)] and None
def exleaf(m='lime'): return lambda a, p, u, L: [a.S(m, s * L * k, -2, s * (L * k + 4), -6, s * (L * k + 6), -1, vol=1) for s in (-1, 1) for k in (.35, .65)] and None
def exrune(m='glow'): return lambda a, p, u, L: [(a.gem(m, s * L * k, -1.6 + 3 * k * k, 1.5), a.tone(m, 4, s * L * k, -4 + 3 * k * k)) for s in (-1, 1) for k in (.34, .62)] and None      # светящиеся камни по плечам лука

MOOD = {**engine.moody(.74, .76, 'emer', 'red', 'lime', 'green', 'blue', 'purp', 'dawnc', 'wine', 'moss', 'teal', 'storm', 'ice', 'pearl', 'moonc'), **engine.moody(.8, .86, 'white', 'ginger', 'gold', 'aqua', 'blond', 'navy', 'brown'), **engine.moody(.5, .8, 'frost', 'mist')}
Luchnik.mood = MOOD
class Arc(Luchnik):
    cloth, trim, cape_, pants, vest, rag, metal = 'emer', 'lime', 'emer', 'brown', 'leath', False, 'dgold'
    helm_ = staticmethod(ahood()); top = backs = around = side = neck = None; wpn = staticmethod(abow('gold', 'steel', 'ruby')); fl = ('red', 'white', 'red'); head_ = 'steel'; tint = 'lime'; pads_ = 'leath'; shaft_ = 'wood'
    def legs(self, a, p): legs(a, p, self.pants, 'leath', wide=6, w=6.8, cuff=self.metal)
    def back(self, a, p):
        if self.backs: self.backs(a, p, self)
        capes(self.cape_, self.trim, self.rag, 19)(a, p, self); quiver(a, 13, 33, -26 + p.sway, 'leath', self.metal, self.fl, 1.12)
    def body(self, a, p):
        torso(a, self.cloth, 11.4); skirt(a, p, self.cloth, w=14, hem=56, open_=3, trim=self.trim); a.S(self.vest, 22, 34, 40, 34, 38.4, 46, 31, 49, 23.6, 46, vol=3); a.l(self.metal, 3, 1.4, 23.6, 45.6, 31, 48.6, 38.4, 45.6)
        a.l('leath', 0, 3.4, 20, 34, 41, 46); a.l(self.metal, 3, 1.4, 20.4, 33.6, 41, 45.4); belt(a, 48, 11.4, 'leath', self.metal); pouch(a, 22.6, 51, .8, mark=False); pads(a, self.pads_, self.metal, .95 + .06 * self.tier)
        if self.neck: self.neck(a, p, self)
    def head(self, a, p):
        self.helm_(a, p, self)
        if self.top: self.top(a, p, self)
        if self.side: self.side(a, p, self)
    tether, muzzle = None, 4
    mood = MOOD
    def weapon(self, a, p): self.at_ = a.tr(0, 0); self.wpn(a, p, self)
    cold = False
    def offhand(self, a, p): self.cold = True; super().offhand(a, p); self.cold = False
    def arrow(self, a, y0, y1=None):
        h = 'steel' if self.head_ == 'flame' and self.cold else self.head_                  # в опущенной руке стрела ещё не горит
        if h in ('flame', 'ice', 'moonc', 'dawnc', 'viol'): a.S(h, 0, y0 - 5, 4.4, y0 + 3, 2, y0 + 12, 0, y0 + 9, -2, y0 + 12, -4.4, y0 + 3, vol=1, ink=False)
        shaft(a, y0, y1, self.alen, self.shaft_, h, self.fl[0], self.fl[1], 1.15)
    def aura(self, a, p):
        if self.around: self.around(a, p, self)
        k = getattr(p, 'power', 0)
        if k:
            for i in range(12): x, y = d(i * 30 + p.f * 14); r = 32 - 14 * (k % 1); a.l(self.tint, 3 if i % 2 else 4, 1.6, 31 + x * r, 30 + y * r, 31 + x * (r + 7 * k), 30 + y * (r + 7 * k))
    def fx(self, a, p):
        if 3 <= p.f <= 8:
            for i in range(7): u, v = d(i * 51 + p.f * 20); a.star(31 + u * (15 + p.f), 34 + v * (13 + p.f), self.tint, 2)

# ---- критические удары: выстрел тот же, другое всё тело
def shot(way='side', hold=2, dx=0, dy=0, bob=0, lean=0, spin_=0, sheer=0):
    """hold — сколько лишних кадров держит тетиву; dx, dy, bob, lean — шаг, прыжок, присед, наклон к мигу выстрела"""
    def f(u):
        ks = bows.attack(u, way); seq = [0, 1, 2] + [3] * (1 + hold) + [4, 5, 6, 7]; seq = seq[-10:]; n = len(seq); at = seq.index(4); out = []
        for i, j in enumerate(seq):
            q = dict(ks[j]); k = min(1, (i + 1) / at) if i <= at else max(0, 1 - (i - at) / (n - 1 - at)); q.update(f=i, t=i / 9, dx=q['dx'] + dx * k, dy=q['dy'] + dy * math.sin(math.pi / 2 * k), bob=q['bob'] + bob * k, lean=q['lean'] + lean * k, power=.5 + .5 * k if 1 < i <= at else 0)
            if spin_ and i < at: q['spin'] = -spin_ * (1 - (i + 1) / at) if i > 0 else 0
            if sheer and 0 < i < at: q['sheer'] = sheer
            out.append(q)
        return out
    f.hit = 4 + min(hold, 2) if hold < 3 else 6
    return f
aimed = shot('side', 2, -2, 0, 5, -2); quick = shot('side', 0, 4, 0, 1, 5); leapshot = shot('side', 1, 3, -13, -1, 4); skyshot = shot('up', 1, 0, 0, 3, -4); backshot = shot('side', 1, -12, -7, 0, -7); ambush = shot('side', 2, 6, 0, 3, 6, 0, .85); charm = shot('side', 2, 0, -7, 0, -3)
ALL = []; CRIT = {}
def add(i, name, tier, look, crit, **k):
    k.setdefault('sleeve', k.get('cloth', 'emer')); k.setdefault('smear', k.get('tint', 'lime'))
    for q in ('helm_', 'top', 'backs', 'around', 'side', 'neck', 'wpn'):
        if k.get(q): k[q] = staticmethod(k[q])
    i = 'hero_luchnik_' + i; ALL.append(type(i, (Arc,), dict(id=i, name=name, tier=tier, look=look, **k))); u = ALL[-1](); CRIT[i] = (crit, next(j for j, q in enumerate(crit(u)) if q.get('shot')))

# ================================================================== точный выстрел
ai = dict(cloth='emer', trim='gold', cape_='green', tint='glow')
def _brow(a, p, u):
    """золотая бляха с глазом на тулье и прищур: левый глаз закрыт, стрелок уже целится"""
    a.E('gold', 32, 7.4, 4.6, 4, vol=1); a.E('white', 32, 7.4, 3, 2, vol=0, ink=False); a.E('ruby', 32.4, 7.4, 1.3, 1.6, vol=0, ink=False)
    if not p.hurt: a.S('fair', 22.6, 22.6, 29.6, 21.4, 30.4, 27.4, 23, 28.4, vol=0, ink=False); a.l(K, 0, 1.9, 23.4, 25.4, 26.4, 26.4, 29.6, 24.8); a.l('ginger', 1, 2, 22.6, 21.6, 29.8, 22.6)
add('metkiy_glaz', 'Меткий глаз', 1, 'Сменила капюшон на охотничью шляпу: поля не закрывают обзор. Два пера, золотая бляха с глазом, один глаз уже прищурен. Лук выше и с золотыми рогами.', aimed, **{**ai, 'cape_': 'wine', 'trim': 'gold', 'metal': 'gold'}, pads_='steel', helm_=ahat('emer', 'gold', 'ginger'), top=SEQ(plume('white', 21, .8), plume('red', 31, 1.15), _brow), neck=lambda a, p, u: a.S('red', 20, 36, 31, 39, 43, 35.6, 42, 41, 32, 44, 22, 42, vol=2) and None, fl=('red', 'gold', 'red'), wpn=abow('wood', 'gold', 'ruby', 26, 10, 4.6))
add('dalniy', 'Дальняя стрелица', 2, 'Лук выше прежнего, на глазу увеличительное стекло в медной оправе.', aimed, **{**ai, 'cape_': 'navy', 'cloth': 'navy'}, helm_=ahood('navy', 'gold', 'ginger'), top=SEQ(plume('red', 26, .9), lens('gold', 'aqua')), wpn=abow('wood', 'gold', 'ruby', 27, 10, 4))
add('golovy', 'Охотница за головами', 3, 'Чёрный платок до глаз и связка чужих жетонов на груди. Плату берёт вперёд.', aimed, cloth='black', trim='red', cape_='wine', tint='ruby', metal='silver', helm_=ahat('black', 'red', 'coal'), top=lambda a, p, u: a.S('red', 20, 28, 31, 30, 43, 27.6, 40, 37, 32, 41, 23, 38, vol=2) and None, neck=lambda a, p, u: [a.E('gold', 31 + x, 41 + abs(x) * .2, 2, 2.4, vol=1) for x in (-6, -2, 2, 6)] and None, fl=('red', 'black', 'red'), wpn=abow('black', 'silver', 'ruby', 26))
add('oko', 'Око Севера', 4, 'Один глаз горит холодным светом и видит сквозь стены. Лук из кости древнего зверя, больше ей ничего не нужно.', aimed, cloth='navy', trim='silver', cape_='grey', tint='ice', metal='silver', helm_=ahood('white', 'silver', 'white', None, 'ice'), top=SEQ(lens('silver', 'ice'), acrown('silver', 'ice', THREE, -5)), neck=nfur('white'), head_='ice', fl=('white', 'ice', 'white'), wpn=abow('bone', 'silver', 'ice', 29, 10.6, 4.6))
add('naskvoz', 'Пробивающая стрела', 3, 'Стрелы толще пальца, наконечники как шило. Наплечник от тетивы стальной.', aimed, cloth='grey', trim='gold', cape_='navy', tint='steel', metal='gold', pads_='steel', helm_=ahood('navy', 'steel', 'ginger', 'blue'), top=plume('blue', 26, .95), fl=('blue', 'white', 'blue'), wpn=abow('steel', 'gold', 'aqua', 27, 10, 4.6))
add('sudba', 'Вестница судьбы', 4, 'Каждая стрела подписана именем. Капюшон без лица, над головой тонкий золотой круг.', aimed, mood=None, cloth='white', trim='gold', cape_='wine', tint='glow', metal='gold', pads_='gold', helm_=ahood('white', 'gold', 'white', None, 'glow', False, True, free=False), backs=halo('gold', 24, 15, 12, 2), neck=nplate('gold', 'ruby'), head_='dawnc', fl=('gold', 'red', 'gold'), wpn=abow('gold', 'white', 'ruby', 30, 11, 4.6, 'gold', exrune('ruby')))
add('bystraya', 'Быстрая рука', 2, 'Рукава обрезаны, второй колчан на бедре. Две стрелы держит между пальцами сразу.', quick, cloth='red', trim='gold', cape_='red', tint='glow', helm_=ahair('ginger', None, False, 'red', None, False), top=plume('green', 26, .9), fl=('gold', 'red', 'gold'), wpn=abow('wood', 'gold', 'ruby', 22, 9))
add('skorostrel', 'Проворная стрелица', 3, 'Плащ короткий, три стрелы заткнуты прямо за спину. Пока моргнёшь, трёх уже нет.', quick, cloth='red', trim='gold', cape_='dawnc', tint='dawnc', helm_=ahat('red', 'gold', 'ginger'), top=plume('white', 26, 1.), backs=lambda a, p, u: [_arrow(a, 31, 40, q, 'gold') for q in (-52, -34, -16)] and None, fl=('gold', 'red', 'gold'), wpn=abow('gold', 'red', 'ruby', 22, 9.6))
def _arrow(a, x, y, q, m):
    with a.at(x, y, q): shaft(a, -40, 0, 40, 'wood', 'steel', m, 'red', 1.1); a.P(m, -3, -40, 3, -40, 3, -33, 0, -35, -3, -33, vol=1)
def _calm(u):
    """стойка подлиннее обычной: туча клубится и поливает. В кадре «моргнул» глаза не закрываются, а бьёт молния: игра вставляет его раз в несколько секунд"""
    import bows; ks = bows.idle(u); out = []
    for i in range(8):
        t = i / 8; w = math.sin(t * math.tau); k = dict(ks[0]); k.update(bob=.7 + .7 * w, hand=(u.hand[0], u.hand[1] + .8 * math.sin(t * math.tau - .7)), off=(u.off[0], u.off[1] + .8 * math.sin(t * math.tau - .7)), wa=u.wa + 1.5 * w, sway=w, hang=180 + 5 * w, blink=i == 5, t=t); out.append(k)
    return out
def _bolt(a, pts, w=3.4):
    a.l('amber', 3, w + 1.6, *pts); a.l('glow', 4, w * .6 + .6, *pts)
def storm(a, p, u):
    """ручная тучка величиной с голову висит над плечом: клубится, поливает, раз в несколько секунд и в миг выстрела из неё бьёт молния"""
    zap = p.blink or getattr(p, 'shot', 0); p.blink = False; t = p.t * math.tau; X, Y = 5 + 2.4 * math.sin(t), 5 + 1.2 * math.cos(t); W = lambda i, r=.8: r * math.sin(t + i * 1.9)
    for i, x in enumerate((-7, -2, 3, 8)): v = (p.t * 2 + i * .37) % 1; a.l('ice', 3, 1.2, X + x, Y + 5 + 15 * v, X + x - 1, Y + 9 + 15 * v)
    if zap: _bolt(a, [X - 1, Y + 4, X - 5, Y + 13, X, Y + 14, X - 5, Y + 27], 2.2)
    for i, (x, y, r) in enumerate(((-9, 1, 5), (9, 1, 5), (-4, -3.4, 6.2), (4, -4.2, 6.6), (0, 1.4, 6.6))): a.E('coal' if i in (2, 3) else 'storm', X + x + W(i), Y + y + W(i + 2, .5), r, r * .8, vol=3, lift=1 if zap else 0)
    f = round(p.t * 8) % 8
    if zap or f in (2, 3): a.l('glow', 4 if zap else 3, 1.4, X - 4, Y + 2, X, Y - 1, X + 1, Y + 2.4, X + 5, Y)
add('groza', 'Гроза стрел', 4, 'За плечом ходит ручная тучка и ворчит. Стреляет вверх, а падает на всех.', skyshot, cloth='navy', trim='glow', cape_='black', tint='glow', metal='gold', pads_='hiron', helm_=ahood('storm', 'dgold', 'ginger', None, 'glow'), backs=storm, still=_calm, fl=('gold', 'white', 'gold'), wpn=abow('hiron', 'dgold', 'amber', 26, 11, 4.6, 'glow'))
add('steregushchiy', 'Стерегущая', 3, 'Спит вполглаза. На плече сова, на плаще колокольчики: чужой шаг слышит первой.', quick, cloth='brown', trim='dgold', cape_='dfur', tint='amber', helm_=ahood('brown', 'dgold', 'hair'), side=lambda a, p, u: owl(a, 9, 25, .95, p), fl=('fur', 'brown', 'fur'), wpn=abow('wood', 'dgold', 'amber', 23))
add('nacheku', 'Всегда начеку', 4, 'Глаз на капюшоне открыт, даже когда её собственные закрыты. Стрела уже на тетиве.', quick, cloth='dusk', trim='amber', cape_='dusk', tint='amber', metal='gold', helm_=ahood('dusk', 'amber', 'coal', 'black', 'amber'), top=lambda a, p, u: (a.S('gold', 24.6, 9.6, 32, 5, 39.4, 9.6, 32, 14.4, vol=1), a.E('amber', 32, 9.7, 3.2, 3.2 if not p.f == 3 else .8, vol=0, ink=False, lift=1), a.tone(K, 0, 32, 9, 32, 10)) and None, side=lambda a, p, u: owl(a, 9, 27, .95, p, 'dusk', 'amber'), fl=('gold', 'black', 'gold'), wpn=abow('gold', 'amber', 'amber', 25, 10, 4.6))

# ================================================================== лес и звери
fo = dict(cloth='moss', trim='lime', cape_='green', tint='lime')
add('lesnoy', 'Лесная странница', 1, 'Сапоги мягкие, плащ из листьев. Красное перо сменила на ветку.', backshot, **fo, helm_=ahood('moss', 'lime', 'ginger'), top=lambda a, p, u: [a.S('lime', x, y, x - 8, y - 4, x - 11, y - 11, x - 3, y - 7, vol=1) for x, y in ((21, 11), (26, 6))] and None, fl=('lime', 'green', 'lime'), wpn=abow('wood', 'wood', None, 23, 9, 4, 'linen', exleaf()))
sm = dict(tint='mist', trim='silver')
add('dymnyy', 'Дымная стрелица', 2, 'На поясе дымные склянки, из рукавов тянется серая дымка.', backshot, **sm, cloth='grey', cape_='green', helm_=ahood('grey', 'silver', 'hair', 'green'), neck=lambda a, p, u: [vial(a, x, 52, 'mist', .8) for x in (36, 41)] and None, around=lambda a, p, u: _smoke(a, p, 'grey', 5), fl=('silver', 'grey', 'silver'), wpn=abow('wood', 'silver', None, 23))
def _smoke(a, p, m, n, h=40):
    was = a.img[..., 3] > 0
    for i in range(n): t = (p.t + i / n) % 1; a.E(m, 31 + (30 - 6 * t) * (1 if i % 2 else -1) + 3 * math.sin(t * 6 + i), 58 - h * t, 2 + 5 * math.sin(math.pi * t), 2 + 4 * math.sin(math.pi * t), vol=2, ink=False)
    a.img[(a.img[..., 3] > 0) & ~was, 3] = 150
add('nevidimyy', 'Невидимка', 3, 'Под капюшоном темно, и только глаза выдают, что там кто-то есть.', ambush, **sm, cloth='black', cape_='dusk', rag=True, helm_=ahood('dusk', 'grey', 'lilac', None, 'aqua', True, True, free=False), around=lambda a, p, u: _smoke(a, p, 'dusk', 4), fl=('grey', 'black', 'grey'), wpn=abow('black', 'grey', 'aqua', 24, 9.6, 3.6, 'grey'))
add('prizrak_chashchi', 'Тень чащи', 4, 'Рога, туман и два зелёных огня. Охотники рассказывают о ней, но никто не описал.', ambush, cloth='teal', trim='ecto', cape_='green', tint='ecto', rag=True, metal='ecto', helm_=ahood('green', 'ecto', 'lime', None, 'ecto', False, True, free=False), top=antlers('bone', .95), around=lambda a, p, u: _smoke(a, p, 'ecto', 4, 34), neck=lambda a, p, u: [a.S('lime', 31 + k * x, 36, 31 + k * (x + 5), 31, 31 + k * (x + 6), 38, vol=1) for k in (-1, 1) for x in (5, 11)] and None, head_='ecto', fl=('ecto', 'green', 'ecto'), wpn=abow('bone', 'ecto', 'soul', 27, 10.6, 4.4, 'ecto', exleaf('ecto')))
add('lis', 'Хитрая лиса', 3, 'Лисья шкура на голове и лисий хвост за спиной. Дым у неё едкий, а улыбка ещё едче.', backshot, cloth='brown', trim='ginger', cape_='ginger', tint='lime', helm_=apelt('ginger', 'lime', 'ginger', 'fox'), backs=lambda a, p, u: (a.S('ginger', 16, 54, 4, 54, -4, 44 + p.sway, -3, 32 + p.sway * 2, 3, 26 + p.sway * 2, 6, 36 + p.sway, 14, 46, vol=3), a.S('white', -3, 34 + p.sway * 2, 3, 26 + p.sway * 2, 5, 34 + p.sway, 0, 37 + p.sway, vol=1)) and None, neck=lambda a, p, u: vial(a, 40, 52, 'lime', 1.) and None, fl=('ginger', 'white', 'ginger'), wpn=abow('wood', 'ginger', 'amber', 23))
add('tuman', 'Хозяйка тумана', 4, 'Туман приходит с ней и уходит с ней. Серебряная маска, плащ растворяется у колен.', backshot, cloth='white', trim='mist', cape_='mist', tint='mist', rag=True, metal='silver', helm_=ahood('mist', 'white', 'white', None, 'mist', free=False), top=SEQ(lambda a, p, u: (a.S('silver', 21, 20, 31, 18, 44, 20, 43, 29, 35, 31, 32, 27, 29, 31, 22, 29, vol=2), [a.S(K, x - 3, 24.6, x, 22.6, x + 3, 24.6, x, 26.6, vol=0, ink=False) or a.tone('mist', 4, x, 24, x + 1, 24) for x in (26.6, 38)]) and None), around=lambda a, p, u: _smoke(a, p, 'mist', 5, 36), head_='ice', fl=('white', 'mist', 'white'), wpn=abow('white', 'mist', 'aqua', 26, 10.4, 4.4, 'white'))
an = dict(cloth='brown', trim='dgold', cape_='green', tint='amber')
add('drug_zverey', 'Подруга зверей', 2, 'На руке кожаная перчатка, на плече сокол. Зовёт его свистом, а не именем.', quick, **an, helm_=ahat('green', 'dgold', 'ginger'), top=plume('dfur', 26, .9), side=bird('dfur'), fl=('fur', 'dfur', 'fur'), wpn=abow('wood', 'dgold', None, 23))
add('volchiy', 'Волчья сестра', 3, 'Носит шкуру вожака, с которым выросла. Рядом сидит её названый брат и скалится.', leapshot, **{**an, 'cape_': 'grey', 'trim': 'fur'}, helm_=apelt('grey', 'amber', 'hair'), neck=nfur('grey'), fl=('grey', 'fur', 'grey'), wpn=abow('wood', 'bone', None, 24))
add('staya', 'Сердце стаи', 4, 'Белая шкура, жёлтые глаза, по волку с каждой стороны. Воют они втроём.', leapshot, **{**an, 'cloth': 'dfur', 'cape_': 'white', 'trim': 'fur', 'metal': 'silver'}, helm_=apelt('white', 'ruby', 'white', 'wolf', 'amber'), neck=SEQ(nfur('white'), lambda a, p, u: [a.P('bone', 31 + x - 1.6, 40, 31 + x + 1.6, 40, 31 + x, 45, vol=0) for x in (-7, -2.4, 2.4, 7)] and None), fl=('white', 'grey', 'white'), wpn=abow('bone', 'silver', 'ruby', 26, 10, 4.6))
add('sokoly', 'Сокольница', 3, 'Два сокола на плечах, на лице кожаная полумаска от когтей.', leapshot, **{**an, 'cape_': 'navy', 'cloth': 'navy', 'metal': 'gold'}, helm_=ahood('navy', 'gold', 'blond', 'black'), side=SEQ(bird('dfur', 'gold', 10, 24), lambda a, p, u: _mir(a, p, u, bird('white', 'ruby', 0, 0, .9), 55, 21)), fl=('white', 'navy', 'white'), wpn=abow('wood', 'gold', 'aqua', 24))
def mantle_(m='dfur', tip='white'):
    """оплечье из перьев: два коротких ряда ложатся на плечи и не выходят за них"""
    def f(a, p, u):
        for k in (-1, 1):
            for r, n, L in ((0, 5, 15), (1, 4, 11)):
                for i in range(n):
                    q = 180 - k * (14 + i * 19 + r * 8) + p.sway * k; x, y = 31 + k * (5 + i * 3.2), 35 - i * .3 + r * .5; e, f_ = d(q); a.S(m, x - f_ * 2.4, y + e * 2.4, x + e * L * .7 - f_ * 3, y + f_ * L * .7 + e * 3, x + e * L, y + f_ * L, x + e * L * .7 + f_ * 3, y + f_ * L * .7 - e * 3, x + f_ * 2.4, y - e * 2.4, vol=1, lift=r)
                    if not r: a.P(tip, x + e * L * .74 - f_ * 2.4, y + f_ * L * .74 + e * 2.4, x + e * L, y + f_ * L, x + e * L * .74 + f_ * 2.4, y + f_ * L * .74 - e * 2.4, vol=0, ink=False)
        a.L('gold', 2.2, 21, 36.4, 31, 38.6, 41, 36.4, vol=1); a.gem('amber', 31, 38.6, 2)
    return f
def _mir(a, p, u, fn, x, y):
    with a.at(x, y, 0, -1, 1): fn(a, p, u)
add('nebo', 'Повелительница неба', 4, 'На плечах орлиные перья, вместо капюшона шлем с клювом. В небе всегда кружит её орёл.', leapshot, **{**an, 'cape_': 'dfur', 'cloth': 'white', 'metal': 'gold', 'trim': 'gold'}, tier_=4, pads_='gold', helm_=SEQ(ahood('white', 'gold', 'white', None, 'amber', False, free=False), lambda a, p, u: (a.S('white', 15, 21, 15, 9, 23, 1, 33, -1, 43, 4, 48, 13, 53, 20, 50, 25, 45, 21, 38, 17, 30, 15, 22, 17, vol=4), a.S('gold', 45, 12, 52, 14, 56, 21, 52, 27, 49, 21, 44, 18, vol=2), a.E('amber', 39.6, 9.6, 2.6, 2.6, vol=0), a.tone(K, 0, 39.6, 9)) and None), neck=mantle_('dfur', 'white'), fl=('white', 'gold', 'white'), wpn=abow('gold', 'white', 'amber', 26, 10.6, 4.6, 'linen', exrune('amber')))

# ================================================================== зачарованные стрелы
ru = dict(cloth='purp', trim='aqua', cape_='dusk', tint='aqua', metal='silver')
add('zacharovannyy', 'Зачарованный лук', 1, 'Вырезала на луке первые руны. Одна сторона обжигает, другая морозит.', charm, **ru, helm_=ahood('purp', 'aqua', 'ginger'), top=plume('aqua', 26, .95), head_='ice', fl=('aqua', 'purp', 'aqua'), wpn=abow('wood', 'silver', 'aqua', 24, 9.4, 4, 'aqua'))
fi = dict(cloth='wine', trim='flame', cape_='red', tint='flame', head_='flame', fl=('red', 'gold', 'red'))
add('ognennyy', 'Огненный лук', 2, 'Рукава подпалены, тетива тлеет и не рвётся.', charm, **fi, helm_=ahood('wine', 'amber', 'ginger'), wpn=abow('blood', 'gold', 'ruby', 24, 9.6, 4.2, 'amber', ember('amber'), burning()))
add('podryvnik', 'Подрывница', 3, 'Очки от искр, на груди бочонки с порохом. Бровей давно нет, но она не жалеет.', backshot, **{**fi, 'cape_': 'black', 'vest': 'black'}, helm_=ahair('ginger', None, False, 'leath', None, False, lips=True), top=lambda a, p, u: (a.L('leath', 3, 17, 13, 31, 9.4, 45, 12.6, vol=0), [a.E('dgold', x, 11.4, 4.6, 4.6, vol=1) or a.E('amber', x, 11.4, 2.8, 2.8, vol=0, ink=False, lift=1) for x in (26, 37)]) and None, neck=lambda a, p, u: [(a.R('red', 31 + x - 2.4, 37, 4.8, 8, vol=1), a.l('dgold', 3, 1.2, 31 + x - 2, 40, 31 + x + 2, 40), a.star(31 + x, 35, 'flame', 1)) for x in (-7, 0, 7)] and None, wpn=abow('hiron', 'dgold', 'amber', 24, 10, 5, 'amber'))
add('zvyozdy', 'Зовущая звёзды', 4, 'В накидке запутались звёзды, и все настоящие. Когда она стреляет вверх, одна из них падает.', skyshot, **{**fi, 'cloth': 'navy', 'cape_': 'dusk', 'trim': 'glow', 'tint': 'glow', 'metal': 'gold', 'head_': 'gold', 'fl': ('gold', 'navy', 'gold')}, helm_=ahood('dusk', 'gold', 'blond', None, 'amber'), neck=lambda a, p, u: [a.star(x, y, 'glow', 1 + (i + p.f // 2) % 2) for i, (x, y) in enumerate(((18, 40), (45, 41), (31, 43)))] and None, pads_='gold', wpn=abow('gold', 'dawnc', 'amber', 27, 10.6, 4.6, 'glow', exrune('glow')))
def fireband(a, p, u):
    """горящая повязка: по лбу лента с углём, над ней невысокие языки"""
    for i, (x, y, h) in enumerate(((21.6, 15.6, 8), (27, 13.6, 11), (33, 13, 12), (39, 13.6, 10), (43.6, 15.4, 7))): _fire.fire(a, x, y, 7, h, (p.t + i * .37) % 1, 'flame', i, cup=True)
    a.L('wine', 3.6, 17.4, 17.6, 24, 14.4, 32, 13.2, 40, 14.2, 45.4, 17.2, vol=1); a.l('amber', 4, 1.2, 20, 16.4, 25, 14.6, 32, 13.4, 39, 14.2, 43.6, 16)
add('feniks', 'Лук феникса', 3, 'Перо в капюшоне от настоящего феникса: оно тёплое и ночью светится.', charm, **{**fi, 'cloth': 'red', 'cape_': 'dawnc', 'metal': 'gold'}, helm_=ahood('red', 'gold', 'ginger', None, 'amber'), top=plume('dawnc', 24, 1.05), wpn=abow('gold', 'red', 'ruby', 25, 10, 4.4, 'amber'))
add('krylya', 'Дочь феникса', 4, 'На лбу горящая повязка, и волосы от неё не сгорают. Крылья она отпускает вместе со стрелой.', charm, **{**fi, 'cloth': 'black', 'cape_': 'wine', 'metal': 'gold', 'trim': 'gold'}, pads_='hiron', helm_=ahair('coal', 'amber', False, None, None), top=fireband, wpn=abow('hiron', 'gold', 'ruby', 27, 11, 4.6, 'amber', ember('flame')))
lu = dict(cloth='navy', trim='moonc', cape_='navy', tint='moonc', metal='silver', head_='moonc', fl=('white', 'moonc', 'white'))
def moon(r=12, x=31, y=2, m='moonc'):
    """серп луны"""
    return lambda a, p, u: a.S(m, x - r, y, x - r * .5, y + r * .9, x + r * .5, y + r * .9, x + r, y, x + r * .5, y + r * .45, x - r * .5, y + r * .45, vol=1) and None
add('lunnyy', 'Лунный лук', 2, 'Стреляет ночью и без промаха. На капюшоне серебряный серп.', charm, **lu, helm_=ahood('navy', 'silver', 'white', None, None), top=moon(9, 31, 3), wpn=abow('silver', 'moonc', 'aqua', 25, 10, 4, 'moonc'))
add('ledyanoy', 'Ледяной лук', 3, 'Тетива из намёрзшей струи, на ресницах иней. Меховой ворот всё равно не греет.', charm, **{**lu, 'cloth': 'ice', 'cape_': 'white', 'tint': 'ice', 'head_': 'ice', 'trim': 'white'}, helm_=ahood('ice', 'white', 'white', None, 'ice'), neck=nfur('white'), top=lambda a, p, u: [a.P('ice', x - 2.4, 9, x + (x - 31) * .3, -3 - h, x + 2.4, 9, vol=1) for x, h in ((25, -3), (31.6, 1), (38, -2.4))] and None, wpn=abow('frost', 'ice', 'ice', 25, 10, 4.4, 'white', exice()))
add('dyhanie_luny', 'Дыхание луны', 4, 'Лицо закрыто платком, и всё равно дыхание видно даже летом. Там, где прошла, трава стоит белая.', charm, **{**lu, 'cloth': 'white', 'cape_': 'moonc', 'trim': 'silver', 'tint': 'ice', 'head_': 'ice'}, helm_=SEQ(lambda a, p, u: [a.S('white', 31 + k * 13, 24, 31 + k * 18, 32, 31 + k * (19 + p.sway * .4), 48, 31 + k * 13, 44, 31 + k * 11, 34, vol=2) for k in (-1, 1)] and None, ahood('white', 'silver', 'white', 'aqua', 'ice', False)), neck=nfur('white'), top=moon(8, 31, 4, 'pearl'), pads_='silver', wpn=abow('frost', 'silver', 'ice', 28, 11, 4.6, 'white', exice('frost')))
add('svyazuyushchiy', 'Связующая', 3, 'Прибивает чужие тени к земле. Стрелы у неё чёрные, а своей тени она не отбрасывает.', aimed, **{**lu, 'cloth': 'dusk', 'cape_': 'black', 'trim': 'moonc', 'tint': 'viol', 'head_': 'viol', 'rag': True, 'fl': ('moonc', 'dusk', 'moonc')}, helm_=ahood('dusk', 'moonc', 'white', 'black', 'moonc'), top=moon(8, 31, 4), wpn=abow('dusk', 'moonc', 'viol', 26, 10, 4.2, 'moonc'))
add('tkach', 'Ткачиха лунного света', 4, 'Плетёт из лунного света паутину: свои отдыхают в ней, чужие вязнут. На плечах вместо накидки готовая паутина.', charm, **{**lu, 'cloth': 'pearl', 'cape_': 'moonc', 'trim': 'silver', 'tint': 'moonc'}, helm_=ahair('white', 'viol', True, 'silver', 'viol'), top=moon(9, 31, -5, 'pearl'), pads_='silver', wpn=abow('silver', 'pearl', 'viol', 28, 11, 4.4, 'white', exrune('viol')),
    neck=lambda a, p, u: ([a.l('white', 3, 1.2, *[v for i in range(7) for v in (31 + d(98 + i * 27.3)[0] * r, 33 + d(98 + i * 27.3)[1] * r * .72)]) for r in (9, 15)], [a.l('white', 4, 1.2, 31, 34, 31 + d(98 + i * 27.3)[0] * 17, 33 + d(98 + i * 27.3)[1] * 17 * .72) for i in range(7)]) and None)

# волки, которые живут рядом с хозяином: (зверь, где стоит от его ног). Рисует и водит их игра: стоят у ног, по критическому удару сами бегут и кусают
PETS = dict(hero_luchnik_volchiy=[('volk', -38, 5)], hero_luchnik_staya=[('belyy_vozhak', -40, 6), ('volkodav', 40, -7)])
