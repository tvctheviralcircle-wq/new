# Synthesise the VSL sound-effect kit (ticks, pops, whooshes, riser, hit, ticker, click) into ./sfx
import numpy as np, soundfile as sf, os, sys
out_dir = sys.argv[1] if len(sys.argv) > 1 else 'sfx'; os.makedirs(out_dir, exist_ok=True)
sr=48000; rng=np.random.default_rng(7)
def env(n,a,d): t=np.arange(n)/sr; return (1-np.exp(-t/max(a,1e-4)))*np.exp(-t/d)
def bp(x,lo,hi):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/sr); m=np.exp(-0.5*((np.log(np.maximum(f,1)/np.sqrt(lo*hi)))/(np.log(hi/lo)/2))**2); return np.fft.irfft(X*m,len(x))
def norm(x,peak): return x/np.max(np.abs(x))*peak
def st(x,w):
    d=int(sr*0.00045); r=np.concatenate([np.zeros(d),x[:-d]]); return np.stack([x*(1-w*0.2)+r*w*0.2, r*(1-w*0.2)+x*w*0.2],1)
o={}
n=int(0.06*sr); t=np.arange(n)/sr
o['tick']=norm(np.sin(2*np.pi*2100*t)*env(n,0.0005,0.008)+0.5*bp(rng.standard_normal(n),1500,4000)*env(n,0.0003,0.004),0.5)
n=int(0.25*sr); t=np.arange(n)/sr; f=np.linspace(520,180,n)
o['pop']=norm(np.sin(2*np.pi*np.cumsum(f)/sr)*env(n,0.001,0.05)+0.3*np.sin(2*np.pi*90*t)*env(n,0.002,0.06),0.7)
n=int(0.55*sr); t=np.arange(n)/sr; nz=rng.standard_normal(n); sw=np.zeros(n)
for i,(lo,hi) in enumerate([(200,800),(500,2500),(1500,7000)]): sw+=bp(nz,lo,hi)*np.exp(-((t-0.18-0.03*i)/0.09)**2)
sub=np.sin(2*np.pi*(55-20*t)*t)*np.exp(-((t-0.2)/0.12)**2)
o['whoosh']=norm(sw*0.7+sub*0.9,0.75); o['whoosh_out']=o['whoosh'][::-1].copy()*0.8
n=int(0.35*sr); t=np.arange(n)/sr
o['swoosh']=norm(bp(rng.standard_normal(n),1200,6000)*np.exp(-((t-0.15)/0.06)**2),0.45)
n=int(1.0*sr); t=np.arange(n)/sr
o['riser']=norm(bp(rng.standard_normal(n),800,6000)*t**2.5+0.4*np.sin(2*np.pi*np.cumsum(np.linspace(200,900,n))/sr)*t**3,0.55)
n=int(0.6*sr); t=np.arange(n)/sr
o['hit']=norm(np.sin(2*np.pi*np.cumsum(np.linspace(90,38,n))/sr)*env(n,0.002,0.18)+0.35*bp(rng.standard_normal(n),300,3000)*env(n,0.001,0.03),0.85)
n=int(0.9*sr); x=np.zeros(n); c=o['tick'][:int(0.02*sr)]*0.6
for i in range(14): s=int(i*0.06*sr); x[s:s+len(c)]+=c
o['ticker']=x
n=int(0.05*sr); t=np.arange(n)/sr
o['click']=norm(bp(rng.standard_normal(n),2000,8000)*env(n,0.0002,0.004)+0.4*np.sin(2*np.pi*1200*t)*env(n,0.0003,0.006),0.6)
for k,v in o.items(): sf.write(os.path.join(out_dir,k+'.wav'), st(v,0.5 if k not in ('tick','click') else 0.2).astype(np.float32), sr)
print('sfx:',', '.join(o))
