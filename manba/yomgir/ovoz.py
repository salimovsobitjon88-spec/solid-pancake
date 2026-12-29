import numpy as np
from scipy.io import wavfile
sr=48000;T=12.;N=int(round(T*sr));B=2/3;TL=11*B;TR=16.35*B
rng=np.random.default_rng(4);mix=np.zeros((N,2));wet=np.zeros((N,2))
def add(buf,x,t,p=0.,g=1.):
    i=int(round(t*sr))%N;idx=(i+np.arange(len(x)))%N;a=(p+1)*np.pi/4
    np.add.at(buf[:,0],idx,x*g*np.cos(a));np.add.at(buf[:,1],idx,x*g*np.sin(a))
def nz(lo,hi,n=N,tilt=0):
    F=np.fft.rfft(rng.standard_normal(n));f=np.fft.rfftfreq(n,1/sr);w=1/(1+(lo/np.maximum(f,1))**4)/(1+(f/hi)**4)*np.maximum(f,20)**tilt;y=np.fft.irfft(F*w,n);return y/np.std(y)
# rain (periodic noise = seamless)
te=np.arange(N)/sr;env=np.interp(te,[0,TL,TL+1.6,TR,TR+.9,T],[1,1,.10,.10,1,1])
for c in range(2): mix[:,c]+=(nz(900,9000,tilt=-.35)*.020+nz(120,500)*.007)*env+nz(300,2200)*.0045*(1-env)
for _ in range(420):
    n=int(.03*sr);t=np.arange(n)/sr;f=rng.uniform(1500,5200);add(mix,np.sin(2*np.pi*(f*t+f*3*t*t))*np.exp(-t*190),rng.uniform(0,T),rng.uniform(-.9,.9),rng.uniform(.004,.018))
hz=lambda m:440*2**((m-69)/12)
def bell(m,v=1):
    t=np.arange(int(2.2*sr))/sr;f=hz(m);y=0
    for r,a,d in((1,1,2.6),(2,.42,4),(3.01,.22,6.5),(5.4,.13,13),(.5,.22,3)):y=y+a*np.sin(2*np.pi*f*r*t)*np.exp(-t*d*(f/600)**.35)
    return y*(1-np.exp(-t*2500))*v
drops=[float(x) for x in open('drops.txt')]
mel=[69,72,76,74, 72,76,81,79, 65,69,72,76, 67,71,74,79, 69,72,76,81, 83,84,83,81, 76,79,80]
for k,(t,m) in enumerate(zip(drops,mel)):
    p=.45*np.sin(k*1.7);acc=1 if k%4==0 else .8
    b=bell(m)*.17*acc;add(mix,b,t,p);add(wet,b,t,p,.7)
    n=int(.28*sr);tt=np.arange(n)/sr
    crack=nz(300,4200,n)*np.exp(-tt*38)*.075+np.sin(2*np.pi*(70*tt+30*np.exp(-tt*30)/30))*np.exp(-tt*17)*.16
    add(mix,crack,t,p*.8);add(wet,crack,t,p,.25)
    for j in range(5):
        n=int(.05*sr);tt=np.arange(n)/sr;f=rng.uniform(500,1900);add(mix,(np.sin(2*np.pi*f*tt)*.5+nz(700,5000,n)*.35)*np.exp(-tt*95)*rng.uniform(.012,.04),t+rng.uniform(.25,.9),rng.uniform(-.8,.8))
# bass + pad
def pad(ms,t0,t1,g):
    n=int((t1-t0)*sr);t=np.arange(n)/sr;e=np.minimum(1,t/.35)*np.minimum(1,(t[-1]-t)/.45);y=np.zeros(n)
    for m in ms:
        for det in(-.05,.05):
            f=hz(m+det)
            for h in range(1,6):y+=np.sin(2*np.pi*f*h*t+rng.uniform(0,6))/h**1.9
    y*=e*g;add(mix,y,t0,-.3);add(mix,y,t0+.011,.3);add(wet,y,t0,0,.6)
pad([45,57],-.2,8*B/2+.2,.017);pad([41,53,60],4*B-.1,6*B+.3,.017);pad([43,55,62],6*B-.1,8*B+.3,.017);pad([45,57,64],8*B-.1,TL,.021)
pad([45,52,57,61,64],TL,TL+1.9,.030);pad([50,57,62,66,69],TL+1.7,TR+.3,.030)
def chirp(t0,p,g,f0):
    for k in range(rng.integers(3,6)):
        n=int(.075*sr);t=np.arange(n)/sr;f=f0*(1+.18*np.sin(np.pi*t/t[-1])+.05*k);add(mix,np.sin(2*np.pi*np.cumsum(f)/sr)*np.sin(np.pi*t/t[-1])**2*g,t0+k*.105,p);add(wet,np.sin(2*np.pi*np.cumsum(f)/sr)*np.sin(np.pi*t/t[-1])**2*g,t0+k*.105,p,.5)
