# MINA・MOMO の横動画（960×540）: python3 eng.py 番号 still 秒 秒 ... / out 出力.mp4 / len
import sys,os,json,math,hashlib,random,wave,subprocess,urllib.request,urllib.parse,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,skia,cv2
from concurrent.futures import ThreadPoolExecutor
from load import load; from slides import plan
import oto
A=os.environ.get('WK','/tmp/w');W,H,FPS,SR=960,540,20,48000
ID=sys.argv[1];P={p['id']:p for p in load()}[ID];S=plan(P)
U='http://127.0.0.1:50121';VO={'momo':8,'mina':3};TH={'momo':(255,95,165),'mina':(40,185,235)};NM={'momo':'MOMO','mina':'MINA'}
YE,WH,DK,PK=(255,214,63),(255,255,255),(10,12,34),(214,35,75)
TF={'m':skia.Typeface.MakeFromFile(os.environ.get('KF','/root/w/k')+'/MPLUSRounded1c-Black.ttf')}
col=lambda c,a=255:skia.Color(int(c[0]),int(c[1]),int(c[2]),int(max(0,min(255,a))))
clamp=lambda x:min(1,max(0,x));ease=lambda p:(lambda x:x*x*(3-2*x))(clamp(p))
def pop(p): x=clamp(p)-1;return 1+2.2*x**3+1.2*x**2
def fill(c,a=255,b=0):
    p=skia.Paint(AntiAlias=True,Color=col(c,a))
    if b:p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,b))
    return p
def stroke(c,w,a=255,b=0): p=fill(c,a,b);p.setStyle(skia.Paint.kStroke_Style);p.setStrokeWidth(w);p.setStrokeJoin(skia.Paint.kRound_Join);return p
def tw(s,z): return skia.Font(TF['m'],z).measureText(s)
def text(c,s,x,y,z,cc=WH,sw=0,sc=DK,al='l',a=255):
    F=skia.Font(TF['m'],z);w=F.measureText(s);x=x-w/2 if al=='c' else x;m=F.getMetrics();b=y-(m.fAscent+m.fDescent)/2
    if sw:c.drawString(s,x,b,F,stroke(sc,sw,a))
    c.drawString(s,x,b,F,fill(cc,a))
# ---- 声 ----
def post(p,b=None,**q): return urllib.request.urlopen(urllib.request.Request(U+p+'?'+urllib.parse.urlencode(q),data=b'' if b is None else json.dumps(b).encode(),headers={'Content-Type':'application/json'}),timeout=300).read()
def voice(k):
    e=S[k]['s']
    if not e:return np.zeros(0,np.float32)
    key=e['w']+e['y'];f=f'{A}/v2/'+hashlib.md5(key.encode()).hexdigest()+'.wav';t=f+'.txt'
    if not(os.path.exists(f) and os.path.exists(t) and open(t).read()==key):
        q=json.loads(post('/audio_query',text=e['y'],speaker=VO[e['w']]));q.update(speedScale=1.2,intonationScale=1.15,prePhonemeLength=.03,postPhonemeLength=.05,outputSamplingRate=SR,outputStereo=False,pauseLengthScale=.8)
        d=post('/synthesis',q,speaker=VO[e['w']]);open(f,'wb').write(d);open(t,'w').write(key)
    w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
os.makedirs(A+'/v2',exist_ok=True)
AU=list(ThreadPoolExecutor(3).map(voice,range(len(S))))
QJ=json.load(open(f'{A}/sl/{ID}_q.json'));SEG=[];n=0
for k,(s,a) in enumerate(zip(S,AU)):
    d=len(a)/SR+(.6 if s['s'] and s['s']['w']=='momo' else .3) if s['s'] else 1.4+.35*(s['n']-1)
    if s['s'] and s['n']>1: d=max(d,1.2*s['n'])
    if s['q']:d=max(d,min(9,max(4,QJ[str(s['q'])]['len']/13)))   # 問題を読む時間
    if k==len(S)-1:d+=1.4
    f=round(d*FPS);SEG.append((n,f));n+=f
