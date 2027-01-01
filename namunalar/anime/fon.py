"""anime osmon: toʻq koʻkdan och rangga, dumaloq bulutlar, uchayotgan gulbarglar"""
import numpy as np,cv2
def fon(w,h):
    y=np.linspace(0,1,h)[:,None];T=[0,.45,.8,1.];C=np.array([[40,104,190],[92,166,226],[176,218,238],[232,238,236]])/255.
    I=np.stack([np.interp(y[:,0],T,C[:,i]) for i in range(3)],1)[:,None].repeat(w,1).astype(np.float32)
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32);yy/=w;xx/=w;r=np.random.RandomState(11)
    def bulut(I,cx,cy,en,n,rang,soya,boy):
        """koʻp dumaloq toʻp: har biri oʻz soyasi bilan, orqadan oldinga"""
        B=[]
        for _ in range(n):
            u=r.uniform(-1,1);t=(1-abs(u)**1.6);hh=boy*t*r.uniform(.15,1);B.append((cx+u*en,cy-hh,(.035+.075*t*(1-hh/boy*.45))*en/.35*r.uniform(.7,1.1)))
        B.sort(key=lambda b:b[1]);H=np.full((h,w),-1.,np.float32);S=np.zeros((h,w),np.float32)
        for bx,by,br in B:
            dx,dy=(xx-bx)/br,(yy-by)/br;d=dx*dx+dy*dy;wob=.06*np.sin(np.arctan2(dy,dx)*7+bx*50);m=d<(1+wob);nz=np.sqrt(np.clip(1-d,0,1));l=(dx*.55-dy*.62+nz*.45);S=np.where(m,l,S);H=np.where(m,1,H)
        a=cv2.GaussianBlur((H>0).astype(np.float32),(0,0),w*.0012);a*=np.clip((cy+.035-yy)/.06,0,1);s=cv2.GaussianBlur(S,(0,0),w*.0022);s1=np.clip((s-.34)/.05,0,1)[...,None];s2=np.clip((s+.02)/.06,0,1)[...,None];c=np.array(soya[1])*(1-s2)+np.array(soya[0])*s2;c=c*(1-s1)+np.array(rang)*s1;return I*(1-a[...,None])+c*a[...,None]
    R=h/w
    I=bulut(I,.90,R*.60,.42,90,(.96,.965,.975),((.74,.83,.93),(.58,.72,.88)),.52);I=bulut(I,.06,R*.66,.36,70,(.965,.965,.97),((.76,.84,.93),(.61,.74,.89)),.34);I=bulut(I,.45,R*.80,.70,90,(.95,.955,.965),((.80,.87,.94),(.68,.79,.91)),.18)
    return cv2.GaussianBlur(I.astype(np.float32),(0,0),w*.0011)
def old(I,w,h):
    r=np.random.RandomState(5)
    for i in range(26):
        s=w*r.choice([.008,.012,.016,.034],p=[.35,.35,.22,.08]);cx,cy=r.uniform(0,w),r.uniform(.02,1)*h
        if abs(cx/w-.5)<.30 and cy/h>.12:continue
        a=r.uniform(0,np.pi);t=np.linspace(-1,1,24);e=.42*np.cos(t*np.pi/2)**.8;P=np.r_[np.c_[t,e],np.c_[t[::-1],-e[::-1]*r.uniform(.2,1)]]*s;R=np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]);P=P@R.T+[cx,cy];m=np.zeros((h,w),np.float32);cv2.fillPoly(m,[(P*16).astype(np.int32)],1.,cv2.LINE_AA,4);b=s/w*.10 if s<w*.03 else .006;m=cv2.GaussianBlur(m,(0,0),max(.4,w*b))[...,None]*.95;c=np.array([1.,.80,.84]) if i%2 else np.array([1.,.90,.91]);I=I*(1-m)+c*m
    return I
