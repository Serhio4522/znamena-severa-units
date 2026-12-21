# Builds art/<branch>/index.html (all units, all animations, plays in a browser) and preview.gif.
import json, os, sys, base64
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
NAMES = {'idle': 'Стоит', 'walk': 'Идёт', 'attack': 'Атака', 'skill': 'Навык', 'hurt': 'Ранен', 'death': 'Смерть'}
SEQ = ['idle', 'idle', 'walk', 'walk', 'attack', 'skill', 'hurt', 'death']

def gif(branch, units, k=2, cols=6, fps=10):
    sheets = {u['id']: Image.open(os.path.join(ROOT, branch, u['id'] + '.png')) for u in units}
    metas = {u['id']: json.load(open(os.path.join(ROOT, branch, u['id'] + '.json'), encoding='utf8')) for u in units}
    seq = []
    for a in SEQ:
        n = max(metas[u['id']]['animations'][a]['frames'] for u in units)
        seq += [(a, i) for i in range(n)] + ([(a, n - 1)] * 4 if a == 'death' else [])
    rows = (len(units) + cols - 1) // cols
    frames = []
    for a, i in seq:
        im = Image.new('RGBA', (cols * 64 * k, rows * 64 * k), (236, 230, 214, 255))
        for j, u in enumerate(units):
            m = metas[u['id']]['animations'][a]
            f = min(i, m['frames'] - 1) if not m['loop'] else i % m['frames']
            fr = sheets[u['id']].crop((f * 64, m['row'] * 64, f * 64 + 64, m['row'] * 64 + 64)).resize((64 * k, 64 * k), Image.NEAREST)
            im.alpha_composite(fr, ((j % cols) * 64 * k, (j // cols) * 64 * k))
        frames.append(im.convert('P', palette=Image.ADAPTIVE))
    frames[0].save(os.path.join(ROOT, branch, 'preview.gif'), save_all=True, append_images=frames[1:], duration=int(1000 / fps), loop=0)

def html(branch, title, units):
    data = {}
    for u in units:
        data[u['id']] = {'meta': json.load(open(os.path.join(ROOT, branch, u['id'] + '.json'), encoding='utf8')),
                         'png': 'data:image/png;base64,' + base64.b64encode(open(os.path.join(ROOT, branch, u['id'] + '.png'), 'rb').read()).decode()}
    cards = ''.join(f'''<div class="u"><canvas id="c_{u['id']}" width="192" height="192"></canvas>
<div class="t"><b>{u['name']}</b> <span>тир {u['tier']} · {u['line']}</span></div>
<div class="s">Навык: {u['skill']}</div><div class="l">{u['look']}</div></div>''' for u in units)
    btns = ''.join(f'<button data-a="{a}">{n}</button>' for a, n in NAMES.items())
    page = f'''<!DOCTYPE html><html lang="ru"><head><meta charset="utf-8"><title>{title}</title>
<style>
body{{font-family:Segoe UI,Arial,sans-serif;background:#2b2530;color:#eee;margin:20px}}
h1{{font-size:22px;margin:0 0 4px}} p{{color:#bbb;margin:0 0 12px;max-width:900px}}
.bar{{margin:10px 0 16px}} button{{background:#4a3f52;color:#eee;border:1px solid #6a5a72;border-radius:4px;padding:6px 12px;margin-right:6px;cursor:pointer;font-size:14px}}
button.on{{background:#c9a040;color:#222;border-color:#e8c060}}
.g{{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}}
.u{{background:#3a3240;border-radius:8px;padding:10px}} canvas{{background:#ece6d6;image-rendering:pixelated;border-radius:4px;display:block;margin:0 auto 6px}}
.t span{{color:#c9b38a;font-size:12px}} .s{{color:#e8c060;font-size:13px;margin:2px 0}} .l{{color:#bbb;font-size:12px}}
</style></head><body>
<h1>{title}</h1>
<p>Спрайты 64×64, вид спереди с поворотом вправо, к врагу (врагов отражать по горизонтали). Каждый юнит — лист <code>id.png</code> (строки: стоит, идёт, атака, навык, ранен, смерть) и <code>id.json</code> с кадрами, скоростью и кадром удара. Здесь показано ×3. Кнопки сверху переключают анимацию у всех сразу.</p>
<div class="bar">{btns}<button data-a="all" class="on">Всё по очереди</button></div>
<div class="g">{cards}</div>
<script>
const D={json.dumps(data, ensure_ascii=False)};
const SEQ={json.dumps(SEQ)};
let mode='all', t0=performance.now();
const U=Object.entries(D).map(([id,d])=>{{const im=new Image();im.src=d.png;const c=document.getElementById('c_'+id).getContext('2d');c.imageSmoothingEnabled=false;return {{id,m:d.meta,im,c,step:0,a:'idle',f:0,next:0}}}});
document.querySelectorAll('button').forEach(b=>b.onclick=()=>{{mode=b.dataset.a;document.querySelectorAll('button').forEach(x=>x.classList.toggle('on',x===b));U.forEach(u=>{{u.step=0;u.a=mode==='all'?SEQ[0]:mode;u.f=0;u.next=0}})}});
function tick(now){{
 for(const u of U){{
  const A=u.m.animations[u.a];
  if(now>=u.next){{
   u.f++;
   if(u.f>=A.frames){{
     if(A.loop&&mode!=='all'){{u.f=0}}
     else if(mode==='all'){{ if(u.a==='death'&&u.f<A.frames+6){{}} else {{u.step=(u.step+1)%SEQ.length;u.a=SEQ[u.step];u.f=0}} }}
     else {{ u.f = u.f<A.frames+8 ? u.f : 0 }}
   }}
   u.next=now+1000/u.m.animations[u.a].fps;
  }}
  const B=u.m.animations[u.a]; const f=Math.min(u.f,B.frames-1);
  const S=u.m.frame_w; u.c.clearRect(0,0,192,192); if(u.im.complete) u.c.drawImage(u.im,f*S,B.row*S,S,S,0,0,192,192);
 }}
 requestAnimationFrame(tick);
}}
requestAnimationFrame(tick);
</script></body></html>'''
    open(os.path.join(ROOT, branch, 'index.html'), 'w', encoding='utf8').write(page)

if __name__ == '__main__':
    branch = sys.argv[1] if len(sys.argv) > 1 else 'merchant'
    title = sys.argv[2] if len(sys.argv) > 2 else 'Ветка Купца — спрайты'
    units = json.load(open(os.path.join(ROOT, branch, 'units.json'), encoding='utf8'))
    html(branch, title, units); gif(branch, units)
    print('ok')
