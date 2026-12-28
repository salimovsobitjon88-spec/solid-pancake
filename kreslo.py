"""Charm kreslo (dars 52168): sodda qobiq, choklar mahkamlanadi, mato ichidan bosim bilan shishadi -> yumshoq bo'rtma va ajinlar. O'lcham metrda * k"""
import bpy, math, numpy as np
from mathutils import Vector as V
def _prof(t):                                      # yon ko'rinish: o'rindiq old chetidan suyanchiq tepasigacha (y, z)
    P = np.array([(-.40, .40), (-.36, .455), (-.18, .45), (.05, .42), (.19, .44), (.27, .56), (.33, .76), (.39, .96), (.41, 1.02)]); s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s /= s[-1]
    from numpy import interp as I; w = np.array([I(np.clip(t + d, 0, 1), s, P[:, k]) for k in (0, 1) for d in (-.05, -.025, 0, .025, .05)]).reshape(2, 5).mean(1); return w
def charm(nom='charm', rang=(.045, .022, .013)):
    m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; N, L = t.nodes.new, t.links.new; B = t.nodes['Principled BSDF']; g = N('ShaderNodeTexCoord')
    def nz(s, d): n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = s; n.inputs['Detail'].default_value = d; L(g.outputs['Object'], n.inputs['Vector']); return n.outputs[0]
    vo = N('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 210; L(g.outputs['Object'], vo.inputs['Vector']); a = nz(4, 6); r = N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .35; r.color_ramp.elements[1].position = .7; r.color_ramp.elements[0].color = (*[c * .7 for c in rang], 1); r.color_ramp.elements[1].color = (*[c * 1.7 for c in rang], 1); L(a, r.inputs[0]); L(r.outputs[0], B.inputs['Base Color'])
    q = N('ShaderNodeMapRange'); q.inputs[3].default_value = .30; q.inputs[4].default_value = .56; L(nz(9, 5), q.inputs[0]); L(q.outputs[0], B.inputs['Roughness']); b = N('ShaderNodeBump'); b.inputs['Strength'].default_value = .22; b.inputs['Distance'].default_value = .0012; L(vo.outputs[0], b.inputs['Height']); L(b.outputs[0], B.inputs['Normal']); return m
def kreslo(joy=(0, 0, 0), bur=0., k=1., rang=(.045, .022, .013), bosim=9., kadr=34, nx=72, ny=104, W=.62):
    sc = bpy.context.scene; f0 = sc.frame_current; vs, pin = [], []; Ch = [.415, .60, .775]                                       # ko'ndalang choklar (0..1)
    for j in range(ny + 1):
        t = j / ny; y, z = _prof(t); e = max(0, 1 - abs((t - .5) / .5) ** 7) ** .5
        for i in range(nx + 1):
            u = 2 * i / nx - 1; w = W / 2 * (.62 + .38 * e) * (1 - .13 * max(0, t - .45) / .55); eg = abs(u) ** 2.6 * .11 * min(1, 1.25 * e) ** 2 * min(1, max(0, (1 - t) / .22)) ** .6; ty = _prof(min(1, t + .02)) - _prof(max(0, t - .02)); ty /= np.hypot(*ty)
            vs.append((u * w, y - ty[1] * eg, z + ty[0] * eg)); c = (min(abs(t - s) for s in Ch) * ny < .6 and abs(u) < .70) or (.415 < t < .93 and min(abs(u - s) for s in (-.24, .24)) * nx / 2 < .6) or (.05 < t < .95 and abs(abs(u) - .70) * nx / 2 < .6); pin.append(1. if c or i in (0, nx) or j in (0, ny) else 0.)
    n = nx + 1; fs = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(ny) for i in range(nx)]
    me = bpy.data.meshes.new('kreslo'); me.from_pydata(vs, [], fs); o = bpy.data.objects.new('kreslo', me); sc.collection.objects.link(o); g = o.vertex_groups.new(name='chok'); [g.add([i], 1., 'REPLACE') for i, p in enumerate(pin) if p]
    c = o.modifiers.new('c', 'CLOTH'); s = c.settings; s.vertex_group_mass = 'chok'; s.use_pressure = True; s.uniform_pressure_force = bosim; s.quality = 8; s.mass = .25; s.tension_stiffness = s.compression_stiffness = 12; s.shear_stiffness = 4; s.bending_stiffness = 1.6; s.shrink_min = -.035; s.effector_weights.gravity = 0; c.point_cache.frame_start = 1; c.point_cache.frame_end = kadr
    for f in range(1, kadr + 1): sc.frame_set(f); bpy.context.view_layer.update()
    ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); X = np.empty(len(vs) * 3); ev.data.vertices.foreach_get('co', X); o.modifiers.clear(); me.vertices.foreach_set('co', X); sc.frame_set(f0); print('shishish', round(float(np.abs(X.reshape(-1, 3) - np.array(vs)).max()), 3))
    sd = o.modifiers.new('s', 'SOLIDIFY'); sd.thickness = .055; sd.offset = -1; bv = o.modifiers.new('b', 'SUBSURF'); bv.levels = bv.render_levels = 1; me.polygons.foreach_set('use_smooth', [True] * len(fs)); mt = charm(rang=rang); me.materials.append(mt)
    mm = bpy.data.materials.new('xrom'); mm.use_nodes = True; B = mm.node_tree.nodes['Principled BSDF']; B.inputs['Metallic'].default_value = 1; B.inputs['Roughness'].default_value = .16; B.inputs['Base Color'].default_value = (.75, .75, .76, 1)
    P = [(0, .0), (.27, .0), (.275, .008), (.265, .017), (.12, .03), (.05, .055), (.03, .10), (.028, .30), (.035, .36), (.10, .385), (.12, .40), (0, .40)]; K = 64; v2 = [(r * math.cos(6.28318 * a / K), .0 + r * math.sin(6.28318 * a / K) - .06, z) for r, z in P for a in range(K)]; m2 = bpy.data.meshes.new('oyoq'); m2.from_pydata(v2, [], [(a + K * i, (a + 1) % K + K * i, (a + 1) % K + K * i + K, a + K * i + K) for i in range(len(P) - 1) for a in range(K)]); m2.polygons.foreach_set('use_smooth', [True] * len(m2.polygons)); m2.materials.append(mm); p = bpy.data.objects.new('oyoq', m2); sc.collection.objects.link(p)
    e = bpy.data.objects.new('kreslo_bosh', None); sc.collection.objects.link(e); o.parent = p.parent = e; e.location = joy; e.rotation_euler[2] = bur; e.scale = (k,) * 3; return e
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; kreslo(bur=-.5)
    bpy.ops.mesh.primitive_plane_add(size=12); m = bpy.data.materials.new('p'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.42, .40, .37, 1); bpy.context.object.data.materials.append(m)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.6, .65, .7, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .35
    for p, en, sz, c in (((-2, -2, 2.6), 130, 1.4, (1, .93, .84)), ((2.4, -.4, 1.6), 50, 1., (.8, .9, 1)), ((.6, 2.4, 2.2), 90, .8, (1, 1, 1))):
        l = bpy.data.lights.new('l', 'AREA'); l.energy = en; l.size = sz; l.color = c; q = bpy.data.objects.new('l', l); sc.collection.objects.link(q); q.location = p; q.rotation_euler = (V((0, 0, .5)) - V(p)).to_track_quat('-Z', 'Y').to_euler()
    c = bpy.data.cameras.new('c'); c.lens = 60; q = bpy.data.objects.new('c', c); sc.collection.objects.link(q); q.location = (0, -3.4, 1.25); q.rotation_euler = (V((0, 0, .52)) - q.location).to_track_quat('-Z', 'Y').to_euler(); sc.camera = q
    sc.render.engine = 'CYCLES'; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.render.resolution_x, sc.render.resolution_y = 640, 720; sc.render.filepath = '/tmp/kr.png'; bpy.ops.render.render(write_still=True)
