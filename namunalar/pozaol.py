"""Videodan gavda nuqtalari (33 ta, 2D va 3D metrda). python3 pozaol.py video chiqish.npz bosh_kadr oxir_kadr cx cy olcham  (piksel, birinchi kadrda odam atrofidagi kvadrat)"""
import sys,cv2,numpy as np
from ai_edge_litert.interpreter import Interpreter
def ol(v,a,b,cx,cy,S,qadam=1,model='heavy'):
    I=Interpreter(f'/home/claude/poza/mp/package/pose_landmark_{model}.tflite',num_threads=2);I.allocate_tensors();i0=I.get_input_details()[0]['index'];o={tuple(d['shape']):d['index'] for d in I.get_output_details()}
    c=cv2.VideoCapture(v);c.set(1,a);P=[];W=[];Q=[]
    for f in range(a,b):
        ok,x=c.read()
        if not ok: break
        if (f-a)%qadam: continue
        for t in range(3 if f==a else 1):
            s=S/256;M=np.array([[s,0,cx-S/2],[0,s,cy-S/2]],float);y=cv2.warpAffine(x,M,(256,256),flags=cv2.WARP_INVERSE_MAP|cv2.INTER_AREA);I.set_tensor(i0,(y[None,:,:,::-1]/255.).astype(np.float32));I.invoke();L=I.get_tensor(o[(1,195)]).reshape(39,5);q=float(I.get_tensor(o[(1,1)])[0,0]);p=L[:,:2]*s+[cx-S/2,cy-S/2]
            if q>.4: cx,cy=p[33];S=2.5*np.hypot(*(p[34]-p[33]))
        P.append(np.c_[p[:33],L[:33,3]]);W.append(I.get_tensor(o[(1,117)]).reshape(39,3)[:33]);Q.append(q)
    return np.array(P),np.array(W),np.array(Q)
def bur(a,b,c): u,v=a-b,c-b;return np.degrees(np.arccos(np.clip((u*v).sum(-1)/np.linalg.norm(u,axis=-1)/np.linalg.norm(v,axis=-1),-1,1)))
def olchov(P,W,Q,fps,nom=''):
    k=Q>.5;f=lambda x:f'{np.mean(x[k]):.1f} [{np.percentile(x[k],5):.1f}..{np.percentile(x[k],95):.1f}]';sh=np.linalg.norm(W[:,11]-W[:,12],axis=1);hp=np.linalg.norm(W[:,23]-W[:,24],axis=1);bo=np.linalg.norm((W[:,11]+W[:,12])/2-(W[:,23]+W[:,24])/2,axis=1);qu=np.linalg.norm(W[:,7]-W[:,8],axis=1);en=np.linalg.norm(W[:,11]-W[:,13],axis=1)+np.linalg.norm(W[:,13]-W[:,15],axis=1);oy=np.linalg.norm(W[:,24]-W[:,26],axis=1)+np.linalg.norm(W[:,26]-W[:,28],axis=1)
    print('##',nom,'ishonch',Q.mean().round(2),k.sum(),'kadr');print('  yelka/gavda',f(sh/bo*100),'tos/yelka',f(hp/sh*100),'quloqlar/yelka',f(qu/sh*100),'qo`l/gavda',f(en/bo*100),'oyoq/gavda',f(oy/bo*100))
    print('  tirsak o`ng',f(180-bur(W[:,12],W[:,14],W[:,16])),'chap',f(180-bur(W[:,11],W[:,13],W[:,15])));d=(W[:,11]+W[:,12]-W[:,23]-W[:,24])/2;print('  gavda egilishi',f(np.degrees(np.arctan2(np.hypot(d[:,0],d[:,2]),-d[:,1]))));h=(W[:,7]+W[:,8]-W[:,11]-W[:,12])/2;print('  bo`yin/bosh oldinga',f(np.degrees(np.arctan2(-h[:,2],-h[:,1]))))
if __name__=='__main__':
    v,o=sys.argv[1:3];a,b=map(int,sys.argv[3:5]);x=list(map(float,sys.argv[5:8]));P,W,Q=ol(v,a,b,*x);np.savez(o,P=P,W=W,Q=Q);olchov(P,W,Q,cv2.VideoCapture(v).get(5),o)
