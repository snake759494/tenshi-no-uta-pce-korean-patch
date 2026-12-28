import sys,re,struct; sys.path.insert(0,'tools')
from enc import *
from krefs import R as KREF
from txt import dec
import kcode
from areas import d as ORG, A
from PIL import Image,ImageDraw,ImageFont
D=bytearray(ORG)
# ---------- 글꼴
from galmuri import glyph,bits,adv
def pack(r):
    o=b''
    for y in range(0,12,2): v=r[y]<<12|r[y+1]; o+=v.to_bytes(3,'big')
    return o
FONT=lambda cs:b''.join(pack(glyph(c)) for c in cs)
HG=' .,!?‘’:'       # 반 칸(6픽셀) 부호: 갈무리11, 한글과 같은 밑선
def half(n):
    r=bytearray(12); P=bits(11,HG[n]) if n else ()
    if P:
        a=min(x for x,y in P); w=max(x for x,y in P)-a+1; assert w<=6,(HG[n],w); o=min(1,6-w)
        for x,y in P: r[y]|=0x80>>(x-a+o)
    return bytes(r)
# ---------- 배치
class Pool:
    def __init__(s): s.free=[];s.done={}
    def add(s,o,n):
        if n>1: s.free.append([o,n])
    def put(s,e,adr):
        if e in s.done: return s.done[e]
        n=len(e)+1; best=None
        for f in s.free:
            sh=1 if adr(f[0])&255==0 else 0
            if f[1]>=n+sh and (best is None or f[1]<best[1]): best=f
        if best is None: return s.split(e,adr)
        sh=1 if adr(best[0])&255==0 else 0
        o=best[0]+sh; W[o:o+n]=e+b'\x07'; best[0]=o+n; best[1]-=n+sh
        if best[1]<2: s.free.remove(best)
        s.done[e]=o; return o
    def split(s,e,adr):
        # 조각난 빈칸에 나눠 담고 01 lo hi 로 잇는다
        cuts=[0];i=0
        while i<len(e):
            c=e[i]
            if c==0x25:
                j=i+1
                while e[j] in b'0123456789l': j+=1
                i=j+(2 if e[j]==0x66 else 1)
            elif c==0x20 or 0x81<=c<=0x9f or c>=0xe0: i+=2
            else: i+=1
            cuts.append(i)
        fr=sorted(s.free,key=lambda f:-f[1]); pos=0; plan=[]
        for f in fr:
            o=f[0]+(1 if adr(f[0])&255==0 else 0); room=f[1]-(o-f[0])
            if len(e)-pos+1<=room: plan.append((f,o,pos,len(e))); pos=len(e); break
            q=max([c for c in cuts if c-pos<=room-3],default=pos)
            if q-pos<3: break
            plan.append((f,o,pos,q)); pos=q
        if pos<len(e): return None
        for k,(f,o,a,b) in enumerate(plan):
            W[o:o+b-a]=e[a:b]
            if k==len(plan)-1: W[o+b-a]=7; u=b-a+1
            else: z=adr(plan[k+1][1]); W[o+b-a:o+b-a+3]=bytes([1,z&255,z>>8]); u=b-a+3
            f[1]-=o+u-f[0]; f[0]=o+u
            if f[1]<2: s.free.remove(f)
        s.done[e]=plan[0][1]; return plan[0][1]
def place(slots,pool,adr,name,keep=lambda o:False):
    """slots:[(off,len,enc)] ; W(전역 bytearray)에 기록"""
    late=[];fail=0
    for o,l,e in slots:
        for i in range(o,o+l-1): W[i]=7
        W[o+l-1]=0
        if len(e)<=l-1:
            W[o:o+len(e)]=e; s=o+len(e)+1; pool.add(s,o+l-1-s)
        else:
            if l<4: print('좁음',name,hex(o),l,e.hex()); fail+=1; continue
            late.append((o,e)); pool.add(o+3,l-4)

    for o,e in sorted(late,key=lambda x:-len(x[1])):
        p=pool.put(e,adr)
        if p is None: fail+=len(e)+1; continue
        a=adr(p); assert a&255 and a>>8
        W[o:o+3]=bytes([1,a&255,a>>8])
    if fail: print('!! 공간 부족',name,fail,'남은',sum(f[1] for f in pool.free),max([f[1] for f in pool.free],default=0))
    return fail
