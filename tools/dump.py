import sys,json,collections,re; sys.path.insert(0,'tools')
from script import *
U={};L={}
for a in sorted(A):
    b,c,ok=area(a)
    S={}
    for k,(seen,s) in ok.items():
        for p,(e,t) in s.items(): S[p]=(e,t)
    x=(a+32)*2048+0x4000
    r=[]
    for p in sorted(S):
        e,t=S[p]; i=U.setdefault(t,len(U)); r.append((x+p,e-p,i,b[p-1]))
    L[a]=r
json.dump({'U':list(U),'L':L},open('work/text.json','w',encoding='utf8'),ensure_ascii=False)
if __name__=='__main__':
    w=collections.Counter();n=collections.Counter();sp=collections.Counter();f=collections.Counter();op=collections.Counter()
    for t in U:
        for pg in re.split('[▼▽]',t):
            m=re.match(r'<f(..)>(「[^」]*」)?',pg)
            if m: sp[m.group()]+=1
            q=re.sub('<f..>','',pg); ls=q.split('/'); n[len(ls)]+=1
            for l in ls: w[len(l)]+=1
    for a in L:
        for r in L[a]: op[r[3]]+=1
    print(len(U),sum(map(len,U)));print(sorted(w.items()));print(n);print(sp.most_common(60));print(op)
    q=[t for t in U if max(len(l) for l in re.split('[▼▽/]',re.sub('<f..>','',t)))>=25]; print(len(q),q[:8])
