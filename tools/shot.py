import sys, folk, engine
from PIL import Image
br=sys.argv[1]; fr=[('idle',1),('attack_side',4),('walk',2),('skill',5)] if len(sys.argv)<4 else [tuple([x.split(':')[0],int(x.split(':')[1])]) for x in sys.argv[3].split(',')]
us=folk.BR[br]; n=11; W=Image.new('RGB',(n*96,(-(-len(us)//n))*96*len(fr)),(96,130,90))
for i,U in enumerate(us):
    u=U()
    for j,(a,f) in enumerate(fr):
        ps=engine.poses(u,a); im=engine.frame(u,ps[min(f,len(ps)-1)]).compose().crop((28,24,124,120)); W.paste(im,(i%n*96,(i//n*len(fr)+j)*96),im)
W.save(sys.argv[2])
