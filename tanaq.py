"""To'liq odam: suyak (53 ta, barmoqlari bilan), kiyim, poyabzal. bola.py ustiga."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bola import *
import json, bmesh
from mathutils import Matrix as M, Quaternion as Qt
from scipy.spatial import ConvexHull
RIG = asos.D + 'rigs/standard/'
def suyak(m):
    r = json.load(open(RIG + 'rig.game_engine.json')); W = json.load(open(RIG + 'weights.game_engine.json'))['weights']; B = m['B']; J = m['J']; a = bpy.data.armatures.new('suyak'); o = bpy.data.objects.new('suyak', a); bpy.context.collection.objects.link(o); bpy.context.view_layer.objects.active = o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); q = lambda d: V(J[d['cube_name'][6:]]) if d['strategy'] == 'CUBE' else V(B[d['vertex_indices']].mean(0)) if 'vertex_indices' in d else V(B[d['vertex_index']])
    for n, b in r.items(): e = a.edit_bones.new(n); e.head = q(b['head']); e.tail = q(b['tail']); e.roll = b['roll']
    for n, b in r.items():
        if b['parent']: a.edit_bones[n].parent = a.edit_bones[b['parent']]
    bpy.ops.object.mode_set(mode='OBJECT'); nn = list(W); w = np.zeros((m['N'], len(nn)))
    for k, n in enumerate(nn):
        for i, v in W[n]: w[int(i), k] = v
    m['W'], m['WN'] = w, nn; b = m['idx']('body'); m['wt'] = (cKDTree(B[b]), b); [setattr(p, 'rotation_mode', 'QUATERNION') for p in o.pose.bones]; return o
def bogla(o, m, r, P=None, suy=None):               # og'irlik: tananing eng yaqin nuqtalaridan
    if o.type == 'CURVES' or suy: M_ = o.matrix_world.copy(); o.parent = r; o.parent_type = 'BONE'; o.parent_bone = suy or 'head'; B = r.data.bones[suy or 'head']; o.matrix_parent_inverse = (r.matrix_world @ B.matrix_local @ M.Translation((0, B.length, 0))).inverted(); return
    P = np.array([v.co[:] for v in o.data.vertices]) if P is None else P; t, b = m['wt']; d, i = t.query(P, 4); w = 1 / (d + 1e-4) ** 2; w /= w.sum(1, keepdims=True); W = (m['W'][b][i] * w[..., None]).sum(1); W /= W.sum(1, keepdims=True) + 1e-9
    for k, n in enumerate(m['WN']):
        z = np.where(W[:, k] > .003)[0]
        if len(z): g = o.vertex_groups.new(name=n); [g.add([int(x)], float(W[x, k]), 'REPLACE') for x in z]
    a = o.modifiers.new('suyak', 'ARMATURE'); a.object = r; o.modifiers.move(len(o.modifiers) - 1, 0); o.parent = r
def tushir(o, m, pin, kadr=36, kichik=-.06, massa=.25, bukish=.25, qat=0, tosiq=()):
    """mato simulyatsiyasi: kiyim tanaga tushadi, burmalari shakl bo'lib qotiriladi. pin(P)->0..1 mahkamlanish; kichik<0: mato kengroq"""
    sc = bpy.context.scene; f0 = sc.frame_current; B = m['B']; ids = [f for f, g in zip(m['F'], m['G']) if g == 'body']; k = yuz.obj('tosiq', B[:13380], ids); c = k.modifiers.new('c', 'COLLISION'); k.collision.thickness_outer = .02; k.collision.cloth_friction = 12; [(x.modifiers.new('tq', 'COLLISION'), setattr(x.collision, 'thickness_outer', .03)) for x in tosiq]; P = np.array([v.co[:] for v in o.data.vertices]); g = o.vertex_groups.new(name='pin'); [g.add([i], float(w), 'REPLACE') for i, w in enumerate(pin(P)) if w > .001]
    c = o.modifiers.new('mato', 'CLOTH'); q = c.settings; q.quality = 7; q.mass = massa; q.tension_stiffness = 12; q.compression_stiffness = 6; q.shear_stiffness = 4; q.bending_stiffness = bukish; q.vertex_group_mass = 'pin'; q.pin_stiffness = 1; q.shrink_min = kichik; q.time_scale = 1.; q.air_damping = 1.5; c.collision_settings.distance_min = .022; c.collision_settings.collision_quality = 3; c.collision_settings.use_self_collision = True; c.collision_settings.self_distance_min = .012; c.point_cache.frame_start = 1; c.point_cache.frame_end = kadr
    for f in range(1, kadr + 1): sc.frame_set(f)
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); X = np.empty(len(o.data.vertices) * 3); e.data.vertices.foreach_get('co', X); o.modifiers.remove(c); o.vertex_groups.clear(); o.data.vertices.foreach_set('co', X.astype(np.float32)); o.data.update(); bpy.data.objects.remove(k); [x.modifiers.remove(x.modifiers['tq']) for x in tosiq]; sc.frame_set(f0); return X.reshape(-1, 3)
def mato_qism(nom, m, O, mt, pastlik, z0, z1, keslar, hosh=.05, qal=.03, x_max=99, tek=4, shakl=None, pin=None, cuts=1, **sim):
    """tana yuzasidan kiyim: pastlik(P)->tashqariga siljish, keslar=[(nuqta, normal)], har teshikka hoshiya"""
    B = m['B']; ids = [f for f, g in zip(m['F'], m['G']) if g == 'body' and z0 - .3 < B[f][:, 2].mean() < z1 + .3 and abs(B[f][:, 0].mean()) < x_max]; us = np.unique(np.concatenate(ids)); b = bmesh.new(); vs = {i: b.verts.new(B[i]) for i in us}; [b.faces.new([vs[i] for i in f]) for f in ids]; bmesh.ops.subdivide_edges(b, edges=b.edges[:], cuts=cuts, use_grid_fill=True, smooth=.6); b.normal_update(); b.verts.ensure_lookup_table(); P = np.array([v.co[:] for v in b.verts]); N = np.array([v.normal[:] for v in b.verts]); d = pastlik(P); Q = P + N * d[:, None]; Q = shakl(Q, P) if shakl else Q
    for v, p in zip(b.verts, Q): v.co = p
    for _ in range(tek): bmesh.ops.smooth_vert(b, verts=[v for v in b.verts if not v.is_boundary], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    for co, no in keslar:
        yon = abs(no[0]) > .3; gm = [g for g in b.verts[:] + b.edges[:] + b.faces[:] if not yon or ((g.co if isinstance(g, bmesh.types.BMVert) else sum((v.co for v in g.verts), V()) / len(g.verts)).x * no[0] / abs(no[0]) > m['yelka'][0] * .93)]
        bmesh.ops.bisect_plane(b, geom=gm, plane_co=co, plane_no=no, clear_outer=True, dist=1e-5)
    bmesh.ops.recalc_face_normals(b, faces=b.faces)
    if pin:
        me = bpy.data.meshes.new('t'); b.to_mesh(me); t = bpy.data.objects.new('t', me); bpy.context.collection.objects.link(t); b.verts.ensure_lookup_table(); X = tushir(t, m, pin, **sim); [setattr(v, 'co', p) for v, p in zip(b.verts, X)]; bpy.data.objects.remove(t)
        for _ in range(1): bmesh.ops.smooth_vert(b, verts=b.verts[:], factor=.35, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    E = {e for e in b.edges if e.is_boundary}; hal = []
    while E:
        e = E.pop(); L = [e.verts[0], e.verts[1]]
        while True:
            n = [x for x in L[-1].link_edges if x in E]
            if not n: break
            E.discard(n[0]); L.append(n[0].other_vert(L[-1]))
        if len(L) > 16: hal.append(np.array([v.co[:] for v in L[:-1]]))
    me = bpy.data.meshes.new(nom); b.to_mesh(me); b.free(); o = bpy.data.objects.new(nom, me); bpy.context.collection.objects.link(o); me.materials.append(mt); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); s = o.modifiers.new('q', 'SOLIDIFY'); s.thickness = qal; s.offset = 1; O[nom] = o; L = []
    for H in hal:
        Hh = np.r_[H, H[:1]]; dd = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Hh, axis=0), axis=1))]; t = np.linspace(0, dd[-1], 97)[:-1]; H = np.stack([np.interp(t, dd, Hh[:, i]) for i in range(3)], 1)
        for _ in range(10): H = H * .5 + (np.roll(H, 1, 0) + np.roll(H, -1, 0)) * .25
        c = H.mean(0); n_ = np.cross(H - c, np.roll(H, -1, 0) - c).sum(0); n_ /= np.linalg.norm(n_); R_ = H - c; R_ -= n_ * (R_ @ n_)[:, None]; R_ /= np.linalg.norm(R_, axis=1, keepdims=True); pr = [(-.01, -hosh), (qal + .014, -hosh), (qal + .022, 0), (qal + .014, hosh), (-.01, hosh), (-.016, 0)]; K, N_ = len(pr), len(H); L.append(([tuple(H[i] + R_[i] * g + n_ * z) for g, z in pr for i in range(N_)], [[k * N_ + i, k * N_ + (i + 1) % N_, ((k + 1) % K) * N_ + (i + 1) % N_, ((k + 1) % K) * N_ + i] for k in range(K) for i in range(N_)]))
    v, f = yuz.birlash(L); q = O[nom + '_h'] = yuz.obj(nom + '_h', v, f, mt); return hal
