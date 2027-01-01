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
# ------------------------------------------------ kitchen + toaster shell
EXT=[];INN=[]
wood=mat('wood',(.30,.14,.06),0,.32,.3); nt=wood.node_tree; w_=nt.nodes.new('ShaderNodeTexWave'); w_.inputs['Scale'].default_value=.35; w_.inputs['Distortion'].default_value=7; w_.inputs['Detail'].default_value=4; cr=nt.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(.16,.062,.024,1); cr.color_ramp.elements[1].color=(.44,.21,.085,1); tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.45,3,1); nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],w_.inputs['Vector']); nt.links.new(w_.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],P(wood).inputs['Base Color'])
EXT.append(box((40,14,.4),(0,1,-.2),wood,.05))
wall=mat('wall',(.16,.42,.40),0,.6); EXT.append(box((60,.3,26),(0,7.9,8),wall,0))
tile=mat('tile',(.75,.86,.83),0,.18,.5)
for i in range(-7,8):
    for j in range(5): EXT.append(box((1.45,.12,.92),(i*1.5+(j%2)*.75,7.7,.55+j*.97),tile,.05))
RED=mat('enamel',(.62,.045,.035),0,.22,1); CHR=mat('chrome',(.9,.91,.93),1,.09); BLK=mat('black',(.015,.015,.018),0,.3,.4)
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,1.85)); sh=bpy.context.object; sh.scale=(5.0,3.5,3.1); bpy.ops.object.transform_apply(location=True,rotation=False,scale=True); sh.data.materials.append(RED)
def boo(o,c):
    act(o); q=o.modifiers.new('b','BOOLEAN'); q.operation='DIFFERENCE'; q.object=c; q.solver='EXACT'; bpy.ops.object.modifier_apply(modifier='b'); D.objects.remove(c)