N=n
if sys.argv[2]=='len': print(ID,round(N/FPS,1));raise SystemExit
# ---- 字幕：文ごとに切りかえる ----
def split2(s,z,w):
    if tw(s,z)<=w:return [s]
    b=None
    for i in range(1,len(s)):
        a_=s[i-1];n_=s[i]
        ok=a_ in '、。！？ ' or (re.match('[ぁ-んー]',a_) and re.match('[一-龠ァ-ンA-Za-z0-9√−]',n_))
        if not ok or n_ in '、。！？':continue
        l=max(tw(s[:i],z),tw(s[i:],z))-(z*2.2 if a_ in '、。！？' else 0)
        if b is None or l<b[0]:b=(l,i)
    return [s[:b[1]].strip(),s[b[1]:].strip()] if b else [s]
def caps(k):
    e=S[k]['s']
    if not e:return []
    c=[x for x in re.findall(r'[^。？！]+[。？！]*',e['cap']) if x.strip()];m=[]
    for x in c:
        if m and len(m[-1])+len(x)<=30:m[-1]+=x
        else:m.append(x)
    L=[max(1,len(x)) for x in m];t=0;o=[];D=len(AU[k])/SR
    for x,l in zip(m,L):o.append((t,split2(x.strip().rstrip('。') if not x.count('。')>1 else x.strip(),31,860)));t+=D*l/sum(L)
    return o
