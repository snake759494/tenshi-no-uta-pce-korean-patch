# 자막 원고(tr/sub.txt: @장면 / 시작초 끝초|줄/줄) -> tr/cue.txt (틱, VRAM 자리 배정)
# work/au/rec*.txt(화면이 쓰는 VRAM·틱 기록, work/rec.lua) 필요
import sys,bisect; sys.path.insert(0,'tools')
import simv
from title import width
FPS=59.826
SRCF={1:(1,2),2:(2,2),3:(3,2),4:(4,2),5:(4,3),6:(5,2),7:(6,2),8:(6,3),9:(6,4),11:(10,2),12:(12,3)}   # 장면 -> (기록 번호, 구간)
def loads(sc):
    """장면 스크립트의 그림 적재 (시작 단위, 끝 단위) 64워드"""
    R=[]
    def cb(s,p,x):
        if x[1] in(0xb,0x14): v=x[2][0]|x[2][1]<<8; n=s.src[v][3]//2; R.append((v,v//64,(v+n+63)//64))
    simv.Sim(sc).run(cb); return R
N={}
def live(sc):
    N[sc]=[]
    n,k=SRCF[sc]; s=0; U=[];L=[]
    for l in open(f'work/au/rec{n}.txt'):
        p=l.split()
        if not p: continue
        if p[0]=='C': s+=1
        elif s==k and p[0]=='U':
            u=set()
            for i,h in enumerate(p[6]):
                h=int(h,16)
                for b in range(4):
                    if h>>b&1: u.add(i*4+b)
            U.append((int(p[1]),u,int(p[2]))); N[sc].append((int(p[1]),int(p[2]),int(p[5])))
        elif s==k and p[0]=='L': L.append((int(p[1]),int(p[2],16)))
    if sc==12:   # 숨은 음성: 장면 11의 그림을 다시 씀
        B={}
        for v,a,b in loads(11): B[v]=max(B.get(v,0),b)
        return U,[(f,d//64,B.get(d,512)) for f,d in L]
    R=loads(sc); out=[]; j=0
    for f,d in L:
        while j<len(R) and R[j][0]!=d: j+=1
        if j==len(R): print('적재 짝 없음',sc,f,hex(d)); break
        out.append((f,R[j][1],R[j][2])); j+=1
    return U,out
def ticks(sc):
    n,k=SRCF[sc]; T=[]; s=0
    for l in open(f'work/au/rec{n}.txt'):
        p=l.split()
        if not p: continue
        if p[0]=='C': s+=1
        elif s==k and p[0]=='U' and (int(p[3])<=2 if not T else T[-1][1]<=int(p[3])<=T[-1][1]+int(p[1])-T[-1][0]+2): T.append((int(p[1]),int(p[3])))
    return T
def f2t(T,f):
    i=bisect.bisect_right([a for a,b in T],f)-1
    if i<0: return 1
    if i+1>=len(T): return T[i][1]+int(f-T[i][0])
    a,b=T[i],T[i+1]; return round(a[1]+(b[1]-a[1])*(f-a[0])/(b[0]-a[0]))
def dtick(T,L,fd,f0):
    """그리기 틱. 적재 중에는 틱이 멈추므로 직전 적재가 멈춘 틱보다 뒤로 잡는다"""
    t=f2t(T,fd)
    for g,a,b in L:
        if fd-60<g<=max(fd,f0-8): t=max(t,next(v for f,v in T if f>=g+3)+2)
    return t
SHORT=[False]
def free(U,L,f0,f1,last=None):
    """f0~f1 동안 아무도 안 쓰고, 뒤에 다시 적재되기 전까지 쓰이지 않는 128워드 조각 네 개"""
    bad=set()
    for f,u,_ in U:
        if f0-10<=f<=f1+10: bad|=u
    for f,a,b in L:
        if f0<f<=f1+3: bad|=set(range(a,b))
    ok=set(range(64,508))
    for f,u,_ in U:
        if f>f1:
            for c in u&ok-bad:
                if not any(f1<g<=f+30 and a<=c<b for g,a,b in L): bad.add(c)
    ok-=bad; r=[v for v in range(32,254) if v*2 in ok and v*2+1 in ok]
    # 폭 64 이하면 양 끝 칸은 빈칸이라 조각 하나를 함께 써도 됨
    return r[-4:] if len(r)>=4 else [r[-3],r[-2],r[-1],r[-3]] if len(r)==3 and SHORT[0] else None
def fit(U,L,f0,f1,pe):
    """통째로 안 되면 그림 적재 시점마다 나눠 자리를 옮긴다(적재 중에는 화면이 어두워 끊김이 안 보임)"""
    for back in(90,45,14):
        fd=max(pe+4,f0-back); vb=free(U,L,fd,f1)
        if vb: return [(f0,f1,fd,vb)]
    cut=sorted({g for g,a,b in L if f0-14<=g<f1}); R=[]; s=f0; first=True
    for g in cut+[None]:
        e=f1 if g is None else g-5
        if e-s>=30:
            fd=s if not first else max(pe+4,s-14); R.append((s,e,fd,free(U,L,fd,e)))
        if g is not None: s=g+1; first=False
    return R or [(f0,f1,f0,None)]
def main():
    S={};k=None
    for l in open('tr/sub.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if not l or l[0]=='#': continue
        if l[0]=='@': k=int(l[1:]); S[k]=[]
        else: a,t=l.split('|',1); a=a.split(); S[k].append((float(a[0]),float(a[1]),t,a[2:]))
    o=[]
    for k,v in S.items():
        o.append(f'@{k}')
        if k not in SRCF:   # 틱을 직접 적은 장면
            o+=[f'{int(a)} {int(b)} {" ".join(x)}|{t}' for a,b,t,x in v]; continue
        U,L=live(k); T=ticks(k); last=None; pe=0; print('장면',k,'최대 스프라이트',max(u[2] for u in U),'자막',len(v))
        for i,(a,b,t,x) in enumerate(v):
            if x: o.append(f'{int(a)} {int(b)} {" ".join(x)}|{t}'); continue
            SHORT[0]=max(map(width,t.split('/')))<=62
            for f0,f1,fd,vb in fit(U,L,int(a*FPS),int(b*FPS),pe):
                if vb is None: print('!! 자리 없음',k,round(f0/FPS,1),round(f1/FPS,1),t); continue
                NL=t.count('/')+1; bad=[u[0] for u in N[k] if f0-5<=u[0]<=f1+5 and u[1]+(4*NL if u[2]<=16 else 8*NL)>(31 if u[2]<=16 else 64)]
                if bad: print('!! 스프라이트 칸 부족',k,round(f0/FPS,1),round(f1/FPS,1),t,[round(x/FPS,1) for x in (bad[0],bad[-1])])
                td=dtick(T,L,fd,f0)
                if f2t(T,f1)-max(f2t(T,f0),td+8)<15: print('-- 짧은 조각 버림',k,round(f0/FPS,1),round(f1/FPS,1),t); continue
                pe=f1; o.append(f'{max(f2t(T,f0),td+8)} {f2t(T,f1)} {td} {",".join(map(str,vb))}|{t}')
    open('tr/cue.txt','w',encoding='utf8').write('\n'.join(o)+'\n')
if __name__=='__main__': main()
