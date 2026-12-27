"""Обвязка поз крита (feet, arcs, extra) для веток не из folk.py: убийцы, колдуны, скелеты. Сами они для этого не менялись. dress(модуль, legs=...)"""
import crits_pa
from kit import d


def dress(mod, legs=True):
    if legs: mod.legs = crits_pa.legs
    done = set()
    for U in mod.ALL:
        for C in U.__mro__:
            if 'aura' in C.__dict__ and C not in done: done.add(C); C.aura = _wrap(C.__dict__['aura'])


def _wrap(old):
    def aura(self, a, p):
        old(self, a, p)
        if getattr(a, 'arced', 0): return
        a.arced = 1; arcs = getattr(p, 'arcs', None); ex = getattr(p, 'extra', None)
        if arcs and str(arcs[0][0]).startswith('fx'): arcs = None      # у Танцующего клинка росчерки свои, их рисует он сам
        if not arcs and not ex: return
        with a.at(30 + p.dx * .6, 60 + p.dy, 0, self.size), a.at(-30, -60):
            for m, x, y, R, q0, q1, w, *back in arcs or ():
                a.use('fxback' if back else 'smear'); o, inn = [], []
                for i in range(19): t = i / 18; c, s = d(q0 + (q1 - q0) * t); r = R - w * t ** 1.5; o += [x + c * R, y + s * R]; inn = [x + c * r, y + s * r] + inn
                a.flat(m, 3, *o, *inn); a.l(m, 4, 1.6, *o[12:])
            if ex: a.use('fx'); ex(a, p, self)
    return aura
