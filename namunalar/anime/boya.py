"""qatlamlardan anime rasm: 2-3 pogʻona rang, rangli kontur, fon"""
import OpenEXR,numpy as np,cv2,sys
from scipy import ndimage as N
SS=float(sys.argv[1]);out=sys.argv[2]
f=OpenEXR.File('q.exr');ch={k:c for p in f.parts for k,c in p.channels.items()}
def ol(n):
    for k,c in ch.items():
        if n in k:return c.pixels
    raise KeyError((n,list(ch)))
dd=ol('Diffuse Direct') if any('Diffuse Direct' in k for k in ch) else ol('DiffDir')
al=ol('Diffuse Color') if any('Diffuse Color' in k for k in ch) else ol('DiffCol')
no=np.dstack([ol('Normal.'+c) for c in 'XYZ']) if any('Normal.X' in k for k in ch) else ol('Normal');idx=ol('Object Index') if any('Object Index' in k for k in ch) else ol('IndexOB');z=ol('Depth')
idx=np.round(idx.squeeze()).astype(int);z=np.where(idx>0,z.squeeze(),50);g=idx//1000;H,W=g.shape
lum=dd[...,0].copy();k=W/1400
# chegara yumshamaydi, lekin shakli silliqlanadi: faqat oʻz guruhi ichida
def sil(a,m,s):w=N.gaussian_filter(m.astype(np.float32),s);return N.gaussian_filter(np.where(m,a,0).astype(np.float32),s)/np.maximum(w,1e-4)
lit=np.zeros((H,W),np.float32);CH={1:.20,2:.22,3:.34,4:.34,5:.30,6:.30,7:.25};q=lambda a,t,e=.02:np.clip((a-t)/e+.5,0,1)
for gi,t in CH.items():
    m=g==gi
    if m.any():lit=np.where(m,q(sil((lum>t).astype(np.float32),m,4.5*k),.5,.08),lit)
# mayda yorugʻ yoki soya dogʻlarini tozalash
for gi in CH:
    m=g==gi
    for nish in(True,False):
        l_,n_=N.label(m&((lit>.5)==nish))
        if n_:
            ar=np.bincount(l_.ravel());kich=ar<900*k*k*(3 if gi in(1,4) else 1);kich[0]=False;kk=kich[l_]
            kk=N.binary_dilation(kk,iterations=int(3*k))&m;lit[kk]=0. if nish else np.where(True,1.,lit[kk])
SOYA={1:(.905,.735,.745),2:(.905,.735,.745),3:(.58,.55,.74),4:(.60,.58,.74),5:(.76,.58,.66),6:(.74,.77,.91),7:(.68,.70,.82)}
S=np.ones((H,W,3),np.float32)
for gi,c in SOYA.items():S[g==gi]=c
im=al*(S+(1-S)*lit[...,None])
# qoʻlda chizilgandek burmalar: uchi ingichka soya + chiziq
from yuzrasm import bz
BU=[([(.190,.795),(.235,.825),(.290,.842),(.335,.880)],.011),([(.150,.850),(.205,.868),(.262,.905),(.300,.960)],.012),([(.118,.905),(.160,.930),(.190,.975),(.200,1.03)],.010),([(.325,.800),(.318,.850),(.345,.905),(.352,.960)],.007),
 ([(.845,.790),(.805,.820),(.760,.836),(.715,.872)],.011),([(.880,.850),(.835,.866),(.790,.905),(.760,.965)],.012),([(.905,.915),(.870,.938),(.845,.985),(.84,1.03)],.010),([(.655,.815),(.668,.860),(.655,.915),(.662,.965)],.007),
 ([(.205,.700),(.185,.745),(.182,.800),(.190,.850)],.004),([(.815,.700),(.838,.745),(.843,.800),(.838,.850)],.004)]
bm=np.zeros((H,W),np.float32);cm=np.zeros((H,W),np.float32)
for P,w in BU:
    c=bz(np.array(P)*[W,H],30);t=np.linspace(0,1,len(c));T=np.gradient(c,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]+1e-9;Nn=np.c_[-T[:,1],T[:,0]];e=np.sin(t**.6*np.pi)[:,None]**1.1*w*W;cv2.fillPoly(bm,[(np.r_[c,(c+Nn*e*1.5)[::-1]]*16).astype(np.int32)],1.,cv2.LINE_AA,4);e2_=np.sin(t**.7*np.pi)[:,None]**.7*.0011*W;cv2.fillPoly(cm,[(np.r_[c-Nn*e2_,(c+Nn*e2_)[::-1]]*16).astype(np.int32)],1.,cv2.LINE_AA,4)
