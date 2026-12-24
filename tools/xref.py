import sys
b=open('work/k80.bin','rb').read()
for t in sys.argv[1:]:
    v=int(t,16); r=[]
    for i in range(len(b)-2):
        if b[i] in(0x20,0x4c) and b[i+1]|b[i+2]<<8==v: r.append(('jsr ' if b[i]==0x20 else 'jmp ')+(hex(0x4000+i) if i<0xa000 else f'{0x80+(i>>13):x}:{i&0x1fff:04x}'))
    print(t,r)
