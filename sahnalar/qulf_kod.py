import bpy,math,sys
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; D=bpy.data
FPS=30; TOT=24.0
def smooth(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def seg(t,a,b): return smooth((t-a)/(b-a))
def mat(n,col,met=1,rough=.3,em=None,coat=0):
    m=D.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Metallic'].default_value=met; b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=coat
    if em: b.inputs['Emission Color'].default_value=(*em,1); b.inputs['Emission Strength'].default_value=0
    return m
def brushed(m,sc=(2,60,60)):
    nt=m.node_tree; b=nt.nodes['Principled BSDF']; tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=sc; nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=3; bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.06
    nt.links.new(tc.outputs['Object'],mp.inputs[0]); nt.links.new(mp.outputs[0],nz.inputs['Vector']); nt.links.new(nz.outputs[0],bp.inputs['Height']); nt.links.new(bp.outputs[0],b.inputs['Normal'])
STEEL=mat('steel',(.34,.37,.43),1,.34); brushed(STEEL); BRASS=mat('brass',(.80,.50,.16),1,.27); brushed(BRASS)
CUT=mat('cut',(.045,.06,.10),.2,.45,coat=.25); CUTP=mat('cutp',(.93,.66,.25),.6,.38)
KEYM=mat('key',(.86,.88,.92),1,.20); PINK=mat('kpin',(1,.33,.04),.75,.22,(1,.25,.02),.5); PIND=mat('dpin',(.05,.33,.95),.75,.22,(.05,.3,1),.5); SPR=mat('spr',(.85,.87,.9),1,.18)
BAD=mat('bad',(1,.05,.05),.2,.3,(1,.02,.02)); LINE=mat('line',(.1,1,.4),0,.4,(.1,1,.35))
def obj(me,name,m=()):
    o=D.objects.new(name,me); S.collection.objects.link(o)
    for q in m: me.materials.append(q)
    return o
def act(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
def cyl(r,l,loc,axis='Z',m=None,v=96,r2=None):
    bpy.ops.mesh.primitive_cone_add(vertices=v,radius1=r,radius2=r if r2 is None else r2,depth=l,location=loc,rotation=(0,math.pi/2,0) if axis=='X' else (0,0,0)); o=bpy.context.object
    if m: o.data.materials.append(m)
    return o
def box(sx,sy,sz,loc,m=None):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=bpy.context.object; o.scale=(sx,sy,sz); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if m: o.data.materials.append(m)
    return o
def boo(o,c,op='DIFFERENCE'):
    act(o); q=o.modifiers.new('b','BOOLEAN'); q.operation=op; q.object=c; q.solver='EXACT'
    try: q.material_mode='TRANSFER'
    except: pass
    bpy.ops.object.modifier_apply(modifier='b'); D.objects.remove(c)
def fin(o,w=.035):
    act(o); b=o.modifiers.new('v','BEVEL'); b.width=w; b.segments=3; b.limit_method='ANGLE'; b.angle_limit=math.radians(40); b.harden_normals=True
    bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35))
XP=[-1.9,-.95,0,.95,1.9]; R=1.15; Z0=-.42; DL=.95; TOP=3.45
CUTS=[-.05,.28,-.22,.16,-.12]; BADC=[-.05,.28,.20,.16,-.12]
KL=[R-h for h in CUTS]
# housing
H=cyl(1.95,5.8,(0,0,0),'X',STEEL,160); blk=box(5.8,1.5,3.9,(0,0,1.95),STEEL); boo(H,blk,'UNION')
boo(H,cyl(R+.025,7,(0,0,0),'X',STEEL,128))
for x in XP: boo(H,cyl(.315,TOP,(x,0,TOP/2+.4),'Z',STEEL,48))
boo(H,box(8,4,8,(0,-2,1),CUT)); fin(H,.04)
# plug
P=cyl(R,6.0,(0,0,0),'X',BRASS,128); face=cyl(1.45,.35,(3.05,0,0),'X',BRASS,128); boo(P,face,'UNION')
for x in XP: boo(P,cyl(.315,3,(x,0,Z0-.1+1.5),'Z',BRASS,48))
boo(P,box(8,.27,1.75,(0,0,-.12),BRASS)); boo(P,box(5.9,3,4,(-.1,-1.5,0),CUTP)); fin(P,.025)
root=D.objects.new('root',None); S.collection.objects.link(root); P.parent=root
def prof(u,c):   # key top height at key-space x
    tip=-3.0
    if u<tip: return -9
    pts=[(tip,-.72),(tip+.55,.0)]
    for x,h in zip(XP,c): pts+=[(x-.17,h),(x+.17,h)]
    out=[pts[0],pts[1]]
    for i in range(5):
        a=pts[2+2*i];b=pts[3+2*i]
        if i: 
            pv=pts[1+2*i]; out.append(((pv[0]+a[0])/2,max(pv[1],a[1])+.24))
        out+=[a,b]
    out+=[(2.35,.42),(9,.42)]
    for (x0,z0),(x1,z1) in zip(out,out[1:]):
        if x0<=u<=x1: return z0+(z1-z0)*(u-x0)/(x1-x0+1e-9)
    return .42
