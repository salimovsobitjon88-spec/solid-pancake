"""Mashina bo'yog'i (dars 54495): metall zarralar + lok qatlami + chetda to'qlashish"""
import bpy, sys
def boyoq_m(nom, rang, zarra=260., kuch=.28):
    m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; N, L = t.nodes.new, t.links.new
    c = N('ShaderNodeTexCoord'); v = N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = zarra; L(c.outputs['Object'], v.inputs['Vector'])                            # har katak = bitta zarra, normali biroz boshqacha
    nm = N('ShaderNodeNormalMap'); nm.space = 'TANGENT'; a = N('ShaderNodeMix'); a.data_type = 'RGBA'; a.inputs[0].default_value = kuch; a.inputs[6].default_value = (.5, .5, 1, 1); L(v.outputs['Color'], a.inputs[7]); L(a.outputs[2], nm.inputs['Color']); L(nm.outputs[0], b.inputs['Normal'])
    lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value = (*rang, 1); x.inputs[7].default_value = (*[q * .25 for q in rang], 1); L(lw.outputs['Facing'], x.inputs[0]); L(x.outputs[2], b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = .75; b.inputs['Roughness'].default_value = .32; b.inputs['Coat Weight'].default_value = 1; b.inputs['Coat Roughness'].default_value = .02; g = N('ShaderNodeNewGeometry'); L(g.outputs['Normal'], b.inputs['Coat Normal']); return m
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    for i, r in enumerate(((.35, .01, .012), (.02, .06, .18), (.22, .23, .24))):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=1, location=(i * 2.3 - 2.3, 0, 1)); o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(boyoq_m('b%d' % i, r))
    bpy.ops.mesh.primitive_plane_add(size=60); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; e = w.node_tree.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(sys.argv[1]); w.node_tree.links.new(e.outputs[0], w.node_tree.nodes['Background'].inputs[0])
    c = bpy.data.cameras.new('c'); q = bpy.data.objects.new('c', c); sc.collection.objects.link(q); sc.camera = q; q.location = (0, -9, 2.2); q.rotation_euler = (1.45, 0, 0); c.lens = 45; sc.render.engine = 'CYCLES'; sc.cycles.samples = 32; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y = 900, 420; sc.render.filepath = '/tmp/lok.png'; bpy.ops.render.render(write_still=True)
