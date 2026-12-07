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
def boing(d=0.45):
    t=tt(d);f=300+500*np.exp(-t/0.08)*np.sin(2*np.pi*14*t)*0.4+250*np.exp(-t/0.2)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/0.25)*0.5
def rimshot():
    out=np.zeros(int(1.0*SR))
    for o,g in ((0.0,1.0),(0.12,0.9),(0.32,1.0)):
        t=tt(0.18);sn=(bp(rng.standard_normal(len(t)),1000,6000)*np.exp(-t/0.05)+np.sin(2*np.pi*180*t)*np.exp(-t/0.06))*g*0.6
        i=int(o*SR);out[i:i+len(sn)]+=sn
    t=tt(0.7);cy=hp(rng.standard_normal(len(t)),5000)*np.exp(-t/0.25)*0.4;i=int(0.32*SR);out[i:i+len(cy)]+=cy[:len(out)-i]
    return out
def alarm_snd(d):
    t=tt(d);x=np.zeros(len(t))
    gate=((t*4)%1<0.55)
    x=(np.sin(2*np.pi*2100*t)+0.4*np.sin(2*np.pi*4200*t))*gate*((t*16)%1<0.7)
    return x*0.45*env(d,0.01,0.05)
def plim():
    out=np.zeros(int(0.5*SR))
    for o,f in ((0,880),(0.09,1320)):
        t=tt(0.3);s=np.sin(2*np.pi*f*t)*np.exp(-t/0.1)*0.5;i=int(o*SR);out[i:i+len(s)]+=s
    return out
def fire(d):
    t=tt(d);return hp(lp(rng.standard_normal(len(t)),1800),300)*(0.5+0.5*np.sin(2*np.pi*9*t+np.cumsum(rng.standard_normal(len(t)))*0.001))*env(d,0.05,0.1)*0.6
def sad_slide(d=1.6):
    t=tt(d);f=520*np.exp(-t/1.1)+120
    ph=2*np.pi*np.cumsum(f*(1+0.02*np.sin(2*np.pi*5*t)))/SR
    return (np.sin(ph)+0.4*np.sin(2*ph))*env(d,0.02,0.3)*0.35
def zzz_snd(d):
    t=tt(d);return lp(rng.standard_normal(len(t)),300)*0.2*(0.5+0.5*np.sin(2*np.pi*0.35*t))*env(d,0.3,0.3)
def music():
    bpm=126;beat=60/bpm;total=TOTAL+0.5;out=np.zeros(N)
    notes=[0,0,7,0,5,5,3,5];lead=[12,15,17,19,22,19,17,15]
    r=random.Random(3);step=beat/2;i=0
    def put(x,tm):
        o=int(tm*SR)
        if o<N: out[o:o+len(x)]+=x[:max(0,min(len(x),N-o))]
    while i*step<total:
        tm=i*step;k=i%8
        f=110*2**(notes[k]/12);t=tt(0.22);put((2*np.abs(2*((f*t)%1)-1)-1)*np.exp(-t/0.1)*0.6,tm)
        if i%2==1 or r.random()>0.6:
            fl=440*2**(lead[(i*3)%8]/12);t=tt(0.14);put((np.sin(2*np.pi*fl*t)+0.4*np.sin(4*np.pi*fl*t))*np.exp(-t/0.045)*0.22,tm)
        if i%2==1:
            t=tt(0.05);put(hp(rng.standard_normal(len(t)),6000)*np.exp(-t/0.012)*0.25,tm)
        if i%4==0:
            t=tt(0.18);put(np.sin(2*np.pi*(120*np.exp(-t/0.05)+45)*t)*np.exp(-t/0.1)*0.9,tm)
        if i%4==2:
            t=tt(0.12);put(bp(rng.standard_normal(len(t)),1200,5000)*np.exp(-t/0.05)*0.45,tm)
        i+=1
    return out
