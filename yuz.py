"""Multfilm yuzi (Blender 5.3, oynasiz). Darslardagi usullar kodda:
 1 quti + halqalar (qosh/jag', ko'z, og'iz) inset bilan  2 shrinkwrap: katak yuzani andozaga yopishtirish
 3 proportional editing = prop()  4 shape key, chap/o'ng ko'zgu  5 driver: boshqaruvchi obyekt -> mimika  6 AO bilan burma, SSS teri"""
import bpy, bmesh, math, numpy as np
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
EX, EZ, ER = .385, .06, .345; MZ = -.56
sm = lambda t: (lambda t: t * t * (3 - 2 * t))(np.clip(t, 0, 1))
def prop(P, c, r):                       # yumshoq ta'sir doirasi
    return sm(1 - np.sqrt((((P - np.array(c)) / np.array(r)) ** 2).sum(-1)))
def obj(n, vs, fs, mat=None, smooth=True):
    m = bpy.data.meshes.new(n); m.from_pydata([tuple(map(float, v)) for v in vs], [], fs); m.update(); o = bpy.data.objects.new(n, m); bpy.context.collection.objects.link(o)
    if smooth: m.polygons.foreach_set('use_smooth', [True] * len(m.polygons))
    if mat: m.materials.append(mat)
    return o
def boshshakl(d):                        # andoza (reference) bosh
    d = d / np.linalg.norm(d, axis=-1, keepdims=True); p = d * np.array([.98, .98, 1.12]); z = d[:, 2]; lo = sm(-z / .95)
    p[:, 0] *= 1 - .2 * lo; p[:, 1] *= np.where(p[:, 1] > 0, 1.08 - .3 * lo, 1 - .04 * lo); p[:, 2] *= np.where(z < 0, .97, 1.02)
    p[:, 0] += np.sign(p[:, 0]) * .1 * prop(np.abs(d) * [1, 0, 0] + d * [0, 1, 1], (.7, -.55, -.35), (.55, .6, .5)); return p
def katak():
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2)
    for ax, vals in ((0, (-.55, -.13, 0, .13, .55)), (2, (-.55, -.12, .14, .42, .72)), (1, (-.35, .35))):
        for v in vals:
            c = [0, 0, 0]; c[ax] = v; n = [0, 0, 0]; n[ax] = 1; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=c, plane_no=n)
    L = lambda f: f.calc_center_median(); front = lambda: [f for f in bm.faces if f.normal.y < -.9]
    ins = lambda fs, t: (bmesh.ops.inset_region(bm, faces=fs, thickness=t, use_even_offset=True), fs)[1]
    def chet(fs): s = set(fs); return [v for v in {v for f in fs for v in f.verts} if any(f not in s for f in v.link_faces)]
    bm.normal_update(); ins([f for f in front() if L(f).z < .42], .07)              # yuz halqasi: qosh va jag'
    R = {}
    for s in (1, -1):                                                              # ko'z halqalari
        fs = [f for f in front() if -.13 < L(f).z < .4 and .12 < s * L(f).x < .94]
        fs = [f for f in fs if f.calc_area() > .02]; ins(fs, .05); R['A', s] = chet(fs); ins(fs, .05); R['B', s] = chet(fs); ins(fs, .035); R['C', s] = chet(fs); R['Cf', s] = fs
    fs = [f for f in front() if L(f).z < -.12 and abs(L(f).x) < .55 and L(f).z > -.94]
    for i, t in enumerate((.05, .06, .05, .04, .03)): ins(fs, t); R['M%d' % i] = chet(fs)
    def tash(vs, ichki, nomlar):              # ichki halqadan tashqariga: qo'shni nuqtalar keyingi halqa
        old = set(ichki)
        for nm in nomlar:
            R[nm] = vs; old |= set(vs); vs = list({e.other_vert(v) for v in vs for e in v.link_edges} - old)
    for s in (1, -1): f2 = R['Cf', s]; tash(chet(f2), {v for f in f2 for v in f.verts}, [('C', s), ('B', s), ('A', s)])
    tash(chet(fs), {v for f in fs for v in f.verts}, ['M4', 'M3', 'M2', 'M1', 'M0'])
    ang = {}
    for k, vs in R.items():
        if k[1] == 'f' or k[0] == 'Cf': continue
        c = np.mean([v.co for v in vs], 0); 
        for v in vs: ang[v] = math.atan2((v.co.z - c[2]), (v.co.x - c[0]))
        q = sorted(vs, key=lambda v: ang[v]); j0 = min(range(len(q)), key=lambda j: abs(ang[q[j]]))
        for j, v in enumerate(q): a = 2 * math.pi * (j - j0) / len(q); ang[v] = math.atan2(math.sin(a), math.cos(a))   # halqa bo'ylab teng taqsim
    # teshiklar va ichki devor
    ich = {}
    for key, fs2, n in (('C', None, 1),):
        for s in (1, -1):
            fs2 = R['Cf', s]; r = bmesh.ops.extrude_face_region(bm, geom=fs2); nv = [g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]; nf = [g for g in r['geom'] if isinstance(g, bmesh.types.BMFace)]
            e = chet(nf) if False else [v for v in nv if any(x in R['C', s] for x in [ed.other_vert(v) for ed in v.link_edges])]
            for v in e: ang[v] = next(ang[x] for x in [ed.other_vert(v) for ed in v.link_edges] if x in R['C', s])
            ich['D', s] = e; bmesh.ops.delete(bm, geom=nf, context='FACES')
            [bmesh.ops.delete(bm, geom=[f], context='FACES') for f in fs2 if f.is_valid]
    prev = R['M4']
    for j in range(2):
        if j == 0: r = bmesh.ops.extrude_face_region(bm, geom=fs)
        else: r = bmesh.ops.extrude_face_region(bm, geom=nf)
        nv = [g for g in r['geom'] if isinstance(g, bmesh.types.BMVert)]; nf0 = nf if j else fs; nf = [g for g in r['geom'] if isinstance(g, bmesh.types.BMFace)]
        e = [v for v in nv if any(ed.other_vert(v) in prev for ed in v.link_edges)]
        for v in e: ang[v] = next(ang[ed.other_vert(v)] for ed in v.link_edges if ed.other_vert(v) in prev)
        ich['M%d' % (5 + j)] = e; [bmesh.ops.delete(bm, geom=[f], context='FACES') for f in nf0 if f.is_valid]; prev = e
    bmesh.ops.delete(bm, geom=[f for f in nf if f.is_valid], context='FACES'); R.update(ich)
    for k in [k for k in R if k[0] == 'Cf']: R.pop(k)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS'); bm.verts.index_update(); bm.verts.ensure_lookup_table()
    return bm, {k: [(v.index, ang[v]) for v in vs if v.is_valid] for k, vs in R.items()}
