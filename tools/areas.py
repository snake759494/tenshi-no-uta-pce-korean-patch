import re
d=open('work/data.iso','rb').read()
R=re.compile(rb'\x00([\x00-\x1c].)\x20\x00\x00\x00\x00\x00([\x00-\x1c].)\x1d\x00\x00\x00\x00\x00([\x00-\x1c].)([\x01-\x20])\x00\x00\x00\x00',re.S)
A={}
for x in R.finditer(d):
    a=int.from_bytes(x[1],'big'); A[a]=(int.from_bytes(x[3],'big'),x[4][0])
if __name__=='__main__':
  for a in sorted(A):
    s,n=A[a]; blk=d[s*2048:(s+n)*2048]; e=len(blk.rstrip(b'\xff\x00'))
    t=d[(a+32)*2048+0x4000:(a+32)*2048+0xa000]
    ff=[(hex(q.start()+0x4000),q.end()-q.start()) for q in re.finditer(rb'\xff{300,}|\x00{300,}',t)]
    i=t.find(b'\x81\x40'); nm=t[0x0c:0x26].decode('cp932','replace')
    aft=d[(s+n)*2048:(a+93)*2048]
    print(a,'E4',n,'used',hex(e),repr(nm),ff,'slot rest',len(aft),'nz',sum(1 for v in aft if v))