def mkey(c,name):
    N=[-3+i*.03 for i in range(int(6.6/.03))]; top=[(u,prof(u,c)) for u in N]; n=len(N); v=[];f=[]
    for y in(-.11,.11): v+=[(u,y,-.78) for u,_ in top]+[(u,y,z) for u,z in top]
    for i in range(n-1):
        f+=[(i,i+1,n+i+1,n+i),(2*n+i+1,2*n+i,3*n+i,3*n+i+1),(n+i,n+i+1,3*n+i+1,3*n+i),(i+1,i,2*n+i,2*n+i+1)]
    f+=[(0,n,3*n,2*n),(n-1,2*n+n-1,3*n+n-1,n+n-1)]
    me=D.meshes.new(name);me.from_pydata(v,[],f);me.update(); k=obj(me,name,[KEYM])
    bw=cyl(1.35,.30,(4.75,0,-.15),'Z',KEYM,8); bw.rotation_euler=(math.pi/2,0,math.radians(0)); bw.rotation_euler=(math.pi/2,math.radians(22.5),0); act(bw); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); hl=cyl(.42,2,(5.25,0,-.15),'Z',KEYM,48); hl.rotation_euler=(math.pi/2,0,0); act(hl); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); boo(bw,hl)
    sh=box(.28,.34,1.5,(3.52,0,-.15),KEYM); fin(bw,.05); fin(sh,.04); fin(k,.012); g=box(5.6,.03,.14,(.35,-.112,-.48),STEEL)
    e=D.objects.new(name+'E',None); S.collection.objects.link(e)
    for o in(k,bw,sh,g): o.parent=e
    return e
K1=mkey(CUTS,'K1'); K2=mkey(BADC,'K2')
kp=[];dp=[];sp=[]
for i,x in enumerate(XP):
    L=KL[i]; o=cyl(.285,L-.16,(0,0,.16+(L-.16)/2),'Z',PINK,48); t=cyl(.10,.16,(0,0,.08),'Z',PINK,48,.285); act(o); t.select_set(True); bpy.ops.object.join(); o=bpy.context.object; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); fin(o,.02); o.parent=root; kp.append(o)
    d=cyl(.285,DL,(0,0,DL/2),'Z',PIND,48); act(d); bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); fin(d,.035); dp.append(d)
    cu=D.curves.new('s%d'%i,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=.034; cu.bevel_resolution=3; s_=cu.splines.new('POLY'); n=150; s_.points.add(n-1)
    for j in range(n): a=j/(n-1)*7*2*math.pi; s_.points[j].co=(.225*math.cos(a),.225*math.sin(a),j/(n-1),1)
    o=D.objects.new('sp%d'%i,cu); S.collection.objects.link(o); cu.materials.append(SPR); sp.append((o,s_)); 
    c=cyl(.33,.14,(x,0,TOP+.47),'Z',BRASS,48); fin(c,.03)
redm=[PINK.copy(),PIND.copy()]
ln=box(5.0,.03,.045,(0,-.335,R),LINE)
# lights, floor, world
w=D.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.012,.02,.045,1); w.node_tree.nodes['Background'].inputs[1].default_value=1
def area(loc,tgt,size,e,col=(1,1,1),sy=None):
    l=D.lights.new('a','AREA'); l.energy=e; l.size=size; l.color=col
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=D.objects.new('a',l); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
area((-3,-9,8),(0,0,1),5,1300,(1,.97,.92)); area((9,-5,4),(1,0,.5),3,620,(.75,.86,1)); area((-9,-2,2),(0,0,1),3,420,(.45,.65,1)); area((0,7,9),(0,0,1),7,900,(.6,.75,1),2); area((2,-7,-4),(0,0,0),5,160,(1,.75,.5))
fl=box(60,60,.1,(0,0,-2.35),mat('fl',(.015,.022,.045),0,.28))
cam=D.cameras.new('c'); cam.lens=50; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; co=D.objects.new('c',cam); S.collection.objects.link(co); S.camera=co
cam.dof.use_dof=True; cam.dof.aperture_fstop=5.6
# camera keys: t,(azimuth deg,elev deg,dist),target
CK=[(0,(62,17,31),(4.3,0,.3)),(2.3,(50,14,28),(3.4,0,.5)),(3.1,(4,9,15.5),(.1,0,1.2)),(5,(0,7,14.5),(0,0,1.2)),(5.8,(-16,13,7.6),(-.5,0,1.25)),(7.8,(-9,11,7.2),(-.3,0,1.25)),(8.6,(24,15,15),(.3,0,1.0)),(10.4,(20,13,14.5),(.3,0,1.0)),
 (11.2,(8,11,12.5),(.5,0,.9)),(13.9,(-7,9,11.5),(-.2,0,.9)),(14.7,(-3,5,9.2),(0,0,1.1)),(16.3,(2,5,8.8),(0,0,1.1)),(17.1,(27,20,16.5),(.9,0,.9)),(19.2,(31,22,17),(1.0,0,.9)),(19.7,(12,10,12.5),(.3,0,1.0)),(20.9,(4,8,9),(0,0,1.15)),(22.3,(3,7,8.7),(0,0,1.15)),(24,(62,17,31),(4.3,0,.3))]
