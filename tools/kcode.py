from asm import asm
SRC=r'''
 .org $7c37
W: .ds 36
TMP: .ds 32
PEND: .db 0
XO: .db 0
BF: .db 0
PT: .db @PT
inc1: inc $d8
 bne in1
 inc $d9
in1: rts
gful0: jsr mapout
gfull: lda XO
 beq gokj
 inc PEND
gokj: jmp gok
pk3: lda $6582
 cmp #$56
 bne pk4
 ldy #$7a
pk4: rts
R1E:
 .org $7ca5
getcell: pla
 clc
 adc #1
 sta $2b91
 pla
 adc #0
 sta $2b92
 clx
 lda PEND
 beq g1
 ldx #11
g0: lda W+24,x
 sta W,x
 dex
 bpl g0
 stz PEND
 ldx #12
g1: stx XO
tok: lda ($d8)
 beq end0
 cmp #7
 beq end0
 cmp #$25
 beq fmtj
 bcc low
 cmp #$80
 bcc onelo
 cmp #$a0
 bcc sjj
 cmp #$e0
 bcs two
 sbc #$45
 bra oneadd
fmtj: jmp fmt
hfj: jmp half
sjj: jmp sjis
onelo: sbc #$25
oneadd: clc
 adc #W0
 sta $f8
 stz $f9
 jsr inc1
 jmp glyph
two: and #$0f
 tax
 jsr inc1
 lda ($d8)
 jsr inc1
 sec
 sbc #$40
 sta $f8
 stz $f9
tw1: dex
 bpl tw2
 jmp glyph
tw2: clc
 lda $f8
 adc #192
 sta $f8
 bcc tw1
 inc $f9
 bra tw1
end0: lda $2ba5
 beq gctl
 stz $2ba5
 lda $2ba6
 sta $d8
 lda $2ba7
 sta $d9
 bra tok
gctl: ldx XO
 beq gret
 ldx #11
gc1: stz W+12,x
 dex
 bpl gc1
gok: lda #1
gret: cmp #$0b
 jmp ($2b91)
low: cmp #$20
 beq sjj
 cmp #$10
 bcs hfj
 cmp #1
 beq redir
 cmp #$0b
 bcs gctl
part: jsr inc1
 asl a
 ldx BF
 bne pa1
 inc a
pa1: tax
 lda PT-4,x
 sta $f8
 stz $f9
 jmp glyph
redir: ldy #1
 lda ($d8),y
 tax
 iny
 lda ($d8),y
 stx $d8
 sta $d9
 jmp tok
sjis: sta $f9
 jsr inc1
 lda ($d8)
 sta $f8
 jsr inc1
 lda #<TMP
 sta $fa
 lda #>TMP
 sta $fb
 lda #1
 sta $ff
 jsr $e060
 ldx XO
 cly
sj1: lda TMP,y
 sta $f8
 and #$fc
 sta W,x
 iny
 lda TMP,y
 lsr $f8
 ror a
 lsr $f8
 ror a
 and #$fc
 sta W+12,x
 inx
 iny
 cpy #24
 bne sj1
gfj: jmp gfull
fmt: stz $2b99
 stz $2b9a
fm0: jsr inc1
 lda ($d8)
 cmp #$30
 bcc fm9
 cmp #$3a
 bcs fm1
 and #$0f
 sta $2b9a
 bra fm0
fm1: cmp #$6c
 bne fm2
 inc $2b99
 bra fm0
fm2: jsr inc1
 cmp #$66
 beq fmf
 cmp #$64
 bcc fm9
 bne fmx
 jmp fmd
fmx: jmp fms
fm9: jmp tok
fmf: lda ($d8)
 jsr inc1
 ldx #9
ff1: ldy $d2,x
 phy
 dex
 bpl ff1
 sec
 sbc #$30
 tax
 jsr $40a5
 clx
ff2: ply
 sty $d2,x
 inx
 cpx #10
 bne ff2
 jmp tok
glyph: stz BF
 lda $f9
 bne glj
 lda $f8
 cmp #THR
 bcs glj
 inc BF
glj: jmp gl0
MAINE:
 .org $7e2f
 jmp output
R2E:
 .org $7f2d
 jmp chk0
 nop
 .org $7a77
; 도구 이름 폭(8점 칸 수): 온글자 12점, 반글자(10~1F) 6점, 끝표시 00/07
 phx
 cly
 clx
nw1: lda ($d8),y
 beq nw2
 cmp #7
 beq nw2
 iny
 inx
 cmp #$20
 bcc nw1
 inx
 asl a
 bcc nw1
 adc #$3f
 bmi nw1
 iny
 bra nw1
nw2: stx $fa
 txa
 asl a
 adc $fa
 adc #3
 lsr a
 lsr a
 plx
 rts
R4E:
 .org $818d
fms: jsr savep
 ply
 plx
fms2: stx $d8
 sty $d9
 jmp tok
fmd: stz $2b9c
 clx
 cly
 lda $2b99
 beq fd1
 ply
 plx
fd1: stx $2b97
 sty $2b98
 pla
 sta $2b96
 pla
 sta $2b95
 clx
 jsr $8201
 stz $2ba8,x
 jsr savep
 ldx #$a8
 ldy #$2b
 bra fms2
savep: lda #1
 sta $2ba5
 lda $d8
 sta $2ba6
 lda $d9
 sta $2ba7
 rts
chk0: lda ($d8)
 beq ck1
 cmp #7
 beq ck1
 jmp $7f39
ck1: jmp $7f31
R3E:
 .org $@EXT
gl0: ldx #SEGN-2
gs0: sec
 lda $f8
 sbc SGL,x
 tay
 lda $f9
 sbc SGH,x
 bcs gs1
 dex
 bra gs0
gs1: sty $f8
 sta $f9
 cpx #SEGN-2
 bne gl1
 lda $6582
 cmp #$56
 bne gl1
 inx
gl1: asl $f8
 rol $f9
 lda $f9
 sta $fb
 lda $f8
 asl a
 rol $fb
 asl a
 rol $fb
 asl a
 rol $fb
 clc
 adc $f8
 pha
 lda $fb
 adc $f9
 sta $fb
 pla
 clc
 adc FL,x
 sta $fa
 lda $fb
 adc FH,x
 sta $fb
 jsr pk
 jsr mapin
up1: lda ($fa),y
 iny
 pha
 and #$fc
 sta W,x
 pla
 stz $f8
 lsr a
 ror $f8
 lsr a
 ror $f8
 lda ($fa),y
 lsr a
 lsr a
 and #$3c
 ora $f8
 sta W+12,x
 inx
 lda ($fa),y
 iny
 asl a
 asl a
 asl a
 asl a
 sta $f8
 lda ($fa),y
 iny
 pha
 lsr a
 lsr a
 lsr a
 lsr a
 and #$0c
 ora $f8
 sta W,x
 pla
 asl a
 asl a
 sta W+12,x
 inx
 cpy #18
 bne up1
 jmp gful0
EXE:
 .org $@OUT
output: ldx #11
 ldy #22
ou1: lda W+12,x
 pha
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 lsr a
 ora W,x
 sta ($fa),y
 iny
 pla
 asl a
 asl a
 sta ($fa),y
 dey
 dey
 dey
 dex
 bpl ou1
 rts
mapin: php
 pla
 sta SP
 sei
 tma #2
 sta SM
 tya
 tam #2
 ldx XO
 cly
 rts
mapout: lda SM
 tam #2
 lda SP
 pha
 plp
 rts
half: jsr inc1
 and #$0f
 asl a
 asl a
 sta $f8
 asl a
 adc $f8
 adc #$44
 sta $fa
 lda #$5f
 sta $fb
 ldy #$85
 jsr mapin
ha1: lda ($fa),y
 sta W,x
 inx
 iny
 cpy #12
 bne ha1
 jsr mapout
 lda XO
 beq hf2
 jmp gok
hf2: ldx #12
 jmp g1
SP: .db 0
SM: .db 0
; 전투 전용 글자: 보스전 $77, 일반 전투는 구역 글꼴 뒤 $6f, 월드맵은 $7a (주소는 모두 같음)
pk: ldy FB,x
 cpy #$77
 bne pk1
 lda $32ee
 bne pk1
 ldy #$6f
 jmp pk3
pk1: rts
OUE:
 .org $@TBL
SGL: .db @SGL
SGH: .db @SGH
FL: .db @FL
FH: .db @FH
FB: .db @FB
TBE:
'''

def build(THR,W0,PT,SEG,EXT,OUT,TBL):
    """SEG: [(시작번호,은행,$4000 기준 주소)], 마지막은 월드맵용(시작번호는 바로 앞과 같음)"""
    j=lambda f:','.join(str(f(x)) for x in SEG)
    s=SRC.replace('@PT',','.join(map(str,PT))).replace('@EXT',f'{EXT:x}').replace('@OUT',f'{OUT:x}').replace('@TBL',f'{TBL:x}')
    s=s.replace('@SGL',j(lambda x:x[0]&255)).replace('@SGH',j(lambda x:x[0]>>8)).replace('@FL',j(lambda x:x[2]&255)).replace('@FH',j(lambda x:x[2]>>8)).replace('@FB',j(lambda x:x[1]))
    return asm(s,0x7c37,{'THR':THR,'W0':W0,'SEGN':len(SEG)})
