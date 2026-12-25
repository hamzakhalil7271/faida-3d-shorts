"""voice -> scenes.json with durations;  compose rendered frames -> final mp4 + cover.
usage: make.py voice ep.json work | compose work out.mp4"""
import asyncio,json,os,subprocess,sys,wave,glob
import numpy as np
HERE=os.path.dirname(os.path.abspath(__file__)); W,H,FPS,SR=1080,1920,24,48000
VOICE='ur-PK-AsadNeural'; RATE='+12%'
def voice(ep,work):
    import edge_tts
    os.makedirs(work,exist_ok=True); E=json.load(open(ep,encoding='utf-8'))
    async def one(t,f):
        for k in range(5):
            try:
                w=[]; c=edge_tts.Communicate(t,VOICE,rate=RATE,boundary='WordBoundary',proxy=os.environ.get('HTTPS_PROXY') or None)
                with open(f,'wb') as o:
                    async for ch in c.stream():
                        if ch['type']=='audio': o.write(ch['data'])
                        elif ch['type']=='WordBoundary': w.append([ch['offset']/1e7,ch['duration']/1e7,ch['text']])
                if w: return w
            except Exception as e: print('tts retry',k,type(e).__name__); await asyncio.sleep(4*(k+1))
        raise SystemExit('voice failed')
    async def go():
        for i,s in enumerate(E['scenes']):
            s['words']=await one(s['text'],f'{work}/v{i}.mp3'); last=s['words'][-1]; s['dur']=round((last[0]+last[1]+(.75 if i==len(E['scenes'])-1 else .42))*FPS)/FPS
    asyncio.run(go()); T=sum(s['dur'] for s in E['scenes']); print('total',round(T,1),'s'); assert 18<T<70,'bad length'
    json.dump(E,open(f'{work}/scenes.json','w',encoding='utf-8'),ensure_ascii=False)
# ---------------- compose
def phrases(words):
    out=[];cur=[]
    for i,w in enumerate(words):
        cur.append(w); gap=words[i+1][0]-(w[0]+w[1]) if i+1<len(words) else 9; ch=sum(len(x[2])+1 for x in cur)
        if gap>.28 or len(cur)>=5 or ch>=21: out.append(cur); cur=[]
    k=0
    while k<len(out)-1:                       # avoid one-word leftovers
        if len(out[k+1])==1 and len(out[k])<=4 and out[k+1][0][0]-(out[k][-1][0]+out[k][-1][1])<.28: out[k]+=out.pop(k+1)
        else: k+=1
    return out
