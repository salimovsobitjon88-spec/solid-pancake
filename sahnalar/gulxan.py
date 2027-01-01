"""Ko'l bo'yida gulxan: erkak, iti, palatka, Somon yo'li. 1 birlik = 10 sm. Odam -Y ga (ko'lga) qaraydi, kamera orqada"""
import sys,os; SH=os.path.dirname(os.path.abspath(__file__)); R_=os.getcwd() if os.path.exists('inson.py') else SH; os.chdir(R_); sys.path[:0]=[R_,R_+'/namunalar']; sys.path.append(SH+'/vt'); sys.argv=['t']
from joy import *
from joy import _nod
from tanaq import erkin_barmoq
from odamlar import ODAM
import harakat as HR, tabiat as T, jihoz as J, effekt as EF
import ustaxona as Z
bpy.ops.wm.read_factory_settings(use_empty=True); m,O=inson(ODAM['erkak']); r=O['suyak']; r.location.z=-m['tag_z']; sc,c=yuz.studiya(720,1280,24); sc.render.fps=24
turish(r); [erkin_barmoq(r,n_,.6) for n_ in 'lr']; mimk(O,1,kulgi=.2)
TO=HR.harakat(r,'inson_asos/mocap/14_31.bvh',1,(0,0),bosh=.5,tugash=5.6,tezlik=1.1,bosh_kotar=0,nigoh='ozi',engash=(24,.5),silliq=(.12,.12,.06),oxirga=True)
sc.frame_set(TO); bpy.context.view_layer.update(); POZ={b.name:b.matrix_basis.copy() for b in r.pose.bones}; r.animation_data_clear()
for b in r.pose.bones: b.matrix_basis=POZ[b.name]; b.rotation_mode='QUATERNION'
for l in list(sc.objects):
    if l.type=='LIGHT': bpy.data.objects.remove(l)
from mathutils import Euler
def nafas(f):       # nafas va sekin bosh burilishi, 288 kadrda aylanadi
    t=2*math.pi*f/288
    for n,(x,z) in dict(spine_02=(.008*math.sin(3*t),0),spine_03=(.010*math.sin(3*t),.012*math.sin(t)),neck_01=(.02*math.sin(2*t+1),.05*math.sin(t+.6)),head=(float(os.environ.get('BOSH','-.22'))+.03*math.sin(t*2),.10*math.sin(t+.3))).items():
        b=r.pose.bones[n]; b.matrix_basis=POZ[n]@Euler((x,z if n!='head' else z,0)).to_matrix().to_4x4()
# --- yer
def yf(x,y):
    n=T.shovqin(x*.045+9,y*.045,3)[0]*.9+T.shovqin(x*.16,y*.16,5)[0]*.22; k=np.clip((-y-34+5*np.sin(x*.05))/26,0,1); k=k*k*(3-2*k); camp=np.clip((np.hypot(x+4,y+2)-16)/18,0,1); return n*camp-9.5*k+.05
ym=_ng=None
mt,t,B,L,tc,sh,ra,mr,mix=_nod('yer'); g=sh(.10,d=8); L(ra(g,(.35,(.035,.030,.016)),(.52,(.045,.060,.018)),(.7,(.030,.050,.016))),B.inputs['Base Color']); B.inputs['Roughness'].default_value=.95; sifat._bump(t,B,[(sh(.9,d=8),.5,.25)],tc)
Y=T.Yer(yf,-150,150,-75,90,420,mt)
ot=[T.ot_mesh(s,n=90,h=2.3,r=2.6,rang=((.035,.075,.015),(.12,.17,.035))) for s in range(6)]; otg=[T.ot_mesh(20+s,n=60,h=1.5,r=2.4,gul=2,rang=((.04,.08,.015),(.13,.18,.04))) for s in range(2)]
rng=np.random.default_rng(3); P_=[]
while len(P_)<7200:
    x=rng.uniform(-75,75); y=rng.uniform(-46,44); d=math.hypot(x+11,y+7)
    if d<5.6 or (abs(x)<4.6 and -7<y<2.2) or (7.4<x<12.6 and -7<y<5) or (-40<x<-19 and -24<y<-3): continue
    if rng.random()<np.clip((13-math.hypot(x+5,y+3))/13,0,.72): continue
    P_.append((x,y,Y.z(x,y)-.05))
