"""Mashina ochiq yoʻlda, quyosh botishida: 3 kadr (old yondan, gʻildirak yaqin, orqadan)"""
import bpy, math, os, sys, random
import numpy as np
from mathutils import Vector as V, noise as NZ
D = next(p for p in (os.path.join(os.getcwd(), 'modellar', 'mashina.blend'), '/home/' + 'claude/mashina/mashina.blend') if os.path.exists(p)); bpy.ops.wm.open_mainfile(filepath=D); sc = bpy.context.scene; rnd = random.Random(4)
FPS, N, TZ, R = 24, 168, 27., .345                                                            # 97 km/soat
def yangi(n, v, f, m, silliq=False): me = bpy.data.meshes.new(n); me.from_pydata([tuple(map(float, p)) for p in v], [], f); me.polygons.foreach_set('use_smooth', [silliq] * len(me.polygons)); me.materials.append(m); o = bpy.data.objects.new(n, me); sc.collection.objects.link(o); return o
def bosh(n, ota=None): e = bpy.data.objects.new(n, None); sc.collection.objects.link(e); e.parent = ota; return e
def mat(n, c=(.5,) * 3, r=.6, met=0): m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = met; return m, m.node_tree, b
# ---- mashina: kuzov va gʻildiraklar alohida
YUR = bosh('yurish'); KUZ = bosh('kuzov_b', YUR); G = [o for o in sc.objects if o.name.startswith('g_')]
for o in list(sc.objects):
    if o in (YUR, KUZ) or o.parent: continue
    o.parent = YUR if o in G else KUZ
for g in G:
    t = bosh('turgun', YUR); t.location = g.location; t.rotation_euler = g.rotation_euler; s = -1 if abs(g.rotation_euler.z) < 1 else 1
    for c in list(g.children):
        if c.name.startswith('qisqich'): c.parent = t
    for f in (1, N + 1): g.rotation_euler.y = s * TZ * (f - 1) / FPS / R; g.keyframe_insert('rotation_euler', index=1, frame=f)
for o in sc.objects:                                                                          # kamar qoplamasi kuzov tagidan chiqmasin
    if o.name.startswith('kamar'):
        for q in o.data.vertices: q.co.z = max(q.co.z, .20)