def yasa():
    # andoza
    b0 = bmesh.new(); bmesh.ops.create_icosphere(b0, subdivisions=6, radius=1); D = boshshakl(np.array([v.co[:] for v in b0.verts])); fcs = [[v.index for v in f.verts] for f in b0.faces]; ref = BVHTree.FromPolygons([V(p) for p in D], fcs); b0.free()
    fy = lambda x, z: (ref.ray_cast(V((x, -4, z)), V((0, 1, 0)))[0] or V((0, -.5, 0))).y
    bm, R = katak(); P = np.array([v.co[:] for v in bm.verts]); F = [[v.index for v in f.verts] for f in bm.faces]; nb = [[e.other_vert(v).index for e in v.link_edges] for v in bm.verts]; bm.free()
    pin = {}; ey = {s: fy(s * EX, EZ) + .29 for s in (1, -1)}
    sfera = lambda x, z, s, r: ey[s] - math.sqrt(max(.004, r * r - (x - s * EX) ** 2 - (z - EZ) ** 2))
    for s in (1, -1):
        for k, rx, rz in (('A', .335, .33), ('B', .275, .265), ('C', .235, .18), ('D', .235, .18)):
            for i, a in R[k, s]:
                u, w = math.cos(a), math.sin(a); n = (abs(u) ** 2 + abs(w) ** 2) ** .5; x = s * EX + rx * u / n; z = EZ + rz * w / n + (.012 if k in 'CD' else .02) - s * .0 + (s * u) * (.02 if k in 'CD' else 0)
                y = fy(x, z) + .02 if k == 'A' else sfera(x, z, s, ER * 1.09) - .005 if k == 'B' else sfera(x, z, s, ER * 1.05) if k == 'C' else sfera(x, z, s, ER * 1.03) + .1; pin[i] = (x, y, z)
    Mp = dict(M0=(.44, .3, 0), M1=(.345, .175, 0), M2=(.265, .078, -.012), M3=(.25, .045, -.04), M4=(.24, .006, -.012), M5=(.235, .02, .06), M6=(.21, .06, .25))
    for k, (rx, rz, dy) in Mp.items():
        for i, a in R[k]:
            u, w = math.cos(a), math.sin(a); u2 = np.sign(u) * min(1, abs(u) * 1.12); x = rx * u2; z = MZ + rz * np.sign(w) * abs(w) ** .8 * (1.15 if w < 0 and k in ('M2', 'M3') else 1) + .02 * (x / .25) ** 2 * (k not in ('M0',)); chek = 1 - .8 * sm((abs(x) / rx - .55) / .45); pin[i] = (x, fy(x, z) + dy * (chek if dy < 0 else 1), z)
    # qolgan nuqtalar: tekislash + andozaga yopishtirish (shrinkwrap)
    Q = boshshakl(P); 
    for i, p in pin.items(): Q[i] = p
    fr = [i for i in range(len(P)) if i not in pin]
    for _ in range(60):
        for i in fr:
            t = V(np.mean(Q[nb[i]], 0) * .6 + Q[i] * .4); Q[i] = ref.find_nearest(t)[0]
    Q[:, :] = (Q)
    # --- mimika: katak darajasida ---
    keys = {}; up = lambda k: [i for i, a in R[k] if math.sin(a) > .05]; dn = lambda k: [i for i, a in R[k] if math.sin(a) < -.05]
    for s, nm in ((1, 'L'), (-1, 'R')):
        for q, name in ((1., 'koz_yum_'), (.5, 'koz_yarim_')):
            K = Q.copy(); zl = {}
            for k in 'CD':
                for i, a in R[k, s]:
                    x, _, z = Q[i]; low = EZ - .1 - .07 * (1 - ((x - s * EX) / .235) ** 2) + (x - s * EX) * s * .08; nz = z + (low + .003 - z) * q if math.sin(a) > .05 else z + (low - .003 - z) * q * (.9 if abs(math.sin(a)) > .05 else .9)
                    K[i] = (x, sfera(x, nz, s, ER * (1.06 if k == 'C' else 1.03)) + (0 if k == 'C' else .06), nz)
            for i, a in R['B', s]:
                if math.sin(a) > .05: x, _, z = Q[i]; nz = z - .12 * q; K[i] = (x, sfera(x, nz, s, ER * 1.12), nz)
            keys[name + nm] = K
    oy = lambda P: sm((MZ + .0 - P[:, 2]) / .3) * sm((.35 - P[:, 1]) / .6)
    K = Q.copy(); w = oy(Q)
    for k in ('M0', 'M1', 'M2', 'M3', 'M4', 'M5', 'M6'):
        for i, a in R[k]: w[i] = {'M0': .85, 'M1': .92}.get(k, 1) * max(0, -math.sin(a)) ** .5 if math.sin(a) < .05 else 0
    K[:, 2] -= .21 * w; K[:, 1] += .07 * w
    for k in ('M2', 'M3', 'M4', 'M5', 'M6'):
        for i, a in R[k]: K[i, 2] -= .1 * (1 - abs(math.sin(a))) ; K[i, 0] *= .93; K[i, 2] += .025 * max(0, math.sin(a))
    for k, x_, z_ in (('M2', .275, .27), ('M3', .255, .235), ('M4', .225, .2), ('M5', .225, .2), ('M6', .21, .2)):
        for i, a in R[k]: q = math.sin(a); K[i, 0] = x_ * math.cos(a); K[i, 2] = MZ + .015 + (z_ * q if q < 0 else (z_ * .32) * q)
    keys['ogiz_och'] = K
    K = Q.copy()
    for k, f in (('M1', .8), ('M2', .5), ('M3', .47), ('M4', .42), ('M5', .42), ('M6', .5)):
        for i, a in R[k]: K[i, 0] *= f; K[i, 1] -= .09 * (k != 'M1'); (K.__setitem__((i, 0), {'M2': .15, 'M3': .125, 'M4': .085, 'M5': .085, 'M6': .1}[k] * math.cos(a)), K.__setitem__((i, 2), MZ + {'M2': .125, 'M3': .1, 'M4': .07, 'M5': .07, 'M6': .08}[k] * math.sin(a))) if k != 'M1' else None
    keys['ogiz_O'] = K
    # --- zichlash (subdivision) ---
    def zich(X, lev=2):
        o = obj('t', X, F); m = o.modifiers.new('s', 'SUBSURF'); m.levels = lev; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); e = o.evaluated_get(dg).to_mesh(); a = np.empty(len(e.vertices) * 3); e.vertices.foreach_get('co', a); f = [list(p.vertices) for p in e.polygons]; bpy.data.objects.remove(o); return a.reshape(-1, 3), f
    B, FF = zich(Q); KD = {n: zich(k)[0] - B for n, k in keys.items()}
    # --- haykal: burun, yonoq, iyak (proportional editing) ---
    S = np.zeros_like(B); front = sm((-.2 - B[:, 1]) / .4)[:, None]; ny = np.array([0, -1, 0])
    add = lambda c, r, d: S.__iadd__(prop(B * [1, 0, 1], (c[0], 0, c[1]), (r[0], 9, r[1]))[:, None] * np.array(d) * front)
    add((0, -.2), (.2, .19), (0, -.15, .02)); add((0, -.0), (.13, .32), (0, -.07, 0)); add((0, -.17), (.11, .11), (0, -.05, .015))
    for s in (1, -1): add((s * .118, -.245), (.085, .080), (s * .022, -.075, -.004)); add((s * .062, -.295), (.055, .042), (0, .055, .02)); add((s * .52, -.3), (.34, .3), (s * .035, -.05, 0)); add((s * .4, .5), (.33, .16), (0, -.045, 0)); add((s * .3, -.5), (.1, .1), (0, .02, 0))
    add((0, -.97), (.27, .19), (0, -.085, -.01)); add((0, -.33), (.045, .10), (0, .02, 0)); add((0, -.76), (.25, .07), (0, .03, 0)); add((0, -.42), (.05, .07), (0, .018, 0))
    B2 = B + S
    # --- mimikaning yuqori yuz va lab burchagi qismi: analitik, qoshga ham ishlaydi ---
    ch = lambda P, s: sm(.5 + s * P[:, 0] / .16)[:, None]
    def pr(P, c, r): return prop(P * [1, 0, 1], (c[0], 0, c[1]), (r[0], 9, r[1]))[:, None] * sm((-.1 - P[:, 1]) / .4)[:, None]
    def mim(P):
        G = {}
        for s, n in ((1, 'L'), (-1, 'R')):
            burch = pr(P, (s * .3, MZ + .02), (.34, .24)); lab = pr(P, (s * .1, MZ), (.24, .12)) * ch(P, s)
            G['kulgi_' + n] = burch * [s * .085, .03, .1] + lab * [0, .012, -.02] + pr(P, (s * .5, -.27), (.3, .27)) * [s * .03, -.055, .075] + pr(P, (s * EX, -.14), (.26, .12)) * [0, -.01, .03]
            G['xafa_' + n] = burch * [s * .02, 0, -.085] + lab * [0, -.01, .025]
            G['qosh_kotar_' + n] = pr(P, (s * .4, .5), (.42, .3)) * [0, .0, .12]
            G['qosh_xafa_' + n] = pr(P, (s * .17, .47), (.32, .3)) * [-s * .025, -.01, .1] + pr(P, (s * .62, .42), (.26, .24)) * [0, 0, -.045]
            G['qosh_jahl_' + n] = pr(P, (s * .17, .46), (.27, .26)) * [-s * .05, -.035, -.12] + pr(P, (s * .62, .46), (.26, .24)) * [0, 0, .07]
        return G
    M = mim(B2)
    def itar(X):                          # qovoq ko'z soqqasiga kirib ketmasin
        X = X.copy()
        for s in (1, -1):
            c = np.array([s * EX, ey[s], EZ]); d = X - c; n = np.linalg.norm(d, axis=1); m = (n < ER * 1.045) & (d[:, 1] < .0) & (n > .1); X[m] = c + d[m] / n[m, None] * ER * 1.045
        return X
    B3 = itar(B2); KD = {k: (itar(B2 + v) if k[:3] == 'koz' else B2 + v) - (B3 if k[:3] == 'koz' else B2) for k, v in KD.items()}; B2 = B3
    kirp = {}
    for s, n in ((1, 'L'), (-1, 'R')):
        ii = [i for i, a in sorted(((i, a if a > -1.6 else a + 2 * math.pi) for i, a in R['C', s]), key=lambda t: t[1]) if math.sin(a) > -.05]; kirp[s] = {k: X[ii] for k, X in [('', Q)] + [(k, v) for k, v in keys.items() if k[:3] == 'koz' and k[-1] == n]}
    KD.update(M); return dict(B=B2, F=FF, K=KD, mim=mim, ey=ey, fy=fy, ref=ref, kirp=kirp, Q=Q, Fq=F)

