"""gʻildirak, panjara, chiroqlar, materiallar, salon"""
from kuzov import *
from mathutils.bvhtree import BVHTree
def M(n, rang=(.5,.5,.5), met=0, rou=.5, **k):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*rang, 1); b.inputs['Metallic'].default_value = met; b.inputs['Roughness'].default_value = rou
    for q, w in k.items(): b.inputs[q.replace('_', ' ')].default_value = w
    return m
def boyoq(m, rang):
    """darsdagi qiymatlar: metall .8, aks .05, gʻadir .3; lak 0 / 1.45; apelsin poʻsti 215; zarra 5000"""
    M(m.name, rang, .8, .30, Specular_IOR_Level=.05, Coat_Weight=1., Coat_Roughness=.0, Coat_IOR=1.45); t = m.node_tree; L = t.links.new; b = t.nodes['Principled BSDF']; c = t.nodes.new('ShaderNodeTexCoord')
    n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 215; bu = t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value = .005; bu.inputs['Distance'].default_value = .002; L(c.outputs['Object'], n.inputs['Vector']); L(n.outputs[0], bu.inputs['Height']); L(bu.outputs[0], b.inputs['Coat Normal'])
    vo = t.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 1400; L(c.outputs['Object'], vo.inputs['Vector']); g = t.nodes.new('ShaderNodeNewGeometry'); mx = t.nodes.new('ShaderNodeVectorMath'); mx.operation = 'SUBTRACT'; mx.inputs[1].default_value = .5, .5, .5; sc = t.nodes.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs['Scale'].default_value = .07; ad = t.nodes.new('ShaderNodeVectorMath'); no = t.nodes.new('ShaderNodeVectorMath'); no.operation = 'NORMALIZE'
    L(vo.outputs['Color'], mx.inputs[0]); L(mx.outputs[0], sc.inputs[0]); L(sc.outputs[0], ad.inputs[0]); L(g.outputs['Normal'], ad.inputs[1]); L(ad.outputs[0], no.inputs[0]); L(no.outputs[0], b.inputs['Normal'])
def shisha(n, rang, kuch=.0):
    m = bpy.data.materials.get(n) or bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); a = t.nodes.new('ShaderNodeBsdfTransparent'); a.inputs[0].default_value = (*rang, 1); g = t.nodes.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value = .0; f = t.nodes.new('ShaderNodeFresnel'); f.inputs[0].default_value = 1.5; x = t.nodes.new('ShaderNodeMixShader'); L = t.links.new
    L(f.outputs[0], x.inputs[0]); L(a.outputs[0], x.inputs[1]); L(g.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0]); return m
def nurli(n, rang, k): m = M(n, (0, 0, 0)); b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (*rang, 1); b.inputs['Emission Strength'].default_value = k; return m
def mesh(n, v, f, m, silliq=True, ota=None):
    me = bpy.data.meshes.new(n); me.from_pydata([tuple(p) for p in v], [], f); me.validate(); me.polygons.foreach_set('use_smooth', [silliq] * len(me.polygons)); me.materials.append(m); o = bpy.data.objects.new(n, me); bpy.context.collection.objects.link(o); o.parent = ota; return o
def burchak(o, d=35): o.data.set_sharp_from_angle(angle=math.radians(d)); return o
def charx(n, pr, m, N=128, **k):
    """profil (r, y) ni y oʻqi atrofida aylantiradi"""
    v = [(r * math.cos(a), y, r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, N, endpoint=False) for r, y in pr]; q = len(pr); f = [(i * q + j, i * q + j + 1, (i + 1) % N * q + j + 1, (i + 1) % N * q + j) for i in range(N) for j in range(q - 1)]; return burchak(mesh(n, v, f, m, **k))
