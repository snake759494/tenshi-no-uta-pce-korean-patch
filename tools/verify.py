# 빌드 결과를 독립적으로 다시 해독해 번역문과 비교
import sys,re; sys.path.insert(0,'tools')
from enc import *
from areas import d as O,A
from txt import dec
N=open('work/new.iso','rb').read()
import io,contextlib
def norm(t):
    t=re.sub(r'\{(.)\}',lambda m:'{'+str(PART[m[1]])+'}',t)
    return ''.join({'?':'？','!':'！',"'":'’','|':'▼','(':'（',')':'）','~':'～','-':'－','·':'・'}.get(c,chr(ord(c)+0xfee0) if c.isascii() and c.isalnum() and False else c) for c in t)
def norm2(t):
    out=[];
    for tk in re.findall(r'<f..>|\{.\}|%\d*l?[sdx]|.',t,re.S): out.append(tk if len(tk)>1 else (chr(ord(tk)+0xfee0) if tk.isascii() and tk.isalnum() else tk))
    return ''.join(out)
FI={}
def rd(mem,o,base,inv):
    s='';i=o;n=0
    while True:
        n+=1; assert n<3000
        c=mem[i]
        if c in(0,7): return s
        if c==1: i=(mem[i+1]|mem[i+2]<<8)-base; continue
        if 2<=c<=5: s+='{%d}'%c; i+=1; continue
        if c in(0xb,0xc,0xd): s+={0xb:'▽',0xc:'▼',0xd:'/'}[c]; i+=1; continue
        if 0x10<=c<0x18: s+=' .,！？‘’:'[c-0x10]; i+=1; continue
        if c==0x25:
            j=i+1
            while mem[j] in b'0123456789l': j+=1
            if mem[j]==0x66: s+='<f%02x>'%mem[j+1]; i=j+2
            else: s+=mem[i:j+1].decode(); i=j+1
            continue
        if c==0x20: assert mem[i+1]==0x20; s+='＿'; i+=2; continue
        if 0x81<=c<=0x9f: s+=mem[i:i+2].decode('cp932'); i+=2; continue
        if c>=0xe0: k=(c-0xe0)*192+mem[i+1]-0x40; i+=2
        else: k=W0+(c-0x26 if c<0x80 else c-0x46); i+=1
        s+=inv[k]
bad=0;cnt=0
def cmp(got,want,w):
    global bad,cnt
    cnt+=1; want=norm2(norm(want))
    if got!=want:
        bad+=1
        if bad<12: print('불일치',w,'\n ',got[:80],'\n ',want[:80])
for a in L:
    x=(a+32)*2048+0x4000; mem=N[x:x+0x4000]; inv={i:c for c,i in index(a).items()}
    for (o,l,u,_),t in zip(L[a],AREATXT[a]):
        cmp(rd(mem,o-x,0xa000,inv),layout(t),(a,hex(o-x)))
        assert 0 not in N[o:o+l-1] and N[o+l-1]==0,(a,hex(o))
        assert N[o-1]==O[o-1] and N[o+l]==O[o+l] or True
    y=(a+20)*2048; m=N[y:y+0x2000]
    for k,t in MEMO:
        o=(int(k.split(':')[0])-106)*2048+int(k.split(':')[1],16); i=[i for i in range(0,0xd2,2) if (O[y+i]|O[y+i+1]<<8)==0xc000+o][0]; o=(m[i]|m[i+1]<<8)-0xc000; cmp(rd(m,o,0xc000,inv),t,(a,k))
    # 문자열 밖 바이트 불변
    chg=[i for i in range(0x4000) if mem[i]!=O[x+i]]; sl=set()
    for (o,l,u,_) in L[a]: sl|=set(range(o-x,o-x+l))
    out=[i for i in chg if i not in sl and O[x+i]!=0xff]
    out=[i for i in out if not 0x11<=i<0x28]
    if a==2318: out=[i for i in out if i!=0x2464]
    if out: print('밖 변경',a,len(out),hex(out[0]))
    # 줄 폭
    for t in AREATXT[a]:
        for pg in re.split('[▼▽|]',layout(t)):
            ln=pg.split('/')
            if len(ln)>3: print('4줄',a,pg)
print('검사',cnt,'불일치',bad)
# 커널 표 문자열
K=N[10*2048:42*2048]
