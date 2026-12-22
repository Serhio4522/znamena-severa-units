"""Generate the detailed sheets, then sample the original game format."""
import anim as A,stage as S
import json,sys,os
from pathlib import Path
from PIL import Image
from concurrent.futures import ProcessPoolExecutor
FPS=dict(idle=9,walk=15,attack=10,skill=10,hurt=16,death=14,emotion=10)

def build(index):
    row=A.UNITS[index]
    uid,name,label,builder,attack,skill=row
    v=A.override(uid)
    u=A.Unit(uid,name,label,getattr(v,'build',builder),attack,skill)
    actions=S.compose(u,v,dict(attack=getattr(v,'attack',A.anim_attack)(u),skill=getattr(v,'skill',A.skill_frames)(u)))
    meta=dict(id=uid,unit=name,skill=label,frame_w=64,frame_h=64,anchor=dict(x=32,y=61),facing='right',animations={},note=S.CAST[uid][-1],weapon=attack,magic=skill)
    sheet=Image.new('RGBA',(16*64,7*64))
    legacy=Image.new('RGBA',(8*64,6*64))
    old={k:meta[k] for k in ('id','unit','skill','frame_w','frame_h','anchor','facing')}
    old['animations']={}
    for r,(a,frames) in enumerate(actions.items()):
        n=len(frames)
        fps=16 if a=='skill' and n==16 else FPS[a]
        info=dict(row=r,frames=n,fps=fps,loop=a in ('idle','walk'))
        if a=='death':info['hold_last']=True
        if a=='skill':info['effect_frame']=n//2
        if a=='attack':info['hit_frame']=3
        meta['animations'][a]=info
        gif=[]
        for i,im in enumerate(frames):
            assert im.size==(64,64)
            sheet.alpha_composite(im,(64*i,64*r))
            bg=Image.new('RGB',(64,64),'#23363d')
            bg.paste(im,(0,0),im)
            gif.append(bg.resize((192,192),Image.NEAREST))
        durations=[round(100/fps)*10]*n
        if not info['loop']:durations[-1]+=650
        gif[0].save('gif/'+uid+'_'+a+'.gif',save_all=True,append_images=gif[1:],duration=durations,loop=0)
        if r==6:continue
        _,count,speed,loop,extra=A.ROWS[r]
        old['animations'][a]=dict(row=r,frames=count,fps=speed,loop=loop,**extra)
        for i in range(count):
            j=round(i*n/count) if loop or a=='skill' else round(i*(n-1)/(count-1))
            if a=='death': j=(0,3,6,8,9,13)[i]
            legacy.alpha_composite(frames[j],(64*i,64*r))
    for root,img,data in [(Path('stage'),sheet,meta),(Path('.'),legacy,old)]:
        img.save(root/(uid+'.png'))
        (root/(uid+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=1))
    print(uid,flush=True)

if __name__=='__main__':
    os.makedirs('stage',exist_ok=True)
    os.makedirs('gif',exist_ok=True)
    with ProcessPoolExecutor(max_workers=4) as pool:
        list(pool.map(build,[i for i,row in enumerate(A.UNITS) if not sys.argv[1:] or row[0] in sys.argv[1:]]))
