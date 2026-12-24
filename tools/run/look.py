"""python tools/run/look.py [--big] OUT dir:cNN ... : iso + front each, 4 across (--big: 2 across, larger), no reference column (for types without a picture)"""
import sys
from PIL import Image, ImageDraw
big='--big' in sys.argv; out,*it=[a for a in sys.argv[1:] if a!='--big']; S,n=(480,2) if big else (300,4)
s=Image.new('RGB',(n*(2*S+8),(len(it)+n-1)//n*(S+16)),(10,12,16)); d=ImageDraw.Draw(s)
for i,x in enumerate(it):
    p,c=x.rsplit(':',1); im=Image.open(f'{p}/img/{c}_color.png').convert('RGB'); w=im.width//4; X,Y=i%n*(2*S+8),i//n*(S+16)
    d.text((X+4,Y+2),'/'.join((p.split('/')[0],p.split('/')[-1],c)),fill='white')
    for k in (0,1): s.paste(im.crop((k*w,0,(k+1)*w,im.height)).resize((S,S),Image.LANCZOS),(X+k*S,Y+16))
s.save(out)
