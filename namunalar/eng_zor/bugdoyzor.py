"""Qizil plashch shamolda, bug'doyzorda quyosh botishi. Mato: Blender Cloth (dars 1000055970, "Cloth simulation"). 1 birlik = 10 sm"""
import sys, os, time; sys.path[:0] = [p for p in (os.getcwd(), os.path.join(os.getcwd(), 'namunalar')) if os.path.isdir(p)]; sys.argv = ['t']
from joy import *
try: from odamlar import ODAM
except ImportError: from p1 import ODAM
import harakat as HR, numpy as np
BM = lambda f: next(p for p in ('inson_asos/mocap/' + f, '/home/' + 'claude/real/mocap/b/' + f) if os.path.exists(p))
bpy.ops.wm.read_factory_settings(use_empty=True); m, O = inson(ODAM['ayol']); r = O['suyak']; r.location.z = -m['tag_z']; turish(r); sc, c = yuz.studiya(1280, 720, 32); sc.render.fps = 24; [bpy.data.objects.remove(l) for l in list(sc.objects) if l.type == 'LIGHT']
from tanaq import erkin_barmoq
[erkin_barmoq(r, n_, .5) for n_ in 'lr']; TO = HR.harakat(r, BM('02_01.bvh'), 1, (0, 0), yon=0, tezlik=.92, bosh=.1, uzun=5.6, simm=True, qol=(12, .5, 2.)); sc.frame_start = 1; sc.frame_end = TO
[mimk(O, f_, kulgi=k_, qosh_kotar=.08, **e_) for f_, k_, e_ in ((1, .12, {}), (60, .15, {}), (63, .15, dict(koz_yum_L=1, koz_yum_R=1)), (66, .15, {}), (TO, .28, {}))]
def suyak(b, f): sc.frame_set(f); return r.matrix_world @ r.pose.bones[b].head
p1_, p2_ = suyak('pelvis', 1), suyak('pelvis', TO); YL, YR, NK, SP = [suyak(b, 1) for b in ('upperarm_l', 'upperarm_r', 'neck_01', 'spine_03')]; print('PLASH', TO, [round(x, 1) for x in p1_], [round(x, 1) for x in p2_], 'yelka', [round(x, 2) for x in YL], [round(x, 2) for x in YR], 'boyin', [round(x, 2) for x in NK], flush=True)
def suyakka(o, b): W_ = o.matrix_world.copy(); o.parent = r; o.parent_type = 'BONE'; o.parent_bone = b; bpy.context.view_layer.update(); o.matrix_world = W_
def tosiq(a, b, ra, nom, k=(1, 1)):                 # suyakka bog'langan ko'rinmas to'siq (kapsula)
    d = b - a; bpy.ops.mesh.primitive_uv_sphere_add(segments=20, ring_count=12, radius=1); o = bpy.context.object; v = np.array([x.co[:] for x in o.data.vertices]); v[:, :2] *= ra; v[:, 2] = v[:, 2] * ra + np.sign(v[:, 2]) * d.length / 2; o.data.vertices.foreach_set('co', v.ravel()); o.matrix_world = M.Translation((a + b) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ M.Diagonal((k[0], k[1], 1, 1)); bpy.context.view_layer.update(); suyakka(o, nom); o.hide_render = True; q = o.modifiers.new('t', 'COLLISION'); o.collision.thickness_outer = .10; o.collision.cloth_friction = 12
B_ = lambda n: (r.matrix_world @ r.pose.bones[n].head, r.matrix_world @ r.pose.bones[n].tail)
sc.frame_set(1); PL = B_('pelvis')[0]; tosiq(PL, SP, 1.35, 'spine_01'); tosiq(SP, NK - V((0, 0, .6)), 1.45, 'spine_03')
for s_ in 'lr':
    for a_, b_, ra in (('upperarm', 'lowerarm', .62), ('lowerarm', 'hand', .48), ('thigh', 'calf', .95), ('calf', 'foot', .65)): tosiq(B_(f'{a_}_{s_}')[0], B_(f'{b_}_{s_}')[0], ra, f'{a_}_{s_}')
    tosiq(NK - V((0, 0, .75)), B_(f'upperarm_{s_}')[0] + V((0, 0, .0)), .62, 'spine_03')
# plashch: yelka atrofida halqa, orqada uzun
old = V((1, 0, 0)); cx, cy = NK.x, NK.y; na, nt = 92, 84; UZ = 11.; v = []
for i in range(nt):
    t = i / (nt - 1)
    for j in range(na):
        a = math.radians(-138 + 276 * j / (na - 1)); a_ = a + math.pi / 2   # orqa = +Y tomoni
        k = min(1, t / .17); rx = .78 + 1.75 * k ** .7 + 2.3 * t; ry = .85 + 1.05 * k ** .8 + 1.9 * t; z = NK.z - .34 - .34 * k ** 1.6 - UZ * max(0, t - .10); v.append((cx + rx * math.cos(a_), cy + ry * math.sin(a_), z))
f = [(i * na + j, i * na + j + 1, i * na + na + j + 1, i * na + na + j) for i in range(nt - 1) for j in range(na - 1)]; me = bpy.data.meshes.new('plashch'); me.from_pydata(v, [], f); me.shade_smooth(); P = bpy.data.objects.new('plashch', me); sc.collection.objects.link(P); g = P.vertex_groups.new(name='pin'); [g.add([i * na + j for j in range(na)], [1., .9, .35][i], 'REPLACE') for i in range(3)]
P.parent = None; bg = bpy.data.objects.new('yoqa', None); sc.collection.objects.link(bg); bg.location = NK; bpy.context.view_layer.update(); suyakka(bg, 'spine_03'); h = P.modifiers.new('h', 'HOOK'); h.object = bg; h.vertex_group = 'pin'; bpy.context.view_layer.update(); h.matrix_inverse = bg.matrix_world.inverted()
q = P.modifiers.new('mato', 'CLOTH'); s = q.settings; s.quality = 9; s.mass = .24; s.air_damping = 1.; s.tension_stiffness = s.compression_stiffness = 22; s.shear_stiffness = 9; s.bending_stiffness = .12; s.tension_damping = s.compression_damping = 6; s.vertex_group_mass = 'pin'; s.pin_stiffness = 1.; q.collision_settings.distance_min = .07; q.collision_settings.collision_quality = 4; q.collision_settings.use_self_collision = True; q.collision_settings.self_distance_min = .05; q.point_cache.frame_start = -35; q.point_cache.frame_end = TO
sc.gravity = (0, 0, -30.)
def maydon(tur, kuch, **k):
    e = bpy.data.objects.new(tur, None); sc.collection.objects.link(e); bpy.context.view_layer.objects.active = e; [o.select_set(False) for o in sc.objects]; e.select_set(True); bpy.ops.object.forcefield_toggle(); e.field.type = tur; e.field.strength = kuch; [setattr(e.field, a, b) for a, b in k.items()]; return e
sh = maydon('WIND', float(os.environ.get('SH', 84)), flow=1., noise=2.5); sh.rotation_euler = V((.10, 1, .30)).to_track_quat('Z', 'Y').to_euler(); maydon('TURBULENCE', float(os.environ.get('TB', 75)), size=4., flow=.4, use_global_coords=True)
for f_ in range(-35, TO + 9, 4):                     # epkin: kuchi va yo'nalishi o'zgarib turadi
    u_ = f_ / 24; sh.field.strength = float(os.environ.get('SH', 84)) * (1.15 + .55 * math.sin(u_ * 3.3) + .30 * math.sin(u_ * 7.9 + 1)); sh.field.keyframe_insert('strength', frame=f_); sh.rotation_euler = V((.55 * math.sin(u_ * 2.6 + .8) - .25, 1, .34 + .22 * math.sin(u_ * 4.7))).to_track_quat('Z', 'Y').to_euler(); sh.keyframe_insert('rotation_euler', frame=f_)
su = P.modifiers.new('sub', 'SUBSURF'); su.levels = 0; su.render_levels = 1; so = P.modifiers.new('q', 'SOLIDIFY'); so.thickness = .03
mt = bpy.data.materials.new('qizil'); mt.use_nodes = True; t = mt.node_tree; B = t.nodes['Principled BSDF']; B.inputs['Base Color'].default_value = (.42, .008, .012, 1); B.inputs['Roughness'].default_value = .75; B.inputs['Sheen Weight'].default_value = .35; T_ = t.nodes.new('ShaderNodeBsdfTranslucent'); T_.inputs[0].default_value = (.95, .035, .02, 1); mx = t.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .45; t.links.new(B.outputs[0], mx.inputs[1]); t.links.new(T_.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], t.nodes['Material Output'].inputs[0]); me.materials.append(mt)
# --- bug'doyzor va quyosh botishi ---
OQ = V((1., .225, .118)).normalized()              # quyosh tomoni (+X = kadr ichkarisi, +Y = kadr chap tomoni)
def bugdoy(sid, n=430, L=15.):                       # 1,5 m li bo'lak: poya, barg, boshoq donlari va qiltiqlari
    R = np.random.default_rng(sid); v, f, k = [], [], []
    def tasma(p, w, u, col):                         # p: (n,3) o'q chizig'i
        q = len(v); [v.extend([p_ - u * w_, p_ + u * w_]) for p_, w_ in zip(p, w)]; f.extend((q + 2 * a, q + 2 * a + 1, q + 2 * a + 3, q + 2 * a + 2) for a in range(len(p) - 1)); k.extend([col] * (2 * len(p)))
    for _ in range(n):
        x, y = R.uniform(-L / 2, L / 2, 2); h = R.normal(7.6, .75); az = R.normal(-1.3, .7); e = R.uniform(.5, 2.2); d = np.array([math.cos(az), math.sin(az), 0]); s_ = np.linspace(0, 1, 6)[:, None]; p = np.array([x, y, 0]) + d * e * s_ ** 2.2 + np.array([0, 0, h]) * s_; an = R.uniform(0, 3.14); u = np.array([math.cos(an), math.sin(an), 0.]); g_ = R.uniform(.75, 1.15); c_ = np.array([.60, .36, .11]) * g_; tasma(p, np.linspace(.035, .018, 6), u, c_)
        for _ in range(2): a_ = R.uniform(.2, .75); i_ = p[int(a_ * 5)]; z_ = R.uniform(0, 6.28); d2 = np.array([math.cos(z_), math.sin(z_), 0]); t_ = np.linspace(0, 1, 5)[:, None]; tasma(i_ + d2 * 1.9 * t_ + np.array([0, 0, 1.]) * (1.3 * t_ - 1.9 * t_ ** 2), np.array([.05, .07, .06, .04, .005]), np.array([-d2[1], d2[0], 0]), np.array([.55, .34, .12]) * g_)
        T = p[-1] - p[-2]; T /= np.linalg.norm(T); T = T + d * .35; T /= np.linalg.norm(T); N1 = np.cross(T, [0, 0, 1.]) + 1e-3; N1 /= np.linalg.norm(N1); N2 = np.cross(T, N1)
        for j in range(16):
            s2 = 1 if j % 2 else -1; o_ = N1 * s2 if j % 4 < 2 else N2 * s2; b_ = p[-1] + T * j * .062; q = len(v); w_ = .052; tp = b_ + T * .17 + o_ * .085; sd = np.cross(T, o_) * w_; v.extend([b_, b_ + T * .08 + o_ * .075 + sd, tp, b_ + T * .08 + o_ * .075 - sd, b_ + T * .08 + o_ * .115]); f.extend([(q, q + 1, q + 4), (q + 1, q + 2, q + 4), (q + 2, q + 3, q + 4), (q + 3, q, q + 4)]); k.extend([np.array([.72, .45, .15]) * g_] * 5)
            if j % 2 == 0: tasma(np.array([tp, tp + T * .45 + o_ * .12, tp + T * .85 + o_ * .30]), [.007, .005, .002], np.cross(T, o_), np.array([.80, .56, .24]) * g_)
    me = bpy.data.meshes.new(f'bugdoy{sid}'); me.from_pydata(np.array(v).tolist(), [], f); a = me.color_attributes.new('rang', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[np.array(k), np.ones(len(k))].astype('f4').ravel()); me.materials.append(BM_); return me
