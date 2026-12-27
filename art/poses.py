"""python -B poses.py out.png масштаб движения id[,id]: кадры бойца в ряд. Движения через запятую: idle1 (один кадр стойки), attack_side, attack_up, crit, crit_up, kick, skill"""
import sys; from pathlib import Path
ART=Path(__file__).resolve().parent; sys.path[:0]=[str(ART),str(ART/'hero')]
import branch, engine, importlib; engine.crits(); from PIL import Image, ImageDraw
from concurrent.futures import ThreadPoolExecutor
def find(i):
    for m in ('looks','folk','assassins','sorcerers','skeletons','spirits','trappers','archers','beasts','jesters2'):
        try: M=importlib.import_module(m)
        except ImportError: continue
        for U in M.ALL:
            if U.id==i: global BR; BR=next((b for b in branch.FRAME if branch.MOD[b]==m),''); return U()
    raise SystemExit('нет '+i)
BR=''
def FR(u,p): return branch.FRAME.get(BR,engine.frame)(u,p)
def PS(u,a): return branch.poses(BR,u,a) if BR else engine.poses(u,a)
def fix(i): return i if '_' in i and i.split('_')[0] in('hero','ce','kr','op','pa','sp') else i
def main():
    out,sc,an,*ids=sys.argv[1:]; sc=float(sc); ids=[j for i in ids for j in i.split(',')]
    def one(i):
        u=find(i); r=[]
        for a in an.split(','):
            if a=='idle1': r.append([FR(u,PS(u,'idle')[1]).compose()])
            else: r.append([FR(u,p).compose() for p in PS(u,a)])
        return r
    R=[(i,x) for i in ids for x in one(i)]
    if an=='idle1':
        c=min(8,len(R)); W=Image.new('RGB',(c*110,((len(R)-1)//c+1)*126),(74,96,70)); g=ImageDraw.Draw(W)
        for k,(i,x) in enumerate(R): im=x[0].crop((20,2,130,120)); W.paste(im,(k%c*110,k//c*126),im); g.text((k%c*110+2,k//c*126+114),i.replace('hero_','')[:18],fill='white')
    else:
        n=max(len(x) for _,x in R); W=Image.new('RGB',(n*130,len(R)*134),(74,96,70))
        for k,(i,x) in enumerate(R):
            for j,im in enumerate(x): im=im.crop((10,0,150,128)); W.paste(im,(j*130-5,k*134),im)
    W.resize((int(W.width*sc),int(W.height*sc)),0).save(out)
main()
