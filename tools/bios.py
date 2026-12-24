import re,collections
d=open('work/data.iso','rb').read()
c=collections.defaultdict(list)
for m in re.finditer(rb'[\x20\x4c](.)[\xe0-\xe2]',d,re.S):
    a=m.group()[1]|m.group()[2]<<8
    if (a-0xe000)%3==0 and 0xe000<=a<=0xe0f6 : c[a].append(m.start())
for a in sorted(c):
    if 1: print(hex(a),len(c[a]),[f'{x//2048}:{x%2048:x}' for x in c[a][:14]])
