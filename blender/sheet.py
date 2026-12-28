import sys,glob,os
from PIL import Image,ImageDraw
d,out,ids=sys.argv[1],sys.argv[2],sys.argv[3:]
ims=[(i,f) for i in ids for f in sorted(glob.glob(f'{d}/{i}_*.png'))]; n=int(os.environ.get('C',8)); s=int(os.environ.get('Z',230)); W=Image.new('RGB',(n*s,-(-len(ims)//n)*s))
for k,(i,f) in enumerate(ims): m=Image.open(f).convert('RGB').resize((s,s)); ImageDraw.Draw(m).text((4,4),i,fill='yellow'); W.paste(m,(k%n*s,k//n*s))
W.save(out)
