# 커널에서 설명되지 않는 바이트 변경 찾기
import sys,io,contextlib; sys.path.insert(0,'tools')
with contextlib.redirect_stdout(io.StringIO()): import build as b
O=b.KB; N=bytes(b.KW)
S=set();R=set();C=set()
for k,t in b.KERN:
    o=b.f2(k); n=b.dec(O,o)[1]-o; S|=set(range(o,o+n+1))
    for r in b.refs(o): R|={r[1],r[2]} if r[0]=='i' else {r[1],r[1]+1}
    if len(sys.argv)>1 and k in sys.argv[1:]: print(k,t,[(q[0],hex(q[1]+0x4000),hex(q[2]+0x4000) if len(q)>2 else '') for q in b.refs(o)])
for a,x in b.LB['segs']+b.cl['segs']: C|=set(range(a-0x4000,a-0x4000+len(x)))
g=[]
for i in range(65536):
    if O[i]!=N[i] and i not in S|R|C:
        if g and i-g[-1][1]<4: g[-1][1]=i
        else: g.append([i,i])
print([(hex(a+0x4000),hex(z+0x4000)) for a,z in g])
own={}
for k,t in b.KERN:
    o=b.f2(k)
    for r in b.refs(o):
        for q in r[1:]:
            if isinstance(q,int): own.setdefault(q,[]).append((k,t,r))
# 문자열 자리 안에 명령 코드처럼 쓰이는 참조가 있는지: 참조 바이트가 문자열 자리와 겹치거나 둘 이상이 공유
for q,v in own.items():
    if len(v)>1 or q in S: print('겹침',hex(q+0x4000),v)
print('즉시값 참조 간격'); 
for q,v in sorted(own.items()):
    k,t,r=v[0]
    if r[0]=='i' and q==r[1] :
        d=r[2]-r[1]
        if d!=3: print(k,t,hex(r[1]+0x4000),d,O[r[1]-1:r[2]+3].hex(' '))
print('표 참조')
rg={}
for k,t in b.KERN:
    for r in b.refs(b.f2(k)):
        if r[0]!='i':
            for i,(x,y,st) in enumerate(b.TBL):
                if x<=r[1]<y and (r[1]-x)%st==0: rg.setdefault(i,[]).append((r[1]+0x4000,k,t[:8])); break
for i,v in sorted(rg.items()):
    v.sort(); x=b.TBL[i]; print(hex(x[0]+0x4000),hex(x[1]+0x4000),x[2],len(v),[(hex(q[0]),q[2],O[q[0]-0x4000-2:q[0]-0x4000+3].hex()) for q in v[:12]] if x[2]<8 else [(hex(q[0]),q[2]) for q in v[:4]])
print('즉시값 비표준')
for q,v in sorted(own.items()):
    k,t,r=v[0]
    if r[0]=='i' and q==r[1] and r[2]-r[1]==3:
        s=O[r[1]-1:r[2]+3]
        if not(s[0]==0xa9 and s[2]==0x48 and s[3]==0xa9 and s[5]==0x48): print(k,t[:10],hex(r[1]+0x4000),s.hex(' '))
import verify as v
inv={i:c for c,i in b.GI.items()}; bad=n=0
fx=lambda a:a-0x4000 if a<0xc000 else a-0xc000+0x8000
for k,t in b.KERN:
    o=b.f2(k); w=v.norm2(v.norm(t)); rs=b.refs(o)
    ps=[(N[r[1]]|(N[r[2]] if r[0]=='i' else N[r[1]+1])<<8) for r in rs] or [o+0x4000 if o<0x8000 else o-0x8000+0xc000]
    for p in ps:
        n+=1
        if p>=0xc000: g=v.rd(N[0x8000:],p-0xc000,0xc000,inv)
        else: g=v.rd(N[:0x8000],p-0x4000,0x4000,inv)
        if g!=w: bad+=1; print('커널 불일치',k,repr(g[:40]),repr(w[:40]))
print('커널 참조',n,'불일치',bad)
