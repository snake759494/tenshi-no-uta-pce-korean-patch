# 미니게임 3종(카드 4676, 룰렛 4729, 스네이크박스 4766) 한글화
#  글자 코드 E0xx~: (바이트1&1F)<<8|바이트2 = $86 은행의 24바이트 글꼴 위치
#  각 게임의 첫 그래픽 읽기에 덧붙여 글꼴 3섹터를 $86(게임 중 안 쓰는 커널 자리, 나갈 때 다시 읽음)에 읽는다
import sys,re; sys.path.insert(0,'tools')
from lib import load
from asm import asm
PROG={4676:(0x4709,[0x7fc9],0x45b4),4729:(0x4477,[0x4af9,0x4e96],0x6404),4766:(0x40db,[0x4af9,0x4e96],0x6bf6)}
FS=4701
PAD={'4772:7d3'}
W={' ':'　','.':'．',',':'，','?':'？','!':'！','~':'～','·':'・'}
def run(D,O,glyph):
    M=load('mini'); cs=sorted({c for _,t in M for c in t if '가'<=c<='힣'}); n=len(cs); assert n*24<=8192,n
    F=bytearray()
    pos={}
    for c in cs:
        if len(F)&0x1f00 and False: pass
        pos[c]=len(F); F+=b''.join((r<<4).to_bytes(2,'big') for r in glyph(c))
    ns=(len(F)+2047)//2048; assert not any(O[FS*2048:(FS+ns)*2048]) and FS+ns<=4724
    D[FS*2048:FS*2048+len(F)]=F
    for base,(free,calls,rd) in PROG.items():
        a=0x4000+free
        o,L=asm(f'''
hook: lda $f9
 cmp #$e0
 bcs own
 jmp $e060
own: php
 sei
 and #$1f
 ora #$40
 sta $f9
 tma #2
 pha
 lda #$86
 tam #2
 cly
h1: lda ($f8),y
 sta ($fa),y
 iny
 cpy #24
 bne h1
 cla
h2: sta ($fa),y
 iny
 cpy #32
 bne h2
 pla
 tam #2
 clc
 lda $fa
 adc #24
 sta $fa
 bcc h3
 inc $fb
h3: plp
 cla
 rts
rdf: jsr $e009
 cmp #0
 bne rdx
 tma #6
 pha
 stz $fc
 lda #{FS>>8}
 sta $fd
 lda #{FS&255}
 sta $fe
 lda #6
 sta $ff
 lda #$86
 sta $fa
 stz $fb
 lda #{ns}
 sta $f8
 stz $f9
 jsr $e009
 tax
 pla
 tam #6
 txa
rdx: rts
''',a)
        assert free+len(o)<=0x4800
        q=base*2048+free; assert not any(O[q:q+len(o)]); D[q:q+len(o)]=o
        for c in calls:
            p=base*2048+c-0x4000; assert O[p:p+3]==b'\x20\x60\xe0'; D[p+1:p+3]=L['hook'].to_bytes(2,'little')
        p=base*2048+rd-0x4000; assert O[p:p+3]==b'\x20\x09\xe0',base; D[p+1:p+3]=L['rdf'].to_bytes(2,'little')
    bad=0
    for k,t in M:
        s,o=k.split(':'); o=int(s)*2048+int(o,16); e=O.index(b'\0',o); room=e-o
        ls=t.split('/'); r=b''
        for i,l in enumerate(ls):
            if i: r+=b'\r'
            for c in l:
                if c in pos: v=pos[c]; r+=bytes([0xe0|v>>8,v&255])
                else: r+=W.get(c,c).encode('cp932')
            assert '\r' not in l
        orig=O[o:e].decode('cp932'); mw=max(len(x) for x in orig.split('\r'))
        if len(r)>room: bad+=1; print('길이 초과',k,(len(r)-room+1)//2,'자',t); continue
        if max(map(len,ls))>max(14,mw): print('폭',k,max(map(len,ls)),mw,t)
        if len(ls)>orig.count('\r')+1: print('줄 수',k,t)
        if int(s)<4700 or k in PAD: 
            while len(r)+2<=room: r+=b'\x81\x40'
        D[o:o+len(r)]=r; D[o+len(r)]=0
    print('미니게임 글자',n,'섹터',ns,'문장',len(M),'문제',bad)