def camat(t):
    for a,b in zip(CK,CK[1:]):
        if a[0]<=t<=b[0]:
            k=smooth((t-a[0])/(b[0]-a[0])); return [a[1][i]+(b[1][i]-a[1][i])*k for i in range(3)],Vector(a[2]).lerp(Vector(b[2]),k)
    return CK[-1][1],Vector(CK[-1][2])
def state(t):
    OUTX=6.4
    k1=OUTX-OUTX*(seg(t,10.9,13.7)); 
    if t>18.9: k1=OUTX*seg(t,18.85,19.25)*2
    k2=14-14*seg(t,19.2,20.4)
    if t>22.5: k2=14*seg(t,22.5,23.1)
    if t>22.9: k1=14-(14-OUTX)*seg(t,22.9,23.9)
    rot=0
    if 8.7<t<10.4: rot=math.sin((t-8.7)*15)*3.2*max(0,1-abs(t-9.5)/.9)
    rot+=92*seg(t,16.6,17.6)-92*seg(t,18.2,18.8)
    if 20.9<t<22.2: rot+=math.sin((t-20.9)*17)*3.2*max(0,1-abs(t-21.5)/.7)
    return k1,k2,rot
def setf(t):
    k1,k2,rot=state(t); K1.location=(k1,0,0); K2.location=(k2,0,0); r=math.radians(rot); K1.rotation_euler=(r,0,0); K2.rotation_euler=(r,0,0); root.rotation_euler=(r,0,0)
    K1.scale=(1,1,1) if k1<13.5 else (0,0,0); K2.scale=(1,1,1) if k2<13.5 else (0,0,0)
    for i,x in enumerate(XP):
        def hh(px): return max(Z0,prof(px-k1,CUTS) if k1<13 else -9,prof(px-k2,BADC) if k2<13 else -9)
        z=max(hh(x),hh(x-.07)-.03,hh(x+.07)-.03); kp[i].location=(x,0,z); dz=max(z+KL[i],R if abs(rot)>8 else -9); dp[i].location=(x,0,dz+.004); o,s_=sp[i]; o.location=(x,0,dz+DL+.03); o.scale=(1,1,TOP+.37-(dz+DL+.03))
    gl=seg(t,14.3,14.8)*(1-seg(t,16.3,16.7)); ln.scale=(gl,1,1) if gl>.01 else (0,0,0); ln.hide_render=gl<=.01; LINE.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=7*gl
    pu=.5+.5*math.sin(t*9); hi=seg(t,5.4,5.9)*(1-seg(t,7.6,8.1)); bad=seg(t,20.7,21)*(1-seg(t,22.2,22.5)); blk=seg(t,8.6,8.9)*(1-seg(t,10.1,10.4))
    for m,k in((PINK,.12*hi),(PIND,.12*hi+.5*blk*pu)): m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=k
    for o,m in((kp[2],BAD if bad>.02 else PINK),):
        o.data.materials[0]=m
    BAD.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=(1+2.5*pu)*bad
    (az,el,di),tg=camat(t); az=math.radians(az);el=math.radians(el); co.location=tg+Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),math.sin(el)))*di; q=(tg-co.location).to_track_quat('-Z','Y'); co.rotation_euler=q.to_euler(); cam.dof.focus_distance=di-.3
    cam.shift_y=.045
S.render.engine='CYCLES'; C=S.cycles; C.samples=24; C.use_denoising=True; C.denoiser='OPENIMAGEDENOISE'; C.use_adaptive_sampling=True; C.adaptive_threshold=.05; C.max_bounces=5; C.diffuse_bounces=2; C.glossy_bounces=3; C.sample_clamp_indirect=4; C.caustics_reflective=False; C.caustics_refractive=False
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.image_settings.file_format='PNG'; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.55; S.render.use_persistent_data=True; S.render.use_motion_blur=False
def render(t,path): setf(t); bpy.context.view_layer.update(); S.render.filepath=path; bpy.ops.render.render(write_still=True)
S.render.fps=30; S.frame_start=1; S.frame_end=720
def _q(sc,*a): setf((sc.frame_current-1)/30)
bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(_q); setf(0)
