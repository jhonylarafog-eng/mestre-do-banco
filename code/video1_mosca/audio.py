import numpy as np, subprocess, wave, random
from scipy import signal
from timeline import *
SR=44100
rng=np.random.default_rng(7)
N=int((TOTAL+0.5)*SR)
mix=np.zeros(N,dtype=np.float32)
def add(x,t0,g=1.0):
    i=int(t0*SR)
    if i<0: x=x[-i:]; i=0
    j=min(N,i+len(x))
    if j>i: mix[i:j]+=(x[:j-i]*g).astype(np.float32)
def tt(d): return np.arange(int(d*SR))/SR
def lp(x,f): b,a=signal.butter(2,f/(SR/2)); return signal.lfilter(b,a,x)
def hp(x,f): b,a=signal.butter(2,f/(SR/2),'high'); return signal.lfilter(b,a,x)
def bp(x,f0,f1): b,a=signal.butter(2,[f0/(SR/2),f1/(SR/2)],'band'); return signal.lfilter(b,a,x)
def env(d,a=0.01,r=0.05):
    n=int(d*SR); e=np.ones(n); na=max(1,int(a*SR)); nr=max(1,int(r*SR))
    e[:na]=np.linspace(0,1,na); e[-nr:]=np.minimum(e[-nr:],np.linspace(1,0,nr)); return e
def buzz(d,f0=200,amp=1.0,vib=9,am=45):
    t=tt(d); f=f0*(1+0.05*np.sin(2*np.pi*vib*t)+0.02*np.sin(2*np.pi*3.1*t))
    ph=2*np.pi*np.cumsum(f)/SR
    saw=2*((ph/(2*np.pi))%1)-1
    x=lp(saw,2200)*(0.65+0.35*np.sin(2*np.pi*am*t))+0.05*rng.standard_normal(len(t))
    return x*amp*0.5
def swarm(d,amp=1.0,crescendo=False,n=9):
    x=np.zeros(int(d*SR))
    for i in range(n): x+=buzz(d,f0=rng.uniform(140,300),vib=rng.uniform(5,12),am=rng.uniform(30,70))
    x=x/ n*2.2*amp
    if crescendo: x*=np.linspace(0,1,len(x))**2.2
    return x
def slap():
    d=0.5;t=tt(d)
    n=hp(rng.standard_normal(len(t)),900)*np.exp(-t/0.035)
    th=np.sin(2*np.pi*(150*np.exp(-t/0.06)+60)*t)*np.exp(-t/0.12)
    cl=np.zeros(len(t));cl[:60]=np.hanning(120)[:60]*1.0
    return np.tanh((n*1.3+th*1.4+cl)*1.2)*1.0
def whoosh(d=0.3,g=1.0):
    t=tt(d);x=bp(rng.standard_normal(len(t)),300,3500)
    e=np.sin(np.pi*np.clip(t/d,0,1))**2
    return x*e*g*0.6
def pop(f0=650,d=0.12):
    t=tt(d);f=f0*(1+1.2*t/d);return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/0.04)*0.8
def beep(f=1250,d=0.07):
    t=tt(d);return np.sin(2*np.pi*f*t)*env(d,0.003,0.02)*0.5
def thud(d=0.5,f=70):
    t=tt(d);return (np.sin(2*np.pi*(f*np.exp(-t/0.15)+35)*t)*np.exp(-t/0.16)+0.15*lp(rng.standard_normal(len(t)),400)*np.exp(-t/0.05))*1.2
def sting():
    d=0.9;t=tt(d);x=0
    for f in (98,123.5,147):
        ph=2*np.pi*f*t;x=x+(2*((ph/(2*np.pi))%1)-1)
    return lp(x,1400)*np.exp(-t/0.5)*0.35*env(d,0.005,0.2)
def dizzy():
    d=0.9;t=tt(d);f=700+300*np.sin(2*np.pi*3*t)-350*t/d
    return np.sin(2*np.pi*np.cumsum(f)/SR)*env(d,0.02,0.3)*0.35