X0 = 30.
for f in (1, N + 1): YUR.location.x = X0 - TZ * (f - 1) / FPS; YUR.keyframe_insert('location', index=0, frame=f)
for f in range(1, N + 2, 2): t = f / FPS; KUZ.location.z = .004 * NZ.noise(V((t * 3.1, 0, 0))) ; KUZ.rotation_euler = .0035 * NZ.noise(V((t * 2.2, 5, 0))), .0030 * NZ.noise(V((t * 2.7, 9, 0))) + .002, 0; [KUZ.keyframe_insert(q, frame=f) for q in ('location', 'rotation_euler')]
# ---- asfalt: tosh donalari, yoriq, gʻildirak izi, chiziqlar
X1, X2 = -360., 130.; m, t, b = mat('asfalt', r=.8); L = t.links.new; n = t.nodes.new; co = n('ShaderNodeTexCoord'); vo = n('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 95; no = n('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = .55; no.inputs['Detail'].default_value = 8; L(co.outputs['Object'], vo.inputs[0]); L(co.outputs['Object'], no.inputs[0])
cr = n('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (.030, .030, .032, 1); cr.color_ramp.elements[1].color = (.115, .112, .108, 1); L(vo.outputs['Color'], cr.inputs[0]); mx = n('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .55; r2 = n('ShaderNodeValToRGB'); r2.color_ramp.elements[0].position = .35; r2.color_ramp.elements[1].position = .65; r2.color_ramp.elements[0].color = (.45, .45, .46, 1); L(no.outputs[0], r2.inputs[0]); L(cr.outputs[0], mx.inputs[6]); L(r2.outputs[0], mx.inputs[7])
sp = n('ShaderNodeSeparateXYZ'); L(co.outputs['Object'], sp.inputs[0]); w = n('ShaderNodeMath'); w.operation = 'SINE'; wm = n('ShaderNodeMath'); wm.operation = 'MULTIPLY'; wm.inputs[1].default_value = 3.6; L(sp.outputs['Y'], wm.inputs[0]); L(wm.outputs[0], w.inputs[0]); rr = n('ShaderNodeMapRange'); rr.inputs[1].default_value = -1; rr.inputs[3].default_value = .50; rr.inputs[4].default_value = .72; L(w.outputs[0], rr.inputs[0]); L(rr.outputs[0], b.inputs['Roughness']); L(mx.outputs[2], b.inputs['Base Color'])
bu = n('ShaderNodeBump'); bu.inputs['Strength'].default_value = .55; bu.inputs['Distance'].default_value = .004; L(vo.outputs['Distance'], bu.inputs['Height']); L(bu.outputs[0], b.inputs['Normal']); YA = 5.6; YM = 1.9                 # mashina oʻz qatorida, yoʻl oʻqi y = YM... 
yangi('yol', [(X1, YM - YA, 0), (X2, YM - YA, 0), (X2, YM + YA, 0), (X1, YM + YA, 0)], [(0, 1, 2, 3)], m)
def chiz(rang, n_): m, t, b = mat(n_, rang, .55); ns = t.nodes.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 24; ns.inputs['Detail'].default_value = 6; r = t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .36; r.color_ramp.elements[1].position = .50; c = t.nodes.new('ShaderNodeTexCoord'); t.links.new(c.outputs['Object'], ns.inputs[0]); t.links.new(ns.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], b.inputs['Alpha']); return m
oq, sa = chiz((.74, .74, .70), 'oq'), chiz((.72, .42, .04), 'sariq')
v, f = [], []
def tort(a, bb, c, d, z): i = len(v); v.extend([(a, c, z), (bb, c, z), (bb, d, z), (a, d, z)]); f.append((i, i + 1, i + 2, i + 3))
for y in (YM - 4.05, YM + 3.93): tort(X1, X2, y, y + .13, .004)
yangi('chet', v, f, oq); v, f = [], []; [tort(x, x + 3., YM - .07, YM + .07, .004) for x in np.arange(X1, X2, 9.)]; yangi('oq_ora', v, f, sa)
# ---- yer va togʻ
def bal(x, y):
    d = abs(y - YM) - YA; h = -.10 - .25 * min(1, max(0, d) / 3) + .18 * NZ.fractal(V((x * .12, y * .12, 3)), 1., 2., 4) * min(1, max(0, d) / 2); u = min(1, max(0, d - 14) / 60); h += u * (2.2 + 3.5 * NZ.fractal(V((x * .018, y * .018, 7)), 1., 2., 5)); k = min(1, max(0, d - 130) / 260); return h + (k * k * (3 - 2 * k)) * (120 * NZ.ridged_multi_fractal(V((x * .0032, y * .0032, 2)), 1.0, 2.1, 7, 1., 2.) * .55 + 18) if k else h
def yer(ax, ay, n_, mm): v = [(x, y, bal(x, y)) for x in ax for y in ay]; q = len(ay); return yangi(n_, v, [(i * q + j, (i + 1) * q + j, (i + 1) * q + j + 1, i * q + j + 1) for i in range(len(ax) - 1) for j in range(q - 1)], mm, True)
m, t, b = mat('tuproq', r=.95); L = t.links.new; n = t.nodes.new; co = n('ShaderNodeTexCoord'); a1 = n('ShaderNodeTexNoise'); a1.inputs['Scale'].default_value = .35; a1.inputs['Detail'].default_value = 12; a1.inputs['Roughness'].default_value = .68; L(co.outputs['Object'], a1.inputs[0]); c1 = n('ShaderNodeValToRGB'); c1.color_ramp.elements[0].position = .33; c1.color_ramp.elements[1].position = .68; c1.color_ramp.elements[0].color = (.16, .105, .060, 1); c1.color_ramp.elements[1].color = (.42, .30, .18, 1); L(a1.outputs[0], c1.inputs[0])
g = n('ShaderNodeNewGeometry'); s2 = n('ShaderNodeSeparateXYZ'); L(g.outputs['Normal'], s2.inputs[0]); q2 = n('ShaderNodeMapRange'); q2.inputs[1].default_value = .62; q2.inputs[2].default_value = .88; L(s2.outputs['Z'], q2.inputs[0]); mx = n('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (.17, .12, .085, 1); L(q2.outputs[0], mx.inputs[0]); L(c1.outputs[0], mx.inputs[7]); L(mx.outputs[2], b.inputs['Base Color']); a2 = n('ShaderNodeTexNoise'); a2.inputs['Scale'].default_value = 7; a2.inputs['Detail'].default_value = 10; L(co.outputs['Object'], a2.inputs[0]); bu = n('ShaderNodeBump'); bu.inputs['Strength'].default_value = .8; bu.inputs['Distance'].default_value = .09; L(a2.outputs[0], bu.inputs['Height']); L(bu.outputs[0], b.inputs['Normal'])
ya = lambda s: [YM + s * (YA - .25 + d) for d in np.r_[0, .5, np.linspace(1, 30, 60)]]
for s in (1, -1): yer(np.arange(X1, X2, 1.1), sorted(ya(s)), 'yaqin', m); yer(np.arange(-1500, 700, 14.), sorted(YM + s * (YA + 29.5 + d) for d in np.r_[np.linspace(0, 120, 26), np.linspace(130, 900, 90)]), 'uzoq', m)
# ---- toʻsiq, ustuncha, buta, tosh
mt, _, _ = mat('rux', (.52, .53, .54), .38, .9); YT = YM - YA - .5; pr = [(0, .48), (.045, .52), (.045, .58), (0, .62), (0, .66), (.045, .70), (.045, .76), (0, .80)]; yangi('tosiq', [(x, YT + y, z - .05) for x in (X1, X2) for y, z in pr], [(i, i + 1, 9 + i, 8 + i) for i in range(7)], mt, True)
def kop(n_, me, J):                                                                          # nusxalar bitta mesh bilan
    for loc, r, k in J: o = bpy.data.objects.new(n_, me); o.location = loc; o.rotation_euler = r; o.scale = (k,) * 3; sc.collection.objects.link(o)
bpy.ops.mesh.primitive_cube_add(size=1); q = bpy.context.object; q.scale = .06, .12, .95; bpy.ops.object.transform_apply(); q.data.materials.append(mt); me = q.data; bpy.data.objects.remove(q); kop('ustun', me, [((x, YT - .08, .25), (0, 0, 0), 1) for x in np.arange(X1, X2, 3.8)])
wm_, _, _ = mat('ustuncha', (.8, .8, .78), .5); bpy.ops.mesh.primitive_cylinder_add(radius=.055, depth=1.05, vertices=16); q = bpy.context.object; q.data.materials.append(wm_); me = q.data; bpy.data.objects.remove(q); kop('belgi', me, [((x, YM + YA + .6, .42), (0, 0, 0), 1) for x in np.arange(X1, X2, 25.)])
bt, tt, bb_ = mat('buta', (.20, .17, .075), .85); BM = []
for k in range(5):
    v, f = [], []; R_ = random.Random(k)
    for i in range(260):
        a, e = R_.uniform(0, 6.283), R_.uniform(.25, 1.45); d = V((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))); l = R_.uniform(.25, .55); s = d.cross(V((R_.uniform(-1, 1), R_.uniform(-1, 1), .3))).normalized() * .006; p0 = d * .03; p1 = d * l * .6 + V((0, 0, .03)); p2 = d * l + V((R_.uniform(-.06, .06), R_.uniform(-.06, .06), -.02)); j = len(v); v += [p0 - s, p0 + s, p1 + s * .8, p1 - s * .8, p2]; f += [(j, j + 1, j + 2, j + 3), (j + 3, j + 2, j + 4)]
    o = yangi('b', v, f, bt); BM.append(o.data); bpy.data.objects.remove(o)
for i in range(2600):
    s = rnd.choice((1, -1)); d = 1. + 27 * rnd.random() ** 1.5; x, y = rnd.uniform(X1, X2), YM + s * (YA + d); kop('buta', BM[i % 5], [((x, y, bal(x, y) - .03), (0, 0, rnd.uniform(0, 6.28)), rnd.uniform(.5, 1.5))])
TM = []; tm, _, _ = mat('tosh', (.25, .19, .14), .9)
for k in range(4):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1); q = bpy.context.object
    for p in q.data.vertices: p.co *= 1 + .45 * NZ.fractal(p.co * 1.1 + V((k * 9, 0, 0)), 1., 2., 4); p.co.z *= .65
    q.data.materials.append(tm); TM.append(q.data); bpy.data.objects.remove(q)