def shim(m, O, rang_=(.035, .055, .12), pocha=.0, keng=.06):
    J = m['J']; a, k, t, p = J['l-ankle'], J['l-knee'], J['l-upper-leg'], J['pelvis']; mt = yuz.mat('shim', rang_, .85)[0]; sifat.mato_pardoz(mt, 'jinsi', .8, .5); za = a[2] + .12 + (k[2] - a[2]) * pocha * 1.; bel = p[2] + .55
    def ps(P): z = P[:, 2]; u = sm((t[2] - .3 - z) / (t[2] - a[2])); ich = sm((.25 - np.abs(P[:, 0])) / .25); return .035 + keng * (1.0 + 1.9 * u) * (1 - .6 * ich * (u < .25)) 
    m['bel'] = bel; return mato_qism('shim', m, O, mt, ps, za, bel, [((0, 0, bel), (0, 0, 1)), ((0, 0, za), (0, 0, -1))], .055, .03, x_max=a[0] + .75, pin=lambda P: sm((P[:, 2] - bel + .32) / .25), kichik=-.09, bukish=.03, cuts=2, kadr=45)
def futbolka(m, O, rang_=(.10, .25, .42), yeng=.45, mato='trik', uz=0.):
    J = m['J']; by = m['boyin'][2]; et = m['bel'] - .28 - uz; mt = yuz.mat('koylak', rang_, .9)[0]; sifat.mato_pardoz(mt, mato, .8, .5); y0, t0 = m['yelka'], m['tirsak']; w0 = J['l-hand']
    def ps(P): z = P[:, 2]; x = np.abs(P[:, 0]); u = sm((by - .6 - z) / (by - et)); g = (x < y0[0] * 1.02); return .035 + .11 * u * g + .050 * (1 - g) * sm((x - y0[0]) / .4)  
    K = [((0, m['boyin'][1], by + .10), (0, -.52, .85)), ((0, 0, et), (0, 0, -1))]
    for s in (1, -1): a_, b_ = V(y0 * [s, 1, 1]), V(t0 * [s, 1, 1]); c_ = V(w0 * [s, 1, 1]); q, n = (a_ + (b_ - a_) * yeng * 1.35, b_ - a_) if yeng < .74 else (b_ + (c_ - b_) * (yeng - .74) / .26 * .93, c_ - b_); K.append((q, n.normalized()))
    m['yeng'] = K[2:]; return mato_qism('koylak', m, O, mt, ps, et, by + .35, K, .045, .026, pin=lambda P: sm((P[:, 2] - by + .22) / .2) * (np.abs(P[:, 0]) < y0[0]) , kichik=-.055, bukish=.03, cuts=2, kadr=45, tosiq=[O[x] for x in ('shim', 'shim_h') if x in O])
