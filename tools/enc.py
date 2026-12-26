# 글자 번호 배정과 부호화
import sys,re; sys.path.insert(0,'tools')
from lib import *
from collections import Counter
han=lambda c:'가'<=c<='힣'
bat=lambda c:(ord(c)-0xac00)%28!=0
AREATXT={a:[expand(TR[x[2]]) for x in v] for a,v in L.items()}
def H(t): return {c for c in t if han(c)}
kset=set('은는이가을를와과')
for _,t in KERN: kset|=H(t)
mset=set()
for _,t in MEMO: mset|=H(t)
freq=Counter(c for v in AREATXT.values() for t in v for c in t if han(c))
for c in '은는이가을를와과': freq[c]+=500
for _,t in KERN: freq.update(c for c in t if han(c))
fin={re.sub('[^가-힣]','',t)[-1] for _,t in KERN if '%' not in t and re.search('[가-힣]',t)}|{'케','알','어','젠','토','야'}
kf=lambda k:int(k.split(':')[0])
FD=set('은는이가을를와과')
for k,t in KERN:
    if kf(k) not in (28,29): FD|=H(t)
BTL=kset-FD   # 전투에서만 쓰는 글자(전투 데이터 빈칸에 둔다)
key=lambda c:(freq[c],c)
isB=lambda c:bat(c) and c in fin
# 월드맵(86)의 일반 전투에 필요한 글자 WN: 전투 문장 + 월드맵 적 이름(적 번호 75까지, 33 제외)
_nm=[t for k,t in KERN if kf(k)==29 and k<'29:473']; assert len(_nm)==141 and _nm[-1]=='루키펠'
NOW=set(_nm[76:])|{_nm[33]}
WN=set()
for k,t in KERN:
    if kf(k) in (28,29) and t not in NOW: WN|=H(t)
WN&=BTL
B1=sorted([c for c in BTL if isB(c)],key=lambda c:(c in WN,)+key(c)); B2=sorted([c for c in FD if isB(c)],key=key)
N1=sorted([c for c in FD if not isB(c)],key=lambda c:(-freq[c],c)); N2=sorted([c for c in BTL if not isB(c)],key=lambda c:(c not in WN,)+key(c))
WR=[c for c in B1+N2 if c in WN]; WE=len([c for c in N2 if c not in WN])   # 전투 글꼴 안에서 이어진 구간 / 그 뒤 글자 수
B=B1+B2; THR=len(B); assert THR<256
# 구획: (글자 수, 은행, $4000 기준 주소)  F1,F2=드라이버 뒤 빈칸(음악 버퍼 제외) M=쪽지 여유 K=커널 여유
NM,NK=107,33
NFIX=84+47+NM+NK
KG=B2+N1; REST=KG[NFIX:]        # 고정 구획에 못 들어간 전역 글자는 구역 글꼴로
# 쪽지 M 은 전투 중에도 유지됨
GL=B1+KG[:NFIX]+N2
NG=len(GL); NA=341   # NG=구역 글꼴 시작 번호
# 저장(여행 일지)할 수 있는 구역. 저장·불러오기 목록은 어느 구역에서나 이 이름들을 그려야 하므로
# 이름 글자(SVX)는 모든 구역 글꼴에서 같은 번호(REST 바로 뒤)에 둔다
SVA=[272,365,458,551,644,737,830,923,1016,1109,1202,1295,1388,1667,1760,1853,2039,2132,2225,2318,2504,2597]
_sn={c for a in SVA for c in PLACE[a] if han(c)}
_st=[c for c in REST if c in _sn]; REST=[c for c in REST if c not in _sn]+_st
SVX=sorted(c for c in _sn if c in BTL or (c not in GL and c not in REST))
SV0=NG+len(REST)-len(_st); SVI={**{c:i for i,c in enumerate(GL) if c not in BTL},**{c:NG+i for i,c in enumerate(REST+SVX)}}
best=max(range(0,len(GL)-153),key=lambda s:sum(freq[c] for c in GL[s:s+154])); W0=best
# 이름표 축약 부호($80~$9F)와 뒤 바이트가 겹치는 이름 글자는 같은 무리(N1)의 다른 글자와 자리를 바꾼다
_wide=lambda i:not W0<=i<W0+154
_bad=lambda i:_wide(i) and 0x80<=0x40+i%192<0xa0
for c in sorted(_sn):
    if c in GL and c not in BTL and _bad(GL.index(c)):
        i=GL.index(c); assert c in N1; j=min((j for j,x in enumerate(GL) if x in N1 and x not in _sn and _wide(j) and not _bad(j)),key=lambda j:(abs(j-i),j))
        GL[i],GL[j]=GL[j],GL[i]
SVI={**{c:i for i,c in enumerate(GL) if c not in BTL},**{c:NG+i for i,c in enumerate(REST+SVX)}}
GI={c:i for i,c in enumerate(GL+REST)}
def onebyte(i):
    k=i-W0
    if 0<=k<90: return 0x26+k
    if 90<=k<154: return 0xa0+k-90
def areafont(a):
    """구역 글꼴 글자 순서(번호 NG부터)"""
    s=set()
    for t in AREATXT.get(a,[]): s|=H(t)
    s|=H(PLACE.get(a,''))|mset
    if a==86:   # WR 을 끝에서 WE 글자 앞에 두어 전투 글꼴($77)과 같은 주소가 되게 한다
        r=REST+SVX+sorted(s-set(GL)-set(REST)-BTL-set(SVX))+sorted((s&BTL)-WN-set(SVX)); q=len(r)-WE; assert q>=len(REST+SVX)
        return r[:q]+WR+r[q:]
    f=REST+SVX+sorted(s-set(GL)-set(REST)-BTL-set(SVX))+sorted((s&BTL)-set(SVX))
    return f
