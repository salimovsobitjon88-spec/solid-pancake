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
def boo(o,c):
    act(o); q=o.modifiers.new('b','BOOLEAN'); q.operation='DIFFERENCE'; q.object=c; q.solver='EXACT'; bpy.ops.object.modifier_apply(modifier='b'); D.objects.remove(c)
# ================= muzlatkich va oshxona
EXT=[]
INW=mat('inw',(.80,.86,.90),0,.28,.3); MINT=mat('mint',(.95,.60,.12),0,.25,.8); CHR=mat('chr',(.9,.91,.93),1,.12); RUB=mat('rub',(.25,.27,.3),0,.6)
ZB,ZT=-1.75,4.75
box((3.8,.1,6.5),(0,1.6,1.5),INW,0); [box((.1,3.2,6.5),(s*1.95,0,1.5),INW,0) for s in(-1,1)]; box((3.9,3.2,.1),(0,0,ZT),INW,0); box((3.9,3.2,.1),(0,0,ZB),INW,0)
for s in(-1,1):
    EXT.append(box((.34,3.5,7.2),(s*2.17,.12,1.5),MINT,.1))
    for z in(.9,2.0,3.3): box((.05,2.5,.05),(s*1.89,.1,z),INW,.02)
EXT+= [box((.2,.12,6.7),(s*1.98,-1.58,1.5),INW,.03) for s in(-1,1)]+[box((4.1,.12,.2),(0,-1.566,z),INW,.03) for z in(ZT,ZB)]
EXT+= [box((4.66,3.47,.34),(0,.12,ZT+.22),MINT,.1),box((4.66,3.47,.34),(0,.12,ZB-.22),MINT,.1)]
DOOR=emp('door',None,(2.17,-1.68,0)); dp=box((4.5,.34,7.2),(-2.17,-.17,1.5),MINT,.12,DOOR); di=box((3.7,.12,6.2),(-2.17,.06,1.5),INW,.06,DOOR); EXT+=[dp,di]
for z in(-.6,1.2,2.9): EXT.append(box((3.4,.5,.1),(-2.17,.28,z),INW,.03,DOOR)); EXT.append(box((3.4,.04,.4),(-2.17,.52,z+.25),INW,.02,DOOR))
EXT.append(tube([(-4.1,-.36,.4),(-4.1,-.62,.6),(-4.1,-.62,2.2),(-4.1,-.36,2.4)],.07,CHR,DOOR))
WALL=mat('wall',(.10,.30,.36),0,.6); FLR=mat('flr',(.30,.14,.06),0,.35,.3); EXT+= [box((40,.3,24),(0,2.6,6),WALL,0),box((40,30,.3),(0,-6,-2.3),FLR,0)]
# raqs maydoni: muz katakchalari
ICE=D.materials.new('ice'); ICE.use_nodes=True; nt=ICE.node_tree; b=P(ICE); b.inputs['Roughness'].default_value=.16; b.inputs['Coat Weight'].default_value=.5; oi=nt.nodes.new('ShaderNodeObjectInfo'); mxx=nt.nodes.new('ShaderNodeMix'); mxx.data_type='RGBA'; mxx.inputs[0].default_value=.8; mxx.inputs[6].default_value=(.62,.78,.88,1); nt.links.new(oi.outputs['Color'],mxx.inputs[7]); nt.links.new(mxx.outputs[2],b.inputs['Base Color']); nt.links.new(oi.outputs['Color'],b.inputs['Emission Color']); nt.links.new(oi.outputs['Alpha'],b.inputs['Emission Strength'])
TL=[]
box((3.8,3.0,.10),(0,.05,-.16),CHR,.02)
for i in range(7):
    for j in range(5): o=box((.49,.53,.14),((i-3)*.53,(j-2)*.57+.05,-.07),ICE,.05); TL.append((o,i,j))
GLS=mat('gls',(.7,.85,.9),0,.05,1); SHZ=2.45; box((3.8,1.25,.07),(0,.93,SHZ-.035),GLS,.02); box((3.8,.06,.14),(0,.30,SHZ-.04),CHR,.02)
DRW=mat('drw',(.55,.75,.80),0,.12,1); box((3.6,.08,1.15),(0,-1.25,-.95),DRW,.05); box((1.2,.1,.12),(0,-1.33,-.55),CHR,.03)
def jar(x,y,z,r,h,c,cap):
    lathe([(r*.9,0),(r,.03),(r,h*.72),(r*.75,h*.82),(r*.75,h*.9)],mat('j',c,0,.1,1)).location=(x,y,z); cyl(r*.84,h*.16,(x,y,z+h*.93),mat('jc',cap,.3,.3),v=40,w=.015); cyl(r*1.012,h*.34,(x,y,z+h*.38),mat('jl',(.93,.90,.82),0,.6),v=48,w=0)