def poyabzal(m, O, rang_=(.55, .54, .50), tag=(.80, .78, .72), iz=(.10, .20, .35)):
    B = m['B']; b = m['idx']('body'); J = m['J']; mt = yuz.mat('poyabzal', rang_, .6)[0]; sifat.mato_pardoz(mt, 'charm', .7, .15); tg = yuz.mat('tag', tag, .7)[0]; iz_ = yuz.mat('iz', iz, .7)[0]; bg = yuz.mat('bog', (.75, .74, .70), .8)[0]
    for s, n in ((1, 'l'), (-1, 'r')):
        a = J['l-ankle'] * [s, 1, 1]; Pp = B[b]; Pp = Pp[(Pp[:, 2] < a[2] + .16) & (Pp[:, 0] * s > 0)]; zl = Pp[:, 2].min(); c = Pp.mean(0); q = (Pp - c) * [1.13, 1.10, 1.06] + c; q[:, 2] = np.maximum(q[:, 2], zl); b_ = bmesh.new(); [b_.verts.new(p) for p in q]; bmesh.ops.convex_hull(b_, input=b_.verts[:]); bmesh.ops.delete(b_, geom=[v for v in b_.verts if not v.link_faces], context='VERTS'); me = bpy.data.meshes.new('pb'); b_.to_mesh(me); b_.free(); o = bpy.data.objects.new('poyabzal_' + n, me); bpy.context.collection.objects.link(o); w = o.modifiers.new('r', 'REMESH'); w.mode = 'VOXEL'; w.voxel_size = .035; w.use_smooth_shade = True; w = o.modifiers.new('s', 'SMOOTH'); w.iterations = 9; w.factor = .6; o = J_qot(o); yu = Pp[:, 1].min(); X = np.array([v.co[:] for v in o.data.vertices]); t = sm((a[1] - .25 - X[:, 1]) / (a[1] - .25 - yu)); lim = a[2] + .16 - (a[2] + .16 - zl) * .30 * t; ov = np.maximum(0, X[:, 2] - lim); X[:, 2] -= ov * .75 * (t > .02); o.data.vertices.foreach_set('co', X.astype(np.float32).ravel()); o.data.materials.append(mt); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); O['poyabzal_' + n] = o
        h = X[X[:, 2] < zl + .16][:, :2]; hv = h[ConvexHull(h).vertices]; Hh = np.r_[hv, hv[:1]]; dd = np.r_[0, np.cumsum(np.linalg.norm(np.diff(Hh, axis=0), axis=1))]; T = np.linspace(0, dd[-1], 97)[:-1]; hv = np.stack([np.interp(T, dd, Hh[:, i]) for i in (0, 1)], 1)
        for _ in range(4): hv = hv * .5 + (np.roll(hv, 1, 0) + np.roll(hv, -1, 0)) * .25
        cc = hv.mean(0); d = hv - cc; d /= np.linalg.norm(d, axis=1, keepdims=True); pr = [(-.3, zl - .075), (.02, zl - .075), (.045, zl - .05), (.05, zl + .03), (.035, zl + .085), (-.02, zl + .095)]; N = 96; vs = [(*(hv[i] + d[i] * g), z) for g, z in pr for i in range(N)]; fs = [[k * N + i, k * N + (i + 1) % N, (k + 1) * N + (i + 1) % N, (k + 1) * N + i] for k in range(5) for i in range(N)] + [list(range(N))[::-1]]; O['tag_' + n] = yuz.obj('tag_' + n, vs, fs, tg); vs = [(*(hv[i] + d[i] * .053), z) for z in (zl + .015, zl + .04) for i in range(N)]; O['iz_' + n] = yuz.obj('iz_' + n, vs, [[i, (i + 1) % N, N + (i + 1) % N, N + i] for i in range(N)], iz_); bv = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()); L = []; y0, y1 = a[1] - .42, a[1] - .42 - (a[1] - .42 - yu) * .52
        for i in range(5):
            y = y0 + (y1 - y0) * i / 4; W_ = .17 - .012 * i; yo = []
            for x in np.linspace(-1, 1, 11): hh = bv.ray_cast(V((a[0] + s * .03 + x * W_, y + .02 * x * (-1) ** i, a[2] + 1)), V((0, 0, -1)))[0]; hh is not None and yo.append((hh.x, hh.y, hh.z + .014))
            if len(yo) > 5: L.append(yuz.naycha(yo, np.full(len(yo), .021), 8, .6))
        if L: v, f = yuz.birlash(L); O['bog_' + n] = yuz.obj('bog_' + n, v, f, bg)
    m['tag_z'] = zl - .075
