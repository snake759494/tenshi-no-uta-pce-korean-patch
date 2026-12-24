# 영상 재생기(4814섹터, $4000 적재): 경고문·크레딧·스태프롤 한글화 + 자막(스프라이트)
import sys,re,os; sys.path.insert(0,'tools')
from asm import asm
from PIL import Image,ImageDraw,ImageFont
B=4814*2048
OVL=7124           # 덧읽기 데이터: 장면 0-11, 12(숨은 음성) 각 4섹터, 그 뒤 스태프롤 글꼴 4섹터
OV,OVE=0x5800,0x762c   # 762c: 숨은 음성 진입
BUF,WSAT,CUES,FNT=0x5800,0x5a40,0x5b00,0x5b03   # $5b02 = 자막 몫 스프라이트 수×4
BANK=20            # 스태프롤 글꼴 은행 = 22d0+20 (장면 10이 안 쓰는 곳)
RES={9:19}         # 게임 스프라이트가 40개를 넘는 장면
CUEF=os.environ.get('CUEF','tr/cue.txt')
SUB=7              # 자막 VRAM 단위(128워드)
FT16=ImageFont.truetype('NanumSquareNeo-bRg.ttf',15)
def g16(c):
    im=Image.new('1',(32,32));q=ImageDraw.Draw(im);q.fontmode='1'
    if c.strip():
        q.text((8,20),c,1,FT16,anchor='ls'); x0,y0,x1,y1=im.getbbox()
        g=Image.new('1',(16,16)); X=(16-(x1-x0))//2; Y=1+y0-(20-13); Y=max(0,min(Y,16-(y1-y0))); g.paste(im.crop((x0,y0,x1,y1)),(X,Y)); im=g
    return b''.join(sum(1<<(15-x) for x in range(16) if im.getpixel((x,y))).to_bytes(2,'big') for y in range(16))
def g12(c,glyph):
    if not c.strip(): return bytes(32)
    r=glyph(c); return b''.join((0 if not 2<=y<14 else r[y-2]<<2).to_bytes(2,'big') for y in range(16))