BB = []
def tebran(f):                                       # bug'doy to'lqini: shamol +Y ga yuradi
    for o, X, Y, z in BB:
        if X < 420: w_ = math.sin((Y * .055 - f / 24 * 3.4) + z + X * .013) * .55 + math.sin(f / 24 * 6.1 + z * 5) * .18; o.rotation_euler[0] = -.10 - .085 * w_ if abs(o.rotation_euler[2]) < 9 else 0
def maydon_yasa():
    global BM_; BM_ = bpy.data.materials.new('bugdoy'); BM_.use_nodes = True; t = BM_.node_tree; B = t.nodes['Principled BSDF']; a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'rang'; t.links.new(a.outputs[0], B.inputs['Base Color']); B.inputs['Roughness'].default_value = .55; T = t.nodes.new('ShaderNodeBsdfTranslucent'); t.links.new(a.outputs[0], T.inputs[0]); x = t.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value = .42; t.links.new(B.outputs[0], x.inputs[1]); t.links.new(T.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], t.nodes['Material Output'].inputs[0])
    M_ = [bugdoy(s) for s in range(4)]; R = np.random.default_rng(5); n = 0
    for ix in range(-4, 60):
        for iy in range(-34, 40):
            X, Y = ix * 13., iy * 13. - 8
            if -9 < X - 0 < 9 and True: continue        # yuriladigan so'qmoq
            if ix < -2 or X < -34 or abs(Y + 8) > 120 + 1.0 * abs(X + 40): continue
            o = bpy.data.objects.new('b', M_[R.integers(4)]); o.location = (X + R.uniform(-3, 3), Y + R.uniform(-3, 3), 0); o.rotation_euler[2] = R.normal(0, .5); BB.append((o, X, Y, R.uniform(0, 1.2))); q = R.uniform(.88, 1.12) * (.42 if X < -9 else .84 if X < 30 else 1.); o.scale = (1, 1, q); sc.collection.objects.link(o); n += 1
    bpy.ops.mesh.primitive_plane_add(size=9000, location=(3000, 0, 0)); g = bpy.context.object; mg = bpy.data.materials.new('yer'); mg.use_nodes = True; b = mg.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.17, .10, .045, 1); b.inputs['Roughness'].default_value = 1; g.data.materials.append(mg)
    from scipy.ndimage import gaussian_filter1d as gf; N_ = 400; yy = np.linspace(-2600, 2600, N_)                      # uzoq tepaliklar
    for d, h0, col, sd in ((2300, 95, (.10, .085, .075), 1), (1500, 40, (.09, .07, .045), 2)):
        zz = gf(np.random.default_rng(sd).normal(0, 1, N_), 22) * 9 * h0 * .35 + h0; zz *= np.clip((900 - yy) / 1100, .12, 1); me = bpy.data.meshes.new('tepa'); me.from_pydata([(d, y, 0) for y in yy] + [(d + 60, y, z) for y, z in zip(yy, zz)], [], [(i, i + 1, i + 1 + N_, i + N_) for i in range(N_ - 1)]); mk = bpy.data.materials.new('tepa'); mk.use_nodes = True; mk.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*col, 1); mk.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 1; me.materials.append(mk); sc.collection.objects.link(bpy.data.objects.new('tepa', me))
    print('MAYDON', n, flush=True)
