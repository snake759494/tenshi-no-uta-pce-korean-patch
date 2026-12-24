import sys,re; sys.path.insert(0,'tools')
from txt import dec
from lib import KERN
b=open('work/k80.bin','rb').read()
f=lambda s:(int(s.split(':')[0])-10)*2048+int(s.split(':')[1],16)
n=lambda x:f'{10+x//2048}:{x%2048:03x}'
adr=lambda x:0x4000+x if x<0x8000 else 0xc000+x-0x8000
R={}
starts={f(k) for k,_ in KERN}
for k,_ in KERN:
    x=f(k);a=adr(x);lo,hi=a&255,a>>8; r=[]
    for m in re.finditer(re.escape(bytes([lo,hi])),b):
        p=m.start(); r.append(('w',p))
    for p in [m.start() for m in re.finditer(b'\xa9'+re.escape(bytes([lo])),b)]:
        for d in (3,4,5):
            if b[p+d]==0xa9 and b[p+d+1]==hi: r.append(('i',p+1,p+d+1))
    R[x]=r
if __name__=='__main__':
    # 표 판정: 이웃 문자열을 가리키는 워드가 ±2/8/16에 있으면 표
    A={adr(x) for x in starts}
    for x,r in R.items():
        g=[]
        for q in r:
            if q[0]=='i': g.append('i'+n(q[1]))
            else:
                p=q[1]; s=[d for d in (2,-2,8,-8,16,-16,1,-1) if 0<=p+d<len(b)-1 and (b[p+d]|b[p+d+1]<<8) in A]
                g.append(('T' if s else 'w')+n(p))
        good=[z for z in g if z[0] in 'iT']
        if len(good)!=1 or True and x<0x8000 and any(z[0]=='w' for z in g): print(n(x),dec(b,x)[0][:20],g)