act(sh); b=sh.modifiers.new('b','BEVEL'); b.width=.55; b.segments=10; bpy.ops.object.modifier_apply(modifier='b')
boo(sh,box((4.7,3.2,2.8),(0,0,1.85),RED,.45)); boo(sh,box((3.5,1.25,2),(0,.35,3.3),RED,.2)); fin(sh,.03); EXT.append(sh)
rim=D.objects.new('rim',None)
EXT.append(tube([(x*1.78,.35+y*.66,3.41) for x,y in((-1,-1),(0,-1),(1,-1),(1.03,0),(1,1),(0,1),(-1,1),(-1.03,0))],.045,CHR,None,True))
EXT.append(box((4.9,3.55,.24),(0,0,.28),CHR,.08)); [EXT.append(cyl(.2,.2,(x*1.9,y*1.2,.08),BLK)) for x in(-1,1) for y in(-1,1)]
EXT.append(box((.1,.22,1.7),(2.5,-.2,1.9),BLK,.04)); lever=box((.5,.6,.2),(2.75,-.2,2.6),CHR,.08); EXT.append(lever)
knob=cyl(.33,.2,(-1.3,-1.83,1.0),CHR,(math.pi/2,0,0),64,.05); EXT.append(knob); EXT.append(box((.05,.06,.26),(-1.3,-1.95,1.12),RED,.02)); EXT.append(tube([(-.3,-1.77,1.05),(.5,-1.77,1.05),(1.7,-1.77,1.05)],.05,CHR))
plate=mat('plate',(.93,.92,.88),0,.15,.6); pl=cyl(1.75,.09,(4.6,-1.3,.12),plate,(0,0,0),96,.04,None,1.95); EXT.append(pl); EXT.append(cyl(1.2,.04,(4.6,-1.3,.17),plate,(0,0,0),96,.02))
# ------------------------------------------------ bread
def breadmat(n):
    m=D.materials.new(n); m.use_nodes=True; nt=m.node_tree; b=P(m); b.inputs['Roughness'].default_value=.75
    tc=nt.nodes.new('ShaderNodeTexCoord'); nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.2; nz.inputs['Detail'].default_value=6; nt.links.new(tc.outputs['Object'],nz.inputs['Vector'])
    v=nt.nodes.new('ShaderNodeValue'); v.name='T'; ad=nt.nodes.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.5; nt.links.new(nz.outputs[0],ad.inputs[0]); nt.links.new(v.outputs[0],ad.inputs[2])
    cr=nt.nodes.new('ShaderNodeValToRGB'); e=cr.color_ramp.elements; e[0].position=.25; e[0].color=(.86,.68,.42,1); e[1].position=1; e[1].color=(.006,.005,.005,1)
    for p,c in((.42,(.80,.50,.20,1)),(.58,(.50,.21,.055,1)),(.75,(.16,.055,.018,1))): q=e.new(p); q.color=c
    nt.links.new(ad.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],b.inputs['Base Color'])
    vo=nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=13; nt.links.new(tc.outputs['Object'],vo.inputs['Vector']); bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.03; nt.links.new(vo.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal']); return m
crust=mat('crust',(.34,.13,.035),0,.55); bump(crust,9,.4,.02); blackc=mat('crustb',(.012,.01,.01),0,.7)
def bread(n,cm):
    m=breadmat(n); pr=[]
    for i in range(72):
        a=i/72*2*math.pi; x=math.cos(a);y=math.sin(a); k=abs(x)**4.5+abs(y)**4.5; r=k**(-1/4.5); x*=r*1.12; z=y*r*1.0
        if z>.35: x*=1+.12*math.sin(min(1,(z-.35)/.5)*math.pi)
        if z>.8: z+=.10*math.cos(x*1.4)
        pr.append((x,z))
    v=[];f=[]; n_=len(pr); rings=[(.0,.17),(.86,.17),(.95,.165),(1,.12),(1.01,0),(1,-.12),(.95,-.165),(.86,-.17),(0,-.17)]
    for s,y in rings: v+=[(x*s,y,z*s) for x,z in pr]
    for a in range(len(rings)-1):
        for i in range(n_): j=(i+1)%n_; f.append((a*n_+i,a*n_+j,(a+1)*n_+j,(a+1)*n_+i))
    me=D.meshes.new(n); me.from_pydata(v,[],f); o=link(me,n,m); me.materials.append(cm)
    for q in me.polygons: q.material_index=1 if 2*n_<=q.index<6*n_ else 0
    act(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=.0005); bpy.ops.mesh.normals_make_consistent(); bpy.ops.object.mode_set(mode='OBJECT'); bpy.ops.object.shade_smooth(); return o,m.node_tree.nodes['T']
B1,T1=bread('b1',crust); B2,T2=bread('b2',blackc)
# ------------------------------------------------ inside
ST=mat('st',(.20,.23,.29),.9,.42); nz=bump(ST,40,.12,.01); ST2=mat('st2',(.42,.45,.5),1,.3); BRS=mat('brs',(.75,.46,.15),1,.28); HOT=mat('hot',(.1,.02,.01),0,.5,0,0,(1,.16,.02),3); LMP=mat('lmp',(.2,.01,.01),0,.3,0,0,(1,.03,.02),0); YEL=mat('yel',(.85,.50,.03),0,.35,.4)
INN+= [box((4.7,.06,2.9),(0,1.57,1.85),ST,0),box((.06,3.2,2.9),(-2.32,0,1.85),ST,0),box((.06,3.2,2.9),(2.32,0,1.85),ST,0),box((4.7,5.6,.08),(0,-1.2,.44),ST2,.01)]
INN+= [box((4.7,3.6,.06),(0,-2.1,3.26),ST,0),box((4.7,.6,.06),(0,1.28,3.26),ST,0)]
for i in range(6):
    z=.85+i*.4; INN.append(tube([(-2.15,1.46,z)]+[(-2.05+j*.41,1.44+(.03 if j%2 else -.03),z+(.07 if j%2 else -.07)) for j in range(11)]+[(2.15,1.46,z)],.032,HOT))
for x in(-2.2,2.2): INN.append(box((.1,.14,2.5),(x*.985,1.44,1.85),BRS,.02))
for x in(-1.6,-.8,0,.8,1.6): INN.append(box((.05,2.6,.05),(x,.1,.5),ST2,.01))
def gear(r,n,loc,m,ax='Y'):
    v=[];f=[];N=n*4
    for s in(-.06,.06):
        for i in range(N): a=i/N*2*math.pi; q=r if i%4 in(0,1) else r*.84; v.append((q*math.cos(a),s,q*math.sin(a)))
    for i in range(N): j=(i+1)%N; f.append((i,j,N+j,N+i))
    f+= [tuple(range(N)),tuple(range(2*N-1,N-1,-1))]; me=D.meshes.new('g'); me.from_pydata(v,[],f); o=link(me,'g',m); o.location=loc; fin(o,.012,2); c=cyl(r*.3,.2,(0,0,0),ST2,(math.pi/2,0,0),32,.02,o); INN.extend([o,c]); return o
G=[gear(.42,14,(-2.0,.9,2.55),BRS),gear(.27,9,(-1.42,.9,2.32),ST2),gear(.34,11,(1.95,.95,2.6),BRS)]
lamp=sph(.12,(1.35,.2,2.95),LMP); INN.append(lamp); INN.append(cyl(.15,.06,(1.35,.2,3.08),BRS))
carr=box((2.7,.5,.07),(0,.5,.56),BRS,.02); INN.append(carr)
pull=cyl(.035,.9,(1.72,-.25,.95),ST2); pk=sph(.11,(1.72,-.25,1.42),RED); INN+=[pull,pk]
# ------------------------------------------------ dragons
WHT=mat('eye',(.95,.95,.93),0,.08,1); PUP=mat('pup',(.008,.008,.01),0,.05,1); HORN=mat('horn',(.86,.72,.48),0,.35,.3); MOUTH=mat('mouth',(.30,.02,.03),0,.45); TONG=mat('tong',(.85,.16,.18),0,.35,.3,.1); TOO=mat('tooth',(.95,.93,.86),0,.25)
IRI=[mat('iri%d'%i,c,0,.2,1) for i,c in enumerate(((.9,.45,.02),(.15,.6,.12),(.1,.35,.9),(.75,.2,.55)))]
def dragon(i,skin,belly,sc,helmet=None,glasses=False):
    sk=mat('sk%d'%i,skin,0,.36,.25,.12); bump(sk,34,.22,.008); be=mat('be%d'%i,belly,0,.42,.15,.1); dk=mat('dk%d'%i,tuple(q*.45 for q in skin),0,.4,.2)
    R=emp('dr%d'%i); R.scale=(sc,)*3; BD=emp('bd',R)
    meta([((0,0,.34),(.27,.24,.28)),((0,-.03,.22),(.29,.26,.2)),((0,.02,.56),(.17,.16,.16)),((-.16,-.05,.08),(.12,.16,.1)),((.16,-.05,.08),(.12,.16,.1)),((-.16,-.15,.05),(.1,.1,.06)),((.16,-.15,.05),(.1,.1,.06)),((0,.25,.16),(.15,.17,.13)),((.03,.34,.13),(.12,.13,.11)),((.06,.42,.11),(.1,.13,.09)),((.10,.49,.105),(.085,.1,.075)),((.15,.56,.10),(.075,.09,.065)),((.20,.61,.11),(.065,.08,.058)),((.25,.65,.125),(.058,.07,.052)),((.30,.68,.15),(.05,.06,.046))],sk,BD)
    for k in range(5): z=.14+k*.095; w=.17-.05*abs(k-1.6)/2; o=sph((w,.05,.046),(0,-.222+.012*k+(.03 if k>3 else 0)-(.012 if k in(1,2) else 0),z),be,BD)
    for s in(-1,1):
        for q in(-1,0,1): cyl(.022,.06,(s*.16+q*.05,-.255,.035),HORN,(math.pi/2,0,0),12,.004,BD,.004)
    for k,(y,z,h) in enumerate(((.13,.66,.07),(.215,.52,.085),(.27,.36,.085),(.36,.25,.07),(.45,.2,.055))): cyl(.05,h*1.5,(0.0+(.03 if k>2 else 0),y+.02,z),dk,(-.7-.15*k,0,0),16,.01,BD,.004)
    H=emp('hd',BD,(0,-.02,.70))
    meta([((0,0,.16),(.27,.24,.23)),((0,-.19,.09),(.19,.17,.13)),((0,-.27,.10),(.15,.12,.10)),((-.15,-.1,.10),(.12,.12,.11)),((.15,-.1,.10),(.12,.12,.11)),((0,.05,.28),(.2,.18,.13))],sk,H)
    for s in(-1,1): sph((.022,.018,.016),(s*.06,-.385,.155),dk,H); sph((.045,.04,.03),(s*.06,-.36,.155),sk,H)
    J=emp('jw',H,(0,-.05,.03)); meta([((0,-.14,-.03),(.155,.17,.06)),((0,-.22,-.03),(.13,.10,.055))],sk,J); sph((.115,.14,.02),(0,-.16,.012),MOUTH,J); to=sph((.06,.10,.02),(0,-.18,.026),TONG,J)
    mo=sph((.13,.15,.045),(0,-.18,.012),MOUTH,H)
    for s in(-1,1): cyl(.015,.045,(s*.07,-.335,.012),TOO,(math.pi,0,0),12,.003,H,.003)
    L=[];E=[]
    for s in(-1,1):
        e=emp('ey',H,(s*.118,-.165,.235)); sph((.092,.085,.10),(0,0,0),WHT,e); pu=emp('pu',e); ir=sph((.056,.02,.062),(0,-.076,0),IRI[i%4],pu); sph((.034,.02,.04),(0,-.085,0),PUP,pu); sph(.012,(.02,-.105,.026),WHT,pu); E.append(pu)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=16,radius=1); li=bpy.context.object; li.scale=(.103,.096,.111); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); act(li); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.bisect(plane_co=(0,0,0),plane_no=(0,1,0) if False else (0,0,1),clear_inner=True,clear_outer=False); bpy.ops.object.mode_set(mode='OBJECT'); so=li.modifiers.new('so','SOLIDIFY'); so.thickness=.008; li.data.materials.append(sk); bpy.ops.object.shade_smooth(); li.parent=e; L.append(li)
        br=tube([(-.08,-.03,0),(0,-.05,.02),(.08,-.03,0)],.02,dk,H); br.location=(s*.118,-.20,.36); E.append(br)
        h=tube([(0,0,0),(s*.03,.06,.09),(s*.07,.10,.17),(s*.06,.06,.24)],.04,HORN,H,False,[1,.85,.55,.12]); h.location=(s*.13,.05,.34)
        ea=meta([((0,0,0),(.05,.03,.10)),((s*.06,.03,.07),(.04,.025,.08))],sk,H); ea.location=(s*.255,.05,.20); ea.rotation_euler=(0,s*.9,0)
    W=[]
    for s in(-1,1):
        w=emp('wg',BD,(s*.11,.17,.52)); pts=[(0,0,0),(s*.20,.06,.22),(s*.42,.10,.24),(s*.40,.10,.05),(s*.30,.09,.08),(s*.25,.08,-.06),(s*.14,.05,-.02)]; me=D.meshes.new('w'); me.from_pydata(pts,[],[(0,1,6),(1,5,6),(1,4,5),(1,2,4),(2,3,4)]); o=link(me,'w',dk); act(o); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.014; o.parent=w; tube([pts[0],pts[1],pts[2]],.016,sk,w); W.append(w)
    A=[]
    for s in(-1,1):
        a=emp('ar',BD,(s*.20,-.05,.50)); tube([(0,0,0),(s*.03,-.02,-.1),(s*.02,-.07,-.19)],.058,sk,a,False,[1.05,.95,.85]); ha=emp('ha',a,(s*.02,-.08,-.21)); sph((.06,.055,.055),(0,0,0),sk,ha); [sph((.022,.035,.022),(q*.035,-.05,-.01),sk,ha) for q in(-1,0,1)]; A.append((a,ha))
    if helmet:
        h=emp('hl',H,(0,.02,.30)); h.rotation_euler=(.12,0,0); bpy.ops.mesh.primitive_uv_sphere_add(segments=48,ring_count=24,radius=1); o=bpy.context.object; o.scale=(.255,.255,.20); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); act(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.bisect(plane_co=(0,0,0),plane_no=(0,0,1),clear_inner=True); bpy.ops.object.mode_set(mode='OBJECT'); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.02; o.data.materials.append(helmet); bpy.ops.object.shade_smooth(); o.parent=h
        cyl(.30,.025,(0,-.03,.0),helmet,(0,0,0),48,.01,h); tube([(0,-.24,.03),(0,-.16,.17),(0,0,.215),(0,.16,.16),(0,.24,.03)],.022,helmet,h)
    return dict(R=R,B=BD,H=H,J=J,E=[E[0],E[2]],BR=[E[1],E[3]],L=L,A=A,W=W,sc=sc,mo=mo)
HY=mat('hy',(.95,.55,.02),0,.25,.7); HW=mat('hw',(.9,.9,.88),0,.25,.7)
DR=[dragon(0,(.03,.42,.36),(.80,.78,.42),.98,HY),dragon(1,(.75,.14,.06),(.95,.66,.34),.80,HY),dragon(2,(.30,.12,.55),(.85,.62,.80),1.1,HY),dragon(3,(.10,.30,.68),(.85,.84,.70),.90,HW)]
# inspector card
cd=emp('card',DR[3]['A'][0][1],(0,-.06,.02)); box((.36,.02,.48),(0,0,.12),mat('clip',(.25,.11,.04),0,.5),.01,cd); box((.32,.02,.42),(0,-.012,.11),mat('pap',(.93,.92,.88),0,.7),.004,cd)
for k,c in enumerate(((.80,.55,.25),(.50,.21,.055),(.02,.015,.012))): box((.2,.012,.09),(0,-.026,.22-k*.12),mat('sw%d'%k,c,0,.7),.008,cd)
TICK=tube([(.11,-.035,.10),(.125,-.035,.075),(.16,-.035,.15)],.012,mat('tk',(.03,.6,.12),0,.4),cd)
# ------------------------------------------------ fire / smoke blobs
def soft(n,emi):
    m=D.materials.new(n); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); ou=nt.nodes.new('ShaderNodeOutputMaterial'); mx=nt.nodes.new('ShaderNodeMixShader'); tr=nt.nodes.new('ShaderNodeBsdfTransparent'); oi=nt.nodes.new('ShaderNodeObjectInfo'); lw=nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; e=nt.nodes.new('ShaderNodeEmission' if emi else 'ShaderNodeBsdfDiffuse')
    if emi: e.inputs['Strength'].default_value=7
    inv=nt.nodes.new('ShaderNodeMath'); inv.operation='SUBTRACT'; inv.inputs[0].default_value=1; pw=nt.nodes.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=1.7; ml=nt.nodes.new('ShaderNodeMath'); ml.operation='MULTIPLY'
    nt.links.new(lw.outputs['Facing'],inv.inputs[1]); nt.links.new(inv.outputs[0],pw.inputs[0]); nt.links.new(pw.outputs[0],ml.inputs[0]); nt.links.new(oi.outputs['Alpha'],ml.inputs[1]); nt.links.new(oi.outputs['Color'],e.inputs['Color']); nt.links.new(ml.outputs[0],mx.inputs[0]); nt.links.new(tr.outputs[0],mx.inputs[1]); nt.links.new(e.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],ou.inputs[0]); return m
