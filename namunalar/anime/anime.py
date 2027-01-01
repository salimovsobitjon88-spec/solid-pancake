import bpy,bmesh,numpy as np,math,sys
from mathutils import Vector as V
from skimage.measure import marching_cubes
import yuzrasm
W,H=int(sys.argv[1]),int(sys.argv[2]);BUR=float(sys.argv[3]) if len(sys.argv)>3 else -24
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;yuzrasm.chiz()
ip=lambda z,T:np.interp(z,[t[0] for t in T],[t[1] for t in T])
from scipy.interpolate import PchipInterpolator as PI
ID=[0];RANG={}
def mat(n,c=None,tex=None):
    m=bpy.data.materials.new(n);m.use_nodes=True;t=m.node_tree;t.nodes.clear();o=t.nodes.new('ShaderNodeOutputMaterial');d=t.nodes.new('ShaderNodeBsdfDiffuse');t.links.new(d.outputs[0],o.inputs[0])
    if c:d.inputs[0].default_value=(*[x/255 for x in c],1)
    else:
        i=t.nodes.new('ShaderNodeTexImage');i.image=bpy.data.images.load(tex);i.image.colorspace_settings.name='Non-Color';i.extension='EXTEND';t.links.new(i.outputs[0],d.inputs[0])
    return m
TERI=(250,217,196);M=dict(yuz=mat('yuz',tex='./yuz.png'),teri=mat('teri',TERI),soch=mat('soch',(58,66,104)),kurtka=mat('kurtka',(44,62,104)),astar=mat('astar',(238,122,62)),mayka=mat('mayka',(246,244,240)),zip=mat('zip',(214,218,228)))
# guruh: passidagi son = guruh*1000 + tutam
G=dict(yuz=1,teri=2,soch=3,kurtka=4,astar=5,mayka=6,zip=7)
def ob(vs,fs,g,nom=None,smooth=True):
    me=bpy.data.meshes.new(g);me.from_pydata([tuple(map(float,v)) for v in vs],[],[tuple(map(int,f)) for f in fs]);o=bpy.data.objects.new(g,me);sc.collection.objects.link(o);me.materials.append(M[g])
    b=bmesh.new();b.from_mesh(me);bmesh.ops.recalc_face_normals(b,faces=b.faces);b.to_mesh(me);b.free()
    if smooth:me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    ID[0]+=1;o.pass_index=G[g]*1000+ID[0];return o
# --- bosh: kesimlar boʻyicha
wz=PI([-.985,-.95,-.88,-.78,-.62,-.45,-.25,0,.3,.6,.8,.93,.99],[.0,.115,.225,.365,.545,.665,.745,.79,.80,.70,.53,.30,0])
fz=PI([-.985,-.88,-.66,-.5,-.1,.1,.35,.6,.8,.93,.99],[-.60,-.715,-.735,-.745,-.715,-.765,-.76,-.62,-.42,-.16,.1])
bz_=PI([-.985,-.9,-.75,-.55,-.35,-.1,.3,.6,.8,.93,.99],[-.56,-.36,-.08,.28,.52,.76,.92,.82,.62,.38,.1])
cz_=PI([-.985,-.6,-.2,.3,.99],[-.58,-.26,.02,.1,.1])
def bosh(z,a,k=0):
    w,f,b,c=wz(z)+k,fz(z)-k,bz_(z)+k,cz_(z);s,co=np.sin(a),np.cos(a);p=.92
    x=w*np.sign(s)*np.abs(s)**p;y=np.where(co>0,c-(c-f)*np.abs(co)**p,c+(b-c)*np.abs(co)**p)
    bur=(np.exp(-((z+.44)/.055)**2)*.085+np.exp(-((z+.33)/.15)**2)*.035)*np.exp(-(x/.06)**2)*(co>0)
    return x,y-bur
