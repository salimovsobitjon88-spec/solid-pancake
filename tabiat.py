"""Tabiat: tog', ko'l, o'rmon, o'tloq, ko'prik, quyun, tuman. O'lcham birliksiz; z=0 suv sathi atrofida."""
import bpy, math, numpy as np, jihoz as J
from mathutils import Vector as V, Matrix as M
PI = math.pi; sm = J.sm
def _t(m): t = m.node_tree; return t, t.nodes.new, t.links.new, t.nodes['Principled BSDF']
def shovqin(x, y, sid=0):                       # silliq qiymatli shovqin va hosilasi
    rng = np.random.default_rng(sid); G = rng.uniform(-1, 1, (256, 256)); xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - xi, y - yi; a = lambda i, j: G[(yi + j) & 255, (xi + i) & 255]; s = lambda t: t ** 3 * (t * (6 * t - 15) + 10); d = lambda t: 30 * t * t * (t - 1) ** 2; A, B, C, D = a(0, 0), a(1, 0), a(0, 1), a(1, 1); k = A - B - C + D
    return A + (B - A) * s(u) + (C - A) * s(v) + k * s(u) * s(v), d(u) * (B - A + k * s(v)), d(v) * (C - A + k * s(u))
def relyef(x, y, sid=1, okt=8, mayda=.5):        # nurash ko'rinishi: qiya joyda mayda oktava so'nadi
    h, a, dx, dy = 0, 1., 0, 0; X, Y = x + .35 * shovqin(x * .9, y * .9, 91)[0], y + .35 * shovqin(x * .9 + 7, y * .9, 92)[0]
    for i in range(okt): n, p, q = shovqin(X, Y, sid + i); r = 1 - np.abs(n) * 1.6; dx = dx + p * a; dy = dy + q * a; h = h + a * r / (1 + .55 * (dx * dx + dy * dy)); a *= mayda; X, Y = (X * 1.62 - Y * 1.18) + 3.1, (X * 1.18 + Y * 1.62) + 1.7
    return h
def tuman(m, rang=(.62, .72, .84), boshi=60, oxiri=420, kuch=.85, nur=.75):
    """havo perspektivasi: kameradan uzoqlashgan sari material osmon rangiga o'tadi (hajmli tumandan ancha tez, donasiz)"""
    t = m.node_tree; o = t.nodes['Material Output']; s = o.inputs[0].links[0].from_socket; c = t.nodes.new('ShaderNodeCameraData'); r = t.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = boshi; r.inputs[2].default_value = oxiri; r.inputs[4].default_value = kuch; e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*rang, 1); e.inputs[1].default_value = nur; x = t.nodes.new('ShaderNodeMixShader'); L = t.links.new; L(c.outputs['View Distance'], r.inputs[0]); L(r.outputs[0], x.inputs[0]); L(s, x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0]); return m
