import sys; sys.path.insert(0,'tools')
from areas import d,A
K='wo'
import struct
k=d[20480:20480+0xb000]
KT=k[0x3c37:0x3c37+2*56]
def dec(b,o,lim=2000):
    """return (text,end) or None"""
    s='';i=o
    while i<o+lim and i<len(b):
        c=b[i]
        if c==0: return s,i+1
        if c==0x0d: s+='/';i+=1
        elif c==0x0c: s+='▼';i+=1
        elif c==0x0b: s+='▽';i+=1
        elif 0x28<=c<=0x7a: s+=bytes([0x82,c+0x77]).decode('cp932','replace');i+=1
        elif 0xa7<=c<=0xdd: s+=bytes(KT[2*(c-0xa7):2*(c-0xa7)+2]).decode('cp932','replace');i+=1
        elif c in(0xde,0xdf): s+='゛゜'[c-0xde];i+=1   # 원본 오타(반각 탁점): 1202 구역 ハーテ゛ィー
        elif c==0x20 and b[i+1]==0x20: s+='＿';i+=2
        elif c==0x25:
            j=i+1
            while j<len(b) and chr(b[j]) in '0123456789l': j+=1
            if j>=len(b): return None
            if b[j]==0x66: s+=f'<f{b[j+1]:02x}>'; i=j+2
            elif b[j] in b'sdx': s+='%'+b[i+1:j+1].decode(); i=j+1
            else: return None
        elif 0x81<=c<=0x9f or 0xe0<=c<=0xea:
            if i+1>=len(b): return None
            try: t=b[i:i+2].decode('cp932')
            except: return None
            s+=t;i+=2
        else: return None
    return None
if __name__=='__main__':
    print(KT.decode('cp932'))
    a=int(sys.argv[1]); o=(a+32)*2048+0x4000; b=d[o:o+0x4000]
    print([hex(x) for x in struct.unpack('<8H',b[:16])])
    ptr={}
    for i in range(0,0x4000-1):
        v=b[i]|b[i+1]<<8
        if 0xa000<=v<0xe000: ptr.setdefault(v-0xa000,[]).append(i)
    i=0
    import re
    while i<0x3f00:
        r=dec(b,i)
        if r and len(r[0])>=2 and (i==0 or i in ptr) :
            print(f'{i:04x}-{r[1]:04x} p{[hex(q) for q in ptr.get(i,[])][:4]} {r[0]}'); i=r[1]
        else: i+=1
