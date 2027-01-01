"""anime yuz tasviri: koʻz, qosh, ogʻiz. Tekislik (x,z) -> rasm. Chap-oʻng oʻlchami model birligida"""
from PIL import Image,ImageDraw,ImageFilter,ImageChops
import numpy as np,math
S=1100;X0,X1,Z0,Z1=-1.,1.,-1.05,.95;W,H=int((X1-X0)*S),int((Z1-Z0)*S)
p=lambda x,z:((x-X0)*S,(Z1-z)*S)
def bz(P,n=40):
    """silliq egri chiziq (Catmull-Rom)"""
    P=np.array(P,float);Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
    for i in range(1,len(Q)-2):
        a,b,c,d=Q[i-1:i+3]
        for t in np.linspace(0,1,n,endpoint=False):o.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.array(o+[P[-1]])
def chiz(teri=(250,217,196),iris=((24,58,74),(46,138,150),(150,226,214))):
    im=Image.new('RGB',(W,H),teri);d=ImageDraw.Draw(im);poly=lambda P,c,D=d:D.polygon([p(*q) for q in P],fill=c)
    # yonoq qizilligi
    b=Image.new('L',(W,H),0);bd=ImageDraw.Draw(b)
    for s in(1,-1):x,y=p(s*.40,-.40);bd.ellipse((x-150,y-62,x+150,y+62),fill=38)
    im.paste(Image.new('RGB',(W,H),(244,160,146)),mask=b.filter(ImageFilter.GaussianBlur(38)));d=ImageDraw.Draw(im)
    for s in(1,-1):
        f=lambda P:[(s*x,z) for x,z in P]
        yu=bz([(.150,-.155),(.178,-.085),(.25,-.022),(.35,-.006),(.44,-.026),(.518,-.082)]);pa=bz([(.515,-.075),(.475,-.170),(.38,-.222),(.28,-.222),(.205,-.198),(.150,-.155)]);oq=np.vstack([yu,pa])
        m=Image.new('L',(W,H),0);ImageDraw.Draw(m).polygon([p(*q) for q in f(oq)],fill=255)
        e=Image.new('RGB',(W,H),(250,250,252));ed=ImageDraw.Draw(e)
        # iris: pastga yorishadigan rang, qorachiq, yogʻdular
        cx,cz,rx,rz=s*.330-.010,-.105,.104,.138;yy,xx=np.mgrid[0:H,0:W];ux=(xx/S+X0-cx)/rx;uz=(Z1-yy/S-cz)/rz;r=np.hypot(ux,uz);A=np.array(e,float);t=np.clip((1-uz)/2,0,1)[...,None];c=np.where(t<.5,np.array(iris[0])*(1-t*2)+np.array(iris[1])*t*2,np.array(iris[1])*(2-2*t)+np.array(iris[2])*(2*t-1));an=np.arctan2(uz,ux);yog=(np.sin(an*23)>.35)&(r>.48)&(r<.80)&(uz<.15);c=np.where(yog[...,None],c*.80+45,c);k=(r<1);A[k]=c[k];A[(r<1)&(r>.90)]=(16,34,48)
        q=np.hypot(ux/.44,(uz-.02)/.46)<1;A[q]=(12,22,34);e=Image.fromarray(A.astype('uint8'));ed=ImageDraw.Draw(e)
        sh=Image.new('L',(W,H),0);ImageDraw.Draw(sh).polygon([p(*q) for q in f(np.vstack([yu+[0,.03],(yu-[0,.046])[::-1]]))],fill=120);e=Image.composite(Image.eval(e,lambda v:int(v*.62)),e,sh.filter(ImageFilter.GaussianBlur(3)));ed=ImageDraw.Draw(e)
        for dx,dz,a,b_ in((-.045,.055,.036,.046),(.050,-.070,.017,.021)):x,y=p(cx+dx,cz+dz);ed.ellipse((x-a*S,y-b_*S,x+a*S,y+b_*S),fill=(255,255,255))
        im.paste(e,mask=m);d=ImageDraw.Draw(im);tim=(34,22,30)
        # yuqori kiprik: tashqi burchagi qalin
        n=len(yu);u=np.linspace(0,1,n);th=.010+.034*np.sin(np.clip(u*1.05,0,1)*math.pi*.62)**1.4;th[-8:]*=np.linspace(1,.5,8);poly(f(np.vstack([yu-[0,.004],(yu+np.stack([u*.006,th],1))[::-1]])),tim)
        poly(f([(.49,-.030),(.572,-.045),(.515,-.088)]),tim);pass
        g=pa[6:95];un=np.linspace(0,1,len(g));tt=.0075*np.sin(un*math.pi)**.6;poly(f(np.vstack([g,(g-np.stack([0*un,tt],1))[::-1]])),(96,62,62))
        v=bz([(.23,.040),(.31,.064),(.41,.056),(.49,.016)]);un=np.linspace(0,1,len(v));tt=.0075*np.sin(un*math.pi);poly(f(np.vstack([v,(v-np.stack([0*un,tt],1))[::-1]])),(176,112,100))
        q=bz([(.120,.098),(.25,.150),(.41,.186),(.575,.128)]);un=np.linspace(0,1,len(q));tt=.056*(1-un)**.45*np.clip(un*9+.35,0,1)*np.clip((1-un)*3,0,1)+.006;poly(f(np.vstack([q,(q-np.stack([0*un,tt],1))[::-1]])),(44,32,44))
    # burun soyasi va ogʻiz
    d.polygon([p(*q) for q in [(.012,-.425),(.040,-.452),(.004,-.462)]],fill=(214,140,124))
    o=bz([(-.150,-.652),(-.07,-.672),(0,-.668),(.07,-.674),(.155,-.640)]);un=np.linspace(0,1,len(o));tt=.0085*np.sin(un*math.pi)**.4+.002;d.polygon([p(*q) for q in np.vstack([o+np.stack([0*un,tt*.4],1),(o-np.stack([0*un,tt],1))[::-1]])],fill=(120,54,54))
    o=bz([(-.045,-.738),(0,-.746),(.05,-.736)]);un=np.linspace(0,1,len(o));tt=.007*np.sin(un*math.pi);d.polygon([p(*q) for q in np.vstack([o,(o-np.stack([0*un,tt],1))[::-1]])],fill=(206,138,122))
    im.save('yuz.png');return im
if __name__=='__main__':chiz()
