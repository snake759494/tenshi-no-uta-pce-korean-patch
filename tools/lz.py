# 영상 그림 압축(1KB 고리, 플래그 MSB 먼저, 1=참조 lo,(len<<2|hi2))
def dec(b,o=0):
    n=b[o]|b[o+1]<<8; o+=2; R=bytearray(0x300)+bytearray(b'\xff'*0x100); w=0; out=bytearray(); fl=0;k=0
    while len(out)<n:
        if k==0: fl=b[o]; o+=1; k=8
        k-=1; v=b[o]; o+=1
        if fl>>k&1:
            c=b[o]; o+=1; s=(c&3)<<8|v; l=c>>2 or 256
            for _ in range(l):
                x=R[s]; s=s+1&0x3ff; R[w]=x; w=w+1&0x3ff; out.append(x)
                if len(out)>=n: break
        else: R[w]=v; w=w+1&0x3ff; out.append(v)
    return bytes(out),o
def enc(d):
    n=len(d); out=bytearray([n&255,n>>8]); H=bytes(0x300)+b'\xff'*0x100+d; base=0x400; i=0; toks=[]
    from collections import defaultdict
    idx=defaultdict(list)
    for j in range(base): idx[H[j:j+3]].append(j)
    p=base; e=len(H)
    def find(p):
        bl=0;bs=0
        for s in reversed(idx.get(H[p:p+3],())):
            if s<p-0x400+0: break
            l=3
            while l<63 and p+l<e and H[s+l]==H[p+l]: l+=1
            if l>bl: bl=l;bs=s
            if l==63: break
        return bl,bs
    while p<e:
        l,s=find(p)
        if l>=3 and l<63:
            idx[H[p:p+3]].append(p); l2,_=find(p+1); idx[H[p:p+3]].pop()
            if l2>l+1: l=0
        if l>=3:
            q=(s-base)&0x3ff; toks.append((1,q&255,l<<2|q>>8))
        else: l=1; toks.append((0,H[p]))
        for j in range(p,p+l): idx[H[j:j+3]].append(j)
        p+=l
    for k in range(0,len(toks),8):
        g=toks[k:k+8]; out.append(sum(t[0]<<(7-i) for i,t in enumerate(g)))
        for t in g: out+=bytes(t[1:])
    return bytes(out)