def osmon_yasa():
    w = bpy.data.worlds.new('botish'); sc.world = w; w.use_nodes = True; t = w.node_tree; N, L = t.nodes.new, t.links.new; g = N('ShaderNodeTexCoord').outputs['Generated']; d = N('ShaderNodeVectorMath'); d.operation = 'DOT_PRODUCT'; L(g, d.inputs[0]); d.inputs[1].default_value = OQ; s = N('ShaderNodeSeparateXYZ'); L(g, s.inputs[0])
    def ramp(x, *st):
        r_ = N('ShaderNodeValToRGB'); e = r_.color_ramp.elements
        while len(e) < len(st): e.new(.5)
        for q, (p, c_) in zip(e, st): q.position = p; q.color = (*c_, 1)
        L(x, r_.inputs[0]); return r_.outputs[0]
    a = ramp(s.outputs[2], (0, (.95, .52, .24)), (.10, (.90, .62, .37)), (.24, (.55, .56, .56)), (.6, (.20, .32, .54))); yo = ramp(d.outputs['Value'], (.80, (0, 0, 0)), (.955, (.22, .11, .04)), (.985, (.55, .32, .12)), (.9975, (1., .72, .36)), (.9999, (1., 1., .85)))
    m1 = N('ShaderNodeMix'); m1.data_type = 'RGBA'; m1.blend_type = 'ADD'; m1.inputs[0].default_value = 1; L(a, m1.inputs[6]); L(yo, m1.inputs[7]); dk = N('ShaderNodeMath'); dk.operation = 'GREATER_THAN'; dk.inputs[1].default_value = .99996; L(d.outputs['Value'], dk.inputs[0]); m2_ = N('ShaderNodeMix'); m2_.data_type = 'RGBA'; L(dk.outputs[0], m2_.inputs[0]); L(m1.outputs[2], m2_.inputs[6]); m2_.inputs[7].default_value = (22, 17, 10, 1); L(m2_.outputs[2], t.nodes['Background'].inputs[0]); t.nodes['Background'].inputs[1].default_value = .75
    l = bpy.data.lights.new('quyosh', 'SUN'); l.energy = 12.; l.angle = .012; l.color = (1, .60, .28); o = bpy.data.objects.new('quyosh', l); o.rotation_euler = OQ.to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(o)
