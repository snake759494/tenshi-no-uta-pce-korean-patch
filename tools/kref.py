import re,sys,json; sys.path.insert(0,'tools')
from txt import dec
b=open('work/k80.bin','rb').read()
# 모든 'A9 hi 48 A9 lo 48' 참조와 문자열
def win(off):  # 파일오프셋 -> 가능한 논리주소
    bank=off//0x2000; o=off%0x2000
    return [w*0x2000+o for w in range(2,7)]
imm={}
for m in re.finditer(rb'\xa9(.)\x48\xa9(.)\x48',b,re.S):
    imm.setdefault(m[2][0]<<8|m[1][0],[]).append(m.start())
if __name__=='__main__':
    K=[]
    for a,h in sorted(imm.items()):
        if not 0x4000<=a<0xe000: continue
        base=a-0x4000
        cands=[base] if a<0xc000 else [base+k*0x2000 for k in range(0,4)]
        out=[]
        for o in cands:
            if o>=len(b): continue
            try:
                t,e=dec(b,o)
                out.append((o,e,t))
            except Exception as ex: pass
        K.append((a,h,out))
        print(hex(a),[f'{10+x//2048}:{x%2048:03x}' for x in h],' || '.join(f'{10+o//2048}:{o%2048:03x} {t[:50]}' for o,e,t in out))
