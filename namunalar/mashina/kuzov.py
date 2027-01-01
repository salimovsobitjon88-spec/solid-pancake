"""Original sport kupe (brendsiz). Audi darslari usuli: siyrak to'r (cage) + Subdivision, har panel alohida, orasida tirqish, cheti ichkariga bukilgan. 1 birlik = 1 m, old tomoni -x"""
import bpy, bmesh, math, sys, os, time
import numpy as np
from mathutils import Vector as V
AF, AR, WZ, RA = -1.32, 1.34, .345, .392
def arch(c): return [c - RA - .014, c - RA, c - .325, c - .19, c, c + .19, c + .325, c + RA, c + RA + .014]
X = np.array([-2.06, -1.90] + arch(AF) + [-.72, -.36, .02, .46, .70] + arch(AR) + [1.93, 2.10]); NS, NR = len(X), 11
kub = lambda k, v, x: np.interp(x, k, v) if len(k) < 3 else _sp(k, v, x)
def _sp(k, v, x):                                                  # monoton kub (Fritsch-Carlson): sakramaydi
    k, v = np.array(k, float), np.array(v, float); h = np.diff(k); d = np.diff(v) / h; m = np.r_[d[0], np.where(d[:-1] * d[1:] > 0, 2 * d[:-1] * d[1:] / (d[:-1] + d[1:] + 1e-12), 0), d[-1]]
    i = np.clip(np.searchsorted(k, x) - 1, 0, len(h) - 1); t = (np.clip(x, k[0], k[-1]) - k[i]) / h[i]; return (2 * t**3 - 3 * t**2 + 1) * v[i] + (t**3 - 2 * t**2 + t) * h[i] * m[i] + (-2 * t**3 + 3 * t**2) * v[i + 1] + (t**3 - t**2) * h[i] * m[i + 1]
K = dict(
 z0=([-2.06, -1.7, -1.32, -.92, -.72, -.36, .02, .30, .70, 1.15, 1.6, 2.10], [.640, .738, .808, .872, .905, 1.060, 1.185, 1.205, 1.165, 1.060, .965, .930]),
 z3=([-2.06, -1.7, -1.32, -.92, -.72, -.36, .02, .30, .70, 1.15, 1.6, 2.10], [.625, .722, .790, .850, .880, 1.030, 1.140, 1.155, 1.110, 1.010, .945, .922]),
 y3=([-2.06, -1.32, -.92, -.72, -.36, .02, .46, .70, 1.15, 1.6, 2.10], [.52, .60, .63, .655, .615, .575, .565, .570, .600, .640, .620]),
 z4=([-2.06, -1.7, -1.32, -.92, -.36, .46, .95, 1.34, 1.75, 2.10], [.600, .730, .812, .826, .838, .880, .925, .945, .930, .905]),
 y4=([-2.06, -1.7, -1.32, -.92, -.36, .46, .95, 1.34, 1.75, 2.10], [.70, .775, .805, .800, .790, .785, .795, .815, .800, .745]),
 z5=([-2.06, -1.7, -1.32, -.92, -.36, .46, .95, 1.34, 1.75, 2.10], [.560, .672, .742, .740, .748, .796, .850, .872, .862, .840]),
 y5=([-2.06, -1.7, -1.32, -.92, -.36, .46, .95, 1.34, 1.75, 2.10], [.785, .895, .938, .905, .880, .895, .950, .975, .935, .850]),
 y7=([-2.06, -1.7, -1.32, -.92, -.36, .46, .95, 1.34, 1.75, 2.10], [.835, .950, .972, .945, .905, .905, .965, 1.000, .960, .865]),
 y9=([-2.06, -1.7, -1.32, -.92, -.36, .46, .95, 1.34, 1.75, 2.10], [.800, .938, .965, .948, .925, .925, .958, .990, .945, .835]))
def silliq(kv, x, sg=.085):
    t = np.linspace(-2.6, 2.6, 1041); k, v = kv; y = _sp(k, v, t); a = (v[1] - v[0]) / (k[1] - k[0]); b = (v[-1] - v[-2]) / (k[-1] - k[-2]); y = np.where(t < k[0], v[0] + a * (t - k[0]), np.where(t > k[-1], v[-1] + b * (t - k[-1]), y)); w = np.exp(-.5 * ((np.arange(-60, 61) * .005) / sg) ** 2); return np.interp(x, t, np.convolve(np.pad(y, 60, 'edge'), w / w.sum(), 'valid'))