def gildirak(R=.345, en=.245, disk=.262):
    """tashqi tomoni +y. 5 juft kegay, tormoz diski, qisqich"""
    g = bpy.data.objects.new('gildirak', None); bpy.context.collection.objects.link(g); h = en / 2
    rez = M('rezina', (.012, .012, .013), 0, .62); al = M('disk', (.20, .205, .215), 1, .24, Coat_Weight=.6, Coat_Roughness=.05); qo = M('diskqora', (.015, .015, .017), .6, .35); po = M('polat', (.45, .44, .43), 1, .28, Anisotropic=.6); qi = M('qisqich', (.55, .02, .015), 0, .25, Coat_Weight=1.)
    yon = [(disk + .002, h - .012), (disk + .010, h - .002), (disk + .025, h + .006), (R - .045, h + .008), (R - .020, h), (R - .007, h - .014), (R - .001, h - .030)]; iz = []
    for y in (.062, .020): iz += [(R, y + .007), (R - .008, y + .005), (R - .008, y - .005), (R, y - .007)]
    pr = yon + iz + [(r, -y) for r, y in iz[::-1]] + [(r, -y) for r, y in yon[::-1]]; charx('shina', pr, rez, 160, ota=g)
    charx('gardish', [(disk + .004, h - .010), (disk + .006, h - .002), (disk - .004, h + .001), (disk - .010, h - .010), (disk - .016, h - .030), (disk - .030, -.02), (disk - .034, -h + .03), (disk, -h + .01)], al, 160, ota=g)
    # darsdagi disk: ikki plastina, orasida 40 qanotcha, teshiklar, 10 qisqich va murvat
    def plast(y0, y1): return [(.112, y0), (.186, y0), (.188, y0 - .0015), (.188, y1 + .0015), (.186, y1), (.112, y1), (.112, y0)]
    v, f = [], []
    for k in range(60):
        a = k * 2 * math.pi / 60; r = (.126, .144, .162, .176)[k % 4]; a += (k % 4) * .012; n0 = len(v)
        for y in (.07, -.02): v += [(r * math.cos(a) + .0032 * math.cos(t), y, r * math.sin(a) + .0032 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 10, endpoint=False)]
        f += [(n0 + q, n0 + (q + 1) % 10, n0 + 10 + (q + 1) % 10, n0 + 10 + q) for q in range(10)] + [tuple(n0 + q for q in range(9, -1, -1)), tuple(n0 + 10 + q for q in range(10))]
    kes = mesh('kes', v, f, qo, False); bm = bmesh.new(); bm.from_mesh(kes.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(kes.data); bm.free()
    for y0, y1 in ((.040, .032), (.020, .012)):
        o = charx('tormoz', plast(y0, y1), po, 120, ota=g); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); q = o.modifiers.new('b', 'BOOLEAN'); q.operation = 'DIFFERENCE'; q.object = kes; q.solver = 'EXACT'
        me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data = me; burchak(o, 30)
    bpy.data.objects.remove(kes); v, f = [], []
    for k in range(40):
        a = k * math.pi / 20; c, s = math.cos(a), math.sin(a); n0 = len(v); v += [(r * c - t * s, y, r * s + t * c) for r in (.116, .184) for t in (-.0016, .0016) for y in (.0325, .0195)]; f += [(n0, n0 + 1, n0 + 5, n0 + 4), (n0 + 2, n0 + 6, n0 + 7, n0 + 3), (n0 + 4, n0 + 5, n0 + 7, n0 + 6)]
    mesh('qanot', v, f, po, False, ota=g); charx('markaz', [(.001, .052), (.088, .052), (.092, .048), (.092, .038), (.106, .036), (.106, .016), (.001, .016)], qo, 64, ota=g)
    for k in range(10):
        a = k * math.pi / 5; o = charx('murvat', [(.0005, .0475), (.0042, .0475), (.0052, .045), (.0052, .040), (.0078, .039), (.0078, .034)], al, 12, ota=g); o.location = .1085 * math.cos(a), 0, .1085 * math.sin(a)
    charx('ich', [(.001, -.04), (disk - .02, -.04)], qo, 48, ota=g)
    K = []                                                                                   # kegay: uzunligi boʻylab 7 kesim, uchi ikkiga ajraladi
    for i in range(5):
        for t in (-1, 1):
            a0 = i * 2 * math.pi / 5 + math.pi / 2; v, f = [], []
            for j in range(9):
                u = j / 8; r = .040 + (disk - .013 - .040) * u; da = t * (.030 + .235 * u ** 1.25) ; w = .020 - .0065 * u + .004 * (u > .95); y = h - .052 + .040 * u ** 1.6; d = .030 - .010 * u; c = V((math.cos(a0 + da), 0, math.sin(a0 + da))); s = V((-c.z, 0, c.x))
                for e, yy in ((-w, -d), (-w, -.006), (-w * .62, 0), (-w * .30, -.0035), (w * .30, -.0035), (w * .62, 0), (w, -.006), (w, -d)): p = c * r + s * e; v.append((p.x, y + yy, p.z))
            f = [(j * 8 + k, j * 8 + (k + 1) % 8, (j + 1) * 8 + (k + 1) % 8, (j + 1) * 8 + k) for j in range(8) for k in range(8)]; burchak(mesh('kegay', v, f, al, ota=g), 30)
    charx('gupchak', [(.001, h - .040), (.030, h - .040), (.034, h - .043), (.036, h - .052), (.060, h - .058), (.066, h - .085)], al, 64, ota=g); charx('qopqoq', [(.001, h - .036), (.024, h - .037), (.026, h - .041)], qo, 48, ota=g)
    for i in range(5):
        a = i * 2 * math.pi / 5 - math.pi / 2; o = charx('bolt', [(.0005, .008), (.006, .008), (.0075, .005), (.0075, -.01)], qo, 6, ota=g); o.location = .049 * math.cos(a), h - .056, .049 * math.sin(a)
    v, f = [], []; N = 14
    for j in range(N + 1):
        a = math.radians(-35 + 70 * j / N); e = 1 if 0 < j < N else .93
        for r, y in ((.120, .056), (.120 / e, .066), (.196 * e, .066), (.204 * e, .054), (.204 * e, -.01), (.120, -.01)): v.append((r * math.cos(a), y, r * math.sin(a)))
    f = [(j * 6 + k, j * 6 + (k + 1) % 6, j * 6 + 6 + (k + 1) % 6, j * 6 + 6 + k) for j in range(N) for k in range(6)] + [tuple(range(6)), tuple(N * 6 + k for k in range(5, -1, -1))]; o = burchak(mesh('qisqich', v, f, qi, ota=g)); o['turgun'] = 1
    return g
