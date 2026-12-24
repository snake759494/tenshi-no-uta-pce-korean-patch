import sys
RAW='work/orig.bin'
START=(47*75+65)-0   # frame of track2 index01 in bin
def rd(path=RAW):
    f=open(path,'rb'); f.seek(START*2352); n=7480-224
    d=f.read(n*2352); return b''.join(d[i*2352+16:i*2352+2064] for i in range(n)), d
if __name__=='__main__':
    u,r=rd(); print(r[:16].hex(), r[-2352:-2336].hex()); open('work/data.iso','wb').write(u); print(len(u))
