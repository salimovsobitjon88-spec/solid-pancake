import bpy, numpy as np, bmesh
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath='/home/claude/work/glb/bobo.glb')
O=bpy.data.objects; o=O['Soqol2']; me=o.data; M=o.matrix_world
V=np.array([tuple(M@v.co) for v in me.vertices])
F=[list(p.vertices) for p in me.polygons]
keys={}
for kb in me.shape_keys.key_blocks[1:]:
    keys[kb.name]=np.array([tuple(M@d.co) for d in kb.data])
# islands and roots: root = vertex closest to bobo Teri surface
from mathutils import kdtree
T=O['Teri']; tv=[T.matrix_world@v.co for v in T.data.vertices]
kd=kdtree.KDTree(len(tv))
for i,p in enumerate(tv): kd.insert(p,i)
kd.balance()
bm=bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table()
isl=np.zeros(len(V),dtype=np.int32)-1; n=0
for v in bm.verts:
    if isl[v.index]>=0: continue
    st=[v]
    while st:
        x=st.pop()
        if isl[x.index]>=0: continue
        isl[x.index]=n; st+=[e.other_vert(x) for e in x.link_edges]
    n+=1
root=np.zeros(n,dtype=np.int32); best=np.full(n,1e9)
from mathutils import Vector
for i,p in enumerate(V):
    d=kd.find(Vector(p))[2]
    if d<best[isl[i]]: best[isl[i]]=d; root[isl[i]]=i
print(me.color_attributes.keys(), [ (a.name,a.domain,a.data_type) for a in me.color_attributes])
fl=np.array([len(f) for f in F]); 
np.savez('/home/claude/work/beard.npz',V=V,F=np.array(F,dtype=np.int32) if len(set(fl))==1 else np.array(F,dtype=object),isl=isl,root=root,**{'k_'+k:v for k,v in keys.items()})
print('n strands',n,'face sizes',set(fl))
