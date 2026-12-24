import re
def rows(p):
    r=[]
    for m in re.finditer(rb'\xa9(.)\x8d\x8b\x25\xa9(.)\x8d\x8c\x25\xa9(.)\x85\xd8\xa9(.)\x85\xd9.{19}\x20(\xd4\x85|\xd8\x86)',p,re.S):
        a=m[3][0]|m[4][0]<<8; o=a-0x4000; n=p[o]
        r.append((m.start()+0x4000,m[1][0],m[2][0],a,n,p[o+1:o+1+2*n].decode('cp932','replace'),12 if m[5]==b'\xd8\x86' else 16))
    return r