def compose(work,out):
    from PIL import Image,ImageDraw,ImageFont,features
    assert features.check('raqm'),'Pillow needs raqm for Urdu'
    E=json.load(open(f'{work}/scenes.json',encoding='utf-8')); SCN=E['scenes']; key=set(' '.join(E.get('key',[])).split())
    UF=lambda s:ImageFont.truetype(f'{HERE}/NotoNastaliqUrdu.ttf',s)
    def NF(s): f=ImageFont.truetype(f'{HERE}/Baloo2.ttf',s); f.set_variation_by_axes([800]); return f
    INK=(4,14,30,255);YE=(255,214,40,255);WH=(255,255,255,255)
    def cap(ws):
        f=UF(94);sp=24;m=lambda:[f.getlength(w,direction='rtl',language='ur') for w in ws]; l=m();tot=sum(l)+sp*(len(l)-1)
        if tot>960: f=UF(int(94*960/tot));l=m();tot=sum(l)+sp*(len(l)-1)
        im=Image.new('RGBA',(W,330),(0,0,0,0));d=ImageDraw.Draw(im);x=(W+tot)/2
        for w,q in zip(ws,l): d.text((x-q,185),w,font=f,fill=YE if w.strip('،۔؟!') in key else WH,stroke_width=9,stroke_fill=INK,anchor='ls',direction='rtl',language='ur'); x-=q+sp
        return im
    cache={}
    def tag(t,k):
        if (t,k) in cache: return cache[t,k]
        if k=='big': f=NF(200); im=Image.new('RGBA',(int(f.getlength(t))+60,300),(0,0,0,0)); ImageDraw.Draw(im).text((im.width/2,160),t,font=f,fill=YE,stroke_width=12,stroke_fill=INK,anchor='mm')
        else:
            s=86 if k=='hud' else 60; f=NF(s); w=f.getlength(t)
            if w>860: f=NF(int(s*860/w)); w=f.getlength(t)
            im=Image.new('RGBA',(int(w+64),int(s*1.5)),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle((2,2,im.width-3,im.height-3),im.height//2,fill=(3,20,44,205),outline=(0,205,255,255) if k=='hud' else WH,width=4); d.text((32,im.height/2+s*.06),t,font=f,fill=WH if k!='hud' else YE,anchor='lm')
        if len(cache)>400: cache.clear()
        cache[t,k]=im; return im
    vg=np.clip(1.06-.34*(np.hypot(*np.meshgrid(np.linspace(-1,1,W//4),np.linspace(-1,1,H//4)))/1.414)**2.4,0,1); VG=Image.fromarray((255-vg*255).astype('uint8')).resize((W,H),Image.BICUBIC); BLK=Image.new('RGB',(W,H))
    def paste(im,o,cx,cy,s=1.):
        if s!=1: o=o.resize((max(1,int(o.width*s)),max(1,int(o.height*s))),Image.BILINEAR)
        im.paste(o,(int(min(max(cx-o.width/2,10),W-10-o.width)),int(cy-o.height/2)),o)
    pop=lambda t:1 if t>=.16 else .72+.28*(1+2.2*(max(0,t)/.16-1)**3+1.2*(max(0,t)/.16-1)**2)
    p=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-vf','eq=saturation=1.22:contrast=1.07:brightness=0.015,unsharp=5:5:0.5','-c:v','libx264','-crf','20','-maxrate','9M','-bufsize','18M','-preset','fast','-pix_fmt','yuv420p',f'{work}/v.mp4'],stdin=subprocess.PIPE); cover=None
    for i,s in enumerate(SCN):
        n=round(s['dur']*FPS); meta={}; [meta.update(json.load(open(q))) for q in glob.glob(f'{work}/f{i}/meta*.json')]; assert len(meta)>=n,f'scene {i}: {len(meta)}/{n} frames'; ph=[(q[0][0]-.06,cap([w[2] for w in q])) for q in phrases(s['words'])]; seen={}
        for j in range(n):
            t=j/FPS; im=Image.open(f'{work}/f{i}/{j:04d}.jpg').convert('RGB').resize((W,H),Image.LANCZOS); im.paste(BLK,(0,0),VG)
            for a,L in enumerate(meta.get(str(j),[])): seen.setdefault((L['k'],a),t); o=tag(L['t'],L['k']); paste(im,o,L['x']*W,L['y']*H,pop(t-seen[L['k'],a]) if t>.2 or L['k']=='pill' else 1)
            c=[x for x in ph if t>=x[0]]
            if c: paste(im,c[-1][1],W/2,1420,pop(t-c[-1][0]))
            if i==0 and j==min(n-1,int(n*.45)): cover=im.copy()
            p.stdin.write(im.tobytes())
    p.stdin.close(); assert p.wait()==0; cover.save(os.path.splitext(out)[0]+'-cover.jpg',quality=92); audio(work,SCN)
    subprocess.check_call(['ffmpeg','-y','-v','error','-i',f'{work}/v.mp4','-i',f'{work}/mix_n.wav','-c:v','copy','-c:a','aac','-ac','2','-b:a','192k','-shortest','-movflags','+faststart',out]); qc(out)
def audio(work,SCN):
    from scipy.signal import butter,sosfilt
    T=sum(s['dur'] for s in SCN);n=int(T*SR);rng=np.random.default_rng(len(SCN));tt=np.arange(n)/SR;vo=np.zeros(n);fx=np.zeros(n)
    def bp(x,a,b): return sosfilt(butter(2,[a,b],'band',fs=SR,output='sos'),x)
    def add(x,at,g):
        i=int(at*SR)
        if 0<=i<n: x=x[:n-i]; fx[i:i+len(x)]+=g*x/np.max(np.abs(x)+1e-9)
    nz=lambda d:rng.standard_normal(int(d*SR)); A=lambda d:np.arange(int(d*SR))/SR
    def boom(d=1.6,f=48): q=A(d); return np.sin(2*np.pi*np.cumsum(f+90*np.exp(-q*22))/SR)*np.exp(-q*3.2)
    def whoosh(d,up=True): q=np.linspace(0,1,int(d*SR)); return bp(nz(d),250,2600)*(q**3 if up else (1-q)**2)*np.minimum(1,(1-q)*20)
    def blip(f=880): q=A(.09); return np.sin(2*np.pi*f*q)*np.exp(-q*45)
    def bed(d,a,b): return bp(nz(d),a,b)*np.sin(np.linspace(0,np.pi,int(d*SR)))**.5
    x=0
    for i,s in enumerate(SCN):
        D=s['dur'];ty=s['type'];a=subprocess.check_output(['ffmpeg','-v','error','-i',f'{work}/v{i}.mp3','-ac','1','-ar',str(SR),'-f','f32le','-']);a=np.frombuffer(a,np.float32);k=int(x*SR);a=a[:n-k];vo[k:k+len(a)]+=a
        if i: add(whoosh(.45),x-.40,.16); add(boom(1,60),x,.22)
        if ty=='stack':
            c=int(max(2,min(30,s.get('count',5)))); [add(blip(420*2**(j/12)),x+.1+j*D*.62/c,.15) for j in range(c)]
        elif ty=='compare': m=len(s['items']); [add(blip(700+80*j),x+j*D*.82/m+.15,.14) for j in range(m)]
        elif ty=='ocean':
            add(bed(D,200,1400),x,.06)
            if s.get('action','drop')=='drop': ti=D*.35+1.107; add(whoosh(1.1),x+ti-1.12,.28); q=A(2); add(bp(nz(2),180,7000)*np.exp(-q*2.4),x+ti,.42); add(boom(),x+ti,.6)
        elif ty in('dive',): add(bed(D,80,500),x,.10); [add(blip(rng.uniform(300,800)),x+rng.uniform(0,D),rng.uniform(.02,.05)) for _ in range(18)]
        elif ty=='space':
            if s.get('action')=='collide': add(whoosh(1.2),x+D*.55-1.22,.3); add(boom(2.6,34),x+D*.55,.8); add(bp(nz(1.6),60,900)*np.exp(-A(1.6)*2.5),x+D*.55,.45)
            else: add(boom(2.2,40),x+D*.35,.3)
        elif ty=='city':
            ef=s.get('effect','calm'); add(bed(D,*{'wind':(200,1800),'flood':(120,900),'freeze':(500,2500),'quake':(30,120),'meteor':(40,300),'heat':(60,400)}.get(ef,(80,300))),x,{'wind':.35,'quake':.5,'flood':.22,'meteor':.3}.get(ef,.10))
            if ef=='dark': add(boom(2.2,36),x+D*.3,.5)
        elif ty=='zoomout': add(whoosh(D*.5),x,.28); add(boom(2,45),x+D*.52,.4)
        elif ty=='core': add(whoosh(D*.45),x+D*.05,.22); add(boom(2,38),x+D*.5,.4)
        elif ty=='finger': add(whoosh(.7),x+D*.5-.7,.25); add(boom(.9,75),x+D*.5,.6)
        elif ty=='hero' and s.get('motion')=='drop': add(whoosh(.8),x+max(0,D*.28-.8),.25); add(boom(1.2,55),x+D*.28,.6)
        elif ty=='hero' and s.get('motion')=='launch': add(bed(D,40,500),x+.3,.45)
        x+=D
    mu=np.zeros(n)
    for f,g in((55,.5),(82.4,.28),(110,.22),(130.8,.12)): mu+=g*np.sin(2*np.pi*f*tt+.6*np.sin(2*np.pi*.13*tt+f))
    mu*=.75+.25*np.sin(2*np.pi*.1*tt);ar=[220,261.6,329.6,261.6,196,246.9,293.7,246.9];b=.375
    for i in range(int(T/b)):
        j=int(i*b*SR);L=min(n-j,int(.9*SR));q=np.arange(L)/SR;f=ar[(i//8%2)*4+i%4]*2;mu[j:j+L]+=.20*np.exp(-q*5.5)*(np.sin(2*np.pi*f*q)+.3*np.sin(4*np.pi*f*q))
        if i%2==0: L=min(n-j,int(.3*SR));q=np.arange(L)/SR;mu[j:j+L]+=.85*np.exp(-q*13)*np.sin(2*np.pi*np.cumsum(48+70*np.exp(-q*35))/SR)
    e=np.sqrt(sosfilt(butter(2,6,'low',fs=SR,output='sos'),vo**2).clip(0));vo/=np.max(np.abs(vo));mu/=np.max(np.abs(mu));mix=vo*.9+mu*.17*(1-.45*np.clip(e/.06,0,1))+fx*.8*(1-.25*np.clip(e/.06,0,1));mix*=np.minimum(1,(T-tt)/.25);mix=np.tanh(mix*1.05);mix=mix/np.max(np.abs(mix))*.95
    w=wave.open(f'{work}/mix.wav','wb');w.setparams((1,2,SR,0,'NONE',''));w.writeframes((mix*32767).astype('<i2').tobytes());w.close();subprocess.check_call(['ffmpeg','-y','-v','error','-i',f'{work}/mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9','-ar',str(SR),f'{work}/mix_n.wav'])
def qc(out):
    j=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','stream=codec_type,width,height:format=duration,size','-of','json',out])); v=[s for s in j['streams'] if s['codec_type']=='video'][0]; d=float(j['format']['duration'])
    assert (v['width'],v['height'])==(W,H) and any(s['codec_type']=='audio' for s in j['streams']) and 18<d<70,j
    r=subprocess.run(['ffmpeg','-v','info','-i',out,'-vf','blackdetect=d=0.5:pix_th=0.02,freezedetect=n=0.0005:d=1.5','-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
    assert 'black_start' not in r,'black frames'; assert 'freeze_start' not in r,'frozen picture'; mv=[float(l.split('mean_volume:')[1].split()[0]) for l in r.splitlines() if 'mean_volume' in l][0]; assert mv>-28,'too quiet'; print('QC OK',round(d,1),'s',int(j['format']['size'])//1000,'KB mean',mv)
if __name__=='__main__': {'voice':voice,'compose':compose}[sys.argv[1]](*sys.argv[2:])
