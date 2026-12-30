# Render determinístico dos 3 layouts (A zonas Zach, B catraca, C código+terminal)
# espelhando a timeline dos HTML. Pillow frame a frame: Chrome headless bloqueado
# nesta VM (Hatch WebGL domain policy). Sem código/templates do Mira.
import subprocess, json, hashlib, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
base=os.path.expanduser('~/workspace/canal-youtube/prototipo-mira')
W,H,FPS,DUR=1920,1080,30,6.28; N=int(DUR*FPS)
def font(s,bold=False,mono=False):
    p=('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf' if bold else
       '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf') if mono else \
      ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else
       '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf')
    return ImageFont.truetype(p,s)
clamp=lambda x:max(0.,min(1.,x)); seg=lambda t,a,b:1-(1-clamp((t-a)/(b-a)))**3
def text(d,cx,y,s,f,fill):
    bb=d.textbbox((0,0),s,font=f); d.text((cx-(bb[2]-bb[0])/2,y),s,font=f,fill=fill)
def alpha(img,drawfn):
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); drawfn(ImageDraw.Draw(ov)); img.alpha_composite(ov)
def node(img,cx,cy,r,fill,ring,txt,ts,k,alpha_=1.0,glow=0,txtcolor=(238,242,255)):
    if k<=0:return
    cy+=36*(1-k); a=int(255*k*alpha_)
    if glow>0:
        ov=Image.new('RGBA',(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov); gr=r+52+16*glow
        od.ellipse([cx-gr,cy-gr,cx+gr,cy+gr],fill=(34,197,94,int(115*glow)))
        box=(max(0,int(cx-gr-130)),max(0,int(cy-gr-130)),min(W,int(cx+gr+130)),min(H,int(cy+gr+130)))
        img.alpha_composite(ov.crop(box).filter(ImageFilter.GaussianBlur(44)),box[:2])
    def dr(d):
        d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=fill+(int(a*.55),),outline=ring+(a,),width=5)
    alpha(img,dr); d=ImageDraw.Draw(img); f=font(ts,True); bb=d.textbbox((0,0),txt,font=f)
    d.text((cx-(bb[2]-bb[0])/2,cy-(bb[3]-bb[1])/2-bb[1]),txt,font=f,fill=txtcolor+(a,))
def arrow(img,p1,p2,k,color,dash=False,alpha_=1.0):
    if k<=0:return
    def dr(d):
        if dash:
            steps=24
            for i in range(int(steps*k)):
                if i%2==0:
                    a=(p1[0]+(p2[0]-p1[0])*i/steps,p1[1]+(p2[1]-p1[1])*i/steps)
                    b=(p1[0]+(p2[0]-p1[0])*(i+1)/steps,p1[1]+(p2[1]-p1[1])*(i+1)/steps)
                    d.line([a,b],fill=color+(int(255*alpha_),),width=8)
        else:
            x=p1[0]+(p2[0]-p1[0])*k; y=p1[1]+(p2[1]-p1[1])*k
            d.line([p1,(x,y)],fill=color+(int(255*alpha_),),width=9)
            ang=math.atan2(p2[1]-p1[1],p2[0]-p1[0])
            for da in (2.65,-2.65):
                d.line([(x,y),(x+34*math.cos(ang+da),y+34*math.sin(ang+da))],
                       fill=color+(int(255*alpha_),),width=9)
    alpha(img,dr)
def badge(img,cx,cy,n,k):
    if k<=0:return
    a=int(255*k)
    alpha(img,lambda d:d.ellipse([cx-29,cy-29,cx+29,cy+29],fill=(245,158,11,a)))
    d=ImageDraw.Draw(img); text(d,cx,cy-23,str(n),font(32,True),(17,24,39,a))

