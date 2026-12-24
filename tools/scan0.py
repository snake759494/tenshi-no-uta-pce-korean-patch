import sys,re; sys.path.insert(0,'tools')
from txt import dec
from areas import d
def scan(a,b,mn=2):
    i=a; 
    while i<b:
        r=dec(d,i) if (d[i-1] in(0,0xff) or i==a) else None
        if r and r[1]-i>=mn+1 and len(re.findall('[ぁ-んァ-ン一-龥０-９Ａ-Ｚ・]',r[0]))>=mn and not re.search('[\ue000-\uf8ff]|�',r[0]) and (re.search(rb'[\x81-\x83][\x40-\xf1]|[\xa7-\xdd]{2}|[\x88-\x97][\x40-\xfc]',d[i:r[1]])):
            yield i,r[1],r[0]; i=r[1]
        else: i+=1
if __name__=='__main__':
    for i,e,t in scan(int(sys.argv[1])*2048,int(sys.argv[2])*2048): print(f'{i//2048}:{i%2048:03x} {t}')
