d=open('work/data.iso','rb').read()
import re,collections,math
line=''
for s in range(0,len(d),2048*16):
    b=d[s:s+2048*16]; c=collections.Counter(b); e=-sum(v/len(b)*math.log2(v/len(b)) for v in c.values())
    # sjis score
    k=len(re.findall(rb'(?:\x82[\x9f-\xf1]|\x83[\x40-\x96]){3,}',b))
    z=c[0]/len(b)
    print(f"{s//2048:5d} e{e:.1f} z{z:.2f} sj{k}",end=' | ' if (s//32768)%5!=4 else '\n')