def tog_mat(n='tog', ot=(.10, .19, .035), qoya=((.20, .17, .145), (.40, .35, .29)), qor=None, ot_z=60., tm=None, k=1.):
    """qiyalik (normal z) bo'yicha o't/qoya, balandlik bo'yicha qor; qor: qor boshlanadigan z"""
    m = J.mat(n, rough=.9); t, N, L, B = _t(m); g = N('ShaderNodeNewGeometry'); s = N('ShaderNodeSeparateXYZ'); p = N('ShaderNodeSeparateXYZ'); L(g.outputs['Normal'], s.inputs[0]); L(g.outputs['Position'], p.inputs[0]); z = N('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = .16 / k; z.inputs['Detail'].default_value = 9; L(g.outputs['Position'], z.inputs['Vector']); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.03 / k, .03 / k, .55 / k); q = N('ShaderNodeTexNoise'); q.inputs['Detail'].default_value = 6; q.inputs['Scale'].default_value = 1; L(g.outputs['Position'], mp.inputs[0]); L(mp.outputs[0], q.inputs['Vector'])
    def mth(op, a, b, c=False): x = N('ShaderNodeMath'); x.operation = op; x.use_clamp = c; [L(v, x.inputs[i]) if hasattr(v, 'links') else setattr(x.inputs[i], 'default_value', v) for i, v in enumerate((a, b))]; return x.outputs[0]
    def rmp(v, a, b): r = N('ShaderNodeMapRange'); r.inputs[1].default_value = a; r.inputs[2].default_value = b; L(v, r.inputs[0]); return r.outputs[0]
    def mix(f, a, b): x = N('ShaderNodeMix'); x.data_type = 'RGBA'; L(f, x.inputs[0]); [L(v, x.inputs[6 + i]) if hasattr(v, 'links') else setattr(x.inputs[6 + i], 'default_value', (*v, 1)) for i, v in enumerate((a, b))]; return x.outputs[2]
    nz = mth('ADD', s.outputs[2], mth('MULTIPLY', mth('SUBTRACT', z.outputs[0], .5), .35)); qo = mix(q.outputs[0], *qoya); ut = mix(rmp(z.outputs[0], .35, .65), tuple(v * .62 for v in ot), tuple(min(1, v * 1.35) for v in ot)); f = mth('MULTIPLY', rmp(nz, .70, .84), rmp(p.outputs[2], ot_z * 1.25, ot_z * .7)); C = mix(f, qo, ut)
    if qor is not None: zq = mth('ADD', p.outputs[2], mth('MULTIPLY', mth('SUBTRACT', z.outputs[0], .5), qor * .5)); C = mix(mth('MULTIPLY', rmp(zq, qor * .92, qor * 1.08), rmp(nz, .42, .60)), C, (.86, .89, .94))
    qi = mix(rmp(p.outputs[2], .3 * k, 1.5 * k), (.42, .36, .26), C); L(qi, B.inputs['Base Color']); b = N('ShaderNodeBump'); b.inputs['Strength'].default_value = .55; b.inputs['Distance'].default_value = 1.2 * k; L(z.outputs[0], b.inputs['Height']); L(b.outputs[0], B.inputs['Normal']); tm is not None and tuman(m, **tm); return m
class Yer:
    """balandlik funksiyasi + mesh: Yer(f, ...).z(x, y) daraxt va uylarni yerga qo'yish uchun"""
    def __init__(s, f, x0, x1, y0, y1, n=420, m=None):
        s.f = f; X, Y = np.meshgrid(np.linspace(x0, x1, n), np.linspace(y0, y1, n)); Z = f(X, Y); vs = np.stack([X, Y, Z], -1).reshape(-1, 3); i = np.arange(n * n).reshape(n, n); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); d = bpy.data.meshes.new('yer'); d.vertices.add(len(vs)); d.vertices.foreach_set('co', vs.astype(np.float32).ravel()); d.loops.add(q.size); d.loops.foreach_set('vertex_index', q.ravel()); d.polygons.add(len(q)); d.polygons.foreach_set('loop_start', np.arange(0, q.size, 4)); d.update(); d.polygons.foreach_set('use_smooth', np.ones(len(q), bool)); s.o = bpy.data.objects.new('yer', d); bpy.context.collection.objects.link(s.o); m and d.materials.append(m)
    def z(s, x, y): return float(s.f(np.array([x], float), np.array([y], float))[0])
    def nz(s, x, y, e=.4): return 1 / math.sqrt(1 + ((s.z(x + e, y) - s.z(x - e, y)) / 2 / e) ** 2 + ((s.z(x, y + e) - s.z(x, y - e)) / 2 / e) ** 2)
