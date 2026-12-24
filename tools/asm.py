# 작은 HuC6280 어셈블러 (dis.py 표 역이용)
import re,sys
sys.path.insert(0,'tools')
from dis import M
INV={}
for op,(n,m) in M.items(): INV[(n,m)]=op
LEN={'':1,'acc':1,'imm':2,'zp':2,'zpx':2,'zpy':2,'izp':2,'inx':2,'iny':2,'rel':2,'zr':3,'abs':3,'abx':3,'aby':3,'ind':3,'iax':3,'blk':7}
def asm(src,org,sym=None,limit=None):
    base=dict(sym or {}); L={}
    lines=[]
    for ln in src.split('\n'):
        ln=ln.split(';')[0].strip()
        while True:
            m=re.match(r'(\w+):\s*',ln)
            if not m: break
            lines.append(('L',m[1])); ln=ln[m.end():]
        if ln: lines.append(('I',ln))
    def ev(x,pc,final):
        x=x.strip().replace('$','0x'); x=re.sub(r'%([01]+)\b',r'0b\1',x)
        hl=None
        if x[0] in '<>': hl=x[0];x=x[1:]
        env=dict(base);env.update(L);env['pc']=pc
        try: v=eval(x,{},env)
        except NameError:
            if final: raise
            return None
        if hl=='<': v&=255
        if hl=='>': v=v>>8&255
        return v
    def one(s,pc,final):
        p=s.split(None,1); n=p[0].lower(); a=p[1].strip() if len(p)>1 else ''
        if n=='.db':
            o=[]
            for x in a.split(','): v=ev(x,pc,final); o.append((v or 0)&255)
            return bytes(o)
        if n=='.dw':
            o=b''
            for x in a.split(','): v=ev(x,pc,final) or 0; o+=bytes([v&255,v>>8&255])
            return o
        if n=='.ds': return bytes(ev(a,pc,True))
        if n in('asl','lsr','rol','ror') and a in('','a'): return bytes([INV[(n,'acc')]])
        if n in('inc','dec') and a in('','a'): return bytes([INV[(n+' a','')]])
        if a=='': return bytes([INV[(n,'')]])
        if (n,'rel') in INV:
            v=ev(a,pc,final); v=pc+2 if v is None else v; d=v-pc-2
            if final and not -128<=d<=127: raise Exception(f'분기 초과 {s} {d}')
            return bytes([INV[(n,'rel')],d&255])
        if n in('tii','tdd','tin','tia','tai'):
            o=bytes([INV[(n,'blk')]])
            for x in a.split(','): v=ev(x.replace('#',''),pc,final) or 0; o+=bytes([v&255,v>>8])
            return o
        if n in('tma','tam'): return bytes([INV[(n,'imm')],1<<ev(a.replace('#',''),pc,True)])
        if a[0]=='#': return bytes([INV[(n,'imm')],(ev(a[1:],pc,final) or 0)&255])
        m=re.match(r'\((.+)\),y$',a)
        if m: return bytes([INV[(n,'iny')],ev(m[1],pc,True)])
        m=re.match(r'\((.+),x\)$',a)
        if m: return bytes([INV[(n,'inx')],ev(m[1],pc,True)]) if n!='jmp' else None
        m=re.match(r'\((.+)\)$',a)
        if m:
            v=ev(m[1],pc,final) or 0
            return bytes([INV[(n,'ind')],v&255,v>>8]) if n=='jmp' else bytes([INV[(n,'izp')],v])
        idx=''
        m=re.match(r'(.+),([xy])$',a)
        if m: a,idx=m[1],m[2]
        v=ev(a,pc,final); z={'':'zp','x':'zpx','y':'zpy'}[idx]; w={'':'abs','x':'abx','y':'aby'}[idx]
        if v is not None and v<256 and (n,z) in INV and not re.match(r'\$00[0-9a-fA-F]{2}$',a.strip()): return bytes([INV[(n,z)],v])
        v=v or 0
        return bytes([INV[(n,w)],v&255,v>>8])
    for ps in range(3):
        pc=org;out=b'';segs=[]
        for k,s in lines:
            if k=='L': L[s]=pc
            elif s.startswith('.org'):
                segs.append((pc-len(out),out)); out=b''; pc=ev(s[4:],pc,True)
            else:
                r=one(s,pc,ps==2); out+=r; pc+=len(r)
    if limit is not None and len(out)>limit: raise Exception(f'크기 초과 {len(out)}>{limit}')
    segs.append((pc-len(out),out)); L['segs']=[x for x in segs if x[1]]
    return out,L
