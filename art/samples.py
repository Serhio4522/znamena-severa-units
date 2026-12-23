"""Картинка-образец для чатов, которые будут рисовать спрайты:  python -B samples.py  ->  ../unit_trees_v7_sprites.png"""
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
ART = Path(__file__).resolve().parent; Z = 3; HW, HR = 62, 54
F = lambda s, b='': ImageFont.truetype(f'C:/Windows/Fonts/segoeui{b}.ttf', s)


def load(br, i):
    return Image.open(ART / br / 'sheets' / (i + '.png')).convert('RGBA'), json.loads((ART / br / 'sheets' / (i + '.json')).read_text(encoding='utf8'))


def chain(br):                                                 # самая длинная линия роста ветки
    ms = {m['id']: m for m in (json.loads(p.read_text(encoding='utf8')) for p in (ART / br / 'sheets').glob('*.json'))}
    top = max(ms.values(), key=lambda m: (m['tier'], m['id'])); out = []
    while top: out.insert(0, top['id']); top = ms.get(top['parent'])
    return out


def ground(w, h, xs, y):
    im = Image.new('RGB', (w, h), (74, 106, 80)); d = ImageDraw.Draw(im); a, b = HW / 2, HR * 2 / 3
    def hexa(x, y, f, k): d.polygon([(x, y - b), (x + a, y - b / 2), (x + a, y + b / 2), (x, y + b), (x - a, y + b / 2), (x - a, y - b / 2)], fill=f, outline=k)
    for r in range(-3, 3):
        for c in range(-1, w // HW + 2): hexa(xs[0] + c * HW + (HW / 2 if r % 2 else 0), y - 8 + r * HR, None, (58, 84, 64))
    for x in xs: hexa(x, y - 8, (78, 114, 104), (120, 170, 205))
    return im


def row(items, title, step=2 * HW, up=78, down=36):
    """items: (ветка, id, анимация, кадр, подпись)"""
    w = step * len(items) + 20; xs = [step // 2 + 10 + i * step for i in range(len(items))]; g = ground(w, up + down, xs, up)
    for x, (br, i, a, f, _) in zip(xs, items):
        s, m = load(br, i); n = m['frame']; ax, ay = m['anchor']; c = s.crop((f * n, m['anims'][a]['row'] * n, (f + 1) * n, (m['anims'][a]['row'] + 1) * n)); k = m.get('scale', 1); c = c.resize((round(n * k),) * 2, 0); g.paste(c, (round(x - ax * k), round(up - ay * k)), c)
    g = g.resize((g.width * Z, g.height * Z), 0); out = Image.new('RGB', (g.width, g.height + 88), (20, 35, 44)); out.paste(g, (0, 48)); d = ImageDraw.Draw(out); d.text((14, 6), title, font=F(26, 'b'), fill=(255, 216, 102))
    for x, it in zip(xs, items): d.text((x * Z, g.height + 52), it[4], font=F(20), fill=(243, 236, 216), anchor='ma')
    return out


if __name__ == '__main__':
    rows = []
    for br, t in (('merchant', 'Купец'), ('archer', 'Лучник'), ('skeleton', 'Скелет'), ('spirit', 'Дух'), ('sorcerer', 'Колдун'), ('giant', 'Великан (в игре растянут на четверть)')):
        ids = chain(br); rows.append(row([(br, i, 'idle', 0, load(br, i)[1]['name'] + f', тир {load(br, i)[1]["tier"]}') for i in ids], f'{t}: каждый следующий выглядит круче'))
    rows.append(row([('skeleton', 'rytsar_smerti', 'attack_side', f, t) for f, t in ((0, 'замах'), (2, 'замах до конца'), (3, 'пошёл вперёд'), (4, 'кадр 4: попадание'), (6, 'возврат'))], 'Удар вбок: рука, кисть и оружие двигаются отдельно от тела'))
    rows.append(row([('skeleton', 'rytsar_smerti', 'idle', 0, 'пустая рука висит'), ('spirit', 'prizrak', 'idle', 0, 'кружок и варежка'), ('spirit', 'dukh_khranitel', 'attack_side', 5, 'обе руки при деле'), ('spirit', 'dukh_zimy', 'idle', 2, 'снег в своей клетке'), ('skeleton', 'vechny_strazh', 'idle', 1, 'огонь на короне')], 'Руки и эффекты: так правильно'))
    rows.append(row([('spirit', 'dukh_zimy', 'attack_up', 4, 'удар вверх'), ('skeleton', 'skelet_luchnik', 'attack_side', 3, 'лук натянут'), ('skeleton', 'skelet_luchnik', 'walk', 2, 'ходьба'), ('skeleton', 'skelet', 'death', 5, 'скелет рассыпается'), ('spirit', 'prizrak', 'death', 4, 'дух тает')], 'Другие движения'))
    W = max(r.width for r in rows); S = Image.new('RGB', (W, sum(r.height + 10 for r in rows)), (20, 35, 44)); y = 0
    for r in rows: S.paste(r, (0, y)); y += r.height + 10
    S.save(ART.parent / 'unit_trees_v7_sprites.png', optimize=True); print(S.size)