jar(-1.55,1.15,0,.25,.95,(.55,.03,.05),(.9,.9,.9)); jar(1.55,1.2,0,.24,1.5,(.05,.30,.10),(.9,.7,.1)); jar(.35,1.3,0,.26,.8,(.75,.35,.03),(.1,.25,.6))
jar(-1.6,1.15,SHZ,.22,1.25,(.60,.28,.02),(.1,.1,.1)); jar(-1.1,1.3,SHZ,.2,.8,(.1,.35,.55),(.9,.9,.9)); jar(1.62,1.25,SHZ,.2,1.0,(.45,.05,.25),(.9,.9,.9))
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
# --- tuxum
c=char('egg',(.55,.32,.20),(.93,.80,.66),-.335,.50,1.0,.15,(.33,.42),.14); m=mat('eggm',(.94,.82,.68),0,.38,.1,.08); nz=bump(m,30,.10,.004)
lathe([(.05,0),(.17,.015),(.28,.10),(.345,.25),(.36,.40),(.335,.56),(.27,.72),(.18,.84),(.08,.905),(.02,.915)],m,c.B)
for k in range(26): a=rnd.random()*2*PI; z=.1+.65*rnd.random(); r_=.352-.9*max(0,z-.45)**2-.5*max(0,.3-z)**2; sph(.008+.008*rnd.random(),(r_*math.cos(a),r_*math.sin(a),z),mat('sp',(.50,.28,.14),0,.6),c.B,10) if math.sin(a)>-.55 else 0
# --- sabzi
c=char('car',(.85,.25,.02),(.93,.33,.03),-.265,.93,.95,.14,(.25,.68),.10,.36); m=mat('carm',(.92,.27,.02),0,.4,.15,.08); bump(m,12,.15,.01)
pr=[(.03,0),(.10,.02)]; 
for k in range(13): z=.06+k*.095; r_=.115+.19*(k/12)**.75; pr+=[(r_,z),(r_*1.0,z+.05),(r_*.965,z+.07)]
pr+=[(.27,1.30),(.16,1.36),(.03,1.35)]; lathe(pr,m,c.B)
LF=mat('leaf',(.07,.42,.05),0,.4,.3,.1)
for k in range(9): a=k*2.4; q=.07+.05*(k%3); tube([(0,0,1.30),(q*math.cos(a)*.7,q*math.sin(a)*.7,1.52),(q*2.4*math.cos(a),q*2.4*math.sin(a),1.70+.08*(k%3))],.05,LF,c.B,False,[.6,1.1,.25])
# --- brokkoli (bosh qahramon)
c=char('bro',(.30,.58,.14),(.50,.75,.28),-.25,.47,1.0,.135,(.235,.40),.12,.36); m=mat('brom',(.46,.72,.25),0,.42,.2,.08); lathe([(.10,0),(.22,.02),(.25,.10),(.245,.30),(.25,.50),(.28,.66),(.34,.80),(.30,.90),(.05,.92)],m,c.B)
FLT=mat('flt',(.05,.30,.045),0,.65,.05,.05); nz=bump(FLT,46,1.0,.03)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5,radius=1); base=bpy.context.object
for v in base.data.vertices: d=noise.voronoi(v.co*4.2)[0][0]; v.co*=1.10-.42*d
bpy.ops.object.shade_smooth(); base.data.materials.append(FLT); fm=base.data; D.objects.remove(base)
for (x,y,z,r_) in [(0,0,1.16,.27),(-.27,-.06,1.02,.22),(.27,-.06,1.02,.22),(0,-.24,1.03,.21),(0,.24,1.02,.23),(-.20,.19,1.10,.2),(.20,.19,1.10,.2),(-.17,-.17,1.16,.19),(.17,-.17,1.16,.19),(-.36,.10,.90,.16),(.36,.10,.90,.16),(-.22,-.22,.90,.14),(.22,-.22,.90,.14)]:
    o=link(fm,'fl'); o.scale=(r_,)*3; o.location=(x,y,z); o.rotation_euler=(x*9,y*7,z*5); o.parent=c.B