FM=soft('fire',1); SM_=soft('smoke',0)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4,radius=1); base=bpy.context.object; me=base.data
for v in me.vertices: v.co*=1+.22*noise.noise(v.co*1.6)
bpy.ops.object.shade_smooth(); D.objects.remove(base)
mf=me; mf.materials.append(FM); ms=me.copy(); ms.materials.clear(); ms.materials.append(SM_)
NF=20; FB=[[link(mf,'f') for _ in range(NF)] for _ in range(4)]; SB=[link(ms,'s') for _ in range(14)]
for o in FB[3]: o.hide_render=True; o.location=(0,0,-50)
FL=[]
def light(tp,loc,e,col,size=1,tgt=None,sy=None):
    l=D.lights.new('l',tp); l.energy=e; l.color=col
    if tp=='AREA': l.size=size; 
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    if tp=='POINT': l.shadow_soft_size=size
    o=D.objects.new('l',l); S.collection.objects.link(o); o.location=loc
    if tgt: o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    return o
LE=[(light('AREA',(-6,-7,9),620,(1,.95,.88),5,(0,0,1.5)),620),(light('AREA',(8,-4,5),420,(.8,.9,1),4,(0,0,1.5)),420),(light('AREA',(0,5,9),300,(1,.9,.75),6,(0,0,2)),300)]
LI=[(light('AREA',(-1.7,-3.2,3.0),62,(.72,.85,1),1.6,(0,0,1)),62),(light('AREA',(2.2,-2.6,1.8),26,(1,.75,.5),1.2,(0,0,1)),26),(light('AREA',(0,1.2,3.1),22,(1,.45,.2),2.5,(0,.2,.8)),22)]
LF=light('POINT',(0,.1,1.3),0,(1,.45,.1),.25); LS=light('POINT',(0,.3,2.7),0,(1,.4,.08),.3)
w=D.worlds.new('w'); S.world=w; w.use_nodes=True; WB=w.node_tree.nodes['Background']; WB.inputs[0].default_value=(.55,.72,.8,1)
cam=D.cameras.new('c'); cam.sensor_fit='VERTICAL'; cam.sensor_height=36; cam.clip_start=.02; CO=D.objects.new('c',cam); S.collection.objects.link(CO); S.camera=CO; cam.dof.use_dof=True
# ------------------------------------------------ timing
TIN=3.55; TOUT=16.55
CK=[(0,(-2.6,-9.6,4.3),(.55,0,2.15),42),(1.5,(-1.9,-8.6,4.9),(.4,0,2.3),42),(2.5,(-.3,-4.2,7.0),(0,.2,2.9),34),(3.2,(0,-.35,5.0),(0,.0,2.2),26),(3.55,(0,-.2,3.25),(0,-.25,1.2),22),(4.25,(.0,-2.5,1.35),(0,.1,1.05),22),(6.2,(.1,-2.95,1.25),(.02,.1,1.02),23),(7.2,(.9,-2.55,1.1),(-.05,.2,1.05),23),(9.6,(1.15,-2.35,1.45),(-.1,.25,1.12),24),(10.6,(.45,-2.35,1.15),(.28,0,.95),26),(13.0,(.25,-2.2,1.12),(.25,.1,.95),27),(14.2,(-.35,-2.7,1.15),(.15,.1,1.02),23),(15.3,(.15,-3.0,1.2),(.85,.1,1.1),22),(16.0,(.15,-2.9,1.25),(.8,.1,1.2),22),(16.3,(0,-1.5,1.9),(.1,.2,2.8),21),(16.55,(0,-.45,3.0),(0,.25,4.4),22),(17.2,(-.6,-9.5,5.0),(1.9,-.2,3.7),34),(18.1,(-.6,-13,5.0),(2.5,-.3,2.0),40),(18.9,(-.6,-12.6,4.9),(2.2,-.3,2.1),40),(20,(-.8,-10.2,4.5),(.9,-.1,2.7),40),(21.6,(-.5,-7.2,4.7),(.1,.1,3.4),40),(23.6,(-.5,-3.9,4.05),(-.38,.1,3.85),40),(24,(-.5,-3.85,4.05),(-.38,.1,3.85),40)]
def camat(t):
    for a,b in zip(CK,CK[1:]):
        if a[0]<=t<=b[0]: k=sm((t-a[0])/(b[0]-a[0])); return Vector(a[1]).lerp(Vector(b[1]),k),Vector(a[2]).lerp(Vector(b[2]),k),lp(a[3],b[3],k)
    return Vector(CK[-1][1]),Vector(CK[-1][2]),CK[-1][3]