def J_qot(o): g = bpy.context.evaluated_depsgraph_get(); g.update(); d = bpy.data.meshes.new_from_object(o.evaluated_get(g)); o.modifiers.clear(); o.data = d; return o
def boshqar(O):                                    # mimika: bitta boshqaruv obyekti, hamma qismga driver
    c = O['boshqaruv'] = bpy.data.objects.new('boshqaruv', None); bpy.context.collection.objects.link(c); hd = ['kulgi', 'ogiz_och', 'ogiz_O', 'xafa', 'koz_yum_L', 'koz_yum_R', 'qosh_kotar', 'qosh_jahl', 'qosh_xafa', 'qara_x', 'qara_z']
    for k in hd: c[k] = 0.
    def dr(t, p, k, e='k', i=-1): d = (t.driver_add(p, i) if i >= 0 else t.driver_add(p)).driver; d.type = 'SCRIPTED'; v = d.variables.new(); v.name = 'k'; v.targets[0].id = c; v.targets[0].data_path = '["%s"]' % k; d.expression = e
    for o in O.values():
        if o is not None and getattr(o, 'type', '') == 'MESH' and o.data.shape_keys:
            for kb in o.data.shape_keys.key_blocks[1:]: kb.value = 0; dr(kb, 'value', kb.name)
    for s in 'LR': dr(O['koz' + s], 'rotation_euler', 'qara_x', 'k*0.42', 2); dr(O['koz' + s], 'rotation_euler', 'qara_z', '-k*0.30', 0)
