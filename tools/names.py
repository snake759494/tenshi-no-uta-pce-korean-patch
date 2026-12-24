# 영상 11(성우 소개) 배경 그림의 손글씨 이름을 한글로 다시 그린다 (배경 16색 타일, 단색 바탕)
import sys; sys.path.insert(0,'tools')
import lz,simv,gfx
import galmuri
# 장면 순서 : [(원본 글자 범위 x0,y0,x1,y1, [세로줄…], 굵기, 가로쓰기)]
N=[[((86,1,122,127),['타카시마 가라'],'eb',0)],
   [((4,1,39,124),['이노우에 카즈히코'],'eb',0)],
   [((96,12,122,82),['타나카'],'eb',0),((3,56,30,123),['히데유키'],'eb',0)],
   [((4,13,48,124),['에모리 히로코'],'eb',0)],
   [((1,1,35,127),['하기모리 준코'],'eb',0),((95,5,126,122),['텔레넷 전화','언니'],'b',2)],
   [((94,1,126,127),['미야우치 코헤이'],'eb',0)],
   [((2,0,48,19),['제가'],'b',1),((6,20,34,54),['후'],'eb',0),((93,15,119,43),['지'],'eb',0),((102,42,127,75),['입니다'],'b',3)]]
# 글자와 맞닿은 그림(지팡이 별, 손가락)은 떼어 놓고 센다
STOP={4:(26,55,90,75),6:(4,51,36,70)}
def get(b,bat):
    """덩어리 타일 -> 128x128 색 번호"""
    g=[[0]*128 for _ in range(128)]
    for r in range(16):
        for c in range(16):
            t=b[(bat(r,c))*32:][:32]
            for y in range(8):
                for x in range(8):
                    g[r*8+y][c*8+x]=sum((t[(16*(p>>1))+y*2+(p&1)]>>(7-x)&1)<<p for p in range(4))
    return g
def put(b,bat,g):
    for r in range(16):
        for c in range(16):
            o=bat(r,c)*32
            for y in range(8):
                for p in range(4): b[o+16*(p>>1)+y*2+(p&1)]=sum((g[r*8+y][c*8+x]>>p&1)<<(7-x) for x in range(8))
def comp(g,bg,st0=(0,0,0,0)):
    seen=[[int(st0[0]<=x<st0[2] and st0[1]<=y<st0[3]) for x in range(128)] for y in range(128)]; R=[]
    for y in range(128):
        for x in range(128):
            if seen[y][x] or g[y][x]==bg: continue
            st=[(x,y)]; seen[y][x]=1; P=[]
            while st:
                a,b=st.pop(); P.append((a,b))
                for i in(-1,0,1):
                    for j in(-1,0,1):
                        u,v=a+i,b+j
                        if 0<=u<128 and 0<=v<128 and not seen[v][u] and g[v][u]!=bg: seen[v][u]=1; st.append((u,v))
            R.append(P)
    return R
def run(D,show=None):
    I=gfx.Img(D,11); L=[]
    def cb(s,part,x):
        if x[1]==0xc: L.append((dict(s.src),list(s.bat),bytes(s.V[0x2000:0x6000]),list(s.pal)))
    simv.Sim(11).run(cb)
    for n,(src,bt,V,pal) in enumerate(L[:7]):
        (c,bk,o,_,cn,_),=src.values(); r=gfx.grab(I,('B',bk,o)); b,m=lz.dec(r); b=bytearray(b); assert bytes(b)==V and m==cn
        bat=lambda r,c:(bt[r*64+c]&0xfff)-0x100
        g=get(b,bat); from collections import Counter
        bg=Counter(v for row in g for v in row[:]).most_common(1)[0][0]; C=comp(g,bg,STOP.get(n,(0,0,0,0)))
        for (x0,y0,x1,y1),T,w,mode in N[n]:
            K=[P for P in C if all(x0<=a<x1 and y0<=q<y1 for a,q in P)]; K0=[P for P in C if P not in K and sum(x0<=a<x1 and y0<=q<y1 for a,q in P)>20]
            cnt=Counter(g[q][a] for P in K for a,q in P); X=[a for P in K for a,q in P]; Y=[q for P in K for a,q in P]
            fill=cnt.most_common(2); 
            bx=(min(X),min(Y),max(X)+1,max(Y)+1)
            if show: print(n,T,'바탕',bg,'색',cnt.most_common(4),'글자범위',bx,'겹친 그림',[(len(P),min(a for a,q in P),min(q for a,q in P),max(a for a,q in P),max(q for a,q in P)) for P in K0])
            # 안쪽 색: 네 이웃이 모두 글자인 화소가 많은 쪽
            S={p for P in K for p in P}; inn=Counter(g[q][a] for a,q in S if all((a+i,q+j) in S for i,j in((1,0),(-1,0),(0,1),(0,-1)))); edge=Counter(g[q][a] for a,q in S if not all((a+i,q+j) in S for i,j in((1,0),(-1,0),(0,1),(0,-1))))
            fc=inn.most_common(1)[0][0] if inn else cnt.most_common(1)[0][0]; ec=edge.most_common(1)[0][0]; outl=ec!=fc
            if mode: fc=cnt.most_common(1)[0][0]; outl=False
            for a,q in S: g[q][a]=bg
            bx=(1,bx[1],27,bx[3]) if n==4 and mode==0 else bx
            W=bx[2]-bx[0]; H=bx[3]-bx[1]; e=1 if outl else 0; on=set()
            def stamp(k,c,x,y):   # 갈무리 원래 크기 그대로
                for a,q in galmuri.bits(k,c): on.add((int(x)+a,int(y)+q))
            if mode==3:
                for i,ch in enumerate(T[0]): stamp(7,ch,103+i*8,46)
            elif mode==1:
                x=bx[0]+(W-15*len(T[0]))//2
                for i,ch in enumerate(T[0]): stamp(14,ch,x+i*15,bx[1]+(H-14)//2)
            else:
                nc=len(T); cw=W//nc; k=11 if mode==2 else 14; S=galmuri.SZ[k][1]
                sp=S//2-1; n_=max(len(t.replace(' ',''))*S+(t.count(' ')*sp if nc==1 else t.count(' ')*S) for t in T); m_=max(len(t.replace(' ','')) for t in T)
                pit=S+min(4 if k==14 else 1,max(0,(H-n_)//m_))      # 글자 간격만 조절
                for i,t in enumerate(T):
                    h=len(t.replace(' ',''))*pit-(pit-S)-1+t.count(' ')*(sp if nc==1 else pit)
                    y=bx[1]+((H-h)//2 if nc==1 else 0 if i==0 else H-h)
                    kx=bx[0]+(nc-1-i if mode==2 and nc==2 else i)*cw+(cw-S)//2
                    for c in t:
                        if c==' ': y+=sp if nc==1 else pit; continue
                        stamp(k,c,kx,y); y+=pit
            if outl:
                for a,q in on:
                    for i in(-1,0,1):
                        for j in(-1,0,1):
                            if 0<=a+i<128 and 0<=q+j<128 and (a+i,q+j) not in on and g[q+j][a+i]==bg: g[q+j][a+i]=ec
            for a,q in on:
                if 0<=a<128 and 0<=q<128: g[q][a]=fc
        put(b,bat,g); z=lz.enc(bytes(b)); assert lz.dec(z)[0]==bytes(b) and len(z)<=cn,(n,len(z),cn); I.wr('B',bk,o,z); print('성우 그림',n,len(z),'/',cn)
if __name__=='__main__':
    D=bytearray(open('work/pre.iso','rb').read()); run(D,1); open('work/n.iso','wb').write(D)
