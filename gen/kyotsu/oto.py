# 気持ちいい効果音。曲の音（ラ・レ・ミ）に合う高さで鳴らす
import numpy as np
SR=48000; rng=np.random.default_rng(5); T=lambda d:np.arange(int(d*SR))/SR
N=[587.33,659.26,783.99,880.0,987.77,1174.66,1318.51,1567.98,1760.0,1975.53,2349.32,2637.02,3135.96]   # レ ミ ソ ラ シ …
def bp(x,lo,hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/SR); f[0]=1; return np.fft.irfft(X/np.sqrt((1+(lo/f)**6)*(1+(f/hi)**6)),len(x))
noise=lambda d:rng.standard_normal(int(d*SR))
sn=lambda ph:np.sin(2*np.pi*ph)
def cat(*a): # (音, 秒, 大きさ) を重ねる
    n=max(int(t*SR)+len(x) for x,t,g in a); o=np.zeros(n)
    for x,t,g in a: p=int(t*SR); o[p:p+len(x)]+=x*g
    return o
def pon(k=3): # ポンッ
    t=T(.16); f=N[k]*.75; ph=np.cumsum(f*(.55+.6*np.minimum(1,t/.035)))/SR; return sn(ph)*np.exp(-24*t)*np.minimum(1,t/.002)*.9+sn(2*ph)*np.exp(-45*t)*.2+bp(noise(.16),2500,9000)*np.exp(-260*t)*.25
def bell(f,d=.9): # 澄んだベル
    t=T(d); return (sn(f*t)*np.exp(-5*t)+.45*sn(2.0*f*t)*np.exp(-8*t)+.22*sn(3.01*f*t)*np.exp(-13*t)+.12*sn(5.4*f*t)*np.exp(-24*t))*np.minimum(1,t/.0015)*.5
def kiran(k=5): return cat((bell(N[k]),0,1),(bell(N[k+3]),.075,.85),(bell(N[min(12,k+5)]),.15,.6))
def kira(d=.9,n=14): return cat(*[(bell(N[5+int(rng.integers(0,8))],.5),d*i/n,.22*(1-.6*i/n)) for i in range(n)])
def swish(d=.32,up=True): # シュッ（高さが動く風の音）
    n=noise(d); t=T(d); p=t/d; o=np.zeros(len(t))
    for j,f in enumerate((700,1400,2800,5600)): c=(j+.5)/4; o+=bp(n,f*.7,f*1.5)*np.exp(-(((p if up else 1-p)-c)/.22)**2)
    return o*np.sin(np.pi*p)**.7*1.1
def don(): # ドンッ
    t=T(1.0); return np.tanh(2.2*sn(43*t+7*(1-np.exp(-18*t)))*np.exp(-4.2*t))*.85+bp(noise(1.0),200,3000)*np.exp(-26*t)*.55
def dodon(): return cat((don(),0,.75),(don(),.17,1),(bp(noise(.9),4000,14000)*np.exp(-6*T(.9)),.17,.16))
def choki(): # チョキン
    a=lambda:bp(noise(.07),2500,12000)*np.exp(-60*T(.07)); r=bell(3520,.35)*.25; return cat((a(),0,.7),(a(),.085,1.1),(r,.085,1))
def shakin(): # シャキーン
    t=T(1.0); m=sum(sn(f*t)*np.exp(-k*t) for f,k in ((2349,4),(3136,5),(4699,6),(6272,8)))*.13; return cat((swish(.16),0,.8),(m,.1,1),(bp(noise(.25),6000,16000)*np.exp(-18*T(.25)),.1,.4))
def pinpon(): return cat((bell(1318.5),0,.9),(bell(1046.5),.16,.9),(bell(1318.5),.36,.8),(bell(1046.5),.52,.8))
def bubu(): # やわらかいブブッ
    g=lambda:np.tanh(1.6*(sn(147*T(.13))+.6*sn(220*T(.13))))*np.sin(np.pi*T(.13)/.13)**.4*.38; return cat((g(),0,1),(g(),.17,1))
def pafu(): # クラッカー
    return cat((bp(noise(.3),500,9000)*np.exp(-28*T(.3)),0,.9),(kira(1.1,18),.04,1.1))
def coin(): return cat((bell(987.8,.12),0,.8),(bell(1318.5,.7),.07,1))
def rise(d): # だんだん上がる
    t=T(d); p=t/d; ph=np.cumsum(220*2**(2*p))/SR; return (sn(ph)*.16+sn(1.5*ph)*.08+bp(noise(d),2000,12000)*.22)*p**1.8*(.75+.25*np.sin(2*np.pi*(8+16*p)*t))
def fuwa(d=.5): t=T(d); p=t/d; return sn(np.cumsum(300+500*p)/SR)*np.sin(np.pi*p)**2*.3
def gata(d=.45,n=5): return cat(*[(pon(i%8),d*i/n,.55) for i in range(n)])