CP=[caps(k) for k in range(len(S))]
# ---- 顔 ----
FW,FH=480,324;QX,QY=1180/FW,796/FH
YY,XX=np.mgrid[0:FH,0:FW].astype(np.float32);XX*=QX;YY*=QY
G2=lambda cx,cy,sx,sy:np.exp(-((XX-cx)/sx)**2/2-((YY-cy)/sy)**2/2)
_d=XX-555;HL=np.clip((np.abs(_d)-(430-.25*YY))/150,0,1)*np.clip((YY-120)/560,0,1);HL=HL*HL*(3-2*HL);HR=HL*(_d>0);HL=HL*(_d<0)
FR={'mina':G2(492,280,95,85),'momo':G2(470,170,170,60)};BRP={'mina':((262,110),(642,75)),'momo':((236,110),(642,120))}
BRG={(w,n):(G2(cx,cy,125,27),np.clip((XX-cx)/95,-1,1)*(1 if n==0 else -1)) for w in BRP for n,(cx,cy) in enumerate(BRP[w])}
BR={'n':(0,0),'up':(13,0),'worry':(5,13),'happy':(10,3),'conf':(-3,-9)}
_F={}
def face(w,k,j):
    if (w,k,j) not in _F:_F[w,k,j]=cv2.cvtColor(cv2.resize(cv2.imread(f'{A}/face_{w}_{k}_{j}.png'),(FW,FH),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGBA)
    return _F[w,k,j]
def warp(w,im,T,br,amp):
    a,b=br;mx=XX-(HL+HR)*(13*amp*math.sin(T*2.3))-FR[w]*(6*amp*math.sin(T*2.3-.9));my=YY-(HL+HR)*(3*math.sin(T*4.6))
    if a or b:
        for n_ in(0,1):g,i=BRG[w,n_];my=my+g*(a+b*i)
    return cv2.remap(im,(mx/QX).astype(np.float32),(my/QY).astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def mood(e,first):
    s=e['cap']
    if e['w']=='mina':
        if re.match('えっ|あっ|ホント',s):return 'wow'
        if s.endswith('？') or '…' in s or 'ムリ' in s or 'めんどう' in s:return 'worry'
        return 'happy' if s.endswith('！') else 'n'
    if re.search('ひっかけ|注意|まちがえ|足りません|いけません|忘れ',s):return 'conf'
    return 'up' if first else 'happy' if re.search('気づき|その通り|大丈夫',s) else 'n'
EXT={'n':[(0,'n',None,0)],'up':[(0,'up',None,0)],'worry':[(0,'worry',None,2)],'wow':[(0,'up',6,1),(.6,'happy',None,0)],'conf':[(0,'conf',None,0)],'happy':[(0,'happy',None,0),(.5,'happy',5,0)]}
MD=[mood(s['s'],k<3) if s['s'] else None for k,s in enumerate(S)]
def lev(a,f):
    s=SR//FPS;e=np.array([np.sqrt(np.mean(a[j*s:(j+1)*s]**2)) if (j+1)*s<=len(a) else 0 for j in range(f)])
    if not e.any():return [0]*f
    p=np.percentile(e[e>0],90);return [0 if v<p*.15 else 1 if v<p*.6 else 2 for v in e]
LV=[lev(a,f) for a,(s,f) in zip(AU,SEG)]
LAST={'mina':None,'momo':None}
BX={'mina':(650,18),'momo':(650,228)};PW,PH=296,200
SMP=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kNone)
def person(c,w,k,j,fr):
    e=S[k]['s'];on=bool(e) and e['w']==w and j<len(AU[k])/SR*FPS+3;T=fr/FPS;t=j/FPS;x,y=BX[w];lv=LV[k][j] if on else 0
    off=0 if w=='mina' else 23
    if on:
        D=SEG[k][1]/FPS;r=[q for q in EXT[MD[k]] if q[0]*D<=t];t0,b,ey,m=r[-1];p0=BR[r[-2][1]] if len(r)>1 else(0,0);q=ease((t-t0*D)/.15);br=tuple(u+(v-u)*q for u,v in zip(p0,BR[b]))
        mk={0:lv,1:(5,3,4)[lv],2:(5,1,2)[lv]}[m]
    else:br,ey,mk=(0,0),None,0
    ey=ey or 0
    if ey!=5 and 27<=(fr+off)%58<=30:ey=2
    if mk>=3 and ey in(3,4,5):ey=0
    new=on and (k==0 or not S[k-1]['s'] or S[k-1]['s']['w']!=w);amp=1+.9*(1-ease(t/.6)) if new else 1
    im=skia.Image.fromarray(warp(w,face(w,mk,ey),T+off,br,amp),colorType=skia.kRGBA_8888_ColorType)
    z=1.0+(.05*ease(t/.15) if on else 0)+.01*math.sin(T*2.1+off);bob=-4*abs(math.sin(t*9)) if lv else 0
    c.save();c.translate(x+PW/2,y+PH/2);s_=1.0+(.03*math.sin(math.pi*clamp(t/.22)) if new else 0);c.scale(s_,s_)
    q=skia.Path();[q.moveTo(*v) if i==0 else q.lineTo(*v) for i,v in enumerate([(-PW/2+16,-PH/2),(PW/2,-PH/2),(PW/2-16,PH/2),(-PW/2,PH/2)])];q.close()
    if on:c.drawPath(q,stroke(TH[w],14,120,9))
    c.save();c.clipPath(q,True);ww=PW*1.04*z;hh=ww*FH/FW;c.drawImageRect(im,skia.Rect.MakeXYWH(-ww/2,-hh/2+bob,ww,hh),SMP)
    if not on:c.drawPaint(fill(DK,105))
    c.restore();c.drawPath(q,stroke(TH[w] if on else (90,95,140),5));c.restore()
    r=skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x+6,y+PH-30,82,26),8,8);c.drawRRect(r,fill(TH[w] if on else(70,75,115)));text(c,NM[w],x+47,y+PH-17,17,al='c')
# ---- 背景（いつも動く） ----
rg=random.Random(3);DOT=[(rg.random(),rg.random(),rg.random()) for _ in range(26)]
def _bg():
    s=skia.Surface(W,H);c=s.getCanvas();c.drawPaint(skia.Paint(Shader=skia.GradientShader.MakeLinear([(0,0),(W,H)],[col((22,14,52)),col((8,16,48))])));return s.makeImageSnapshot()