fails=0; RES={}
def carve(spans,n,hi=1<<20):
    """빈칸 목록에서 n바이트를 떼어 낸다(8KB 은행 경계를 넘지 않게)"""
    for sp in sorted(spans,key=lambda q:q[1]):
        o,l=sp
        if l>=n and o+n<=hi and o>>13==(o+n-1)>>13: sp[0]+=n; sp[1]-=n; return o
    raise Exception(('자리 없음',n,sorted(spans,key=lambda q:-q[1])[:4]))
# ---------- 커널
W=bytearray(ORG[10*2048:42*2048]); KB=bytes(W)
f2=lambda s:(int(s.split(':')[0])-10)*2048+int(s.split(':')[1],16)
kadr=lambda x:0x4000+x if x<0x8000 else 0xc000+x-0x8000
MOVE=['14:47d','14:4dd','14:22d','14:253','14:26d','14:283','14:297','14:2a5']
TBL=[(0x715,0x71f,2),(0x16e5,0x16f3,2),(0x1230,0x1238,2),(0x2221,0x222d,2),(0x4dc9,0x4dda,2),(0x5008,0x5012,2),(0x5655,0x5659,2),(0x596e,0x5984,2),(0x5c67,0x5c6f,2),
 (0x81bc,0x81c6,2),(0x81dc,0x81fe,2),(0x823e,0x863e,8),(0x8bab,0x8dc3,8),(0x8faf,0x987f,16),(0x9ca0,0x9cae,2)]
def refs(o):
    r=[]
    for q in KREF[o]:
        if q[0]=='i': r.append(q)
        else:
            for a,b,st in TBL:
                if a<=q[1]<b and (q[1]-a)%st==0: r.append(q)
    return r
def ngroup(x): return 0 if x<0x6000 else 1 if x<0x8000 else 2
SVC0=[57]
G=[[],[],[]]
for k,t in KERN:
    o=f2(k); G[ngroup(o)].append((k,o,4 if 0x4ff4<=o<0x5008 and o%4==0 else dec(KB,o)[1]-o,enc(t,GI)))
for gi,gr in enumerate(G):
    P=Pool(); fix=[];mvb=[]
    for k,o,n,e in gr:
        (mvb if refs(o) else fix).append((k,o,n,e))
    spans=[]
    for k,o,n,e in sorted(mvb,key=lambda z:z[1]):
        if k in MOVE: continue
        for i in range(o,o+n): W[i]=7
        if spans and spans[-1][0]+spans[-1][1]==o: spans[-1][1]+=n
        else: spans.append([o,n])
    if gi==2: spans.append([0x9fa1+1,94])
    if gi==0: RES['T']=carve(spans,40)
    if gi==0: RES['C']=carve(spans,68); RES['CN']=68
    if gi==2: RES['K']=carve(spans,18*NK)
    if gi==0: RES['S0']=[(carve(spans,n,0x4000),n) for n in SVC0]   # 저장 목록 이름표 조각($8000 쪽은 그때 안 보임)
    if gi==1: RES['S1']=[(carve(spans,64),64)]
    for o,n in spans: P.add(o,n)
    print('커널',gi,'고정',[k for k,*_ in fix],'빈칸',sum(n for o,n in spans),'필요',sum(len(e)+1 for *_,e in mvb))
    fails+=place([(o,n,e) for k,o,n,e in fix],P,kadr,f'커널{gi}')
    for k,o,n,e in sorted(mvb,key=lambda z:-len(z[3])):
        p=P.put(e,kadr)
        if p is None: print('!! 커널 이동 실패',k,len(e)); fails+=1; continue
        if W[p:p+len(e)]!=e: print('  나눔',k)
        a=kadr(p)
        for r in refs(o):
            if r[0]=='i': W[r[1]]=a&255; W[r[2]]=a>>8
            else: W[r[1]]=a&255; W[r[1]+1]=a>>8
    print('  남은',sum(f[1] for f in P.free))
