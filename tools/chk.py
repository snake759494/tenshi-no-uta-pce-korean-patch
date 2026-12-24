import json,re,glob,sys; sys.path.insert(0,'tools')
from show import comp
T=json.load(open('work/text.json',encoding='utf8'))['U']; R={}
for f in sorted(glob.glob('tr/0*.txt')):
    for l in open(f,encoding='utf8'):
        l=l.rstrip('\n')
        if not l: continue
        i,t=l.split('|',1); i=int(i); assert i not in R,i; R[i]=t
print(len(R),[i for i in range(len(T)) if i not in R])
for i,t in R.items():
    o=comp(T[i]); 
    for p in (r'<f..>','%[a-z]+','^[KCBEJGHS]:|(?<=[|])[KCBEJGHS]:','~','#'):
        a=re.findall(p,o);b=re.findall(p,t)
        if len(a)!=len(b) or (p[0]!='#' and a!=b): print(i,p,a,b)
    if o.count('|')!=t.count('|'): print(i,'pages',o.count('|'),t.count('|'))
    if re.search('[ぁ-んァ-ヶ一-龥]',re.sub('[ー・＿]','',t)): print(i,'jp',t[:60])
    if o.endswith('|')!=t.endswith('|'): print(i,'end')
import collections
c=collections.Counter(ch for t in R.values() for ch in t if '가'<=ch<='힣'); print(len(c),c.most_common(60)); print(sorted({ch for t in R.values() for ch in t if not '가'<=ch<='힣'}))
