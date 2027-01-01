"""Haydovchi: erkak qahramon oʻrindiqda, qoʻllari rulda (9 va 3), kamari taqilgan. Mashina oʻlchamiga (metr) kichraytiriladi"""
import sys,os,math
import numpy as np
for p in('/home/claude/blender-server','/home/claude/blender-server/namunalar',os.getcwd(),os.path.join(os.getcwd(),'namunalar')):
    if os.path.isdir(p) and p not in sys.path:sys.path.insert(0,p)
_a=sys.argv;sys.argv=['t']
from odamlar import ODAM
from inson import *
import mimik_v as MV
sys.argv=_a
import salon as SL
K=.1;OFF=V((.086,SL.YD,.222));RZ=M.Rotation(math.radians(-90),3,'Z')
c2r=lambda c:RZ.transposed()@((V(c)-OFF)/K)                    # mashina -> skelet
r2c=lambda p:RZ@V(p)*K+OFF
dr=lambda d:RZ.transposed()@V(d)
class Rig:
    def __init__(s,r):s.r=r;s.A=r.data.bones;s.G={};s.H={}
    def ota(s,b):
        p=s.A[b].parent
        if p is None:return M.Identity(3),V((0,0,0)),V((0,0,0))
        if p.name not in s.G:s.qoy(p.name,s.ota(p.name)[0])
        return s.G[p.name],s.H[p.name],p.head_local
    def bosh(s,b):G,h,h0=s.ota(b);return h+G@(s.A[b].head_local-h0)
    def qoy(s,b,G,f=None,joy=None):
        Gp,h,h0=s.ota(b);s.G[b]=G;s.H[b]=h+Gp@(s.A[b].head_local-h0);B=s.A[b].matrix_local.to_3x3();q=s.r.pose.bones[b];q.rotation_mode='QUATERNION';Q=(B.inverted()@Gp.inverted()@G@B).to_quaternion()
        if f is not None and q.rotation_quaternion.dot(Q)<0:Q.negate()
        q.rotation_quaternion=Q;f is not None and q.keyframe_insert('rotation_quaternion',frame=f)
def bas(x,z):x=x.normalized();z=(z-x*z.dot(x)).normalized();return M((x,z,x.cross(z))).transposed()
def Rx(a):return M.Rotation(math.radians(a),3,'X')
def Ry(a):return M.Rotation(math.radians(a),3,'Y')
def Rzz(a):return M.Rotation(math.radians(a),3,'Z')
def ikki(R,b1,b2,T,qutb,f=None):
    """ikki suyakli IK, qaytaradi uchi"""
    A=R.A;S=R.bosh(b1);h1,h2=A[b1].head_local,A[b2].head_local;e=[c for c in A[b2].children if c.name.startswith(('hand','foot'))][0].head_local;v1,v2=h2-h1,e-h2;l1,l2=v1.length,v2.length;d=T-S;dl=min(d.length,(l1+l2)*.998);d.normalize();al=math.acos(max(-1,min(1,(l1*l1+dl*dl-l2*l2)/(2*l1*dl))));p=(qutb-d*qutb.dot(d)).normalized();Kn=S+(d*math.cos(al)+p*math.sin(al))*l1;T=S+d*dl
    n0=v1.cross(v2);n1=(Kn-S).cross(T-Kn);G1=bas(Kn-S,n1)@bas(v1,n0).transposed();G2=bas(T-Kn,n1)@bas(v2,n0).transposed();return G1,G2,T,v2
