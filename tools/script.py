import sys,struct; sys.path.insert(0,'tools')
from txt import dec
from areas import d,A
ARG={8:1,9:1,0xa:2,0xb:2,0xc:3,0xd:1,0x10:2,0x11:2,0x13:0,0x14:2,0x15:2,0x16:3,0x17:4,0x18:1,0x19:1,0x1b:1,0x1c:1,0x1d:2,0x1e:2,0x20:3,0x21:3,0x24:2,0x27:1,0x29:0,0x2b:0,0x2c:4,0x2d:1,0x2e:1,0x2f:2,0x30:1,0x31:0,0x32:0,0x34:1,0x35:0,0x36:2,0x37:2,0x38:4,0x39:1}
BR={2:0,3:0,4:0,5:0,6:2,7:2,0x1a:1,0x1f:2,0x22:2,0x2a:3}
class Bad(Exception): pass
def parse(b,o,seen,strs):
    """linear+branches; raises Bad"""
    st=[o]
    def tb(v):
        if 0<=v<0x4000: st.append(v)
    while st:
        i=st.pop()
        while True:
            if i in seen: break
            if not 0<=i<len(b): raise Bad(i)
            seen.add(i); c=b[i]
            if c in(0,1):
                r=dec(b,i+1)
                if not r: raise Bad(i)
                strs[i+1]=(r[1],r[0]); i=r[1]
            elif c==0xff: break
            elif c==0x12: i=b.index(255,i+1)+1
            elif c in ARG: i+=1+ARG[c]
            elif c in BR:
                p=struct.unpack_from('<H',b,i+1+BR[c])[0]-0xa000; st.append(p); i+=3+BR[c]
            elif c==0xe: i=struct.unpack_from('<H',b,i+1)[0]-0xa000
            elif c==0xf:
                for k in range(4): tb(struct.unpack_from('<H',b,i+2+2*k)[0]-0xa000)
                break
            elif c==0x33:
                for k in range(2): tb(struct.unpack_from('<H',b,i+1+2*k)[0]-0xa000)
                break
            elif c==0x23:
                j=b.index(255,i+1); n=j-i-1; i=j+1
                for k in range(12+(n==0)):
                    r=dec(b,i)
                    if not r: raise Bad(i)
                    strs[i]=(r[1],r[0]); i=r[1]
            elif c in(0x25,0x26,0x28): break
            else: raise Bad(i)
def area(a):
    o=(a+32)*2048+0x4000; b=d[o:o+0x4000]
    S={};owner={}; seenall=set()
    cands={}
    for i in range(len(b)-1):
        v=b[i]|b[i+1]<<8
        if 0xa000<=v<0xe000: cands.setdefault(v-0xa000,[]).append(i)
    ok={}
    for c in sorted(cands):
        seen=set();s={}
        try: parse(b,c,seen,s)
        except (Bad,struct.error,ValueError,IndexError): continue
        ok[c]=(seen,s)
    return b,cands,ok
if __name__=='__main__':
    a=int(sys.argv[1]); b,c,ok=area(a)
    S={}
    for k,(seen,s) in ok.items():
        for p,(e,t) in s.items(): S.setdefault(p,[e,t,set()])[2].add(k)
    last=0
    for p in sorted(S):
        e,t,src=S[p]
        print(f'{p:04x}-{e:04x} {"OVER " if p<last else ""}{len(src)} {t[:70]}'); last=max(e,last)