BGI=_bg()
def back(c,T):
    c.drawImage(BGI,0,0)
    for i in range(9):
        x=(i*150+T*42)%1350-200;q=skia.Path();q.moveTo(x,0);q.lineTo(x+54,0);q.lineTo(x-216,H);q.lineTo(x-270,H);q.close();c.drawPath(q,fill((70,80,190) if i%2 else(190,50,120),26))
    for a,b,d in DOT:
        r=3+7*d;y=(b*(H+40)-T*(16+30*d))%(H+40)-20;c.drawCircle(a*W+12*math.sin(T*.8+d*9),y,r,fill((150,165,255),34+40*d))
IM=[None if S[k]['q'] else skia.Image.open(f'{A}/sl/{ID}_{k}.png') for k in range(len(S))];QI={int(n):(skia.Image.open(f'{A}/sl/{ID}_q{n}.png'),skia.Image.open(f'{A}/sl/{ID}_t{n}.png')) for n in QJ};BOX=json.load(open(f'{A}/sl/{ID}.json'))
SX,SY0=20,66
def slide(c,k,j):
    if S[k]['q']:return
    th=QJ[str(S[k]['part'])]['th'];SY=SY0+th+4
    t=j/FPS;R=skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(14,58,626,384),18,18);c.drawRRect(R,fill((8,10,32),205));c.drawRRect(R,stroke((120,130,220),2,150))
    c.drawImage(QI[S[k]['part']][1],21,65)   # 解説中も、いま解いている小問を上に残す
    s,b=S[k],BOX[k];nn=b['n'];bx=b['box'];ks=len(bx)-nn;same=k>0 and S[k-1]['h']==s['h']
    if nn==0 or not bx:
        a=255 if same and (S[k-1]['big']==s['big']) else 255*ease(t/.2);c.drawImage(IM[k],SX,SY,SMP,skia.Paint(Alphaf=a/255));return
    # 前からある式
    cut=bx[ks][1]-6
    if ks>0 or s['fig']:
        c.save()
        for q in bx[ks:]:c.clipRect(skia.Rect.MakeXYWH(SX+q[0]-8,SY+q[1]-8,q[2]+16,q[3]+16),skia.ClipOp.kDifference)
        c.drawImage(IM[k],SX,SY,SMP,skia.Paint(Alphaf=1 if same else ease(t/.2)));c.restore()
    for i,q in enumerate(bx[ks:]):
        u=t-.05-i*(.5 if S[k]['s'] is None or nn<3 else .6)
        if u<=0:continue
        x,y,w,h=SX+q[0],SY+q[1],q[2],q[3];z=.72+.28*pop(u/.22)
        fl=1-clamp(u/.45)
        if fl>0:c.drawRRect(skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x-10,y-6,w+20,h+12),10,10),fill(YE,90*fl))
        c.save();c.translate(x+w/2,y+h/2);c.scale(z,z);c.translate(-(x+w/2),-(y+h/2));c.clipRect(skia.Rect.MakeXYWH(x-8,y-8,w+16,h+16));c.drawImage(IM[k],SX,SY,SMP,skia.Paint(Alphaf=ease(u/.12)));c.restore()
HK='数学I・A' if ID[0]=='1' else '数学II・B・C'
def chip(c,k,j):
    h=S[k]['h'] or P['t'];same=k>0 and S[k-1]['h']==S[k]['h'];kk=1 if same else pop(j/FPS/.25);z=26
    while tw(h,z)>560:z-=1
    w=tw(h,z)+44;c.save();c.translate(-(w+60)*(1-kk),0);q=skia.Path();q.moveTo(14,16);q.lineTo(14+w+14,16);q.lineTo(14+w,52);q.lineTo(14,52);q.close();c.drawPath(q,fill(PK));c.drawRect(skia.Rect.MakeXYWH(14,16,7,36),fill(YE));text(c,h,32,33.5,z);c.restore()
