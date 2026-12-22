"""Rebuild the local, offline theatre. Run bake.py first."""
import anim, json,sys
from PIL import Image
from pathlib import Path
meta=[json.loads(Path('stage/'+u[0]+'.json').read_text()) for u in anim.UNITS]
Path('index.html').write_text(Path('theatre.html').read_text().replace('__META__',json.dumps(meta,ensure_ascii=False)))
if '--standalone' in sys.argv:
    import base64
    atlas={m['id']:'data:image/png;base64,'+base64.b64encode(Path('stage/'+m['id']+'.png').read_bytes()).decode() for m in meta}
    page=Path('index.html').read_text().replace('const data=', 'const atlas='+json.dumps(atlas)+';const data=')
    Path('Jester.html').write_text(page.replace("img.src='stage/'+m.id+'.png'", "img.src=atlas[m.id]"))
if '--page' in sys.argv: sys.exit()
sheets=[Image.open('stage/'+m['id']+'.png') for m in meta]
frames=[]
durations=[]
for name,info in meta[0]['animations'].items():
    n=max(m['animations'][name]['frames'] for m in meta)
    for i in range(n):
        bg=Image.new('RGB',(384,320),'#23363d')
        for k,m in enumerate(meta):
            row=m['animations'][name]
            x,y=int(i*row['frames']/n)*64,row['row']*64
            cell=sheets[k].crop((x,y,x+64,y+64))
            bg.paste(cell,(64*(k%6),64*(k//6)),cell)
        frames.append(bg.resize((768,640),Image.NEAREST))
        durations.append(round(100/(16 if name=='skill' else info['fps']))*10+(650 if name=='death' and i==n-1 else 0))
frames[0].save('preview.gif',save_all=True,append_images=frames[1:],duration=durations,loop=0)
