"""Film ovozi: dvigatel (V8, 2650 ayl/daq), shina, shamol. Tashqi kadrlarda masofa va Doppler hisoblanadi, salon ichida boʻgʻiq"""
import numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt,resample_poly
SR=48000;FPS=24;KES=[1,97,181,247,337,397,481,601];N=int(25*SR);t=np.arange(N)/SR;rg=np.random.default_rng(3)
f=lambda x,lo=None,hi=None,o=2:sosfilt(butter(o,[lo,hi],'band',fs=SR,output='sos') if lo and hi else butter(o,hi or lo,'low' if hi else 'high',fs=SR,output='sos'),x)
def pink(n):w=np.fft.rfft(rg.normal(size=n));w/=np.sqrt(np.maximum(np.arange(len(w)),30));x=np.fft.irfft(w,n);return x/x.std()
sek=lambda k:(k-1)/FPS
# ---- mashina bilan kuzatuvchi orasidagi masofa va ovoz kechikishi
V=26.;r=np.full(N,2.6);pan=np.zeros(N);Q=np.searchsorted([sek(k) for k in KES[1:-1]],t,side='right')+1
s=Q==1;x=72-V*t[s]+14;r[s]=np.hypot(x,3.2);pan[s]=np.clip(-np.sin(np.arctan2(x,6))*0+.25*np.sign(-x)*np.minimum(1,abs(x)/12),-.5,.5)
s=Q==7;u=t[s]-sek(481);r[s]=np.hypot(5.2+V*.42*u,1+3*(u/5)**2)
kech=r/343.
# ---- dvigatel: krank fazasi, notekis silindr portlashlari, kuchlanish sekin oʻzgaradi
rpm=2650*(1+.012*np.interp(t,np.arange(0,26,.5),rg.normal(size=52)))*np.interp(t,[0,20,21,25],[1,1,1.06,1.22]);ph=np.cumsum(rpm/60/2)/SR
def dvig(ph):
    y=np.zeros_like(ph);A=[1,.82,.95,.74,1.04,.88,.79,.97];D=np.array([0,1,2.03,2.97,4,5.04,5.98,7])/8
    for a,d in zip(A,D):q=(ph-d)%1;y+=a*np.exp(-q*26)*np.sin(2*np.pi*q*9.5)+.45*a*np.exp(-q*60)*np.sin(2*np.pi*q*31)
    return y
E_=dvig(np.interp(t-kech,t,ph));E_=np.tanh(1.5*E_/E_.std()*.6);hav=f(pink(N),300,2600)*(.6+.4*np.clip(E_,-1,1));dv=E_+.10*hav
tash=f(dv,45)*.9+.35*f(dv,500,3200);ich=f(f(dv,hi=330),40)*1.15+.05*f(dv,600,1500)
sh=pink(N);shina_t=f(sh,350,2600)*.8+f(sh,hi=180)*.5;shina_i=f(sh,hi=150)*1.1+f(sh,150,600)*.16;tebr=1+.25*np.interp(t,np.arange(0,26,.12),rg.normal(size=217))
g=np.minimum(1.3,3.2/r)**.85;yu=np.where(r>12,f(tash,hi=1400),tash);T=(.55*yu+.30*shina_t)*g;I=.34*ich+.30*shina_i*tebr
def oq(n):a,fs=sf.read('ovoz/'+n);a=a.mean(1) if a.ndim>1 else a;a=resample_poly(a,SR,fs) if fs!=SR else a;a=np.tile(a,int(np.ceil(N/len(a))))[:N];return a/a.std()
win,des=oq('wind_noise_in_car_window.wav'),oq('desert_wind__25_seconds.wav')
kw=lambda Qs:np.convolve(np.isin(Q,Qs).astype(float),np.hanning(2400)/np.hanning(2400).sum(),'same')
ic,ta=kw([2,3,4]),kw([1,5,6,7]);yaq=kw([5,6]);Y=T*ta*(1-.38*yaq)+I*.50*ic+.040*win*ic+.040*des*(ta-yaq*.6)+.09*f(pink(N),400,3000)*yaq
L,R=Y*(1-.5*pan),Y*(1+.5*pan);st=f(pink(N),200,1500)*.012;S=np.stack([L+st,R-st],1);e=np.ones(N);e[:int(.5*SR)]=np.linspace(0,1,int(.5*SR));k=int(1.6*SR);e[-k:]=np.linspace(1,0,k)**1.3;S*=e[:,None];S=np.tanh(S/np.percentile(abs(S),99.7)*.85)*.9;sf.write('film_ovoz.wav',S,SR,subtype='PCM_24')
for i in range(7):w=S[int(sek(KES[i])*SR):int(sek(KES[i+1])*SR)];print(i+1,'RMS dB %.1f'%(20*np.log10(np.sqrt((w**2).mean()))),'eng baland %.2f'%abs(w).max())