def paper(c,k,j):
    """問題用紙。出るときは下から、消えるときは次の場面の頭でうすくなる"""
    if S[k]['q']:
        t=j/FPS;u=1-pop(t/.28) if k else 0;c.drawImage(QI[S[k]['q']][0],14,58+30*u,SMP,skia.Paint(Alphaf=ease(t/.15) if k else 1))
    elif k and S[k-1]['q'] and j<5:c.drawImage(QI[S[k-1]['q']][0],14,58-8*j,SMP,skia.Paint(Alphaf=1-(j+1)/6))
def frame(fr):
    k=max(i for i in range(len(SEG)) if SEG[i][0]<=fr);j=fr-SEG[k][0];T=fr/FPS;t=j/FPS
    s=skia.Surface(W,H);c=s.getCanvas();back(c,T);slide(c,k,j);chip(c,k,j)
    if not(S[k]['q'] and (k==0 or t>.25)):
        for w in('mina','momo'):person(c,w,k,j,fr)
    paper(c,k,j)
    R=skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(14,450,932,80),16,16);c.drawRRect(R,fill((6,8,26),225))
    kk=k if S[k]['s'] or k==0 else k-1
    if S[kk]['s']:
        w=S[kk]['s']['w'];c.drawRRect(R,stroke(TH[w],3,230));tt=t if kk==k else 1e9;L=[x for x in CP[kk] if x[0]<=tt][-1];z=31;ls=L[1]
        z=min(z,*[31*880/tw(l,31) for l in ls]) if len(ls)>1 else min(36,36*880/tw(ls[0],36));z=min(z,30) if len(ls)>1 else z
        q=.85+.15*pop((tt-L[0])/.14);c.save();c.translate(480,490);c.scale(q,q);c.translate(-480,-490)
        for i,l in enumerate(ls):text(c,l,480,490+(i-(len(ls)-1)/2)*36,z,al='c',sw=5)
        c.restore()
    if k==0:z='共通テスト '+HK+'　'+P['t'];text(c,z,946-tw(z,18),34,18,(225,230,255))
    if k==len(S)-1 or k==1:text(c,'VOICEVOX:ずんだもん / VOICEVOX:春日部つむぎ',662,437,11.5,(190,200,240))
    c.drawRect(skia.Rect.MakeXYWH(0,0,W,6),fill((40,44,90)));c.drawRect(skia.Rect.MakeXYWH(0,0,W*(fr+1)/N,6),fill((255,70,130)))
    return s.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3]