def qolrul(R,n,nuq,oq,ich,f=None,bur_=0.):
    """qoʻl rul chambarida: nuq=chambar markazi, oq=rul oʻqi (haydovchidan oldinga), ich=chambar markaziga yoʻnalish (skelet fazosida)"""
    A=R.A;s=1 if n=='l' else -1;up=oq.cross(ich).normalized();up=up if up.z>0 else -up;fd=(oq*.90+ich*.10+up*.34).normalized();nk=(ich-fd*ich.dot(fd)).normalized();C='clavicle_'+n;R.qoy(C,R.G['spine_03']@Ry(s*1)@Rzz(s*-5),f)
    T=nuq-fd*.84-nk*.27-up*.10;G1,G2,T,v2=ikki(R,'upperarm_'+n,'lowerarm_'+n,T,V((.62*s,.25,-1.)),f);hd='hand_'+n
    fd0=A['middle_01_'+n].tail_local-A[hd].head_local;nk0=(A['index_01_'+n].head_local-A[hd].head_local).cross(A['pinky_01_'+n].head_local-A[hd].head_local)*-s;G3=bas(fd,nk)@bas(fd0,nk0).transposed()
    ax=(G2@v2).normalized();w0=(G2@bas(fd0,nk0)).col[1];tw=(G3@bas(fd0,nk0)).col[1];a=w0-ax*w0.dot(ax);b=tw-ax*tw.dot(ax);an=math.atan2(ax.dot(a.cross(b)),a.dot(b));G2=M.Rotation(an*.62,3,ax)@G2;G1=M.Rotation(an*.10,3,(G1@(A['lowerarm_'+n].head_local-A['upperarm_'+n].head_local)).normalized())@G1
    R.qoy('upperarm_'+n,G1,f);R.qoy('lowerarm_'+n,G2,f);R.qoy(hd,G3,f)
def barmoqlar(R,n,f=None,q=(48,66,38),th=(0,16,20,.60,.75,.12)):
    """chambarni oʻrab ushlash"""
    A=R.A;s=1 if n=='l' else -1;h=lambda x:A[f'{x}_{n}'].head_local;w=h('hand');nk=(h('index_01')-w).cross(h('pinky_01')-w).normalized()*s;md=(h('middle_03')-h('middle_01')).normalized()
    for i,fi in enumerate(('index','middle','ring','pinky')):
        for j,an in((1,q[0]+3*i),(2,q[1]+1*i),(3,q[2])):
            b=A[f'{fi}_0{j}_{n}'];d=(b.tail_local-b.head_local).normalized();ax=md.cross(nk).normalized();B=b.matrix_local.to_3x3();Y=M.Identity(3)
            if j==1:yd=md-nk*md.dot(nk)+nk*d.dot(nk);Y=M.Identity(3).to_quaternion().slerp(d.rotation_difference(yd.normalized()),.8).to_matrix()
            p=R.r.pose.bones[b.name];p.rotation_mode='QUATERNION';p.rotation_quaternion=(B.inverted()@M.Rotation(math.radians(-an),3,ax)@Y@B).to_quaternion()
    up=(h('index_01')-h('pinky_01')).normalized();kf=-nk;T=(up*th[3]+kf*th[4]+md*th[5]).normalized();Q=None      # kaft tomonga, chambar ustidan
    for j,an in((1,0),(2,th[1]),(3,th[2])):
        b=A[f'thumb_0{j}_{n}'];d=(b.tail_local-b.head_local).normalized();B=b.matrix_local.to_3x3()
        if j==1:Q=d.rotation_difference(T).to_matrix();G=Q
        else:iq=Q.transposed();G=M.Rotation(math.radians(an),3,d.cross(iq@(md*.8+up*.3)).normalized())
        p=R.r.pose.bones[b.name];p.rotation_mode='QUATERNION';p.rotation_quaternion=(B.inverted()@G@B).to_quaternion()
def kichray(O):
    """10 sm birlikdagi materiallar metrga: bump va teri osti nuri masofasi 10 marta kichik"""
    S=set()
    for o in O.values():
        for m in (o.data.materials if o and hasattr(o.data,'materials') else ()):
            if m is None or m.name in S:continue
            S.add(m.name)
            for t in [m.node_tree]+[n.node_tree for n in m.node_tree.nodes if n.type=='GROUP']:
                for n in t.nodes:
                    if n.type=='BUMP':n.inputs['Distance'].default_value*=K
                    if n.type=='DISPLACEMENT':n.inputs['Scale'].default_value*=K
                    if n.type=='BSDF_PRINCIPLED':n.inputs['Subsurface Scale'].default_value*=K
                    if n.type=='SUBSURFACE_SCATTERING':n.inputs['Scale'].default_value*=K
def ushla(R,E,f=None):
    """qoʻllar rul bilan birga: E=rul obyektining matritsasi"""
    q=E.to_3x3();oq=dr(q@V((0,0,-1)));c=E.translation
    for n,x in(('l',-1),('r',1)):a=math.radians(8);p=c+q@V((x*SL.RR*math.cos(a),SL.RR*math.sin(a),0));ic=dr((c-p).normalized());qolrul(R,n,c2r(p),oq,ic,f)