HPM=mat('hp',(.85,.05,.25),0,.2,1); HPB=mat('hpb',(.03,.03,.04),0,.5); HP=[tube([(.50*math.cos(a),0,1.0+.50*math.sin(a)) for a in [PI*k/10 for k in range(11)]],.04,HPM,c.B)]+[cyl(.16,.13,(s*.50,0,.99),HPM,(0,PI/2,0),48,.04,c.B) for s in(-1,1)]+[cyl(.13,.08,(s*.42,0,.99),HPB,(0,PI/2,0),48,.03,c.B) for s in(-1,1)]
# --- sut
c=char('mil',(.12,.35,.80),(.90,.92,.94),-.275,.66,1.05,.15,(.33,.58),.16,.34); m=mat('milm',(.90,.92,.94),0,.35,.3); mb_=mat('milb',(.06,.28,.75),0,.3,.4)
box((.66,.54,.98),(0,0,.49),m,.035,c.B); box((.672,.552,.30),(0,0,.17),mb_,.03,c.B)
me=D.meshes.new('g'); me.from_pydata([(-.33,-.27,.96),(.33,-.27,.96),(.33,.27,.96),(-.33,.27,.96),(-.33,0,1.24),(.33,0,1.24)],[],[(0,1,5,4),(2,3,4,5),(0,4,3),(1,2,5),(3,2,1,0)]); o=link(me,'g',mb_); fin(o,.02); o.parent=c.B; box((.66,.05,.16),(0,0,1.28),m,.015,c.B); cyl(.095,.10,(0,-.16,1.14),mat('mcap',(.85,.06,.05),0,.3,.4),(.8,0,0),40,.015,c.B)
# --- pishloq
c=char('che',(.80,.45,.03),(.98,.72,.12),-.235,.33,.95,.16,(.44,.28),.18,.30); m=mat('chem',(.97,.66,.09),0,.42,.15,.15)
me=D.meshes.new('c'); me.from_pydata([(-.46,-.22,0),(.46,-.22,0),(.10,.46,0),(-.46,-.22,.58),(.46,-.22,.58),(.10,.46,.58)],[],[(2,1,0),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)]); o=link(me,'c',m)
for x,y,z,r_ in((-.36,-.24,.50,.10),(.38,-.25,.10,.09),(.36,-.24,.50,.06),(-.38,-.24,.10,.07),(.0,.1,.60,.12),(-.2,-.08,.60,.07),(.34,.05,.3,.11),(.2,-.1,.6,.06)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=r_,location=(x,y,z)); boo(o,bpy.context.object)
fin(o,.02,3); o.parent=c.B
# --- pomidor
c=char('tom',(.10,.40,.07),(.88,.09,.05),-.385,.34,1.0,.16,(.37,.30),.16,.30); m=mat('tomm',(.80,.035,.02),0,.14,.9,.06); lathe([(.06,.02),(.20,0),(.33,.08),(.40,.22),(.415,.36),(.37,.50),(.26,.59),(.12,.605),(.03,.57)],m,c.B,lob=.018)
for k in range(5): a=k*2*PI/5+.3; tube([(0,0,.60),(.13*math.cos(a),.13*math.sin(a),.645),(.27*math.cos(a),.27*math.sin(a),.60)],.04,LF,c.B,False,[1,1,.15])
tube([(0,0,.58),(.01,0,.68),(.05,0,.75)],.032,LF,c.B)
# --- sariyog' DJ
c=char('but',(.85,.65,.15),(.98,.86,.40),-.225,.34,.95,.17,(.37,.22),.18,.30); m=mat('butm',(.97,.83,.33),0,.3,.4,.15); box((.74,.42,.56),(0,0,.28),m,.05,c.B); foil=mat('foil',(.75,.78,.82),1,.28); bump(foil,14,.6,.02); box((.78,.46,.17),(0,0,.085),foil,.02,c.B)
# --- pingvin
c=char('pen',(.02,.025,.04),(.03,.035,.055),-.195,.56,.72,.13,(.20,.36),.10,.10,.045,mat('pf',(.95,.45,.03),0,.35,.3)); m=mat('penm',(.025,.03,.05),0,.35,.4); lathe([(.08,0),(.20,.03),(.255,.15),(.25,.30),(.21,.45),(.215,.58),(.19,.70),(.11,.79),(.02,.81)],m,c.B); sph((.19,.10,.25),(0,-.165,.25),mat('penb',(.93,.94,.95),0,.4),c.B); 
bk=cyl(.06,.13,(0,-.27,.47),mat('bk',(.95,.45,.03),0,.3,.4),(PI/2,0,0),24,.01,c.B,.008); c.face+=[bk]
HY=mat('hy',(.95,.50,.02),0,.25,.7); lathe([(.27,.68),(.27,.70),(.215,.71),(.20,.79),(.14,.87),(.05,.905),(.01,.91)],HY,c.B)
# DJ pulti
DK=mat('dk',(.02,.02,.03),0,.3,.6); box((1.25,.42,.34),(-.15,.50,SHZ+.17),DK,.04); VN=[]
for s in(-1,1):
    o=cyl(.17,.03,(-.15+s*.36,.48,SHZ+.37),mat('vn',(.9,.15,.35) if s<0 else (.1,.5,.9),.4,.25),v=48,w=.008); e=box((.05,.13,.012),(.0,.08,.02),WHT,0,o); VN.append(o)
