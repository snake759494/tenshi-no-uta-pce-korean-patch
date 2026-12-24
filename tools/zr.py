import re,sys
d=open('work/data.iso','rb').read()
def runs(a,b,mn=400):
    s=d[a*2048:b*2048]
    for m in re.finditer(rb'(\x00{%d,}|\xff{%d,})'%(mn,mn),s,re.S): yield m.start(),m.end()-m.start(),m.group()[0]
print('kernel 10-42',[(hex(0x80+(o>>13)),hex(o&0x1fff),l,v) for o,l,v in runs(10,42)])
print('42-51',[(hex(o),l,v) for o,l,v in runs(42,54)])
print('272-304',[(hex(o),l,v) for o,l,v in runs(272,304)])
print('304-333',[(hex(o),l,v) for o,l,v in runs(304,333)])
# area descriptors: search pattern hi mid lo len ... at offset 0 of block+0x12000? find 0x18-byte records