T.sep(ot,P_[:6960],'ot',1,(.45,1.25)); T.sep(otg,P_[6960:],'otg',2,(.6,1.1))
for i,(x,y,s) in enumerate(((31,24,5),(25,31,3),(-33,27,4.5),(14,-33,3.2),(-8,-37,2.6),(36,-22,4))): o=bpy.data.objects.new('tosh',T.tosh_mesh(i,s)); sc.collection.objects.link(o); o.location=(x,y,Y.z(x,y)+s*.1)
# --- ko'l, tog', archalar
TM=dict(rang=(.10,.17,.36),boshi=900,oxiri=5200,kuch=.66,nur=.30)
bpy.ops.mesh.primitive_plane_add(size=1,location=(0,-3020,-6.3)); SV=bpy.context.object; SV.scale=(12000,6000,1); SV.name='suv'; wm=bpy.data.materials.new('suv'); wm.use_nodes=True; t=wm.node_tree; B=t.nodes['Principled BSDF']; B.inputs['Base Color'].default_value=(.008,.020,.040,1); gl_=t.nodes.new('ShaderNodeBsdfGlossy'); gl_.inputs['Roughness'].default_value=.035; gl_.inputs[0].default_value=(.82,.88,1,1); mx=t.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.80; gp=t.nodes.new('ShaderNodeNewGeometry').outputs['Position']; bu=None
for k_,(mas,ust,kuchi,tez) in enumerate((((.020,.085,1),1.0,.55,.030),((.10,.34,1),1.0,.16,.055))):
    mp=t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=mas; t.links.new(gp,mp.inputs[0]); nz=t.nodes.new('ShaderNodeTexNoise'); nz.noise_dimensions='4D'; nz.inputs['Detail'].default_value=3; t.links.new(mp.outputs[0],nz.inputs['Vector']); nz.inputs['W'].driver_add('default_value').driver.expression=f'frame*{tez}'; bn=t.nodes.new('ShaderNodeBump'); bn.inputs['Strength'].default_value=1.; bn.inputs['Distance'].default_value=kuchi; t.links.new(nz.outputs[0],bn.inputs['Height'])
    if bu: t.links.new(bu.outputs[0],bn.inputs['Normal'])
    bu=bn
t.links.new(bu.outputs[0],gl_.inputs['Normal']); t.links.new(B.outputs[0],mx.inputs[1]); t.links.new(gl_.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],t.nodes['Material Output'].inputs[0]); SV.data.materials.append(wm)
TGM=T.tog_mat('tog',(.03,.055,.03),((.07,.075,.09),(.20,.21,.25)),qor=520,ot_z=150,tm=TM,k=22.)
def tf(x,y): h=T.relyef(x*.00105+2.3,y*.00105+.4,7,9); e=np.clip((-y-3000)/1500,0,1); e=e*e*(3-2*e); return -14+np.clip(h-.25,0,9)*560*e*(.72+.5*np.clip(np.abs(x+300)/2600,0,1))
T.Yer(tf,-4200,4200,-7200,-2950,700,TGM)
def qf(x,y): k=np.clip((-y-2150+120*np.sin(x*.004+1))/350,0,1); return -12+70*k*(.5+.5*np.sin(x*.0021+2.2))+14*T.shovqin(x*.006,y*.006,4)[0]*k
qm=J.mat('qir',(.012,.022,.014),.95); T.tuman(qm,**TM); Q=T.Yer(qf,-3000,3000,-3200,-2050,300,qm)
ar=[T.archa_mesh(s,62.,TM) for s in range(4)]; A_=[]
while len(A_)<2600:
    x=rng.uniform(-1900,1900); y=rng.uniform(-2950,-2160); z=Q.z(x,y)
    if z>-6: A_.append((x,y,z-2))
