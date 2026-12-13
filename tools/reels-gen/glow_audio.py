import numpy as np, wave, subprocess, json
SP='/tmp/claude-0/-home-claude-modenzo-miniapp/93328cb5-f37b-59c7-b702-0fddfcc3caaf/scratchpad/'
SR=48000; DUR=40.0; N=int(DUR*SR); rng=np.random.default_rng(3)
T=json.loads(subprocess.run(['python3','glow.py','times'],capture_output=True,text=True).stdout.strip().splitlines()[-1])
def rd(p,ss=0,t=None):
    args=['ffmpeg','-v','error','-y','-ss',str(ss)]+(['-t',str(t)] if t else [])+['-i',p,'-ar',str(SR),'-ac','2','-f','s16le','-']
    x=np.frombuffer(subprocess.run(args,capture_output=True).stdout,np.int16).astype(float)/32768
    return x.reshape(-1,2)
mus=rd(SP+'music/1918.mp3',3.84,DUR+.5)[:N]; mus=np.pad(mus,((0,N-len(mus)),(0,0)))
vo=rd(SP+'vo/tessa.wav')
# sentence segments (s, e) in vo and target start
segs=[(0.15,2.85,0.9),(3.25,5.1,T['B']+.55),(5.6,9.3,T['C']+1.15),(9.25,12.5,T['E']+.05),(12.6,15.4,T['F']+.35),(15.5,18.1,T['G']+.2),
      (18.3,21.3,T['Hm']+.25),(21.3,24.7,T['I']+.1),(24.7,27.3,T['K']+.05),(27.3,29.7,T['L']-.2),(29.7,32.48,T['M']+.3)]
V=np.zeros((N,2))
for s,e,t0 in segs:
    a=vo[int(s*SR):int(e*SR)].copy(); f=int(.03*SR); a[:f]*=np.linspace(0,1,f)[:,None]; a[-f:]*=np.linspace(1,0,f)[:,None]
    i=int(t0*SR); V[i:i+len(a)]+=a[:N-i]
def env(n,a,d): t=np.arange(n)/SR; return np.minimum(1,t/max(a,1e-4))*np.exp(-t/d)
def lpf(x,k):
    y=np.zeros_like(x); acc=0.
    for i in range(len(x)): acc+=k[i]*(x[i]-acc); y[i]=acc
    return y
def whoosh(d=.6):
    n=int(d*SR); x=rng.standard_normal(n); k=.02+.35*np.sin(np.linspace(0,np.pi,n))**2
    return lpf(x,k)*np.sin(np.linspace(0,np.pi,n))**2*.9
def impact():
    n=int(2.5*SR); t=np.arange(n)/SR
    sub=np.sin(2*np.pi*np.cumsum(34+70*np.exp(-t*7))/SR)*env(n,.001,.8)
    nz=lpf(rng.standard_normal(n),np.full(n,.15))*env(n,.001,.25)
    return sub*1.0+nz*.8
def riser(d=1.6):
    n=int(d*SR); t=np.arange(n)/SR; x=rng.standard_normal(n); k=np.linspace(.01,.6,n)
    tone=np.sin(2*np.pi*np.cumsum(200+1400*(t/d)**2)/SR)*.15
    return (lpf(x,k)*.6+tone)*(t/d)**2
def click():
    n=int(.06*SR); t=np.arange(n)/SR; return (np.sin(2*np.pi*2600*t)*env(n,.0005,.008)+rng.standard_normal(n)*env(n,.0005,.003)*.5)*.8
def shimmer():
    n=int(2.0*SR); t=np.arange(n)/SR; x=np.zeros(n)
    for f,g in ((1318.5,1),(1760,.6),(2637,.4),(3520,.25)): x+=np.sin(2*np.pi*f*t)*g
    return x*env(n,.01,.6)*.12
FX=np.zeros(N)
def add(x,t,g=1.):
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    FX[i:i+len(x)]+=x[:N-i]*g
for k in ['B','C','D','E','F','G','Hm','I','J','K','L','M']: add(whoosh(),T[k]-.4,.45)
add(riser(1.6),T['B']-1.6,.6); add(impact(),T['B'],.9); add(shimmer(),T['B']+1.0,1.)
add(click(),T['C']+.9,1.); add(click(),T['G']+1.6,1.)
add(riser(1.4),T['J']-1.4,.5); add(impact(),T['J'],.8)
for d in (-.2,.6,1.4): add(impact()[:int(.6*SR)],T['L']+d+.25,.35)
add(impact(),T['M'],.8); add(shimmer(),T['M']+.2,1.)
e=np.abs(V.mean(1)); w=int(.15*SR); e=np.convolve(e,np.ones(w)/w,'same')
duck=1-.6*np.clip(e/(np.percentile(e[e>0],90)*.6+1e-9),0,1); duck=np.convolve(duck,np.ones(int(.12*SR))/int(.12*SR),'same')
fo=int(2.5*SR); mus[-fo:]*=np.linspace(1,0,fo)[:,None]; mus[:int(.5*SR)]*=np.linspace(0,1,int(.5*SR))[:,None]
mix=mus*duck[:,None]*.85+FX[:,None]*.55+V*1.15
mix=np.tanh(mix*1.1)/np.tanh(1.1); mix/=np.abs(mix).max()/.95
with wave.open(SP+'gen/glow_mix.wav','w') as wf:
    wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((mix*32767).astype(np.int16).tobytes())
print('mix ok')
