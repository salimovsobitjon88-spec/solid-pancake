"""Piyoda pishirish: haqiqiy odam modeli bitta qadam davrida (24 holat) yengil meshga aylanadi -> piyoda_KIM.npz. python3 piyoda_yasash.py KIM"""
import sys,os;sys.path[:0]=['/home/claude/bola','/home/claude/blender-server','/home/claude/yuz'];os.chdir('/home/claude/blender-server');KIM=sys.argv[1];sys.argv=['t']
from joy import *
from p1 import ODAM
import harakat as HR, numpy as np
from tanaq import erkin_barmoq
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes
bpy.ops.wm.read_factory_settings(use_empty=True);m,O=inson(ODAM[KIM]);r=O['suyak'];r.location.z-=m['tag_z'];sc=bpy.context.scene;sc.render.fps=24
turish(r);[erkin_barmoq(r,n_,.35) for n_ in 'lr'];BV=next(p for p in('inson_asos/mocap/02_01.bvh','/home/claude/real/mocap/b/02_01.bvh') if os.path.exists(p))
TO=HR.harakat(r,BV,1,(0,0),yon=0,tezlik=1.,bosh=.1,uzun=4.5,simm=True,tizza=9,qol=(19,.55,2.5))
[mimk(O,f_,kulgi=.12) for f_ in (1,110)];B=lambda n,f:(sc.frame_set(int(f),subframe=f%1),np.array(r.matrix_world@r.pose.bones[n].matrix))[1]
F=np.arange(20,95);y=np.array([(B('foot_l',int(f))-B('pelvis',int(f)))[1,3] for f in F]);y-=y.mean();t=np.arange(18,40,.05);T=t[np.argmin([np.mean((np.interp(np.arange(0,30)+k,np.arange(len(y)),y)-y[:30])**2) for k in t])]
tez=np.linalg.norm((B('pelvis',20+2*T)-B('pelvis',20.))[:2,3])/(2*T)*24/10;print('davr kadr',T,'tezlik m/s',tez,'yonalish',(B('pelvis',20+T)-B('pelvis',20.))[:3,3].round(2))
def rasm(ma):                                       # asosiy rangga ulangan rasm
    q=next((n for n in ma.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
    if not q:return None,(.3,.3,.3)
    s=q.inputs['Base Color'];nav=[l.from_node for l in s.links];kor=set()
    while nav:
        n=nav.pop(0)
        if n in kor:continue
        kor.add(n)
        if n.type=='TEX_IMAGE' and n.image and 'norm' not in n.image.name.lower():return n.image,None
        nav+=[l.from_node for i in n.inputs for l in i.links]
    return None,tuple(s.default_value)[:3]
Q=[('teri','tana',9500),('poy','shoes',1100),('koz','high-poly',1600),('qosh','eyebrow',200)];ks=[]
for o in bpy.data.objects:
    if o.type!='MESH' or any(k in o.name for k in('teeth','tongue','eyelash')) or o.hide_render or not o.material_slots:continue
    k=next(((a,c) for a,b,c in Q if b in o.name),('kiyim',7000));ks.append((o,*k))
f0=20.;fz=[f0+T*i/24 for i in range(24)];V_=[[] for _ in fz];TRI=[];COL=[];MAT=[];n=0;REJ=[]
sc.frame_set(int(f0),subframe=0);dg=bpy.context.evaluated_depsgraph_get()
for o,tur,mx in ks:
    e=o.evaluated_get(dg);me=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=True,depsgraph=dg);P=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',P);P=P.reshape(-1,3)
    L=np.empty(len(me.loops),'i4');me.loops.foreach_get('vertex_index',L);uv=np.zeros((len(P),2),'f4')
    if me.uv_layers:u=np.empty(len(L)*2,'f4');me.uv_layers.active.uv.foreach_get('vector',u);uv[L]=u.reshape(-1,2)
    im,c=rasm(o.material_slots[0].material)
    if im:
        w,h=im.size;px=np.empty(w*h*4,'f4');im.pixels.foreach_get(px);px=px.reshape(h,w,4);C=px[np.clip((uv[:,1]%1*h).astype(int),0,h-1),np.clip((uv[:,0]%1*w).astype(int),0,w-1)][:,:3]
        C=np.where(C<=.04045,C/12.92,((C+.055)/1.055)**2.4) if im.colorspace_settings.name=='sRGB' else C
    else:C=np.tile(np.array(c,'f4'),(len(P),1))
    if tur=='teri':C=C*np.array(ODAM[KIM].get('tteri',(1,1,1)))
    q=bpy.data.objects.new('q',me);sc.collection.objects.link(q);ich=np.zeros(len(P),bool)
    if tur=='teri':                                 # og'iz va burun ichi (tashqaridan ko'rinmaydigan teri) o'chiriladi, bosh batafsilroq qoladi
        import bmesh;from mathutils.bvhtree import BVHTree
        N=np.empty(len(P)*3,'f4');me.vertices.foreach_get('normal',N);N=N.reshape(-1,3);bv=BVHTree.FromPolygons(P.tolist(),[tuple(p.vertices) for p in me.polygons]);hz=np.array(r.matrix_world@r.pose.bones['head'].matrix)[2,3];yo=[V(x) for x in np.array([(a,b,c_) for a in(-.6,-.3,0,.3,.6) for b in(-1,-.6) for c_ in(-.4,0,.4)])]
        for i in np.where(P[:,2]>hz-.6)[0]:
            p=V(P[i])+V(N[i])*.012;oc=sum(bv.ray_cast(p,d_.normalized(),3.)[0] is None for d_ in yo if d_.dot(V(N[i]))>-.2);ich[i]=(oc==0) and P[i,1]<P[P[:,2]>hz,1].mean()-.15
        vg=q.vertex_groups.new(name='b');[vg.add([int(i)],float(w),'REPLACE') for i,w in enumerate(np.where(P[:,2]>hz-.2,1.,.0)) if w>0]
        bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[bm.verts[int(i)] for i in np.where(ich)[0]],context='VERTS');bm.to_mesh(me);bm.free();print('ichki teri',ich.sum())
    nt=sum(len(p.vertices)-2 for p in me.polygons);d=q.modifiers.new('d','DECIMATE');d.ratio=min(1,mx/nt);d.use_collapse_triangulate=True;dg=bpy.context.evaluated_depsgraph_get();m2=q.evaluated_get(dg).data;p2=np.empty(len(m2.vertices)*3,'f4');m2.vertices.foreach_get('co',p2);ti=np.where(~ich)[0];ix=ti[cKDTree(P[ti]).query(p2.reshape(-1,3))[1]];tr=np.array([tuple(p.vertices) for p in m2.polygons if len(p.vertices)==3]);print(o.name,tur,len(P),'->',len(ix),len(tr),'rang',C[ix].mean(0).round(3),bool(im))
    TRI.append(tr+n);COL.append(C[ix]);MAT+=[dict(teri=0,kiyim=1,poy=2,koz=2,qosh=3)[tur]]*len(tr);REJ.append((o,ix));n+=len(ix);bpy.data.objects.remove(q)