for i in range(1100): s = rnd.choice((1, -1)); d = .7 + 27 * rnd.random() ** 1.3; x, y = rnd.uniform(X1, X2), YM + s * (YA + d); kop('tosh', TM[i % 4], [((x, y, bal(x, y)), (0, 0, rnd.uniform(0, 6.28)), .03 + .25 * rnd.random() ** 4)])
# ---- osmon va quyosh
w = bpy.data.worlds.new('osmon'); sc.world = w; w.use_nodes = True; t = w.node_tree; sk = t.nodes.new('ShaderNodeTexSky'); ty = [e.identifier for e in sk.bl_rna.properties['sky_type'].enum_items]; sk.sky_type = next(q for q in ('MULTIPLE_SCATTERING', 'NISHITA') if q in ty); sk.sun_elevation = math.radians(9); sk.sun_rotation = math.radians(-62); sk.sun_size = math.radians(1.2); sk.altitude = 600; sk.air_density = 1.; (setattr(sk, 'aerosol_density', 1.6) if hasattr(sk, 'aerosol_density') else setattr(sk, 'dust_density', 1.6)); t.links.new(sk.outputs[0], t.nodes['Background'].inputs[0]); t.nodes['Background'].inputs[1].default_value = .30
# ---- kameralar mashina bilan birga yuradi
c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera = c; c.parent = YUR; c.data.clip_end = 5000; c.data.dof.use_dof = True
def kadr(f, p, g, l, fs=4.): c.location = p; d = V(g) - V(p); c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); c.data.lens = l; c.data.dof.focus_distance = d.length; c.data.dof.aperture_fstop = fs; [c.keyframe_insert(q, frame=f) for q in ('location', 'rotation_euler')]; [c.data.keyframe_insert(q, frame=f) for q in ('lens',)]; [c.data.dof.keyframe_insert(q, frame=f) for q in ('focus_distance', 'aperture_fstop')]
K1, K2 = 73, 109
kadr(1, (-8.6, 3.3, 1.05), (-.9, .2, .62), 50, 8); kadr(K1 - .6, (-6.2, 4.3, .80), (-.55, .25, .60), 50, 8)
kadr(K1 - .4, (-3.6, 2.9, .42), (-1.2, .9, .42), 50, 4); kadr(K2 - .6, (-3.0, 3.1, .48), (-.9, .9, .46), 50, 4)
kadr(K2 - .4, (5.6, 3.0, .85), (.6, .2, .62), 42, 8); kadr(N + 1, (9.5, 2.3, 1.5), (-.6, .2, .70), 42, 8)
for ow in (YUR, *G, c, c.data):
    for la in ow.animation_data.action.layers:
        for st in la.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
sc.render.engine = 'CYCLES'; sc.cycles.samples = 40; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 8; sc.cycles.transparent_max_bounces = 16; sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .5; sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = -.12