def tor():
    P = np.zeros((NS, NR, 3)); g = {k: silliq(v, X) + (silliq(v, X, .20) - silliq(v, X)) * np.clip((-.80 - X) / .25, 0, 1) for k, v in K.items()}
    for s, x in enumerate(X):
        b = .165
        for c in (AF, AR):
            d = abs(x - c)
            if d <= RA + .001: b = WZ + math.sqrt(max(RA**2 - d * d, 0))
        b = b if b > .17 else (.190 if x < -1.72 else .250 if x > 1.74 else .165); q = .09 * max(0, 1 - abs(x + .6) / .55)
        ku = .010 * max(0, 1 - ((x + 1.35) / .80) ** 2) ** 2                                         # kapot qirrasi
        for r, f in ((0, 0), (1, .36), (2, .72), (3, 1.)): P[s, r] = x - q * (1 - f * f), g['y3'][s] * f, g['z0'][s] + (g['z3'][s] - g['z0'][s]) * f ** 2.2 + (ku if r == 2 else -ku * .5 if r < 2 else 0)
        t = .30; P[s, 4] = x, g['y3'][s] + (g['y4'][s] - g['y3'][s]) * t * .62, g['z3'][s] + (g['z4'][s] - g['z3'][s]) * t * .42      # tom qirrasi (ustun)
        P[s, 5] = x, g['y4'][s], g['z4'][s]; P[s, 6] = x, g['y5'][s], g['z5'][s]
        zt, y5, y7, y9 = g['z5'][s], g['y5'][s], g['y7'][s], g['y9'][s]                          # yon yuza faqat (x, z) ga bogʻliq: gʻildirak kesigi uni ezmaydi
        for r, f in ((7, .20), (8, .46), (9, .78), (10, 1.)):
            z = zt + (b - zt) * f; h = (zt - z) / (zt - .18); y = _sp([0, .2, .46, .78, 1.05], [y5, .45 * y5 + .55 * y7 + .004, y7, .5 * (y7 + y9) - .006, y9], np.array([h]))[0]; d = min(abs(math.hypot(x - c, z - WZ) - RA) for c in (AF, AR)); P[s, r] = x, y + .012 * max(0, 1 - d / .09) ** 2, z
    return P
