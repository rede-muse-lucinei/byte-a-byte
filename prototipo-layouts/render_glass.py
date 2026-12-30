# Render determinístico do template glass espelhando a timeline de index-glass.html.
# Glass simulado em Pillow: fundo escuro profundo + orbes de cor desfocados,
# cards translúcidos RGBA com borda luminosa e highlight superior, glow no ativo.
# Lacuna: Chrome headless bloqueado (Hatch WebGL domain policy) — backdrop-filter
# real só no navegador; MP4 aproxima o mesmo estado função pura de t.
import subprocess, json, hashlib, os, math, re
from PIL import Image, ImageDraw, ImageFont, ImageFilter
base=os.path.expanduser('~/workspace/canal-youtube/prototipo-mira')
os.makedirs(f'{base}/frames-glass',exist_ok=True)
W,H,FPS,DUR=1920,1080,30,6.28; N=int(DUR*FPS)
def font(s,bold=False):
    p='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    return ImageFont.truetype(p,s) if os.path.exists(p) else ImageFont.load_default()
clamp=lambda x:max(0,min(1,x)); ease=lambda x:1-(1-clamp(x))**3; seg=lambda t,a,b:ease((t-a)/(b-a))

def make_bg():
    img=Image.new('RGB',(W,H),(4,6,15))
    d=ImageDraw.Draw(img)
    for y in range(H):  # gradiente vertical profundo
        k=y/H; d.line([(0,y),(W,y)],fill=(int(4+6*k),int(6+9*k),int(15+21*k)))
    orbs=Image.new('RGBA',(W,H),(0,0,0,0)); od=ImageDraw.Draw(orbs)
    for cx,cy,r,c,a in [(307,324,430,(59,130,246),120),(960,238,400,(245,158,11),92),
                        (1651,389,370,(34,197,94),102),(960,1242,540,(99,102,241),96)]:
        od.ellipse([cx-r,cy-r,cx+r,cy+r],fill=c+(a,))
    img=Image.alpha_composite(img.convert('RGBA'),orbs.filter(ImageFilter.GaussianBlur(150)))
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    for x in range(0,W,64): d.line([(x,0),(x,H)],fill=(255,255,255,13))
    for y in range(0,H,64): d.line([(0,y),(W,y)],fill=(255,255,255,13))
    img.alpha_composite(ov)
    return img
BGIMG=make_bg()

def glass_card(img,x,y,w,h):
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    d.rounded_rectangle([x+6,y+18,x+w+6,y+h+18],radius=32,fill=(0,0,0,110))  # sombra
    ov=ov.filter(ImageFilter.GaussianBlur(22)); img.alpha_composite(ov)
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    d.rounded_rectangle([x,y,x+w,y+h],radius=32,fill=(255,255,255,26),outline=(255,255,255,58),width=1)
    d.line([(x+34,y+1),(x+w-34,y+1)],fill=(255,255,255,86),width=2)  # highlight superior
    img.alpha_composite(ov)

STATIC=BGIMG.copy()
ImageDraw.Draw(STATIC).text((70,28),'BYTE A BYTE · se isso, então aquilo',font=font(34,True),fill=(238,242,255,255))
for (x,w,lab) in [(70,430,'1 · DADO'),(560,760,'2 · PERGUNTA'),(1380,470,'3 · CAMINHOS')]:
    glass_card(STATIC,x,90,w,900)
    ImageDraw.Draw(STATIC).text((x+32,114),lab,font=font(26,True),fill=(199,214,255,225))