zz=-.985+1.975*(1-np.cos(np.linspace(0,np.pi,150)))/2;aa=np.linspace(-np.pi,np.pi,240,endpoint=False);vs=[];nA=len(aa)
for z in zz:x,y=bosh(z,aa);vs+=list(np.stack([x,y,np.full(nA,z)],1))
fs=[(i*nA+j,i*nA+(j+1)%nA,(i+1)*nA+(j+1)%nA,(i+1)*nA+j) for i in range(len(zz)-1) for j in range(nA)]
B=ob(vs,fs,'yuz');uv=B.data.uv_layers.new();C=np.array([v.co for v in B.data.vertices]);L=np.zeros(len(B.data.loops),int);B.data.loops.foreach_get('vertex_index',L);P=C[L]
yr=yuzrasm;U=np.stack([(P[:,0]-yr.X0)/(yr.X1-yr.X0),(P[:,2]-yr.Z0)/(yr.Z1-yr.Z0)],1);pi=np.repeat(np.arange(len(B.data.polygons)),[p.loop_total for p in B.data.polygons]);orq=np.zeros(len(B.data.polygons),bool);orq[pi[(P[:,1]>-.1)|(np.abs(P[:,0])>.765)]]=True;U[orq[pi]]=(.5,.95);uv.data.foreach_set('uv',U.ravel())
osh=bpy.data.objects.new('bosh',None);sc.collection.objects.link(osh)
# --- SDF yordamchi
def sdf(f,lo,hi,h,g,sil=0):
    ax=[np.arange(a,b+h,h) for a,b in zip(lo,hi)];X=np.meshgrid(*ax,indexing='ij');v,fa,_,_=marching_cubes(f(*X),0,spacing=(h,)*3);return ob(v+np.array(lo),fa,g)
def el(x,y,z,c,r):q=np.sqrt(((x-c[0])/r[0])**2+((y-c[1])/r[1])**2+((z-c[2])/r[2])**2);return (q-1)*min(r)
def kap(x,y,z,a,b,ra,rb):
    a,b=np.array(a,float),np.array(b,float);d=b-a;t=np.clip(((x-a[0])*d[0]+(y-a[1])*d[1]+(z-a[2])*d[2])/(d@d),0,1);return np.sqrt((x-a[0]-t*d[0])**2+(y-a[1]-t*d[1])**2+(z-a[2]-t*d[2])**2)-(ra+(rb-ra)*t)
sm=lambda a,b,k:-k*np.logaddexp(-a/k,-b/k)
SX=lambda a,b,k:-sm(-a,-b,k)
qul=[]
for s in(1,-1):
    o=sdf(lambda x,y,z:SX(el(x,y,z,(s*.80,.10,-.20),(.075,.15,.215)),-el(x,y,z,(s*.90,.05,-.18),(.07,.085,.14)),.012),(s*.80-.15,-.15,-.50),(s*.80+.15,.35,.1),.012,'teri');qul.append(o)
# --- soch tutamlari
def tutam(yo,w,q=.30,uch=1.,bosh_=.55,n=26,mar=(0,.1,.25),egat=.0):
    """yo: nuqtalar, w: yarim eni, q: qalinligi. Uchi oʻtkir, oʻrtasi keng, usti qirrali"""
    yo=yuzrasm.bz(yo,24);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(yo,axis=0),axis=1))];t=np.linspace(0,1,n);P=np.stack([np.interp(t*d[-1],d,yo[:,i]) for i in range(3)],1);T=np.gradient(P,axis=0);T/=np.linalg.norm(T,axis=1)[:,None]
    N=P-np.array(mar);N-=(N*T).sum(1)[:,None]*T;N/=np.linalg.norm(N,axis=1)[:,None];S=np.cross(T,N)
    e=np.where(t<.42,bosh_+(1-bosh_)*np.sin(t/.42*np.pi/2),np.clip(np.cos((t-.42)/.58*np.pi/2),.004,1)**.85)*w
    prof=[(-1,0),(-.55,.55),(0,1.),(.55,.55),(1,0),(.5,-.45),(-.5,-.45)];k=len(prof);vs=[]
    for i in range(n):
        for a,b in prof:vs.append(P[i]+S[i]*a*e[i]+N[i]*b*e[i]*q*2)
    fs=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(n-1) for j in range(k)]+[tuple(range(k))]
    o=ob(vs,fs,'soch');m=o.modifiers.new('s','SUBSURF');m.levels=m.render_levels=2;qul.append(o);return o