def scratch():
    d=0.35;t=tt(d);f=1700*np.exp(-t/0.12)+150
    ph=2*np.pi*np.cumsum(f)/SR;x=2*((ph/(2*np.pi))%1)-1
    return (lp(x,3500)*0.5+hp(rng.standard_normal(len(t)),2000)*0.2)*env(d,0.004,0.08)
def tada():
    out=np.zeros(int(1.0*SR))
    for i,f in enumerate((523,659,784,1046)):
        t=tt(0.5);s=(np.sin(2*np.pi*f*t)+0.3*np.sin(4*np.pi*f*t))*np.exp(-t/0.25)*0.4
        o=int(i*0.09*SR);out[o:o+len(s)]+=s[:len(out)-o]
    return out
def drone(d,f=55):
    t=tt(d);x=np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*f*1.5*t+1)+0.3*(2*((f*2*t)%1)-1)
    return lp(x,300)*0.4*env(d,0.5,0.3)
def tick(): 
    t=tt(0.04);return hp(rng.standard_normal(len(t)),2500)*np.exp(-t/0.01)*0.5
def heart(): 
    t=tt(0.2);a=np.sin(2*np.pi*55*t)*np.exp(-t/0.06)
    b=np.zeros(len(t));o=int(0.14*SR);tb=t[:len(t)-o];b[o:]=np.sin(2*np.pi*50*tb)*np.exp(-tb/0.06)*0.7
    return (a+b)*0.9
