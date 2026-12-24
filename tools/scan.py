import re,sys
d=open('work/data.iso','rb').read()
# SJIS runs
P=re.compile(rb'(?:[\x81-\x84\x88-\x9f\xe0-\xea][\x40-\x7e\x80-\xfc]){2,}')
kana=re.compile(rb'[\x82][\x9f-\xf1]|\x83[\x40-\x96]|\x81[\x40-\x5b]')
def scan(a,b):
    for m in P.finditer(d,a,b):
        s=m.group()
        try:t=s.decode('cp932')
        except: continue
        if len(kana.findall(s))>=1: yield m.start(),t
if __name__=='__main__':
    a,b=int(sys.argv[1]),int(sys.argv[2])
    for o,t in scan(a*2048,b*2048): print(f'{o//2048}:{o%2048:03x} {t}')
