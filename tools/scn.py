# 영상 스크립트 해석: 명령 목록과 비디오 메모리 사용 범위
import sys
ISO='work/data.iso'
d=open(ISO,'rb').read(); p=d[4814*2048:4834*2048]
w=lambda a:p[a-0x4000]|p[a-0x3fff]<<8
LN={1:2,2:2,3:0,4:0,5:0,6:9,8:10,9:0,10:0,0xb:5,0xc:6,0xd:8,0xe:5,0xf:5,0x10:0,0x11:3,0x12:5,0x13:4,0x14:5,0x15:0,0x16:5,0x17:0,0x18:1,0x19:0,0x1a:0,0x1c:6,0x1d:0,0x1e:2,0x1f:2,0x20:0,0x21:0,0x22:0,0x23:3,0x24:0,0x25:0,0xc0:0,0xd0:2,0xe0:0,0xf0:0,0xf8:0,0xff:0}
def banks(i):
    'fff5 기준 0.. 과 22d0 기준 은행 내용(8KB)'
    a=w(0x9215+2*i); A={}; B={}
    while p[a-0x4000]!=0xff:
        e=p[a-0x4000:a-0x4000+8]; s=e[1]<<8|e[2]; n=e[3]; base=e[4]|e[5]<<8; k=e[6]
        b=d[s*2048:(s+n)*2048]
        if e[7]==6:
            T=A if base==0xfff5 else B
            for j in range(0,len(b),0x2000): T[k+j//0x2000]=b[j:j+0x2000]
        a+=8
    return A,B
def lz(b,o):
    n=b[o]|b[o+1]<<8; return n
def prog(i):
    A,B=banks(i); out=[]
    for part in (3,5,8,10):
        if part not in A: continue
        m=(A[part]+b'\0'*0x2000)[:0x2000]+(A.get(part+1,b'')+b'\0'*0x2000)[:0x2000]
        r=lambda a:m[a-0xa000]
        pc=r(0xa008)|r(0xa009)<<8; L=[]
        while 0xa000<=pc<0xe000:
            c=r(pc)
            if c not in LN: L.append((pc,'?%02x'%c)); break
            a=[r(pc+1+j) for j in range(LN[c])]; L.append((pc,c,a)); pc+=1+LN[c]
            if c in(0x22,0xff,0xe0,0xf8,0xf0): break
        out.append((part,L))
        if L[-1][1]!=0x22: break
    return A,B,out
def loads(i):
    A,B,P=prog(i); R=[]
    for part,L in P:
        for x in L:
            if x[1] in(0xb,0x14):
                pc,c,a=x; T=B if c==0xb else A
                b=b''.join((T.get(a[4]+j,b'')+b'\0'*0x2000)[:0x2000] for j in range(5)); n=lz(b,a[2]|a[3]<<8)
                R.append((a[0]|a[1]<<8,n//2,part,pc))
    return P,R
if __name__=='__main__':
    for i in range(12):
        P,R=loads(i); use=set()
        for v,n,_,_ in R: use|=set(range(v,v+n))
        for v in range(0,0x1000): use.add(v)
        free=[];v=0x1000
        while v<0x8000:
            if v in use: v+=1; continue
            s=v
            while v<0x8000 and v not in use: v+=1
            if v-s>=256: free.append((hex(s),v-s))
        pal=[tuple(x[2][0:1]) for _,L in P for x in L if x[1]==0x11]
        print(i,'파트',[(k,len(L),L[-1][1:]) for k,L in P],'빈곳',free,'팔레트최대',max(pal) if pal else 0,'9/A',[hex(x[1]) for _,L in P for x in L if x[1] in(0x1a,0xc0,0xd0,0x16,0x1c)][:9])