# ================= material, ko'z, soch, kiyim =================
def mat(n, rang=None, rough=.5, **k):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = rough
    if rang: b.inputs['Base Color'].default_value = (*rang, 1)
    for a, v in k.items(): b.inputs[a.replace('_', ' ')].default_value = v
    return m, b, m.node_tree
def teri(rang=(.80, .46, .30)):
    m, b, t = mat('teri', rough=.47, Subsurface_Weight=.35, Subsurface_Scale=.09, Specular_IOR_Level=.35); b.inputs['Subsurface Radius'].default_value = (1, .3, .18)
    a = t.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'rang'; ao = t.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .12; r = t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .25; r.color_ramp.elements[0].color = (.55, .2, .13, 1); r.color_ramp.elements[1].position = .8
    x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = .75; t.links.new(ao.outputs['AO'], r.inputs[0]); t.links.new(a.outputs[0], x.inputs[6]); t.links.new(r.outputs[0], x.inputs[7]); t.links.new(x.outputs[2], b.inputs['Base Color']); return m
def rangla(o, P, base=np.array([.76, .37, .215]), r=None):
    C = np.tile(base, (len(P), 1)); f = sm((-.1 - P[:, 1]) / .5)
    def bo(c, rr, col, k): nonlocal C; w = (prop(P * [1, 0, 1], (c[0], 0, c[1]), (rr[0], 9, rr[1])) * f * k)[:, None]; C = C * (1 - w) + np.array(col) * w
    if r is not None:
        for s in (1, -1): bo((s * .56, -.3), (.36, .28), (.86, .26, .17), .75)
        bo((0, -.22), (.17, .15), (.86, .27, .18), .7)
        w = r['lab'][:, None]; C = C * (1 - w) + np.array([.62, .15, .13]) * w; w = r['kip'][:, None]; C = C * (1 - w) + np.array([.05, .02, .015]) * w
    a = o.data.color_attributes.new('rang', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[C, np.ones(len(C))].astype(np.float32).ravel())