# soch: tola nuqtalaridan bir butun qobiq
so=bpy.data.objects['sochlar'];sc.frame_set(int(f0));dg=bpy.context.evaluated_depsgraph_get();e=so.evaluated_get(dg);cd=e.data;pp=np.empty(len(cd.points)*3,'f4');cd.points.foreach_get('position',pp);mw=np.array(e.matrix_world);pp=pp.reshape(-1,3)[::9]@mw[:3,:3].T+mw[:3,3]
hd0=np.array(r.matrix_world@r.pose.bones['head'].matrix);print('soch',pp.min(0).round(2),pp.max(0).round(2),'bosh',hd0[:3,3].round(2))
a,b=pp.min(0)-.5,pp.max(0)+.5;g=[np.arange(a[i],b[i],.11) for i in range(3)];G=np.stack(np.meshgrid(*g,indexing='ij'),-1);D,_=cKDTree(pp).query(G.reshape(-1,3),k=6);D=D.mean(1).reshape(G.shape[:3]);from scipy.ndimage import gaussian_filter;hv,hf,_,_=marching_cubes(gaussian_filter(D,.8),.15);hv=hv*.11+a
me=bpy.data.meshes.new('s');me.from_pydata(hv.tolist(),[],hf[:,::-1].tolist());q=bpy.data.objects.new('q',me);sc.collection.objects.link(q);d=q.modifiers.new('d','DECIMATE');d.ratio=min(1,3200/len(hf));dg=bpy.context.evaluated_depsgraph_get();m2=q.evaluated_get(dg).data;hv=np.array([v.co for v in m2.vertices]);tr=np.array([tuple(p.vertices) for p in m2.polygons if len(p.vertices)==3]);bpy.data.objects.remove(q)
mel=ODAM[KIM].get('mel',.5);sc_=np.array((.55,.36,.17))*(1-mel)**1.3+np.array((.012,.008,.006));sc_=np.array(ODAM[KIM]['oq']) *.8 if 'oq' in ODAM[KIM] else sc_;hc=np.tile(sc_,(len(hv),1))*np.random.default_rng(1).uniform(.7,1.25,(len(hv),1));TRI.append(tr+n);COL.append(hc);MAT+=[3]*len(tr);n+=len(hv)
for i,f in enumerate(fz):
    sc.frame_set(int(f),subframe=f%1);dg=bpy.context.evaluated_depsgraph_get();pel=np.array(r.matrix_world@r.pose.bones['pelvis'].matrix)[:3,3]
    for o,ix in REJ:
        e=o.evaluated_get(dg);me=e.data;p=np.empty(len(me.vertices)*3,'f4');me.vertices.foreach_get('co',p);mw=np.array(e.matrix_world);V_[i].append(p.reshape(-1,3)[ix]@mw[:3,:3].T+mw[:3,3])
    h=np.array(r.matrix_world@r.pose.bones['head'].matrix)@np.linalg.inv(hd0);V_[i].append(hv@h[:3,:3].T+h[:3,3]);V_[i]=np.concatenate(V_[i]);V_[i][:,1]-=(-tez*10/24)*(f-f0);