NEON=[mat('ne%d'%k,(.02,.02,.02),0,.4,0,0,q,0) for k,q in enumerate(((1,.05,.4),(.05,.5,1),(1,.55,.02)))]
for k in range(9): box((.09,.03,.05+.03*((k*5)%4)),(-.67+k*.13,.285,SHZ+.14),NEON[k%3],.01)
# disko shar, arqon, chiroq
bpy.ops.mesh.primitive_uv_sphere_add(segments=22,ring_count=13,radius=.36); BALL=bpy.context.object; BALL.data.materials.append(mat('ball',(.95,.95,.97),1,.04)); BALL.data.materials.append(DK); act(BALL); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.inset(thickness=.007,use_individual=True); bpy.ops.object.mode_set(mode='OBJECT')
STR=cyl(.012,1,(0,0,0),CHR,v=12,w=0); BULB=box((1.3,.5,.08),(0,-.6,ZT-.1),mat('bulb',(.9,.95,1),0,.4,0,0,(.9,.96,1),0),.03); BM=BULB.data.materials[0]; CORD=cyl(.014,1,(0,0,0),mat('crd',(.9,.8,.5),0,.6),v=12,w=0); KN=sph(.055,(0,0,0),mat('kn',(.9,.05,.05),0,.2,.8))
def light(tp,loc,e,col,size=1,tgt=None):
    l=D.lights.new('l',tp); l.energy=e; l.color=col
    if tp=='AREA': l.size=size
    else: l.shadow_soft_size=size
    o=D.objects.new('l',l); S.collection.objects.link(o); o.location=loc
    if tgt: aim(o,tgt)
    return o
def aim(o,t): o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
LO=[(light('AREA',(0,-.8,4.55),150,(.90,.96,1),1.6,(0,.1,0)),150),(light('AREA',(-4,-9,7),620,(1,.93,.84),4,(0,0,1.5)),620),(light('AREA',(0,-1.1,2.35),16,(.9,.96,1),1.2,(0,.4,0)),16)]
LD=[(light('AREA',(0,-5,5),9,(.25,.4,1),3,(0,0,1)),9),(light('AREA',(-1.5,-1.2,.2),1.2,(.3,.5,1),1,(0,.5,1)),1.2)]
LP=[(light('AREA',(.5,-2.2,3.9),12,(1,.75,.6),1.2,(0,.9,2.8)),12),(light('AREA',(-1.0,-4.6,3.2),46,(1,.58,.78),2.2,(0,0,.8)),46),(light('AREA',(2.6,-3.6,1.2),20,(.25,.45,1),1.5,(0,0,.9)),20)]
SPT=[light('SPOT',((k-1.5)*1.0,-.9,4.5),0,c_,.08) for k,c_ in enumerate(((1,.08,.45),(.1,.45,1),(1,.55,.05),(.25,1,.35)))]
for o in SPT: o.data.spot_size=.62; o.data.spot_blend=.35
DOT=light('POINT',(0,0,3.3),0,(1,1,1),.01); DOT.data.use_nodes=True; nt=DOT.data.node_tree; em=nt.nodes['Emission']; tc=nt.nodes.new('ShaderNodeTexCoord'); vo=nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=5.5; vo.inputs['Randomness'].default_value=.35; lt=nt.nodes.new('ShaderNodeMath'); lt.operation='LESS_THAN'; lt.inputs[1].default_value=.20; nt.links.new(tc.outputs['Normal'],vo.inputs['Vector']); nt.links.new(vo.outputs['Distance'],lt.inputs[0]); nt.links.new(lt.outputs[0],em.inputs['Strength']); hs=nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=1.1; hs.inputs['Value'].default_value=1.6; nt.links.new(vo.outputs['Color'],hs.inputs['Color']); nt.links.new(hs.outputs[0],em.inputs['Color'])
w=D.worlds.new('w'); S.world=w; w.use_nodes=True; WB=w.node_tree.nodes['Background']
cam=D.cameras.new('c'); cam.sensor_fit='VERTICAL'; cam.sensor_height=36; cam.clip_start=.02; CO=D.objects.new('c',cam); S.collection.objects.link(CO); S.camera=CO; cam.dof.use_dof=True
# ================= vaqtlar (120 BPM)
END=26.0
OPEN=[(-9,1.5,1.0),(7.5,9.5,9.0),(13.0,15.5,15.0),(18.5,24.5,23.5)]   # ochildi, yopildi, yopila boshladi
PART=[(3.0,7.5),(10.0,13.0),(16.0,18.5)]
def mode(t):
    for k,(a,b,_) in enumerate(OPEN):
        if a<=t<b: return 'open',k
    for k,(a,b) in enumerate(PART):
        if a<=t<b: return 'party',k
    return 'dark',sum(t>=p[1] for p in PART)