F86N=len(areafont(86)); F86=0x6000-18*F86N; b1=len(B1); nf=b1+NFIX
BO=0x2000-18*len(BTL); MO=0x1250-18*NM
K=RES['K']
SEG=[(0,0x77,0x4000+BO),(b1,0x7f,0x4617),(b1+84,0x7f,0x5cac),(b1+131,0x75,0x4000+MO),(b1+131+NM,0x80+(K>>13),0x4000+(K&0x1fff)),(nf,0x77,0x4000+BO+18*b1),(NG,0x6f,0x4800),(NG,0x7a,F86)]
W[K:K+18*NK]=FONT(GL[nf-NK:nf])
PT=[onebyte(GI[c]) for c in '은는이가을를과와']
PT=[ (b-0x26+W0 if b<0x80 else b-0x46+W0) for b in PT]
seg,LB=kcode.build(THR,W0,PT,SEG,0x647d,0x622d,0x4000+RES['T'])
print('EXT',LB['EXE']-0x647d,'R1E',hex(LB['R1E']))
print({k:hex(LB[k]) for k in('R4E','R1E','R3E','EXE','OUE','MAINE')},hex(0x647d+153),hex(0x622d+135)); assert LB['R4E']<=0x7aa0 and LB['R1E']<=0x7ca5 and LB['R3E']<=0x81e6 and LB['EXE']<=0x647d+153 and LB['OUE']<=0x622d+135 and LB['MAINE']<=0x7e2f
for a,b in LB['segs']: W[a-0x4000:a-0x4000+len(b)]=b
# 상점 문장 복사($a726): 01 점프를 따라가게
from asm import asm
CP=0x4000+RES['C']
o,cl=asm(f'''
 .org $a726
 jmp cp
ce: lda T+1
 beq cr
 sta $40
 lda T
 sta $3f
cr: rts
CE1:
 .org ${CP:x}
cp: cly
 stz T+1
c1: jsr $9e09
 cmp #1
 beq cj
 cmp #7
 bne c2
 ldx T+1
 beq c2
 cla
c2: sta ($d2),y
 cmp #0
 beq cx
 iny
 bra c1
cx: jmp ce
cj: jsr $9e09
 pha
 jsr $9e09
 pha
 lda T+1
 bne cj2
 jsr $a71e
 lda $3f
 sta T
 lda $40
 sta T+1
cj2: pla
 sta $40
 pla
 dec a
 sta $3f
 bra c1

CPE:
''',0xa726,{'T':0x7ca0})
print('복사',cl['CPE']-CP); assert cl['CE1']<=0xa736 and cl['CPE']-CP<=RES['CN'] and KB[0x6726:0x6729]==bytes([0xc2,0x20,9])
for a,b in cl['segs']: W[a-0x4000:a-0x4000+len(b)]=b
# 저장·불러오기 목록의 장소 이름: 기록에 남은 이름 바이트(저장한 구역의 글자 번호·주소)를 쓰지 않고,
# 기록 속 구역 레코드(+$1F7: 00 hi lo)를 읽어 상주 이름표에서 찾는다. v1.0.2 이전 기록도 바르게 나온다.
def svname(a):
    o=b''
    for c in PLACE.get(a,'') if a in SVA else '':
        i=SVI.get(c); k=None if i is None else i-SV0
        o+=enc(c,SVI) if i is None or k<0 else bytes([0x80+k])
        assert i is None or k<32
    return o+b'\0'
