import json,re,glob,sys
sys.path.insert(0,'tools')
T=json.load(open('work/text.json',encoding='utf8')); U=T['U']; L={int(k):v for k,v in T['L'].items()}
TR={}
for f in sorted(glob.glob('tr/0*.txt')):
    for l in open(f,encoding='utf8'):
        l=l.rstrip('\n')
        if l: i,t=l.split('|',1); TR[int(i)]=t
def load(f):
    r=[]
    for l in open(f'tr/{f}.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if l: k,t=l.split('|',1); r.append((k,t))
    return r
KERN=load('kern'); MEMO=load('memo'); PLACE={int(k):t for k,t in load('place')}
FACE={'K':('30','케알'),'C':('31','클레어'),'B':('34','부젠'),'E':('32','엔야'),'J':('35','지토'),'G':('33','할아버지'),'H':('37','하이드 왕'),'S':('36','사라')}
def expand(t):
    """축약 -> 토큰 문자열(<fXX>,/,|)"""
    out=[]
    for pg in re.split(r'(\|)',t):
        m=re.match(r'([KCBEJGHS]):',pg)
        if m: f,n=FACE[m[1]]; pg=f'<f{f}>「{n}」/'+pg[2:]
        else:
            m=re.match(r'#([^:]+):',pg)
            if m: pg=f'<f66>「{m[1]}」/'+pg[m.end():]
            elif pg.startswith('~'): pg='<f66>'+pg[1:]
        out.append(pg)
    return ''.join(out)
