import bpy,sys,math,mathutils
args=sys.argv[sys.argv.index('--')+1:]
src,out=args[0],args[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
sc=bpy.context.scene
for o in list(bpy.data.objects):
    if o.name.startswith('Icosphere'): bpy.data.objects.remove(o)
for m in bpy.data.materials:
    if m.node_tree:
        b=[n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED']
        if not b: continue
        b=b[0]
        if m.name.endswith('soch'): b.inputs['Roughness'].default_value=0.62; b.inputs['Specular IOR Level'].default_value=0.25
        if m.name.endswith('koz'):
            tx=[n for n in m.node_tree.nodes if n.type=='TEX_IMAGE'][0]
            mx=m.node_tree.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs['Factor'].default_value=1
            m.node_tree.links.new(tx.outputs[0],mx.inputs[6]); mx.inputs[7].default_value=(0.27,0.28,0.22,1)
            m.node_tree.links.new(mx.outputs[2],b.inputs['Base Color'])
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
arm.animation_data and setattr(arm.animation_data,'action',bpy.data.actions.get('turish'))
sc.frame_set(1)
dg=bpy.context.evaluated_depsgraph_get()
mn=[1e9]*3;mx=[-1e9]*3
for o in bpy.data.objects:
    if o.type=='MESH':
        e=o.evaluated_get(dg)
        for v in e.to_mesh().vertices:
            w=e.matrix_world@v.co
            for i in range(3): mn[i]=min(mn[i],w[i]);mx[i]=max(mx[i],w[i])
        e.to_mesh_clear()
print('BBOX',[round(x,3) for x in mn],[round(x,3) for x in mx])
H=mx[2]
def cam(name,loc,look,lens):
    c=bpy.data.cameras.new(name);c.lens=lens;o=bpy.data.objects.new(name,c);sc.collection.objects.link(o);o.location=loc
    d=mathutils.Vector(look)-mathutils.Vector(loc);o.rotation_euler=d.to_track_quat('-Z','Y').to_euler();return o
def light(t,loc,e,size=1):
    l=bpy.data.lights.new('L',t);l.energy=e
    if t=='AREA': l.size=size
    o=bpy.data.objects.new('L',l);sc.collection.objects.link(o);o.location=loc
    d=mathutils.Vector((0,0,H*0.6))-mathutils.Vector(loc);o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
light('AREA',(2.5,-3,3),900,3);light('AREA',(-3,-1.5,2),350,3);light('AREA',(0,3,3),600,2)
w=bpy.data.worlds.new('W');sc.world=w;w.use_nodes=True;w.node_tree.nodes['Background'].inputs[0].default_value=(0.18,0.19,0.21,1);w.node_tree.nodes['Background'].inputs[1].default_value=0.6
sc.render.engine='CYCLES';sc.cycles.samples=int(args[3]) if len(args)>3 else 48;sc.cycles.use_denoising=True
sc.render.resolution_x=900;sc.render.resolution_y=1200
views=args[2].split(',')
# glTF from three: front is -Y in blender? figure: character faces +Z in three => -Y in Blender
for v in views:
    if v=='old': c=cam('c',(0,-4.2*H/1.8,H*0.55),(0,0,H*0.5),50)
    elif v=='yon': c=cam('c',(4.2*H/1.8,-0.2,H*0.55),(0,0,H*0.5),50)
    elif v=='yuz': c=cam('c',(0.25,-1.0*H/1.8,H*0.93),(0,0,H*0.91),85)
    elif v=='orqa': c=cam('c',(0.8,4.0*H/1.8,H*0.6),(0,0,H*0.5),50)
    sc.camera=c
    sc.render.filepath=f"{out}_{v}.png";bpy.ops.render.render(write_still=True)
