import bpy,math,random,sys
from mathutils import Vector,Euler,noise
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene;D=bpy.data;rnd=random.Random(3)
def sm(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def seg(t,a,b): return sm((t-a)/(b-a))
def lin(t,a,b): return max(0,min(1,(t-a)/(b-a)))
def lp(a,b,k): return a+(b-a)*k
def act(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
def mat(n,c,met=0,ro=.4,coat=0,sss=0,em=None,es=0):
    m=D.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Metallic'].default_value=met; b.inputs['Roughness'].default_value=ro; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.08
    if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.05,.02,.012)
    if em: b.inputs['Emission Color'].default_value=(*em,1); b.inputs['Emission Strength'].default_value=es
    return m
def P(m): return m.node_tree.nodes['Principled BSDF']
def bump(m,sc,st,dist=.01,coord='Object'):
    nt=m.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord'); nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=sc; nz.inputs['Detail'].default_value=4; bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=st; bp.inputs['Distance'].default_value=dist
    nt.links.new(tc.outputs[coord],nz.inputs['Vector']); nt.links.new(nz.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],P(m).inputs['Normal']); return nz
def link(me,n,m=None):
    o=D.objects.new(n,me); S.collection.objects.link(o)
    if m: me.materials.append(m)
    return o
def emp(n,par=None,loc=(0,0,0)):
    o=D.objects.new(n,None); S.collection.objects.link(o); o.parent=par; o.location=loc; return o
def fin(o,w=0,seg_=4,sub=0):
    act(o)
    if w: b=o.modifiers.new('b','BEVEL'); b.width=w; b.segments=seg_; b.limit_method='ANGLE'; b.angle_limit=math.radians(40); b.harden_normals=True
    if sub: q=o.modifiers.new('s','SUBSURF'); q.levels=sub; q.render_levels=sub
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38)); return o
def box(s,loc,m,w=.03,par=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.scale=s; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(m); fin(o,w); o.parent=par; return o
def cyl(r,l,loc,m,rot=(0,0,0),v=48,w=.01,par=None,r2=None):
    bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r,radius2=r if r2 is None else r2,depth=l,location=loc,rotation=rot); o=bpy.context.object; o.data.materials.append(m); fin(o,w,3); o.parent=par; return o
def sph(s,loc,m,par=None,n=32):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=n,ring_count=n//2,radius=1,location=loc); o=bpy.context.object; o.scale=s if hasattr(s,'__len__') else (s,)*3; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(m); bpy.ops.object.shade_smooth(); o.parent=par; return o
def tube(pts,r,m,par=None,cyc=False,radii=None):
    cu=D.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; cu.bevel_resolution=6; cu.use_fill_caps=True; s=cu.splines.new('NURBS'); s.points.add(len(pts)-1)
    for i,p in enumerate(pts): s.points[i].co=(*p,1); s.points[i].radius=radii[i] if radii else 1
    s.use_endpoint_u=True; s.order_u=3; s.use_cyclic_u=cyc; o=link(cu,'tube',m); o.parent=par; return o
def meta(balls,m,par,res=.03):
    mb=D.metaballs.new('mb'); mb.resolution=res; mb.render_resolution=res; mb.threshold=.5
    for p,s in balls:
        e=mb.elements.new(type='ELLIPSOID'); e.co=p; s=s if hasattr(s,'__len__') else (s,)*3; e.radius=1; e.size_x,e.size_y,e.size_z=[q*1.45 for q in s]; e.stiffness=2
    o=D.objects.new('mb',mb); S.collection.objects.link(o); act(o); bpy.ops.object.convert(target='MESH'); o=bpy.context.object; o.data.materials.clear(); o.data.materials.append(m); fin(o,0,0,1); bpy.ops.object.shade_smooth(); o.parent=par; return o
from mathutils import Matrix
PI=math.pi
def lathe(pr,m,par=None,n=48,sub=1,lob=0):
    v=[];f=[]
    for r,z in pr:
        for i in range(n): a=i/n*2*PI; q=r*(1+lob*math.cos(5*a)); v.append((q*math.cos(a),q*math.sin(a),z))
    for a in range(len(pr)-1):
        for i in range(n): j=(i+1)%n; f.append((a*n+i,a*n+j,(a+1)*n+j,(a+1)*n+i))
    f+=[tuple(range(n-1,-1,-1)),tuple(range((len(pr)-1)*n,len(pr)*n))]
    me=D.meshes.new('l'); me.from_pydata(v,[],f); o=link(me,'l',m); fin(o,0,0,sub); bpy.ops.object.shade_smooth(); o.parent=par; return o