def koz(s, y, rang=(.13, .042, .012), kes=-.52):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=ER, segments=64, ring_count=48, rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; bpy.ops.object.transform_apply(rotation=True); bk = bmesh.new(); bk.from_mesh(o.data); bmesh.ops.delete(bk, geom=[v for v in bk.verts if v.co.y > ER * kes], context='VERTS'); bk.to_mesh(o.data); bk.free(); o.location = (s * EX, y, EZ); bpy.ops.object.shade_smooth(); o.name = 'koz_' + ('L' if s > 0 else 'R')
    m, b, t = mat('koz', rough=.08, Coat_Weight=1.0, Coat_Roughness=.02); c = t.nodes.new('ShaderNodeTexCoord'); sp = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(c.outputs['Object'], sp.inputs[0])
    M = lambda op, a, bb=0: (lambda n: ([t.links.new(v, n.inputs[i]) if hasattr(v, 'links') else setattr(n.inputs[i], 'default_value', v) for i, v in enumerate((a, bb))], setattr(n, 'operation', op), n.outputs[0])[2])(t.nodes.new('ShaderNodeMath'))
    q = M('DIVIDE', M('SQRT', M('ADD', M('MULTIPLY', sp.outputs[0], sp.outputs[0]), M('MULTIPLY', sp.outputs[2], sp.outputs[2]))), ER); old = M('LESS_THAN', sp.outputs[1], 0.0); q = M('ADD', q, M('MULTIPLY', M('SUBTRACT', 1.0, old), 2.0))
    r = t.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .2; e[0].color = (.004, .003, .003, 1); e[1].position = .225; e[1].color = (*[v * .7 for v in rang], 1)
    for p, col in ((.36, tuple(min(1, v * 2.6) for v in rang)), (.44, tuple(v * .25 for v in rang)), (.475, (.86, .84, .82))): x = e.new(p); x.color = (*col, 1)
    t.links.new(q, r.inputs[0]); t.links.new(r.outputs[0], b.inputs['Base Color']); o.data.materials.append(m); return o