T.sep(ar,A_,'archa',3,(.55,1.25))
# qishloq chiroqlari
lm=bpy.data.materials.new('chiroq'); lm.use_nodes=True; b=lm.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.55,.18,1); b.inputs['Emission Strength'].default_value=34
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=3.4); q=bpy.context.object; q.data.materials.append(lm); me=q.data; bpy.data.objects.remove(q)
for i in range(34): o=bpy.data.objects.new('ch',me); sc.collection.objects.link(o); x=rng.normal(430,190) if i<24 else rng.normal(-640,120); o.location=(x-250,-2120-rng.uniform(0,30),-2+abs(rng.normal(0,7))); o.scale=(rng.uniform(.6,1.2),)*3
# --- osmon
im=bpy.data.images.load(SH+'/osmon_tun.png'); bpy.ops.mesh.primitive_plane_add(size=1); s=bpy.context.object; W_=8200; s.scale=(W_,W_*im.size[1]/im.size[0],1); s.rotation_euler=(PI/2 if 'PI' in globals() else math.pi/2,0,math.pi); s.location=(-2250,-9000,-300+s.scale.y/2); sm_=bpy.data.materials.new('osm'); sm_.use_nodes=True; t=sm_.node_tree; t.nodes.clear(); e=t.nodes.new('ShaderNodeEmission'); i_=t.nodes.new('ShaderNodeTexImage'); i_.image=im; i_.extension='EXTEND'; t.links.new(i_.outputs[0],e.inputs[0]); e.inputs[1].default_value=1.15; t.links.new(e.outputs[0],t.nodes.new('ShaderNodeOutputMaterial').inputs[0]); s.data.materials.append(sm_)
w=sc.world; w.node_tree.nodes.clear(); bg=w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value=(.045,.085,.25,1); bg.inputs[1].default_value=.38; w.node_tree.links.new(bg.outputs[0],w.node_tree.nodes.new('ShaderNodeOutputWorld').inputs[0])
def nur(tur,loc,e,col,size=1,tgt=None,n='nur'):
    l=bpy.data.lights.new(n,tur); l.energy=e; l.color=col
    if tur=='AREA': l.size=size
    elif tur=='SUN': l.angle=size
    else: l.shadow_soft_size=size
    o=bpy.data.objects.new(n,l); sc.collection.objects.link(o); o.location=loc; o.visible_camera=False
    if tgt: o.rotation_euler=(V(tgt)-V(loc)).to_track_quat('-Z','Y').to_euler()
    return o
