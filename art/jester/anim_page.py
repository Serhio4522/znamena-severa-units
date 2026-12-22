import json, os, sys, html
from PIL import Image
sys.path.insert(0, os.path.dirname(__file__))
import anim
out = sys.argv[1]
metas = [json.load(open(f'{out}/{u[0]}.json')) for u in anim.UNITS]
E = html.escape
cards = ''.join(f'<div class="u"><canvas id="c_{m["id"]}" width="192" height="192"></canvas><b>{E(m["unit"])}</b>'
                f'<span>Навык: {E(m["skill"])}</span></div>' for m in metas)
data = json.dumps({m['id']: m for m in metas}, ensure_ascii=False)
page = f'''<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><title>Ветка Шута: анимации</title><style>
body{{font:14px system-ui,sans-serif;background:#26302a;color:#eee;margin:20px}} h1{{margin:0 0 4px;font-size:22px}} p{{color:#bbb;margin:0 0 10px;max-width:950px}}
button{{background:#3c4a40;color:#eee;border:1px solid #5d7062;border-radius:4px;padding:6px 12px;margin:0 6px 12px 0;cursor:pointer}} button.on{{background:#e0b84a;color:#222}}
.g{{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:10px}} .u{{background:#33403a;border-radius:8px;padding:8px;display:flex;flex-direction:column;align-items:center}}
canvas{{background:#4A6B3A;image-rendering:pixelated;border-radius:4px;margin-bottom:4px}} .u span{{color:#d9c48a;font-size:12px}}
</style></head><body><h1>Ветка Шута: анимации юнитов</h1>
<p>29 юнитов, тот же формат, что у ветки Купца: лист <code>id.png</code> из кадров 64×64, строки «стоит, идёт, атака, навык, ранен, смерть», описание в <code>id.json</code>. Кнопки переключают анимацию, «Всё подряд» крутит их по очереди.</p>
<div>{"".join(f'<button data-a="{a}">{t}</button>' for a, t in [("all","Всё подряд"),("idle","Стоит"),("walk","Идёт"),("attack","Атака"),("skill","Навык"),("hurt","Ранен"),("death","Смерть")])}</div>
<div class="g">{cards}</div>
<script>
const META={data};
const ORDER=["idle","idle","walk","walk","attack","skill","hurt","death"];
let mode="all";
const units=Object.values(META).map(m=>{{const img=new Image();img.src=m.id+".png";const cx=document.getElementById("c_"+m.id).getContext("2d");cx.imageSmoothingEnabled=false;return {{m,img,cx,step:0,anim:"idle",f:0,t:0}}}});
function reset(){{units.forEach(u=>{{u.step=0;u.anim=mode==="all"?ORDER[0]:mode;u.f=0;u.t=0}})}}
document.querySelectorAll("button").forEach(b=>{{b.onclick=()=>{{mode=b.dataset.a;document.querySelectorAll("button").forEach(x=>x.classList.toggle("on",x===b));reset()}};if(b.dataset.a==="all")b.classList.add("on")}});
function tick(now){{
  for(const u of units){{
    const A=u.m.animations[u.anim];
    if(now>=u.t){{
      u.f++;
      if(u.f>=A.frames){{
        if(mode==="all"){{ if(u.anim==="death"&&u.f<A.frames+6){{}} else {{u.step=(u.step+1)%ORDER.length;u.anim=ORDER[u.step];u.f=0}} }}
        else if(A.loop) u.f=0; else if(u.f>A.frames+6) u.f=0;
      }}
      u.t=now+1000/u.m.animations[u.anim].fps;
    }}
    const B=u.m.animations[u.anim], f=Math.min(u.f,B.frames-1);
    u.cx.clearRect(0,0,192,192); if(u.img.complete) u.cx.drawImage(u.img,f*64,B.row*64,64,64,0,0,192,192);
  }}
  requestAnimationFrame(tick);
}}
requestAnimationFrame(tick);
</script></body></html>'''
open(f'{out}/index.html', 'w').write(page)
# one preview gif: every unit plays all six animations in turn
seq = [('idle', 4), ('idle', 4), ('walk', 6), ('attack', 6), ('skill', 8), ('hurt', 3), ('death', 6), ('death', 0)]
sheets = {m['id']: Image.open(f'{out}/{m["id"]}.png') for m in metas}
order = []
for a, n in seq:
    m0 = metas[0]['animations'][a]
    order += [(a, i) for i in range(m0['frames'])]
order += [('death', 5)] * 4
cols = 6; rows = (len(metas) + cols - 1) // cols; S = 128
frames = []
for a, i in order:
    fr = Image.new('RGB', (cols * S, rows * S), (74, 107, 58))
    for k, m in enumerate(metas):
        A = m['animations'][a]; i2 = min(i, A['frames'] - 1)
        cell = sheets[m['id']].crop((i2 * 64, A['row'] * 64, i2 * 64 + 64, A['row'] * 64 + 64)).resize((S, S), Image.NEAREST)
        fr.paste(cell, ((k % cols) * S, (k // cols) * S), cell)
    frames.append(fr)
frames[0].save(f'{out}/preview.gif', save_all=True, append_images=frames[1:], duration=110, loop=0)
open(f'{out}/README.md', 'w').write('''# Ветка Шута: анимации (пиксель-арт)

29 юнитов ветки Шута: Уличный шут и линии Насмешника, Фокусника и Карманника.
Формат тот же, что у ветки Купца (`art/merchant/`), чтобы игра читала их одинаково.

- `index.html`: все юниты со всеми анимациями, кнопки сверху переключают анимацию.
- `preview.gif`: то же одной картинкой.
- `<id>.png`: лист кадров юнита. Кадр 64×64, фон прозрачный.
- `<id>.json`: где какая анимация лежит на листе.
- `gif/`: каждая анимация отдельной GIF, увеличена ×3.

Строки листа: 0 стоит (4 кадра), 1 идёт (6), 2 атака (6, урон на кадре `hit_frame` 3), 3 навык (8, эффект на кадре `effect_frame` 4), 4 ранен (3), 5 смерть (6, последний кадр держится).
Юнит смотрит вправо, на врага; врагов отражать по горизонтали. `anchor` (x 32, y 61) — точка между ступнями, её ставят в центр гекса.

Атаки: кто держит предмет, бросает его (карты, мячи, торт, ножи, кунаи, огонь, петарды). У кого рука пустая, в атаке выхватывает кинжал.
Навык показан эффектом своего умения: двойники у иллюзионистов, вихрь ножей у Шторма, конус огня у Огнеглотателя, сальто у Канатоходца и так далее.

Пересборка: `python anim.py <папка>`, затем `python anim_page.py <папка>` (нужны pxkit.py и файлы веток рядом).
''')
print('ok', len(frames), 'frames')
