"""Звуки героев: часы, арфа, хор, сердце, глоток, волна, засов, рассечение. python -B sound/synth_hero.py добавляет их в sound/new и ничего больше не трогает.
synth.py зовёт more() сам, когда собирает все звуки заново."""
import math, wave
import numpy as np
import synth as s
from synth import tone, ex, env, noise, band, modal, mix, click, sweep, whoosh, drip, bubbles, twang, thud, bone, iron, SR
def pluck(f, d=.9): return modal(d, [(f, 1, 5), (2 * f, .5, 8), (3 * f, .28, 12), (4.02 * f, .12, 18)])
def voice(d, f, form=(700, 1150), vib=.012):
    x = tone(d, [(0, f * .985), (.2, f), (1, f)], vib, 5.2, [1 / (i + 1) for i in range(14)]); return sum(band(x, c * .82, c * 1.2) for c in form) + .15 * band(x, 90, 3000)
def more():
    keep, s.R = s.R, np.random.default_rng(77); R = s.R; put = s.put
    for n, k in ((1, 1), (2, .93)): put(f'tick_{n}', mix(.16, (0, 1, click(.008, 1800, 9000)), (.001, .9, modal(.1, [(2450, 1, 70), (3900, .6, 95), (1180, .5, 60)], k)), (.012, .3, click(.006, 1200, 6000))), (.18, .14))
    put('harp_1', mix(1.1, *[(i * .045, .9 - .08 * i, pluck(f)) for i, f in enumerate((587, 740, 880, 1175, 1480))]), (.5, .2)); put('harp_2', mix(1.1, *[(i * .045, .9 - .08 * i, pluck(f)) for i, f in enumerate((1318, 988, 784, 659))]), (.5, .2))
    put('choir_1', sum(voice(1.0, f) for f in (293.7, 370, 440, 587)) * env(1.0, (0, 0), (.12, 1), (.5, .8), (1, 0)), (.7, .22)); put('choirdark_1', sum(voice(1.1, f, (480, 820), .02) for f in (110, 130.8, 164.8, 220)) * env(1.1, (0, 0), (.15, 1), (.55, .8), (1, 0)), (.8, .24))
    put('heart_1', mix(.6, (0, 1, tone(.16, [(0, 95), (1, 52)], harm=(1, .5, .3)) * ex(.16, 20)), (.2, .8, tone(.18, [(0, 80), (1, 45)], harm=(1, .5, .3)) * ex(.18, 18)), (0, .25, band(noise(.05), 150, 700) * ex(.05, 80)), (.2, .2, band(noise(.05), 150, 700) * ex(.05, 80))))
    for n, k in ((1, 1), (2, 1.12)): put(f'slice_{n}', mix(.4, (0, .9, whoosh(.17, 1500 * k, 7000 * k, 2600 * k, 2.4)), (.05, .55, band(noise(.12), 3500, 12000) * ex(.12, 40)), (.05, .3, modal(.3, [(3300 * k, 1, 18), (5240 * k, .6, 26)]))))
    for n in (1, 2): put(f'splash_{n}', mix(.8, (0, 1, band(noise(.55), 400, 5200) * env(.55, (0, 0), (.06, 1), (.3, .45), (1, 0))), (.05, .7, bubbles(14, .5)), (0, .5, sweep(.4, [(0, 500), (.3, 2200), (1, 600)], 1.4) * env(.4, (0, 0), (.2, 1), (1, 0)))), (.3, .14))
    for n, k in ((1, 1), (2, .88)): put(f'bite_{n}', mix(.3, (0, .7, band(noise(.05), 300, 2500) * ex(.05, 60)), (.035, 1, bone(k)), (.04, .7, bone(1.35 * k)), (.05, .6, band(noise(.12), 200, 1400) * ex(.12, 34)), (.045, .5, thud(1.1 * k))))
    put('drink_1', mix(.8, *[(i * .2, 1 - .15 * i, mix(.2, (0, 1, tone(.11, [(0, 190), (.5, 330), (1, 150)], harm=(1, .4)) * env(.11, (0, 0), (.2, 1), (1, 0))), (.05, .5, drip(.55, .1)), (0, .2, band(noise(.1), 300, 1600) * ex(.1, 30)))) for i in range(3)]))
    c = np.repeat(R.random(90) ** 2, SR // 100)[:int(.8 * SR)]; c = np.pad(c, (0, int(.8 * SR) - len(c))); put('creak_1', mix(1.0, (0, 1, tone(.8, [(0, 210), (.4, 290), (.7, 240), (1, 330)], .04, 11, (1, .7, .6, .4, .3, .2)) * c * env(.8, (0, .2), (.2, 1), (.85, .8), (1, 0))), (.74, 1, thud(.7)), (.74, .5, iron(.6, 14)[:int(.25 * SR)])), (.5, .2))
    put('bladering_1', mix(1.0, (0, .5, click(.01, 2000, 11000)), (0, 1, modal(.95, [(1870, 1, 5), (2790, .8, 6), (4310, .6, 8), (6120, .35, 12)]))), (.4, .14)); put('stab_1', mix(.35, (0, .7, whoosh(.12, 900, 4200, 2000, 2)), (.07, 1, band(noise(.08), 250, 2600) * ex(.08, 46)), (.08, .5, thud(1.2)), (.075, .35, modal(.2, [(2600, 1, 26), (4100, .5, 34)]))))
    put('flap_1', mix(.7, *[(i * .19, 1 - .2 * i, band(noise(.16), 120, 1300) * env(.16, (0, 0), (.35, 1), (1, 0))) for i in range(3)])); put('screech_1', mix(.8, (0, 1, tone(.7, [(0, 900), (.15, 1900), (.5, 1600), (1, 700)], .05, 31, (1, .6, .5, .3)) * env(.7, (0, 0), (.08, 1), (.6, .7), (1, 0))), (0, .4, band(noise(.7), 1500, 7000) * env(.7, (0, 0), (.1, 1), (1, 0)))), (.6, .22))
    s.R = keep
if __name__ == '__main__':
    more()
    for n, x in s.S.items():
        with wave.open(str(s.OUT / (n + '.wav')), 'wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x, -1, 1) * 32767).astype('<i2').tobytes())
    print({n: round(len(x) / SR, 2) for n, x in s.S.items()})
