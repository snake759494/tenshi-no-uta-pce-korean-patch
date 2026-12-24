# run.py script.lua [timeout] [iso] : Mesen testrunner(창 없음) 실행. HLE 앞에 붙임
import subprocess,sys,os,time
b=os.path.dirname(os.path.abspath(__file__)); w=os.path.dirname(b); E=os.environ
to=float(sys.argv[2]) if len(sys.argv)>2 else 60
iso=sys.argv[3] if len(sys.argv)>3 else 'work/data.iso'
os.chdir(w)
name=os.path.splitext(os.path.basename(sys.argv[1]))[0]
hdr=f'ISO="../../{iso}"\nFONT="../../work/jfont.bin"\nOUT="../../work/shots/"\n'+E.get('L','')+'\n'
ar=open("tools/area.lua").read()
full=f'work/_{name}{E.get("TAG","")}.lua'
open(full,'w',encoding='utf8').write(hdr+ar+open('tools/hle.lua',encoding='utf8').read()+open(sys.argv[1],encoding='utf8').read())
t=time.time()
p=subprocess.Popen([os.path.join(b,'emu','Mesen.exe'),'--testrunner',os.path.abspath('work/orig.cue'),os.path.abspath(full),f'--timeout={int(to)}','--debug.scriptWindow.allowIoOsAccess=true','--debug.scriptWindow.scriptTimeout=100'],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,creationflags=0x08000000)
try: o=p.communicate(timeout=to+15)[0]
except subprocess.TimeoutExpired: p.kill(); o=p.communicate()[0]; print('KILLED')
o='\n'.join(x for x in o.decode('utf8','replace').splitlines() if 'Uninit' not in x)
print(o[-int(E.get('N','6000')):],'rc',p.returncode,f'{time.time()-t:.1f}s')
os.remove(full)