assert SV0//192==(SV0+31)//192
SVD=[svname(a) for a in range(SVA[0],SVA[-1]+1,93)]; assert all(set(x[:-1]).isdisjoint({0,255}) for x in SVD)
assert all(not(0xe0<=x[i] and 0x80<=x[i+1]<0xa0) for x in SVD for i in range(len(x)-1))
bk5=lambda q:0x8000+q-0xa000
def svbuild(S,NX):
    return asm(f'''
 .org $9eba
 lda #<S
 sta $d8
 lda #>S
 sta $d9
 ldx #{SVA[0]&255}
n1: cpx $3268
 beq fd
n2: jsr NX
 bne n2
 txa
 clc
 adc #93
 tax
 bra n1
fd: clx
f1: jsr NX
 cmp #$80
 bcc f2
 cmp #$a0
 bcs f2
 adc #{(0x40+SV0%192-0x80)&255}
 pha
 lda #{0xe0+SV0//192}
 sta $3266,x
 inx
 pla
f2: sta $3266,x
 inx
 cmp #0
 bne f1
 clc
 rts
NME:
 .org ${NX:x}
nx: lda ($d8)
 cmp #$ff
 beq nj
 inc $d8
 bne nz
 inc $d9
nz: cmp #0
 rts
nj: ldy #1
 lda ($d8),y
 pha
 iny
 lda ($d8),y
 sta $d9
 pla
 sta $d8
 bra nx
NXE:
''',0x9eba,{'S':S,'NX':NX})
NX=0x4000+RES['S1'][0][0]
o,sl=svbuild(0x9fa4,NX); nme=sl['NME']; nxl=sl['NXE']-NX; assert nme<=0x9f10,hex(nme)
chunk=[(0xbfa4,92),(0xa000+nme-0x8000,0x9f10-nme),(RES['S1'][0][0]+nxl,64-nxl)]+RES['S0']   # (커널 오프셋, 길이)
cpu=lambda q:bk5(q) if q>=0xa000 else 0x4000+q
for i in range(0xbeba,0xbf10): W[i]=0xff
s=b''.join(SVD); print('이름표 자리',chunk,'필요',len(s)); S0=cpu(chunk[0][0]); assert set(KB[0xbfa4:0xc000])=={0xff}
while s:
    q,n=chunk.pop(0); m=len(s) if len(s)+3<=n else n-3; W[q:q+m]=s[:m]; s=s[m:]
    j=cpu(chunk[0][0]) if s else S0; W[q+m:q+m+3]=bytes([255,j&255,j>>8]); left=n-m-3
print('저장 목록 이름표',sum(map(len,SVD)),'코드',nme-0x9eba,nxl,'남은',left,chunk)
o,sl=svbuild(S0,NX)
for a,b in sl['segs']: q=a-0x4000 if a==NX else 0xa000+a-0x8000; W[q:q+len(b)]=b
assert KB[0xbe73:0xbe7b]==bytes.fromhex('a90f85fea90285ff'); W[0xbe74]=0xf7; W[0xbe78]=1    # +$20F(이름) 대신 +$1F7(구역 레코드)
assert KB[0xbe80:0xbe84]==bytes.fromhex('d034802f'); W[0xbe83]=0x9eba-0x9e84
assert KB[0xbea0:0xbea3]==bytes.fromhex('20ba9e'); W[0xbea0:0xbea3]=bytes.fromhex('9c0f3f')   # 이름 복사 대신 빈 이름
# 글자 타일 되돌리기 검사 AND->ORA (주소 끝이 80/00이면 이름 줄을 덮던 원본 결함)
assert W[0x3f6f:0x3f75]==bytes([0xad,0x89,0x2b,0x2d,0x8a,0x2b]); W[0x3f72]=0x0d
hx=0xa000+0x1f44; assert set(KB[hx:hx+96])=={0xff}
W[hx:hx+96]=b''.join(half(i) for i in range(8))
# 로더표: 42섹터 9개 -> 7110섹터 12개
assert W[0x2570:0x2576]==bytes([0,0,0x2a,9,0xd0,0x22])
S=7110; assert not any(ORG[S*2048:(S+12)*2048])
W[0x2571:0x2574]=bytes([S>>8,S&255,12])
DR=bytearray(ORG[42*2048:51*2048]).ljust(12*2048,b'\0'); assert not any(DR[0x4617:])
g1=FONT(GL[b1:b1+84]); g2=FONT(GL[b1+84:b1+131]); DR[0x4617:0x4617+len(g1)]=g1; DR[0x5cac:0x5cac+len(g2)]=g2; assert len(DR)==12*2048
D[S*2048:(S+12)*2048]=DR
# 전투 전용 글자: 전투 데이터 12개의 $77 끝 빈칸
bf=FONT(B1+N2); assert len(bf)==0x2000-BO
for k in range(13):
    y=(4472+12*k)*2048+0x2000; assert not any(ORG[y+BO-16:y+0x2000]),k; D[y+BO:y+0x2000]=bf
