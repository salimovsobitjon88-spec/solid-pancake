import bpy, math
from mathutils import Vector
S = bpy.context.scene; S.render.resolution_x, S.render.resolution_y = 1080, 1920; S.render.fps = 24; S.frame_start, S.frame_end = 1, 24
def mat(n, c):
    m = bpy.data.materials.new(n); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*c, 1); return m
bpy.ops.mesh.primitive_plane_add(size=40); bpy.context.object.data.materials.append(mat('yer', (.35, .6, .3)))
bpy.ops.mesh.primitive_uv_sphere_add(radius=.5, segments=48, ring_count=24); o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(mat('koptok', (.1, .3, .8)))
for f in range(1, 25): o.location = ((f - 12) * .12, 0, .5 + 2 * abs(math.sin(f / 24 * 2 * math.pi))); o.keyframe_insert('location', frame=f)
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .7, 1, 1)
l = bpy.data.objects.new('q', bpy.data.lights.new('q', 'SUN')); l.data.energy = 3; l.rotation_euler = (.7, .2, .4); S.collection.objects.link(l)
c = bpy.data.objects.new('k', bpy.data.cameras.new('k')); c.location = (0, -9, 2.2); c.rotation_euler = (Vector((0, 0, 1.4)) - c.location).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(c); S.camera = c; c.location.x = 3; c.rotation_euler = (Vector((0, 0, 1.2)) - c.location).to_track_quat("-Z", "Y").to_euler()