def panjara(p, m, orqa, R=.021, qal=.0036, ich=.012, chuq=.022, oq=-1):
    """olti burchakli toʻr: panel yuzasiga nur otib yopishtiriladi, chetidan tashqaridagi kataklar kesiladi"""
    bvh = BVHTree.FromObject(p, bpy.context.evaluated_depsgraph_get()); C = np.array([v.co for v in p.data.vertices]); lo, hi = C.min(0), C.max(0); v, f, K = [], [], {}; d = V((-oq, 0, 0)); dx, dz = R * 1.5, R * math.sqrt(3)
    def nuq(y, z):
        h = bvh.ray_cast(V((oq * 4, y, z)), d); return h[0]
    for i in range(int((hi[1] - lo[1]) / dx) + 3):
        for j in range(int((hi[2] - lo[2]) / dz) + 3):
            cy, cz = lo[1] + i * dx, lo[2] + (j + .5 * (i % 2)) * dz; b = [(math.cos(math.pi / 3 * k), math.sin(math.pi / 3 * k)) for k in range(6)]; A = [nuq(cy + R * a, cz + R * s) for a, s in b]; nq = nuq(cy, cz)
            if nq is None and sum(a is not None for a in A) < 3: continue
            B = []
            for k in range(6):
                q = A[k]
                if q is None:                                                                # chegaragacha qisqartiradi
                    u0, u1 = 0., 1.; c0 = nq or next(a for a in A if a); 
                    for _ in range(9):
                        u = (u0 + u1) / 2; T = (c0.y + (cy + R * b[k][0] - c0.y) * u, c0.z + (cz + R * b[k][1] - c0.z) * u); h = nuq(*T)
                        if h is None: u1 = u
                        else: u0 = u; q = h
                    q = q or c0
                B.append(q)
            m0 = sum(B, V()) / 6; n0 = len(v); W = []
            for q in B: w = (m0 - q); l = max(w.length, 1e-5); W.append(q + w * min(qal / l, .9))
            for q, e in [(q, ich) for q in B] + [(q, ich) for q in W] + [(q, ich + chuq) for q in W]: v.append(q - V((oq, 0, 0)) * e)
            for k in range(6): k2 = (k + 1) % 6; f += [(n0 + k, n0 + k2, n0 + 6 + k2, n0 + 6 + k), (n0 + 6 + k, n0 + 6 + k2, n0 + 12 + k2, n0 + 12 + k)]
    o = mesh('olti', v, f, m, False); orq(p, orqa, ich + chuq + .002, oq); return o
def orq(p, m, e, oq): o = p.copy(); o.data = p.data.copy(); bpy.context.collection.objects.link(o); o.location.x -= oq * e; o.data.materials[0] = m; return o
