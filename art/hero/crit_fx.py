"""Что видно у цели, когда облик героя бьёт критическим ударом (сами позы в looks*.py). Запись та же, что в LIST из scripts/crit.gd игры:
в игру эти строки перейдут вместе с ветками героев."""
import looks
from voices import CRY
FX = dict(aqua='aqua', viol='viol', lime='green', ecto='soul', soul='soul', steel='steel', silver='steel', mist='steel', moonc='steel', ice='ice', amber='gold', glow='gold', dawnc='gold', sand='gold', ruby='red', flame='fire')
TRAIL = dict(aqua='7df0dc', viol='e09cff', green='9ade6a', soul='9cf4b8', steel='dff2ff', ice='b4e8ff', gold='ffe28a', red='ff7a5a', fire='ff9a3c')
from fx_crits import J
import json, re
from pathlib import Path
HAVE = set(json.loads((J.parents[1] / 'fx' / 'fx.json').read_text(encoding='utf8')))
def pick(k, c, spare): return next(n for n in (f'{k}_{c}', f'{k}_{spare}') if n in HAVE)
ACT = set(re.findall(r'^CA\.(\w+)=', (Path(__file__).with_name('critacts.js')).read_text(encoding='utf8'), re.M)) | set(re.findall(r'=CA\.(\w+)=', (Path(__file__).with_name('critacts.js')).read_text(encoding='utf8'))) | {'vremya', 'mgnoveniya', 'chasy', 'vspyat', 'minuvshee'}
QUAKE = dict(rushitel_gor=26, sotryasatel=12, glyby=10, tyagotenie=12, okovy=12, okean=10, zemlya=8, kamen=8, zemletryaseniya=26, khran_gor=16, golemy=8, voploshchenie=24, sosud_bezdny=14, pov_prostranstva=12, vrata=6, posledniy=16, znamya=14, otets=16, solntse=12, desnitsa=14, krylya=14, feniks=8, podryvnik=14, rassvet=10, merzlota=12, vechnyy_holod=14, krepost=18, kurgan=16, ne_umiraet=16, drakon=10, uzhas=8, hor=8, burya=10, nenasytnyy=8, oskolki=8, polkovodets=8, nosyashchiy=8, bastion=7, stroy=8, sokrushitel=8, dalniy=6, zarya=6)
CAST = dict(prostranstvo=430, glyby=260, stikhii=260, lyod=210, okean=150, chernoknizhnik=240, poglotitel=430, voda=330, prilivy=360, portaly=130, proklyatiya=160, zemlya_hoz=200, golemy=120, feniks=300, krylya=360, dalniy=420, groza=420, zvyozdy=430, okovy=190, rushitel_gor=60, pov_prostranstva=60, pov_voli=60, lom_volya=60, zemletryaseniya=60, khran_gor=60)
OWN = dict(     # к общему движению у цели добавлено своё; остальное рисует critacts.js
    hero_mag_vremya=[['fx', 0, 'clock']], hero_mag_mgnoveniya=[['fx', 0, 'clock'], ['fx', 260, 'star_gold']], hero_mag_chasy=[['fx', -120, 'clock'], ['fx', 420, 'star_ice'], ['fling', 0, 'nudge', 620]],
    hero_mag_vspyat=[['fx', 0, 'clock'], ['ghosts', 0, 700], ['fx', 300, 'star_viol']], hero_mag_minuvshee=[['fx', -160, 'clock'], ['wave', 0, 'wave_gold'], ['wave', 380, 'wave_dust'], ['fx', 420, 'star_aqua'], ['fling', 380, 'back', 520], ['quake', 380, 14]],
    hero_mag_rushitel_gor=[['meteor', 0, 'rock_big'], ['fx', 0, 'shards_stone'], ['wave', 0, 'wave_dust']], hero_mag_sotryasatel=[['hail', 0, 7], ['fx', 0, 'shards_stone']],
    hero_luchnik_groza=[['rain', 0, 12], ['fx', 0, 'star_gold'], ['quake', 160, 5]], hero_luchnik_zvyozdy=[['meteor', 0, 'rock_gold'], ['fx', 0, 'star_gold'], ['fx', 90, 'burst'], ['wave', 0, 'wave_gold'], ['quake', 0, 12]],
    hero_luchnik_bystraya=[['more', 0, 1, 250]], hero_luchnik_skorostrel=[['more', 0, 3, 166]], hero_luchnik_metkiy_glaz=[['aim', -420]],
    hero_luchnik_drug_zverey=[['bird', 60, 0, -1], ['fx', 60, 'claws_bone']], hero_luchnik_sokoly=[['bird', 60, 0, -1], ['fx', 60, 'claws_bone'], ['bird', 260, 0, 1], ['fx', 260, 'claws_bone', -1]],
    hero_luchnik_nebo=[['bird', 0, 0, -1], ['fx', 0, 'claws_gold'], ['fx', 60, 'star_gold'], ['fling', 0, 'lift', 620], ['wave', 520, 'wave_dust']],
    hero_paladin_pravosudie=[['sword', 0, -26, 4], ['sword', 90, 25, 8], ['sword', 200, 0, 22], ['fx', 200, 'star_gold'], ['wave', 200, 'wave_gold'], ['quake', 200, 14]],
    hero_paladin_gnev_nebes=[['beam', -60, 620], ['fx', 0, 'star_gold'], ['wave', 0, 'wave_gold'], ['wave', 110, 'wave_dust'], ['quake', 0, 20]], hero_paladin_voskresenie=[['archangel', 0], ['fx', 0, 'star_gold'], ['beam', 0, 560]],
    hero_skelet_kosar=[['fx', 0, 'slash_red'], ['fx', 150, 'slash_red', -1], ['fx', 200, 'star_red']], hero_skelet_smert=[['fx', 0, 'slash_red'], ['fx', 120, 'slash_steel', -1], ['fx', 240, 'cross_red'], ['wave', 0, 'wave_dust'], ['fling', 0, 'lift', 640], ['quake', 240, 12]])
