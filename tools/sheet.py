import sys
from PIL import Image
fs=sys.argv[2:]; ims=[Image.open(f'work/shots/{f}.png').convert('RGB') for f in fs if __import__('os').path.exists(f'work/shots/{f}.png')]
c=min(4,len(ims)); W=max(i.width for i in ims);H=max(i.height for i in ims)
s=Image.new('RGB',(W*c+4*c,(H+4)*((len(ims)+c-1)//c)),(255,0,255))
for k,i in enumerate(ims): s.paste(i,((k%c)*(W+4),(k//c)*(H+4)))
s.save(f'work/shots/{sys.argv[1]}.png')
