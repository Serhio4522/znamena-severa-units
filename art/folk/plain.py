"""Критический удар — это красивый удар, а не ещё одна способность. Этот файл последним проходит по таблице критов (страница и игра берут её отсюда):
у ближнего боя, стрелков и метателей остаются след оружия у бойца, одна вспышка у врага и толчок врага. Никого не призывает, ничего с неба не падает, земля не вздымается.
Клетку поднимают только те, кто в QUAKE. Звери — лишь те, что сидят у хозяина на модели: PETS. Маги и колдуны не упрощаются, у них отдельный разговор."""
import importlib
QUAKE = dict(hero_mag_rushitel_gor=10, kostyanoy_titan=8, kr_stenolom=6)
BLUNT = ('kr_kuznets kr_podmastere kr_oruzheynik kr_master_oruzheynik kr_bronnik kr_vyshibala kr_bogatyr kr_molotoboets kr_shchitolom kr_stenolom op_tyuremshchik op_bastion op_shchitnik op_taranshchik ce_poslushnik ce_khramovnik ce_paladin ce_zashchitnik_very ce_magistr_ordena ce_lekar ce_zvonar ce_nabatchik '
         'grobokopatel skelet_voin kostyanoy_latnik kostyanaya_gruda kostyanoy_golem kostyanoy_koloss kostyanoy_titan buynyy_dukh neupokoennyy').split()
_ = lambda w, *k, **q: dict(w=w, k=[list(z) for z in k], **q)
# свои правила: зверь срывается с плеча хозяина, огонь инквизиции, голос и колокол
OWN = dict(
    eger=_(260, ['bird', 0, 3, -1], ['fx', 0, 'claws_bone'], ['fx', 60, 'star_steel'], ['fling', 0, 'nudge', 340], ['snd', -420, 'owl'], ['snd', 0, 'claw_hit+flesh_hit*.6'], cast=470, size=.8, calm=1),
    pa_khozyain_chudovishch=_(200, ['drake', 0], ['fx', 40, 'star_fire'], ['fx', 120, 'burst'], ['burn', 60], late=560, size=.8),
    pa_dressirovshchik=_(160, ['bird', 0, 0, -1], ['fx', 0, 'claws_gold'], ['fx', 60, 'star_steel'], late=460, size=.75),
    pa_pugach=_(220, ['bird', 60, 0, -1], ['fx', 60, 'claws_bone'], shot=dict(trail='f0dcb0'), size=.8),
    pa_yastrebnik=_(260, ['bird', 40, 1, -1], ['fx', 40, 'claws_gold'], ['fx', 110, 'star_gold'], shot=dict(trail='ffd45a', big=1.2), size=.85),
    ce_inkvizitor=_(260, ['fx', 0, 'star_fire'], ['fx', 60, 'fire_m', 1, 0, 14], ['burn', 60], ['fling', 0, 'nudge', 360], ['snd', 0, 'fire_hit@.8'], size=.85),
    ce_velikiy_inkvizitor=_(320, ['holy', -200, 'firecross', 700, 0, .55], ['fx', 0, 'star_fire'], ['burn', 60], ['fling', 0, 'nudge', 420], ['snd', -160, 'fire_hit*.8'], ['snd', 0, 'fire_hit@.7+gold_hit*.5@.7'], cast=260, size=.8),
    ce_svyatitel=_(300, ['beam', -20, 520], ['fx', 0, 'star_gold'], ['fling', 0, 'nudge', 380], ['snd', 0, 'gold_hit@.8+armor_hit*.4@1.2'], cast=260, size=.8),
    ce_master_kolokolov=_(280, ['toll', 0, 2], ['fx', 0, 'star_gold'], ['fling', 0, 'nudge', 420], ['snd', 0, 'gold_heavy@.6']),
    ce_regent_khora=_(280, ['toll', 0, 2], ['fx', 0, 'star_gold'], ['snd', 0, 'gold_hit@.9'], ['snd', 130, 'gold_hit*.8@1.13']),
    ce_travnik=_(220, ['spores', 40], ['fx', 0, 'puff'], ['fling', 0, 'nudge', 420], ['snd', 0, 'potions*.8+blunt_hit'], size=.9),
)
HUE = {'steel': 'steel', 'gold': 'gold', 'red': 'red', 'aqua': 'aqua', 'viol': 'viol', 'ice': 'ice', 'soul': 'soul', 'green': 'green', 'fire': 'fire', 'bone': 'steel', 'dust': 'steel', 'stone': 'steel'}
STAR = dict(green='soul')
def hue(q):
    """каким цветом светился прежний удар: первая вспышка или росчерк"""
    for z in q['k']:
        if z[0] in ('fx', 'loop'):
            c = z[2].split('_')[-1]
            if z[2] == 'venom': return 'green'
            if c in HUE: return HUE[c]
    return 'steel'