SRC=r'''
 .org $9624
TICK: .dw 0
SHOW: .db 0
ST: .db $ff
IDX: .db 0
CUE: .dw 0
T0: .db 0
SV: .ds 8
STT: .dw 0
ENT: .dw 0
VB: .ds 4
X1: .db 0
X2: .db 0
X3: .db 0
NL: .db 0
MV: .dw 511
MH: .db $1f
XV: .dw 511
XL: .db 0
XX: .db 0
LN: .db 0
ADV: .db 0
CEL: .db 0
SRCP: .dw 0
DSTP: .dw 0
S: .db 0
isr: jsr $919a
 inc TICK
 bne i1
 inc TICK+1
i1: lda SHOW
 beq ix
; 게임 스프라이트(개수 $2326, 원본표 $2327)와 자막 표를 이어 쓴다.
; 좁은 창은 앞쪽 31칸까지만 화면에 나와 게임 먼저, 넓은 창은 그림을 덮어야 해서 자막 먼저
 ldx $2326
 cpx #64
 bcs i6
 st0 #$00
 st1 #$00
 st2 #$0f
 st0 #$02
 cpx #41
 bcs i3
 lda MH
 cmp #$10
 bcc i3
 lda SHOW
 cmp #2
 beq i3
 jsr wsub
 jsr wgam
 bra i4
i3: jsr wgam
 jsr wsub
i4: lda #40
 sec
 sbc $2326
 bcc i6
 beq i6
 asl a
 asl a
 tax
i5: st1 #0
 st2 #0
 dex
 bne i5
i6: st0 #$0d
 lda SHOW
 cmp #2
 beq i2
 cmp #3
 beq i7
 tii XV,$0002,#2
 rts
; 자막을 켜는 첫 프레임은 표만 보내고 창은 다음 프레임에 늘린다
i7: tii MV,$0002,#2
 lda #1
 sta SHOW
 rts
i2: tii MV,$0002,#2
 stz SHOW
ix: rts
load3: lda #12
 bra ld1
load: lda $25af
 lsr a
ld1: sta IDX
 stz SHOW
 lda #$ff
 sta ST
 jsr $94d4
ld2: lda IDX
 asl a
 asl a
 clc
 adc #<OVL
 sta $fe
 cla
 adc #>OVL
 sta $fd
 stz $fc
 lda #4
 sta $f8
 stz $fa
 lda #>OV
 sta $fb
 lda #1
 sta $ff
 jsr $e009
 cmp #0
 bne ld2
 lda IDX
 cmp #10
 bne ldx1
ld3: lda #<OVF
 sta $fe
 lda #>OVF
 sta $fd
 stz $fc
 lda #4
 sta $f8
 lda $22d0
 clc
 adc #BANK
 sta $fa
 lda #6
 sta $ff
 jsr $e009
 cmp #0
 bne ld3
ldx1: rts
play: jsr $955c
 php
 sei
 stz TICK
 stz TICK+1
 plp
 lda IDX
 cmp #10
 beq plx
 lda CUES
 sta CUE
 lda CUES+1
 sta CUE+1
 stz ST
plx: rts
w0: lda $22d2
 sta T0
w0b: jsr poll
 lda $22d2
 cmp T0
 beq w0b
 rts
w1: jsr poll
 txa
 cmp $02
 bne w1
 tya
 cmp $01
 bne w1
 rts
w2: jsr poll
 txa
 cmp $02
 beq w2a
 jmp $4219
w2a: jmp $4230
ringw: cmp #$7c
 bcc rw1
 lda #$60
rw1: sta $258e
 rts
getc: lda ($d8),y
 iny
 sty $c4
 stz $fb
 ldx #5
gc1: asl a
 rol $fb
 dex
 bne gc1
 sta $fa
 lda IDX
 cmp #10
 beq gcb
 lda $fa
 clc
 adc #<RF
 sta $fa
 lda $fb
 adc #>RF
 sta $fb
gcc: cly
gc2: lda ($fa),y
 sta $256b,y
 iny
 cpy #32
 bne gc2
 rts
gcb: lda $fb
 ora #$c0
 sta $fb
 php
 sei
 tma #6
 pha
 lda $22d0
 clc
 adc #BANK
 tam #6
 jsr gcc
 pla
 tam #6
 plp
 rts
RF:
@RF
poll: lda ST
 bpl po1
 rts
po1: phx
 phy
 tii $2020,SV,#8
 jsr step
 tii SV,$2020,#8
 ply
 plx
 rts
; 현재 틱 >= (A=lo,Y=hi) 이면 C=1
geq: sta $24
 sty $25
 php
 sei
 lda TICK
 sta $26
 lda TICK+1
 sta $27
 plp
 lda $26
 cmp $24
 lda $27
 sbc $25
 rts
step: lda ST
 beq s0
 cmp #5
 beq s5
 cmp #6
 beq s6
 cmp #2
 beq js2
 cmp #3
 beq js3
 jmp s4
js2: jmp s2
js3: jmp s3
s0: lda CUE
 sta $20
 lda CUE+1
 sta $21
 ldy #1
 lda ($20),y
 cmp #$ff
 bne s01
 sta ST
 rts
s01: tay
 lda ($20)
 jsr geq
 bcs s02
 rts
s5: lda STT
 ldy STT+1
 jsr geq
 bcc s5x
 lda #3
 sta SHOW
 inc ST
s5x: rts
s6: lda ENT
 ldy ENT+1
 jsr geq
 bcc s5x
 stz SHOW
 stz WSAT
 tii WSAT,WSAT+1,#191
 lda #2
 sta SHOW
 stz ST
 rts
s02: ldy #2
s03: lda ($20),y
 sta STT-2,y
 iny
 cpy #14
 bne s03
 clc
 lda CUE
 adc #14
 sta CUE
 bcc s04
 inc CUE+1
s04: stz BUF
 tii BUF,BUF+1,#287
 tii BUF,BUF+288,#288
 stz LN
 stz CEL
 lda X1
 sta XX
 lda #<BUF
 sta SRCP
 lda #>BUF
 sta SRCP+1
 lda #2
 sta ST
 lda X1
 cmp #$ff
 bne s05
 lda #3
 sta ST
s05: rts
; 글자 하나
s2: lda CUE
 sta $20
 lda CUE+1
 sta $21
 lda ($20)
 inc CUE
 bne s21
 inc CUE+1
s21: cmp #0
 beq s2e
 cmp #1
 beq s2n
 cmp #2
 beq s2s
 bra gl
s2e: inc ST
 rts
s2n: inc LN
 ldx LN
 lda X1,x
 sta XX
 rts
s2s: lda XX
 clc
 adc #6
 sta XX
 rts
gl: sec
 sbc #3
 ldx #12
 cmp #3
 bcs gl0
 ldx #6
gl0: stx ADV
 sta $20
 stz $21
 asl a
 rol $21
 asl a
 rol $21
 asl a
 rol $21
 clc
 adc $20
 sta $20
 bcc g1
 inc $21
g1: asl $20
 rol $21
 clc
 lda $20
 adc #<FNT
 sta $20
 lda $21
 adc #>FNT
 sta $21
 lda XX
 lsr a
 lsr a
 lsr a
 sta $22
 lda #>BUF
 sta $23
 ldx LN
 beq g2
g1a: clc
 lda $22
 adc #192
 sta $22
 bcc g1b
 inc $23
g1b: dex
 bne g1a
g2: lda XX
 and #7
 sta S
 lda XX
 clc
 adc ADV
 sta XX
 lda #6
 sta $27
g3: lda ($20)
 sta $24
 ldy #1
 lda ($20),y
 and #$f0
 sta $25
 jsr sh
 ldy #1
 lda ($20),y
 sta $24
 iny
 lda ($20),y
 ldx #4
g4: asl a
 rol $24
 dex
 bne g4
 sta $25
 jsr sh
 clc
 lda $20
 adc #3
 sta $20
 bcc g5
 inc $21
g5: dec $27
 bne g3
 rts
sh: stz $26
 ldx S
 beq sh2
sh1: lsr $24
 ror $25
 ror $26
 dex
 bne sh1
sh2: lda ($22)
 ora $24
 sta ($22)
 ldy #1
 lda ($22),y
 ora $25
 sta ($22),y
 iny
 lda ($22),y
 ora $26
 sta ($22),y
 clc
 lda $22
 adc #16
 sta $22
 bcc sh3
 inc $23
sh3: rts
; 이번 칸의 VRAM 주소: 조각 VB[칸/2]
dst: lda CEL
 lsr a
 and #3
 tax
 lda VB,x
 lsr a
 sta DSTP+1
 cla
 ror a
 sta DSTP
 lda CEL
 and #$18
 asl a
 ora DSTP
 sta DSTP
 lda CEL
 lsr a
 bcc dst1
 lda DSTP
 ora #64
 sta DSTP
dst1: rts
; 비디오 메모리로 한 칸(16워드)
vset: jsr dst
 st0 #$00
 lda DSTP
 sta $0002
 lda DSTP+1
 sta $0003
 st0 #$02
 rts
s3: lda X1
 cmp #$ff
 bne s30
 jmp raw
s30: lda SRCP
 sta $20
 lda SRCP+1
 sta $21
 php
 sei
 jsr vset
 lda CEL
 cmp #24
 bcs s3f
 st1 #0
 st2 #0
 st1 #0
 st2 #0
 ldx #12
s31: ldy #1
 lda ($20),y
 sta $0002
 lda ($20)
 sta $0003
 clc
 lda $20
 adc #16
 sta $20
 bcc s32
 inc $21
s32: dex
 bne s31
 st1 #0
 st2 #0
 st1 #0
 st2 #0
 bra s3g
s3f: ldx #16
s33: st1 #$ff
 st2 #$ff
 dex
 bne s33
s3g: lda $f7
 sta $0000
 plp
 clc
 lda SRCP
 adc #2
 sta SRCP
 bcc s34
 inc SRCP+1
s34: inc CEL
 lda CEL
 and #7
 bne s36
 clc
 lda SRCP
 adc #176
 sta SRCP
 bcc s37
 inc SRCP+1
s37: lda CEL
 cmp #32
 bne s36
 inc ST
s36: rts
; 색: 팔레트 12~14 는 글자 줄별, 15 는 검정
s4: php
 sei
 lda #$c0
 sta $0402
 lda #1
 sta $0403
 sta $24
 stz $25
s41: lda $25
 and #7
 and $24
 beq s42
 lda #$ff
 sta $0404
 lda #1
 bra s43
s42: stz $0404
 cla
s43: sta $0405
 inc $25
 lda $25
 and #15
 bne s41
 asl $24
 lda $25
 cmp #64
 bne s41
 plp
 jsr bsat
 inc ST
 rts
; 새 게임: 화면을 지우는 동안 VRAM에 끼어들지 않게 로고 갱신을 멈춘다
start: stz SHOW
 jmp $e04b
ENDC:
 .org $7a08
; 화면 창 설정 명령(0D) 뒤
mode: lda $d2
 sta MV
 lda $d3
 sta MV+1
 lda $d6
 sta MH
 lda ST
 cmp #6
 bne md1
 stz SHOW
 phx
 phy
 tii $2020,SV,#8
 jsr bsat
 tii SV,$2020,#8
 ply
 plx
 lda #3
 sta SHOW
md1: inc $0d
 bne md2
 inc $0e
md2: jmp $44a4
; 타이틀용: 완성된 그림 4칸
raw: lda CUE
 sta $20
 lda CUE+1
 sta $21
 php
 sei
 jsr vset
 ldx #64
rw2: lda ($20)
 sta $0002
 ldy #1
 lda ($20),y
 sta $0003
 clc
 lda $20
 adc #2
 sta $20
 bcc rw3
 inc $21
rw3: dex
 bne rw2
 lda $f7
 sta $0000
 plp
 lda $20
 sta CUE
 lda $21
 sta CUE+1
 inc CEL
 lda CEL
 cmp #6
 beq rw5
 rts
rw5: tii MV,XV,#2
 php
 sei
 lda #$c0
 sta $0402
 lda #1
 sta $0403
 cly
rw6: lda ($20),y
 sta $0404
 iny
 lda ($20),y
 sta $0405
 iny
 cpy #8
 bne rw6
 plp
 clx
rw7: lda ($20),y
 sta WSAT,x
 iny
 inx
 cpx #24
 bne rw7
 stz WSAT,x
 tii WSAT+24,WSAT+25,#167
 clc
 lda CUE
 adc #32
 sta CUE
 bcc rw8
 inc CUE+1
rw8: lda #5
 sta ST
 rts
; 스프라이트 표: 아래 줄부터(우선), 줄마다 32x16 네 장 + 넓은 창이면 옆 검정 네 장
bsat: lda X1
 cmp #$ff
 bne bs0
 rts
bs0: stz WSAT
 tii WSAT,WSAT+1,#191
 lda MH
 inc a
 asl a
 asl a
 sec
 sbc #32
 sta XL
 tii MV,XV,#2
 ldx NL
 stx $27
 lda #2
bs1: clc
 adc #14
 dex
 bne bs1
 sta $26
 lda MV+1
 bne bs2
 lda MV
 cmp #192
 bcs bs2
 adc $26
 sta XV
 lda MV
 inc a
 bra bs3
bs2: lda #232
 sec
 sbc $26
bs3: sta $24
 clx
bs4: dec $27
 bmi bsx
 ldy $27
 lda $24
bs6: dey
 bmi bs7
 clc
 adc #14
 bra bs6
bs7: sta $25
 cly
bs5: lda $25
 clc
 adc #64
 jsr putw
 lda OFX,y
 clc
 adc XL
 sta WSAT,x
 inx
 cla
 rol a
 cpy #6
 bcs bs8
 cla
bs8: sta WSAT,x
 inx
 phx
 tya
 cmp #4
 bcc bsp
 cla
bsp: tax
 lda VB,x
 plx
 stz $26
 asl a
 rol $26
 asl a
 rol $26
 sta WSAT,x
 inx
 lda $26
 sta WSAT,x
 inx
 lda #$8c
 clc
 adc $27
 cpy #4
 bcc bs9
 lda #$8f
bs9: sta WSAT,x
 inx
 lda #1
 sta WSAT,x
 inx
 iny
 cpy #8
 beq bs4
 cpy #4
 bne bs5
 lda MH
 cmp #$10
 bcs bs5
 bra bs4
bsx: rts
putw: sta WSAT,x
 inx
 cla
 rol a
 sta WSAT,x
 inx
 rts
; 스프라이트 표를 통째로 지우는 곳: 개수도 0으로(안 그러면 자막이 앞 장면 인물을 되살림)
clr: stz $2326
 lda #0
 sta $f7
 st0 #$00
 rts
OFX: .db 0,32,64,96,192,224,128,160
wsub: lda #192
 cpx #41
 bcc ws1
 txa
 eor #$ff
 sec
 adc #64
 asl a
 asl a
 asl a
ws1: sta WL+5
WL: tia WSAT,$0002,#192
 rts
wgam: stz WG+6
 txa
 beq wg1
 asl a
 asl a
 asl a
 rol WG+6
 sta WG+5
WG: tia $2327,$0002,#8
wg1: rts
ENDR:
'''
def staff():
    r=[]
    for l in open('tr/staff.txt',encoding='utf8'):
        l=l.rstrip('\n')
        if l: a,t=l.split('|',1); r.append((int(a,16),t))
    return r