mimika = yuz.mimika
def odam(X):
    """X: XIL lug'atidagi tavsif + shim, poyabzal, yeng. Qaytaradi (m, O); O['suyak'] skelet"""
    m = bogim(belgi(model(**X.get('m', {})))); O = {}; T = yuz.teri(); shim(m, O, X.get('shim', (.035, .055, .12)), X.get('pocha', 0.)); futbolka(m, O, X['kiy'], X.get('yeng', .45), X.get('mato', 'trik')); K = m['yeng']; by = m['boyin'][2] - .75
    def kor(c): return c[2] > by or any((V(c) - q).dot(n) > -.25 for q, n in K) or (X.get('pocha', 0) > .1 and c[2] < m['J']['l-knee'][2] + .2)
    o, use = bolak('bosh', m, ['body'], T, kor); O['bosh'] = o; rang(o, m, use); kozlar(m, O); sifat.teri_pardoz(T, 1., burun=None); qm = yuz.mat('qm', (.018, .009, .005) if X['mel'] > .3 else (.45, .42, .40), .45)[0]; tukla(m, O, qm, **X.get('qosh', {})); ogiz(m, O); X['soch'] and soch(m, O, sifat.soch_mat(X['mel'], X.get('qiz', .3)), X['soch'], soni=X.get('ns', 110000)); 'soqol' in X and soqol(m, O, sifat.soch_mat(X['mel'], .2, 'soqol_m'), **X['soqol']); 'romol' in X and romol(m, O, X['romol']); poyabzal(m, O, *X.get('poyabzal', ()))
    r = O['suyak'] = suyak(m); bosh_ = {'sochlar', 'soqol', 'tish_t', 'tish_p', 'til', 'kozL', 'kozR', 'qosh_t', 'kiprik_t'}
    for n, q in list(O.items()):
        if q is None or n in ('suyak',) or n.endswith('_shox'): continue
        if n in bosh_: bogla(q, m, r, suy='head')
        elif n[:4] in ('poya', 'tag_', 'iz_l', 'iz_r', 'bog_'): _oyoq(q, m, r, n[-1])
        else: bogla(q, m, r)
    for n, lv in (('bosh', 1), ('koylak', 1), ('shim', 1), ('koylak_h', 1), ('shim_h', 1), ('tag_l', 1), ('tag_r', 1)): O[n].modifiers.new('s', 'SUBSURF').render_levels = lv; O[n].modifiers['s'].levels = 0
    boshqar(O); return m, O
