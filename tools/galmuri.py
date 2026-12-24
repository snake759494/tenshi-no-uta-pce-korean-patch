# 갈무리 비트맵 글꼴: 늘리거나 줄이지 않고 원래 크기로, 모든 글자를 같은 원점·같은 밑선에 찍는다
#  이름 -> (파일, 원래 크기, 한글 높이)
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
SZ={7:('Galmuri7.ttf',8,7),9:('Galmuri9.ttf',10,9),11:('Galmuri11.ttf',12,11),'11b':('Galmuri11-Bold.ttf',12,11),14:('Galmuri14.ttf',15,14)}
@lru_cache(None)
def font(k): return ImageFont.truetype(SZ[k][0],SZ[k][1])
@lru_cache(None)
def bits(k,c):
    """켜진 화소 (x,y): x는 글자 원점, y는 한글 윗선이 0"""
    im=Image.new('1',(48,48)); d=ImageDraw.Draw(im); d.fontmode='1'; d.text((16,16+SZ[k][2]),c,1,font(k),anchor='ls')
    return tuple((x-16,y-16) for y in range(48) for x in range(48) if im.getpixel((x,y)))
adv=lambda k,c:int(round(font(k).getlength(c)))
def cell(k,c,W,H,x0=0,y0=0):
    """W×H 칸의 줄별 비트. 한글이 아닌 좁은 글자는 칸 가운데"""
    if not '가'<=c<='힣': x0+=max(0,(SZ[k][1]-adv(k,c))//2)
    r=[0]*H
    for x,y in bits(k,c):
        assert 0<=x+x0<W and 0<=y+y0<H,(k,c,x+x0,y+y0); r[y+y0]|=1<<(W-1-x-x0)
    return r
glyph=lambda c:cell(11,c,12,12)          # 본문·자막·미니게임·오프닝 크레딧
