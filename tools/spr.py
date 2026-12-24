# spr.py 섹터 길이섹터 출력 : 16x16 스프라이트(128바이트)로 그림
import sys
from PIL import Image
d=open('work/data.iso','rb').read(); s,n=int(sys.argv[1]),int(sys.argv[2]); b=d[s*2048:(s+n)*2048]
W=32; N=len(b)//128; im=Image.new('L',(W*17,(N+W-1)//W*17),60)
for k in range(N):
    t=b[k*128:k*128+128]
    for y in range(16):
        r=[t[p*32+y*2]|t[p*32+y*2+1]<<8 for p in range(4)]
        for x in range(16):
            v=sum((r[p]>>(15-x)&1)<<p for p in range(4)); im.putpixel((k%W*17+x,k//W*17+y),v*17)
im.save(sys.argv[3])