def _oyoq(o, m, r, n):                             # poyabzal: panja va uch suyagi
    P = np.array([v.co[:] for v in o.data.vertices]); y = m['J']['l-foot-1'][1]; w = sm((y + .12 - P[:, 1]) / .3)
    for k, ww in (('foot_' + n, 1 - w), ('ball_' + n, w)): g = o.vertex_groups.new(name=k); [g.add([i], float(x), 'REPLACE') for i, x in enumerate(ww) if x > .003]
    a = o.modifiers.new('suyak', 'ARMATURE'); a.object = r; o.modifiers.move(len(o.modifiers) - 1, 0); o.parent = r
# ---- holat ----
def bur(r, b, x=0, y=0, z=0, f=None):               # dunyo o'qlari bo'yicha gradus
    p = r.pose.bones[b]; A = r.data.bones[b].matrix_local.to_3x3(); R = (M.Rotation(math.radians(z), 3, 'Z') @ M.Rotation(math.radians(y), 3, 'Y') @ M.Rotation(math.radians(x), 3, 'X')); p.rotation_quaternion = (A.inverted() @ R @ A).to_quaternion(); f is not None and p.keyframe_insert('rotation_quaternion', frame=f)
def barmoq(r, n, q=.35, bosh_b=.3, f=None):         # barmoqlarni bukish: kaft normali bo'yicha
    a = r.data.bones; w, i1, p1 = a['hand_' + n].head_local, a['index_01_' + n].head_local, a['pinky_01_' + n].head_local; nk = (i1 - w).cross(p1 - w).normalized() * (1 if n == 'l' else -1)
    for fi in ('index', 'middle', 'ring', 'pinky', 'thumb'):
        for j in (1, 2, 3):
            b = a[f'{fi}_0{j}_{n}']; d = (b.tail_local - b.head_local).normalized(); ax_ = d.cross(nk).normalized(); an = (q if fi != 'thumb' else bosh_b * .7) * (55 if j == 1 else 70 if j == 2 else 45) * (1 + .12 * ('index middle ring pinky thumb'.split().index(fi) if fi != 'thumb' else 0)); p = r.pose.bones[b.name]; A = b.matrix_local.to_3x3(); md = (a['middle_01_' + n].tail_local - a['middle_01_' + n].head_local).normalized(); Yg = d.rotation_difference(md).to_matrix().lerp(M.Identity(3), .25) if j == 1 and fi in ('index', 'ring', 'pinky') else M.Identity(3); p.rotation_quaternion = (A.inverted() @ Yg @ M.Rotation(math.radians(-an), 3, ax_) @ A).to_quaternion(); f is not None and p.keyframe_insert('rotation_quaternion', frame=f)