def kol(z=0., x=400, y=400, joy=(0, 0), rang=(.012, .055, .065), tolqin=.12, kattalik=1., kadr=None, tm=None):
    m = J.mat('kol', rang, .04, IOR=1.33, Specular_IOR_Level=.6); t, N, L, B = _t(m); c = N('ShaderNodeNewGeometry'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.55 / kattalik, 1.5 / kattalik, 1); n = N('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.inputs['Detail'].default_value = 4; n.inputs['Scale'].default_value = 1; b = N('ShaderNodeBump'); b.inputs['Strength'].default_value = tolqin; b.inputs['Distance'].default_value = .5 * kattalik; L(c.outputs['Position'], mp.inputs[0]); L(mp.outputs[0], n.inputs['Vector']); L(n.outputs[0], b.inputs['Height']); L(b.outputs[0], B.inputs['Normal'])
    if kadr: n.inputs['W'].default_value = 0; n.inputs['W'].keyframe_insert('default_value', frame=1); n.inputs['W'].default_value = kadr / 24 * .6; n.inputs['W'].keyframe_insert('default_value', frame=kadr)
    tm is not None and tuman(m, **tm); return J.quti(x, y, .02, (*joy, z), m, 0)
def _barg_rang(n, a, b, tm=None):
    m = J.mat(n, a, .6); t, N, L, B = _t(m); o = N('ShaderNodeObjectInfo'); g = N('ShaderNodeNewGeometry'); x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[6].default_value = (*a, 1); x.inputs[7].default_value = (*b, 1); s = N('ShaderNodeMath'); s.operation = 'ADD'; h = N('ShaderNodeMath'); h.operation = 'MULTIPLY'; h.inputs[1].default_value = .5; L(o.outputs['Random'], s.inputs[0]); L(g.outputs['Random Per Island'], s.inputs[1]); L(s.outputs[0], h.inputs[0]); L(h.outputs[0], x.inputs[0]); L(x.outputs[2], B.inputs['Base Color']); tm is not None and tuman(m, **tm); return m
def archa_mesh(sid=0, h=6., tm=None, qor=False):  # archa: qavat-qavat osilgan shoxlar
    rng = np.random.default_rng(sid); vs, fs, mi = [], [], []; n = 15
    for i in range(6): vs += [(.13 * (1 - i / 6) * math.cos(a), .13 * (1 - i / 6) * math.sin(a), h * .95 * i / 5) for a in np.linspace(0, 2 * PI, 6, endpoint=False)]
    fs += [(i * 6 + j, i * 6 + (j + 1) % 6, i * 6 + 6 + (j + 1) % 6, i * 6 + 6 + j) for i in range(5) for j in range(6)]; mi += [0] * 30
    for i in range(n):
        t = i / (n - 1); z = h * (.12 + .86 * t); R = h * .235 * (1 - t) ** .85 + .06; k = int(13 - 7 * t)
        for j in range(k):
            a = 2 * PI * (j + rng.uniform(-.25, .25)) / k + i * .7; r = R * rng.uniform(.82, 1.12); w = r * .30 + .04; d = np.array([math.cos(a), math.sin(a), 0]); q = np.array([-d[1], d[0], 0]); b = len(vs); dz = -.42 * r
            vs += [d * .02 + (0, 0, z + .12 * r), d * r * .5 + q * w + (0, 0, z + dz * .52 - .05 * r), d * r * .55 + (0, 0, z + dz * .28), d * r * .5 - q * w + (0, 0, z + dz * .52 - .05 * r), d * r * .86 + q * w * .62 + (0, 0, z + dz * 1.0), d * r * 1.05 + (0, 0, z + dz * .82), d * r * .86 - q * w * .62 + (0, 0, z + dz * 1.0)]; fs += [(b, b + 1, b + 2), (b, b + 2, b + 3), (b + 1, b + 4, b + 5, b + 2), (b + 2, b + 5, b + 6, b + 3)]; mi += [1] * 4
    o = J.obj('archa%d' % sid, vs, fs, J.mat('archa_tana', (.12, .07, .04), .9), False); o.data.materials.append(_barg_rang('archa_barg', (.016, .055, .022), (.045, .12, .035), tm)); o.data.polygons.foreach_set('material_index', mi); d = o.data; bpy.data.objects.remove(o); return d
def daraxt_mesh(sid=0, h=5., barg=((.05, .16, .02), (.16, .30, .04)), nom='yashil', zich=900, tm=None, egri=.25):
    """bargli daraxt: tarmoqlanadigan shoxlar (rekursiv) + shox uchlariga sochilgan barg tekisliklari"""
    rng = np.random.default_rng(sid); L, U = [], []; tm_ = J.mat('tana_y', (.13, .085, .055), .95)
    def shox(p, d, l, r, k):
        yo = [p]; dd = d
        for i in range(4): dd = (dd + V(rng.normal(0, egri, 3)) * .5 + V((0, 0, .06))).normalized(); yo.append(yo[-1] + dd * l / 4)
        L.append(J.nay(yo, [r * (1 - .1 * i) for i in range(5)], tm_, 8 if k < 2 else 4)); 
        if k >= 2: U.extend(yo[1:])
        if k < 4:
            for j in range(3 if k else 4): a = 2 * PI * (j + rng.uniform(-.2, .2)) / (3 if k else 4) + k; o_ = dd.orthogonal().normalized(); o_ = M.Rotation(a, 3, dd) @ o_; shox(yo[-1 if j else -2], (dd * rng.uniform(.5, .9) + o_ * rng.uniform(.55, .95)).normalized(), l * rng.uniform(.62, .82), r * .55, k + 1)
    shox(V((0, 0, -.1)), V((0, 0, 1)), h * .34, h * .032, 0); o = J.bir('d', L); vs, fs = [], []
    for i in range(zich):
        c = U[rng.integers(len(U))] + V(rng.normal(0, h * .035, 3)); s = h * .0135 * rng.uniform(.7, 1.3); n = V(rng.normal(0, 1, 3)).normalized(); a = n.orthogonal().normalized(); b = n.cross(a); j = len(vs); vs += [c - a * s * 1.5, c + b * s * .8, c + a * s * 1.6 + n * s * .3, c - b * s * .8]; fs.append((j, j + 1, j + 2, j + 3))
    q = J.obj('b', vs, fs, _barg_rang('barg_' + nom, *barg, tm), False); d = J.bir('daraxt', [o, q]).data; bpy.data.objects.remove(bpy.data.objects['daraxt']); return d
def ot_mesh(sid=0, n=70, h=.32, r=.5, gul=0, rang=((.06, .16, .015), (.19, .33, .045))):
    rng = np.random.default_rng(sid); vs, fs, mi = [], [], []; gr = [(.85, .10, .06), (.92, .75, .10), (.80, .80, .85), (.45, .18, .65)]
    for i in range(n):
        x, y = rng.normal(0, r * .5, 2); a = rng.uniform(0, 2 * PI); l = h * rng.uniform(.5, 1.2); w = .016 * h / .32; b = np.array([math.cos(a), math.sin(a), 0]); q = np.array([-b[1], b[0], 0]); e = rng.uniform(.15, .6) * l; k = len(vs); p = np.array([x, y, 0]); vs += [p - q * w, p + q * w, p + b * e * .3 + q * w * .8 + (0, 0, l * .55), p + b * e + (0, 0, l * .95), p + b * e * .3 - q * w * .8 + (0, 0, l * .55)]; fs.append((k, k + 1, k + 2, k + 3, k + 4)); mi.append(0)
    for i in range(gul):                          # besh bargli gul
        x, y = rng.normal(0, r * .5, 2); l = h * rng.uniform(.9, 1.35); c = rng.integers(4) + 1; s = .05 * h / .32; k = len(vs); vs += [(x - .004, y, 0), (x + .004, y, 0), (x, y, l)]; fs.append((k, k + 1, k + 2)); mi.append(0)
        for j in range(5): a = 2 * PI * j / 5; k = len(vs); f = lambda t, g, u: (x + g * s * math.cos(a + t), y + g * s * math.sin(a + t), l + u * s); vs += [(x, y, l), f(-.5, .7, .25), f(0, 1.1, .35), f(.5, .7, .25)]; fs.append((k, k + 1, k + 2, k + 3)); mi.append(c)
    o = J.obj('ot%d' % sid, vs, fs, _barg_rang('ot', *rang), False); [o.data.materials.append(J.mat('gul_r%d' % i, g, .6)) for i, g in enumerate(gr)]; o.data.polygons.foreach_set('material_index', mi); d = o.data; bpy.data.objects.remove(o); return d
def sep(meshlar, joylar, nom='sepilgan', sid=0, h=(.8, 1.25), egil=.04):
    """bir xil meshning yengil nusxalari (linked): joylar = [(x, y, z), ...]"""
    rng = np.random.default_rng(sid); c = bpy.data.collections.new(nom); bpy.context.scene.collection.children.link(c)
    for p in joylar: o = bpy.data.objects.new(nom, meshlar[rng.integers(len(meshlar))]); o.location = p; o.rotation_euler = (rng.normal(0, egil), rng.normal(0, egil), rng.uniform(0, 2 * PI)); o.scale = (rng.uniform(*h),) * 3; c.objects.link(o)
    return c
def tosh_mesh(sid=0, r=.5, rang=(.27, .25, .22)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=4, radius=1); o = bpy.context.object; rng = np.random.default_rng(sid); P = np.array([v.co[:] for v in o.data.vertices]); N = P.copy()
    for i in range(14): n = rng.normal(0, 1, 3); n /= np.linalg.norm(n); d = rng.uniform(.55, .85); e = np.maximum(0, P @ n - d); P -= e[:, None] * n * .93
    P *= r * np.array([1.2, 1, .75]); P += N * r * .03 * np.sin(P[:, :1] * 14 / r + 3) * np.sin(P[:, 1:2] * 11 / r); o.data.vertices.foreach_set('co', P.astype(np.float32).ravel()); m = J.mat('tosh_t', rang, .9); o.data.materials.append(m); d = o.data; bpy.data.objects.remove(o); return d
def koprik(a, b, eni=1.6, egi=.6, qoziq=1.6, **k):   # yog'och ko'prik: a -> b, taxtalar, ustun, to'siq
    a, b = V(a), V(b); d = b - a; l = d.xy.length; n = max(4, int(l / .24)); m = J.yogoch('eski_yogoch', (.16, .10, .06), (.36, .25, .16), (1, 12, 1), .8); L = []; rng = np.random.default_rng(1); az = math.atan2(d.y, d.x); z = lambda t: a.z + d.z * t + egi * math.sin(PI * t)
    for i in range(n): t = (i + .5) / n; o = J.quti(.21, eni + rng.uniform(-.08, .08), .06, (0, 0, 0), m, .01, 2); o.data.transform(M.Translation((l * t, rng.uniform(-.03, .03), z(t))) @ M.Rotation(rng.normal(0, .015), 4, 'Z') @ M.Rotation(-math.atan((z(t + .01) - z(t - .01)) / (.02 * l)), 4, 'Y')); L.append(o)
    k_ = max(2, int(l / 1.6)); f = lambda t, s, h: (l * t, s * (eni / 2 - .06), z(t) + h)
    for s in (1, -1):
        L += [J.nay([f(i / k_, s, -qoziq), f(i / k_, s, .95)], .055, m, 8) for i in range(k_ + 1)]; T = np.linspace(0, 1, 24); L += [J.nay([f(t, s, h) for t in T], r, m, 8) for h, r in ((.88, .04), (.48, .03), (-.09, .06))]
    o = J.bir('koprik', L); o.matrix_world = M.Translation((a.x, a.y, 0)) @ M.Rotation(az, 4, 'Z'); return o
def quyun(joy=(0, 0, 0), h=30., r=9., rang=(.50, .38, .25), zich=1.1, kadr=None):
    """quyun: hajm ichida markaz egri, radius balandlikka bog'liq, shovqin burama koordinatada. kadr: aylanish animatsiyasi oxiri"""
    m = bpy.data.materials.new('quyun'); m.use_nodes = True; t = m.node_tree; N, L = t.nodes.new, t.links.new; t.nodes.remove(t.nodes['Principled BSDF']); g = N('ShaderNodeTexCoord'); s = N('ShaderNodeSeparateXYZ'); L(g.outputs['Object'], s.inputs[0])
    def F(op, a, b=0., c=0., cl=False): x = N('ShaderNodeMath'); x.operation = op; x.use_clamp = cl; [L(v, x.inputs[i]) if hasattr(v, 'links') else setattr(x.inputs[i], 'default_value', v) for i, v in enumerate((a, b, c))]; return x.outputs[0]
    u = F('DIVIDE', s.outputs[2], h); w = N('ShaderNodeValue'); w.outputs[0].default_value = 0
    if kadr: w.outputs[0].keyframe_insert('default_value', frame=1); w.outputs[0].default_value = -kadr / 24 * 2.6; w.outputs[0].keyframe_insert('default_value', frame=kadr)
    X = F('SUBTRACT', s.outputs[0], F('MULTIPLY', F('SINE', F('MULTIPLY', u, 5.2)), r * .16)); Y = F('SUBTRACT', s.outputs[1], F('MULTIPLY', F('SINE', F('MULTIPLY_ADD', u, 4.1, 1.)), r * .12)); R = F('SQRT', F('ADD', F('MULTIPLY', X, X), F('MULTIPLY', Y, Y))); A = F('ARCTAN2', Y, X); R0 = F('MULTIPLY', r, F('ADD', F('MULTIPLY_ADD', F('POWER', F('MAXIMUM', u, 0.), 2.4), .78, .11), F('MULTIPLY', F('POWER', F('SUBTRACT', 1., u, cl=True), 14.), .34))); q = F('DIVIDE', R, R0); B = F('ADD', F('ADD', A, w.outputs[0]), F('MULTIPLY', u, 9.))
    c = N('ShaderNodeCombineXYZ'); L(F('MULTIPLY', F('COSINE', B), F('MULTIPLY', q, 1.3)), c.inputs[0]); L(F('MULTIPLY', F('SINE', B), F('MULTIPLY', q, 1.3)), c.inputs[1]); L(F('MULTIPLY', u, 9.), c.inputs[2]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.5; n.inputs['Detail'].default_value = 6; n.inputs['Roughness'].default_value = .62; L(c.outputs[0], n.inputs['Vector'])
    e = F('SUBTRACT', F('ADD', 1.0, F('MULTIPLY', F('SUBTRACT', n.outputs[0], .5), 2.6)), q); D = F('MULTIPLY', F('MULTIPLY', e, 3., cl=True), F('MULTIPLY', F('MULTIPLY', F('SUBTRACT', 1., u), 7., cl=True), F('MULTIPLY', F('ADD', u, .0), 60., cl=True))); v = N('ShaderNodeVolumePrincipled'); v.inputs['Color'].default_value = (*rang, 1); v.inputs['Anisotropy'].default_value = .2; 
    # dars 53565: pastda yoyilgan chang halqasi, mayda qum donadorligi, rang shovqinga bog'liq
    n2 = N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 5.; n2.inputs['Detail'].default_value = 5; n2.inputs['Roughness'].default_value = .75; L(c.outputs[0], n2.inputs['Vector'])
    ch = F('MULTIPLY', F('SUBTRACT', 1., F('DIVIDE', R, r * 1.55), cl=True), F('SUBTRACT', 1., F('MULTIPLY', u, F('ADD', 7., F('MULTIPLY', n.outputs[0], 14.))), cl=True)); ch = F('MULTIPLY', ch, F('MULTIPLY', F('SUBTRACT', n2.outputs[0], .36), 2.2, cl=True))
    D = F('ADD', F('MULTIPLY', D, F('MULTIPLY_ADD', n2.outputs[0], 1.5, .25)), F('MULTIPLY', ch, 1.3))
    rr = N('ShaderNodeValToRGB'); rr.color_ramp.elements[0].position = .36; rr.color_ramp.elements[1].position = .64; rr.color_ramp.elements[0].color = (*[k * .62 for k in rang], 1); rr.color_ramp.elements[1].color = (*[min(1, k * 1.25) for k in rang], 1); L(n.outputs[0], rr.inputs[0]); L(rr.outputs[0], v.inputs['Color'])
    L(F('MULTIPLY', D, zich * 12 / r), v.inputs['Density']); o_ = t.nodes['Material Output']; L(v.outputs[0], o_.inputs['Volume']); o = J.quti(r * 3.4, r * 3.4, h, (0, 0, h / 2), m, 0); o.name = 'quyun'; o.location = (joy[0], joy[1], joy[2] + .04); return o   # yer bilan bir tekislikda qolmasin
def osmon(sc, quyosh=(35., 220.), kuch=.28, rang=((.72, .80, .88), (.12, .30, .66)), bulut=.45, nur=4., nur_rang=(1, .90, .76), kadr=None):
    """gradient osmon + shovqinli bulut + quyosh. quyosh=(balandlik, azimut) gradusda"""
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); N, L = t.nodes.new, t.links.new; g = N('ShaderNodeTexCoord'); s = N('ShaderNodeSeparateXYZ'); L(g.outputs['Generated'], s.inputs[0]); r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].color = (*rang[0], 1); e[1].color = (*rang[1], 1); e[1].position = .5; L(s.outputs[2], r.inputs[0])
    d = N('ShaderNodeVectorMath'); d.operation = 'DIVIDE'; c = N('ShaderNodeCombineXYZ'); a = N('ShaderNodeMath'); a.operation = 'ADD'; a.inputs[1].default_value = .12; L(s.outputs[2], a.inputs[0]); [L(a.outputs[0], c.inputs[i]) for i in (0, 1, 2)]; L(g.outputs['Generated'], d.inputs[0]); L(c.outputs[0], d.inputs[1]); n = N('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.inputs['Scale'].default_value = .9; n.inputs['Detail'].default_value = 8; n.inputs['Roughness'].default_value = .56; L(d.outputs[0], n.inputs['Vector']); q = N('ShaderNodeMapRange'); q.interpolation_type = 'SMOOTHSTEP'; q.inputs[1].default_value = .66 - .25 * bulut; q.inputs[2].default_value = .86 - .25 * bulut; L(n.outputs[0], q.inputs[0]); u = N('ShaderNodeMapRange'); u.inputs[1].default_value = .01; u.inputs[2].default_value = .16; L(s.outputs[2], u.inputs[0]); k = N('ShaderNodeMath'); k.operation = 'MULTIPLY'; L(q.outputs[0], k.inputs[0]); L(u.outputs[0], k.inputs[1])
    if kadr: n.inputs['W'].default_value = 0; n.inputs['W'].keyframe_insert('default_value', frame=1); n.inputs['W'].default_value = kadr / 24 * .02; n.inputs['W'].keyframe_insert('default_value', frame=kadr)
    x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[7].default_value = (.95, .95, .96, 1); L(k.outputs[0], x.inputs[0]); L(r.outputs[0], x.inputs[6]); b = N('ShaderNodeBackground'); b.inputs[1].default_value = kuch * 3.4; L(x.outputs[2], b.inputs[0]); o = N('ShaderNodeOutputWorld'); L(b.outputs[0], o.inputs[0]); h, az = math.radians(quyosh[0]), math.radians(quyosh[1]); l = bpy.data.objects.new('quyosh', bpy.data.lights.new('quyosh', 'SUN')); l.data.energy = nur; l.data.angle = .03; l.data.color = nur_rang; l.rotation_euler = V((-math.sin(az) * math.cos(h), -math.cos(az) * math.cos(h), -math.sin(h))).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(l); return l
def tuman_parda(joy, eni=60., boy=14., rang=(.80, .85, .90), nur=.8, zich=.75, sid=0, chet=8., kadr=None, tezlik=.25):
    """tog' oralig'idagi yengil tuman pardasi (dars 53605): yuzasi -y ga qaraydi. chet: tog'ga shu masofada AO bilan so'nadi, kesishgan chiziq ko'rinmaydi"""
    m = bpy.data.materials.new('tuman_parda'); m.use_nodes = True; t = m.node_tree; N, L = t.nodes.new, t.links.new; t.nodes.remove(t.nodes['Principled BSDF'])
    def F(op, a, b=0., cl=False): x = N('ShaderNodeMath'); x.operation = op; x.use_clamp = cl; [L(v, x.inputs[i]) if hasattr(v, 'links') else setattr(x.inputs[i], 'default_value', v) for i, v in enumerate((a, b))]; return x.outputs[0]
    def R(v, a, b): r = N('ShaderNodeMapRange'); r.interpolation_type = 'SMOOTHSTEP'; r.inputs[1].default_value = a; r.inputs[2].default_value = b; L(v, r.inputs[0]); return r.outputs[0]
    g = N('ShaderNodeTexCoord'); p = N('ShaderNodeMapping'); p.inputs['Location'].default_value = (-.5, -.5, 0); L(g.outputs['UV'], p.inputs[0]); d = N('ShaderNodeVectorMath'); d.operation = 'LENGTH'; L(p.outputs[0], d.inputs[0]); yum = R(F('SUBTRACT', .5, d.outputs['Value']), 0., .42)
    q = N('ShaderNodeMapping'); q.inputs['Scale'].default_value = (eni / boy * .8, 1.7, 1); L(g.outputs['UV'], q.inputs[0]); n = N('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.inputs['Scale'].default_value = 1.6; n.inputs['Detail'].default_value = 7; n.inputs['Roughness'].default_value = .55; L(q.outputs[0], n.inputs['Vector']); w = n.inputs['W']; w.default_value = sid * 7.3
    if kadr: w.keyframe_insert('default_value', frame=1); w.default_value += kadr / 24 * tezlik * .3; w.keyframe_insert('default_value', frame=kadr)
    a = N('ShaderNodeAmbientOcclusion'); a.samples = 8; a.inputs['Distance'].default_value = chet; al = F('MULTIPLY', F('MULTIPLY', yum, R(n.outputs[0], .34, .66)), F('MULTIPLY', R(a.outputs['AO'], .45, .95), zich))
    e = N('ShaderNodeEmission'); e.inputs[0].default_value = (*rang, 1); e.inputs[1].default_value = nur; tr = N('ShaderNodeBsdfTransparent'); x = N('ShaderNodeMixShader'); L(al, x.inputs[0]); L(tr.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2]); L(x.outputs[0], t.nodes['Material Output'].inputs[0])
    b = bpy.data.meshes.new('tuman_parda'); b.from_pydata([(-eni / 2, 0, 0), (eni / 2, 0, 0), (eni / 2, 0, boy), (-eni / 2, 0, boy)], [], [(0, 1, 2, 3)]); u = b.uv_layers.new(); [setattr(u.data[i], 'uv', c) for i, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]; b.materials.append(m)
    o = bpy.data.objects.new('tuman_parda', b); o.location = joy; o.visible_shadow = False; bpy.context.scene.collection.objects.link(o); bpy.context.scene.cycles.transparent_max_bounces = 30; return o