# ================= yuz va qo'l-oyoq
WHT=mat('eye',(.95,.95,.93),0,.08,1,0,(.8,.9,1),0); PUP=mat('pup',(.008,.008,.01),0,.05,1); MOUTH=mat('mouth',(.16,.01,.02),0,.45); TONG=mat('tong',(.85,.16,.18),0,.35,.3,.1)
CH={}; TOOTH=mat('tooth',(.95,.95,.92),0,.25)
class Ch: pass
def char(n,limb,skin,fy,fz,fs,gap,sh,hip,legh=.34,lr=.036,glove=None):
    c=Ch(); CH[n]=c; c.R=emp(n); c.B=emp(n+'b',c.R); c.sh=sh; c.hip=hip; c.legh=legh; c.face=[]; c.limb=[]; F=emp(n+'f',c.B,(0,fy,fz)); F.scale=(fs,)*3; c.F=F
    lm=mat(n+'l',limb,0,.35,.3); gl=glove or lm; sk=mat(n+'s',skin,0,.35,.3); dk=mat(n+'d',tuple(q*.25 for q in skin),0,.5)
    c.L=[];c.P=[];c.br=[];c.E=[]
    for s in(-1,1):
        e=emp('e',F,(s*gap,0,.05)); c.E.append(e); a=sph((.125,.09,.15),(0,0,0),WHT,e); pu=emp('pu',e); q=sph((.062,.03,.078),(0,-.073,0),PUP,pu); h=sph((.02,.014,.024),(s*.0+.022,-.100,.032),WHT,pu); c.P.append(pu)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=1); li=bpy.context.object; li.scale=(.137,.125,.160); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); act(li); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.bisect(plane_co=(0,0,0),plane_no=(0,0,1),clear_inner=True); bpy.ops.object.mode_set(mode='OBJECT'); so=li.modifiers.new('so','SOLIDIFY'); so.thickness=.008; li.data.materials.append(sk); bpy.ops.object.shade_smooth(); li.parent=e; c.L.append(li)
        br=tube([(-.09,0,-.01),(0,-.02,.015),(.09,0,-.01)],.021,dk,F); br.location=(s*gap,-.085,.24); c.br.append(br); c.face+=[a,q,h,li,br]
    c.mo=emp('mo',F,(0,-.035,-.20)); a=lathe([(.001,-.17),(.05,-.155),(.09,-.12),(.118,-.07),(.135,0),(.001,.001)],MOUTH,c.mo,32,0); a.scale=(1,.50,1); a.location.z=.06; b_=sph((.07,.035,.045),(0,-.040,-.045),TONG,c.mo); th_=box((.17,.03,.032),(0,-.056,.042),TOOTH,.01,c.mo); c.sm=tube([(-.11,0,.045),(-.06,-.03,-.03),(.06,-.03,-.03),(.11,0,.045)],.017,dk,F); c.sm.location=(0,-.045,-.19); c.face+=[a,b_,th_,c.sm]; c.mm=[a,b_,th_]
    c.arm=[];c.leg=[]
    for s in(-1,1):
        a=tube([(0,0,0),(0,0,.1),(0,0,.2)],lr,lm,c.R); h=sph((.075,.065,.08),(0,0,0),gl,c.R); c.arm.append((a,h)); l=tube([(0,0,0),(0,0,.1),(0,0,.2)],lr*1.1,lm,c.R); f=sph((.085,.13,.055),(0,0,0),gl,c.R); c.leg.append((l,f)); c.limb+=[a,h,l,f]
    return c
def sp(o,*ps):
    for p,q in zip(o.data.splines[0].points,ps): p.co=(*q,1)
c=char('pen',(.02,.025,.04),(.03,.035,.055),-.195,.56,.72,.13,(.20,.36),.10,.10,.045,mat('pf',(.95,.45,.03),0,.35,.3)); m=mat('penm',(.025,.03,.05),0,.35,.4); lathe([(.08,0),(.20,.03),(.255,.15),(.25,.30),(.21,.45),(.215,.58),(.19,.70),(.11,.79),(.02,.81)],m,c.B); sph((.19,.10,.25),(0,-.165,.25),mat('penb',(.93,.94,.95),0,.4),c.B); 
bk=cyl(.06,.13,(0,-.27,.47),mat('bk',(.95,.45,.03),0,.3,.4),(PI/2,0,0),24,.01,c.B,.008); c.face+=[bk]
def pose(n,pos,rot=(0,0,0),inert=False,dx=0,dz=0,tilt=0,pitch=0,twist=0,sq=0,h=((0,-.05,-.3),(0,-.05,-.3)),lift=(0,0),fx=None,lid=.12,look=(0,0),brow=0,mo=0,smile=1,t=0,face=True,eye=1):
    c=CH[n]; c.R.location=pos; c.R.rotation_euler=rot; lg=0 if inert else c.legh
    c.B.location=(dx,0,lg+dz); c.B.rotation_euler=(pitch,tilt,twist); k=1+sq*.5; c.B.scale=(k,k,1-sq); M=Matrix.LocRotScale(c.B.location,c.B.rotation_euler,c.B.scale)
    hf=inert or not face
    for o in c.face: o.hide_render=hf
    for o in c.limb: o.hide_render=inert
    if not hf:
        bl=1 if ((t+len(n)*.37+ord(n[0])*.21)%2.3)<.09 and lid<.8 else lid
        for l in c.L: l.rotation_euler=(lp(-1.1,1.35,bl),0,0)
        for e in c.E: e.scale=(eye,1,eye)
        for p in c.P: p.location=(look[0]*.05,0,look[1]*.055); p.rotation_euler=(0,0,0)
        for s,b_ in zip((-1,1),c.br): b_.rotation_euler=(0,-s*brow*.45,0); b_.location.z=.24-.03*max(0,-brow)*0+.05*max(0,mo-.3)+(eye-1)*.18-.03*max(0,brow)*0
        for q in c.mm: q.hide_render=mo<.06
        c.sm.hide_render=mo>=.06; c.mo.scale=(.75+.35*mo,1,max(.05,mo)*1.15); c.sm.scale=(1,1,smile)
    if inert: return
    sx,sz=c.sh
    for s,(a,ha),v in zip((-1,1),c.arm,h):
        p0=M@Vector((s*sx,0,sz)); v=Vector((s*v[0],v[1],v[2])); p2=p0+v; mid=p0+v*.5+Vector((s*.10,.03,-.06 if v.z>0 else .02)); sp(a,p0,mid,p2); ha.location=p2
    fx=c.hip if fx is None else fx
    for s,(l,f_),u in zip((-1,1),c.leg,lift):
        p0=M@Vector((s*c.hip*.8,0,.05)); p2=Vector((s*fx,-.02,.05+u)); mid=(p0+p2)*.5+Vector((s*.05,-.07-.10*u,0)); sp(l,p0,mid,p2); f_.location=p2+Vector((0,-.04,-.01))