OLD_X = lambda c, l: -2.06 - .175 * (1 - (c / 5) ** 2.4) - .045 * math.sin(math.pi * l / 5) + (.035 if l == 4 and c > 3 else 0) - (.05 if l == 5 else 0)
ORQ_X = lambda c, l: 2.10 + .085 * (1 - (c / 5) ** 2.2) + [.060, -.012, -.016, .050, .030, -.15][l]
def yasa():
    P = tor(); v, f, mt, cr = [], [], [], {}; I = {}
    def nu(k, p):
        if k not in I: I[k] = len(v); v.append(tuple(p))
        return I[k]
    for s in range(NS):
        for r in range(NR): nu((s, r), P[s, r])
    def yuz(a, m): f.append(a); mt.append(m)
    for s in range(NS - 1):
        for r in range(NR - 1):
            if r < 3: m = 'kapot' if s < 11 else 'oldoyna' if s < 13 else 'tom' if s < 15 else 'orqaoyna' if s < 20 else 'yukxona'
            elif r == 3: m = 'kapot' if s < 11 else 'qirra' if s < 20 else 'orqaqanot'
            elif r == 4: m = 'kapot' if s < 11 else 'yonoyna' if s < 17 else 'orqaqanot'
            elif s == 0 and r == 6: m = 'fara'
            elif s < 2: m = 'oldbamper'
            elif s < 11: m = 'oldqanot'
            elif s < 14: m = 'eshik' if r < 9 else 'etak'
            elif s == 14 and r in (7, 8): m = 'yonhavo'
            elif s == NS - 2 and r == 6: m = 'orqachiroq'
            elif s < NS - 2: m = 'orqaqanot' if not (s < 16 and r == 9) else 'etak'
            else: m = 'orqabamper' if r > 5 else 'orqaqanot'
            yuz(((s, r), (s, r + 1), (s + 1, r + 1), (s + 1, r)), m)
    for uch, s0, FX in (('F', 0, OLD_X), ('B', NS - 1, ORQ_X)):
        def k(c, l): return (s0, c) if l == 0 else (s0, 5 + l) if c == 5 else (uch, c, l)
        for c in range(5):
            for l in range(1, 6): e = P[s0, 5 + l]; nu((uch, c, l), (FX(c, l), e[1] * [0, .29, .52, .66, .86][c], e[2] - (.012 * (c - 2) if uch == 'F' and l in (1, 2) and c > 2 else 0)))
        for c in range(5):
            i = I[(s0, c)]; v[i] = (FX(c, 0), v[i][1], v[i][2])
            for l in range(5):
                q = (k(c, l), k(c, l + 1), k(c + 1, l + 1), k(c + 1, l)); m = ('panjara' if c < 2 and l in (1, 2, 3) else 'fara' if c >= 3 and l == 1 else 'havo' if c >= 3 and l in (2, 3) else 'oldbamper') if uch == 'F' else ('orqachiroq' if l == 1 else 'orqapanjara' if l == 2 else 'diffuzor' if l == 4 and c < 4 else 'orqabamper'); yuz(q, m)
    Q = [tuple(I[k] for k in a) for a in f]
    def qir(a, b, w): cr[tuple(sorted((I[a], I[b])))] = w
    for s in range(NS - 1):
        qir((s, 6), (s + 1, 6), .45); qir((s, 10), (s + 1, 10), 1.)
        if s < 11: qir((s, 2), (s + 1, 2), .35)
        if 11 <= s < 17: qir((s, 4), (s + 1, 4), .5); qir((s, 5), (s + 1, 5), .55)
    return v, Q, mt, cr
def quyish(nom, v, f, mt, cr, sub=4):
    nn = sorted(set(mt)); me = bpy.data.meshes.new(nom); me.from_pydata(v, [], f); [me.materials.append(bpy.data.materials.get(n) or bpy.data.materials.new(n)) for n in nn]; me.polygons.foreach_set('material_index', [nn.index(m) for m in mt]); o = bpy.data.objects.new(nom, me); bpy.context.collection.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(me); la = bm.edges.layers.float.new('crease_edge')
    for e in bm.edges: e[la] = cr.get(tuple(sorted(q.index for q in e.verts)), 0)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    mi = o.modifiers.new('k', 'MIRROR'); mi.use_axis = False, True, False; mi.use_clip = True; mi.merge_threshold = .002
    if sub: q = o.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = sub
    return o, nn
def tekisla(me, nn, panel, sg=.10, chet=.10, marta=2):
    """notekis toʻrdan qolgan doʻmboqlar: har nuqta atrofiga kvadratik yuza moslanadi (LOESS), panel chetida taʼsir 0"""
    from scipy.spatial import cKDTree
    n = len(me.vertices); P = np.empty(n * 3); me.vertices.foreach_get('co', P); P = P.reshape(-1, 3); ids = {nn.index(q) for q in panel if q in nn}; ic, ta = set(), set()
    for f in me.polygons: (ic if f.material_index in ids else ta).update(f.vertices)
    ich = np.array(sorted(ic)); bo = np.array(sorted(ic & ta)); w = np.clip(cKDTree(P[bo]).query(P[ich])[0] / chet, 0, 1); w = w * w * (3 - 2 * w)
    for _ in range(marta):
        Q = P[ich]; T = cKDTree(Q[:, :2]); yangi = Q[:, 2].copy()
        for k, nb in enumerate(T.query_ball_point(Q[:, :2], sg * 2.2)):
            if w[k] < .01: continue
            nb = np.array(nb); d = Q[nb, :2] - Q[k, :2]; g = np.exp(-.5 * (d ** 2).sum(1) / sg ** 2); A = np.stack([np.ones(len(nb)), d[:, 0], d[:, 1], d[:, 0] ** 2, d[:, 0] * d[:, 1], d[:, 1] ** 2], 1) ; B = A.T * g; yangi[k] = np.linalg.solve(B @ A + 1e-9 * np.eye(6), B @ Q[nb, 2])[0]
        P[ich, 2] += w * (yangi - Q[:, 2])
    me.vertices.foreach_set('co', P.ravel()); me.update()