nur('SUN',(-3200,-9000,4300),.55,(.55,.70,1),.02,(0,0,0),'LGT_Oy'); nur('AREA',(30,60,45),16000,(.35,.50,1),50,(0,-4,4),'LGT_Kok')
# --- gulxan
FX,FY=-11.,-7.; fl=EF.olov((FX,FY,.5),4.6,10.5,False,10,.10); [setattr(n_.inputs[1],'default_value',1.9) for n_ in fl.data.materials[0].node_tree.nodes if n_.type=='MATH' and n_.operation=='POWER']; [setattr(n_.inputs[1],'default_value',.95) for n_ in fl.data.materials[0].node_tree.nodes if n_.type=='MATH' and n_.operation=='MULTIPLY' and abs(n_.inputs[1].default_value-14/4.6)<.01]; gn=bpy.data.objects['olov_nur']; gn.data.driver_remove('energy'); gn.location=(FX,FY,4.6); gn.data.shadow_soft_size=1.3; gn.data.color=(1,.40,.11)
po=yogoch('otin',((.05,.022,.010),(.12,.06,.028),(.20,.11,.055)),False,.8)
for a in range(6): an=a*1.05; p=V((FX+2.5*math.cos(an),FY+2.5*math.sin(an),.45)); q=V((FX-.5*math.cos(an),FY-.5*math.sin(an),2.9)); J.nay([p,(p+q)/2,q],.36,po,10)
for a in range(13): an=a/13*2*math.pi; o=bpy.data.objects.new('ts',T.tosh_mesh(40+a,.95,(.20,.18,.17))); sc.collection.objects.link(o); o.location=(FX+4.1*math.cos(an),FY+4.1*math.sin(an),.35); o.rotation_euler[2]=an*3
cm=bpy.data.materials.new('chog'); cm.use_nodes=True; b=cm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.02,.01,.008,1); b.inputs['Emission Color'].default_value=(1,.16,.02,1); nz=cm.node_tree.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.2; mp=cm.node_tree.nodes.new('ShaderNodeMapRange'); mp.inputs[1].default_value=.48; mp.inputs[2].default_value=.70; mp.inputs[4].default_value=22; cm.node_tree.links.new(nz.outputs[0],mp.inputs[0]); cm.node_tree.links.new(mp.outputs[0],b.inputs['Emission Strength'])
for a in range(22): o=bpy.data.objects.new('ck',T.tosh_mesh(70+a%5,.5)); o.data=o.data.copy(); o.data.materials.clear(); o.data.materials.append(cm); sc.collection.objects.link(o); q=rng.uniform(0,2.3); an=rng.uniform(0,6.3); o.location=(FX+q*math.cos(an),FY+q*math.sin(an),.35)
UC=[]; um=bpy.data.materials.new('uch'); um.use_nodes=True; b=um.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.35,.06,1); b.inputs['Emission Strength'].default_value=9
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=.07); q=bpy.context.object; q.data.materials.append(um); me=q.data; bpy.data.objects.remove(q)
for i in range(46): o=bpy.data.objects.new('uq',me); sc.collection.objects.link(o); UC.append((o,rng.random(),rng.normal(0,1),rng.normal(0,1),rng.choice((3,4,5)),rng.uniform(0,6)))
# --- to'nka (o'rindiq)
PB=wood_=yogoch('postloq',((.06,.035,.022),(.12,.075,.045),(.19,.125,.08)),False,.9); lg=J.nay([(-6.3,1.0,2.2),(-2,1.25,2.3),(3,1.15,2.3),(7.2,.8,2.15)],[2.25,2.2,2.3,2.35],PB,40); lg.name='tonka'
# --- palatka (A shakl, ichidan yoritilgan)
pm=bpy.data.materials.new('palatka'); pm.use_nodes=True; t=pm.node_tree; B=t.nodes['Principled BSDF']; B.inputs['Base Color'].default_value=(.62,.30,.07,1); B.inputs['Roughness'].default_value=.85; tl=t.nodes.new('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value=(.95,.50,.14,1); mx=t.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.5; t.links.new(B.outputs[0],mx.inputs[1]); t.links.new(tl.outputs[0],mx.inputs[2]); t.links.new(mx.outputs[0],t.nodes['Material Output'].inputs[0])
def qiya(a,b,c_,d,n=26,sal=.9):   # osilgan mato: a,b pastda, c,d tepada
    vs=[];fs=[]
    for i in range(n+1):
        for j in range(n+1):
            u,v=i/n,j/n; p=(V(a)*(1-u)+V(b)*u)*(1-v)+(V(c_)*(1-u)+V(d)*u)*v; p.z-=sal*math.sin(math.pi*u)*math.sin(math.pi*v)*.9+.10*math.sin(u*21+v*5)*math.sin(math.pi*v); vs.append(p)
    fs=[(i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1) for i in range(n) for j in range(n)]; o=J.obj('pl',vs,fs,pm,True); return o
TX,TY=-25.,-20.; L_,E_,H_=11.5,8.5,14.; rz=math.radians(62); Rz=M.Rotation(rz,4,'Z'); tp=lambda x,y,z:V((TX,TY,0))+(Rz@V((x,y,z)))
qiya(tp(-L_,-E_,0),tp(L_,-E_,0),tp(-L_*.92,0,H_),tp(L_*.92,0,H_)); qiya(tp(L_,E_,0),tp(-L_,E_,0),tp(L_*.92,0,H_),tp(-L_*.92,0,H_)); qiya(tp(-L_,-E_,0),tp(-L_,E_,0),tp(-L_*.92,0,H_),tp(-L_*.92,.01,H_),sal=.2)
qiya(tp(L_+.1,-E_,0),tp(L_+1.0,-3.6,0),tp(L_*.92,0,H_),tp(L_*.92,.01,H_),sal=.1); qiya(tp(L_+1.0,3.6,0),tp(L_+.1,E_,0),tp(L_*.92,0,H_),tp(L_*.92,.01,H_),sal=.1)
J.nay([tp(-L_*.94,0,H_+.05),tp(L_*.94,0,H_+.05)],.16,po,8); nur('POINT',tp(-2,0,6.5),2600,(1,.62,.28),.8,None,'LGT_Palatka')
pol=J.quti(23,16.6,.9,tp(0,0,.45),J.mat('pol',(.16,.10,.06),.9),.2); pol.rotation_euler[2]=rz; bm_=J.mat('korpa',(.10,.16,.30),.9); o=J.quti(18,9,1.6,tp(1,-1,1.6),bm_,.7); o.rotation_euler[2]=rz
# --- daraxt (MifBlender)
old=set(bpy.data.objects); Z.mif('build_tree',name='D1',preset='broadleafRound',height=11,leafCount=26000,seed=5); nw=[o for o in bpy.data.objects if o not in old]; TRE=bpy.data.objects.new('daraxt',None); sc.collection.objects.link(TRE)
for o in nw:
    if o.parent is None: o.parent=TRE
    print('DARAXT',o.name,o.type,[round(x,2) for x in o.dimensions],[x.name for x in o.data.materials] if o.type=='MESH' else '')
lg.data.materials.clear(); lg.data.materials.append(bpy.data.materials['D1_Bark']); TRE.scale=(10,10,10); TRE.location=(18.5,1,Y.z(18.5,1)-.6)
# --- shoxga osilgan chiroq
LX,LY,LZ=9.0,7.,24.5; fb=bpy.data.materials.new('fonar'); fb.use_nodes=True; b=fb.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.50,.15,1); b.inputs['Emission Strength'].default_value=14
mtl=J.mat('temir',(.03,.028,.025),.45); EL=bpy.data.objects.new('fonar',None); sc.collection.objects.link(EL); EL.location=(LX,LY,LZ+3.4); fo=[]
def sil(r1,r2,h,z,mt): bpy.ops.mesh.primitive_cone_add(vertices=32,radius1=r1,radius2=r2,depth=h,location=(0,0,z)); o=bpy.context.object; o.data.materials.append(mt); o.parent=EL; bpy.ops.object.shade_smooth_by_angle(); return o
sil(.52,.52,1.3,-3.4,fb); sil(.80,.80,.22,-4.2,mtl); sil(.82,.25,.55,-2.45,mtl); sil(.05,.05,30.,12.,mtl)
for a in range(4): o=sil(.045,.045,1.6,-3.4,mtl); o.location.x,o.location.y=.66*math.cos(a*1.57),.66*math.sin(a*1.57)
ln_=nur('POINT',(LX,LY,LZ-.2),21000,(1,.55,.22),.6,None,'LGT_Fonar')
for o in EL.children: o.visible_shadow=False
# --- it
with bpy.data.libraries.load('modellar/it.blend') as (a_,b_): b_.objects=a_.objects; b_.actions=a_.actions
for o in b_.objects: sc.collection.objects.link(o)
IT=next(o for o in b_.objects if o.name.startswith('ILDIZ')); IA=next(o for o in b_.objects if o.type=='ARMATURE'); print('IT',IT.scale[:],IA.scale[:],[a.name for a in b_.actions],IA.animation_data and IA.animation_data.action)
IT.location=(9.9,-1.5,Y.z(9.9,-1.5)-.1); IT.scale=(7.0,)*3; IT.rotation_euler[2]=float(os.environ.get('ITB','0'))
sc.frame_set(200); bpy.context.view_layer.update(); IP={b.name:b.matrix.copy() for b in IA.pose.bones}; IBS={b.name:b.matrix_basis.copy() for b in IA.pose.bones}; IA.animation_data_clear()
for b in IA.pose.bones: b.rotation_mode='QUATERNION'; b.matrix_basis=IBS[b.name]
bpy.context.view_layer.update(); ZM=max(IA.pose.bones,key=lambda b:(IA.matrix_world@b.head).z); ZN=ZM
while ZN.parent and (IA.matrix_world@ZN.parent.head).z>(IA.matrix_world@ZM.head).z*.80: ZN=ZN.parent
print('IT BOSHI',ZM.name,ZN.name)
def har(s_,*_):
    f=s_.frame_current-1; nafas(f); tt=f/24; gn.data.energy=15500*(1+.10*math.sin(tt*7.1)+.07*math.sin(tt*16.3+1)+.05*math.sin(tt*29))
    gn.location=(FX+.25*math.sin(tt*9),FY+.25*math.cos(tt*7.7),4.6+.3*math.sin(tt*12)); TRE.rotation_euler=(.0025*math.sin(2*math.pi*f/144),.003*math.sin(2*math.pi*f/96+1),0)
    k_=2*math.pi*f/288; ZN.matrix_basis=IBS[ZN.name]@Euler((.07*math.sin(2*k_),.10*math.sin(k_+1),.16*math.sin(k_+2))).to_matrix().to_4x4()
    for o,p,a,b,n,w_ in UC: u=(p+tt*n/12*1.)%1; o.location=(FX+a*1.0+5*u*math.sin(u*4+w_),FY+b*1.0+3*u*math.cos(u*5+w_),4+30*u); o.scale=(max(.05,1.0-u*.9),)*3
    k=2*math.pi*f/288; a=V((9.5+.8*math.sin(k),47-1.2*math.cos(k),14.6)); g=V((-3.5,-10,15.6)); c.location=a; c.rotation_euler=(g-a).to_track_quat('-Z','Y').to_euler()