def node(img,cx,cy,r,tint,ring,txt,ts,label,sub,k,alpha=1.0,glow=0):
    if k<=0: return
    cy=cy+36*(1-k); r=r*(.94+.06*k); a=int(255*k*alpha)
    if glow>0:
        ov=Image.new('RGBA',(W,H),(0,0,0,0)); od=ImageDraw.Draw(ov)
        gr=r+46+16*glow; od.ellipse([cx-gr,cy-gr,cx+gr,cy+gr],fill=(74,222,128,int(120*glow)))
        box=(max(0,int(cx-gr-140)),max(0,int(cy-gr-140)),min(W,int(cx+gr+140)),min(H,int(cy+gr+140)))
        img.alpha_composite(ov.crop(box).filter(ImageFilter.GaussianBlur(46)),box[:2])
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=tint+(int(a*.52),),outline=(255,255,255,int(a*.62)),width=2)
    d.arc([cx-r+3,cy-r+3,cx+r-3,cy+r-3],start=200,end=340,fill=(255,255,255,int(a*.75)),width=3)
    d.ellipse([cx-r,cy-r,cx+r,cy+r],outline=ring+(int(a*.85),),width=2)
    img.alpha_composite(ov); d=ImageDraw.Draw(img)
    f=font(ts,True); bb=d.textbbox((0,0),txt,font=f)
    d.text((cx-(bb[2]-bb[0])/2,cy-(bb[3]-bb[1])/2-bb[1]),txt,font=f,fill=(238,242,255,a))
    f=font(40,True); bb=d.textbbox((0,0),label,font=f)
    d.text((cx-(bb[2]-bb[0])/2,cy+r+22),label,font=f,fill=(238,242,255,a))
    f=font(28); bb=d.textbbox((0,0),sub,font=f)
    d.text((cx-(bb[2]-bb[0])/2,cy+r+78),sub,font=f,fill=(190,205,240,int(a*.92)))

def arrow(img,p1,p2,k,color,dash=False,alpha=1.0):
    if k<=0: return
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    x=p1[0]+(p2[0]-p1[0])*k; y=p1[1]+(p2[1]-p1[1])*k
    if dash:
        steps=24
        for i in range(int(steps*k)):
            if i%2==0:
                a=(p1[0]+(p2[0]-p1[0])*i/steps,p1[1]+(p2[1]-p1[1])*i/steps)
                b=(p1[0]+(p2[0]-p1[0])*(i+1)/steps,p1[1]+(p2[1]-p1[1])*(i+1)/steps)
                d.line([a,b],fill=color+(int(255*alpha),),width=7)
    else:
        d.line([p1,(x,y)],fill=color+(int(255*alpha),),width=7)
        if k>0.92: d.polygon([(x,y),(x-26,y-15),(x-26,y+15)],fill=color+(255,))
    img.alpha_composite(ov)

def badge(img,cx,cy,n,k):
    if k<=0: return
    ov=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(ov)
    d.ellipse([cx-32,cy-32,cx+32,cy+32],fill=(245,158,11,int(235*k)),outline=(255,255,255,int(160*k)),width=2)
    img.alpha_composite(ov); d=ImageDraw.Draw(img)
    f=font(34,True); bb=d.textbbox((0,0),n,font=f)
    d.text((cx-(bb[2]-bb[0])/2,cy-(bb[3]-bb[1])/2-bb[1]),n,font=f,fill=(32,21,3,int(255*k)))

for i in range(N):
    t=i/FPS; img=STATIC.copy()
    node(img,285,430,95,(59,130,246),(96,165,250),'18',84,'idade = 18','o dado entra',seg(t,.10,.70),glow=.45*seg(t,.10,.70))
    arrow(img,(455,430),(695,430),seg(t,.70,1.20),(96,165,250)); badge(img,532,400,'1',seg(t,.70,.95))
    node(img,940,430,95,(245,158,11),(251,191,36),'>=',64,'idade >= 18 ?','maior ou igual inclui o 18',seg(t,1.20,1.90),glow=.45*seg(t,1.20,1.90))
    badge(img,1212,400,'2',seg(t,1.90,2.15))
    pulse=1+0.035*math.sin((t-4.8)*math.pi*2/1.2) if t>4.8 else 1
    glow=(0.65+0.35*math.sin((t-4.8)*math.pi*2/1.2)) if t>4.8 else (0.55*seg(t,4.10,4.80))
    node(img,1615,300,80*pulse,(34,197,94),(74,222,128),'✓',64,'SIM','maior de idade',seg(t,2.60,3.20),glow=glow)
    node(img,1615,680,80,(190,24,93),(251,113,133),'✕',64,'NÃO','menor de idade',seg(t,2.60,3.20),alpha=.38 if t>4.1 else 1)
    arrow(img,(1185,470),(1440,680),seg(t,3.20,3.90),(251,113,133),dash=True,alpha=.35)
    arrow(img,(1185,430),(1440,300),seg(t,4.10,4.80),(74,222,128)); badge(img,1352,270,'3',seg(t,4.10,4.35))
    img.convert('RGB').save(f'{base}/frames-glass/f-{i:04d}.png')
