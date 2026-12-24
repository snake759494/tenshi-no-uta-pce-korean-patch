import json,re,sys
T=json.load(open('work/text.json',encoding='utf8'))['U']
SP={'<f30>「ケアル」/':'K:','<f31>「クレア」/':'C:','<f34>「ブゼン」/':'B:','<f32>「エンヤ」/':'E:','<f35>「ジト」/':'J:','<f33>「じっちゃん」/':'G:','<f37>「ハイド王」/':'H:','<f36>「サラ」/':'S:'}
def comp(t):
    for a,b in SP.items(): t=t.replace(a,b)
    t=re.sub('<f66>「([^」]*)」/',r'#\1:',t).replace('<f66>','~')
    t=re.sub('・{4,}','……',t).replace('・・・','…').replace('▼','|').replace('　',' ').replace('/','/')
    return t
if __name__=='__main__':
    a,n=int(sys.argv[1]),int(sys.argv[2]); c=0
    for i in range(a,len(T)):
        s=comp(T[i]); print(f'{i}|{s}'); c+=len(s)
        if c>n: break