def pad(d):
    t=tt(d);x=np.zeros(len(t))
    chords=[(261.6,329.6,392.0),(220.0,261.6,329.6),(174.6,220.0,261.6),(196.0,246.9,293.7)]
    seg=d/len(chords)
    for k,ch in enumerate(chords):
        a=int(k*seg*SR);b=min(len(t),int((k+1)*seg*SR)+int(0.4*SR));tl=t[:b-a]
        e=np.minimum(1,tl/0.6)*np.exp(-np.maximum(0,tl-seg)/0.25)
        for f in ch: x[a:b]+=(np.sin(2*np.pi*f*tl)+0.25*np.sin(4*np.pi*f*tl))*e*0.18
    return lp(x,2500)*env(d,0.5,0.8)
def chime(f=1046):
    t=tt(1.2);return (np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*f*2.01*t))*np.exp(-t/0.4)*0.35
M=music();me=np.zeros(N)
def seg(a,b,g=1.0):
    me[int(a*SR):int(b*SR)]=g
seg(START['c1'],START['c7']+0.1,0.9);seg(START['c9'],START['c9']+4.4,1.0)
k=int(0.25*SR);me=np.convolve(me,np.ones(k)/k,'same')
mix+=(M*me*0.10).astype(np.float32)
add(pad(START['c9']-START['c7']+0.6),START['c7']+0.05,0.55)
# ---- sfx
for n,v,l,o in SC:
    if n not in ('c1','c8'): add(whoosh(0.28),START[n]-0.05,0.35)
# c1 gancho
add(pop(500,0.15),START['c1']+0.05,0.8);add(boing(),START['c1']+0.08,0.6);add(pop(800,0.1),START['c1']+0.5,0.5)
# c2 porta batendo
add(thud(0.5,70),START['c2']+0.73,1.0);add(slap(),START['c2']+0.73,0.35);add(sad_slide(1.6),START['c2']+word_t('c2',7),0.45)
# c3 chinelo
add(scratch(),START['c3']+0.05,0.55);add(plim(),START['c3']+word_t('c3',6),0.6);add(boing(),START['c3']+word_t('c3',6)+0.05,0.35)
# c4 voltou
ta=START['c4']+word_t('c4',2)-0.08;tv=START['c4']+word_t('c4',4)
add(whoosh(0.35,1.2),ta-0.05,0.6);add(tada(),tv,0.6);add(pop(600,0.12),tv,0.6)
for j in range(5): add(pop(700+j*120,0.08),tv+0.1+j*0.07,0.35)
for j in range(6): add(boing(0.3),START['c4']+ta-START['c4']+0.3+j*0.35,0.18)
# c5 banheiro
for k2 in range(8): add(tick(),START['c5']+0.2+k2*(word_t('c5',9)-0.3)/8,0.6)
add(thud(0.4,90),START['c5']+word_t('c5',9),0.7);add(rimshot(),START['c5']+word_t('c5',10)+0.45,0.6)
# c6 sou eu
add(pop(500,0.12),START['c6']+word_t('c6',4)-0.1,0.5)
for j in (8,10): add(boing(0.35),START['c6']+word_t('c6',j),0.45);add(pop(900,0.1),START['c6']+word_t('c6',j),0.5)
# c7 notificações
for j in (2,3): add(beep(1250,0.08),START['c7']+word_t('c7',j),0.35)
for j in range(7): add(beep(1500,0.05),START['c7']+word_t('c7',5)+j*0.08,0.25)
# c8 coração
add(heart(),START['c8']+word_t('c8',7),0.8);add(heart(),START['c8']+word_t('c8',7)+0.7,0.6);add(chime(1046),START['c8']+word_t('c8',7),0.45)
# c9
add(pop(600,0.15),START['c9']+0.02,0.6);add(tada(),START['c9']+0.05,0.5);add(pop(500,0.15),START['c9']+1.6,0.6)
# finish
mix=np.tanh(mix*1.1)
mix=(mix/ (np.abs(mix).max()+1e-6)*0.95).astype(np.float32)
pcm=(mix*32767).astype(np.int16)
w=wave.open('mix.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes(pcm.tobytes());w.close()
print('audio ok',len(mix)/SR)