for a,p,g,f in((.75,-.8,.020,3600),(1.05,.7,.016,4300),(2.2,.85,.014,3900),(2.9,-.7,.014,4600)):chirp(TL+a,p,g,f)
for k,m in enumerate([69,73,76,81,85,88,93,97]):add(mix,bell(m)*.075,TL+.35+k*.085,.6*np.sin(k));add(wet,bell(m)*.075,TL+.35+k*.085,0,.8)
# riser
n=int(1.3*sr);t=np.arange(n)/sr;add(mix,nz(600,7000,n)*(t/t[-1])**3*.05,TL-1.3)
# thunder + burst
n=int(3.2*sr);t=np.arange(n)/sr
for c,p in((0,-.7),(1,.7)):
    th=nz(28,130,n)*np.exp(-t*1.5)*.23*(1+.5*np.sin(2*np.pi*3.1*t+c))+nz(90,900,n)*np.exp(-t*4.2)*.12+nz(1200,9000,n)*np.exp(-t*24)*.22
    th+=np.interp(t,[0,.16,.17,.4,.41,3.2],[0,0,1,0.1,.7,0])*nz(300,5000,n)*.03
    add(mix,th,TL,p);add(wet,th,TL,p,.3)
add(mix,np.sin(2*np.pi*(38*t+45*(1-np.exp(-t*11))/11))*np.exp(-t*3)*.42,TL)
for j in range(60):
    m=int(.07*sr);tt=np.arange(m)/sr;f=rng.uniform(300,1700);add(mix,(np.sin(2*np.pi*f*tt)*.5+nz(500,4500,m)*.4)*np.exp(-tt*70)*rng.uniform(.015,.06),TL+.15+rng.beta(1.6,3)*1.6,rng.uniform(-.9,.9))
# howl
def howl(dur,f,g,p,t0):
    n=int(dur*sr);t=np.arange(n)/sr;u=t/dur
    c=np.interp(u,[0,.10,.24,.62,.82,1],[.60,.80,1.0,1.02,.90,.62]);c=np.convolve(np.pad(c,(4000,4000),'edge'),np.hanning(8001)/np.hanning(8001).sum(),'valid')[:n]
    c=c*(1+.007*np.sin(2*np.pi*5.1*t)*np.clip(u*3-.7,0,1));ph=2*np.pi*np.cumsum(f*c)/sr;y=np.zeros(n)
    for h in range(1,10):
        fh=f*c*h;fm=np.exp(-((fh-520)/260)**2)+.42*np.exp(-((fh-1050)/330)**2)+.10*np.exp(-((fh-2500)/600)**2)+.03;y+=np.sin(ph*h+h)*fm
    y+=nz(500,2200,n)*.035;e=np.interp(u,[0,.10,.3,.7,1],[0,.55,1,.85,0])**1.3;y*=e*g;add(mix,y,t0,p,.8);add(wet,y,t0,p,1.5)
howl(2.0,470,.165,.15,TL+1.5)
howl(1.4,390,.020,-.7,TL+2.05)
# reform: reversed whoosh, clacks, final seal
n=int(.95*sr);t=np.arange(n)/sr;add(mix,(nz(60,420,n)*.10+nz(500,3500,n)*.03)*(t/t[-1])**2.2,TR)
for j in range(22):
    m=int(.06*sr);tt=np.arange(m)/sr;x=(np.sin(2*np.pi*rng.uniform(220,800)*tt)*.6+nz(300,3000,m)*.4)*np.exp(-tt*75);add(mix,x*(.03+.05*j/22),TR+.12+.72*(j/22)**.8,rng.uniform(-.7,.7))
n=int(.3*sr);t=np.arange(n)/sr;add(mix,np.sin(2*np.pi*(55*t+1.5*(1-np.exp(-t*30))))*np.exp(-t*16)*.3+nz(150,1500,n)*np.exp(-t*40)*.06,TR+.93)
# circular reverb
m=int(2.4*sr);t=np.arange(m)/sr
for c in range(2):
    ir=np.zeros(N);ir[:m]=nz(180,5200,m)*np.exp(-t*2.7)*np.minimum(1,t/.012);ir/=np.sqrt((ir**2).sum());mix[:,c]+=.34*np.fft.irfft(np.fft.rfft(wet[:,c])*np.fft.rfft(ir),N)
x=mix/np.abs(mix).max()*2.7;x=np.tanh(x);x*=.89/np.abs(x).max()
print('rms dB',20*np.log10(x.std()),'seam',np.abs(x[0]-x[-1]).max())
for a in range(0,11):q=x[a*sr:(a+1)*sr];print(a,round(20*np.log10(q.std()+1e-9),1),end=' | ')
wavfile.write('a.wav',sr,(x*32767).astype(np.int16))