BG=[(134.635,146.155),(119.27,126.95)]
def audio(out):
    M=N*SR//FPS;fx=np.zeros(M,np.float32);vx=np.zeros(M,np.float32)
    def snd(b,x,t,g):p=max(0,int(t*SR));e=min(M,p+len(x));b[p:e]+=x[:max(0,e-p)]*g
    q=0
    for k,(s,(f0,f)) in enumerate(zip(S,SEG)):
        t=f0/FPS;a=AU[k]
        if len(a):v=a[np.abs(a)>.02];snd(vx,np.tanh(a/np.sqrt(np.mean(v**2))*.22)/1.1*1.35,t,1)
        if k==0:snd(fx,oto.don(),t,.5)
        elif S[k-1]['h']!=s['h']:snd(fx,oto.swish(.3),t-.08,.42);q=0
        elif s['s'] and S[k-1]['s'] and S[k-1]['s']['w']!=s['s']['w'] and not s['n']:snd(fx,oto.swish(.22),t-.06,.2)
        for i in range(s['n']):
            tx=s['L'][len(s['L'])-s['n']+i];u=t+.05+i*(.5 if s['s'] is None or s['n']<3 else .6)
            if '\\y' in tx:snd(fx,oto.kiran(4+min(3,q)),u,.36)
            else:snd(fx,oto.pon(min(8,1+q)),u,.42)
            q+=1
        if s['s'] and MD[k]=='wow':snd(fx,oto.pon(8),t,.35)
    snd(fx,oto.shakin(),SEG[-1][0]/FPS+len(AU[-1])/SR+.1,.4)
    bg=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-ss','118','-t','30','-i',A+'/bgm.wav','-f','f32le','-ac','2','-ar',str(SR),'-'],stdout=subprocess.PIPE).stdout,np.float32).reshape(-1,2)
    m=np.zeros((M+SR,2),np.float32);p=0;i=0;z=int(.012*SR);rr=np.linspace(0,1,z)[:,None]
    while p<M:   # 盛り上がりの所を小節の頭でつなぐ
        a,b=BG[i%2];i+=1;x=bg[int((a-118)*SR)-(z if p else 0):int((b-118)*SR)].copy();q=p-(z if p else 0)
        if q+z>=len(m):break
        if p:m[q:q+z]*=1-rr;x[:z]*=rr
        x=x[:len(m)-q];m[q:q+len(x)]+=x;p+=int(b*SR)-int(a*SR)
    m=m[:M];tt=np.arange(M)/SR;h=int(.05*SR);cs=np.cumsum(np.pad((np.abs(vx)>.01).astype(np.float32),(2*h,2*h)));on=np.clip((cs[4*h:]-cs[:-4*h])[:M]/(4*h)*2.5,0,1)
    o0=(vx+fx*(1-.4*on))[:,None]+m*((.26-.13*on)*np.clip((M/SR-tt)/1.2,0,1))[:,None];g=1.6
    for _ in range(3):
        o=np.tanh(o0*g)*.89
        with wave.open(out,'wb') as w_:w_.setnchannels(2);w_.setsampwidth(2);w_.setframerate(SR);w_.writeframes((o*32767).astype('<i2').tobytes())
        lu=float([l for l in subprocess.run(['ffmpeg','-hide_banner','-i',out,'-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr.splitlines() if 'I:' in l][-1].split()[1]);g*=10**((-15-lu)/20)
    return lu
if sys.argv[2]=='still':
    from PIL import Image
    a=[Image.fromarray(frame(min(N-1,int(float(x)*FPS)))) for x in sys.argv[3:]] if ':' not in sys.argv[3] else [Image.fromarray(frame(min(N-1,SEG[k][0]+int(q*SEG[k][1])))) for k,q in ((int(x.split(':')[0]),float(x.split(':')[1])) for x in sys.argv[3:])]
    n_=2;sh=Image.new('RGB',(W*n_,H*((len(a)+1)//n_)))
    for i,x in enumerate(a):sh.paste(x,(i%n_*W,i//n_*H))
    sh.save(f'{A}/still_{ID}.png');print(N/FPS,len(S))
elif sys.argv[2]=='out':
    wv=f'{A}/v2/{ID}_mix.wav';lu=audio(wv);o=sys.argv[3]
    ff=subprocess.Popen(['ffmpeg','-y','-v','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-i',wv,'-c:v','libx264','-threads','1','-preset','medium','-crf',os.environ.get('CRF','29'),'-pix_fmt','yuv420p','-vf','scale=out_color_matrix=bt709:out_range=tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-g','200','-c:a','aac','-b:a','64k','-shortest','-movflags','+faststart',o],stdin=subprocess.PIPE)
    for i in range(N):ff.stdin.write(frame(i).tobytes())
    ff.stdin.close();assert ff.wait()==0;frame_=frame(min(N-1,int(1.5*FPS)));cv2.imwrite(o[:-4]+'.jpg',cv2.cvtColor(frame_,cv2.COLOR_RGB2BGR),[cv2.IMWRITE_JPEG_QUALITY,72]);print(ID,N/FPS,lu,os.path.getsize(o)//1000,'KB',flush=True)
