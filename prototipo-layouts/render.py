# Render determinístico frame a frame espelhando a timeline do index.html.
# Lacuna: Chrome headless bloqueado (Hatch WebGL domain policy); HTML é a fonte
# jogável no navegador, MP4 sai do mesmo estado função pura de t via Pillow.
import subprocess, json, hashlib, os, math, re
from PIL import Image, ImageDraw, ImageFont
base=os.path.expanduser('~/workspace/canal-youtube/prototipo-mira')
W,H,FPS,DUR=1920,1080,30,6.28; N=int(DUR*FPS)
def font(s,bold=False):
    for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']:
        if os.path.exists(p): return ImageFont.truetype(p,s)
    return ImageFont.load_default()
clamp=lambda x:max(0,min(1,x)); ease=lambda x:1-(1-clamp(x))**3; seg=lambda t,a,b:ease((t-a)/(b-a))
def lerp(c1,c2,k): return tuple(int(a+(b-a)*k) for a,b in zip(c1,c2))
BG=(11,16,32)
def node(d,cx,cy,r,fill,ring,txt,ts,label,sub,k,alpha=1.0,glow=0):
    if k<=0: return
    cy=cy+36*(1-k); r=r*(.94+.06*k)
    if glow>0:
        for i in range(6,0,-1): d.ellipse([cx-r-i*7,cy-r-i*7,cx+r+i*7,cy+r+i*7],outline=lerp(BG,(46,204,113),glow*.10))
    d.ellipse([cx-r,cy-r,cx+r,cy+r],fill=lerp(BG,fill,k*alpha),outline=lerp(BG,ring,k*alpha),width=5)
    f=font(ts,True); bb=d.textbbox((0,0),txt,font=f)
    d.text((cx-(bb[2]-bb[0])/2,cy-(bb[3]-bb[1])/2-bb[1]),txt,font=f,fill=lerp(BG,(240,244,255),k*alpha))
    f=font(40,True); bb=d.textbbox((0,0),label,font=f)
    d.text((cx-(bb[2]-bb[0])/2,cy+r+22),label,font=f,fill=lerp(BG,(232,236,248),k*alpha))
    f=font(28); bb=d.textbbox((0,0),sub,font=f)
    d.text((cx-(bb[2]-bb[0])/2,cy+r+78),sub,font=f,fill=lerp(BG,(159,176,216),k*alpha))
def arrow(d,p1,p2,k,color,dash=False):
    if k<=0: return
    x=p1[0]+(p2[0]-p1[0])*k; y=p1[1]+(p2[1]-p1[1])*k
    if dash:
        steps=24
        for i in range(int(steps*k)):
            if i%2==0:
                a=(p1[0]+(p2[0]-p1[0])*i/steps,p1[1]+(p2[1]-p1[1])*i/steps)
                b=(p1[0]+(p2[0]-p1[0])*(i+1)/steps,p1[1]+(p2[1]-p1[1])*(i+1)/steps)
                d.line([a,b],fill=lerp(BG,color,.35),width=7)
    else:
        d.line([p1,(x,y)],fill=color,width=7)
        if k>0.92: d.polygon([(x,y),(x-26,y-15),(x-26,y+15)],fill=color)
def badge(d,cx,cy,n,k):
    if k<=0: return
    d.ellipse([cx-32,cy-32,cx+32,cy+32],fill=lerp(BG,(255,176,32),k))
    f=font(34,True); bb=d.textbbox((0,0),n,font=f)
    d.text((cx-(bb[2]-bb[0])/2,cy-(bb[3]-bb[1])/2-bb[1]),n,font=f,fill=(32,21,3))
