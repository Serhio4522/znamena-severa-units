"""«Было — стало» на странице проверки: прежние модели бойца, между которыми можно переключаться.
python -B snap.py "Прошлая" beast volk,gidra        берёт нынешний рисунок из листов (делать ДО перерисовки)
python -B snap.py "Плоская" folk pa_kochevnik HEAD  берёт рисунок из гита
Хранится в compare.json: {id бойца: [{t: название, src, mini, parts, frame, scale, anims}, ...]}, от старых к новым. У коней плоский вариант не убирать никогда."""
import sys, io, json, base64, subprocess
from pathlib import Path
from PIL import Image
ART = Path(__file__).resolve().parent; F = ART / 'compare.json'
def webp(im): b = io.BytesIO(); im.save(b, 'WEBP', lossless=True, method=4, quality=80); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
def main(title, d, ids, rev=''):
    D = json.loads(F.read_text(encoding='utf8')); D = {k: v if isinstance(v, list) else [dict(v, t='Плоская')] for k, v in D.items()}
    read = lambda p: subprocess.run(['git', 'show', f'{rev}:art/{p}'], cwd=ART, capture_output=True, check=True).stdout if rev else (ART / p).read_bytes()
    for i in ids.split(','):
        j = json.loads(read(f'{d}/sheets/{i}.json')); im = Image.open(io.BytesIO(read(f'{d}/sheets/{i}.png'))).convert('RGBA'); n = j['frame']; a = j['anims']['idle']; k = max(a['frames'], (a.get('blink') or {}).get('col', 0) + 1); y = a['row'] * n
        v = dict(t=title, anchor=j['anchor'], frame=n, scale=j['scale'], anims=j['anims'], src=webp(im), mini=webp(im.crop((0, y, k * n, y + n))), parts=webp(Image.open(io.BytesIO(read(f'{d}/parts/{i}.png'))).convert('RGBA')))
        l = D.setdefault(i, []); q = next((x for x in l if x['t'] == title), None)
        if q: l[l.index(q)] = v
        else: l.insert(0, v) if title in ('Плоская', 'Старая') else l.append(v)
    F.write_text(json.dumps(D, ensure_ascii=False, separators=(',', ':')), encoding='utf8'); print(title, len(ids.split(',')), 'бойцов, всего', F.stat().st_size >> 10, 'КБ')
if __name__ == '__main__': main(*sys.argv[1:])