c.data.sensor_fit='VERTICAL'; c.data.sensor_height=36; c.data.lens=35; c.data.clip_end=30000; c.data.dof.use_dof=True; c.data.dof.focus_distance=46; c.data.dof.aperture_fstop=.55
bpy.app.handlers.frame_change_pre.clear(); bpy.app.handlers.frame_change_pre.append(har)
sc.cycles.max_bounces=6; sc.cycles.diffuse_bounces=3; sc.cycles.glossy_bounces=3; sc.cycles.transparent_max_bounces=10; sc.cycles.volume_bounces=0; sc.cycles.sample_clamp_indirect=4; sc.view_settings.look='AgX - Medium High Contrast'; sc.view_settings.exposure=.62; sc.view_settings.use_white_balance=False; sc.render.use_persistent_data=True
sc.frame_start=1; sc.frame_end=312; sc.frame_set(1)

bpy.context.view_layer.update()
for o in b_.objects: print('ITOB',o.name,o.hide_render,o.hide_viewport,[round(x,1) for x in o.matrix_world.translation],[[round(x,1) for x in (o.matrix_world@V(c_))] for c_ in (o.bound_box[0],o.bound_box[6])] if o.type=='MESH' else '',[(m_.type,m_.show_render) for m_ in o.modifiers])