def subs():
    """tr/cue.txt(tools/subs.py 가 만듦) : @장면 / 시작틱 끝틱 그리기틱 VRAM조각,… | 줄/줄/줄"""
    S={}; k=None
    if os.path.exists(CUEF):
        for l in open(CUEF,encoding='utf8'):
            l=l.rstrip('\n')
            if not l: continue
            if l[0]=='@': k=int(l[1:]); S[k]=[]
            else: a,t=l.split('|',1); a=a.split(); v=[int(x) for x in a[3].split(',')]; v=v if len(v)>1 else [v[0]+i for i in range(4)]; S[k].append((int(a[0]),int(a[1]),int(a[2]),v,t.split('/')))
    return S
NAR='.,!'            # 폭 6 문장부호(번호 3~5)
def width(t): return sum(6 if c==' ' or c in NAR else 12 for c in t)
def pack12(glyph,c):
    r=glyph(c)
    if c in NAR: k=max(v.bit_length() for v in r); r=[v<<(11-k) if k<11 else v for v in r]
    return b''.join((r[y]<<12|r[y+1]).to_bytes(3,'big') for y in range(0,12,2))
def logo():
    """타이틀 로고 아래 '천사의 시': 흰 테두리 초록 글씨, 96x16"""
    W=96; f=ImageFont.truetype('NanumSquareNeo-dEb.ttf',15); im=Image.new('1',(W,32));q=ImageDraw.Draw(im);q.fontmode='1'
    x=0
    for c in '천사의 시':
        if c==' ': x+=5; continue
        q.text((x+2,20),c,1,f,anchor='ls'); x+=int(q.textlength(c,font=f))+1
    x0,y0,x1,y1=im.getbbox(); g=im.crop((x0,y0,x1,y1)); w,h=g.size; assert h<=14 and w<=W-2,(w,h)
    X=(W-w)//2; Y=1
    px=[[0]*W for _ in range(16)]
    on={(X+a,Y+b) for a in range(w) for b in range(h) if g.getpixel((a,b))}
    for a,b in on:
        for i in(-1,0,1):
            for j in(-1,0,1):
                if 0<=b+j<16: px[b+j][a+i]=2
    for a,b in on: px[b][a]=1
    o=b''
    for s in range(W//16):
        for p in range(4):
            for y in range(16):
                v=sum(1<<(15-x) for x in range(16) if px[y][s*16+x]>>p&1); o+=v.to_bytes(2,'little')
    return o
def run(D,O,glyph):
    P=bytearray(O[B:B+20*2048]); pp=bytes(P)
    from staffrows import rows
    R=rows(pp); tr=dict(staff()); size={r[3]:r[6] for r in R}
    # 글꼴 두 벌: 경고·오프닝 크레딧(재생기 안), 스태프롤(별도 은행)
    res=[a for a in tr if a<0x54f4 or not 0x7693<=a<0x7c37]; roll=[a for a in tr if a not in res]
    def mk(ad):
        k=[];
        for a in ad:
            for c in tr[a].replace('　',' '):
                e=(size[a],c)
                if e not in k: k.append(e)
        return k,b''.join(g16(c) if s==16 else g12(c,glyph) for s,c in k)
    K1,F1=mk(res); K2,F2=mk(roll); assert len(K2)<=255 and len(F2)<=8192,(len(K1),len(K2))
    enc=lambda K,a:bytes([len(tr[a])])+bytes(K.index((size[a],c)) for c in tr[a].replace('　',' '))
    new={}
    for a in res:
        e=enc(K1,a); n=pp[a-0x4000]*2+1; assert len(e)<=n; P[a-0x4000:a-0x4000+len(e)]=e
    q=0x7693
    blank=0x7c1d; bk=bytes([1,K2.index((16,' ')) if (16,' ') in K2 else 0])
    for a in roll: e=enc(K2,a); P[q-0x4000:q-0x4000+len(e)]=e; new[a]=q; q+=len(e)
    P[blank-0x4000:blank-0x4000+2]=bk; assert q<=blank
    for r in R:
        if r[3] in new:
            o=r[0]-0x4000; v=new[r[3]]; assert P[o+10]==0xa9 and P[o+14]==0xa9; P[o+11]=v&255; P[o+15]=v>>8
    for r in R:   # 화면 가운데로: 오프닝 첫 크레딧 세 줄
        c={0x54ab:7,0x54d6:9,0x54eb:10}.get(r[3])
        if c and r[0]<0x5500: assert P[r[0]-0x4000]==0xa9; P[r[0]-0x3fff]=c
    # 재생기 수정
    rf='\n'.join(' .db '+','.join(map(str,F1[i:i+16])) for i in range(0,len(F1),16))
    code,L=asm(SRC.replace('@RF',rf),0x9624,dict(OVL=OVL,OVF=OVL+52,OV=OV,BUF=BUF,WSAT=WSAT,CUES=CUES,FNT=FNT,BANK=BANK))
    for o,c in L['segs']:
        if o==0x7a08: print('끝',hex(L['ENDR'])); assert q<=o and L['ENDR']<=0x7c1d,(hex(q),hex(L['ENDR']))
        else: assert not any(x not in(0,255) for x in P[o-0x4000:o-0x4000+len(c)]) and o+len(c)<=0xa000,(hex(o),len(c))
        P[o-0x4000:o-0x4000+len(c)]=c
    print('재생기 코드',hex(L['ENDC']),'글꼴',len(K1),len(K2))
    def pt(a,old,new):
        old=bytes.fromhex(old); assert P[a-0x4000:a-0x4000+len(old)]==old,hex(a); assert len(new)<=len(old); P[a-0x4000:a-0x4000+len(new)]=new
    J=lambda op,l:bytes([op,L[l]&255,L[l]>>8])
    pt(0x41b2,'209a91',J(0x20,'isr'))
    for a in(0x4477,0x7c4e): pt(a,'20d494',J(0x20,'load'))
    pt(0x7672,'20d494',J(0x20,'load3'))
    for a in(0x448d,0x7c5f,0x7682): pt(a,'205c95',J(0x20,'play'))
    pt(0x41f6,'add222',J(0x4c,'w0')); pt(0x4203,'8ac502',J(0x4c,'w1')); pt(0x4214,'8ac502',J(0x4c,'w2'))
    for a,b in((0x85e8,0x860c),(0x86ec,0x870c)): pt(a,'b1d885f9c8b1d8',J(0x20,'getc')+bytes([0x4c,b&255,b>>8]))
    for a in(0x8699,0x8799): pt(a,'8d8e25',J(0x20,'ringw'))
    for a in(0x6580,0x6ade,0x6fa1,0x749a): pt(a,'a9008d8d25a9608d8e25',b'\x80\x08')
    pt(0x4f10,'204be0',J(0x20,'start'))
    pt(0x42fc,'a90085f70300',J(0x20,'clr')+b'\xea\xea\xea')
    pt(0x47bd,'e60dd002e60e4c',J(0x4c,'mode'))
    # 덧읽기 데이터
    S=subs(); base=bytes(P); info=[]
    for k in range(13):
        o=bytearray(base[OV-0x4000:OV-0x4000+8192])
        if k!=10:
            for i in range(OVE-OV): o[i]=0
            cs=list(NAR);cu=b''
            for st,en,dr,vb,t in S.get(k,[]):
                if t[0]=='<로고>':
                    # 끝 틱 0xFEFF, 색 4개, 스프라이트 3개(32x16)
                    x,y=int(t[1]),int(t[2]);   # 넷째 칸이 있으면 붉은 글씨
                    cu+=b''.join(v.to_bytes(2,'little') for v in(dr,st,en or 0xfeff)); cu+=bytes([*vb,255,0,0,0])
                    cu+=logo(); cu+=b''.join(v.to_bytes(2,'little') for v in((0,0x71,0,0) if len(t)>3 else (0,0x100,0x1ff,0)))
                    for i in range(3): cu+=b''.join(v.to_bytes(2,'little') for v in(y+64,x+i*32+32,vb[i]*4,0x18c))
                    continue
                for c in ''.join(t):
                    if c!=' ' and c not in cs: cs.append(c)
                w=[width(x) for x in t]; assert max(w)<=126 and len(t)<=3,t
                w+=[126]*3
                cu+=b''.join(v.to_bytes(2,'little') for v in(dr,st,en))+bytes([*vb,*[(128-x)//2 for x in w[:3]],len(t)])
                cu+=b'\x01'.join(bytes(2 if c==' ' else cs.index(c)+3 for c in x) for x in t)+b'\0'
            cu+=b'\xff\xff'; assert len(cs)<=252,(k,len(cs))
            f=b''.join(pack12(glyph,c) for c in cs); a=FNT-OV; o[a:a+len(f)]=f; a+=len(f); assert a+len(cu)<=OVE-OV,('자막 넘침',k,a+len(cu)-(OVE-OV))
            o[a:a+len(cu)]=cu; o[CUES-OV]=(OV+a)&255; o[CUES-OV+1]=(OV+a)>>8; o[CUES-OV+2]=4*RES.get(k,24); info.append((k,len(S.get(k,[])),len(cs),OVE-OV-a-len(cu)))
        s=(OVL+k*4)*2048; assert not any(O[s:s+8192]); D[s:s+8192]=o
    s=(OVL+52)*2048; assert not any(O[s:s+8192]) and OVL+56<=7256; D[s:s+len(F2)]=F2
    D[B:B+20*2048]=P; print('자막(장면,개수,글자,여유)',info)
    return L

def plain():
    FT=ImageFont.truetype('NanumSquareNeo-bRg.ttf',12)
    def glyph(c):
        im=Image.new('1',(24,24));q=ImageDraw.Draw(im);q.fontmode='1';q.text((6,6),c,1,FT)
        x0,y0,x1,y1=im.getbbox(); X=min(max(x0-7,0),12-(x1-x0)); Y=min(max(y0-7,0),12-(y1-y0))
        g=Image.new('1',(12,12)); g.paste(im.crop((x0,y0,x1,y1)),(X,Y))
        return [sum((1<<(11-x)) for x in range(12) if g.getpixel((x,y))) for y in range(12)]
    return glyph
if __name__=='__main__':
    # 빠른 다시 만들기: work/pre.iso(대사까지 끝난 것)에 영상 부분만 입힌다
    glyph=plain()
    O=open('work/data.iso','rb').read(); D=bytearray(open('work/pre.iso','rb').read()); import gfx,names; gfx.run(D,glyph); names.run(D); run(D,O,glyph)
    open(sys.argv[1] if len(sys.argv)>1 else 'work/new.iso','wb').write(D)