def naycha(yo, rad, n=10, yassi=1., yuqori=None, egat=0):   # yo'l bo'ylab uchi ingichka tuk/qosh
    yo = np.array(yo); T = np.gradient(yo, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); U = np.array(yuqori) if yuqori is not None else np.tile([0, 0, 1.], (len(yo), 1)); S_ = np.cross(T, U); S_ /= np.linalg.norm(S_, axis=1, keepdims=True) + 1e-9; U = np.cross(S_, T); vs = []
    for i in range(len(yo)):
        for j in range(n): a = 2 * math.pi * j / n; g = 1 - egat * (math.cos(a * 3) * .5 + .5); vs.append(yo[i] + rad[i] * (S_[i] * math.cos(a) * g + U[i] * math.sin(a) * yassi * g))
    fs = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(len(yo) - 1) for j in range(n)] + [list(range(n))[::-1], [len(vs) - n + j for j in range(n)]]
    return vs, fs
def birlash(L):
    vs, fs = [], []
    for v, f in L: k = len(vs); vs += list(v); fs += [[i + k for i in q] for q in f]
    return vs, fs
def kalit(o, K, B):
    o.shape_key_add(name='Basis')
    for n, d in K.items(): k = o.shape_key_add(name=n, from_mix=False); k.data.foreach_set('co', (B + d).astype(np.float32).ravel()); k.slider_max = 1.2
def ajinla(r, k):
    """harakatga bog'liq ajin: burma mimika kalitining o'ziga qo'shiladi, driver bilan birga paydo bo'ladi va yo'qoladi. k: 0 bola, 1 keksa"""
    B = r['B']; f = sm((-.25 - B[:, 1]) / .3)
    for s, n in ((1, 'L'), (-1, 'R')):
        yon = sm(.5 + s * B[:, 0] / .2); x = s * B[:, 0]
        p = yon * f * sm((.72 - x) / .3) * sm((B[:, 2] - .5) / .1) * sm((1.0 - B[:, 2]) / .12); q = .5 + .5 * np.cos(2 * math.pi * (B[:, 2] + .03 * np.cos(x * 4)) / .15); r['K']['qosh_kotar_' + n][:, 1] += k * .05 * p * (q ** 3 - .25)   # peshona chiziqlari
        q = np.exp(-((x - .075 - .12 * (B[:, 2] - .4)) / .028) ** 2) * sm((B[:, 2] - .24) / .08) * sm((.66 - B[:, 2]) / .14); r['K']['qosh_jahl_' + n][:, 1] += k * .06 * f * q      # qosh orasi
        z = B[:, 2]; u = np.clip((z + .30) / (MZ - .08 + .30), 0, 1); cx = .20 + .21 * u ** .8; d = (x - cx); m = f * sm((-.24 - z) / .07) * sm((z - MZ + .16) / .12); r['K']['kulgi_' + n] += k * m[:, None] * (np.exp(-(d / .035) ** 2)[:, None] * [0, .055, 0] + np.exp(-((d - .085) / .07) ** 2)[:, None] * [0, -.03, 0])   # burun-lab burmasi
        q = np.zeros(len(B))
        for a in (-.35, 0, .35): ux, uz = x - EX - .30, z - EZ; q = np.maximum(q, np.exp(-((uz - ux * math.tan(a)) / .018) ** 2) * sm(ux / .04) * sm((.2 - ux) / .08))
        r['K']['kulgi_' + n][:, 1] += k * .02 * q * sm((-.05 - B[:, 1]) / .3)     # ko'z cheti
def oraliq(O, nom, a, b, qiymat, yumshoq=10):
    """tayyor mimika ustiga: a..b kadrlarda bitta mimikani qiymatga yumshoq o'tkazadi va qaytaradi"""
    c = O['boshqaruv']; L = [n for n in c.keys() if n == nom or n[:-2] == nom]
    for n in L:
        p = '["%s"]' % n; fc = [f for l in c.animation_data.action.layers for st in l.strips for cb in st.channelbags for f in cb.fcurves if f.data_path == p] if c.animation_data and c.animation_data.action else []; g = (lambda f: fc[0].evaluate(f)) if fc else (lambda f, v=float(c[n]): v); x0, x1 = g(a - yumshoq), g(b + yumshoq)
        if fc: [fc[0].keyframe_points.remove(k) for k in [k for k in fc[0].keyframe_points][::-1] if a - yumshoq < k.co.x < b + yumshoq]
        for f, v in ((a - yumshoq, x0), (a, qiymat), (b, qiymat), (b + yumshoq, x1)): c[n] = float(v); c.keyframe_insert(p, frame=f)
