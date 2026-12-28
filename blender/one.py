import sys,os
from PIL import Image,ImageDraw
d,out,n,s=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); ids=[i for i in sys.argv[5:] if os.path.exists(f'{d}/{i}.png')]; r=None
ims=[Image.open(f'{d}/{i}.png').convert('RGB') for i in ids]; h=int(s*ims[0].height/ims[0].width); W=Image.new('RGB',(n*s,-(-len(ids)//n)*h))
for k,(i,m) in enumerate(zip(ids,ims)): m=m.resize((s,h)); ImageDraw.Draw(m).text((4,4),i,fill='red'); W.paste(m,(k%n*s,k//n*h))
W.save(out)
