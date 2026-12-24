# work/new.iso + work/orig.bin -> 한글판 bin/cue, CHD, xdelta (작업폴더 = 원본 폴더)
import sys,subprocess,os,shutil; sys.path.insert(0,'tools')
from cdsector import fix_mode1
S=(47*75+65)*2352; N='Tenshi no Uta (Korean)'
new=open('work/new.iso','rb').read(); old=open('work/data.iso','rb').read(); assert len(new)==len(old)
shutil.copy('work/orig.bin',N+'.bin'); n=0
with open(N+'.bin','r+b') as f:
    for i in range(len(new)//2048):
        a=new[i*2048:i*2048+2048]
        if a!=old[i*2048:i*2048+2048]:
            f.seek(S+i*2352); s=bytearray(f.read(2352)); assert s[15]==1 and bytes(s[16:2064])==old[i*2048:i*2048+2048]
            s[16:2064]=a; r=fix_mode1(s); s=r if r is not None else s; f.seek(S+i*2352); f.write(s); n+=1
print('바뀐 섹터',n)
open(N+'.cue','w',newline='\r\n').write(open('work/orig.cue').read().replace('orig.bin',N+'.bin'))
if os.path.exists(N+'.chd'): os.remove(N+'.chd')
r=subprocess.run([os.path.abspath('tools/chdman.exe'),'createcd','-i',N+'.cue','-o',N+'.chd','-np','3'],capture_output=True,text=True); print(r.stdout[-200:],r.stderr[-200:])
p=N+'.xdelta'
if os.path.exists(p): os.remove(p)
subprocess.run([os.path.abspath('xdelta.exe'),'-e','-0','-S','none','-s','Tenshi no Uta (Japan).chd',N+'.chd',p],check=True)
for q in(N+'.bin',N+'.chd',p): print(q,os.path.getsize(q))