def voice(name):
    p=subprocess.run(['ffmpeg','-v','error','-i',f'wav/{name}.wav','-ar',str(SR),'-ac','1','-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(p,dtype=np.float32).copy()
    x=x/ (np.abs(x).max()+1e-6)*0.9
    if name.startswith('F'):
        n=int(len(x)/1.38);x=np.interp(np.linspace(0,len(x)-1,n),np.arange(len(x)),x)
        t=np.arange(len(x))/SR;x=x*(0.8+0.2*np.sin(2*np.pi*55*t))
        x=x/(np.abs(x).max()+1e-6)*0.85
    return x
# ---- voices
for n,v,l,o in SC:
    add(voice(v),START[n]+o,1.0)
# ---- music
def music():
    bpm=126;beat=60/bpm;total=TOTAL+0.5;out=np.zeros(N)
    notes=[0,0,7,0,5,5,3,5];lead=[12,15,17,19,22,19,17,15]
    r=random.Random(3);step=beat/2;i=0
    while i*step<total:
        tm=i*step;k=i%8
        f=110*2**(notes[k]/12);t=tt(0.22);b=(2*np.abs(2*((f*t)%1)-1)-1)*np.exp(-t/0.1)*0.6
        out[int(tm*SR):int(tm*SR)+len(b)]+=b[:N-int(tm*SR)] if int(tm*SR)+len(b)>N else b
        if i%2==1 or r.random()>0.6:
            fl=440*2**(lead[(i*3)%8]/12);t=tt(0.14);s=(np.sin(2*np.pi*fl*t)+0.4*np.sin(4*np.pi*fl*t))*np.exp(-t/0.045)*0.22
            o=int(tm*SR);out[o:o+len(s)]+=s[:max(0,min(len(s),N-o))]
        if i%2==1:
            t=tt(0.05);h=hp(rng.standard_normal(len(t)),6000)*np.exp(-t/0.012)*0.25;o=int(tm*SR);out[o:o+len(h)]+=h[:max(0,min(len(h),N-o))]
        if i%4==0:
            t=tt(0.18);kk=np.sin(2*np.pi*(120*np.exp(-t/0.05)+45)*t)*np.exp(-t/0.1)*0.9;o=int(tm*SR);out[o:o+len(kk)]+=kk[:max(0,min(len(kk),N-o))]
        if i%4==2:
            t=tt(0.12);sn=bp(rng.standard_normal(len(t)),1200,5000)*np.exp(-t/0.05)*0.45;o=int(tm*SR);out[o:o+len(sn)]+=sn[:max(0,min(len(sn),N-o))]
        i+=1
    return out
M=music();me=np.zeros(N)
def seg(a,b,g=1.0):
    ia,ib=int(a*SR),int(b*SR);me[ia:ib]=g
seg(0.0,19.55);seg(24.02,27.1,0.9);seg(28.86,41.5);seg(34.9,41.5,0.8)
k=int(0.08*SR);me=np.convolve(me,np.ones(k)/k,'same')
mix+=(M*me*0.11).astype(np.float32)
# ---- sfx
for n,v,l,o in SC:
    if n!='s6': add(whoosh(0.28),START[n]-0.05,0.35)
for n in ('s2','s3','s4','s5','s11'): add(beep(),START[n]+0.02,0.5)
for t0 in (0.12,0.76,1.68): add(pop(),t0,0.6)
add(buzz(2.6,230,1),0.0,0.28)
# s2 orbit buzz
d=3.25;b=buzz(d,210);t=tt(d);b*=(0.55+0.45*np.sin(2*np.pi*0.75*t));add(b,START['s2'],0.22)
# bus rumble
add(lp(rng.standard_normal(int(3.58*SR)),140)*0.7,START['s3'],0.35)
add(buzz(1.2,190)*np.sin(np.pi*np.linspace(0,1,int(1.2*SR))),START['s3']+0.3,0.12)
# s4 heartbeat
t=START['s4'];
while t<START['s5']-0.2:
    g=0.3+0.5*(t-START['s4'])/5.3;add(heart(),t,g);t+=0.62-0.2*(t-START['s4'])/5.3
# s5 ticks + slap
t=START['s5']+0.3
while t<START['s5']+4.1: add(tick(),t,0.8);t+=0.5
add(slap(),START['s5']+4.25,1.1)
add(dizzy(),START['s5']+4.6,0.5)
# s6 crescendo swarm
add(swarm(3.0,1.0,True),START['s6']+0.2,0.55)
t=START['s6']+0.5
while t<START['s7']-0.2: add(heart(),t,0.35);t+=0.55
# s7
add(sting(),START['s7'],0.9);add(swarm(3.1,1.0),START['s7'],0.5)
for i in range(10): add(pop(500+i*60,0.08),START['s7']+0.08+i*0.09,0.4)
# s8
add(scratch(),START['s8']-0.02,0.7);add(buzz(1.7,120,1,vib=6,am=30),START['s8'],0.35)
add(swarm(1.7,0.6),START['s8'],0.3)
# s9,s10
add(swarm(3.66,0.8),START['s9'],0.28);add(lp(rng.standard_normal(int(3.66*SR)),900)*0.4,START['s9'],0.18)
add(swarm(2.38,0.8),START['s10'],0.22)
# s11
add(thud(),START['s11']+0.5,1.0);add(thud(0.3,90),START['s11']+0.78,0.5);add(thud(0.2,110),START['s11']+0.98,0.25)
add(swarm(1.6,0.6)*np.linspace(1,0,int(1.6*SR)),START['s11']+0.2,0.3)
add(tada(),START['s11']+6.16,0.8)
for i in range(8): add(pop(900+i*70,0.07),START['s11']+6.2+i*0.06,0.25)
# s12
add(drone(2.8),START['s12'],0.5);add(buzz(1.6,100,1,vib=5,am=25),START['s12'],0.4)
add(pop(500,0.15),START['s12']+1.55,0.6);add(thud(0.4,60),START['s12']+1.55,0.5)
# finish
mix=np.tanh(mix*1.1)
mix=(mix/ (np.abs(mix).max()+1e-6)*0.95).astype(np.float32)
pcm=(mix*32767).astype(np.int16)
w=wave.open('mix.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(pcm.tobytes());w.close()
print('audio ok',len(mix)/SR)