def kinds():
    out = {}
    for m in ('looks', 'folk', 'assassins', 'sorcerers', 'skeletons', 'spirits', 'trappers', 'archers', 'beasts', 'units', 'giants', 'bosses', 'elders', 'mammoths', 'gods'):
        for U in importlib.import_module(m).ALL: u = U(); out.setdefault(U.id, (u.kind, u.tier, m, getattr(getattr(u, 'wpn', None), 'how', ''), getattr(u, 'smear', 'steel')))
    return out
SMEAR = dict(volt='ice', aqua='aqua', viol='viol', lime='green', ecto='soul', soul='soul', ice='ice', glow='gold', dawnc='gold', sand='gold', amber='gold', ruby='red', flame='fire')
def calm(T):
    K = kinds(); out = {}
    for i, q in T.items():
        kind, tier, mod, how, sm = K.get(i, ('magic', 4, '', '', '')); q = dict(q); T4 = tier > 3
        if i in OWN: q = OWN[i]
        elif kind != 'magic' and not (i in ('hero_luchnik_volchiy', 'hero_luchnik_staya')):      # у этих двоих волки стоят рядом на поле, они и кусают
            c = SMEAR.get(sm, 'steel') if i.startswith('hero_') else hue(q); S = 'star_' + STAR.get(c, c); far = kind in ('bow', 'xbow', 'throw')
            blunt = i in BLUNT or how == 'smash' or kind in ('beat', 'punch'); k = []
            if kind == 'beat': k.append(['toll', 0, 1 + (tier > 2), dict(gold='ffe28a', soul='9cf4b8', aqua='7df0dc').get(c, 'ffe28a')])
            k.append(['fx', 0, S])      # след самого оружия уже нарисован у бойца, у врага одна вспышка
            if blunt or kind == 'thrust' and T4: k.append(['fx', 0, 'puff', 1, 0, 26])
            if c == 'fire': k.append(['burn', 60])
            k.append(['fling', 0, 'back' if T4 and not far else 'nudge', 420 if T4 else 340])
            snd = [z for z in q['k'] if z[0] == 'snd' and -300 <= z[1] <= 160]; k += snd[:3]
            n = dict(w=min(q.get('w', 220), 240 + 25 * T4), size=(.62, .68, .76, .84, .92)[max(0, min(4, tier))], k=k)
            if tier < 2: n['calm'] = 1
            if 0 < q.get('push', 1) <= 2 and 'push' in q: n['push'] = q['push']
            if far: n['shot'] = dict({z: v for z, v in q.get('shot', {}).items() if z in ('trail', 'fast')}, big=1.1 + .06 * tier, **({'flat': 1} if kind != 'throw' else {})); n['shot'].setdefault('trail', 'fff0b0')
            if q.get('rock'): n['shot']['big'] = 1.3 + .03 * tier      # великан бросает камень побольше
            if kind in ('bow', 'xbow') or q.get('way'): n['way'] = 1      # стреляет тем же движением, что и всегда: лук сразу смотрит на цель, стрела никуда не заворачивает
            q = n
        q['k'] = [z for z in q['k'] if z[0] != 'quake'] + ([['quake', 0, QUAKE[i]]] if i in QUAKE else [])
        out[i] = q
    return out
