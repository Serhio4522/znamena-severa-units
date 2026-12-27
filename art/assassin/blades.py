"""Клинки убийц. Рука — в точке (0, 0), остриё смотрит вверх. Кованые мечи берём из оружейной героев (hero/arms.py), восточные нарисованы здесь."""
import sys; from pathlib import Path
sys.path[:0] = [str(Path(__file__).resolve().parent.parent / 'hero')]
import arms
B = lambda *a, **k: (lambda f: lambda art, p, u: f(art, p, u))(arms.blade_(*a, **k))
S = arms.saber


def nihon(L=36, w=2.3, wrap='navy', trim='gold', mat='steel', hamon='white', tassel=None, bend=5):
    """катана: выгнутый клинок с волной закалки, круглая гарда, рукоять в ромбах. Лезвие и выпуклость смотрят на врага"""
    c = lambda t, o: (o + bend * (4 * t * (1 - t)) * .5 - bend * .55 * t, -4 - (L - 4) * t)
    def f(a, p, u):
        r = [c(i / 9, w) for i in range(9)]; l = [c(i / 9, -w * .9) for i in range(9)]
        a.P(mat, *[v for q in (*r, c(1, -w * .8), *l[::-1]) for v in q], vol=1)
        a.l(mat, 1, 1.3, *[v for i in range(9) for v in c(i / 9, -w * .5)])      # тёмный обух
        a.l(hamon, 3, 1.5, *[v for i in range(1, 10) for v in c(i / 10, w * (.62 if i % 2 else .2))]); a.l('white', 4, 1, *[v for i in range(1, 9) for v in c(i / 9, w * .8)])
        a.L(wrap, 3.4, 0, 11, 0, -2, vol=1); [a.tone('white', 4, 0, y, 0, y + 1) for y in (0, 3, 6, 9)]; [a.tone(wrap, 0, -1, y + 2, 1, y + 2) for y in (0, 3, 6)]
        a.E(trim, 0, 12, 2.1, 1.7, vol=1); a.E(trim, 0, -3.2, 5, 2.1, vol=1); a.tone('black', 0, -2, -4, 2, -4)
        if tassel: s = p.sway; a.L(tassel, 1.7, 0, 12.6, -3 + s, 16, -2 + s * 1.5, 21, vol=0); a.E(tassel, -2 + s * 1.5, 22, 1.8, 2.4, vol=1)
    return f


def jian(L=40, bare=False):
    """меч Танцующего: прямой клинок с гранью, золотые крылья гарды, рубин и длинная алая кисть"""
    def f(a, p, u):
        a.P('steel', 2.7, -5, 2.3, -L + 8, 0, -L, -2.3, -L + 8, -2.7, -5, vol=0, lift=1); a.flat('steel', 1, .3, -5, 2.4, -5, 2, -L + 8, .3, -L + 3); a.l('white', 4, 1.2, -1.4, -7, -1.2, -L + 8, -.2, -L + 2); a.l('gold', 3, 1.2, .2, -6, .2, -15); a.tone('gold', 4, 0, -17, 0, -19)
        for k in (-1, 1): a.S('gold', 0, -2, k * 4, -3, k * 8.6, -8.6, k * 7.6, -2.4, k * 4, .6, 0, .6, vol=1)
        a.L('coal', 3.2, 0, 8, 0, 0, vol=1); [a.l('gold', 3, 1, -1.4, y + 1, 1.4, y) for y in (2, 5)]; a.E('gold', 0, 9.6, 2.6, 2.4, vol=1); a.gem('ruby', 0, -3, 1.8)
        s = p.sway; a.L('blood', 2, 0, 11, -3, 14, -1.6 + s * .6, 18, vol=0); a.S('blood', -3.4 + s * .6, 17, .4 + s * .6, 17, 1 + s, 24, -1.6 + s, 25, -4.4 + s, 24, vol=1)
    return f