POS=[(-.66,-.42),(.02,-.62),(.72,-.40)]
def setd(k,t,loc,rot=0,sq=0,hp=0,hy=0,hr=0,jaw=0,lid=.25,look=(0,0),brow=0,arms=((0,0),(0,0)),flap=0,breath=1,lean=0):
    d=DR[k]; d['R'].location=(*loc[:2],loc[2] if len(loc)>2 else .48); d['R'].rotation_euler=(0,0,rot); b=1+.018*math.sin(t*3.2+k*2)*breath; d['B'].scale=(b*(1+sq*.5),b*(1+sq*.5),(1/b)*(1-sq)); d['B'].rotation_euler=(lean,0,0)
    d['H'].rotation_euler=(hp,hr,hy); d['J'].rotation_euler=(jaw,0,0); d['mo'].scale=(1,1,1+jaw*2.2)
    bl=1 if ((t+k*.77)%2.9)<.10 and lid<.8 else lid
    for l in d['L']: l.rotation_euler=(lp(-.55,1.25,bl) if True else 0,0,0)
    for e in d['E']: e.rotation_euler=(-look[1]*.45,0,look[0]*.5)
    for s,q in zip((-1,1),d['BR']): q.rotation_euler=(0,-s*brow*.5,0); q.location.z=.36+.03*max(0,-brow)-.02*max(0,brow)
    for s,(a,_),(x,y) in zip((-1,1),d['A'],arms): a.rotation_euler=(-x,-s*y,0)
    for s,w_ in zip((-1,1),d['W']): w_.rotation_euler=(0,0,s*(.25+.5*flap*math.sin(t*26))); 