# ---------- A: zonas quadro inteiro estilo Zach ----------
def bg_a():
    img=Image.new('RGBA',(W,H),(11,18,32,255)); d=ImageDraw.Draw(img)
    zones=[(0,560,(18,38,77),(11,24,52),'DADO',(147,197,253)),
           (560,1280,(58,42,8),(29,22,5),'PERGUNTA',(252,211,77)),
           (1280,1920,(13,43,26),(7,26,16),'CAMINHOS',(134,239,172))]
    for x0,x1,top,bot,lab,lc in zones:
        for y in range(1066):
            k=y/1066; d.line([(x0,y),(x1,y)],fill=tuple(int(top[i]+(bot[i]-top[i])*k) for i in range(3))+(255,))
        d.text((x0+40,34),lab,font=font(30,True),fill=lc+(255,))
        if x0:d.line([(x0,0),(x0,1066)],fill=(255,255,255,34),width=2)
    d.rectangle([0,1066,W,H],fill=(7,13,26,255)); return img
BGA=bg_a()
def frame_a(t):
    img=BGA.copy()
    arrow(img,(430,500),(700,500),seg(t,.7,1.2),(245,158,11))
    arrow(img,(1140,470),(1420,340),seg(t,2.6,3.2),(34,197,94))
    arrow(img,(1140,540),(1420,700),seg(t,3.2,3.8),(100,116,139),dash=True,alpha_=.6)
    badge(img,529,469,1,seg(t,.7,1)); badge(img,1239,429,2,seg(t,1.2,1.5)); badge(img,1239,629,3,seg(t,2.6,2.9))
    k=seg(t,.1,.7); node(img,280,500,150,(29,78,216),(96,165,250),'18',118,k)
    d=ImageDraw.Draw(img); a=int(255*k)
    text(d,280,690,'idade',font(42,True),(238,242,255,a)); text(d,280,750,'o valor que entra',font(29),(185,198,232,a))
    k=seg(t,1.2,1.9); node(img,920,500,190,(245,158,11),(245,158,11),'≥ 18?',100,k)
    d=ImageDraw.Draw(img); a=int(255*k)
    text(d,920,730,'idade ≥ 18',font(42,True),(238,242,255,a))
    text(d,920,790,'maior ou igual inclui o dezoito',font(29),(185,198,232,a))
    glow=(.65+.35*math.sin((t-4.8)*4)) if t>4.1 else 0
    k=seg(t,2.6,3.3); node(img,1600,340,150,(34,197,94),(34,197,94),'SIM',82,k,glow=glow)
    d=ImageDraw.Draw(img); text(d,1600,520,'maior de idade',font(42,True),(238,242,255,int(255*k)))
    node(img,1600,740,150,(51,65,85),(100,116,139),'NÃO',82,seg(t,3.2,3.9),alpha_=.45,txtcolor=(148,163,184))
    ImageDraw.Draw(img).rectangle([0,1066,int(W*clamp(t/DUR)),H],fill=(245,158,11,255))
    return img

# ---------- B: metáfora da catraca ----------
def bg_b():
    img=Image.new('RGBA',(W,H),(15,23,42,255)); d=ImageDraw.Draw(img)
    for y in range(778):
        k=y/778; d.line([(0,y),(W,y)],fill=(int(23+8*k),int(37+10*k),int(84-20*k),255))
    d.rectangle([0,778,W,H],fill=(30,41,59,255))
    for x in range(0,W,160): d.line([(x,778),(x,H)],fill=(27,38,56,255),width=3)
    return img
