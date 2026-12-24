# 영상 1(오프닝) 제작진·출연 글자 스프라이트를 한글로 다시 그린다
import sys; sys.path.insert(0,'tools')
import scn,lz,simv
# (애니 번호, 채널, 첫 프레임 주소 집합|None) : [(x,y,글)]  좌표는 창 안 화면 좌표(원본 글자 왼쪽·윗줄에 맞춤)
T=[((0,0,(0xbf97,)),[(32,16,'그래픽 감독'),(32,48,'카토 키요후미')]),
   ((0,1,(0xbfe0,0xc011,0xc052,0xc093,0xc0dc)),[(128,0,'음악'),(128,32,'오가와 후미오'),(128,64,'나루케 미치코')]),
   ((2,0,(0xc125,)),[(16,0,'기획 보조'),(32,16,'시바타 테츠로'),(32,48,'카네코 아키후미'),(16,80,'서브 프로그램'),(32,96,'사사키 카츠노리')]),
   ((3,0,(0xc19e,)),[(136,16,'비주얼 디자인'),(152,48,'감수'),(152,64,'사쿠라다 이쿠에'),(152,96,'와타나베 아키토시')]),
   ((4,0,None),[(16,32,'마을 그래픽'),(32,64,'야베 켄지')]),
   ((7,0,(0xcb47,)),[(130,16,'작화 감독'),(144,48,'마키 요시히사')]),
   ((7,0,(0xcd2e,)),[(128,16,'비주얼 프로그램'),(144,48,'이와츠키 히로카즈')]),
   ((11,0,None),[(48,32,'출연'),(16,64,'케알 이노우에 카즈히코'),(16,96,'클레어 에모리 히로코')]),
   ((12,0,None),[(112,64,'마리아 타카시마 가라'),(112,96,'지토 타나카 히데유키')]),
   ((13,0,None),[(16,16,'엔야 하기모리 준코'),(16,48,'부젠 미야우치 코헤이')])]
TEXTPAL={12:3}
def width(t): return sum(6 if c==' ' else 12 for c in t)+1
def strip(t,glyph):
    """글 -> 16줄 픽셀(0,0xF 글자,0xD 오른쪽 그림자)"""
    w=(width(t)+15)//16*16; g=[[0]*w for _ in range(16)]; x=0
    for c in t:
        if c==' ': x+=6; continue
        r=glyph(c)
        for y in range(12):
            for k in range(12):
                if r[y]>>(11-k)&1: g[y+2][x+k]=15
        x+=12
    for y in range(16):
        for k in range(w-1,0,-1):
            if g[y][k]==0 and g[y][k-1]==15: g[y][k]=13
    return g
def cellbytes(g,x):
    o=b''
    for p in range(4):
        for y in range(16): o+=sum(1<<(15-k) for k in range(16) if g[y][x+k]>>p&1).to_bytes(2,'little')
    return o
class Img:
    """장면 데이터의 (종류,은행,오프셋) <-> 디스크 위치"""
    def __init__(s,D,i):
        s.D=D; s.E={'A':{},'B':{},'D':{}}; a=scn.w(0x9215+2*i)
        while scn.p[a-0x4000]!=0xff:
            e=scn.p[a-0x4000:a-0x3ff8]; o=(e[1]<<8|e[2])*2048; base=e[4]|e[5]<<8
            k='D' if e[7]==0 else 'A' if e[7]==6 and base==0xfff5 else 'B' if e[7]==6 else None
            if k:
                for j in range(e[3]*2048>>13 if not e[3]%4 else (e[3]>>2)+1): s.E[k][(0 if k=='D' else e[6])+j]=(o+j*0x2000,min(0x2000,e[3]*2048-j*0x2000))
            a+=8
    def off(s,k,bank,o):
        b,n=s.E[k][bank+(o>>13)]; assert (o&0x1fff)<n,(k,bank,hex(o)); return b+(o&0x1fff)
    def rd(s,k,bank,o,n): return bytes(s.D[s.off(k,bank,o+j)] for j in range(n))
    def wr(s,k,bank,o,d):
        for j,v in enumerate(d): s.D[s.off(k,bank,o+j)]=v
