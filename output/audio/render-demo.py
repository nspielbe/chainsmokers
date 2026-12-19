# Requires numpy and lameenc. Renders a stereo WAV and MP3 alongside this file.
import numpy as np, lameenc, wave
from pathlib import Path
dir=Path(__file__).resolve().parent
sr=44100
tau=2*np.pi
rand=np.random.default_rng(617)
def time(d):return np.arange(round(d*sr))/sr
T=time(17)
n=len(T)
drums=np.zeros((n,2))
tone=drums.copy();fx=drums.copy()
def noise(t):return rand.standard_normal(len(t))
def sin(x):return np.sin(tau*x)
def on(t,a=.004):return np.minimum(1,t/a)
def freq(note):return 440*2**((note-69)/12)
def layer(track,when,wav,vol,pan=0):
    start=round(when*sr)
    size=min(n-start,len(wav))
    if size<=0:return
    stereo=wav[:size,None]*vol*np.sqrt([1-pan,1+pan])
    track[start:start+size]+=stereo
def filterNoise(t,f,spread):
    s=np.fft.rfft(noise(t));fr=np.fft.rfftfreq(len(t),1/sr)
    out=np.fft.irfft(s*np.exp(-((fr-f)/spread)**2),n=len(t))
    return out/np.std(out)
def knock(when,gain):
    t=time(.53)
    phase=49*t+1.56*(1-np.exp(-t*47))+.122*(1-np.exp(-t*300))
    wave=np.tanh(1.65*sin(phase)*np.exp(-6.2*t))+noise(t)*.24*np.exp(-380*t)
    layer(drums,when,wave*on(t,.0007)*np.minimum(1,(.53-t)*16),gain)
def key(when,level=1,pan=0):
    t=time(.11);p=rand.uniform(.8,1.25)
    for offset,amp in [(0,1),(.048,.46)]:
        z=(.5*sin(t*682*p)+.23*sin(t*3020*p)+.48*sin(t*344*p))*np.exp(-82*t)+filterNoise(t,3300,2700)*np.exp(-226*t)*.68
        layer(drums,when+offset,z,level*amp,pan)
def clap(when,g=.3):
    t=time(.20)
    for j in range(4):
        y=filterNoise(t,1500+j*110,1100)
        layer(drums,when+j*.009,y*np.exp(-t*(165 if j<3 else 27)),g*(.65 if j<3 else .42),.35*(-1)**j)
    layer(drums,when,sin(t*195)*np.exp(-t*24),g*.72)
def hat(when,v,d=.048,pan=0):
    t=time(d*5)
    layer(drums,when,filterNoise(t,9350,4350)*np.exp(-t/d)*on(t,.002),v,pan)
def motor(when,d,p,v,pan):
    t=time(d)
    speed=(1-np.exp(-36*t))*(1-np.exp(-27*(d-t)))
    a=np.cumsum((.78+.22*speed)*freq(p)*(1+.007*sin(t*9)))/sr
    y=.27*sin(a)+.20*sin(2*a)+.075*sin(5*a)+.09*sin(3.001*a)+.13*filterNoise(t,3850,1600)+.32*filterNoise(t,590,250)*(.6+.4*sin(a/7))
    layer(tone,when,y*(.81+.19*sin(54*t))*speed,v,pan)
def pluck(when,m,g=.25,pan=0):
    t=time(1.42);f=freq(m)
    a=f*t+.012*(1-np.exp(-t*130))
    z=(sin(a+.07*sin(a*2.002)*np.exp(-t*15))+.53*sin(1.002*a)+.29*sin(a*2.005)*np.exp(-t*9)+.24*sin(a*3)*np.exp(-t*13)+.12*sin(a*5.01)*np.exp(-t*16))
    layer(tone,when,z*on(t,.002)*np.exp(-t*5),g,pan)
def bass(when,note,d,g):
    t=time(d);a=freq(note)*t
    z=sin(a)+.44*sin(a*2)+.23*sin(a*3)*np.exp(-3*t)+.10*sin(a*4)
    layer(tone,when,np.tanh(z*1.5)*on(t,.012)*on(d-t,.073),g)
def chord(when,notes,d,g,bright):
    t=time(d+.13)
    for i,m in enumerate(notes):
        amp=g*(.95 if i<3 else .7)
        for l in (-1,1):
            a=freq(m)*t*2**(l*rand.uniform(.002,.008))+rand.random()
            y=sum((1/k)*np.sin(tau*k*a)*np.exp(-t*max(0,k-1)*1.4) for k in range(1,bright+1))
            env=on(t,.022 if bright>3 else .065)*np.exp(-t*.6)*on(d+.13-t,.16)
            layer(tone,when,env*y,amp,.77*l)
def swish(when,d,amp,reverse=False):
    t=time(d); a=t/d if reverse else 1-t/d
    for pan in (-.87,.87):
        z=filterNoise(t,5800,3200)*.53+filterNoise(t,2150,1400)*.53
        layer(fx,when,(a**2.8)*z,amp,pan)