BGB=bg_b()
def frame_b(t):
    img=BGB.copy(); d=ImageDraw.Draw(img)
    # portas NÃO / SIM
    for x,lab,sub,fill,ring,k,glow in [
        (90,'NÃO','menor de idade',(31,41,55),(100,116,139),.25+.35*seg(t,3.2,3.9),0),
        (1390,'SIM','maior de idade',(20,83,45),(34,197,94),.25+.75*seg(t,2.6,3.3),
         (.6+.4*math.sin((t-4.8)*4)) if t>4.1 else 0)]:
        if glow>0:
            ov=Image.new('RGBA',(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
            od.rounded_rectangle([x-24,276,x+414,844],radius=34,fill=(34,197,94,int(105*glow)))
            box=(x-160,140,x+550,980); img.alpha_composite(ov.crop(box).filter(ImageFilter.GaussianBlur(42)),box[:2])
        a=int(255*k)
        alpha(img,lambda dd,x=x,fill=fill,ring=ring,a=a:(
            dd.rounded_rectangle([x,300,x+390,820],radius=28,fill=fill+(a,),outline=ring+(a,),width=6)))
        d=ImageDraw.Draw(img)
        text(d,x+195,336,lab,font(76,True),(248,250,252,a)); text(d,x+195,440,sub,font(32),(203,213,225,a))
    # placa da pergunta
    k=seg(t,1.2,1.8)
    if k>0:
        y=70-30*(1-k); a=int(255*k)
        alpha(img,lambda dd:dd.rounded_rectangle([690,y,1230,y+170],radius=22,fill=(245,158,11,a)))
        d=ImageDraw.Draw(img)
        text(d,960,y+24,'idade ≥ 18?',font(58,True),(17,24,39,a))
        text(d,960,y+104,'maior ou igual inclui o dezoito',font(28,True),(17,24,39,a))
    # poste + braço da catraca
    alpha(img,lambda dd:dd.rounded_rectangle([980,390,1034,820],radius=20,fill=(203,213,225,255)))
    ang=math.radians(-72*seg(t,4.1,4.8)); x0,y0=1010,517
    def arm(dd):
        for i in range(8):
            p=(x0+350*i/8*math.cos(ang),y0+350*i/8*math.sin(ang))
            q=(x0+350*(i+1)/8*math.cos(ang),y0+350*(i+1)/8*math.sin(ang))
            dd.line([p,q],fill=((239,68,68) if i%2==0 else (248,250,252))+(255,),width=34)
    alpha(img,arm)
    # pessoa-token 18 andando até a porta SIM
    k=seg(t,.1,.5)
    if k>0:
        cx=235+560*seg(t,.1,1.2)+470*seg(t,4.1,5.6); a=int(255*k)
        alpha(img,lambda dd:(
            dd.rounded_rectangle([cx-75,548,cx+75,738],radius=60,fill=(59,130,246,a)),
            dd.ellipse([cx-60,430,cx+60,550],fill=(251,191,36,a))))
        d=ImageDraw.Draw(img)
        text(d,cx,462,'18',font(56,True),(17,24,39,a))
        text(d,cx,752,'idade = 18',font(34,True),(248,250,252,a))
    k=seg(t,2.6,3.2); d=ImageDraw.Draw(img)
    text(d,960,990,'A catraca só abre para quem passa na pergunta.',font(40,True),(248,250,252,int(255*k)))
    return img

# ---------- C: split código + diagrama + terminal ----------
def bg_c():
    img=Image.new('RGBA',(W,H),(2,6,23,255)); d=ImageDraw.Draw(img)
    for (x,y,w,h,fill) in [(56,56,1040,968,(15,23,42)),(1140,56,724,470,(15,23,42)),(1140,562,724,462,(0,0,0))]:
        d.rounded_rectangle([x,y,x+w,y+h],radius=24,fill=fill+(255,),outline=(30,41,59,255),width=2)
    d.text((86,78),'● ● ●   decisao.py',font=font(27,True),fill=(148,163,184,255))
    d.line([(56,132),(1096,132)],fill=(30,41,59,255),width=2)
    d.text((1170,78),'O QUE O PROGRAMA DECIDE',font=font(27,True),fill=(148,163,184,255))
    d.line([(1140,132),(1864,132)],fill=(30,41,59,255),width=2)
    d.text((1170,584),'TERMINAL',font=font(27,True),fill=(148,163,184,255))
    d.line([(1140,638),(1864,638)],fill=(30,41,59,255),width=2)
    return img
BGC=bg_c()
CODE=[(1,[('idade = ',(226,232,240)),('18',(251,191,36))]),
      (2,[('if',(192,132,252)),(' idade >= ',(226,232,240)),('18',(251,191,36)),(':',(226,232,240))]),
      (3,[('    ',(226,232,240)),('print',(96,165,250)),('("',(226,232,240)),('maior de idade',(74,222,128)),('")',(226,232,240))]),
      (4,[('else',(192,132,252)),(':',(226,232,240))]),
      (5,[('    ',(226,232,240)),('print',(96,165,250)),('("',(226,232,240)),('menor de idade',(74,222,128)),('")',(226,232,240))])]
def frame_c(t):
    img=BGC.copy(); k=seg(t,.1,.6); a=int(255*k)
    hi=seg(t,1.2,1.8)
    if hi>0:
        alpha(img,lambda dd:dd.rounded_rectangle([76,176+73,1076,176+146],radius=14,
              fill=(245,158,11,int(72*hi))))
    d=ImageDraw.Draw(img); f=font(44,mono=True)
    for i,(n,parts) in enumerate(CODE):
        y=176+i*73; x=96
        d.text((x,y),str(n),font=f,fill=(71,85,105,a)); x+=118
        for s,c in parts:
            d.text((x,y),s,font=f,fill=c+(a,)); x+=d.textlength(s,font=f)
    # diagrama lateral
    k=seg(t,2.6,3.2); a=int(255*k); d=ImageDraw.Draw(img)
    text(d,1502,186,'18  →  ≥ 18?',font(64,True),(226,232,240,a))
    text(d,1502,286,'maior ou igual inclui o dezoito',font(30),(148,163,184,a))
    glow=(.65+.35*math.sin((t-4.8)*4)) if t>4.1 else 0
    if glow>0 and k>0:
        ov=Image.new('RGBA',(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
        od.rounded_rectangle([1240,350,1480,456],radius=53,fill=(34,197,94,int(110*glow)))
        box=(1110,220,1610,586); img.alpha_composite(ov.crop(box).filter(ImageFilter.GaussianBlur(40)),box[:2])
    def pill(x,lab,fill,ring,aa,tc):
        alpha(img,lambda dd:dd.rounded_rectangle([x,356,x+220,450],radius=47,fill=fill+(aa,),outline=ring+(aa,),width=4))
        text(ImageDraw.Draw(img),x+110,376,lab,font(44,True),tc+(aa,))
    if k>0:
        pill(1252,'SIM',(20,83,45),(34,197,94),a,(226,232,240))
        pill(1532,'NÃO',(30,41,59),(100,116,139),int(255*(.35+.25*seg(t,3.2,3.9))),(148,163,184))
    # terminal digitando a saída
    k=seg(t,3.4,4.0); a=int(255*k); d=ImageDraw.Draw(img); fm=font(40,mono=True)
    d.text((1178,676),'$ python decisao.py',font=fm,fill=(74,222,128,a))
    out='maior de idade'; shown=out[:int(len(out)*seg(t,4.1,5.2))]
    d.text((1178,740),shown,font=fm,fill=(74,222,128,255))
    if int(t*2)%2==0:
        cx=1178+d.textlength(shown,font=fm)+6
        d.rectangle([cx,742,cx+22,784],fill=(74,222,128,255))
    return img

LAYOUTS=[('a-zonas',frame_a,'layout-a-zonas.html','layout-a-zonas.mp4'),
         ('b-catraca',frame_b,'layout-b-catraca.html','layout-b-catraca.mp4'),
         ('c-codigo-terminal',frame_c,'layout-c-codigo-terminal.html','layout-c-codigo-terminal.mp4')]
evidencia=[]; arquivos={}; finais={}
for name,fn,html,mp4 in LAYOUTS:
    fdir=f'{base}/frames-{name}'; os.makedirs(fdir,exist_ok=True)
    for i in range(N):
        img=fn(i/FPS).convert('RGB'); img.save(f'{fdir}/f-{i:04d}.png')
        if i==N-6: finais[name]=img.copy()
    bruto=f'{base}/bruto-{name}.mp4'
    for cmd in [
        ['ffmpeg','-y','-framerate','30','-i',f'{fdir}/f-%04d.png','-i',f'{base}/audio.wav',
         '-c:v','libx264','-pix_fmt','yuv420p','-r','30','-c:a','aac','-shortest',bruto],
        ['ffmpeg','-y','-i',bruto,'-af',
         'loudnorm=I=-14:TP=-1:LRA=11:measured_I=-22.85:measured_TP=-8.78:measured_LRA=3.70:measured_thresh=-32.99:offset=1.08:linear=true',
         '-c:v','copy','-c:a','aac',f'{base}/{mp4}']]:
        r=subprocess.run(cmd,capture_output=True)
        evidencia.append({'comando':' '.join(cmd),'exit':r.returncode})
        assert r.returncode==0, r.stderr[-500:]
# folha de contato: glass + A + B + C (frame final de cada)
glass=Image.open(f'{base}/frames-glass/f-0180.png').convert('RGB')
cells=[('GLASS (aprovado)',glass),('A · ZONAS ZACH',finais['a-zonas']),
       ('B · CATRACA (metáfora)',finais['b-catraca']),('C · CÓDIGO+TERMINAL',finais['c-codigo-terminal'])]
sheet=Image.new('RGB',(1920,1180),(10,14,24)); d=ImageDraw.Draw(sheet)
for i,(lab,im) in enumerate(cells):
    x,y=(i%2)*960,(i//2)*590
    sheet.paste(im.resize((920,518)),(x+20,y+56))
    d.text((x+20,y+14),lab,font=font(30,True),fill=(238,242,255))
sheet.save(f'{base}/folha-layouts.png')
for f in ['layout-a-zonas.html','layout-a-zonas.mp4','layout-b-catraca.html','layout-b-catraca.mp4',
          'layout-c-codigo-terminal.html','layout-c-codigo-terminal.mp4','folha-layouts.png','render_layouts.py']:
    arquivos[f]=hashlib.sha256(open(f'{base}/{f}','rb').read()).hexdigest()
man={'cena':'Ep.4 fronteira idade>=18 (1 cena) — 3 layouts além do glass aprovado',
 'fala':'Dezoito é a fronteira. Maior ou igual inclui o dezoito, então o caminho sim acende.',
 'audio':'audio.wav reaproveitado (mesma fala/timeline do glass)','duracao_video_s':6.3,'fps':30,
 'resolucao':'1920x1080','frames_por_layout':N,'loudnorm_alvo':'I=-14 uma vez (medido input_i -22.85 no glass)',
 'timeline_elementos_s':{'dado':0.1,'fluxo1':0.7,'pergunta':1.2,'caminhos':2.6,'caminho_nao_tracejado':3.2,'sim_acende':4.1,'loop_pulso':4.8},
 'layouts':{
  'A':'zonas quadro inteiro estilo Zach: DADO/PERGUNTA/CAMINHOS edge-to-edge, nós grandes, fluxo numerado âmbar, barra de progresso',
  'B':'metáfora cotidiana: pessoa-token 18 anda até a catraca, placa idade>=18, braço abre e ela entra na porta SIM; NÃO apagada',
  'C':'split código+terminal: editor numerado com linha do if destacada, diagrama lateral SIM/NÃO, terminal digitando a saída real'},
 'arquivos':arquivos,'evidencia':evidencia,
 'lacunas':['Chrome headless bloqueado nesta VM: MP4 renderizado frame a frame via Pillow espelhando os HTML; divergência possível de fonte/efeitos',
            'Sincronia elemento/fala por construção determinística, sem alinhamento forçado palavra a palavra',
            'Terminal do layout C é representação desenhada da saída, não cast/gravação real DEBXP',
            'Nenhum código/template do Mira usado, só o método; licença deles segue em conflito (PolyForm Noncommercial vs MIT na doc)']}
json.dump(man,open(f'{base}/manifesto-layouts.json','w'),ensure_ascii=False,indent=2)
print(json.dumps({'arquivos':arquivos,'exits':[e['exit'] for e in evidencia]},indent=1))
