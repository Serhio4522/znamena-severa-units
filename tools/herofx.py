"""Складывает записанные на странице «Тест способностей» эффекты героев и критов в data/herofx.bin.   python -B tools/herofx.py <папка с rec_*.png>
Запись: каждый кадр рисунка — список команд (картинка, линия, пятно…), места отсчитаны от ног того, кто бьёт. Играет их scripts/hero.gd."""
import sys, json, glob, gzip, array, math
from pathlib import Path
GAME = Path(__file__).resolve().parent.parent; D = Path(sys.argv[1]); R = {}
for p in sorted(D.glob('rec_[0-9]*.png')): R.update(json.loads(p.read_text(encoding='utf8'))['R'])
S = json.loads((D / 'rec_names.png').read_text(encoding='utf8')); HW, HR = 62, 54
ALLY = {'oath', 'rescue', 'mend', 'skin', 'gift', 'fort'}; LINE = {'arrowline', 'sunray', 'firebird', 'spikes'}
GO = dict(whirl=(62, 0), blink=(186, 108), wall=(124, 0), banner=(62, 0), golem=(62, 0), raiseally=(124, 0), ghost=(124, 0), stepback=(-124, 0), falcon=(62, 0), thorns=(62, 0), steady=(124, 0), traceless=(124, 0), skirm=(124, 0)); GO['raise'] = (124, 0)
OLD = ('Каменная кожа|', 'Каменные шипы|', 'Каменный голем|', 'Каменный исполин|')  # способности, которых больше нет
DROP = {'gravity', 'strike', 'gale', 'forks', 'cloud', 'tempest', 'tear', 'wave', 'steady', 'prey_', 'skirm', 'traceless', 'gates', 'charge', 'watch', 'eagle', 'carry', 'wolves', 'leech', 'coldblade', 'verdict', 'smite', 'glory', 'payback', 'souls', 'command', 'bonemail', 'tide'}


def walk(f):
    """команды кадра: (номер, где лежат точки)"""
    i = 0
    while i < len(f):
        o = int(f[i]); n = {1: 10, 2: 14, 3: 13, 6: 10, 7: 10, 8: 9}.get(o) or (5 + 2 * int(f[i + 4]) if o == 4 else 4 + 2 * int(f[i + 3])); yield i, o, n; i += n


def spots(f):
    for i, o, n in walk(f):
        if o in (1, 2):
            m = PR.get(S[int(f[i + 1])]); w, h = (m['w'] - 2 * m['x'], m['h'] - 2 * m['y']) if m else (0, 0); yield f[i + 7] + (f[i + 3] * w + f[i + 5] * h) / 2, f[i + 8] + (f[i + 4] * w + f[i + 6] * h) / 2
        elif o == 3: yield f[i + 7] + f[i + 9], f[i + 8] + f[i + 10]
        elif o in (4, 5): k = i + (5 if o == 4 else 4); q = f[k:i + n]; yield sum(q[::2]) / (len(q) // 2), sum(q[1::2]) / (len(q) // 2)
        elif o == 6: yield f[i + 4], f[i + 5]
        elif o in (7, 8): z = 7 if o == 7 else 5; yield f[i + z], f[i + z + 1]


PR = {**json.loads((GAME / 'data' / 'fx.json').read_text(encoding='utf8')), **json.loads((GAME / 'data' / 'props.json').read_text(encoding='utf8'))}
out = bytearray(); idx = {}; lost = set(); drop = 0
for key, r in R.items():
    pw = r['pw']
    if pw in DROP or key.startswith(OLD): continue
    side = key.startswith(('Клятва щита', 'Возложение рук'))  # их союзник стоял справа вплотную
    G = (62, 0) if side else (-124, 0) if pw in ALLY else GO.get(pw) or tuple(r['G']); g2 = G[0] ** 2 + G[1] ** 2; far = g2 > 500 ** 2; E = []
    for e in r['e']:
        u = []; fr = e['f']
        for f in fr:
            l = list(spots(f))
            for i, o, n in walk(f):
                if o in (1, 2) and S[int(f[i + 1])] not in PR: lost.add(S[int(f[i + 1])])
            if l: x = sum(a for a, _ in l) / len(l); y = sum(b for _, b in l) / len(l); u.append((x * G[0] + (y + 26) * G[1]) / g2 if not far else 0); at = (x, y)
        if not u: continue
        a, b = min(u), max(u); m = sum(u) / len(u); near = math.hypot(at[0] - G[0], at[1] + 26 - G[1]) < 34
        if key == 'crit:ce_magistr_ordena|0' and e['t'] >= 0: kind = m = 1      # крест, столбы и плиты стоят под врагом
        elif pw == 'whirl': kind = 3 if near and b - a < .3 else 0
        elif far: kind = 0
        elif pw in LINE: kind = 4 if b - a > .5 or any(int(f[i]) == 4 for f in fr[:3] for i, o, n in walk(f)) else 5 if m > .25 else 0
        else: kind = 2 if b - a > .3 else 1 if m > .45 else 0
        n = [sum(1 for _ in walk(f)) for f in fr]
        if e['t'] > 2300 and not key.startswith('crit') or pw in ('blink', 'avenge', 'stepback') and e['t'] > 900 and e['ms'] < 520 and len(n) > 3 and max(n) == 1 and pw != 'stepback': drop += 1; continue
        E.append((e, kind, clamp := max(0, min(1, m))))
    A = array.array('f', [len(E), G[0], G[1], -1 if pw in ALLY and not side else 1])
    for e, kind, m in E: A.extend([e['t'], e['ms'], e['y'], kind, m, len(e['f'])]); A.extend([len(f) for f in e['f']]); [A.extend(f) for f in e['f']]
    b = gzip.compress(A.tobytes(), 9, mtime=0); idx[key] = [len(out), len(b), len(A) * 4, [q for q in r['ev'] if q[1] in ('air', 'fling') and q[4] == 1] if key.startswith('crit') else r['ev']]; out += b
(GAME / 'data' / 'herofx.bin').write_bytes(out); (GAME / 'data' / 'herofx.json').write_text(json.dumps(dict(names=S, at=idx), ensure_ascii=False, separators=(',', ':')), encoding='utf8')
print('записей', len(idx), 'КБ', len(out) // 1024, 'без картинки', sorted(lost)[:20], 'убрано хвостов', drop)