def fire(k,src,dst,on,t):
    for i,o in enumerate(FB[k]):
        p=(t*2.1+i/NF)%1
        if on<=.02: o.hide_render=True; continue
        o.hide_render=False; nx=noise.noise(Vector((i*3.1,t*3,k)));nz_=noise.noise(Vector((i*5.3,t*3,k+9))); q=src.lerp(dst,min(1,p*1.12)); sp=.10*p+.02; o.location=q+Vector((nx*sp*2.2,nx*.02,nz_*sp*2.2+.16*p*p)); s=(.035+.15*p**.8)*(1-.55*max(0,p-.75)/.25)*on; o.scale=(s*.9,s*1.25,s); o.rotation_euler=(i+t*3,i*2,i*.7+t*2)
        g=lp(.78,.10,p**.75); o.color=(1,g,.30*(1-p)**3,(1-p*.35)*.85*on)
def smoke(src,a,t,t0,rate=.45):
    for i,o in enumerate(SB):
        p=((t-t0)*rate+i/len(SB))%1
        if a<=.02 or (t-t0)*rate<p*.999-0 and (t-t0)*rate<1-i/len(SB) and p>(t-t0)*rate: o.hide_render=True; continue
        o.hide_render=False; o.location=src+Vector((noise.noise(Vector((i,t*.7,0)))*.45*(.3+p)+(i%5-2)*.16,noise.noise(Vector((i,t*.7,5)))*.3,p*2.3)); s=.16+.42*p; o.scale=(s,s,s); o.color=(.12,.12,.13,.55*a*(1-p))