HOME=dict(egg=(.72,-.72),car=(-.78,.35),bro=(0,-.30),mil=(.80,.55),che=(1.38,-.15),tom=(-.98,-.62))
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
UP=(.12,-.05,.42); DN=(.16,-.08,-.20); OUT=(.36,-.05,.06); HIP=(.10,-.10,-.16)
def mixv(a,b,k): return tuple(lp(x,y,k) for x,y in zip(a,b))
def dance(st,t):
    b=t*2; s=math.sin(PI*b); k=.5+.5*math.sin(PI*b); d=-.11*abs(math.cos(PI*b))+.03; q=int(b)%2; e=sm(min(1,(b%1)*3.2)); z=(e if q else 1-e)
    if st=='point': return dict(dz=d,tilt=.20*s,dx=.06*s,h=(mixv(UP,HIP,z),mixv(HIP,UP,z)),lift=(0,0),mo=.55+.2*k,look=(.5*s,.3))
    if st=='wave': return dict(dz=d*.6,tilt=.24*s,dx=.10*s,h=((.34,-.05,.18+.22*math.sin(PI*b)),(.34,-.05,.18+.22*math.sin(PI*b+2.2))),mo=.3+.4*k,lid=.35)
    if st=='twist': return dict(dz=d-.05,twist=.55*s,tilt=.10*math.sin(2*PI*b),h=((.20,-.18+.16*s,.02),(.20,-.18-.16*s,.02)),mo=.5,smile=1)
    if st=='jump':
        u=b%1; j=.42*math.sin(PI*min(1,u/.72)) if u<.72 else 0; return dict(dz=j-.05*(u>.72),sq=.10*(u>.76)-.05*(u<.3),h=(mixv(UP,(.28,-.05,.36),k),mixv(UP,(.28,-.05,.36),1-k)),lift=(j*.8,j*.8),mo=.8,lid=.05)
    if st=='kick': return dict(dz=d*.5,tilt=-.12*s,h=((.30,-.10,.12),(.30,-.10,.12)),lift=(.20*max(0,s),.20*max(0,-s)),fx=.17,mo=.45)
    if st=='groove': return dict(dz=d,tilt=.26*s,dx=.13*s,pitch=-.06,twist=.25*math.sin(PI*b/2),h=((.22,-.12,.20+.20*s),(.22,-.12,.20-.20*s)),lift=(.10*max(0,s),.10*max(0,-s)),lid=1,mo=.0,smile=1.3,brow=-.5)
ST=dict(egg='twist',car='point',bro='groove',mil='wave',che='kick',tom='jump')
def dj(t,party,alive=True):
    b=t*2; s=math.sin(PI*b); nod=-.07*abs(math.cos(PI*b))
    if not alive: pose('but',(-.15,1.05,SHZ),inert=True); return
    if party: pose('but',(-.15,.98,SHZ),dz=nod+.10,tilt=.13*s,h=((.02,-.34,-.02+.03*s),(.02+.0,-.34,-.02) if int(t)%2 else (.14,-.05,.38)),mo=.5,lid=.3,t=t)
    else: pose('but',(-.15,.98,SHZ),dz=.10,look=(.3,-.8),t=t)