def erkin_barmoq(r, n, k=1., f=None):               # bo'sh osilgan panja: barmoqlar yonma-yon, asosda yengil, o'rtada ko'proq, uchida kam bukiladi; bosh barmoq ko'rsatkich yonida
    a = r.data.bones; h = lambda x: a[f'{x}_{n}'].head_local; w = h('hand'); nk = (h('index_01') - w).cross(h('pinky_01') - w).normalized() * (1 if n == 'l' else -1); md = (h('middle_03') - h('middle_01')).normalized()
    for i, fi in enumerate(('index', 'middle', 'ring', 'pinky')):
        for j, an in ((1, 17 + 4 * i), (2, 27 + 4 * i), (3, 9 + 2 * i)):
            b = a[f'{fi}_0{j}_{n}']; d = (b.tail_local - b.head_local).normalized(); ax_ = md.cross(nk).normalized(); A = b.matrix_local.to_3x3(); Y = M.Identity(3)
            if j == 1: yd = md - nk * md.dot(nk) + nk * d.dot(nk); Y = d.rotation_difference(yd.normalized()).to_matrix()
            p = r.pose.bones[b.name]; p.rotation_mode = 'QUATERNION'; p.rotation_quaternion = (A.inverted() @ M.Rotation(math.radians(-an * k), 3, ax_) @ Y @ A).to_quaternion(); f is not None and p.keyframe_insert('rotation_quaternion', frame=f)
    for j, an in ((1, 0), (2, 10), (3, 14)):
        b = a[f'thumb_0{j}_{n}']; d = (b.tail_local - b.head_local).normalized(); A = b.matrix_local.to_3x3(); T = (md * .93 + nk * .30 * NK_ISH + (h('index_01') - h('pinky_01')).normalized() * .22).normalized(); Q = M.Identity(3).to_quaternion().slerp(d.rotation_difference(T), .62).to_matrix() if j == 1 else M.Rotation(math.radians(-an), 3, md.cross(nk).normalized()); p = r.pose.bones[b.name]; p.rotation_mode = 'QUATERNION'; p.rotation_quaternion = (A.inverted() @ Q @ A).to_quaternion(); f is not None and p.keyframe_insert('rotation_quaternion', frame=f)
NK_ISH = 1
def tik(r, f=None):                                 # tabiiy turish
    for s, n in ((1, 'l'), (-1, 'r')): bur(r, 'clavicle_' + n, 0, s * 4, 0, f); bur(r, 'upperarm_' + n, 4, s * 36, 0, f); bur(r, 'lowerarm_' + n, -14, s * 6, 0, f); bur(r, 'hand_' + n, -4, s * 3, 0, f); barmoq(r, n, .32, .3, f); bur(r, 'thigh_' + n, 0, s * 4.5, 0, f); bur(r, 'foot_' + n, 0, s * -4.5, s * 3, f)