HALF={' ':0x10,'.':0x11,',':0x12,'!':0x13,'！':0x13,'?':0x14,'？':0x14,'‘':0x15,'’':0x16,':':0x17,"'":0x16}
SYM={'（':'（','(':'（',')':'）','）':'）','·':'・','－':'－','～':'～','~':'～','-':'－','×':'×','…':'…','「':'「','」':'」','　':'　','＆':'＆'}
PART={'은':2,'이':3,'을':4,'과':5}
def index(a):
    """구역 a 에서 쓰는 글자→번호"""
    ix={c:i for c,i in GI.items() if c not in BTL}; ix.update({c:NG+i for i,c in enumerate(areafont(a))}); return ix
def code(i):
    o=onebyte(i)
    if o: return bytes([o])
    return bytes([0xe0+i//192,0x40+i%192])
def enc(t,idx):
    o=b'';i=0
    while i<len(t):
        c=t[i]
        m=re.match(r'<f(..)>',t[i:])
        if m: o+=b'%f'+bytes([int(m[1],16)]); i+=5; continue
        m=re.match(r'\{(.)\}',t[i:])
        if m: o+=bytes([PART[m[1]]]); i+=3; continue
        m=re.match(r'%\d*l?[sdx]',t[i:])
        if m: o+=m[0].encode(); i+=len(m[0]); continue
        if c=='/': o+=b'\r'
        elif c in '|▼': o+=b'\x0c'
        elif c=='▽': o+=b'\x0b'
        elif c=='＿': o+=b'  '
        elif han(c): o+=code(idx[c])
        elif c in HALF: o+=bytes([HALF[c]])
        elif c in '0123456789': o+=bytes([0x82,0x4f+int(c)])
        elif c.isascii() and c.isalpha(): o+=chr(ord(c)+0xfee0).encode('cp932')
        elif c in SYM: o+=SYM[c].encode('cp932')
        elif '０'<=c<='９' or 'Ａ'<=c<='Ｚ' or 'ａ'<=c<='ｚ' or c in '２／＋': o+=c.encode('cp932')
        else: raise Exception(f'문자? {c!r} in {t!r}')
        i+=1
    return o
def width(t):
    """반칸 단위 폭"""
    t=re.sub(r'<f..>','',t); w=0
    t=re.sub(r'%\d*l?d','00000',t).replace('%s','가가가가가가'); t=re.sub(r'\{.\}','가',t)
    for c in t: w+=1 if c in HALF else 2
    return w
MAXW=44
def wrapline(s,maxw=MAXW):
    if width(s)<=maxw: return [s]
    lead=re.match(r' *',s)[0]; ws=s[len(lead):].split(' '); out=[];cur=lead+ws[0]
    for w in ws[1:]:
        if width(cur+' '+w)<=maxw: cur+=' '+w
        else: out.append(cur);cur=w
    out.append(cur)
    for x in out: assert width(x)<=maxw,(x,width(x))
    return out
def layout(t):
    """쪽/줄 자동 배치. 메시지(대사)용"""
    parts=re.split(r'([|▼▽])',t); res=''
    for k in range(0,len(parts),2):
        pg=parts[k]; end=parts[k+1] if k+1<len(parts) else ''
        m=re.match(r'((?:<f..>)?(?:「[^」]*」/)?)(.*)$',pg,re.S)
        head,body=m[1],m[2]; cap=3-(1 if '/' in head else 0)
        paras=body.split('/'); lines=[]
        for p in paras: lines+=wrapline(p)
        pages=[]
        while len(lines)>cap:
            # 문장 끝에서 끊기 우선
            best=None
            for n in range(cap,0,-1):
                if re.search(r'[.!?…]$',lines[n-1]) : best=n;break
            if best is None or len(lines)-best>3*( (len(lines)-cap+2)//3 ): 
                # 문장 단위로 다시 흐르게: 앞쪽 내용 안의 마지막 문장끝 찾기
                txt=' '.join(lines[:cap]) if len(paras)==1 else None
                cut=None
                if txt:
                    for m2 in re.finditer(r'[.!?…](?= )',txt): cut=m2.end()
                    if cut and width(txt[:cut])>=MAXW*(cap-1)*0.6:
                        rest=(txt[cut+1:]+' '+' '.join(lines[cap:])).strip()
                        a=wrapline(txt[:cut]); r=wrapline(rest)
                        need=lambda n:(n+2)//3
                        if need(len(r))<=need(len(lines)-cap): pages.append(a); lines=r; cap=3; continue
                best=cap
            pages.append(lines[:best]); lines=lines[best:]; cap=3
        pages.append(lines)
        res+=head+'▼'.join('/'.join(p) for p in pages)+end
    return res
if __name__=='__main__':
    print('전역',len(GL),'받침',THR,'창',W0,'1바이트 비율',sum(freq[c] for c in GL[W0:W0+154])/sum(freq.values()))
    n0=n1=0
    for a,v in AREATXT.items():
        for t in v:
            q=layout(t); n0+=t.count('|')+1; n1+=q.count('▼')+q.count('|')+1
    print('쪽수',n0,n1)
    for i in (0,3,36,365,1851,1979): print(layout(expand(TR[i])).replace('▼','\n▼\n').replace('|','\n|\n').replace('/','\n')); print('=====')