def qahramon(soch=(.035, .018, .010), doppi=True, kiyim=(.10, .30, .52), ajin=0.):
    global TUT, OXIR; TUT = []
    r = OXIR = yasa(); B, ey = r['B'], r['ey']; ajin and ajinla(r, ajin); O = {}; rng = np.random.default_rng(4); sirt = lambda d: np.array(r['ref'].ray_cast(V((0, 0, 0)), V(d).normalized())[0][:])
    e = np.sqrt((B[:, 0] / .262) ** 2 + ((B[:, 2] - MZ) / .082) ** 2); r['lab'] = sm((1.12 - e) / .25) * sm((-.3 - B[:, 1]) / .2) * .85; r['kip'] = np.zeros(len(B))
    for s in (1, -1):
        u, w = (B[:, 0] - s * EX) / .235, (B[:, 2] - EZ - .012) / .205; q = np.hypot(u, w); q = q + 9; r['kip'] = np.maximum(r['kip'], sm((1.1 - q) / .08) * sm((w + .05) / .3) * (np.abs(u) < 1.15) * (B[:, 1] < 0))
    T = teri(); h = O['bosh'] = obj('bosh', B, r['F'], T); rangla(h, B, r=r); kalit(h, r['K'], B); m = h.modifiers.new('silliq', 'SUBSURF'); m.levels = 0; m.render_levels = 1
    for s in (1, -1): O['koz' + 'LR'[s < 0]] = koz(s, ey[s])
    # qosh: yuzadagi yo'l, mimika bilan birga siljiydi
    SM = mat('soch', soch, .42, Specular_IOR_Level=.4)[0]; L = []
    for s in (1, -1):
        t = np.linspace(0, 1, 16); x = s * (.17 + .47 * t); z = .435 + .10 * np.sin(math.pi * np.clip(t * .8 + .1, 0, 1)) - .07 * t ** 2; yo = [(a, r['fy'](a, b) - .035, b) for a, b in zip(x, z)]; L.append(naycha(yo, .058 * np.sin(math.pi * (t * .8 + .14)) ** .6, 10, .5, [(0, -1, 0)] * 16))
    v, f = birlash(L); v = np.array(v); q = O['qosh'] = obj('qosh', v, f, SM); kalit(q, {n: d for n, d in r['mim'](v).items() if n[:4] == 'qosh'}, v)
    # kiprik: qovoq chetidagi chiziq, ko'z yumilganda birga tushadi
    def egri(X): t = np.linspace(0, len(X) - 1, 28); from scipy.interpolate import CubicSpline; return CubicSpline(np.arange(len(X)), X)(t)
    for s in (1, -1):
        n0 = None; vv = {}
        for k, X in r['kirp'][s].items(): vv[k], f = naycha(egri(X) + [0, -.012, .0], .021 * np.sin(math.pi * np.linspace(.08, .92, 28)) ** .5, 8, .7, [(0, -1, 0)] * 28)
        b = np.array(vv.pop('')); q = O['kiprik' + 'LR'[s < 0]] = obj('kiprik', b, f, mat('kiprik', (.012, .007, .005), .5)[0]); kalit(q, {k: np.array(v) - b for k, v in vv.items()}, b)
    # quloq
    L = []
    for s in (1, -1):
        b = bmesh.new(); bmesh.ops.create_uvsphere(b, u_segments=32, v_segments=24, radius=1); W = np.array([x.co[:] for x in b.verts]); Ff = [[x.index for x in y.verts] for y in b.faces]; b.free()
        a, c = W[:, 1].copy(), W[:, 2].copy(); q2 = np.hypot(a * 1.0, c); ich = sm((.78 - q2) / .35) * (W[:, 0] > 0); W[:, 0] = W[:, 0] * .30 - ich * .24 + .16 * prop(W * [0, 1, 1], (0, -.35, -.05), (9, .4, .35)) * (W[:, 0] > 0); W[:, 1] = a * (.82 - .2 * sm(-c)); W[:, 2] = c * 1.0
        W *= .27; ca, sa = math.cos(.5), math.sin(.5); W = np.c_[W[:, 0] * ca - W[:, 1] * -sa * 1, W[:, 1] * ca - W[:, 0] * sa, W[:, 2]]; W[:, 0] *= s; W += [s * 1.0, .12, -.06]; L.append((W, Ff if s > 0 else [x[::-1] for x in Ff]))
    v, f = birlash(L); v = np.array(v); q = O['quloq'] = obj('quloq', v, f, T); rangla(q, v, np.array([.80, .33, .20]))
    # soch: ostki qatlam + tutamlar
    d = B - 0; cap = (B[:, 2] > .62 + .1 * np.cos(B[:, 0] * 3)) | ((B[:, 1] > .28) & (B[:, 2] > -.45)); idx = {i: j for j, i in enumerate(np.where(cap)[0])}; n = B / np.linalg.norm(B, axis=1, keepdims=True)
    O['soch0'] = obj('soch0', (B + n * .035)[cap], [[idx[i] for i in f] for f in r['F'] if all(cap[i] for i in f)], SM); L = []
    def tutam(az, z0, z1, qal, eg, kot, chet=0.):
        t = np.linspace(0, 1, 12); yo, up = [], []
        for u in t:
            a = az + eg * u * u; z = z0 + (z1 - z0) * u; c = math.sqrt(max(.02, 1 - min(.98, abs(z)) ** 2)); d = np.array([math.sin(a) * c, -math.cos(a) * c, z]); p = sirt(d); k = d / np.linalg.norm(d); yo.append(p + k * (.05 + kot * u ** 2 + .03 * math.sin(math.pi * u))); up.append(k)
        TUT.append((np.array(yo), qal * np.sin(math.pi * np.clip(t * .82 + .16, 0, 1)) ** .75 + .002, np.array(up)))
        L.append(naycha(yo, qal * np.sin(math.pi * np.clip(t * .82 + .16, 0, 1)) ** .75 + .002, 12, .55, up, .12))
    top = .84 if doppi else .97
    for k in range(10): a = -.86 + 1.6 * k / 9; tutam(a, top, .60 + rng.uniform(-.045, .05) - .10 * (k == 9) - .06 * (k == 0), rng.uniform(.12, .16), .42 + rng.uniform(-.08, .1), .10)     # peshona: bir tomonga taralgan
    for q3 in range(3):
        for k in range(24):
            a = .98 + (2 * math.pi - 1.96) * (k + .5 * (q3 % 2)) / 23; old = sm((math.cos(a) + .25) / .5); z1 = [.42, .16, -.12][q3] * old + [.2, -.12, -.5][q3] * (1 - old)
            tutam(a, top - .16 * q3, z1 + rng.uniform(-.05, .05), .14, rng.uniform(-.16, .16), .045 + .03 * (q3 == 2))
    if not doppi:
        for q3 in range(2):
            for k in range(14): tutam(2 * math.pi * k / 14 + q3 * .2, .985, .72 - .1 * q3, .17, .35, .07)
    v, f = birlash(L); O['soch'] = obj('soch', v, f, SM)
    if doppi:                                                 # to'rt qirrali do'ppi
        DM = mat('doppi', (.012, .014, .022), .75, Sheen_Weight=.5)[0]; OQ = mat('gul', (.85, .82, .74), .6)[0]; N = 64; vs = []
        def nuq(a, h):
            c, s = math.cos(a), math.sin(a); k = 5.; q = (abs(c) ** k + abs(s) ** k) ** (-1 / k); R_ = (.86 - .10 * h) * (q * .55 + .45); return np.array([R_ * c, R_ * s * 1.04 + .06, .74 + .50 * h + .05 * s])
        H = [(0, 1), (.05, 1.015), (.12, 1.0), (.4, 1), (.7, 1), (.86, .985), (.95, .93), (1.0, .8), (1.03, .5), (1.05, .2)]
        for h_, k in H: vs += [np.array([0, .06, 0]) * (1 - k) + nuq(2 * math.pi * j / N, h_) * [k, k, 1] for j in range(N)]
        fs = [[i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j] for i in range(len(H) - 1) for j in range(N)] + [[len(vs) - N + j for j in range(N)]]; O['doppi'] = obj('doppi', vs, fs, DM); L = []
        for g in range(4):
            a0 = math.pi / 4 + g * math.pi / 2 + math.pi / 4
            t = np.linspace(0, 1, 18); yo = []; up = []                      # bodom gul
            for u in t: f_ = 1.15 * math.pi * 2 * u; rr = .24 * (1 - .72 * u); aa = a0 + math.sin(f_) * rr * 1.2; hh = .52 + math.cos(f_) * rr * 1.35 + .06 * u; p = nuq(aa, hh); nn = np.array([math.cos(aa), math.sin(aa), .15]); yo.append(p + nn * .012); up.append(nn)
            L.append(naycha(yo, np.full(18, .022) * (1 - .4 * t), 8, .6, up))
            for w in range(5): aa = a0 - .62 + .31 * w; p = nuq(aa, .13); nn = np.array([math.cos(aa), math.sin(aa), .1]); tt = np.linspace(0, 1, 6); L.append(naycha([nuq(aa - .1 + .2 * q_, .1 + .13 * math.sin(math.pi * q_)) + nn * .012 for q_ in tt], np.full(6, .013), 8, .6, [nn] * 6))
        v, f = birlash(L); O['gul'] = obj('gul', v, f, OQ)
    # og'iz ichi, tish, til
    IC = mat('ich', (.16, .02, .02), .5)[0]; TI = mat('tish', (.88, .85, .78), .2, Subsurface_Weight=.2, Subsurface_Scale=.03)[0]; TL = mat('til', (.62, .13, .13), .35, Subsurface_Weight=.3, Subsurface_Scale=.05)[0]; yo = r['fy'](0, MZ)
    def yoy(z, h, n): vs = [(.2 * math.sin(a) * (1 + 0 * q), yo + .36 - .2 * math.cos(a) + (q in (2, 3)) * .05, z + (h if q in (1, 2) else 0)) for a in np.linspace(-1.35, 1.35, 25) for q in range(4)]; return obj(n, vs, [[i * 4 + q, i * 4 + (q + 1) % 4, i * 4 + 4 + (q + 1) % 4, i * 4 + 4 + q] for i in range(24) for q in range(4)], TI)
    O['tish_t'] = yoy(MZ + .012, .1, 'tish_t'); O['tish_p'] = yoy(MZ - .09, .07, 'tish_p'); 
    for n_, loc, sc_, m_ in (('til', (0, yo + .36, MZ - .10), (.15, .2, .045), TL), ('ich', (0, yo + .5, MZ + .02), (.3, .34, .24), IC)): bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=loc, scale=sc_, segments=32, ring_count=16); q = bpy.context.object; bpy.ops.object.shade_smooth(); q.name = n_; q.data.materials.append(m_); O[n_] = q
    ichm = O['ich']; bmx = bmesh.new(); bmx.from_mesh(ichm.data); bmesh.ops.delete(bmx, geom=[v for v in bmx.verts if v.co.y < -.25], context='VERTS'); bmx.to_mesh(ichm.data); bmx.free()
    # bo'yin va ko'ylak
    def aylanma(pr_, n, m_, x=1., y=1., c=(0, .16)): N = 48; vs = [(q * x * math.cos(a) + c[0], q * (y + (1 - y) * float(sm((z + 1.9) / .3))) * math.sin(a) + c[1], z) for q, z in pr_ for a in np.linspace(0, 2 * math.pi, N, endpoint=False)]; return obj(n, vs, [[i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j] for i in range(len(pr_) - 1) for j in range(N)], m_)
    q = O['boyin'] = aylanma([(.36, -1.75), (.35, -1.5), (.33, -1.3), (.34, -1.1), (.38, -.9), (.4, -.7)], 'boyin', T); rangla(q, np.array([v.co[:] for v in q.data.vertices])); KM = mat('koylak', kiyim, .8, Sheen_Weight=.4)[0]
    O['tana'] = aylanma([(1.0, -2.9), (1.02, -2.5), (1.0, -2.1), (.88, -1.86), (.62, -1.68), (.47, -1.58), (.43, -1.5), (.46, -1.42), (.50, -1.42), (.50, -1.5), (.47, -1.56)], 'tana', KM, 1.02, .62); q.modifiers.new('s', 'SUBSURF').render_levels = 2; O['tana'].modifiers.new('s', 'SUBSURF').render_levels = 2
    # boshqaruvchi (driver): har mimika 'boshqaruv' obyektining xossasi
    c = O['boshqaruv'] = bpy.data.objects.new('boshqaruv', None); bpy.context.collection.objects.link(c); nomlar = [k for k in r['K'] if 'yarim' not in k] + ['qara_x', 'qara_z']
    for k in nomlar: c[k] = 0.0
    def dr(owner, path, ifoda, vs, i=-1):
        d = (owner.driver_add(path, i) if i >= 0 else owner.driver_add(path)).driver; d.type = 'SCRIPTED'
        for a, k in vs.items(): v = d.variables.new(); v.name = a; v.targets[0].id = c; v.targets[0].data_path = '["%s"]' % k
        d.expression = ifoda
    for o in (O['bosh'], O['qosh'], O['kiprikL'], O['kiprikR']):
        for kb in o.data.shape_keys.key_blocks[1:]:
            if 'yarim' in kb.name: dr(kb, 'value', '4*k*(1-k)', {'k': kb.name.replace('yarim', 'yum')})   # yopilishda qovoq soqqa ustidan yuradi
            elif 'koz_yum' in kb.name: dr(kb, 'value', 'k*(2*k-1)', {'k': kb.name}); kb.slider_min = -1
            else: dr(kb, 'value', 'k', {'k': kb.name})
    for n_, z in (('tish_p', .15), ('til', .14)): dr(O[n_], 'location', '%f-%f*k' % (O[n_].location.z, z), {'k': 'ogiz_och'}, 2)
    for s in 'LR': dr(O['koz' + s], 'rotation_euler', 'x*0.35', {'x': 'qara_x'}, 2); dr(O['koz' + s], 'rotation_euler', '-x*0.28', {'x': 'qara_z'}, 0)
    return O