def halqa(ch):
    nb = {}
    for e in ch:
        for a, b in (tuple(e.verts), tuple(e.verts)[::-1]): nb.setdefault(a, []).append(b)
    K, R = set(), []
    for q in nb:
        if q in K: continue
        L, p = [], q
        while p and p not in K: K.add(p); L.append((p.co.copy(), p.normal.copy())); p = next((w for w in nb[p] if w not in K), None)
        R.append(L)
    return R
def panellar(o, nn, tirqish=.0022, ich=.016):
    """silliq yuzani panellarga bo'ladi: chet tirqish yarmicha ichkariga suriladi, yumaloq bukilib ichkariga kiradi"""
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); R = {}
    global HALQA; HALQA = {}
    tekisla(me, nn, ('kapot',)); tekisla(me, nn, ('yukxona',)); tekisla(me, nn, ('tom', 'oldoyna', 'orqaoyna'), .12)
    b0 = bmesh.new(); b0.from_mesh(me); b0.normal_update(); c = b0.calc_volume(signed=True)
    for i, n in enumerate(nn):
        bm = b0.copy(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index != i], context='FACES')
        if not bm.faces: continue
        bm.normal_update(); nr = {q: q.normal.copy() for q in bm.verts}; ch = [e for e in bm.edges if e.is_boundary]; HALQA[n] = halqa(ch)
        for dpt, dy in ((tirqish, 0), (-.0007, .0004), (-.0005, .0010), (-.0001, .0016), (0, ich)):
            if dpt == tirqish:
                vs = {q for e in ch for q in e.verts}; yo = {}
                for q in vs:
                    t = V()
                    for e in q.link_edges:
                        if e.is_boundary:
                            fc = e.link_faces[0]; d = (e.verts[1].co - e.verts[0].co).normalized(); w = d.cross(fc.normal); w = w if w.dot(fc.calc_center_median() - e.verts[0].co) > 0 else -w; t += w
                    yo[q] = t.normalized() if t.length > 1e-6 else V()
                from mathutils.kdtree import KDTree
                vl = list(vs); kd = KDTree(len(vl)); [kd.insert(q.co, k) for k, q in enumerate(vl)]; kd.balance(); D = .012; sur = {}
                for q in bm.verts:                                                               # yonidagi zich qatorlar ham mutanosib suriladi, yuza buklanmaydi
                    if q in vs: continue
                    _, k, l = kd.find(q.co)
                    if l < D: sur[q] = yo[vl[k]] * dpt * (1 - l / D)
                for q, w in sur.items(): q.co += w
                for q in vs: q.co += yo[q] * dpt
                s = {q: nr[q] for q in vs}
                for q in vs:                                                                     # gʻildirak kamari: lab faqat ichkariga (y) kiradi
                    if min(abs(math.hypot(q.co.x - c, q.co.z - WZ) - RA) for c in (AF, AR)) < .025 and q.co.z > .18: s[q] = V((0, math.copysign(1, q.co.y), 0))
                continue
            g = bmesh.ops.extrude_edge_only(bm, edges=ch)['geom']; nv = [q for q in g if isinstance(q, bmesh.types.BMVert)]; es = [e for e in g if isinstance(e, bmesh.types.BMEdge) and e.is_boundary]; s2, y2 = {}, {}
            for q in nv:
                old = next(e.other_vert(q) for e in q.link_edges if e.other_vert(q) in s); s2[q] = s[old]; y2[q] = yo[old]; q.co += yo[old] * dpt - s[old] * dy
            s, yo = s2, y2; ch = [e for e in bm.edges if e.is_boundary]
        bm.normal_update(); m2 = bpy.data.meshes.new(n); bm.to_mesh(m2); bm.free(); m2.materials.clear(); m2.materials.append(bpy.data.materials[n]); m2.polygons.foreach_set('material_index', [0] * len(m2.polygons)); m2.polygons.foreach_set('use_smooth', [True] * len(m2.polygons)); p = bpy.data.objects.new(n, m2); bpy.context.collection.objects.link(p); R[n] = p
    b0.free(); return R