def boshla(rul,bosh_b=(0,0,0)):
    m,O=inson(ODAM['erkak']);r=O['suyak'];R=Rig(r);G=Rx(-27);R.qoy('pelvis',Rx(-30));R.qoy('spine_01',Rx(-28));R.qoy('spine_02',Rx(-23));R.qoy('spine_03',Rx(-18));R.qoy('neck_01',Rx(-6));R.qoy('head',Rx(3))
    for n,s,t in(('l',1,(-.565,SL.YD-.115,.315)),('r',-1,(-.600,SL.YD+.085,.318))):
        T=c2r(t);G1,G2,T,_=ikki(R,'thigh_'+n,'calf_'+n,T,V((.22*s,-.3,1.)));R.qoy('thigh_'+n,G1);R.qoy('calf_'+n,G2);R.qoy('foot_'+n,Rx(-38)@Rzz(s*6));R.qoy('ball_'+n,Rx(-30)@Rzz(s*6))
    bpy.context.view_layer.update();ushla(R,rul.matrix_world);[barmoqlar(R,n) for n in'lr'];e=bpy.data.objects.new('HAYDOVCHI',None);bpy.context.scene.collection.objects.link(e);e.scale=(K,)*3;e.location=OFF;e.rotation_euler=0,0,math.radians(-90);r.parent=e;kichray(O);return m,O,R,e
def kamar(O,mt,ota=None):
    """xavfsizlik kamari: koʻylak yuzasiga yotqizilgan tasma"""
    from mathutils.bvhtree import BVHTree
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();o=O['male_koylak01'].evaluated_get(dg);me=o.to_mesh();W=o.matrix_world;bv=BVHTree.FromPolygons([W@v.co for v in me.vertices],[p.vertices[:] for p in me.polygons]);y=SL.YD;a=V((.285,y-.135,.80));b=V((.05,y+.165,.375));n=V((-.92,0,.40)).normalized();P=[];t=(b-a).normalized();sd=n.cross(t).normalized()
    yo=[]                                                                          # yelka ustidan oshib oʻtish, keyin koʻkrak boʻylab
    c0=a-n*.10
    for w in np.linspace(75,4,16):q=math.radians(w);dd=(n*math.cos(q)-t*math.sin(q)).normalized();yo.append((c0+dd*.35,-dd,dd))
    for u in np.linspace(0,1.,64):yo.append((a+(b-a)*u+n*.35,-n,n))
    for p,d_,nn in yo:P.append([(lambda h:h+nn*.0035 if h else None)(bv.ray_cast(p+sd*.0235*e,d_,.6)[0]) for e in(-1,-.33,.33,1)])
    H=np.array([[tuple(q) for q in ro] for ro in P if all(ro)]);NN=np.array([tuple(y[2]) for y,ro in zip(yo,P) if all(ro)]);D=(H*NN[:,None]).sum(2);X=D.max(1)-D.mean(1);H+=((D.max(1)[:,None]-D)*.55)[:,:,None]*NN[:,None]
    c_=H.copy()
    for _ in range(10):c_[1:-1]=.5*c_[1:-1]+.25*(c_[2:]+c_[:-2])
    H=c_+np.maximum(0,((H-c_)*NN[:,None]).sum(2))[:,:,None]*NN[:,None]*.8;Q=[[V(q) for q in ro] for ro in H];yel=V((.615,y-.27,.885));cm=sum(Q[0],V())/4;s0=Q[0];up=[[c+(q-cm) for q in s0] for c in(cm.lerp(yel,u) for u in np.linspace(1,0,12)[:-1])];print('kamar',len(Q),len(P))
    Q=up+Q;v,f=SL.tor(Q);tm=SL.M('tasma',(.011,.011,.012),.62);SL.quti(yel+V((-.02,-.022,-.022)),yel+V((.03,.012,.03)),mt['qora2'],.008);k=SL.mesh('kamar_t',v,f,tm,1);z=k.modifiers.new('q','SOLIDIFY');z.thickness=.0016;z.offset=1;e=sum(Q[-1],V())/4;SL.quti(e-V((.012,.028,.045)),e+V((.012,.028,.01)),mt['qora2'],.006,(.55,0,0));o.to_mesh_clear();return k