for i in range(N):
    t=i/FPS; img=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(img)
    for x in range(0,W,64): d.line([(x,0),(x,H)],fill=(22,28,48))
    for y in range(0,H,64): d.line([(0,y),(W,y)],fill=(22,28,48))
    d.text((70,28),'BYTE A BYTE · se isso, então aquilo',font=font(34,True),fill=(232,236,248))
    for (x,w,lab) in [(70,430,'1 · DADO'),(560,760,'2 · PERGUNTA'),(1380,470,'3 · CAMINHOS')]:
        d.rounded_rectangle([x,90,x+w,990],radius=28,outline=(52,62,92),width=2,fill=(16,22,44))
        d.text((x+30,112),lab,font=font(26,True),fill=(159,176,216))
    node(d,285,430,95,(18,50,94),(77,163,255),'18',84,'idade = 18','o dado entra',seg(t,.10,.70))
    arrow(d,(455,430),(695,430),seg(t,.70,1.20),(77,163,255)); badge(d,532,400,'1',seg(t,.70,.95))
    node(d,940,430,95,(58,42,8),(255,176,32),'>=',64,'idade >= 18 ?','maior ou igual inclui o 18',seg(t,1.20,1.90))
    badge(d,1212,400,'2',seg(t,1.90,2.15))
    pulse=1+0.035*math.sin((t-4.8)*math.pi*2/1.2) if t>4.8 else 1
    glow=0.6+0.4*math.sin((t-4.8)*math.pi*2/1.2) if t>4.8 else 0
    node(d,1615,300,80*pulse,(13,58,36),(46,204,113),'✓',64,'SIM','maior de idade',seg(t,2.60,3.20),glow=glow)
    node(d,1615,680,80,(42,18,32),(229,83,122),'✕',64,'NÃO','menor de idade',seg(t,2.60,3.20),alpha=.38 if t>4.1 else 1)
    arrow(d,(1185,470),(1440,680),seg(t,3.20,3.90),(229,83,122),dash=True)
    arrow(d,(1185,430),(1440,300),seg(t,4.10,4.80),(46,204,113)); badge(d,1352,270,'3',seg(t,4.10,4.35))
    img.save(f'{base}/frames/f-{i:04d}.png')
print('frames',N)
ev=[]
def run(cmd):
    r=subprocess.run(cmd,capture_output=True,text=True); ev.append({'comando':' '.join(cmd),'exit':r.returncode}); print(cmd[0],r.returncode); return r
run(['ffmpeg','-y','-framerate',str(FPS),'-i',f'{base}/frames/f-%04d.png','-i',f'{base}/audio.wav','-c:v','libx264','-pix_fmt','yuv420p','-r',str(FPS),'-c:a','aac','-shortest',f'{base}/bruto.mp4'])
r=run(['ffmpeg','-i',f'{base}/bruto.mp4','-af','loudnorm=I=-14:TP=-1:LRA=11:print_format=json','-f','null','-'])
m=re.search(r'\{\s*"input_i".*?\}',r.stderr,re.S); meas=json.loads(m.group(0)) if m else {}
run(['ffmpeg','-y','-i',f'{base}/bruto.mp4','-af',f"loudnorm=I=-14:TP=-1:LRA=11:measured_I={meas.get('input_i','-20')}:measured_TP={meas.get('input_tp','-2')}:measured_LRA={meas.get('input_lra','5')}:measured_thresh={meas.get('input_thresh','-30')}:offset={meas.get('target_offset','0')}:linear=true",'-c:v','copy','-c:a','aac',f'{base}/prototipo-mira.mp4'])
sha=lambda p:hashlib.sha256(open(p,'rb').read()).hexdigest()
dur=lambda p:float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip())
man={'cena':'Ep.4 fronteira idade>=18 (1 cena)','fala':'Dezoito é a fronteira. Maior ou igual inclui o dezoito, então o caminho sim acende.',
 'metodo':'HTML autossuficiente (index.html, estado função pura de t, jogável no navegador); MP4 renderizado frame a frame da mesma timeline via Pillow — Chrome headless bloqueado no ambiente (Hatch WebGL domain policy), sem código/templates do Mira',
 'timeline_elementos_s':{'dado':0.10,'fluxo1':0.70,'pergunta':1.20,'caminhos':2.60,'caminho_nao_tracejado':3.20,'sim_acende':4.10,'loop_pulso':4.80},
 'sincronia':'elementos entram nos tempos da timeline por construção determinística (frame = t*30); delta elemento/fala não medido por alinhamento forçado',
 'duracao_audio_s':dur(f'{base}/audio.wav'),'duracao_video_s':dur(f'{base}/prototipo-mira.mp4'),'frames':N,'fps':FPS,'resolucao':'1920x1080',
 'loudnorm_alvo':'I=-14 uma vez','loudnorm_medido_input_i':meas.get('input_i'),
 'arquivos':{f:sha(f'{base}/{f}') for f in ['index.html','audio.wav','prototipo-mira.mp4']},'evidencia':ev}
json.dump(man,open(f'{base}/manifesto.json','w'),indent=2,ensure_ascii=False)
print(json.dumps({k:man[k] for k in ['duracao_audio_s','duracao_video_s','loudnorm_medido_input_i','arquivos']},indent=2))
