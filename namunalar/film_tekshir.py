import cv2,numpy as np,sys
from PIL import Image,ImageDraw
c=cv2.VideoCapture(sys.argv[1]);G=[];S={};i=0
pick=[1,40,75,90,100,140,178,185,215,245,250,280,300,320,335,345,380,400,440,475,483,520,560,598]
while 1:
    ok,f=c.read()
    if not ok:break
    i+=1;G.append(cv2.resize(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(480,270),interpolation=cv2.INTER_AREA))
    if i in pick:S[i]=cv2.cvtColor(cv2.resize(f,(480,270),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2RGB)
print('kadr',i);o=Image.new('RGB',(1920,1620));d=ImageDraw.Draw(o)
for k,n in enumerate(pick):
    if n in S:o.paste(Image.fromarray(S[n]),(k%4*480,k//4*270));d.text((k%4*480+6,k//4*270+4),str(n),fill='yellow')
o.save('/tmp/film.jpg',quality=90)
K=[1,97,181,247,337,397,481,601];m=np.array([g.mean() for g in G])
for a in range(7):
    w=m[K[a]-1:K[a+1]-1];g=np.array(G[K[a]-1:K[a+1]-1]).astype(float);dd=abs(np.diff(w,2));j=np.abs(np.diff(g,axis=0)).mean((1,2));print(a+1,'yorug %.1f'%w.mean(),'miltillash max %.2f ort %.3f'%(dd.max(),dd.mean()),'farq median %.2f max %.2f @%d'%(np.median(j),j.max(),K[a]+j.argmax()))
for nom,a,b,(x0,y0,x1,y1) in(('yuz',247,337,(700,200,1500,900)),('qol',181,247,(500,400,1500,1000)),('profil',97,181,(700,200,1500,1000))):
    v=[];c.set(1,a-1);pr=None
    for n in range(a,b):
        ok,f=c.read();g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY)[y0:y1,x0:x1]
        if pr is not None:
            p=cv2.goodFeaturesToTrack(pr,120,.02,12);q,s,_=cv2.calcOpticalFlowPyrLK(pr,g,p,None);v.append(np.median((q-p)[s==1],0))
        pr=g
    v=np.array(v);t=np.diff(v,axis=0);print(nom,'tezlanish px ort',abs(t).mean(0).round(2),'max',abs(t).max(0).round(2),'@',a+1+abs(t).max(1).argmax())