def mimika(O, kadr=None, **k):
    c = O['boshqaruv']
    for n in [x for x in c.keys()]:
        j = n[:-2] if n[-2:] in ('_L', '_R') else n; c[n] = float(k.get(n, k.get(j, 0)))
        if kadr is not None: c.keyframe_insert('["%s"]' % n, frame=kadr)
    c.update_tag()
def studiya(W=900, H=1000, n=64, fon=(.93, .60, .28)):
    sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.samples = n; sc.cycles.use_denoising = True; sc.render.resolution_x = W; sc.render.resolution_y = H; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes['Background']; bg.inputs[0].default_value = (.75, .8, .9, 1); bg.inputs[1].default_value = .45; b2 = t.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value = (*fon, 1); lp = t.nodes.new('ShaderNodeLightPath'); mx = t.nodes.new('ShaderNodeMixShader'); t.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); t.links.new(bg.outputs[0], mx.inputs[1]); t.links.new(b2.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], t.nodes['World Output'].inputs[0])
    for nm, loc, e, s, col in (('asosiy', (-3.2, -4.2, 3.2), 330, 2.2, (1, .93, .84)), ('toldiruvchi', (4, -3.5, .6), 90, 4, (.8, .88, 1)), ('kontur', (2.6, 3.6, 2.8), 420, 1.6, (1, .85, .65))):
        l = bpy.data.objects.new(nm, bpy.data.lights.new(nm, 'AREA')); l.data.energy = e; l.data.size = s; l.data.color = col; l.location = loc; l.rotation_euler = (V((0, 0, -.2)) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(l)
    c = bpy.data.objects.new('kamera', bpy.data.cameras.new('kamera')); c.data.lens = 85; sc.collection.objects.link(c); sc.camera = c; return sc, c
def kamera(c, a=0., z=.0, uz=9.6, m=(0, 0, -.22)): c.location = (math.sin(a) * uz, -math.cos(a) * uz, m[2] + z); c.rotation_euler = (V(m) - c.location).to_track_quat('-Z', 'Y').to_euler()