V_=np.array(V_)/10;OF=[V_[:,:,1].mean()];V_[:,:,1]-=V_[:,:,1].mean();OX=V_[:,:,0].mean();V_[:,:,0]-=OX;print('oyoq osti',V_[:,:,2].min(1).round(3),'boy',V_[:,:,2].max().round(2));OF+=[np.median(V_[:,:,2].min(1))];V_[:,:,2]-=OF[1]
# haqiqiy soch tolalari: bosh bilan birga qattiq yuradi -> soch_KIM.npz (tola nuqtalari 0-holatda + 24 ta bosh matritsasi)
if 1:
    sc.frame_set(int(f0));dg=bpy.context.evaluated_depsgraph_get();e=so.evaluated_get(dg);cd=e.data;NC=len(cd.curves);K=len(cd.points)//NC;q_=np.empty(NC*K*3,'f4');cd.points.foreach_get('position',q_);mw=np.array(e.matrix_world);ra=np.empty(NC*K,'f4');cd.attributes['radius'].data.foreach_get('value',ra);q_=(q_.reshape(-1,3)@mw[:3,:3].T+mw[:3,3]).reshape(NC,K,3);ra=ra.reshape(NC,K)
    n_=min(NC,14000);w=np.random.default_rng(3).choice(NC,n_,False);k_=np.linspace(0,K-1,7).round().astype(int);q_=q_[w][:,k_]/10;ra=ra[w][:,k_]/10*np.sqrt(NC/n_)*1.15;of=np.array((OX,OF[0],OF[1]));M=[]
    for i,f in enumerate(fz):
        sc.frame_set(int(f),subframe=f%1);h=np.array(r.matrix_world@r.pose.bones['head'].matrix)@np.linalg.inv(hd0);h[:3,3]/=10;h[1,3]+=tez*(f-f0)/24;M.append(h)
    M=np.array(M);M[:,:3,3]-=of;kz=q_.reshape(-1,3).mean(0);M[:,:3,3]+=M[:,:3,:3]@kz;q_=q_-kz
    np.savez_compressed(f'/home/claude/shahar/soch_{KIM}.npz',p=(q_*2e4).round().astype('i2'),r=(ra*1e7).round().clip(0,65535).astype('u2'),M=M.astype('f4'),mel=ODAM[KIM].get('mel',.5),qiz=ODAM[KIM].get('qiz',.35),oq=np.array(ODAM[KIM].get('oq',(0,0,0)),'f4'));print('SOCH',KIM,NC,K,'radius mm',ra.mean()*1000,os.path.getsize(f'/home/claude/shahar/soch_{KIM}.npz')//1024,'KB')
if not os.environ.get('SOCH'):np.savez_compressed(f'/home/claude/shahar/piyoda_{KIM}.npz',v=(V_*10000).round().astype('i2'),f=np.concatenate(TRI).astype('u2'),c=np.concatenate(COL).clip(0,1).astype('f2'),m=np.array(MAT,'u1'),davr=T/24,tez=tez);print(KIM,n,len(MAT),os.path.getsize(f'/home/claude/shahar/piyoda_{KIM}.npz')//1024,'KB')
