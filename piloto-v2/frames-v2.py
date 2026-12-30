#!/usr/bin/env python3
from PIL import Image, ImageDraw, ImageFont
import os
W,H=1920,1080
BG=(8,8,10); GRID=(26,28,34); WHITE=(245,245,245); GREY=(150,155,165)
AMBER=(255,176,0); BLUE=(55,118,171); GREEN=(67,160,71); RED=(229,57,53); CARD=(18,20,26)
OUT=os.path.expanduser("~/workspace/proactivity/frames-v2"); os.makedirs(OUT,exist_ok=True)
def F(sz,bold=True,mono=False):
    p="/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf" if mono else ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
    return ImageFont.truetype(p,sz)
def base(zones):
    im=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(im)
    for x in range(0,W,120): d.line([(x,0),(x,H)],fill=GRID,width=1)
    for y in range(0,H,120): d.line([(0,y),(W,y)],fill=GRID,width=1)
    for label,x0,x1 in zones:
        d.text((x0+24,36),label,font=F(30),fill=GREY)
        d.rounded_rectangle([x0,84,x1,1000],radius=28,outline=(70,74,84),width=3)
    d.text((60,1024),"BYTE A BYTE",font=F(28),fill=GREY)
    return im,d
def center(d,cx,y,text,font,fill=WHITE):
    w=d.textlength(text,font=font); d.text((cx-w/2,y),text,font=font,fill=fill)
def node(d,cx,cy,r,color,label,sub,icon):
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=CARD,outline=color,width=8)
    center(d,cx,cy-58,icon,F(84),color)
    center(d,cx,cy+r+28,label,F(50))
    center(d,cx,cy+r+112,sub,F(36,False),GREY)
def arrow(d,x0,y,x1,color=AMBER,width=10,num=None,dashed=False):
    if dashed:
        x=x0
        while x<x1-30: d.line([(x,y),(min(x+34,x1-30),y)],fill=color,width=width); x+=56
    else: d.line([(x0,y),(x1-30,y)],fill=color,width=width)
    d.polygon([(x1,y),(x1-36,y-22),(x1-36,y+22)],fill=color)
    if num:
        mx=(x0+x1)//2; d.ellipse([mx-34,y-34,mx+34,y+34],fill=AMBER)
        center(d,mx,y-26,str(num),F(42),BG)
Z=[("DADO",60,560),("PERGUNTA",600,1240),("CAMINHOS",1280,1860)]
def diagram(stage):
    im,d=base(Z); cy=500
    node(d,310,cy,150,BLUE,"idade = 18","o dado entra","18")
    if stage>=2:
        arrow(d,470,cy,720,num=1)
        # diamond
        cx=920; r=190
        d.polygon([(cx,cy-r),(cx+r,cy),(cx,cy+r),(cx-r,cy)],fill=CARD,outline=AMBER,width=8)
        center(d,cx,cy-42,">= 18 ?",F(58),AMBER)
        center(d,cx,cy+r+28,"a pergunta",F(50)); center(d,cx,cy+r+112,"sim ou não",F(36,False),GREY)
    if stage>=3:
        sim = stage>=4
        arrow(d,1120,cy-40,1400,num=2,color=AMBER if sim else GREY)
        arrow(d,1120,cy+90,1400,num=3,color=GREY,dashed=sim)
        # fix arrow endpoints vertically simple: nodes right
        node(d,1570,330,120,GREEN,"maior de idade","caminho sim","✓")
        node(d,1570,760,120,RED,"menor de idade","caminho não","✗")
        if sim:
            d.rounded_rectangle([1330,150,1810,560],radius=24,outline=AMBER,width=6)
            center(d,1570,176,"18 entra aqui",F(44),AMBER)
    return im
for i,s in enumerate([1,2,3,4],1): diagram(s).save(f"{OUT}/v2-{i}.png")
# 5 code large + mini flow
im,d=base([("CÓDIGO",60,1240),("FLUXO",1280,1860)])
lines=[("1","idade = 18",WHITE),("2","if idade >= 18:",AMBER),("3","    print('maior de idade')",GREEN),("4","else:",WHITE),("5","    print('menor de idade')",RED)]
y=220
for n,t,c in lines:
    d.text((140,y),n,font=F(54,mono=True),fill=GREY); d.text((230,y),t,font=F(54,mono=True),fill=c); y+=130
node(d,1570,330,110,BLUE,"18","dado","18"); arrow(d,1570,470,1570,470) if False else None
d.line([(1570,455),(1570,600)],fill=AMBER,width=10); d.polygon([(1570,640),(1548,604),(1592,604)],fill=AMBER)
node(d,1570,780,110,GREEN,"maior","sim","✓")
im.save(f"{OUT}/v2-5.png")
# 6 terminal full-bleed
im=Image.new("RGB",(W,H),(16,18,24)); d=ImageDraw.Draw(im)
d.rectangle([0,0,W,72],fill=(32,36,46)); center(d,W//2,16,"aluno@byteabyte: ~/byte-a-byte",F(34,mono=True),GREY)
tl=[("$ python3 erro.py",WHITE),("menor de idade",RED),("",WHITE),("$ diff -u erro.py correto.py",WHITE),("-if idade > 18:",RED),("+if idade >= 18:",GREEN),("",WHITE),("$ python3 correto.py",WHITE),("maior de idade",GREEN)]
y=150
for t,c in tl: d.text((90,y),t,font=F(58,mono=True),fill=c); y+=98
im.save(f"{OUT}/v2-6.png")
# contact sheet 3x2
sheet=Image.new("RGB",(1920,720),BG)
for i in range(6):
    f=Image.open(f"{OUT}/v2-{i+1}.png").resize((640,360))
    sheet.paste(f,((i%3)*640,(i//3)*360))
sheet.save(os.path.expanduser("~/workspace/proactivity/frames-v2-contato.png"))
print("ok",sorted(os.listdir(OUT)))