def mixv(a,b,k): return tuple(lp(x,y,k) for x,y in zip(a,b))
HATM=mat('hat',(.75,.05,.04),0,.8); bump(HATM,60,.25,.006); HATW=mat('hatw',(.93,.92,.88),0,.85); bump(HATW,40,.4,.01)
lathe([(.255,.66),(.27,.69),(.25,.80),(.18,.92),(.07,.99),(.01,1.0)],HATM,c.B); lathe([(.262,.62),(.295,.64),(.295,.71),(.262,.73)],HATW,c.B); sph((.085,.085,.085),(0,0,1.04),HATW,c.B)
SC=mat('scarf',(.05,.35,.65),0,.85); bump(SC,50,.6,.01); tube([(.235*math.cos(a),.235*math.sin(a)-.01,.385) for a in [k*PI/8 for k in range(16)]],.045,SC,c.B,True); tube([(.13,-.22,.38),(.15,-.27,.28),(.14,-.25,.14)],.045,SC,c.B)
CH['pen'].R.scale=(2,2,2)
# ================= uy
TD=17.0; PI2=2*PI
def wood(n,c1,c2,sc=(1,1,1)):
    m=mat(n,c1,0,.45,.15); nt=m.node_tree; tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=sc; nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.2; nz.inputs['Detail'].default_value=6; cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(*c1,1); cr.color_ramp.elements[1].color=(*c2,1); cr.color_ramp.elements[0].position=.35; cr.color_ramp.elements[1].position=.68; nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],nz.inputs['Vector']); nt.links.new(nz.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],P(m).inputs['Base Color']); return m
PLK=wood('plk',(.20,.085,.035),(.38,.18,.075),(1,1,9)); FL=wood('fl',(.16,.065,.025),(.33,.15,.06),(7,.8,1)); DKW=wood('dkw',(.09,.035,.015),(.18,.08,.03),(1,1,5)); SNW=mat('snw',(.88,.92,.97),0,.65,0,.1); bump(SNW,3,.35,.06)
X,YB,YF,ZH=2.3,2.6,-4.2,5.6
box((2*X+.5,YB-YF+.5,.2),(0,(YB+YF)/2,-.1),DKW,.02)
for k in range(12): box((.375,YB-YF,.04),(-X+.19+k*.385,(YB+YF)/2,.015),FL,.012)
def wall(x0,x1,z0,z1,y):   # gorizontal taxtalar
    n=max(1,round((z1-z0)/.36)); h=(z1-z0)/n
    for k in range(n): box((x1-x0,.2,h*.985),((x0+x1)/2,y,z0+h*(k+.5)),PLK,.025)
WX,WZ0,WZ1=1.6,2.75,5.2
wall(-X-.1,X+.1,0,WZ0,YB+.1); wall(-X-.1,X+.1,WZ1,ZH,YB+.1); wall(-X-.1,-WX,WZ0,WZ1,YB+.1); wall(WX,X+.1,WZ0,WZ1,YB+.1)
OX,OZ0,OZ1=1.5,.55,4.1
wall(-X-.1,X+.1,0,OZ0,YF-.1); wall(-X-.1,X+.1,OZ1,ZH,YF-.1); wall(-X-.1,-OX,OZ0,OZ1,YF-.1); wall(OX,X+.1,OZ0,OZ1,YF-.1)
for s in(-1,1):
    for k in range(15): box((.2,YB-YF+.4,.355),(s*(X+.1),(YB+YF)/2,.18+k*.36),PLK,.025)
