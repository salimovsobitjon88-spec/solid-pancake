from detal import *
import kuzov as KZ
from qoplama import karbon
def chiziq(bvh, pts, oq, ich, n=40, tek=None):
    """(y,z) siniq chiziqni yuzaga tushiradi"""
    P = np.array(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, d[-1], n); R = []
    for y, z in zip(np.interp(u, d, P[:, 0]), np.interp(u, d, P[:, 1])):
        h = bvh.ray_cast(V((oq * 4, y, z)), V((-oq, 0, 0)))[0]
        if h: R.append(h - V((oq * ich, 0, 0)))
    return R
def naycha(n, P, r, m, ez=1.):
    c = bpy.data.curves.new(n, 'CURVE'); c.dimensions = '3D'; s = c.splines.new('POLY'); s.points.add(len(P) - 1); [setattr(s.points[i], 'co', (*p, 1)) for i, p in enumerate(P)]; c.bevel_depth = r; c.bevel_resolution = 3; c.use_fill_caps = True; c.materials.append(m); o = bpy.data.objects.new(n, c); bpy.context.collection.objects.link(o); return o
def yumaloq(w, h, r, n=7, siljish=0.):
    P = []
    for cx, cz, a in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for i in range(n): t = math.radians(a + 90 * i / (n - 1)); z = cz + r * math.sin(t); P.append((cx + r * math.cos(t) + siljish * z / h, z))
    return P
def ramka(n, joy, w, h, r, kes, m, sl=0., oq=1, ota=None):
    """kes: [(x, kattalashish)] boʻyicha yumaloq toʻrtburchak halqalar"""
    v, K = [], len(yumaloq(w, h, r)); N = len(kes)
    for x, e in kes: v += [(joy[0] + oq * x, joy[1] + a, joy[2] + b) for a, b in yumaloq(w + 2 * e, h + 2 * e, max(r + e, .002), siljish=sl)]
    return burchak(mesh(n, v, [(i * K + k, i * K + (k + 1) % K, (i + 1) * K + (k + 1) % K, (i + 1) * K + k) for i in range(N - 1) for k in range(K)], m, ota=ota), 50)
def kozgu(s, b, qora, al, qp):
    v, f = [], []; N = 48; X = [0, .004, .014, .035, .07, .11, .145, .158, .162, .158]; E = [.05, .22, .42, .64, .84, .96, 1, .985, .955, .93]
    for x, e in zip(X, E):
        for i in range(N):
            t = 2 * math.pi * i / N; c, q = math.cos(t), math.sin(t); k = 2 / 3.2; y = math.copysign(abs(c) ** k, c) * .108 * (e ** .8); z = math.copysign(abs(q) ** k, q) * (.060 if q > 0 else .050) * e * (1 + .10 * c); v.append((-.565 + x + .018 * (c + 1) * .5, s * (.985 + y), .925 + z + .012 * c))
    K = len(X); f = [(i * N + j, i * N + (j + 1) % N, (i + 1) * N + (j + 1) % N, (i + 1) * N + j) for i in range(K - 1) for j in range(N)] + [tuple(range(N))]; o = burchak(mesh('kozgu', v, f, b), 40); o.data.materials.append(qora)
    for p in o.data.polygons:
        if p.center.z < .902: p.material_index = 1
    R = [V(q) for q in v[-N:]]; o = mesh('kozguoyna', [p - V((.010, 0, 0)) for p in R], [tuple(range(N))], al, False); mesh('kozgulab', R + [p - V((.010, 0, 0)) for p in R], [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)], qp)
    w = [(-.500, .905, .884), (-.440, .905, .884), (-.450, .965, .892), (-.515, .965, .892), (-.470, .805, .800), (-.405, .805, .800), (-.410, .810, .842), (-.475, .810, .842)]; w = [(-.520, .880, .842), (-.455, .880, .842), (-.455, .985, .888), (-.520, .985, .888), (-.510, .790, .815), (-.440, .790, .815), (-.440, .790, .848), (-.510, .790, .848)]
    o = mesh('dasta', [(x, s * y, z) for x, y, z in w], [(0, 1, 2, 3), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3), (4, 7, 6, 5)], qora, False); q = o.modifiers.new('b', 'BEVEL'); q.width = .007; q.segments = 3