print('frames',N)
ev=[]
def run(cmd):
    r=subprocess.run(cmd,capture_output=True,text=True); ev.append({'comando':' '.join(cmd),'exit':r.returncode}); print(cmd[0],r.returncode); return r
run(['ffmpeg','-y','-framerate',str(FPS),'-i',f'{base}/frames-glass/f-%04d.png','-i',f'{base}/audio.wav','-c:v','libx264','-pix_fmt','yuv420p','-r',str(FPS),'-c:a','aac','-shortest',f'{base}/bruto-glass.mp4'])
r=run(['ffmpeg','-i',f'{base}/bruto-glass.mp4','-af','loudnorm=I=-14:TP=-1:LRA=11:print_format=json','-f','null','-'])
m=re.search(r'\{\s*"input_i".*?\}',r.stderr,re.S); meas=json.loads(m.group(0)) if m else {}
run(['ffmpeg','-y','-i',f'{base}/bruto-glass.mp4','-af',f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={meas.get('input_i','-20')}:measured_TP={meas.get('input_tp','-2')}:measured_LRA={meas.get('input_lra','5')}:measured_thresh={meas.get('input_thresh','-30')}:offset={meas.get('target_offset','0')}:linear=true",'-c:v','copy','-c:a','aac',f'{base}/prototipo-mira-glass.mp4'])
sha=lambda p:hashlib.sha256(open(p,'rb').read()).hexdigest()
dur=lambda p:float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip())
old=json.load(open(f'{base}/manifesto.json'))
man=dict(old)
man['template']='escuro glassmorphism estilo Mira original (método adaptado, sem código/templates do Mira): fundo escuro profundo com orbes de cor, cards translúcidos com blur simulado e borda luminosa, glow no caminho ativo; anterior preservado em index.html/prototipo-mira.mp4'
man['metodo_glass']='index-glass.html autossuficiente (backdrop-filter real no navegador, estado função pura de t, mesma timeline/fala/áudio reaproveitado audio.wav); MP4 renderizado frame a frame via Pillow com glass simulado — Chrome headless bloqueado no ambiente (Hatch WebGL domain policy)'
man['duracao_video_glass_s']=dur(f'{base}/prototipo-mira-glass.mp4')
man['loudnorm_medido_input_i_glass']=meas.get('input_i')
man['arquivos'].update({f:sha(f'{base}/{f}') for f in ['index-glass.html','prototipo-mira-glass.mp4','render_glass.py']})
man['evidencia_glass']=ev
man['lacunas']=['Chrome headless bloqueado nesta VM: backdrop-filter/blur real do HTML não renderizado no MP4; Pillow simula translucidez/glow, divergência possível de fonte e glass',
 'Sincronia elemento/fala por construção determinística, sem alinhamento forçado palavra a palavra',
 'Nenhum código/template do Mira usado, só o método; licença deles segue em conflito (PolyForm Noncommercial vs MIT na doc)']
json.dump(man,open(f'{base}/manifesto.json','w'),indent=2,ensure_ascii=False)
json.dump(man,open(f'{base}/manifesto-glass.json','w'),indent=2,ensure_ascii=False)
print(json.dumps({'duracao_video_glass_s':man['duracao_video_glass_s'],'loudnorm_input_i':meas.get('input_i'),
 'arquivos_glass':{f:man['arquivos'][f] for f in ['index-glass.html','prototipo-mira-glass.mp4']}},indent=2))