KW=W
# ---------- 구역
def slack(a,b):
    m=re.search(rb'\xff+$',bytes(b)); 
    return m.start() if m else len(b)
stat=[]
TOWN={272,365,458,551,644,923,1016,1109,1202,1295,1667,1760,2318,2969}   # 조우표가 빈 구역
for a in sorted(L):
    x=(a+32)*2048+0x4000; W=bytearray(ORG[x:x+0x4000]); fo=areafont(a); idx=index(a)
    slots=[(o-x,l,enc(layout(t),idx)) for (o,l,u,_),t in zip(L[a],AREATXT[a])]
    if a==2318: assert W[0x2463:0x2466]==b'\xff\x81\x75'; W[0x2464]=0   # 원본 결함: 왕에게 다시 말 걸면 글 명령(00) 없이 문장 한가운데로 뛴다
    if a in PLACE:
        t=PLACE[a]; w=width(t); po=0x11 if dec(ORG,x+0x11) else 0x12; n=dec(ORG,x+po)[1]-x-po
        if w<=20: t=' '*((20-w)//2)+t+' '*(20-w-(20-w)//2)
        slots.append((po,n,enc(t,idx)))
    if a==86: assert dec(ORG,x+0xb7)[1]-x==0xc5,hex(dec(ORG,x+0xb7)[1]-x); slots.append((0xb7,14,enc(' '*8+'필드',idx)))   # 기본 이름 アウトフィールド
    P=Pool()
    if a==86: s0,s1=0x1243,0x2000-18*F86N; assert s1>=s0,("월드맵 글꼴 넘침",hex(s1))
    else: s0=slack(a,W)+2; s1=0x4000
    if s1-s0>4: P.add(s0,s1-s0)
    fails+=place(slots,P,lambda o:0xa000+o,f'구역{a}')
    f=FONT(fo); assert len(fo)<=NA,(a,len(fo))
    if a==86: W[0x2000-len(f):0x2000]=f
    D[x:x+0x4000]=W
    if a!=86:
        e4=A[a][0]; assert e4+32<=a+93+0; D[(e4+29)*2048:(e4+29)*2048+len(f)]=f
        if len(fo)+len(BTL)<=NA+0: D[(e4+32)*2048-len(bf):(e4+32)*2048]=bf   # 일반 조우 전투용
        else: assert a in TOWN,a
    # 메모
    y=(a+20)*2048; W=bytearray(ORG[y:y+0x1250]); assert W==ORG[106*2048:106*2048+0x1250],a
    q=0xd2; W[q]=0; W[q+1:MO]=b'\0'*(MO-q-1); ptr={0xc000+(int(k.split(':')[0])-106)*2048+int(k.split(':')[1],16):enc(t,idx) for k,t in MEMO}
    q+=1; hit=0
    for i in range(0,0xd2,2):
        p=W[i]|W[i+1]<<8; e=ptr.get(p)
        if e is None: W[i],W[i+1]=0xd2,0xc0; continue
        if (q&255)==0: q+=1
        W[i],W[i+1]=q&255,0xc0+(q>>8); W[q:q+len(e)+1]=e+b'\0'; q+=len(e)+1; hit+=1
    assert hit==len(MEMO) and q<=MO,(a,hit,q,MO)
    W[MO:0x1250]=FONT(GL[b1+131:b1+131+NM]); D[y:y+0x1250]=W
    stat.append((a,len(fo),sum(f[1] for f in P.free)))
# 구역 레코드 E4 길이 -> 32 (모든 사본)
import areas; c=0
for m in areas.R.finditer(bytes(ORG)):
    D[m.start(4)]=32; c+=1
for m in areas.R.finditer(bytes(KW)): KW[m.start(4)]=32
D[10*2048:42*2048]=KW
print('레코드',c,'실패',fails); print(stat)
if __name__=='__main__':
    import mini,gfx,names,title
    mini.run(D,ORG,glyph); open('work/pre.iso','wb').write(D); gfx.run(D,glyph); names.run(D); title.run(D,ORG,glyph)
    open('work/new.iso','wb').write(D)