def run(D,glyph=None):
    if glyph is None: from title import plain; glyph=plain()
    I=Img(D,1); S=simv.Sim(1); M=bytearray(S.m(3)); after=[False]; SC={}
    def cb(s,part,x):
        if x[1]==0x15: after[0]=True
        if x[1] in(0xb,0x14):
            v=x[2][0]|x[2][1]<<8; s.src[v]=s.src[v]+(('A' if x[1]==0x14 else 'D' if after[0] else 'B'),)
        if x[1] in(2,4,8) and s.an and x[2]!=[0,1]:
            for n,((an,ch,fs),L) in enumerate(T):
                if s.an[0]!=an or s.an[1][ch]==0x80 or n in SC: continue
                fr={q[2]:q[3] for q in s.an[2][ch] if fs is None or q[2] in fs}
                tp=TEXTPAL.get(an,1)
                if not fr or any(not [e for e in f if e[3]&15==tp] for f in fr.values()): continue
                e0=next(iter(fr.values()))
                # 이 화면 글자 조각이 실제로 올라와 있는지(글자색만 쓰는지) 확인
                cells=[]; ok=True
                for e in e0:
                    if e[3]&15!=tp: continue
                    w=(e[3]>>8&1)+1; h=(1,2,4,4)[e[3]>>12&3]; p=e[2]>>1
                    if w==2: p&=~1
                    if h==2: p&=~2
                    if h==4: p&=~6
                    for r in range(h):
                        for c in range(w): cells.append(p+r*2+c)
                for c in cells:
                    vals={v for row in s.cell(c) for v in row}
                    if not vals<={0,12,13,14,15}: ok=False
                if not ok: continue
                SC[n]=(fr,tp,cells,dict(s.src),list(s.pos[ch]))
    S.run(cb)
    assert len(SC)==len(T),[n for n in range(len(T)) if n not in SC]
    # 조각이 어느 압축 덩어리에 속하나
    def own(src,c):
        a=c*64; best=None
        for v,(cc,bk,o,n,cn,pc,k) in src.items():
            if v<=a<v+n//2 and (best is None or pc>best[0]): best=(pc,(k,bk,o),v)
        return best[1],(a-best[2])//64,best[2]
    pool={}; use={}
    for n,(fr,tp,cells,src,pos) in SC.items():
        for c in cells: b,i,v=own(src,c); pool.setdefault(b,set()).add(i); use.setdefault(n,{})[b]=v
    blobs={b:bytearray(lz.dec(b''.join(I.rd(b[0],b[1],b[2]+j,1) for j in range(0)) or grab(I,b))[0]) for b in pool}
    # 전부 글자인 덩어리는 빈 칸까지 모두 쓴다
    for b in pool:
        N=len(blobs[b])//128
        if N<=64:
            txt=all({v for v in vals(blobs[b],c)}<={0,12,13,14,15} for c in range(N))
            if txt: pool[b]=set(range(N))
        elif N<=128 and b[0]!='D': pool[b]|={c for c in range(max(pool[b]),N) if vals(blobs[b],c)=={0}}
        for c in pool[b]: blobs[b][c*128:c*128+128]=bytes(128)
    free=[[0xbf97,0]]; free=[]
    order=sorted(SC,key=lambda n:len(use[n]))
    newf=[]
    for n in order:
        fr,tp,cells,src,pos=SC[n]; ents=[]
        for x,y,t in T[n][1]:
            g=strip(t,glyph); w=len(g[0])//16; k=0
            while k<w:
                two=w-k>=2; got=None
                for b in sorted(use[n],key=lambda b:len(pool[b])):
                    v=use[n][b]//64
                    if two: got=next((c for c in sorted(pool[b]) if (v+c)%2==0 and c+1 in pool[b]),None)
                    else:
                        c1=[c for c in sorted(pool[b]) if (c^1) not in pool[b]] or sorted(pool[b]); got=c1[0] if c1 else None
                    if got is not None: break
                if got is None and two: two=False; continue_single=True
                if got is None:
                    for b in use[n]:
                        if pool[b]: got=min(pool[b]); v=use[n][b]//64; break
                assert got is not None,('조각 부족',n,t,{b:len(pool[b]) for b in use[n]})
                m=2 if two else 1
                for j in range(m): pool[b].discard(got+j); blobs[b][(got+j)*128:(got+j)*128+128]=cellbytes(g,(k+j)*16)
                ents.append(((y+64-pos[0])&0xffff,(x+k*16+32-pos[1])&0xffff,(v+got)*2,0x80|tp|(0x100 if two else 0))); k+=m
        for f,old in fr.items():
            keep=[e for e in old if e[3]&15!=tp]; free.append([f,1+8*len(old)]); newf.append((f,ents+keep))
    # 프레임 다시 담기
    e=len(M); 
    while M[e-1]==0: e-=1
    free.append([0xa000+e+2,len(M)-e-2]); free.sort(); mg=[]
    for a,n in free:
        if mg and mg[-1][0]+mg[-1][1]==a: mg[-1][1]+=n
        else: mg.append([a,n])
    mv={}
    for f,en in sorted(newf,key=lambda q:-len(q[1])):
        d=bytes([len(en)])+b''.join(v.to_bytes(2,'little') for q in en for v in q)
        s=min((q for q in mg if q[1]>=len(d)),key=lambda q:q[1],default=None); assert s,('프레임 자리',f,len(d),mg)
        M[s[0]-0xa000:s[0]-0xa000+len(d)]=d; mv[f]=s[0]; s[0]+=len(d); s[1]-=len(d)
    # 프레임 주소표 갱신
    M0=S.m(3); w=lambda a:M0[a-0xa000]|M0[a-0x9fff]<<8; hit=set(); t2=w(0xa002)
    for an in range(15):
        fr=w(t2+an*2)
        for ch in range(5):
            f=w(fr+ch*2)
            for j in range(20):
                if not 0xa000<=f+j*2<0xdffe: break
                v=w(f+j*2)
                if v in mv and any(k[0][0]==an and k[0][1]==ch for k in T): M[f+j*2-0xa000]=mv[v]&255; M[f+j*2-0x9fff]=mv[v]>>8; hit.add(v)
    assert hit==set(mv),[hex(v) for v in set(mv)-hit]
    for bk in(3,4): I.wr('A',bk,0,M[(bk-3)*0x2000:(bk-2)*0x2000])
    for b,d in blobs.items():
        c=lz.enc(bytes(d)); r=grab(I,b); _,n=lz.dec(r)
        print('오프닝 그림',b,'압축',len(c),'/',n,'남은 조각',len(pool[b])); assert len(c)<=n; assert lz.dec(c)[0]==bytes(d)
        I.wr(*b,c)
def vals(d,c):
    t=d[c*128:c*128+128]
    r=set()
    for y in range(16):
        q=[t[p*32+y*2]|t[p*32+y*2+1]<<8 for p in range(4)]
        for x in range(16): r.add(sum((q[p]>>x&1)<<p for p in range(4)))
    return r
def grab(I,b):
    k,bk,o=b; r=bytearray()
    try:
        for j in range(0x9000): r.append(I.D[I.off(k,bk,o+j)])
    except (KeyError,AssertionError): pass
    return bytes(r)
