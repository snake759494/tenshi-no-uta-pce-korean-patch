import json,re,glob,sys
sys.path.insert(0,'tools')
T=json.load(open('work/text.json',encoding='utf8')); U=T['U']; L={int(k):v for k,v in T['L'].items()}
TR={}
for f in sorted(glob.glob('tr/0*.txt')):
    for l in open(f,encoding='utf8'):
        l=l.rstrip('\n')
        if l: i,t=l.split('|',1); TR[int(i)]=t
# text.json 의 해석기(script.py)가 놓친 문장: 장면 전환 명령 0x25·0x26 뒤, 해석이 막힌 갈래, 참조가 없는 문장.
# tr/extra.txt = 구역:오프셋|번역. 번호는 기존 번호를 밀지 않도록 맨 뒤에 붙인다
def _extra():
    from areas import d; from txt import dec
    for l in open('tr/extra.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if not l: continue
        k,t=l.split('|',1); a,o=k.split(':'); a=int(a); x=(a+32)*2048+0x4000+int(o,16); r=dec(d,x); i=len(U)
        assert r and all(x>=q[0]+q[1] or r[1]<=q[0] for q in L[a]),k
        U.append(r[0]); TR[i]=t; L[a].append([x,r[1]-x,i,d[x-1]]); L[a].sort()
_extra()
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