def mashina(rang=(.34, .008, .006), sub=4, chiroq=1.):
    v, f, mt, cr = yasa(); o, nn = quyish('tor', v, f, mt, cr, sub); R = panellar(o, nn); bpy.data.objects.remove(o)
    b = M('kuzov'); boyoq(b, rang); qp = M('qoraplastik', (.012, .012, .013), 0, .38); ql = M('qoralak', (.008, .008, .009), 0, .12, Coat_Weight=1.); ich = M('ichqora', (.004, .004, .004), 0, .8)
    oyna = shisha('oyna', (.42, .45, .44)); tin = shisha('faraoyna', (.93, .94, .95)); qiz = shisha('qizil', (.5, .008, .006)); kb = karbon(); al = M('xrom', (.75, .76, .78), 1, .08)
    for n, p in R.items(): p.data.materials[0] = oyna if 'oyna' in n else tin if n == 'fara' else qiz if n == 'orqachiroq' else ql if n == 'qirra' and 0 else kb if n in ('diffuzor', 'etak') else b
    for n, oq, Rr in (('panjara', -1, .024), ('havo', -1, .017), ('orqapanjara', 1, .017)): p = R.pop(n); panjara(p, ql, ich, Rr, .0030, .016, .020, oq); bpy.data.objects.remove(p)
    for n, oq, e in (('fara', -1, .060), ('orqachiroq', 1, .050)): orq(R[n], M('chiroqich', (.03, .03, .032), .5, .3) if n == 'fara' else M('qizilich', (.12, .004, .004), .2, .35), e, oq)
    for n, r, m in (('panjara', .0055, ql), ('havo', .0045, ql), ('orqapanjara', .0045, ql), ('fara', .0028, ql), ('orqachiroq', .0035, ql), ('yonhavo', .005, ql), ('yonoyna', .0035, ql), ('oldoyna', .0025, qp), ('orqaoyna', .0025, qp)):
        for L in KZ.HALQA.get(n, []):
            c = naycha('hoshiya', [p - q * .001 for p, q in L], r, m); c.data.splines[0].use_cyclic_u = True
    dg = bpy.context.evaluated_depsgraph_get(); oqn = nurli('led', (.80, .90, 1.), 14 * chiroq); qn = nurli('stop', (1., .02, .01), 7 * chiroq); F = BVHTree.FromObject(R['fara'], dg); B = BVHTree.FromObject(R['orqachiroq'], dg)
    C = np.array([q.co for q in R['fara'].data.vertices]); C = C[(C[:, 1] > 0) & (C[:, 0] < -1.9)]
    def che(y, t): s = C[abs(C[:, 1] - y) < .012]; return s[:, 2].min() * (1 - t) + s[:, 2].max() * t if len(s) else None
    ys = [y for y in np.linspace(C[:, 1].min() + .02, .80, 24) if che(y, .5)]
    for s in (1, -1):
        L = chiziq(F, [(s * y, che(y, .20)) for y in ys], -1, .014, 60); L and naycha('led', L, .0038, oqn)
    C2 = np.array([q.co for q in R['orqachiroq'].data.vertices]); zo = lambda y, t: (lambda q: q[:, 2].min() * (1 - t) + q[:, 2].max() * t)(C2[(abs(abs(C2[:, 1]) - y) < .03) & (C2[:, 0] > 2.0)])
    for t in (.28, .72): L = chiziq(B, [(y, zo(abs(y), t)) for y in np.linspace(-.80, .80, 41)], 1, .014, 120); naycha('stop', L, .0045, qn)
    G = gildirak(); W = []
    for c in (AF, AR):
        for s in (1, -1):
            e = bpy.data.objects.new(f'g_{"old" if c < 0 else "orqa"}_{"c" if s > 0 else "o"}', None); bpy.context.collection.objects.link(e); e.location = c, s * ((.965 if c < 0 else .990) - .1425), .345; e.rotation_euler = 0, 0, 0 if s > 0 else math.pi; W.append(e)
            for q in list(G.children):
                n = q.copy(); bpy.context.collection.objects.link(n); n.parent = e
            a = np.linspace(-.35, math.pi + .35, 40); vv = [(c + (RA + .012) * math.cos(t), s * y, .345 + (RA + .012) * math.sin(t)) for t in a for y in (.55, .84)]; mesh('kamar', vv, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(39)], ich); mesh('kamar2', [(c, s * .55, .345)] + [(c + .42 * math.cos(t), s * .55, max(.20, .345 + .42 * math.sin(t))) for t in np.linspace(0, 2 * math.pi, 40)], [(0, i, i + 1) for i in range(1, 40)], ich)
    [bpy.data.objects.remove(q) for q in list(G.children) + [G]]
    def quti(a, b, m, be=.02, rot=0):
        bpy.ops.mesh.primitive_cube_add(size=1, location=[(p + q) / 2 for p, q in zip(a, b)], rotation=(0, rot, 0)); q = bpy.context.object; q.dimensions = [abs(y - x) for x, y in zip(a, b)]; bpy.ops.object.transform_apply(location=False, rotation=False); q.data.materials.append(m); z = q.modifiers.new('b', 'BEVEL'); z.width = be; z.segments = 4; q.data.polygons.foreach_set('use_smooth', [True] * 6); return q
    te = M('charm', (.22, .10, .05), 0, .5); quti((-2.0, -.70, .17), (2.0, .70, .21), ich, .01); quti((-.78, -.66, .20), (-.45, .66, .80), ich, .06); quti((.62, -.7, .2), (.72, .7, .86), ich, .02)
    for s in (1, -1): quti((-.20, s * .18, .26), (.32, s * .62, .42), te, .06); quti((.28, s * .19, .36), (.42, s * .61, .90), te, .06, .28); quti((.46, s * .29, .90), (.54, s * .50, 1.02), te, .04, .2)
    bpy.ops.mesh.primitive_torus_add(major_radius=.165, minor_radius=.014, location=(-.36, .40, .80), rotation=(0, math.radians(-68), 0)); bpy.context.object.data.materials.append(qp)
    for s in (1, -1): kozgu(s, kb, ql, al, qp)
    p = R.pop('yonhavo'); q = p.copy(); q.data = p.data.copy(); bpy.context.collection.objects.link(q); q.data.materials[0] = ich; q.scale.y = .94; bpy.data.objects.remove(p)
    for s in (1, -1):
        for i in range(4): z = .36 + i * .075; quti((.50, s * .885, z), (.69, s * .905, z + .012), ql, .004)
        E = BVHTree.FromObject(R['eshik'], dg); hx, hz = .318, .700; P0 = E.ray_cast(V((hx, s * 4, hz)), V((0, -s, 0))); dd = bpy.data.objects.new('dastak', None); bpy.context.collection.objects.link(dd); n1 = P0[1] if P0[1].y * s > 0 else -P0[1]; dd.location = P0[0]; yy = V((-1, 0, 0)) * s; yy = (yy - n1 * yy.dot(n1)).normalized(); zz = n1.cross(yy); dd.matrix_world = __import__('mathutils').Matrix([[n1[k], yy[k], zz[k], P0[0][k]] for k in range(3)] + [[0, 0, 0, 1]])
        ramka('dastakramka', (0, 0, 0), .150, .032, .012, [(-.006, .0035), (.0016, .0026), (.0026, .0004), (.0016, -.0018), (-.002, -.003)], b, sl=.010, ota=dd); pl = yumaloq(.146, .029, .011, siljish=.010); mesh('dastaktag', [(.0008, a, c) for a, c in pl], [tuple(range(len(pl)))], ql, False, ota=dd)
        o = ramka('dastaktil', (.0005, s * .012, .002), .104, .0145, .0065, [(0, 0), (.0042, 0), (.0058, -.0016), (.0062, -.0055)], b, sl=.005, ota=dd); o = charx('kalit', [(.0005, .0026), (.0030, .0026), (.0040, .0020), (.0045, .0)], al, 24, ota=dd); o.rotation_euler = 0, 0, -math.pi / 2; o.location = .0008, -s * .056, 0
    qv = M('quvurichi', (.02, .02, .02), .8, .45)
    for s in (1, -1):
        BB = BVHTree.FromObject(R['orqabamper'], dg); x0 = max((BB.ray_cast(V((4, s * yy, zz)), V((-1, 0, 0)))[0] or V((2.1, 0, 0))).x for yy in (.44, .575, .71) for zz in (.375, .40, .43)) + .006
        pl = yumaloq(.292, .080, .028, siljish=-s * .035); mesh('quvurtag', [(x0, s * .575 + a, .405 + b) for a, b in pl], [tuple(range(len(pl)))], ich, False)
        ramka('quvur', (x0, s * .575, .405), .300, .088, .030, [(-.06, .004), (.012, .004), (.018, .001), (.018, -.004), (.012, -.007), (-.01, -.008)], ql, sl=-s * .035)
        for e in (-.070, .070): ramka('quvur2', (x0, s * .575 + e, .405), .116, .058, .022, [(.001, .001), (.024, .002), (.028, .000), (.028, -.003), (.022, -.005), (.001, -.008)], al, sl=-s * .02)
    yy = np.linspace(-.80, .80, 41); vv = [(OLD_X(5 * min(abs(q) / .80, 1) ** .9, 5) + dx, q, z) for q in yy for dx, z in ((-.030, .170), (-.034, .177), (-.030, .184), (.25, .184), (.25, .170))]; burchak(mesh('old_lab', vv, [(i * 5 + k, i * 5 + (k + 1) % 5, i * 5 + 5 + (k + 1) % 5, i * 5 + 5 + k) for i in range(40) for k in range(5)], kb))
    for i in range(-3, 4):
        w = .005; A = [(1.84, .245), (2.05, .190), (2.150, .205), (2.172, .262), (2.120, .330), (2.02, .31)]; vv = [(x, i * .175 * (1 + .04 * (x - 1.84)) + t, z) for t in (-w, w) for x, z in A]; o = mesh('qanotcha', vv, [tuple(range(5, -1, -1)), tuple(range(6, 12))] + [(k, (k + 1) % 6, 6 + (k + 1) % 6, 6 + k) for k in range(6)], kb, False); q = o.modifiers.new('b', 'BEVEL'); q.width = .002; q.segments = 2
    # orqa chiroq boʻlmalari
    dq = M('chiroqtosiq', (.02, .003, .003), .3, .25); rq = M('reflektor', (.45, .012, .010), .7, .18)
    for yy in [q for k in range(1, 7) for q in (k * .125, -k * .125)]:
        z0, z1 = zo(abs(yy), .04), zo(abs(yy), .96); h = B.ray_cast(V((4, yy, (z0 + z1) / 2)), V((-1, 0, 0)))[0]
        if h: quti((h.x - .046, yy - .004, z0), (h.x - .008, yy + .004, z1), dq, .0015)
    L = chiziq(B, [(y, zo(abs(y), .50)) for y in np.linspace(-.80, .80, 41)], 1, .030, 120); naycha('tosiq', L, .006, rq)
    # fara ichi: qirrali taglik va yumaloq xonalar
    fq = M('faraqirra', (.35, .36, .38), 1, .22); fr = M('fararamka', (.05, .05, .055), .7, .2)
    for s in (1, -1):
        for yy in np.arange(.535, .84, .0085):
            zz = che(yy, .5); 
            if zz is None: continue
            h = F.ray_cast(V((-4, s * yy, zz)), V((1, 0, 0)))[0]
            if h: a, bb = che(yy, .06), che(yy, .30); quti((h.x + .016, s * yy - .0018, a), (h.x + .055, s * yy + .0018, a + (bb - a) * .45), fq, .0006)
        # 54478: qaytargich chuqurchasi, silindr halqalari, yarim shar linza, ichida lampa
        lz = shisha('linzashisha', (.96, .97, .98)); qt = M('qaytargich', (.80, .81, .83), 1, .07); hl = M('halqa', (.05, .05, .055), .8, .18); lam = nurli('lampa', (.86, .93, 1.), 9 * chiroq)
        for yy in (.598, .664, .728):
            z = che(yy, .62); h = F.ray_cast(V((-4, s * yy, z)), V((1, 0, 0)))[0]
            if not h: continue
            g = bpy.data.objects.new('farako', None); bpy.context.collection.objects.link(g); g.location = h + V((.016, 0, 0)); g.rotation_euler = 0, 0, math.pi / 2
            charx('halqa', [(.0225, -.045), (.0270, -.045), (.0275, -.002), (.0268, 0), (.0250, .0008), (.0238, -.001), (.0234, -.006), (.0215, -.0075), (.0205, -.0065), (.0200, -.009)], hl, 64, ota=g)
            charx('chuqur', [(.0200, -.009)] + [(.0200 * math.cos(a), -.009 - .022 * math.sin(a)) for a in np.linspace(.1, 1.5, 12)], qt, 64, ota=g)
            charx('linza', [(.0178 * math.cos(a), -.0125 + .0105 * math.sin(a)) for a in np.linspace(0, 1.56, 14)], lz, 64, ota=g); charx('linzahalqa', [(.0178, -.016), (.0200, -.016), (.0200, -.0118), (.0180, -.0112), (.0178, -.0125)], qt, 64, ota=g)
            charx('lampa', [(.0042 * math.cos(a), -.026 + .0050 * math.sin(a)) for a in np.linspace(0, 1.55, 8)], lam, 24, ota=g)
    return R, W