km=(g==4);bm*=km*lit;im=im*(1-bm[...,None]*(1-np.array(SOYA[4])));cm*=km;im=im*(1-cm[...,None]*.9)+np.array([.08,.09,.20])*cm[...,None]*.9
# koʻz yogʻdusi soyada ham oq
oq=(al.min(2)>.995)&(g==1);im[oq]=(.99,.99,1.)
# ikkinchi pogʻona: eng chuqur soya (soch va kurtka)
n=no;m3=np.isin(g,(3,4));chq=q(-sil(n[...,2],m3,4*k),.38,.12)*m3*(1-lit);im*=1-.20*chq[...,None]
# soch yaltirogʻi: halqa, tishli qirra bilan
m=g==3;nz=sil(n[...,2],m,2*k);nx=n[...,0];xx=np.arange(W)[None]/W;tish=.045*np.sin(xx*150)+.03*np.sin(xx*67+1);hl=q(nz,.50+tish,.03)*q(-nz,-(.68+tish*.6),.03)*lit*m;im=im*(1-hl[...,None]*.62)+np.array([.62,.76,.96])*hl[...,None]*.62
# orqa-chapdan kontur nuri
to_=g>0;l_,n_=N.label(~to_);ar=np.bincount(l_.ravel());to_=to_|((ar<40000*k*k)[l_]&~to_);ich=N.distance_transform_edt(to_);rim=(ich<7*k)*q(-n[...,0],.35,.1)*np.isin(g,(3,4));im=im+(np.array([1.,.93,.80])-im)*rim[...,None]*.55
# --- chiziq: obyekt chegarasi, chuqurlik sakrashi, burma
def qir(a,t):return (np.abs(np.diff(a,axis=0,prepend=a[:1]))>t)|(np.abs(np.diff(a,axis=1,prepend=a[:,:1]))>t)
e1=qir(g.astype(float),.5);e2=qir(idx.astype(float),.5)&~e1&(qir(z,.02));e3=qir(z,.07)&~e1&~e2
nd=np.zeros((H,W),bool)
for i in range(3):nd|=qir(N.gaussian_filter(n[...,i],1.2*k),.16/k)
nd&=(g==4)|(g==5)|(g==2)
def qal(e,r):d=N.distance_transform_edt(~e);return np.clip(r-d+.5,0,1)
# ingichkalash: yorugʻlik tomonda chiziq yupqa
yor=N.gaussian_filter(lit,9*k);r1=(2.9-1.0*yor)*k;r2=(2.0-.9*yor)*k
def yirik(e,n):
    l_,_=N.label(e,np.ones((3,3)));ar=np.bincount(l_.ravel());return e&(ar[l_]>n)
e23=yirik(e2|e3|e1,40*k)&(e2|e3);e1=yirik(e1|e2|e3,40*k)&e1;nd=yirik(nd,60*k)
d1=N.distance_transform_edt(~e1);d2=N.distance_transform_edt(~e23);L=np.maximum(np.clip(r1-d1+.5,0,1),np.clip(r2-d2+.5,0,1)*.92);L=np.maximum(L,qal(nd,1.1*k)*.7)
CR={0:(.16,.14,.26),1:(.50,.24,.24),2:(.50,.24,.24),3:(.10,.10,.22),4:(.08,.09,.20),5:(.42,.14,.10),6:(.30,.32,.46),7:(.24,.26,.36)};lc=np.zeros((H,W,3),np.float32)
# chiziq rangi: eng yaqin (oldindagi) guruhdan, ikki tomonning toʻqrogʻi
gg=N.grey_dilation(np.where(g>0,g,0),size=int(3*k)|1)
for gi,c in CR.items():lc[gg==gi]=c
im=im*(1-L[...,None])+lc*L[...,None]
A=np.clip((g>0).astype(np.float32)+L,0,1)
im=np.clip(im,0,1).astype(np.float32);rgba=np.dstack([im*A[...,None],A]);rgba=cv2.resize(rgba,(int(W/SS),int(H/SS)),interpolation=cv2.INTER_AREA)
import fon;h,w=rgba.shape[:2];B=fon.fon(w,h);a=rgba[...,3:];I=B*(1-a)+rgba[...,:3]
# yorugʻlik tarqalishi
bl=cv2.GaussianBlur(np.clip(I-.90,0,1),(0,0),w*.018);I=I+bl*.5;I=fon.old(I,w,h);yy=np.linspace(0,1,h)[:,None,None];I=I*(1+.03*np.array([1,.3,-1.])*(1-yy))
I=I+np.random.RandomState(1).normal(0,.0028,(h,w,1));cv2.imwrite(out,(np.clip(I,0,1)[...,::-1]*255+.5).astype('uint8'))