# ---- yurish ----
def yurish(r, m, kadr0=1, sikl=2, D=24, joy=(0, 0), yon=0., kuch=1., tugash=None):
    """1-aloqa 4-tushish 7-o'tish 10-ko'tarilish 13-aloqa; oyoq analitik ikki suyakli IK bilan, yerdagi panja sirpanmaydi"""
    A = r.data.bones; hp = A['thigh_l'].head_local; k0 = A['calf_l'].head_local; a0 = A['foot_l'].head_local; L1, L2 = (k0 - hp).length, (a0 - k0).length; S = (L1 + L2) * .30 * kuch; Lz = a0.z; O0 = r.location.copy(); yo = V((math.sin(yon), -math.cos(yon), 0))
    ld = lambda t, T, Y: float(np.interp(t % D, T, Y)); N = D * sikl
    for f in range(0, (tugash or N) + 1):
        F = kadr0 + f; g = f % D; w = 2 * PI * f / D; pz = -.036 * (L1 + L2) * .5 * (1 + math.cos(2 * w - 2 * PI * 4 / D * 2 + 0)) * .5 - .008 * (L1 + L2); r.location = V((joy[0], joy[1], O0.z)) + yo * (2 * S * f / D * 1.0); r.rotation_euler[2] = yon; r.keyframe_insert('location', frame=F); r.keyframe_insert('rotation_euler', frame=F)
        tos = r.pose.bones['pelvis']; tw = 7 * math.cos(w); bur(r, 'pelvis', 2, 2.2 * math.sin(w), -tw, F); Mt = A['pelvis'].matrix_local.to_3x3(); tos.location = Mt.inverted() @ V((.018 * (L1 + L2) * math.sin(w), 0, pz)); tos.keyframe_insert('location', frame=F); bur(r, 'spine_01', 1.5, -1.2 * math.sin(w), tw * .7, F); bur(r, 'spine_02', 1, -.8 * math.sin(w), tw * .8, F); bur(r, 'spine_03', 0, 0, tw * .5, F); bur(r, 'neck_01', -2, 0, -tw * .5, F); bur(r, 'head', -1 + 1.2 * math.cos(2 * w), 0, -tw * .45, F)
        for s, n, fz in ((1, 'l', 0), (-1, 'r', D / 2)):
            t = (g + fz) % D; st = t <= D / 2           # tayanch: old +S -> orqa -S
            if st: y = S - 2 * S * t / (D / 2); lz = 0; th = ld(t, [0, 3, 8, 12], [-22, 0, 0, 24])
            else: q = (t - D / 2) / (D / 2); y = -S + 2 * S * (q * q * (3 - 2 * q)); lz = .16 * (L1 + L2) * math.sin(PI * q) ** 1.2 * (1 - .35 * q); th = ld(t, [12, 15, 19, 24], [24, 42, 8, -22])
            zq = Lz + lz + (.075 * (L1 + L2) * max(0, th / 42) if th > 0 else .012 * (L1 + L2) * -th / 22); yq = -y - .03 * max(0, th / 42); H = V((hp.x * s * 1.0, hp.y, hp.z + pz)); T = V((a0.x * s * .62 + 0, a0.y + yq, zq)); d = T - H; dl = min(d.length, (L1 + L2) * .9985); al = math.acos(max(-1, min(1, (L1 * L1 + dl * dl - L2 * L2) / (2 * L1 * dl)))); d.normalize(); ex = V((1, 0, 0)); old = ex.cross(d); old = old if old.y < 0 else -old; K = H + (d * math.cos(al) + old.normalized() * math.sin(al)) * L1
            Rp = M.Rotation(math.radians(-tw), 3, 'Z') @ M.Rotation(math.radians(2.2 * math.sin(w)), 3, 'Y') @ M.Rotation(math.radians(2), 3, 'X'); th_b, ca_b, fo_b = A['thigh_' + n], A['calf_' + n], A['foot_' + n]; v1 = (ca_b.head_local - th_b.head_local).normalized(); v2 = (fo_b.head_local - ca_b.head_local).normalized(); R1 = v1.rotation_difference((K - H).normalized()).to_matrix(); R2 = v2.rotation_difference((T - K).normalized()).to_matrix(); Rf = M.Rotation(math.radians(th), 3, 'X') @ M.Rotation(math.radians(s * 4), 3, 'Z')
            for b, G, Pg in ((th_b, R1, Rp), (ca_b, R2, R1), (fo_b, Rf, R2)): A_ = b.matrix_local.to_3x3(); p = r.pose.bones[b.name]; p.rotation_quaternion = (A_.inverted() @ Pg.inverted() @ G @ A_).to_quaternion(); p.keyframe_insert('rotation_quaternion', frame=F)
            bur(r, 'ball_' + n, -max(0, th) * .85 if st else 0, 0, 0, F); sw = math.cos(2 * PI * (t - 1.5) / D); bur(r, 'clavicle_' + n, 0, s * 3, s * 0 + 3 * sw * s * 0, F); bur(r, 'upperarm_' + n, 12 + 20 * sw * kuch, s * 34, 0, F); bur(r, 'lowerarm_' + n, -8 - 14 * max(0, -sw), s * 3, 0, F); bur(r, 'hand_' + n, 4 * math.sin(w + fz), 0, 0, F); barmoq(r, n, .42, .35, F)
    return N