def eyes(t,t0,i): return 1-seg(t,t0+.22+.10*i,t0+.28+.10*i)
def setf(t):
    md,k=mode(t); op=md=='open'; pa=md=='party'; dk_=md=='dark'
    for o in EXT: o.hide_render=not op
    WHTs=P(WHT); WHTs.inputs['Emission Strength'].default_value=1.1 if dk_ else 0
    a_,b_,c_=OPEN[k] if op else (0,0,0)
    if op:
        A=lp(.62,1.98,seg(t,a_,a_+.28)); A=A*(1-seg(t,c_,b_-.03)) if k<3 else A*(1-.25*seg(t,c_,c_+.3)-.75*seg(t,c_+.5,b_-.03)); DOOR.rotation_euler=(0,0,A); op_k=max(.0,min(1,A/.9))
    for l,e in LO: l.data.energy=e*(op_k if op else 0)
    for l,e in LD: l.data.energy=e*(1 if dk_ else 0)
    bp=abs(math.cos(PI*t*2))**3
    for l,e in LP: l.data.energy=e*(.8+.35*bp if pa else 0)
    P(BM).inputs['Emission Strength'].default_value=9 if op else 0
    WB.inputs[0].default_value=(.75,.82,.9,1) if op else (.05,.06,.2,1); WB.inputs[1].default_value=.5 if op else (.05 if pa else .05)
    for m_ in NEON: P(m_).inputs['Emission Strength'].default_value=(3+6*bp) if pa else 0
    PAL=((1,.05,.35),(.05,.35,1),(1,.5,.03),(.35,.05,1),(.05,.9,.5))
    for o,i,j in TL:
        if pa: n_=int(t*2); q=PAL[(i*3+j*2+n_*(1+k)+(i*j+n_)%3)%5]; on=((i+j+n_)%2==0); o.color=(*q,(.85 if on else .06)*(.6+.5*bp))
        else: o.color=(.7,.82,.9,0)
    bz=6; 
    if pa: bz=lp(4.9,3.72,seg(t,PART[k][0]-.0,PART[k][0]+.45))+.05*math.sin((t-PART[k][0])*9)*math.exp(-(t-PART[k][0])*2)
    BALL.hide_render=STR.hide_render=not pa; BALL.location=(.1,-.35,bz); BALL.rotation_euler=(0,0,t*1.3); STR.location=(.1,-.35,(bz+.36+ZT)/2); STR.scale=(1,1,max(.01,ZT-bz-.36))
    DOT.location=(.1,-.35,3.25); DOT.rotation_euler=(0,0,t*.9); DOT.data.energy=420 if pa else 0
    for i,o in enumerate(SPT): o.data.energy=(560*(.5+.7*bp)) if pa else 0; aim(o,(1.3*math.sin(t*1.9+i*1.7),.3+.7*math.cos(t*1.5+i*2.1),0))
    for o in VN: o.rotation_euler=(0,0,-t*7 if pa else 0)
    for o in HP: o.hide_render=not(pa and k==2 and t>16.0 or op and k==3)
    # pingvin va arqon
    pull=0
    for a,_ in PART: pull=max(pull,seg(t,a-.14,a)*(1-seg(t,a+.15,a+.4)))
    kz=3.42-.30*pull; KN.location=(1.16,.52,kz); CORD.location=(1.16,.52,(kz+ZT)/2); CORD.scale=(1,1,ZT-kz)
    hnd=(.02,-.10,kz-(SHZ+.10+.36))
    if op: pose('pen',(1.32,.62,SHZ),(0,0,.0),inert=True)
    elif dk_: t0=OPEN[k][1]; pose('pen',(1.36,.60,SHZ),(0,0,-.1),t=t,lid=eyes(t,t0,1) if t<PART[k][0] else .1,h=(hnd,(.14,-.05,-.12)),look=(-.6,-.2)) if k<3 else pose('pen',(1.36,.60,SHZ),(0,0,-.1),t=t,lid=eyes(t,24.5,1),look=(-.9,-.9),brow=1)
    else: pose('pen',(1.36,.60,SHZ),(0,0,-.1),t=t,h=(hnd if t<PART[k][0]+.4 else (.16,-.05,.10+.14*math.sin(PI*t*2)),(.16,-.05,.10-.14*math.sin(PI*t*2))),tilt=.14*math.sin(PI*t*2),dz=.05*bp,mo=0,lid=.15)
    dj(t,pa,not op)
    N=['egg','car','bro','mil','che','tom']
    if op and k==0:
        for n in N: pose(n,(*HOME[n],0),(0,0,dict(egg=.1,car=0,bro=0,mil=-.25,che=.35,tom=0)[n]),inert=True)
    elif dk_:
        t0=OPEN[k][1]
        for i,n in enumerate(['bro','tom','egg','car','che','mil']):
            if k<3: pose(n,(*HOME[n],0),t=t,lid=eyes(t,t0,i*.8),look=(.8*math.sin((t-t0)*7+i),.1),smile=.9,h=((.05,-.16,-.12),(.05,-.16,-.12)))
            else:
                x,y=HOME[n]
                if n=='bro': u=seg(t,25.1,25.3); pose(n,(0,-.30,0),t=t,lid=eyes(t,24.5,7)*(1-0),look=(.9*math.sin(t*9)*(t<25.75),0),eye=1.25,smile=-.7,brow=-1)
                else: pose(n,(x,y,0),(0,0,-.55*(1 if x>0 else -1)*-1 if False else 0),t=t,lid=max(.28,eyes(t,24.5,i*.5)),look=((-1 if x>0 else 1)*.95,-.1),brow=1.2,smile=-.8)
    elif pa and k==0:
        for n in N:
            d=dance(ST[n],t+.0); x,y=HOME[n]; r=(0,0,.15*math.sin(t*1.7+x*3)); 
            if n=='car' and 5.0<t<5.5: r=(0,0,2*PI*sm((t-5)/.5))
            if n=='bro': d.update(lid=.15,mo=.5)
            pose(n,(x,y,0),r,t=t,**d)
    elif pa and k==1:
        o_=['bro','tom','car','egg','mil','che']
        for i,n in enumerate(o_):
            a=-PI/2+.3-(t-10)*1.25+i*2*PI/6; x=1.22*math.cos(a); y=.05+.78*math.sin(a); tx=1.22*math.sin(a); ty=-.78*math.cos(a); hd=math.atan2(tx,-ty); s=math.sin(PI*t*2)
            pose(n,(x,y,0),(0,0,hd),t=t,dz=.06*abs(s),tilt=.22*s,dx=.05*s,h=((.03,-.40,.10+.05*s),(.03,-.40,.10-.05*s)),lift=(.16*max(0,s),.16*max(0,-s)),mo=.55+.3*abs(s),lid=.1)
    elif pa and k==2:
        for n in N:
            x,y=HOME[n]
            if n=='bro': d=dance('groove',t); pose(n,(0,-.84,0),t=t,**d)
            else: d=dance('jump' if n!='mil' else 'point',t); x,y=(1.02,-.30) if n=='egg' else (1.45,.30) if n=='che' else (x,y); pose(n,(x*1.02,y+.05,0),(0,0,.25*math.sin(t*2+x)),t=t,**d)
    elif op and k==1:   # bema'ni taxlam
        u=t-a_
        pose('car',(-.72,-.10,1.62),(PI,0,.3),inert=True); pose('egg',(-.72,-.10,1.60),(0,0,.1),inert=True)
        CH['car'].R.location=(-.72,-.10,1.36); CH['car'].R.rotation_euler=(PI,0,2.8); CH['egg'].R.location=(-.72,-.10,1.33)
        pose('mil',(.98,.10,.33),(0,PI/2,.25),inert=True); CH['mil'].R.location=(.30,.18,.33)
        pose('tom',(.95,.28,.66),(0,0,.2),inert=True); pose('bro',(.15,-.72,0),(0,0,.2),inert=True); pose('che',(.15,-.72,1.36),(.10,-.16,.9),inert=True)
        if 8.15<t<8.8: # bir ko'z ochib qaraydi
            lk=-.9 if t<8.4 else .9; c=CH['tom']; pose('tom',(.95,.28,.66),(0,0,-.1),inert=True); 
            for o in c.face[:4]: o.hide_render=False
            c.L[0].rotation_euler=(-.5,0,0); c.P[0].location=(lk*.05,0,0); c.E[0].scale=(1,1,1)
    elif op and k==2:   # minora
        u=t-a_; th=.03*math.sin(u*7)*min(1,u*2)
        th=th-.0; th=lp(th,.34,seg(t,13.7,14.28)) if t<14.28 else lp(.34,-.02,seg(t,14.34,14.52))+.05*math.sin((t-14.5)*18)*math.exp(-(t-14.5)*4)*(t>14.5)
        bx,by=-.55,-.35
        for n,hh in(('che',0),('tom',.57),('egg',1.17)): r=th*(1 if hh else .35); pose(n,(bx+math.sin(r)*hh,by,math.cos(r)*hh+(.16*abs(math.sin(r)) if not hh else .02)),(0,r,.1),inert=True)
        pose('bro',(-1.25,.50,0),(0,0,.3),inert=True); pose('mil',(1.15,.5,0),(0,0,-.3),inert=True); pose('car',(.72,-.30,0),(0,0,-.1),inert=True)
        q=seg(t,14.24,14.34)*(1-seg(t,14.62,14.72))
        if q>.02:
            c=CH['car']; A_,H_=c.arm[0]; A_.hide_render=H_.hide_render=False; p0=Vector((-.24,0,.70)); egg=CH['egg'].R.location; p2=p0.lerp(Vector((-.46-.24*seg(t,14.34,14.5),-.16,1.22)),q); sp(A_,p0,(p0+p2)*.5+Vector((-.02,-.05,.10)),p2); H_.location=p2
    elif op and k==3:
        pose('tom',(-1.02,-.35,0),(0,0,.2),inert=True); pose('egg',(1.05,-.08,0),(0,0,.1),inert=True); pose('car',(-.95,.55,0),(0,.0,0),inert=True); pose('mil',(.62,.95,0),(0,0,-.2),inert=True); pose('che',(1.42,.62,0),(0,0,.3),inert=True)
        if t<20.6: d=dance('groove',t); pose('bro',(0,-.60,0),(0,0,lp(0,2*PI,seg(t,19.45,19.95))),t=t,**d)
        elif t<22.75:
            fr=dance('groove',20.5); fr.update(lid=lp(1,.0,seg(t,20.75,20.85)),eye=1+.35*seg(t,20.95,21.05),brow=-1.2,smile=lp(1.2,-.5,seg(t,20.95,21.05)) if t<21.7 else lp(-.5,1.2,seg(t,21.7,21.85)),look=(0,0) if t<21.3 or t>21.65 else (-.9 if t<21.48 else .9,0))
            if t>21.75: wv=(.22,-.10,.30+.0); w2=(.22+.10*math.sin((t-21.8)*17),-.10,.34); kk=seg(t,21.75,21.95); fr['h']=(mixv(fr['h'][0],HIP,kk),mixv(fr['h'][1],w2,kk)); fr['tilt']=lp(fr['tilt'],.05,kk); fr['dx']=fr['dx']*(1-kk); fr['lift']=(0,0)
            pose('bro',(0,-.60,0),t=99.3,**fr)
        else:
            kf=lin(t,22.95,23.25); th=1.36*kf**2; bo=.10*abs(math.sin((t-23.25)*16))*math.exp(-(t-23.25)*7) if t>23.25 else 0
            pose('bro',(-.55*kf,-.60-.25*kf,.21*math.sin(th)),(0,th-bo,0),inert=True); CH['bro'].B.rotation_euler=(0,0,PI/2*kf)
        if 20.15<t<20.7 or 21.1<t<22.6:
            for n,s in(('tom',1),('egg',-1)):
                c=CH[n]
                for o in c.face[:10]: o.hide_render=False
                for i in(0,1): c.L[i].rotation_euler=(-.15,0,0); c.P[i].location=(s*.05,0,0); c.E[i].scale=(1,1,1); c.br[i].rotation_euler=(0,-(-1,1)[i]*.5,0)
    # ---- kamera
    if op:
        u=seg(t,a_ if k else -.2,b_); p0,p1,g0,g1,f=[((-.55,-9.4,3.1),(-.15,-7.2,2.3),(0,0,1.65),(0,0,1.45),33),((-.5,-7.6,2.5),(-.2,-6.9,2.1),(0,0,1.45),(0,0,1.25),33),((.5,-7.4,2.2),(.1,-6.7,1.9),(0,0,1.45),(-.05,0,1.30),34),((-.4,-7.6,2.3),(0,-6.9,1.9),(0,0,1.4),(0,0,1.25),33)][k]
        if k==3:
            q=seg(t,18.9,21.0); q2=seg(t,22.6,23.4); p0=(-.3,-7.6,2.3); u=q*(1-.75*q2); p1=(0,-4.9,1.15); g1=(0,-.3,.92); g0=(0,0,1.35)
        sk=.05*max(0,1-(t-a_)/.3) if k else 0
        if k==3 and 23.24<t<23.5: sk=.03
    elif dk_: u=seg(t,OPEN[k][1],OPEN[k][1]+1.5); p0,p1,g0,g1,f=(0,-5.0,1.35),(0,-4.5,1.45),(0,0,1.15),(.1,0,1.45),24; sk=0
    elif k==0:
        sk=.012*bp
        if t<5.0: u=seg(t,3,5); p0,p1,g0,g1,f=(.2,-4.9,2.1),(-.9,-4.1,1.25),(.1,0,2.1),(0,0,1.15),24
        elif t<6.0: u=seg(t,5,6); p0,p1,g0,g1,f=(-1.0,-3.1,.55),(-.3,-2.9,.65),(-.6,0,.95),(.15,0,.9),24
        else: u=seg(t,6,7.5); p0,p1,g0,g1,f=(.9,-3.0,3.5),(.3,-4.6,1.9),(-.1,.6,2.9),(0,0,1.35),26
    elif k==1: u=lin(t,10,13); p0,p1,g0,g1,f=(-1.1,-3.9,1.9),(1.0,-3.9,1.15),(-.1,0,.85),(.1,0,1.0),22; sk=.012*bp
    else:
        sk=.02*bp
        if t<17.0: u=seg(t,16,17); p0,p1,g0,g1,f=(0,-4.9,.75),(0,-4.5,1.0),(0,0,1.5),(0,0,1.25),24
        else: u=seg(t,17,18.5); p0,p1,g0,g1,f=(.35,-3.0,1.15),(0,-4.3,1.25),(0,-.6,1.05),(0,0,1.15),27
    a=Vector(p0).lerp(Vector(p1),u); g=Vector(g0).lerp(Vector(g1),u); CO.location=a+Vector((math.sin(t*71),0,math.cos(t*63)))*sk; CO.rotation_euler=(g-a).to_track_quat('-Z','Y').to_euler(); cam.lens=f; cam.dof.aperture_fstop=4 if op else 2.8; cam.dof.focus_distance=(Vector((0,-.4,1))-a).length
S.render.engine='CYCLES'; C=S.cycles; C.samples=24; C.use_denoising=True; C.denoiser='OPENIMAGEDENOISE'; C.use_adaptive_sampling=True; C.adaptive_threshold=.05; C.max_bounces=6; C.diffuse_bounces=3; C.glossy_bounces=3; C.transparent_max_bounces=12; C.sample_clamp_indirect=3; C.caustics_reflective=False; C.caustics_refractive=False
S.render.resolution_x=1080; S.render.resolution_y=1920; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - High Contrast'; S.view_settings.exposure=.25; S.render.use_persistent_data=True
S.render.fps=24; S.frame_start=1; S.frame_end=int(END*24)
def _q(sc,*a): setf((sc.frame_current-1)/24)
bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(_q); setf(0)
