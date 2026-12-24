# HuC6280 disassembler: dis.py isooffset cpuaddr len [file]
import sys
M={}
def a(op,n,m): M[op]=(n,m)
for i,n in enumerate(['ora','and','eor','adc','sta','lda','cmp','sbc']):
    b=i*0x20
    a(b+1,n,'inx');a(b+5,n,'zp');a(b+9,n,'imm');a(b+0xd,n,'abs');a(b+0x11,n,'iny');a(b+0x12,n,'izp');a(b+0x15,n,'zpx');a(b+0x19,n,'aby');a(b+0x1d,n,'abx')
for i,n in enumerate(['asl','rol','lsr','ror']):
    b=i*0x20; a(b+6,n,'zp');a(b+0xa,n,'acc');a(b+0xe,n,'abs');a(b+0x16,n,'zpx');a(b+0x1e,n,'abx')
for op,n in {0:'brk',8:'php',0x18:'clc',0x28:'plp',0x38:'sec',0x40:'rti',0x48:'pha',0x58:'cli',0x60:'rts',0x68:'pla',0x78:'sei',0x88:'dey',0x8a:'txa',0x98:'tya',0x9a:'txs',0xa8:'tay',0xaa:'tax',0xb8:'clv',0xba:'tsx',0xc8:'iny',0xca:'dex',0xd8:'cld',0xe8:'inx',0xea:'nop',0xf8:'sed',0x1a:'inc a',0x3a:'dec a',0x5a:'phy',0x7a:'ply',0xda:'phx',0xfa:'plx',2:'sxy',0x22:'sax',0x42:'say',0x62:'cla',0x82:'clx',0xc2:'cly',0x54:'csl',0xd4:'csh',0xf4:'set'}.items(): a(op,n,'')
for op,n in {0x10:'bpl',0x30:'bmi',0x50:'bvc',0x70:'bvs',0x90:'bcc',0xb0:'bcs',0xd0:'bne',0xf0:'beq',0x80:'bra',0x44:'bsr'}.items(): a(op,n,'rel')
a(0x20,'jsr','abs');a(0x4c,'jmp','abs');a(0x6c,'jmp','ind');a(0x7c,'jmp','iax')
a(3,'st0','imm');a(0x13,'st1','imm');a(0x23,'st2','imm');a(0x43,'tma','imm');a(0x53,'tam','imm')
a(0x24,'bit','zp');a(0x2c,'bit','abs');a(0x34,'bit','zpx');a(0x3c,'bit','abx');a(0x89,'bit','imm')
a(4,'tsb','zp');a(0xc,'tsb','abs');a(0x14,'trb','zp');a(0x1c,'trb','abs')
a(0x64,'stz','zp');a(0x74,'stz','zpx');a(0x9c,'stz','abs');a(0x9e,'stz','abx')
a(0x84,'sty','zp');a(0x8c,'sty','abs');a(0x94,'sty','zpx');a(0x86,'stx','zp');a(0x8e,'stx','abs');a(0x96,'stx','zpy')
a(0xa0,'ldy','imm');a(0xa4,'ldy','zp');a(0xac,'ldy','abs');a(0xb4,'ldy','zpx');a(0xbc,'ldy','abx')
a(0xa2,'ldx','imm');a(0xa6,'ldx','zp');a(0xae,'ldx','abs');a(0xb6,'ldx','zpy');a(0xbe,'ldx','aby')
a(0xc0,'cpy','imm');a(0xc4,'cpy','zp');a(0xcc,'cpy','abs');a(0xe0,'cpx','imm');a(0xe4,'cpx','zp');a(0xec,'cpx','abs')
a(0xc6,'dec','zp');a(0xce,'dec','abs');a(0xd6,'dec','zpx');a(0xde,'dec','abx');a(0xe6,'inc','zp');a(0xee,'inc','abs');a(0xf6,'inc','zpx');a(0xfe,'inc','abx')
a(0x73,'tii','blk');a(0xc3,'tdd','blk');a(0xd3,'tin','blk');a(0xe3,'tia','blk');a(0xf3,'tai','blk')
a(0x83,'tst','izz');a(0x93,'tst','iab');a(0xa3,'tst','izx');a(0xb3,'tst','iax2')
for i in range(8):
    a(0x07+i*16,f'rmb{i}','zp');a(0x87+i*16,f'smb{i}','zp');a(0x0f+i*16,f'bbr{i}','zr');a(0x8f+i*16,f'bbs{i}','zr')
F={'':(1,''),'acc':(1,'a'),'imm':(2,'#${0:02x}'),'zp':(2,'${0:02x}'),'zpx':(2,'${0:02x},x'),'zpy':(2,'${0:02x},y'),'izp':(2,'(${0:02x})'),'inx':(2,'(${0:02x},x)'),'iny':(2,'(${0:02x}),y')}
def one(b,o,pc):
    op=b[o]
    if op not in M: return 1,f'.db ${op:02x}'
    n,m=M[op]; x=b[o+1:o+7]
    w=lambda i:x[i]|x[i+1]<<8
    if m in F: l,f=F[m]; return l,(n+' '+f.format(x[0] if x else 0)).strip()
    s8=lambda v:v-256 if v>127 else v
    if m=='rel': return 2,f'{n} ${(pc+2+s8(x[0]))&65535:04x}'
    if m=='zr': return 3,f'{n} ${x[0]:02x},${(pc+3+s8(x[1]))&65535:04x}'
    if m=='abs': return 3,f'{n} ${w(0):04x}'
    if m=='abx': return 3,f'{n} ${w(0):04x},x'
    if m=='aby': return 3,f'{n} ${w(0):04x},y'
    if m=='ind': return 3,f'{n} (${w(0):04x})'
    if m=='iax': return 3,f'{n} (${w(0):04x},x)'
    if m=='blk': return 7,f'{n} ${w(0):04x},${w(2):04x},#${w(4):04x}'
    if m=='izz': return 3,f'{n} #${x[0]:02x},${x[1]:02x}'
    if m=='izx': return 3,f'{n} #${x[0]:02x},${x[1]:02x},x'
    if m=='iab': return 4,f'{n} #${x[0]:02x},${w(1):04x}'
    return 4,f'{n} #${x[0]:02x},${w(1):04x},x'
if __name__=='__main__':
    o,pc,n=[int(v,16) for v in sys.argv[1:4]]
    b=open(sys.argv[4] if len(sys.argv)>4 else 'work/data.iso','rb').read()
    e=o+n
    while o<e:
        try:l,t=one(b,o,pc)
        except IndexError:break
        print(f'{pc:04x} {b[o:o+l].hex():14s} {t}'); o+=l; pc=(pc+l)&65535