WH=mat('wh',(.90,.88,.82),0,.35,.3); 
for z in(WZ0,WZ1): box((2*WX+.3,.30,.14),(0,YB+.06,z),WH,.03)
for s in(-1,1): box((.14,.30,WZ1-WZ0),(s*WX,YB+.06,(WZ0+WZ1)/2),WH,.03)
box((.05,.05,WZ1-WZ0),(0,YB+.12,(WZ0+WZ1)/2),WH,.01); box((2*WX,.05,.05),(0,YB+.12,(WZ0+WZ1)/2),WH,.01)
for z in(OZ0,OZ1): box((2*OX+.3,.36,.14),(0,YF-.1,z),WH,.03)
for s in(-1,1): box((.14,.36,OZ1-OZ0),(s*OX,YF-.1,(OZ0+OZ1)/2),WH,.03)
# ship va tom
box((2*X+.4,YB-YF+.4,.15),(0,(YB+YF)/2,ZH+.07),DKW,.02); [box((.16,YB-YF,.2),(x,(YB+YF)/2,ZH-.1),DKW,.02) for x in(-1.3,0,1.3)]
RF=D.meshes.new('rf'); yy0,yy1=YF-.45,YB+.45; RF.from_pydata([(-X-.5,yy0,ZH+.07),(X+.5,yy0,ZH+.07),(0,yy0,ZH+1.35),(-X-.5,yy1,ZH+.07),(X+.5,yy1,ZH+.07),(0,yy1,ZH+1.35)],[],[(0,1,2),(4,3,5),(0,2,5,3),(1,4,5,2),(0,3,4,1)]); o=link(RF,'rf',SNW); fin(o,.16,5); box((.6,.6,1.1),(-1.35,.6,ZH+.95),mat('chim',(.35,.13,.09),0,.7),.03); box((.72,.72,.16),(-1.35,.6,ZH+1.55),SNW,.06)
# ---- parda (rulon)
BLM=mat('bl',(.72,.10,.08),0,.8); BL=D.objects.new('bl',None); S.collection.objects.link(BL); BL.location=(0,YB-.08,WZ1-.02); bb=box((2*WX+.12,.03,WZ1-WZ0),(0,0,-(WZ1-WZ0)/2),BLM,.005,BL)
for k in range(5):
    for j in range(7): q=sph((.07,.012,.07),(-1.32+j*.44+(k%2)*.1,-.016,-.3-k*.44),HATW,BL,12)
BR=box((2*WX+.16,.08,.07),(0,0,0),WH,.02); cyl(.09,2*WX+.2,(0,YB-.08,WZ1+.06),WH,(0,PI/2,0),32,.02)
# ---- jihozlar
BRK=mat('brk',(.38,.15,.10),0,.75); bump(BRK,9,.5,.03); STN=mat('stn',(.42,.40,.38),0,.7); BK=mat('bk2',(.012,.01,.01),0,.9)
FX=-1.72
for s in(-1,1): box((.24,.75,1.15),(FX+s*.44,YB-.38,.6),BRK,.03)
box((1.12,.75,.42),(FX,YB-.38,1.36),BRK,.03); box((1.30,.90,.12),(FX,YB-.42,1.62),DKW,.03); box((.66,.1,1.15),(FX,YB-.08,.6),BK,0); box((1.15,.95,.08),(FX,YB-.48,.06),STN,.02)
FM=[mat('fm%d'%k,(.1,.02,0),0,.5,0,0,q,e) for k,(q,e) in enumerate((((1,.22,.02),7),((1,.50,.06),11)))]
FLM=[]
for k in range(5): o=lathe([(.01,0),(.085,.05),(.10,.14),(.07,.26),(.03,.38),(.003,.46)],FM[k%2],None,20,1); o.location=(FX-.2+k*.1,YB-.40-.05*(k%2),.14); FLM.append((o,k))
for k in range(3): cyl(.06,.55,(FX,YB-.42+k*.07-.07,.13+.05*(k%2)),DKW,(0,PI/2,.15*(k-1)),16,.01)
HOP=[]   # silkinishda sakraydiganlar
def hop(o,k=1): HOP.append((o,o.location.copy(),o.rotation_euler.copy(),k,len(HOP)*1.7)); return o
COL=((.70,.10,.08),(.08,.30,.55),(.85,.55,.08),(.10,.42,.20),(.45,.12,.45),(.85,.80,.70)); BM_=[mat('bo%d'%k,q,0,.5) for k,q in enumerate(COL)]
SX=1.78
for s in(-1,1): box((.07,.5,2.25),(SX+s*.47,YB-.28,1.12),DKW,.015)
for z in(.1,.78,1.46,2.22): box((1.0,.5,.06),(SX,YB-.28,z),DKW,.015)
for r_,z in enumerate((.13,.81,1.49)):
    x=SX-.40; k=0
    while x<SX+.36: w_=.06+.05*rnd.random(); h=.36+.16*rnd.random(); hop(box((w_,.32,h),(x+w_/2,YB-.30,z+h/2),BM_[(k*5+r_*2)%6],.008),.5); x+=w_+.008; k+=1