# soch qopqogʻi: peshona chizigʻidan yuqori
vs=[];zq=np.linspace(-.45,.99,80)
def qop(z,a,k=.085):x,y=bosh(z,a,k);return x,y
cap=[];nq=70;hl=np.interp(np.abs(aa),[0,.45,.9,1.15,1.35,1.55,1.75,2.1,3.2],[.60,.56,.42,.12,-.20,-.16,.05,-.42,-.46]);hl=np.convolve(np.r_[hl[-4:],hl,hl[:4]],np.ones(9)/9,'valid')
for i in range(nq):
    zz_=hl+(.99-hl)*np.sin(i/(nq-1)*np.pi/2)
    for j in range(nA):
        x,y=bosh(zz_[j],aa[j:j+1]);k=1.02+.08*min(1,i/8);cap.append((x[0]*k,(y[0]-.1)*k+.1,(zz_[j]-.1)*(1+.10*min(1,i/8))+.1))
fs=[(i*nA+j,i*nA+(j+1)%nA,(i+1)*nA+(j+1)%nA,(i+1)*nA+j) for i in range(nq-1) for j in range(nA)]
qul.append(ob(cap,fs,'soch'))
# peshona kokili (toj (0.1,-.1,1.12) dan)
K=[ # ildiz, oʻrta, uch, en
 ([(.10,-.25,1.10),(.30,-.74,.86),(.30,-.97,.42),(.13,-.99,.02)],.150),
 ([(.10,-.22,1.11),(.44,-.66,.86),(.56,-.86,.44),(.46,-.90,.06)],.150),
 ([(.10,-.30,1.09),(.10,-.82,.84),(.02,-1.00,.46),(-.10,-1.0,.14)],.150),
 ([(.08,-.28,1.10),(-.14,-.80,.86),(-.30,-.97,.46),(-.38,-.95,.08)],.155),
 ([(.06,-.22,1.11),(-.36,-.70,.88),(-.58,-.86,.48),(-.64,-.80,.02)],.155),
 ([(.04,-.15,1.12),(-.56,-.50,.88),(-.82,-.62,.42),(-.84,-.56,-.14)],.160),
 ([(.12,-.15,1.12),(.58,-.48,.88),(.82,-.62,.42),(.80,-.60,-.10)],.160),
 ([(.10,-.10,1.11),(.70,-.25,.84),(.95,-.36,.36),(.93,-.38,-.20),(.80,-.46,-.56)],.140),
 ([(.02,-.10,1.11),(-.68,-.25,.84),(-.95,-.36,.36),(-.94,-.38,-.20),(-.80,-.46,-.60)],.140),
 ([(.10,-.30,1.10),(.19,-.86,.82),(.16,-1.03,.50),(.05,-1.04,.26)],.085),
 ([(.06,-.28,1.10),(-.26,-.82,.84),(-.46,-.97,.50),(-.54,-.95,.24)],.085)]
for p,w in K:tutam(p,w*1.12,q=.20)
for p,w in [([(.10,-.3,1.11),(.38,-.76,.86),(.42,-1.00,.42),(.34,-1.0,.16)],.045),([(.08,-.3,1.11),(-.04,-.88,.84),(-.14,-1.05,.46),(-.20,-1.04,.20)],.05),([(.1,-.2,1.13),(.66,-.45,.90),(.73,-.82,.42),(.66,-.84,.00)],.055),([(.05,-.2,1.13),(-.5,-.62,.90),(-.74,-.80,.42),(-.77,-.76,.02)],.05),([(.1,-.3,1.12),(.24,-.84,.86),(.24,-1.05,.46),(.22,-1.05,.22)],.035)]:tutam(p,w,q=.3)
for s in(1,-1):
    tutam([(s*.80,-.12,.35),(s*.86,-.22,.05),(s*.84,-.24,-.25),(s*.78,-.30,-.50)],.10,q=.25,bosh_=.9);tutam([(s*.82,.02,.35),(s*.90,-.06,.05),(s*.89,-.06,-.25),(s*.86,-.04,-.56)],.12,q=.25,bosh_=.9)
for s in(1,-1):
    for (a,z0,z1,o_,w) in [(1.38,.55,-.40,.02,.12),(1.62,.58,-.58,.12,.16),(1.95,.62,-.66,.20,.18),(2.35,.62,-.78,.26,.19),(2.8,.62,-.80,.30,.19),(2.15,.62,-.50,.30,.15),(2.6,.62,-.60,.34,.15)]:
        if s<0 and a>1.9:continue
        p=[(.05*s,.1,1.10)]
        for z,k in((z0,.13),((z0+z1)/2,.18),(z1+.14,.14)):
            x,y=bosh(max(z,-.35),np.array([s*a]),k+.02);p.append((float(x[0]),float(y[0]),z))
        q=np.array(p[-1]);p.append(tuple(q+np.array([s*o_*.75,.03,-.24])));tutam(p,w,q=.24,n=40)