def move(u, m, c, t):
    S = pick('star', c, 'steel'); L = pick('slash', c, 'steel'); W = pick('wave', c, 'dust'); X = pick('cross', c, 'steel'); H = pick('shards', c, 'stone'); T = pick('twist', c, 'aqua')
    big = t == 4
    return dict(
        heave=[['fx', 0, S], ['fx', 60, H], ['snd', 0, 'stone_hit*.7']], pound=[['fx', 0, H], ['wave', 0, W], ['fling', 0, 'hop', 400], ['quake', 0, 6 + 3 * t]], whirl=[['loop', 0, T, 560], ['fx', 0, S], ['fling', 0, 'spin', 520]],
        pact=[['fx', 0, S], ['fx', 110, pick('claws', c, 'red')], ['fling', 0, 'nudge', 420]], blinkhit=[['fx', 0, L], ['fx', 90, L, -1], ['fx', 160, S]], bash=[['fx', 0, S], ['fx', 0, 'puff', 1, 0, 26], ['fling', 0, 'back', 480], ['quake', 0, 5], ['snd', 0, 'armor_hit@.7']],
        plant=[['beam', -40, 480], ['fx', 0, S], ['wave', 0, W]], ram=[['fx', 0, S], ['fx', 0, 'puff', 1, 0, 26], ['fling', 0, 'back', 520], ['quake', 0, 6], ['snd', 0, 'armor_hit@.6']], leap=[['fx', -40, L, 1, 0, 0, .25], ['fx', 0, H], ['wave', 0, W], ['quake', 0, 8 + 3 * t]],
        crosscut=[['fx', 0, X], ['fx', 90, S], ['fling', 0, 'nudge', 360], ['snd', 0, 'sword_clash@.9']], ray=[['fx', 0, L], ['beam', -20, 520], ['fx', 80, S]], lowmace=[['fx', 0, S, 1, 4, -10], ['fling', 0, 'hop', 380], ['snd', 0, 'blunt_hit@.7']],
        spin=[['fx', 0, L], ['fx', 130, L, -1], ['fx', 200, S], ['fling', 0, 'spin', 480]], rise_=[['fx', 0, pick('shards', c, 'bone')], ['wave', 0, W], ['fx', 80, S], ['fling', 0, 'hop', 420], ['quake', 0, 4 + 3 * t]],
        toss=[['fx', 0, 'shards_bone'], ['fx', 80, S]], scream=[['toll', 0, 2, TRAIL[c]], ['fx', 0, S], ['wave', 60, W]], backup=[['fx', 0, L, 1, 0, 0, -.6], ['fx', 90, S], ['fling', 0, 'hop', 420]],
        shot=[['aim', -420], ['fx', 0, S], ['fx', 70, X] if t > 2 else ['fling', 0, 'nudge', 320]] + ([['wave', 60, W], ['quake', 0, 6]] if big else []))[m]
KNOWN = 'heave pound whirl pact blinkhit bash plant ram leap crosscut ray lowmace spin rise_ toss scream backup shot'.split()
def table():
    out = {}
    for U in looks.ALL:
        u = U(); f, _ = looks.CRIT[U.id]; m = getattr(f, '__name__', ''); m = 'shot' if u.kind == 'bow' else m if m in KNOWN else 'crosscut'; c = FX[u.smear]; t = u.tier; q = dict(w=(180, 220, 260, 320, 400)[t], size=(.65, .7, .8, .9, 1.)[t], k=[list(z) for z in OWN.get(U.id) or ([] if (U.id.split('_', 2)[2:] or [''])[0] in ACT else move(u, m, c, t))])
        s = (U.id.split('_', 2)[2:] or [''])[0]
        if s in ACT: q['k'].append(['act', 0])
        if s in QUAKE: q['k'].append(['quake', 0, QUAKE[s]])
        if U.id in CRY: q['k'] += [['snd', a, r] for a, r in CRY[U.id]]
        if t < 2: q['calm'] = 1
        if any(z[0] in ('beast', 'bird') for z in q['k']): q['late'] = 420
        if u.kind == 'bow':
            q['shot'] = dict(fast=1.2 + .15 * t, trail=TRAIL[c], big=1 + .08 * t)
            if s in CAST: q['cast'] = CAST[s]
        elif U.id.startswith('hero_mag'):
            q['shot'] = dict(trail=TRAIL[c], big=1.1 + .06 * t)
            if s in CAST or s in ACT and s not in ('vremya', 'mgnoveniya', 'chasy', 'vspyat', 'minuvshee', 'zhnets'): q['cast'] = CAST.get(s, 60)
        for z in q['k']: assert z[0] not in ('fx', 'loop', 'wave') or z[2] in HAVE, (U.id, z)
        out[U.id] = q
    return out