# A cycle of switches, a rising motor, then a tonal reply
for at,pan in [(0,-.4),(.125,.33),(.375,-.2),(.755,.47),(1.25,-.34),(1.375,.15),(1.75,-.25)]:
    key(at,.27,pan)
motor(.13,.56,64,.26,.27)
motor(.72,.23,71,.17,-.4)
motor(1.04,.53,73,.12,.36)
swish(1.32,.68,.065,True)
# Eight bars at 120 bpm, 1s tail
progression=[(38,[54,57,61,64,69]),(45,[52,57,61,64,71]),(42,[52,57,61,64,68]),(40,[52,56,59,64,66])]
melodies=[[(0,73),(.75,76),(1.25,81),(1.75,80),(2.5,76),(3,73)],[(0,71),(.5,73),(1.5,76),(2.5,69),(3.5,68)],[(0,73),(.75,76),(1.25,81),(1.75,80),(2.5,76),(3,73)],[(0,71),(1,68),(1.75,69),(2.5,71),(3.5,64)]]
for bar in range(8):
    start=2*bar; root,notes=progression[bar%4]
    drop=bar>=4
    if not drop:
        chord(start,notes,1.83 if bar<3 else 1.17,.029+.003*bar,2+bar)
        bass(start,root,1.85 if bar<3 else 1.3,.15+.036*bar)
    else:
        for off,d in [(0,.335),(.375,.21),(.75,.525),(1.375,.23),(1.75,.188)]:
            chord(start+off,notes,d,.042,10)
            bass(start+off,root-12 if root==45 else root,d+.056,.385)
    for i,(beat,m) in enumerate(melodies[bar%4]):
        if bar==0 and beat<1.25: continue
        if bar==3 and beat>2:continue
        tm=start+beat*.5
        pluck(tm,m,.173 if not drop else .178,(-1)**i*.25)
        pluck(tm+.008,m-12,.12 if not drop else .14,(-1)**(i+1)*.3)
        if drop:
            pluck(tm+.006,m+12,.05)
            t=time(.40)
            for shift in (-1,1):
                a=freq(m)*t*(1+shift*.004)
                y=sum(sin(a*k)*np.exp(-k*t*1.04)/k for k in range(1,12))
                layer(tone,tm,y*on(t,.018)*on(.4-t,.17),.089,.54*shift)
    for beat in range(4):
        tm=start+beat*.5
        if bar==3 and beat>=3:continue
        if bar>0:knock(tm,.44 if bar<4 else .835)
        if beat%2==1 and bar>=1:clap(tm,.245 if bar<4 else .365)
        if bar>=2:hat(tm+.25,.067 if not drop else .093,.053,-.22)
        if bar>0:
            key(tm+(.126 if beat%2==0 else .38),.11 if drop else .14,(-1)**beat*.52)
        if drop:
            hat(tm+.13,.036,.021,.58)
            hat(tm+.387,.029,.018,-.4)
            motor(tm+.22,.16,notes[beat],.07,(-1)**beat*.4)
for i in range(12):
    key(6+i*.125,.11+.007*i,(-1)**i*.4)
for i in range(5):clap(7+i*.125,.105+i*.023)
swish(4.5,3.05,.135,True)
motor(7.58,.345,64,.18,0)
swish(8,1.84,.111)
swish(12,1.17,.064)
knock(16,.53)
pluck(16,73,.175);pluck(16,69,.12)
chord(16,progression[0][1],.7,.05,4)
bass(16,38,.64,.25)
for i,delay in enumerate([.375,.75,1.125]):
    l=int(sr*delay)
    tone[l:]+=tone[:-l,::-1]*[.116,.074,.05][i]
# Stereo diffuse room tail
L=2**20
for ch in range(2):
    tt=time(1.32)
    imp=noise(tt)*np.exp(-4.8*tt)*on(tt,.032)
    imp/=np.linalg.norm(imp)
    tone[:,ch]+=np.fft.irfft(np.fft.rfft(imp,L)*np.fft.rfft(tone[:,ch]*.184+drums[:,ch]*.044,L),L)[:n]
pump=np.where(T<2,1,np.minimum(1,.4+.63*(T%.5)/.154))
out=drums+tone*pump[:,None]+fx
out*=np.minimum(1,(17-T)/.44)[:,None]**1.6
out=np.tanh(out*1.46)*.927
pcm=np.ascontiguousarray(np.round(out*32767).astype('<i2')).tobytes()
enc=lameenc.Encoder();enc.set_bit_rate(192);enc.set_in_sample_rate(sr);enc.set_channels(2);enc.set_quality(2)
mp3=enc.encode(pcm)+enc.flush()
(dir/'Boston-at-617.mp3').write_bytes(mp3)
h=[int(100*np.sqrt(np.mean(a*a))) for a in np.array_split(out,98)]
print('rms',np.round(np.sqrt((out**2).mean()),3),'bytes',len(mp3))
(dir/'waveform.txt').write_text(','.join(map(str,h)))
with wave.open(str(dir/'Boston-at-617.wav'),'wb') as f:
    f.setparams((2,2,sr,0,'NONE',''));f.writeframes(pcm)