# siluet tikanlari: boshga yotgan, uchi koʻtarilgan
for s in(1,-1):
    for fi,uz,w,y0,kt in ([(.55,.50,.15,-.34,.42),(.95,.50,.15,-.36,.42),(1.35,.48,.15,-.34,.42),(1.75,.42,.13,-.30,.40)] if s<0 else [])+[(.10,.46,.13,-.12,.34),(.42,.52,.15,-.02,.36),(.80,.50,.16,.02,.36),(1.15,.50,.16,.06,.34),(1.50,.46,.15,.08,.30),(.28,.44,.14,.28,.40),(.98,.50,.15,.28,.38)]:
        uz*=1+.12*s;p=[]
        for t in(0,.35,.7,1.):
            f=fi+t*uz;r=.95+kt*t**2*.66+(.05*min(1,t*4))-.03;p.append((s*r*.97*math.sin(f)+.04,y0-.05*t,.10+r*1.06*math.cos(f)))
        tutam(p,w,q=.24,n=36,mar=(0,.1,.1))
for o in [B]+qul:o.parent=osh
osh.rotation_euler=(math.radians(3),math.radians(-4),math.radians(BUR))
# --- boʻyin, yelka, kiyim (gavda kamroq burilgan)
tan0=len(sc.objects)
T=[]
T.append(sdf(lambda x,y,z:sm(kap(x,y,z,(0,.16,-.5),(0,.22,-1.5),.33,.36),el(x,y,z,(0,.2,-1.72),(.8,.42,.30)),.08),(-1,-.5,-2.1),(1,.8,-.45),.03,'teri'))
def tors(x,y,z):
    g=el(x,y,z,(0,.22,-2.75),(.92,.55,1.25))
    for s in(1,-1):g=sm(g,kap(x,y,z,(s*.28,.24,-1.50),(s*1.02,.26,-1.84),.22,.28),.13);g=sm(g,kap(x,y,z,(s*1.05,.26,-1.90),(s*1.24,.20,-3.7),.30,.28),.07)
    return g
T.append(sdf(lambda x,y,z:SX(tors(x,y,z)+.02,-kap(x,y,z,(0,.12,-1.1),(0,-.06,-1.60),.46,.44),.02),(-1,-.7,-3.4),(1,1,-1.2),.03,'mayka'))
BUR_=[(.98,-2.30,.5,-.87,.34,.045,.040),(.80,-2.22,.75,.66,.24,.04,.034),(.86,-2.46,.80,.60,.28,.045,.036),(1.14,-2.62,.9,-.44,.22,.05,.036),(1.16,-2.95,.95,.30,.24,.05,.036),(.62,-2.75,.35,-.94,.34,.045,.032),(1.0,-1.98,.95,-.3,.18,.04,.022),(1.2,-3.2,.9,-.4,.24,.05,.036)]
def kur(x,y,z):
    o=(.20+.30*np.clip((z+2.9)/1.5,0,1.2))-np.abs(x-.02*np.sin(z*5))    # old ochiqlik
    o=np.minimum(o,-(y-.0));X=np.abs(x);bur=0
    for bx,bz,dx,dz,L,en,am in BUR_:
        u=((X-bx)*dx+(z-bz)*dz);v_=-(X-bx)*dz+(z-bz)*dx+.25*u*u;bur=bur+am*np.exp(-(u/L)**4)*(np.exp(-(v_/en)**2)-.8*np.exp(-((v_-en*1.7)/en)**2))
    bur=0;g=np.maximum(tors(x,y,z)-.095+bur,-(tors(x,y,z)-.018));g=SX(g,o,.02);return SX(g,-kap(x,y,z,(0,.14,-.9),(0,.08,-1.62),.43,.47),.02)
