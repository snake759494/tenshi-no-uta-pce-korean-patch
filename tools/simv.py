# 영상 스크립트를 따라 VRAM/스프라이트/배경을 재현해 정지 화면을 만든다
import sys; sys.path.insert(0,'tools')
import scn,lz
from PIL import Image
Z=b'\0'*0x2000
class Sim:
    def __init__(s,i,iso=None):
        if iso: scn.d=open(iso,'rb').read()
        s.i=i; s.A,s.B,s.P=scn.prog(i); s.V=bytearray(0x10000); s.bat=[0x100]*4096; s.pal=[0]*512; s.pos=[[0,0] for _ in range(5)]; s.an=None; s.scr=[0,0]; s.src={}
        a=scn.w(0x9215+2*i); s.ad={}
        while scn.p[a-0x4000]!=0xff:
            e=scn.p[a-0x4000:a-0x3ff8]; o=e[1]<<8|e[2]; b=scn.d[o*2048:(o+e[3])*2048]
            if e[7]==1: v=(e[4]|e[5]<<8)*2; s.V[v:v+len(b)]=b
            if e[7]==0:
                for j in range(0,len(b),0x2000): s.ad[j//0x2000]=b[j:j+0x2000]
            a+=8
    def m(s,part): return b''.join((s.A.get(part+j,b'')+Z)[:0x2000] for j in range(2))
    def frames(s,M,idx):
        w=lambda a:M[(a-0xa000)&0x3fff]|M[(a-0x9fff)&0x3fff]<<8
        an=w(w(0xa000)+idx*2); fr=w(w(0xa002)+idx*2); R=[]
        for ch in range(5):
            c=w(an+ch*2); f=w(fr+ch*2); n=min(M[(c-0xa000)&0x3fff],40); L=[]
            for k in range(n):
                q=M[c-0xa000+1+k*4:c-0xa000+5+k*4]
                if len(q)<4: break
                g=w(f+q[0]*2); cnt=min(M[(g-0xa000)&0x3fff],64); L.append((q[0],q[1],g,[tuple(w(g+1+j*8+2*z) for z in range(4)) for j in range(cnt)]))
            R.append(L)
        return R
    def run(s,cb):
        for part,L in s.P:
            M=s.m(part)
            w=lambda a:M[a-0xa000]|M[a-0x9fff]<<8
            for x in L:
                pc,c,a=x
                if c in(0xb,0x14):
                    T=s.B if c==0xb else s.A; b=b''.join((T.get(a[4]+j,b'')+Z)[:0x2000] for j in range(8)); o=a[2]|a[3]<<8
                    d,e=lz.dec(b,o); v=(a[0]|a[1]<<8)*2; d=d[:0x10000-v]; s.V[v:v+len(d)]=d; s.src[(a[0]|a[1]<<8)]=(c,a[4],o,len(d),e-o,pc)
                elif c==0x15: s.B={**s.B,**s.ad}
                elif c==0x0e:
                    da=a[0]|a[1]<<8; ds=a[2]|a[3]<<8; h=a[4]
                    v=(ds>>4)|(h<<12)
                    for y in range(16):
                        for xx in range(16): s.bat[(da+y*64+xx)&4095]=v&0xffff; v+=1
                elif c==1:
                    t=w(0xa004); t=w(t+a[0]*2); k=a[1]; W,H,st={1:(32,32,0),2:(32,32,0x400),3:(16,16,0),4:(16,16,0),5:(16,32,0)}.get(k,(64,8,0))
                elif c==0x0f: s.pos[a[0]]=[a[1]|a[2]<<8,a[3]|a[4]<<8]
                elif c==0x0c: s.an=(a[0],a[1:],s.frames(M,a[0]))
                elif c==0x10: s.an=None
                elif c==0x11:
                    t=w(0xa00a); q=w(t+a[1]*2); r=w(t+a[2]*2)
                    for k in range(a[0]): s.pal[k]=w(q+k*2); s.pal[256+k]=w(r+k*2)
                elif c==0x13: s.scr=[a[0]|a[1]<<8,a[2]|a[3]<<8]
                cb(s,part,x)
    def cell(s,p):
        t=s.V[p*128:p*128+128]; o=[]
        if len(t)<128: return [[0]*16]*16
        for y in range(16):
            r=[t[q*32+y*2]|t[q*32+y*2+1]<<8 for q in range(4)]; o.append([sum((r[q]>>(15-x)&1)<<q for q in range(4)) for x in range(16)])
        return o
    def rgb(s,c): return ((c>>3&7)*36,(c>>6&7)*36,(c&7)*36)
    def draw(s,im,ents,ch):
        for y,x,p,a in reversed(ents):
            y=(y+s.pos[ch][0]&1023)-64; x=(x+s.pos[ch][1]&1023)-32; w=(a>>8&1)+1; h=(1,2,4,4)[a>>12&3]; p>>=1
            if w==2: p&=~1
            if h==2: p&=~2
            if h==4: p&=~6
            for r in range(h):
                for c in range(w):
                    g=s.cell(p+r*2+c)
                    for yy in range(16):
                        for xx in range(16):
                            v=g[yy][xx]
                            if v:
                                X=x+(w*16-1-(c*16+xx) if a&0x800 else c*16+xx); Y=y+(h*16-1-(r*16+yy) if a&0x8000 else r*16+yy)
                                if 0<=X<im.width and 0<=Y<im.height: im.putpixel((X,Y),s.rgb(s.pal[256+(a&15)*16+v]))
if __name__=='__main__':
    i=int(sys.argv[1]); out=[]
    def cb(s,part,x):
        if x[1]==0x0c:
            for ch in range(5):
                for f in s.an[2][ch]:
                    if x[2][1+ch]!=0x80: out.append((x[0],ch,f[0],f[2],len(f[3]),list(s.pos)))
        if x[1] in(4,) and s.an:
            for ch in range(5):
                L=s.an[2][ch]
                if L and L[0][3]:
                    im=Image.new('RGB',(256,240),(60,0,60)); s.draw(im,L[0][3],ch); res.append((f'{x[0]:x} c{ch} an{s.an[0]} {s.an[1][ch]:x} n{len(L)}',im))
    res=[]; S=Sim(i); S.run(cb)
    from PIL import ImageDraw
    n=len(res); C=6; W=Image.new('RGB',(C*200,(n+C-1)//C*160)); q=ImageDraw.Draw(W)
    for k,(t,im) in enumerate(res): W.paste(im.crop((0,56,256,200)).resize((198,112)),(k%C*200,k//C*160+12)); q.text((k%C*200,k//C*160),t,(255,255,255))
    W.save('work/shots/sim.png'); print(n)