mg=mat('mug',(.10,.45,.50),0,.2,.7); hop(lathe([(.10,0),(.13,.02),(.13,.24),(.115,.25),(.11,.05),(.01,.04)],mg)).location; HOP[-1][0].location=(SX-.15,YB-.3,2.25); HOP[-1]=(HOP[-1][0],HOP[-1][0].location.copy(),HOP[-1][0].rotation_euler.copy(),1,3.)
pt=lathe([(.11,0),(.15,.20),(.17,.21),(.17,.25),(.01,.23)],mat('pot',(.65,.25,.12),0,.6)); pt.location=(SX+.25,YB-.3,2.25); hop(pt); [tube([(0,0,.2),(.05*math.cos(a),.05*math.sin(a),.4),(.16*math.cos(a),.16*math.sin(a),.46+.05*(k%2))],.035,mat('lf',(.08,.40,.07),0,.45),pt,False,[.6,1.2,.2]) for k,a in enumerate([j*1.05 for j in range(6)])]
ck=emp('ck',None,(FX,YB-.40,1.69)); box((.34,.14,.40),(0,0,.20),DKW,.04,ck); cyl(.13,.03,(0,-.08,.22),WH,(PI/2,0,0),40,.008,ck); box((.014,.012,.09),(0,-.1,.255),BK,0,ck); box((.06,.012,.014),(.025,-.1,.22),BK,0,ck); hop(ck)
for k,x in enumerate((-.42,.42)):
    cn=emp('cn',None,(FX+x,YB-.4,1.69)); cyl(.055,.26+.06*k,(0,0,.13+.03*k),WH,(0,0,0),24,.01,cn); fl=sph((.022,.022,.055),(0,0,.33+.06*k),FM[1],cn,16); hop(cn)
# choyshab gilam, stol
RG=mat('rg',(.60,.06,.06),0,.95); bump(RG,40,.35,.01); cyl(1.55,.04,(0,.35,.045),RG,v=80,w=.02); cyl(1.35,.045,(0,.35,.05),HATW,v=80,w=.01); cyl(1.22,.05,(0,.35,.053),RG,v=80,w=.01)
GC0=Vector((0,.10,1.00)); cyl(.66,.07,(0,.10,.40),DKW,v=72,w=.025); [cyl(.045,.37,(.42*math.cos(a),.10+.42*math.sin(a),.2),DKW,v=20,w=.01) for a in(.8,2.35,3.95,5.5)]
mg2=lathe([(.085,0),(.105,.02),(.105,.20),(.092,.21),(.088,.16),(.01,.15)],mg); mg2.location=(.50,-.16,.436); hop(mg2)
# chiroqchalar
GL=[mat('gl%d'%k,(.3,.1,.02),0,.3,0,0,q,6) for k,q in enumerate(((1,.35,.08),(1,.12,.08),(.2,.9,.3),(.15,.45,1)))]
STRG=[]
for k in range(15): u=k/14; x=-2.2+4.4*u; z=5.42-.20*abs(math.sin(u*3*PI)); STRG.append(sph((.045,.045,.06),(x,YB-.14,z),GL[k%4],None,16))
tube([(-2.2+4.4*k/42,YB-.13,5.48-.20*abs(math.sin(k/42*3*PI))) for k in range(43)],.008,BK)
# ramka
fr=emp('fr',None,(-.0,0,0))
# ---- shar
RS=6.8; RG_=.48; SS=RG_/RS; HC=Vector((0,-.80,1.65))
GB=emp('gb',None,GC0)
glm=D.materials.new('glass'); glm.use_nodes=True; nt=glm.node_tree; nt.nodes.clear(); ou=nt.nodes.new('ShaderNodeOutputMaterial'); mx=nt.nodes.new('ShaderNodeMixShader'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); gs=nt.nodes.new('ShaderNodeBsdfGlossy'); gs.inputs['Roughness'].default_value=.02; lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.22; ml=nt.nodes.new('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value=.55; nt.links.new(lw.outputs['Fresnel'],ml.inputs[0]); nt.links.new(ml.outputs[0],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(gs.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],ou.inputs[0])
gl_=sph(RG_,(0,0,0),glm,GB,96)
GOLD=mat('gold',(.85,.55,.18),1,.25); lathe([(.36,-.565),(.42,-.56),(.43,-.50),(.37,-.44),(.40,-.36),(.44,-.30),(.43,-.24),(.01,-.24)],DKW,GB,64); tube([(.455*math.cos(a),.455*math.sin(a),-.25) for a in [k*PI/12 for k in range(24)]],.02,GOLD,GB,True)
# ---- shar ichidagi yer (xona o'lchovida)
LR=math.sqrt(RS**2-HC.z**2)*.985
v=[(0,0,0)];f=[]; NR,NA=14,72
for r_ in range(1,NR+1):
    for a in range(NA): q=LR*r_/NR; th=a/NA*PI2; x=q*math.cos(th); y=q*math.sin(th); hh=.30*noise.noise(Vector((x*.45,y*.45,2)))*sm((q-3.6)/1.2); v.append((x,y+HC.y,-.06+hh*(q<LR*.97)))
f+=[(0,1+a,1+(a+1)%NA) for a in range(NA)]
for r_ in range(NR-1):
    for a in range(NA): b_=(a+1)%NA; f.append((1+r_*NA+a,1+(r_+1)*NA+a,1+(r_+1)*NA+b_,1+r_*NA+b_))
me=D.meshes.new('land'); me.from_pydata(v,[],f); o=link(me,'land',SNW); fin(o)
PIN=mat('pin',(.03,.20,.09),0,.7)
def tree(x,y,h):
    cyl(.10*h,.5*h,(x,y,.2*h),DKW,v=14)
    for k in range(3): z=(.55+k*.48)*h; r_=(.62-.16*k)*h; cyl(r_,.72*h,(x,y,z+.1*h),PIN,v=22,w=.02,r2=.05*h); cyl(r_*.80,.50*h,(x,y,z+.26*h),SNW,v=22,w=.03,r2=.03*h)
for x,y,h in((-3.7,-3.1,1.25),(3.6,-3.6,1.0),(-3.9,.6,1.3),(3.9,-.2,1.35),(-2.6,-5.0,.8),(1.6,3.9,1.0),(-1.9,3.7,1.1)): tree(x,y,h)
sn=emp('sn',None,(2.55,-5.05,0)); [sph((r_,r_,r_*.93),(0,0,z),SNW,sn) for r_,z in((.42,.33),(.30,.90),(.21,1.30))]; cyl(.03,.25,(0,-.28,1.30),mat('crt',(.95,.35,.03),0,.5),(PI/2,0,0),12,0,sn,.004); [sph(.03,(s*.08,-.19,1.37),BK,sn,10) for s in(-1,1)]; [sph(.03,(0,-.30,z),BK,sn,10) for z in(.8,.95)]
FK=[]; fme=None
while len(FK)<150:
    a=rnd.random()*PI2; q=2.6+3.8*rnd.random(); x=q*math.cos(a); y=q*math.sin(a)+HC.y
    if abs(x)<X+.45 and YF-.3<y<YB+.45: continue
    if fme is None: bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=.045); o=bpy.context.object; o.data.materials.append(mat('flk',(.95,.97,1),0,.6,0,0,(.9,.95,1),.25)); bpy.ops.object.shade_smooth(); fme=o.data
    else: o=link(fme,'fk')
    top=HC.z+math.sqrt(max(.1,(RS*.96)**2-q*q)); FK.append((o,x,y,top,rnd.random(),rnd.choice((2,3,3,4)),rnd.random()*6))