def kadrla(f, lens=62, uz=60, dy=4.5, bal=8.5, nz=1.6, p=None):
    p = p or suyak('pelvis', f); c.location = V((p.x - uz, p.y + dy * .4, bal)); t = V((p.x, p.y + dy, p.z + nz)); c.rotation_euler = (t - c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens; c.data.clip_end = 20000; c.data.dof.use_dof = True; c.data.dof.focus_distance = (p - c.location).length; c.data.dof.aperture_fstop = .55
MF = next((p for p in ('plash_mato.npz', '/home/' + 'claude/bola/plash_mato.npz') if os.path.exists(p)), None); A0 = 16
def pishir():                                        # matoni bir marta hisoblab, faylga yozish: 8 ta mashinada bir xil chiqadi
    X = []; [md.__setattr__('show_viewport', False) for md in (su, so)]
    for f in range(-35, TO + 1):
        sc.frame_set(f)
        if f >= A0: e = P.evaluated_get(bpy.context.evaluated_depsgraph_get()); a = np.empty(len(e.data.vertices) * 3, 'f4'); e.data.vertices.foreach_get('co', a); X.append(a.reshape(-1, 3))
    X = np.array(X); lo = X.min(); k = 65000 / (X.max() - lo); np.savez_compressed('/home/' + 'claude/bola/plash_mato.npz', x=((X - lo) * k).round().astype('u2'), lo=lo, k=k); print('PISHDI', X.shape)
def film():
    d = np.load(MF); X = d['x'].astype('f4') / d['k'] + d['lo']; n = len(X); [P.modifiers.remove(P.modifiers[z]) for z in ('h', 'mato')]; [sc.collection.objects.unlink(o) for o in list(sc.objects) if o.type == 'EMPTY' and o.field and o.field.type != 'NONE']
    maydon_yasa(); osmon_yasa(); a, b = suyak('pelvis', A0), suyak('pelvis', A0 + n - 1)
    for i, (dy, uz, bal, nz) in ((0, (6.5, 66, 8.0, 1.8)), (n - 1, (3.2, 50, 9.2, 2.3))):      # kamera yaqinlashadi va u bilan birga yuradi
        p = a.lerp(b, i / (n - 1)); p.z = a.z; kadrla(A0, 62, uz, dy, bal, nz, p); [c.keyframe_insert(q, frame=A0 + i) for q in ('location', 'rotation_euler')]; c.data.dof.keyframe_insert('focus_distance', frame=A0 + i)
    def har(s_, *_): f = s_.frame_current; me.vertices.foreach_set('co', X[min(max(f - A0, 0), n - 1)].ravel()); me.update(); tebran(f)
    bpy.app.handlers.frame_change_pre.append(har); sc.frame_start = A0; sc.frame_end = A0 + n - 1; sc.render.engine = 'CYCLES'; sc.render.resolution_x, sc.render.resolution_y = 1280, 720; sc.cycles.max_bounces = 6; sc.view_settings.exposure = -.05; sc.view_settings.use_white_balance = False; sc.render.use_motion_blur = False; sc.frame_set(A0); print('PLASH', A0, sc.frame_end)
if os.environ.get('PISHIR'): pishir()
else: film()
if os.environ.get('CHIZ'):
    sc.cycles.samples = int(os.environ.get('SP', 24))
    for f in map(int, os.environ['CHIZ'].split(',')): sc.frame_set(f); sc.render.filepath = f'/tmp/pq{f}.png'; bpy.ops.render.render(write_still=True)