def shade(L=22, w=2.6):
    """воронёный стилет Тени: чёрный клинок, светлая только кромка"""
    def f(a, p, u):
        a.P('ash', w, -4, w * .7, -L * .6, 0, -L, -w * .7, -L * .6, -w, -4, vol=0, lift=-1); a.l('moon', 3, 1.2, w * .7, -5, w * .4, -L * .6, 0, -L + 1); a.l('ash', 3, 1, -w * .4, -5, -w * .3, -L * .62)
        a.L('black', 3, 0, 6, 0, -1, vol=0); [a.tone('ash', 3, 0, y) for y in (1, 4)]; a.S('steel', -6, -5.6, -3, -2.2, 3, -2.2, 6, -5.6, 4.6, -.4, 0, .4, -4.6, -.4, vol=1); a.E('steel', 0, 7.4, 1.9, 1.9, vol=1)
    return f


def kris(L=25, edge='tox'):
    """волнистый нож отравителя: по долу стекает яд"""
    f = arms.blade_('flame', L, 2.8, 'steel', 'dgold', None, 'thorn', glow=edge, s=.56, grip='leath')
    def g(a, p, u): f(a, p, u); a.E(edge, 1.6, -L * .4 + (p.t * 5) % 5, 1.1, 1.5, vol=0, ink=False, lift=1)
    return g


def bowie(L=25):
    """широкий нож со скошенным остриём и пилой по обуху"""
    def f(a, p, u):
        a.P('steel', 2.8, -4, 3.4, -L * .62, 1.6, -L * .84, -2.2, -L, -2.4, -L * .66, -2.4, -4, vol=1); a.l('white', 4, 1.2, 2.2, -5, 2.7, -L * .6, 1, -L * .82); a.l('steel', 1, 1.2, -.6, -6, -.8, -L * .7); [a.tone('black', 0, -2, -7 - i * 3) for i in range(3)]
        a.L('leath', 3.4, 0, 7, 0, -1, vol=1); [a.l('dgold', 3, 1, -1.4, y + .6, 1.4, y) for y in (2, 5)]; a.L('dgold', 2.6, -5.4, -1.6, -3, -3, 3, -3, 5.4, -4.4, vol=1); a.E('dgold', 0, 8, 2, 1.8, vol=1)
    return f


def hidden(L=25):
    """клинок из рукава: стальной желобок, гравировка, острое жало"""
    def f(a, p, u):
        a.R('leath', -3.6, -4, 7.2, 9, vol=1); a.L('dgold', 2, -3.4, 3.4, 3.4, 3.4, vol=0); a.P('dgold', -3.2, -4, 3.2, -4, 2.4, -7, -2.4, -7, vol=1)
        a.P('steel', -2.3, -6, 2.3, -6, 1.9, -L + 7, 0, -L, -1.9, -L + 7, vol=1); a.l('white', 4, 1.2, -1, -8, -.8, -L + 6); a.l('blood', 2, 1, .6, -8, .6, -L + 9)
    return f


W = dict(ub_ten=shade(23), ub_nindzya=nihon(33, 2, 'blood', 'iron', bend=4), ub_nochnoy=B('leaf', 27, 2.9, 'moon', 'silver', 'aqua', 'moon', s=.6, grip='black'), ub_prizrak=B('taper', 29, 3.3, 'aqua', 'moon', None, 'thorn', glow='white', s=.66, grip='teal'),
         ub_lovets=B('leaf', 27, 3, 'steel', 'gold', 'glow', 'sun', glow='glow', s=.5, grip='purp'), ub_oko=S(33, 'moon', 'gold', 'glow', w=2.9, bend=8), ub_uskolzayushchiy=bowie(24), ub_neulovimyy=bowie(28), ub_otravitel=kris(25),
         ub_naemnyy=B('barbed', 28, 2.6, 'steel', 'gold', 'ruby', 'thorn', s=.6, grip='black'), ub_assasin=hidden(25), ub_master_gildii=B('flame', 32, 3.1, 'steel', 'gold', 'ruby', 'wing', glow='blood', s=.76, grip='black', knob='ruby'),
         ub_master_klinka=nihon(41, 2.7, 'navy', 'gold', hamon='ice', tassel='blood', bend=6), ub_tantsuyushchiy=jian(41))
OFF = dict(ub_nochnoy=B('leaf', 22, 2.5, 'moon', 'silver', None, 'moon', s=.54, grip='black'), ub_prizrak=B('taper', 23, 2.9, 'aqua', 'moon', None, 'thorn', glow='white', s=.6, grip='teal'), ub_naemnyy=B('barbed', 21, 2.3, 'steel', 'gold', None, 'thorn', s=.52, grip='black'), ub_neulovimyy=bowie(24))