# ================= kolleksiya va rekursiya
RC=D.collections.new('ROOM'); S.collection.children.link(RC)
for o in list(S.collection.objects): RC.objects.link(o); S.collection.objects.unlink(o)
INS=[]
for lv in(-2,-1,1,2,3): e=D.objects.new('in%d'%lv,None); e.instance_type='COLLECTION'; e.instance_collection=RC; S.collection.objects.link(e); INS.append((e,lv))
LT=[]
def light(loc,e,col,size,tgt,pt=False):
    for lv in(-2,-1,0,1,2):
        l=D.lights.new('l','POINT' if pt else 'AREA'); l.color=col; o=D.objects.new('l',l); S.collection.objects.link(o); o.visible_camera=False; rot=Euler((0,0,0)) if pt else (Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); o.rotation_euler=rot; LT.append((o,lv,Vector(loc),e,size,pt))
light((-1.3,-3.3,4.7),150,(1,.84,.66),1.5,(0,.6,1.0)); light((2.0,-2.8,2.6),38,(.70,.80,1),1.3,(0,.6,1.2)); light((FX,YB-.95,.55),22,(1,.42,.10),.18,None,True); light((0,2.0,5.2),16,(1,.72,.45),1.6,(0,1.0,1.5)); light((0,-7.2,6.8),120,(.70,.82,1),2.5,(0,-4,1.5))
w=D.worlds.new('w'); S.world=w; w.use_nodes=True; WB=w.node_tree.nodes['Background']; WB.inputs[0].default_value=(.35,.22,.14,1); WB.inputs[1].default_value=.22
cam=D.cameras.new('c'); cam.sensor_fit='VERTICAL'; cam.sensor_height=36; CO=D.objects.new('c',cam); S.collection.objects.link(CO); S.camera=CO; cam.dof.use_dof=True
C0=Vector((.28,-3.95,1.80)); AIM=Vector((0,1.5,2.20)); LENS=25
ROOT=Vector((0,1.72,0)); BD=.10
def G0(gc): return Matrix.Translation(gc)@Matrix.Scale(SS,4)@Matrix.Translation(-HC)
def hv(s,T): d=(Vector(T)-ROOT)/2-Vector((s*.20,0,.46+BD)); return (s*d.x,d.y,d.z)
def win(t,a,b,e=.15): return seg(t,a,a+e)*(1-seg(t,b-e,b))
def setf(t):
    t=max(0,t)
    shk=win(t,1.95,3.25,.25); thud=sum(math.exp(-(t-a)*7)*(t>=a) for a in(4.62,5.06)); lift=win(t,1.35,3.95,.45)
    gp=GC0+Vector((.20*math.sin((t-1.95)*21)*shk,.03*math.sin((t-1.95)*13)*shk,.30*lift+.07*math.sin((t-1.95)*29)*shk)); tl=.16*math.sin((t-1.95)*21+.6)*shk
    GB.location=gp; GB.rotation_euler=(0,tl,0)
    Gm=Matrix.Translation(gp)@Matrix.Rotation(tl,4,'Y')@Matrix.Scale(SS,4)@Matrix.Translation(-HC); Gi=Gm.inverted()
    MT={-2:Gi@Gi,-1:Gi,0:Matrix(),1:Gm,2:Gm@Gm,3:Gm@Gm@Gm}
    for e,lv in INS: e.matrix_world=MT[lv]
    fk=.88+.12*math.sin(PI2*t*41/TD)*math.sin(PI2*t*23/TD)
    for o,lv,loc,e,sz,pt in LT:
        M=MT[lv]; sc=SS**lv; o.matrix_world=Matrix.LocRotScale(M@loc,(M.to_3x3().normalized().to_quaternion()@o.rotation_euler.to_quaternion()) if False else o.rotation_euler.to_quaternion(),None); o.data.energy=e*sc*sc*(fk if pt else 1)
        if pt: o.data.shadow_soft_size=sz*sc
        else: o.data.size=sz*sc
    for o,k in FLM: n_=(13,17,19,23,29)[k]; o.scale=(1,1,.75+.25*math.sin(PI2*t*n_/TD+k)+(.12 if k%2 else 0)); o.rotation_euler=(0,.14*math.sin(PI2*t*(n_-4)/TD+k*2),0)
    q=shk+.55*thud
    for o,l,r_,k,ph in HOP: o.location=l+Vector((.03*math.sin(t*47+ph)*q*k,0,.16*k*abs(math.sin(t*(15 if shk>.01 else 26)+ph))*q)); o.rotation_euler=(r_[0],r_[1]+.20*math.sin(t*31+ph)*q*k,r_[2])
    # parda: silkinganda otilib ochiladi, oxirida tortib yopiladi
    op=seg(t,2.55,2.72)*(1-seg(t,12.55,12.85)); bz=max(.04,1-op*.96+.05*math.sin((t-2.72)*30)*math.exp(-max(0,t-2.72)*6)*(t>2.72)*(t<4)); BL.scale=(1,1,bz); BR.location=(0,YB-.08,WZ1-.02-(WZ1-WZ0)*bz)
    # qor
    st=max(0,t-1.95); sw_=(shk+(1-shk)*math.exp(-max(0,t-3.0)*.45)*(t>3.0)*(t<TD))*(1-seg(t,10,13.5))
    for o,x,y,top,ph,n_,w_ in FK:
        u=(ph+t*n_/TD)%1; z=top+(.0-top)*u; z=max(.05,z); an=sw_*(1.1*math.sin(t*1.3+w_)+.5); dx=.18*math.sin(PI2*t*5/TD+w_)
        px,py=x+dx,y-HC.y; cx,cy=px*math.cos(an)-py*math.sin(an),px*math.sin(an)+py*math.cos(an); z=z+sw_*1.2*math.sin(t*3+w_*2); z=min(max(.05,z),top)
        inh=abs(cx)<X+.42 and YF-.55<cy+HC.y<YB+.5 and z<ZH+1.6; o.hide_render=inh; o.location=(cx,cy+HC.y,z)
    # ---- pingvin
    tb=t*(2.3*7/TD); br_=.012*math.sin(PI2*t*8/TD)
    grip=seg(t,1.15,1.40)*(1-seg(t,3.95,4.15)); rest=[(.10,-.20,-.17),(.10,-.20,-.17)]
    gh=[hv(s,(gp.x+s*.44,gp.y+.12,gp.z-.12)) for s in(-1,1)]; h=[mixv(rest[i],gh[i],grip) for i in(0,1)]
    kw=dict(dz=br_+BD,lid=.14,look=(.0,-.75),brow=-.3,smile=.9,pitch=.10,tilt=.06*math.sin(PI2*t*3/TD)); rz=0; eye=1
    a=win(t,1.95,3.3); kw['tilt']+=.10*math.sin(t*21)*a; kw['dz']+=.05*abs(math.sin(t*20))*a; 
    if 1.35<t<2.1: kw.update(mo=.35*win(t,1.4,2.3),brow=-.8)
    if 2.1<=t<3.35: kw.update(mo=.8,brow=-1.2,look=(.6*math.sin(t*17),.3)); eye=1.15
    if 3.35<=t<4.3: kw.update(look=(-.9 if t<3.65 else .9 if t<3.98 else 0,.35 if t<3.98 else -.6),brow=-.8,mo=0,smile=-.4,pitch=0); eye=1.08
    tp=0
    if 4.25<t<5.5:
        tp=win(t,4.3,5.4); hit=max(0,1-abs(t-4.62)/.13)+max(0,1-abs(t-5.06)/.13); T=(.34-.10*hit,.10-.10+.18*(1-hit)+.02,1.18-.10*hit+.16*(1-hit)); h[1]=mixv(h[1],hv(1,T),tp); kw.update(brow=.5,look=(.3,-.8),lid=.3)
    kw['dz']+=.06*thud
    if 4.66<t<5.55: kw.update(look=(0,.8) if (t<4.9 or t>5.1) else (.3,-.8),brow=-.9,mo=.25 if t<4.9 or t>5.1 else 0); eye=1+.12*(t<4.9 or t>5.1)
    lean=win(t,5.55,8.55,.5); kw['pitch']+=.16*lean
    if 5.7<t<8.6: kw.update(look=(0,-.8),brow=-1.0,mo=.45*win(t,6.1,8.3,.3)); eye=1+.28*seg(t,6.1,6.25)*(1-seg(t,8.2,8.5))
    wv=win(t,6.75,8.25,.25); h[1]=mixv(h[1],(.22+.13*math.sin((t-6.8)*14),-.08,.20),wv)
    # orqaga qarash: 2 marta
    turn=win(t,8.95,10.0,.26)+win(t,10.45,11.15,.16)+win(t,12.15,13.15,.28)
    if 8.5<=t<8.95: kw.update(look=(.95,.2),brow=-.9,mo=0,smile=-.3); eye=1.1
    if 9.9<=t<10.45: kw.update(look=(-.9 if t<10.2 else .9,.1),brow=.6,lid=.38,mo=0,smile=-.3)
    if 11.1<=t<12.2: kk=win(t,11.3,12.1,.18); h=[mixv(h[i],(.34,-.14,.10),kk) for i in(0,1)]; kw.update(look=(0,.0),brow=-1.0,mo=0,smile=-.6,dz=BD+.05*kk,tilt=.16*kk,pitch=0)
    if 12.3<t<12.95: kk=win(t,12.3,12.95,.14); h[0]=mixv(h[0],(.08,-.10,.46-.34*seg(t,12.55,12.85)),kk); h[1]=mixv(h[1],(.08,-.10,.46-.34*seg(t,12.55,12.85)),kk)
    if 13.05<t<13.75: cl=.05*math.sin((t-13.1)*26); kk=win(t,13.05,13.75,.15); h=[mixv(h[i],(-.12+abs(cl),-.24,.03+(cl if i else -cl)),kk) for i in(0,1)]; kw.update(look=(0,-.2),brow=.2,smile=1.2)
    rz=PI*turn*(1 if t<10.2 or t>12 else -1)
    pose('pen',ROOT,(0,0,rz),h=h,t=tb,eye=eye,**kw)
    # ---- kamera: qo'zg'almas nuqtaga qarab cheksiz yaqinlashish
    F=(GC0-SS*HC)/(1-SS); k=.03*t/TD+.97*seg(t,13.9,TD) ; k+=.50*win(t,5.7,8.5,.75)
    if t>=13.9: u=(t-13.9)/(TD-13.9); k=.03*t/TD+.97*(u*u*u*(u*(6*u-15)+10))
    z_=SS**k; a=F+(C0-F)*z_; d0=(AIM-C0).normalized(); wf=win(t,5.7,8.5,.75); d1=(F+Vector((0,0,.05))-a).normalized(); d=d0.lerp(d1,wf).normalized()
    if k>.30: a=Gi@a; z_/=SS; F=Gi@F
    sk=(.055*shk+.06*thud)*z_; CO.location=a+Vector((math.sin(t*71),.3*math.sin(t*50),math.cos(t*63)))*sk; CO.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); cam.lens=LENS; cam.clip_start=.02*z_; cam.clip_end=900
    cam.dof.focus_distance=max(.02,(Vector((0,.9,1.4))-C0).length*z_ if wf<.01 else lp((Vector((0,.9,1.4))-C0).length*z_,(F-a).length-.1*z_,wf)); cam.dof.aperture_fstop=4.5/z_
S.render.engine='CYCLES'; C=S.cycles; C.samples=24; C.use_denoising=True; C.denoiser='OPENIMAGEDENOISE'; C.use_adaptive_sampling=True; C.adaptive_threshold=.05; C.max_bounces=6; C.diffuse_bounces=3; C.glossy_bounces=3; C.transparent_max_bounces=16; C.sample_clamp_indirect=3; C.caustics_reflective=False; C.caustics_refractive=False
S.render.resolution_x=1080; S.render.resolution_y=1920; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.3; S.render.use_persistent_data=False
S.render.fps=24; S.frame_start=1; S.frame_end=int(TD*24)
def _q(sc,*a): setf((sc.frame_current-1)/24)
bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(_q); setf(0)
