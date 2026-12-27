"""Tana, suyak, IK va yurish (Blender 5.3, oynasiz). yuz.py boshiga ulanadi.
 suyak zanjiri + .L/.R, IK (zanjir 2 + tizza yo'naltiruvchi), avtomatik og'irlik + yumshatish, yurish jadvali 1-4-7-10-13-25, NLA ulash"""
import bpy, math, numpy as np, yuz
from mathutils import Vector as V, Matrix as M, Euler
from yuz import sm, obj, mat
Y0 = .14; YER = -5.0
J = dict(tos=(0, Y0, -3.0), bel=(0, Y0 - .02, -2.72), kokrak=(0, Y0, -2.25), boyin=(0, Y0 + .02, -1.58), bosh=(0, Y0, -1.12), tepa=(0, Y0, .4), yelka0=(.12, Y0, -1.80), yelka=(.55, Y0, -1.86), tirsak=(1.02, Y0 + .03, -2.42), bilak=(1.44, Y0 - .05, -2.94), kaft=(1.63, Y0 - .09, -3.17), son=(.27, Y0, -3.1), tizza=(.29, Y0 - .05, -3.88), toviq=(.30, Y0 + .04, -4.66), uch=(.32, Y0 - .36, -4.88), uch2=(.33, Y0 - .62, -4.88))
J = {k: np.array(v, float) for k, v in J.items()}; TEP = -.3; J['bosh'][2] += TEP * .85; J['tepa'][2] += TEP; mir = lambda p, s: np.array([p[0] * s, p[1], p[2]])
# ---------- SDF haykal ----------
def kapsula(P, a, b, r1, r2=None): a, b = np.array(a), np.array(b); r2 = r1 if r2 is None else r2; h = np.clip(((P - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); return np.linalg.norm(P - a - h[..., None] * (b - a), axis=-1) - (r1 + (r2 - r1) * h)
def ell(P, c, r): r = np.array(r); q = (P - np.array(c)) / r; k = np.linalg.norm(q, axis=-1); return (k - 1) * r.min() * .5 + (np.linalg.norm(P - np.array(c), axis=-1) - np.linalg.norm(P - np.array(c), axis=-1) / np.maximum(k, 1e-6)) * .5
def qosh(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def haykal(nom, f, lo, hi, h, material, tek=6, rem=True):
    from skimage.measure import marching_cubes
    ax = [np.arange(l, u, h) for l, u in zip(lo, hi)]; P = np.stack(np.meshgrid(*ax, indexing='ij'), -1).astype(np.float32); v, t, _, _ = marching_cubes(f(P), 0, spacing=(h,) * 3); v += np.array(lo)
    o = obj(nom, v, [list(map(int, q[::-1])) for q in t], material); m = o.modifiers.new('r', 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = h * 1.5; m.use_smooth_shade = True; m = o.modifiers.new('s', 'SMOOTH'); m.iterations = tek; m.factor = .5
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    if not rem: o.modifiers.remove(o.modifiers['r'])
    for n in [x.name for x in o.modifiers]: bpy.ops.object.modifier_apply(modifier=n)
    o.select_set(False); return o
def mato(n, rang, qat=60, kuch=.12):
    m, b, t = mat(n, rang, .85, Sheen_Weight=.35, Specular_IOR_Level=.25); c = t.nodes.new('ShaderNodeTexCoord'); w = [t.nodes.new('ShaderNodeTexWave') for _ in range(2)]; ad = t.nodes.new('ShaderNodeMath'); bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = kuch; bp.inputs['Distance'].default_value = .01
    for i, (q, d) in enumerate(zip(w, 'XZ')): q.bands_direction = d; q.inputs['Scale'].default_value = qat; t.links.new(c.outputs['Object'], q.inputs['Vector']); t.links.new(q.outputs['Fac'], ad.inputs[i])
    t.links.new(ad.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal']); return m
def kiyimlar(koylak, shim, oyoq_k, teri, kalta_yeng=False, shorti=False, kamar=None):
    O = {}; j = J
    def fk(P):
        A = np.abs(P * [1, 1, 1]); A = np.stack([A[..., 0], P[..., 1], P[..., 2]], -1)
        d = qosh(ell(A, (0, Y0 - .02, -2.12), (.58, .42, .56)), ell(A, (0, Y0 - .05, -2.68), (.56, .45, .55)), .25); d = qosh(d, kapsula(A, (0, Y0, -1.78), j['yelka'] - [.06, 0, .03], .22, .23), .22)
        q = qosh(kapsula(A, j['yelka'], j['tirsak'], .225, .2), kapsula(A, j['tirsak'], j['bilak'] * .93 + j['tirsak'] * .07, .2, .185), .05); d = qosh(d, q, .16)
        a, b = j['tirsak'], j['bilak']; u = (b - a) / np.linalg.norm(b - a); t = (A - a) @ u; L = np.linalg.norm(b - a); rr = np.linalg.norm(A - a - t[..., None] * u, axis=-1); d = np.minimum(d, np.maximum(rr - .205, np.abs(t - L * .95) - .055))   # manjet
        d = np.maximum(d, -(A[..., 2] + 3.12)); s = np.sin(A[..., 2] * 17 + A[..., 0] * 9) * .008 * sm((np.abs(A[..., 2] + 2.5) - .1) / .4); return d + s
    yb, sb = j['yelka'] * .28 + j['tirsak'] * .72, -3.86; yu = (j['tirsak'] - j['yelka']) / np.linalg.norm(j['tirsak'] - j['yelka'])
    fk0 = fk
    if kalta_yeng:                             # yeng tirsakdan yuqorida kesiladi, cheti kengroq; qo'l alohida teri
        def fk(P):
            A = np.stack([np.abs(P[..., 0]), P[..., 1], P[..., 2]], -1); t = (A - yb) @ yu; return np.maximum(qosh(fk0(P), kapsula(A, j['yelka'] * .6 + yb * .4, yb, .22, .262), .05), np.where(A[..., 0] > .5, t, -9))
        def fq(P): A = np.stack([np.abs(P[..., 0]), P[..., 1], P[..., 2]], -1); return np.maximum(qosh(kapsula(A, j['yelka'], j['tirsak'], .17, .15), kapsula(A, j['tirsak'], j['bilak'] * 1.04 - j['tirsak'] * .04, .155, .118), .05), -((A - yb) @ yu + .2))
        O['qol_teri'] = haykal('qol_teri', fq, (-1.75, -.75, -3.35), (1.75, .95, -1.4), .025, teri)
    if kamar: fk1 = fk; fk = lambda P: np.maximum(fk1(P), -(P[..., 2] + 2.90))   # ko'ylak shim ichiga
    O['koylak'] = haykal('koylak', fk, (-1.75, -.75, -3.25), (1.75, .95, -1.4), .03, koylak)
    def fs(P):
        A = np.stack([np.abs(P[..., 0]), P[..., 1], P[..., 2]], -1); d = qosh(ell(A, (0, Y0, -3.02), (.52, .43, .36)), qosh(kapsula(A, j['son'], j['tizza'], .29, .235), kapsula(A, j['tizza'], j['toviq'] + [0, 0, .08], .235, .215), .06), .12)
        d = np.maximum(d, -(A[..., 2] + 4.62)); return d + np.sin(A[..., 2] * 22) * .006 * sm((-4.1 - A[..., 2]) / .3)
    if shorti:
        fs0 = fs
        def fs(P): A = np.stack([np.abs(P[..., 0]), P[..., 1], P[..., 2]], -1); return np.maximum(qosh(fs0(P), kapsula(A, j['son'], j['tizza'], .30, .315), .05), sb - A[..., 2])
        def ff(P): A = np.stack([np.abs(P[..., 0]), P[..., 1], P[..., 2]], -1); t = j['tizza']; return np.maximum(qosh(qosh(kapsula(A, j['son'], t, .22, .165), kapsula(A, t, j['toviq'] + [0, 0, .02], .165, .115), .06), ell(A, t * .7 + j['toviq'] * .3 + [0, .05, 0], (.165, .175, .3)), .08), A[..., 2] - sb - .25)
        O['oyoq_teri'] = haykal('oyoq_teri', ff, (-.75, -.5, -4.95), (.75, .8, -3.5), .025, teri)
        def fp(P): A = np.stack([np.abs(P[..., 0]), P[..., 1], P[..., 2]], -1); return np.maximum(kapsula(A, j['tizza'], j['toviq'], .20, .15), np.abs(A[..., 2] - j['toviq'][2] - .13) - .13)
        O['paypoq'] = haykal('paypoq', fp, (-.75, -.5, -4.95), (.75, .8, -4.3), .02, mato('paypoq', (.82, .82, .8), 120, .3))
    O['shim'] = haykal('shim', fs, (-.75, -.5, -4.75), (.75, .8, -2.5), .028, shim)
    def fo(P):
        A = np.stack([np.abs(P[..., 0]), P[..., 1], P[..., 2]], -1); t = j['toviq']; d = qosh(kapsula(A, t + [0, .06, -.1], (.33, Y0 - .5, -4.83), .2, .19), kapsula(A, t + [0, .02, -.12], t + [0, .0, .08], .19, .2), .08); return np.maximum(d, -(A[..., 2] - YER - .06))
    O['botinka'] = haykal('botinka', fo, (-.7, -.8, -5.1), (.7, .6, -4.3), .022, oyoq_k)
    def ft(P): A = np.stack([np.abs(P[..., 0]), P[..., 1]], -1); d = kapsula(A, (.30, Y0 + .13), (.33, Y0 - .5), .215, .215); return np.maximum(d, np.abs(P[..., 2] - YER - .05) - .05)
    O['tag'] = haykal('tag', ft, (-.7, -.85, -5.1), (.7, .6, -4.8), .02, mat('tag', (.8, .76, .68), .7)[0], 2)
    # qo'l panjasi
    a = j['bilak']; u = (j['kaft'] - a) / np.linalg.norm(j['kaft'] - a); w = np.array([0, -1., 0]); w -= u * (w @ u); w /= np.linalg.norm(w); n = np.cross(u, w); n *= -np.sign(n[0])
    q = lambda x, y, z: a + u * x + w * y + n * z
    def fh(P):
        A = np.stack([np.abs(P[..., 0]), P[..., 1], P[..., 2]], -1); d = qosh(kapsula(A, q(-.2, 0, 0), q(.04, 0, 0), .115, .105), qosh(kapsula(A, q(.1, .055, 0), q(.24, .075, .01), .085, .08), kapsula(A, q(.1, -.05, 0), q(.23, -.075, .01), .085, .075), .06), .06)
        for i, (y, l) in enumerate(((.115, .92), (.04, 1.05), (-.035, 1.0), (-.108, .8))):
            p0, p1, p2 = q(.25, y, .005), q(.25 + .13 * l, y * 1.12, .035), q(.25 + .22 * l, y * 1.1, .10); d = qosh(d, qosh(kapsula(A, p0, p1, .046, .043), kapsula(A, p1, p2, .043, .037), .012), .018)
        return qosh(d, qosh(kapsula(A, q(.06, .08, .02), q(.17, .185, .06), .06, .05), kapsula(A, q(.17, .185, .06), q(.27, .20, .085), .049, .041), .012), .035)
    O['panja'] = haykal('panja', fh, (-1.95, -.5, -3.55), (1.95, .45, -2.7), .0125, teri, 3, False); P = np.array([v.co[:] for v in O['panja'].data.vertices]); at = O['panja'].data.color_attributes.new('rang', 'FLOAT_COLOR', 'POINT')
    A = P.copy(); A[:, 0] = abs(A[:, 0]); t = sm(((A - a) @ u - .25) / .22)[:, None]; C = np.array([.76, .37, .215]) * (1 - t * .55) + np.array([.84, .33, .22]) * t * .55; at.data.foreach_set('color', np.c_[C, np.ones(len(C))].astype(np.float32).ravel())
    # yoqa va tugmalar
    N = 48; pr = [(.40, -1.66), (.455, -1.62), (.47, -1.54), (.445, -1.47), (.40, -1.49), (.38, -1.56)]; O['yoqa'] = obj('yoqa', [(r * math.cos(b), r * .98 * math.sin(b) + Y0 + .02, z - .06 * math.cos(b - math.pi / 2) * -1 * (-1)) for r, z in pr for b in np.linspace(0, 2 * math.pi, N, endpoint=False)], [[i * N + k, i * N + (k + 1) % N, (i + 1) * N + (k + 1) % N, (i + 1) * N + k] for i in range(len(pr) - 1) for k in range(N)], koylak); O['yoqa'].modifiers.new('s', 'SUBSURF').render_levels = 2
    from mathutils.bvhtree import BVHTree
    if kamar:                                  # kamar: gavda kesimi bo'yicha halqa + to'qa + halqachalar
        gr = bpy.context.evaluated_depsgraph_get(); gr.update(); bs = [BVHTree.FromObject(O[x], gr) for x in ('koylak', 'shim')]; zk = -2.90; N = 96; hal = []
        for i in range(N):
            b = 2 * math.pi * i / N; d = V((math.cos(b), math.sin(b), 0)); best = 0
            for dz in (-.05, .0, .05):
                for t in bs: h = t.ray_cast(V((0, Y0, zk + dz)) + d * .68, -d)[0]; best = max(best, (V((h.x, h.y - Y0, 0))).length if h else 0)
            hal.append(best)
        hal = np.array(hal); [hal.__setitem__(slice(None), (hal * 2 + np.roll(hal, 1) + np.roll(hal, -1)) / 4) for _ in range(4)]; km = mat('kamar', kamar, .4, Coat_Weight=.3)[0]; te = mat('toqa', (.75, .55, .2), .22, Metallic=1.)[0]
        nq = lambda i, g, z: (math.cos(2 * math.pi * i / N) * (hal[i % N] + g), math.sin(2 * math.pi * i / N) * (hal[i % N] + g) + Y0, z); pr = [(-.03, -.062), (.022, -.066), (.034, -.052), (.034, .052), (.022, .066), (-.03, .062)]
        O['kamar'] = obj('kamar', [nq(i, g, zk + z) for g, z in pr for i in range(N)], [[a * N + i, a * N + (i + 1) % N, (a + 1) * N + (i + 1) % N, (a + 1) * N + i] for a in range(5) for i in range(N)], km)
        yb0 = Y0 - hal[72] - .045; L = []
        def quti(x, y, z, a, b, c): return [(x + sx * a / 2, y + sy * b / 2, z + sz * c / 2) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        for x, z, a, c in ((-.11, 0, .03, .19), (.11, 0, .03, .19), (0, .08, .25, .03), (0, -.08, .25, .03), (.045, 0, .16, .02)): L.append(quti(x, yb0, zk + z, a, .035, c))
        v, f = yuz.birlash(L); O['toqa'] = obj('toqa', v, f, te, False); w = O['toqa'].modifiers.new('b', 'BEVEL'); w.width = .009; w.segments = 3; L = []
        for i in (62, 82, 48, 0, 34, 14, 24): p = np.array(nq(i, .045, zk)); b = 2 * math.pi * i / N; q_, f = quti(0, 0, 0, .02, .055, .2); L.append(([(p[0] + x * math.cos(b) - y * math.sin(b), p[1] + x * math.sin(b) + y * math.cos(b), p[2] + z) for x, y, z in q_], f))
        v, f = yuz.birlash(L); O['halqacha'] = obj('halqacha', v, f, shim, False); w = O['halqacha'].modifiers.new('b', 'BEVEL'); w.width = .006; w.segments = 2
    bv = BVHTree.FromObject(O['koylak'], bpy.context.evaluated_depsgraph_get())
    if kalta_yeng:                             # polo yoqa: bo'yindan ko'krakka qayrilgan ikki qanot
        N = 40; vs = []; bpy.data.objects.remove(O.pop('yoqa'))
        for i in range(N + 1):
            t = i / N; b = -math.pi / 2 + .16 + (2 * math.pi - .32) * t; old = min(t, 1 - t); uch = float(sm(1 - old / .13)); eni = .16 + .06 * uch
            for k, (r_, z_) in enumerate(((.385, -1.60), (.40, -1.50), (.425, -1.475), (.45, -1.50))): vs.append((r_ * math.cos(b), r_ * .98 * math.sin(b) + Y0 + .02, z_ - .05 * uch))
            for k in (.35, .7, 1.):
                r_ = .45 + eni * k; b2 = b + (.10 if t < .5 else -.10) * uch * k * 1.5; x, y = r_ * math.cos(b2), r_ * .98 * math.sin(b2) + Y0 + .02; h = bv.ray_cast(V((x, y, -.6)), V((0, 0, -1)))[0]; z = (h.z if h else -1.7) + .028; vs.append((x, y, max(min(z + .02 * (1 - k), -1.50 - .02 * k), -1.60 - k * (.10 + .20 * uch))))
        O['yoqa'] = obj('yoqa', vs, [[i * 7 + k, i * 7 + 7 + k, i * 7 + 8 + k, i * 7 + 1 + k] for i in range(N) for k in range(6)], koylak); w = O['yoqa'].modifiers.new('q', 'SOLIDIFY'); w.thickness = .024; w.offset = 0; O['yoqa'].modifiers.new('s', 'SUBSURF').render_levels = 2
    tm = mat('tugma', (.9, .87, .8), .3)[0]
    for i in range(2 if kalta_yeng else 3 if kamar else 4):
        z = -1.92 - .29 * i; h = bv.ray_cast(V((0, -3, z)), V((0, 1, 0)))[0]; bpy.ops.mesh.primitive_uv_sphere_add(radius=.042, location=h, scale=(1, .45, 1), segments=20, ring_count=10); b = bpy.context.object; bpy.ops.object.shade_smooth(); b.data.materials.append(tm); b.name = 'tugma%d' % i; O[b.name] = b
    return O
# ---------- suyaklar ----------
def skelet():
    a = bpy.data.armatures.new('skelet'); r = bpy.data.objects.new('skelet', a); bpy.context.collection.objects.link(r); bpy.context.view_layer.objects.active = r; bpy.ops.object.select_all(action='DESELECT'); r.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); E = a.edit_bones
    def b(n, h, t, p=None, ul=False, d=True): e = E.new(n); e.head = h; e.tail = t; e.use_deform = d; e.parent = E[p] if p else None; e.use_connect = ul; return e
    b('asos', (0, Y0, YER), (0, Y0 - .5, YER), d=False); b('tos', J['tos'], J['bel'], 'asos'); b('bel', J['bel'], J['kokrak'], 'tos', True); b('kokrak', J['kokrak'], J['boyin'], 'bel', True); b('boyin', J['boyin'], J['bosh'], 'kokrak', True); b('bosh', J['bosh'], J['tepa'], 'boyin', True)
    for s, q in ((1, '.L'), (-1, '.R')):
        g = lambda k: mir(J[k], s); b('yelka' + q, g('yelka0'), g('yelka'), 'kokrak'); b('qol1' + q, g('yelka'), g('tirsak'), 'yelka' + q, True); b('qol2' + q, g('tirsak'), g('bilak'), 'qol1' + q, True); b('kaft' + q, g('bilak'), g('kaft'), 'qol2' + q, True)
        b('son' + q, g('son'), g('tizza'), 'tos'); b('boldir' + q, g('tizza'), g('toviq'), 'son' + q, True)
        b('ik' + q, g('toviq'), g('toviq') + [0, .35, 0], 'asos', d=False); b('tizza_y' + q, g('tizza') + [0, -1.2, 0], g('tizza') + [0, -1.45, 0], 'asos', d=False)      # boshqaruvchilar oyoqqa bog'lanmagan
        b('tovon' + q, g('toviq'), g('uch'), 'ik' + q); b('uch' + q, g('uch'), g('uch2'), 'tovon' + q, True)
    bpy.ops.object.mode_set(mode='POSE')
    for q in ('.L', '.R'):
        c = r.pose.bones['boldir' + q].constraints.new('IK'); c.target = r; c.subtarget = 'ik' + q; c.pole_target = r; c.pole_subtarget = 'tizza_y' + q; c.chain_count = 2; best = None
        for ang in (0, 90, 180, -90):                                       # qutb burchagi: tizza dam holatdan siljimaydigan qiymat
            c.pole_angle = math.radians(ang); bpy.context.view_layer.update(); e = (r.pose.bones['boldir' + q].head - V(mir(J['tizza'], 1 if q == '.L' else -1))).length
            if best is None or e < best[0]: best = (e, ang)
        c.pole_angle = math.radians(best[1])
        c = r.pose.bones['tovon' + q].constraints.new('COPY_LOCATION'); c.target = r; c.subtarget = 'boldir' + q; c.head_tail = 1      # panja boldirdan uzilmaydi
    bpy.ops.object.mode_set(mode='OBJECT')
    for p in r.pose.bones: p.rotation_mode = 'QUATERNION'
    return r
def seg(P, a, b): h = np.clip(((P - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1); return np.linalg.norm(P - a - h[:, None] * (b - a), axis=1)
def ogirlik(o, r, suyak, kes=.16, auto=False):
    P = np.array([v.co[:] for v in o.data.vertices]); W = np.stack([np.exp(-(seg(P, np.array(r.data.bones[b].head_local), np.array(r.data.bones[b].tail_local)) / kes) ** 2 * .5) + 1e-9 for b in suyak], 1)
    D = np.stack([seg(P, np.array(r.data.bones[b].head_local), np.array(r.data.bones[b].tail_local)) for b in suyak], 1); W = np.exp(-(D - D.min(1, keepdims=True)) / (kes * .5))
    for k, b in enumerate(suyak):                                           # chap suyak o'ng tomonni tortmasin
        if b[:3] == 'qol': W[:, k] *= sm((np.abs(P[:, 0]) - .40 - .12 * sm((-1.95 - P[:, 2]) / .4)) / .2)   # qo'l ko'krak yonini tortmasin
        if b[-2:] == '.L': W[:, k] *= sm(P[:, 0] / .12 + .5)
        if b[-2:] == '.R': W[:, k] *= sm(-P[:, 0] / .12 + .5)
    e = np.array([x.vertices[:] for x in o.data.edges]); n = np.bincount(e.ravel(), minlength=len(P))[:, None]
    W /= W.sum(1, keepdims=True)
    for _ in range(14): S = np.zeros_like(W); np.add.at(S, e[:, 0], W[e[:, 1]]); np.add.at(S, e[:, 1], W[e[:, 0]]); W = W * .4 + S / np.maximum(n, 1) * .6          # Blur
    W /= W.sum(1, keepdims=True)                                             # Auto Normalize
    for k, b in enumerate(suyak):
        g = o.vertex_groups.new(name=b); w = W[:, k]
        for i in np.where(w > .004)[0]: g.add([int(i)], float(w[i]), 'REPLACE')
    m = o.modifiers.new('skelet', 'ARMATURE'); m.object = r; o.parent = r
    if 's' in o.modifiers: o.modifiers.move(len(o.modifiers) - 1, 0)          # Armature Subdivision'dan oldin
def suyakka(o, r, b):
    w = o.matrix_world.copy(); o.parent = r; o.parent_type = 'BONE'; o.parent_bone = b; B = r.data.bones[b]; o.matrix_parent_inverse = (r.matrix_world @ B.matrix_local @ M.Translation((0, B.length, 0))).inverted()
def odam(koylak=(.10, .30, .52), shim=(.20, .15, .10), botinka=(.16, .055, .022), kalta_yeng=False, shorti=False, kamar=None, **k):
    O = yuz.qahramon(**k); bpy.data.objects.remove(O.pop('tana')); bpy.context.view_layer.update(); teri = O['bosh'].data.materials[0]; bosh = [n for n in O if n not in ('boyin', 'boshqaruv')]
    K = kiyimlar(mato('koylak_m', koylak), mato('shim_m', shim, 90, .2), mat('botinka', botinka, .45, Coat_Weight=.15)[0], teri, kalta_yeng, shorti, kamar); r = skelet(); LR = lambda *a: [x + q for x in a for q in ('.L', '.R')]
    ogirlik(K['koylak'], r, ['tos', 'bel', 'kokrak'] + LR('yelka', 'qol1', 'qol2'), .2); ogirlik(K['shim'], r, ['tos'] + LR('son', 'boldir'), .16); ogirlik(K['botinka'], r, LR('tovon', 'uch'), .08); ogirlik(K['tag'], r, LR('tovon', 'uch'), .08); ogirlik(K['panja'], r, LR('kaft'), .1); ogirlik(K['yoqa'], r, ['kokrak', 'boyin'], .5)
    for n, b_, q_ in (('qol_teri', LR('yelka', 'qol1', 'qol2'), .2), ('oyoq_teri', LR('son', 'boldir'), .16), ('paypoq', LR('boldir', 'tovon'), .1), ('kamar', ['tos'], .1), ('halqacha', ['tos'], .1), ('toqa', ['tos'], .1)):
        if n in K: ogirlik(K[n], r, b_, q_); n[-4:] == 'teri' and yuz.rangla(K[n], np.array([v.co[:] for v in K[n].data.vertices]))
    b = O['boyin']; m = b.modifiers.new('skelet', 'ARMATURE'); m.object = r; b.parent = r; b.modifiers.move(len(b.modifiers) - 1, 0); Z = np.array([v.co.z for v in b.data.vertices]); Z += TEP * sm((Z + 1.7) / .6); [setattr(v.co, 'z', z) for v, z in zip(b.data.vertices, Z)]; w1 = sm((Z + 1.68) / .2); w2 = sm((Z + 1.5) / .25)
    for n, w in (('kokrak', 1 - w1), ('boyin', w1 * (1 - w2)), ('bosh', w1 * w2)):
        g = b.vertex_groups.new(name=n); [g.add([i], float(x), 'REPLACE') for i, x in enumerate(w)]
    for n in bosh: suyakka(O[n], r, 'bosh'); O[n].matrix_parent_inverse = O[n].matrix_parent_inverse @ M.Translation((0, 0, TEP))
    for n in list(K):
        if n[:5] == 'tugma': suyakka(K[n], r, 'kokrak' if n[-1] in '01' else 'bel')
    O.update(K); O['skelet'] = r; return O
# ---------- holat va harakat ----------
R3 = lambda x=0, y=0, z=0: (M.Rotation(math.radians(z), 3, 'Z') @ M.Rotation(math.radians(x), 3, 'X') @ M.Rotation(math.radians(y), 3, 'Y'))
def bur(r, b, R, f=None):                                                    # R: dunyo o'qlarida burilish
    B = r.data.bones[b].matrix_local.to_3x3(); p = r.pose.bones[b]; q = (B.inverted() @ R @ B).to_quaternion(); p.rotation_quaternion = q if q.dot(p.rotation_quaternion) >= 0 else -q
    if f is not None: p.keyframe_insert('rotation_quaternion', frame=f, group=b)
def sil(r, b, d, f=None):
    p = r.pose.bones[b]; p.location = r.data.bones[b].matrix_local.to_3x3().inverted() @ V(d)
    if f is not None: p.keyframe_insert('location', frame=f, group=b)
def panja(r, q, y, z=0, th=0, f=None):                                       # th>0: tovon ko'tariladi (uchda aylanadi), th<0: uch ko'tariladi (tovonda aylanadi)
    s = 1 if q == '.L' else -1; A = V(mir(J['toviq'], s)); c = V((A.x, J['uch'][1], YER)) if th > 0 else V((A.x, A.y + .18, YER)); R = R3(x=th); n = c + R @ (A - c); sil(r, 'ik' + q, (n - A) + V((0, y, z)), f); bur(r, 'ik' + q, R, f); bur(r, 'uch' + q, R3(x=-th if th > 0 else 0), f)
def qollar(r, q, old, tir=14, och=0, f=None, yel=0):
    s = 1 if q == '.L' else -1; bur(r, 'yelka' + q, R3(y=yel * s), f); bur(r, 'qol1' + q, R3(x=-old) @ R3(y=(33 - och) * s), f); bur(r, 'qol2' + q, R3(x=-tir) @ R3(y=4 * s), f); bur(r, 'kaft' + q, R3(x=-tir * .25), f)
def yangi(r, n):
    a = bpy.data.actions.new(n); r.animation_data_create().action = a
    for p in r.pose.bones: p.location = (0, 0, 0); p.rotation_quaternion = (1, 0, 0, 0)
    return a
S = .74                                                                      # qadam yarmi
def yurish(r, nom='yurish', kuch=1.):
    a = yangi(r, nom); s = S * kuch
    #      kadr: aloqa 1, tushish 4, o'tish 7, ko'tarilish 10, aloqa 13 ... 25
    oyoq = {0: (-s, 0, -22), 3: (-s * .5, 0, 0), 6: (0, 0, 0), 9: (s * .5, 0, 10), 12: (s, 0, 34), 15: (s * .72, .13, 52), 18: (-s * .1, .2, 30), 21: (-s * .85, .13, -8), 24: (-s, 0, -22)}
    for q, d in (('.L', 0), ('.R', 12)):
        for k in range(-24, 49, 3):
            f = 1 + k
            if 1 <= f + 0 <= 25: panja(r, q, *oyoq[(k + d) % 24], f=f)
    for f in range(1, 26, 3):
        k = (f - 1) / 24 * 2 * math.pi; z = {0: -.09, 3: -.15, 6: -.01, 9: .03}[(f - 1) % 12]; c, sn = math.cos(k), math.sin(k)
        sil(r, 'tos', (.075 * sn, -.02, z * kuch - .02), f); bur(r, 'tos', R3(x=3, z=-9 * c * kuch, y=3.5 * sn), f); bur(r, 'bel', R3(z=6 * c * kuch, y=-2.5 * sn, x=1), f); bur(r, 'kokrak', R3(z=12 * c * kuch, y=-2 * sn, x=1.5), f)
        bur(r, 'boyin', R3(z=-4 * c, x=-2), f); bur(r, 'bosh', R3(z=-5 * c, x=-3 + 2.2 * math.cos(2 * k + .6), y=1.5 * sn), f)
        for q, e in (('.L', -1), ('.R', 1)): w = math.cos(k - .25) * e; qollar(r, q, 4 + 30 * w * kuch, 20 + 14 * w, 2, f, 2 * w)
    return a
def turish(r, nom='turish', L=48):
    a = yangi(r, nom)
    for f in (1, 1 + L // 2, 1 + L):
        n = 1 if f == 1 + L // 2 else 0; sil(r, 'tos', (.05, 0, -.03 - .02 * n), f); bur(r, 'tos', R3(y=2), f); bur(r, 'kokrak', R3(x=-1.5 * n, y=-2), f); bur(r, 'bosh', R3(x=1.5 * n, y=-2), f)
        for q in ('.L', '.R'): panja(r, q, 0, f=f); qollar(r, q, 3 + 1.5 * n, 14, 1 + 2 * n, f)
    return a
def salom(r, nom='salom', q='.R'):                                           # qo'l silkitish
    a = yangi(r, nom); s = -1 if q == '.R' else 1; n = lambda f, o, t, w, h=0: (bur(r, 'yelka' + q, R3(y=-14 * s * o), f), bur(r, 'qol1' + q, R3(x=-18 * o) @ R3(y=(33 - 72 * o) * s), f), bur(r, 'qol2' + q, R3(y=-(74 * t + w) * s) if o > .3 else R3(x=-14) @ R3(y=4 * s), f), bur(r, 'kaft' + q, R3(y=-w * .5 * s, z=0), f), bur(r, 'bosh', R3(y=h * -s, x=-1), f), bur(r, 'kokrak', R3(y=h * .4 * s), f))
    n(1, 0, 0, 0); n(12, 1, .9, 0, 6); [n(12 + 6 * i, 1, .95, 22 * (-1) ** i, 8) for i in range(1, 7)]; n(54, 1, .9, 0, 6); n(66, 0, 0, 0); return a
def ulash(r, qism):                                                          # NLA: (harakat, boshlanish, takror, kirish, chiqish)
    r.animation_data.action = None
    for i, (a, f0, tak, ki, ch) in enumerate(qism):
        t = r.animation_data.nla_tracks.new(); t.name = a.name; st = t.strips.new(a.name, int(f0), a); st.action_frame_start, st.action_frame_end = a.frame_range; st.repeat = tak; st.blend_in = ki; st.blend_out = ch; st.extrapolation = 'HOLD' if i == 0 else 'NOTHING'; st.blend_type = 'REPLACE'
def yer(rang=(.55, .38, .22)):
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, YER)); p = bpy.context.object; p.data.materials.append(mat('yer', rang, .9)[0]); return p

def daraxt(x, y, h=5.5, r_=1.5, seed=1):
    rng = np.random.default_rng(seed); g = np.array([x, y, YER]); T = lambda P: kapsula(P, g, g + [0, 0, h * .62], .24, .13); o = haykal('tana%d' % seed, T, (x - .5, y - .5, YER - .2), (x + .5, y + .5, YER + h * .75), .07, mat('poya', (.16, .085, .045), .9)[0], 3, False)
    n = 900; d = rng.normal(size=(n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); mk = [(g + [rng.uniform(-.8, .8) * r_ * .6, rng.uniform(-.8, .8) * r_ * .6, h * (.62 + .3 * i / 6)], r_ * rng.uniform(.5, .75)) for i in range(7)]; vs, fs = [], []
    for i in range(n * 3):                                                   # barglar: kichik romblar
        c, q = mk[i % 7]; k = d[(i * 7) % n]; p = c + k * q * rng.uniform(.8, 1.05); a = np.cross(k, rng.normal(size=3)); a /= np.linalg.norm(a); b = np.cross(k, a) + k * rng.uniform(-.5, .8); z = rng.uniform(.13, .22); j = len(vs); vs += [p - a * z, p - b * z * .5, p + a * z, p + b * z * .5]; fs.append([j, j + 1, j + 2, j + 3])
    for c, q in mk: pass
    m, b, _ = mat('barg%d' % seed, (.11, .27, .045), .55, Subsurface_Weight=.0); obj('barg%d' % seed, vs, fs, m, False)
    f = lambda P: min_([np.linalg.norm(P - c, axis=-1) - q * .8 for c, q in mk]); min_ = lambda L: np.minimum.reduce(L); haykal('toj%d' % seed, f, (x - 2.5 * r_, y - 2.5 * r_, YER + h * .3), (x + 2.5 * r_, y + 2.5 * r_, YER + h * 1.3), .16, mat('toj', (.05, .14, .02), .8)[0], 4)
def hovli():
    yer((.20, .30, .075)); q = bpy.context.object; rng = np.random.default_rng(3); vs, fs = [], []
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, YER + .012)); y_ = bpy.context.object; y_.scale = (5.2, 60, 1); y_.rotation_euler[2] = math.radians(-24); y_.data.materials.append(mat('yolak', (.52, .36, .22), .95)[0])
    ca, sa = math.cos(math.radians(-24)), math.sin(math.radians(-24))
    for i in range(9000):                                                    # o't
        x, y = rng.uniform(-13, 13), rng.uniform(-9, 8.6); u = x * ca + y * sa
        if abs(u) < 2.65 + rng.uniform(0, .25): continue
        h = rng.uniform(.14, .34); a = rng.uniform(0, 6.28); w = np.array([math.cos(a), math.sin(a), 0]) * .028; b = np.array([rng.normal() * .1, rng.normal() * .1, h]); j = len(vs); p = np.array([x, y, YER]); vs += [p - w, p + w, p + b * .55 + w * .7, p + b, p + b * .55 - w * .7]; fs.append([j, j + 1, j + 2, j + 3, j + 4])
    obj('maysa', vs, fs, mat('maysa', (.17, .36, .06), .6)[0], False)
    dv = lambda P: np.maximum(np.abs(P[..., 1] - 12.2) - .32, np.abs(P[..., 2] - YER - 1.5) - 1.5) + .035 * np.sin(P[..., 0] * 2.1 + P[..., 2] * 3) * np.sin(P[..., 0] * .7) + .05 * np.sin(P[..., 0] * .9) * (P[..., 2] > YER + 2)
    haykal('devor', dv, (-20, 11.4, YER - .3), (22, 13, YER + 3.4), .12, mat('loy', (.56, .37, .22), .95)[0], 5, False)
    KO, YO = mat('eshik', (.03, .19, .33), .5)[0], mat('romyogoch', (.24, .12, .05), .6)[0]     # ko'k darvoza
    for x, z, a, b, d, m in [(5.35 - .78, 1.6, 1.5, 3.0, .12, KO), (5.35 + .78, 1.6, 1.5, 3.0, .12, KO), (5.35 - 1.7, 1.75, .28, 3.5, .5, YO), (5.35 + 1.7, 1.75, .28, 3.5, .5, YO), (5.35, 3.5, 4.0, .32, .6, YO)] + [(5.35 + sx * .78, z, 1.1, .85, .18, KO) for sx in (-1, 1) for z in (.75, 1.75, 2.65)]:
        bpy.ops.mesh.primitive_cube_add(size=1, location=(x, 11.78, YER + z)); q = bpy.context.object; q.scale = (a, d, b); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); w = q.modifiers.new('b', 'BEVEL'); w.width = .04; w.segments = 2; q.data.materials.append(m)
    daraxt(-6.6, 8.8, 7.5, 1.8, 1); daraxt(10.6, 8.6, 7, 1.7, 2); daraxt(-12.5, 15, 9.5, 2.3, 3); daraxt(14, 16, 10, 2.3, 4); daraxt(-1.5, 16.5, 9.5, 2.2, 5)
def kunduz(W=1280, H=720, n=24):
    sc, c = yuz.studiya(W, H, n)
    for l in [o for o in sc.objects if o.type == 'LIGHT']: bpy.data.objects.remove(l)
    t = sc.world.node_tree; g = t.nodes.new('ShaderNodeTexGradient'); co = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeSeparateXYZ'); rp = t.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.elements[0].color = (.78, .86, .92, 1); rp.color_ramp.elements[0].position = .0; rp.color_ramp.elements[1].color = (.16, .40, .80, 1); rp.color_ramp.elements[1].position = .55
    t.links.new(co.outputs['Generated'], mp.inputs[0]); t.links.new(mp.outputs[2], rp.inputs[0]); b = [x for x in t.nodes if x.type == 'BACKGROUND']
    for x in b: t.links.new(rp.outputs[0], x.inputs[0]); x.inputs[1].default_value = .95
    s = bpy.data.objects.new('quyosh', bpy.data.lights.new('quyosh', 'SUN')); s.data.energy = 4.2; s.data.angle = math.radians(2.5); s.data.color = (1, .91, .78); s.rotation_euler = V((.62, .75, -.95)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(s); return sc, c