T.append(sdf(kur,(-2.1,-.8,-3.6),(2.1,1.2,-1.0),.026,'kurtka'))
# kapyushon: boʻyin atrofida qalin halqa; ichi toʻq sariq
def kap_(x,y,z,r,siq=0):
    a=np.arctan2(x,-(y-.24));R=np.hypot(x/1.06,y-.24);k=(1-np.cos(a))/2;zc=-1.66+.34*k**.8;rc=.52+.10*k;q=np.sqrt(((R-rc)/1.0)**2+((z-zc)/1.25)**2)-(r+.07*k);return np.maximum(q,(.30-np.abs(a))*.5)
T.append(sdf(lambda x,y,z:kap_(x,y,z,.155),(-1.1,-.7,-2.1),(1.1,1.4,-.95),.024,'kurtka'))
T.append(sdf(lambda x,y,z:kap_(x+0,y,z-.05,.125)+.0+np.maximum(0,(np.hypot(x/1.06,y-.24)-.56)*1.2),(-1,-.6,-2.0),(1,1.3,-.9),.024,'astar'))
# zanjir chizigʻi va iplar
def yol(f,r,g,n=40):
    from numpy import linspace
    c=bpy.data.curves.new('c','CURVE');c.dimensions='3D';c.bevel_depth=r;c.bevel_resolution=3;s=c.splines.new('POLY');P=[f(t) for t in linspace(0,1,n)];s.points.add(n-1)
    for p,q in zip(s.points,P):p.co=(*q,1)
    o=bpy.data.objects.new('c',c);sc.collection.objects.link(o);c.materials.append(M[g]);ID[0]+=1;o.pass_index=G[g]*1000+ID[0];return o
from mathutils.bvhtree import BVHTree
dg=bpy.context.evaluated_depsgraph_get();bv=BVHTree.FromObject(T[2],dg)
def old(x,z,k=.02):
    h=bv.ray_cast(V((x,-3,z)),V((0,1,0)));return (x,(h[0].y if h[0] else -.35)-k,z)
for s in(1,-1):
    T.append(yol(lambda t:(lambda z:old(s*(.245+.30*min(max((z+2.9)/1.5,0),1.2)),z))(-1.95-1.5*t),.022,'zip'))
    T.append(yol(lambda t:(s*(.25+.03*math.sin(t*3)),-.47-.10*math.sin(t*2.6),-1.72-(.62 if s>0 else .74)*t),.021,'mayka'))
    T.append(yol(lambda t:(s*(.25+.03*math.sin(3)),-.52+.0*t,(-2.33 if s>0 else -2.45)-.09*t),.032,'zip',4))
tb=bpy.data.objects.new('tana',None);sc.collection.objects.link(tb)
for o in T:o.parent=tb
tb.rotation_euler=(0,0,math.radians(BUR*.35+14))
# --- yorugʻlik, kamera, qatlamlar
l=bpy.data.lights.new('q','SUN');l.energy=math.pi;l.angle=0;lo=bpy.data.objects.new('q',l);sc.collection.objects.link(lo);lo.rotation_euler=V((-.62,.62,-.62)).to_track_quat('-Z','Y').to_euler()
lo.rotation_euler=V((-.55,.72,-.62)).to_track_quat('-Z','Y').to_euler()
c=bpy.data.cameras.new('k');co=bpy.data.objects.new('k',c);sc.collection.objects.link(co);sc.camera=co;c.lens=85;nz=V((0,0,-.62));co.location=(0,-11.2,-.95);co.rotation_euler=(nz-co.location).to_track_quat('-Z','Y').to_euler()
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[1].default_value=0
sc.render.engine='CYCLES';cy=sc.cycles;cy.samples=1;cy.use_denoising=False;cy.max_bounces=0;cy.pixel_filter_type='BOX';cy.filter_width=.01;cy.use_adaptive_sampling=False
sc.render.resolution_x,sc.render.resolution_y=W,H;sc.render.film_transparent=True;vl=sc.view_layers[0];vl.use_pass_diffuse_direct=vl.use_pass_diffuse_color=vl.use_pass_normal=vl.use_pass_object_index=vl.use_pass_z=True
s=sc.render.image_settings;s.media_type='MULTI_LAYER_IMAGE';s.file_format='OPEN_EXR_MULTILAYER';s.color_depth='32';sc.render.filepath='./q.exr';bpy.ops.render.render(write_still=True)