def setf(t):
    ins=TIN<=t<TOUT
    for o in EXT: o.hide_render=ins
    INN[3].hide_render=not ins; INN[4].hide_render=not ins
    kx=0 if ins else 1
    for l,e in LE: l.data.energy=e*kx
    k2=(seg(t,TIN-.05,TIN+.25) if t<10 else 1-seg(t,TOUT-.25,TOUT)) if ins else .0
    for l,e in LI: l.data.energy=e*max(.0,k2)
    WB.inputs[1].default_value=.38 if not ins else .035; WB.inputs[0].default_value=(.55,.72,.8,1) if not ins else (.25,.4,.8,1)
    a,b_,f=camat(t)
    sh_=0
    if 2.0<t<2.3: sh_=.03
    if 20.9<t<21.4: sh_=.05*(1-lin(t,20.9,21.4))
    if 16.0<t<16.3: sh_=.02
    CO.location=a+Vector((math.sin(t*71),0,math.cos(t*63)))*sh_; CO.rotation_euler=(b_-a).to_track_quat('-Z','Y').to_euler(); cam.lens=f; cam.dof.aperture_fstop=3.2 if not ins else 2.2; cam.dof.focus_distance=(b_-a).length if not ins else max(.6,(Vector((.05,-.5,.95))-a).length)
    # bread 1
    zi=1.62; z=zi
    if t<1.15: z=9-(9-zi)*0; z=lp(7.2,7.2,0); z=7.2
    if t<.7: z=7.2
    elif t<1.2: k=(t-.7)/.5; z=lp(7.2,3.2,k*k)
    elif t<1.9: z=3.2-.02*math.sin((t-1.2)*20)*max(0,1-(t-1.2)*3)
    elif t<16.05: z=lp(3.2,zi,seg(t,1.9,2.25))
    B1.rotation_euler=(0,0,0); B1.location=(0,.5,z)
    if t>=16.05:
        k=t-16.05; T=1.75; 
        if k<T: u=k/T; B1.location=(4.55*max(0,(u-.22)/.78),.5-1.8*max(0,(u-.22)/.78),zi+13.5*u-15.0*u*u+.1*0); B1.rotation_euler=(-math.pi/2*sm((u-.25)/.7)-2*math.pi*sm((u-.2)/.75),0,.3*u)
        if k<T: B1.location.z=max(B1.location.z,.36) if k>.9 else B1.location.z
        else: B1.location=(4.55,-1.3,.36+.10*abs(math.sin((k-T)*12))*max(0,1-(k-T)*3)); B1.rotation_euler=(-math.pi/2-2*math.pi,0,.3)
    tt=.0; tt+=.27*seg(t,7.6,9.9); tt+=.09*seg(t,13.0,13.9); T1.outputs[0].default_value=.0+tt; 
    # bread 2
    if t<19.2: B2.location=(0,.5,30)
    else:
        if t<19.7: k=(t-19.2)/.5; z=lp(7.5,3.2,k*k)
        elif t<21.05: z=lp(3.2,zi,seg(t,20.0,20.3))
        else: k=t-21.05; z=min(zi+9*k,4.05) if k<.5 else 4.05+.35*math.sin(min(1,(k-.27)/.45)*math.pi)*(k<.72); z=max(z,3.15) if k>.9 else z; z=lp(4.05,3.35,seg(t,21.75,22.1)) if k>.7 else z
        B2.location=(0,.62,z); B2.rotation_euler=(0,0,0)
    T2.outputs[0].default_value=0 if t<20.95 else 1.0
    B2.data.materials[1]=crust if t<20.95 else blackc
    lever.location.z=2.6-1.5*(seg(t,1.9,2.25)-seg(t,16.05,16.15)+seg(t,20,20.3)-seg(t,21.05,21.15))
    carr.location.z=.56 if t<16 else .56+.5*(seg(t,16.05,16.15)-seg(t,16.3,16.5))
    hot=seg(t,2.2,3.5); P(HOT).inputs['Emission Strength'].default_value=.3+2.6*hot*(.9+.1*math.sin(t*13))
    al=(.5+.5*math.sin(t*16))*(3.6<t<6.3); P(LMP).inputs['Emission Strength'].default_value=14*al
    G[0].rotation_euler=(0,t*1.2,0);G[1].rotation_euler=(0,-t*1.87,0);G[2].rotation_euler=(0,-t*1.5,0)
    # ---- acting
    wk=[seg(t,4.75+i*.16,4.95+i*.16) for i in range(3)]; inh=seg(t,6.5,7.3)*(1-seg(t,7.45,7.6)); on=seg(t,7.5,7.7)*(1-seg(t,9.7,9.95)); tired=seg(t,9.9,10.3)*(1-seg(t,12.6,12.8)); joy=seg(t,14.5,14.7); 
    tgt=[Vector((-.6,.32,1.35)),Vector((.05,.32,1.25)),Vector((.62,.32,1.55))]
    for i in range(3):
        x,y=POS[i]; w1=wk[i]; slp=1-w1; hop=.10*math.sin(min(1,max(0,(t-4.75-i*.16)/.3))*math.pi)
        face=math.pi*.0; ro=lp([-.25,.1,.35][i],[-.25,.1,.35][i],0)
        turn=seg(t,5.6+i*.1,6.2+i*.1)*(1-seg(t,9.95,10.35)); turn=max(turn,(seg(t,12.55,12.8)*(1-seg(t,13.95,14.2))) if i==1 else 0)
        yaw=ro*(1-turn)+turn*(math.pi*[.80,1.12,1.20][i]); 
        if i==2: yaw=lp(yaw,-.95,seg(t,15.1,15.5))
        jj=abs(math.sin(t*9+i))*.10*joy*(1-seg(t,15.6,15.8)) 
        o1=on; 
        if i==1: o1=max(on,seg(t,13.0,13.1)*(1-seg(t,13.7,13.85)))
        in1=inh if i!=1 else max(inh,seg(t,12.7,12.95)*(1-seg(t,12.98,13.05)))
        hpz=lp(.0,.42,slp)+(-.38*in1)+(.02*math.sin(t*40)*o1)+.18*tired-.15*joy
        if i==2: yaw+=0
        setd(i,t,(x,y,.48+hop+jj),yaw,sq=-.10*in1+.06*o1+.05*tired,hp=hpz,hy=.25*math.sin(t*1.1+i)*w1*(1-turn)*(1-joy),hr=.22*slp*(1 if i%2 else -1),jaw=.55*o1+.12*slp*(.5+.5*math.sin(t*2.2+i))+.28*joy+.22*tired*(.5+.5*math.sin(t*9))+.3*(.3 if 4.9<t<5.5 else 0),lid=lp(1,.12,w1) if t<9.9 else lp(.12,.55,tired) if joy<.1 else .2,look=(0,.1),brow=.9*o1-1.0*(4.9<t<5.7)+(-.5*tired),
            arms=((lp(.1,.5,in1)+1.9*joy,.15+.25*in1+.35*joy),(lp(.1,.5,in1)+1.9*joy*(1 if i!=2 else 1-seg(t,15.1,15.5))+(1.25*seg(t,15.2,15.6)*(1-seg(t,16.0,16.1)) if i==2 else 0),.15+.25*in1)),flap=max(.4*joy,o1))
        d=DR[i]; m=Vector((math.sin(yaw),-math.cos(yaw),0))*.34*d['sc']+Vector((x,y,.48+hop+jj+.80*d['sc'])); fire(i,m,tgt[i] if i!=1 or t<12 else Vector((.05,.32,1.0)),o1,t)
    if t>=15.1:
        k=seg(t,15.1,15.5); x=lp(.72,1.36,k); DR[2]['R'].location.x=x; DR[2]['R'].location.z+=.10*abs(math.sin(k*math.pi*2)); pz=-.28*(seg(t,15.9,16.05)); DR[2]['R'].rotation_euler.z=lp(.35,.55,k)
    else: pz=0
    pull.location.z=.95+pz; pk.location.z=1.42+pz
    # inspector
    ix=lp(2.9,.42,seg(t,10.2,11.3)); ix=lp(ix,.95,seg(t,12.5,12.9)) if t>12.5 else ix; ix=lp(ix,.42,seg(t,13.9,14.2)) if t>13.9 else ix; iy=-1.02; mv=(10.2<t<11.3) or (12.5<t<12.9) or (13.9<t<14.2)
    nod=math.sin((t-14.3)*11)*.2*(14.3<t<15.0); no=math.sin((t-11.75)*12)*.38*(11.75<t<12.5); cmpk=max(seg(t,11.3,11.6)*(1-seg(t,12.5,12.7)),seg(t,13.95,14.15)*(1-seg(t,14.9,15.1))); 
    yw=-1.2 if t<11.25 else lp(-1.2,.15,seg(t,11.25,11.5)); yw=lp(yw,1.2,seg(t,12.5,12.65)-seg(t,13.0,13.2)) if t>12.5 else yw
    setd(3,t,(ix if t<15.1 else lp(.42,-.25,seg(t,15.1,15.6)),iy,.48+(abs(math.sin(t*10))*.07 if mv else 0)),yw,hp=-.05+nod,hy=no+.45*math.sin((t-11.3)*2.4)*(11.3<t<11.8),jaw=.18*(11.75<t<12.5)*(.5+.5*math.sin(t*14))+.25*(t>14.4),lid=.35 if t<14.3 else .2,brow=.8*(11.5<t<13.9)-.4*(t>14.3),arms=((lp(.55,1.25,cmpk),.05),(.2+1.7*seg(t,14.35,14.6)+.9*(11.75<t<12.5)*(.6+.4*math.sin(t*12)),.15)),look=(0,0))
    TICK.hide_render=t<14.3
    if not ins and t>17: 
        for k in(0,2,3): DR[k]['R'].location.z=-9
        pk_=seg(t,22.15,22.6); setd(1,t,(-.55,.02,1.98+1.06*pk_),.05,hp=-.12,hy=.22*math.sin(t*2.1),jaw=.12*(.5+.5*math.sin(t*3)),lid=.15,brow=-1.1,look=(.15*math.sin(t*2),.1),arms=((1.55,.25),(1.55,.25)))
        for q in FB: 
            for o in q: o.hide_render=True
    if t<TIN and not ins:
        for k in range(4):
            if t<2.4: DR[k]['R'].location.z=-9
    fl=on*(.85+.15*math.sin(t*37)); f1=seg(t,13,13.1)*(1-seg(t,13.7,13.85)); LF.data.energy=46*fl+18*f1; LF.location=(0,.05,1.35)
    ac=max(0,1-abs(t-20.92)/.16); LS.data.energy=900*ac+ (40*(.7+.3*math.sin(t*23))*hot if 2.2<t<TIN else 0)
    if 9.9<t<11.5: smoke(Vector((0,.4,1.6)),.35*(1-seg(t,11,11.5)),t,9.8,.6)
    elif t>21.05: smoke(Vector((0,1.25,3.9)),1,t,21.05,.5)
    else:
        for o in SB: o.hide_render=True
S.render.engine='CYCLES'; C=S.cycles; C.samples=24; C.use_denoising=True; C.denoiser='OPENIMAGEDENOISE'; C.use_adaptive_sampling=True; C.adaptive_threshold=.05; C.max_bounces=6; C.diffuse_bounces=2; C.glossy_bounces=3; C.transparent_max_bounces=24; C.sample_clamp_indirect=3; C.caustics_reflective=False; C.caustics_refractive=False
S.render.resolution_x=1080; S.render.resolution_y=1920; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.35; S.render.use_persistent_data=True
S.render.fps=24; S.frame_start=1; S.frame_end=576
def _q(sc,*a): setf((sc.frame_current-1)/24)
bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(_q); setf(0)
