from detal import *
def chiziq(bvh, pts, oq, ich, n=40, tek=None):
    """(y,z) siniq chiziqni yuzaga tushiradi"""
    P = np.array(pts, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; u = np.linspace(0, d[-1], n); R = []
    for y, z in zip(np.interp(u, d, P[:, 0]), np.interp(u, d, P[:, 1])):
        h = bvh.ray_cast(V((oq * 4, y, z)), V((-oq, 0, 0)))[0]
        if h: R.append(h - V((oq * ich, 0, 0)))
    return R
def naycha(n, P, r, m, ez=1.):
    c = bpy.data.curves.new(n, 'CURVE'); c.dimensions = '3D'; s = c.splines.new('POLY'); s.points.add(len(P) - 1); [setattr(s.points[i], 'co', (*p, 1)) for i, p in enumerate(P)]; c.bevel_depth = r; c.bevel_resolution = 3; c.use_fill_caps = True; c.materials.append(m); o = bpy.data.objects.new(n, c); bpy.context.collection.objects.link(o); return o
def mashina(rang=(.34, .008, .006), sub=4, chiroq=1.):
    v, f, mt, cr = yasa(); o, nn = quyish('tor', v, f, mt, cr, sub); R = panellar(o, nn); bpy.data.objects.remove(o)
    b = M('kuzov'); boyoq(b, rang); qp = M('qoraplastik', (.012, .012, .013), 0, .38); ql = M('qoralak', (.008, .008, .009), 0, .12, Coat_Weight=1.); ich = M('ichqora', (.004, .004, .004), 0, .8)
    oyna = shisha('oyna', (.16, .17, .17)); tin = shisha('faraoyna', (.93, .94, .95)); qiz = shisha('qizil', (.5, .008, .006)); al = M('xrom', (.75, .76, .78), 1, .08)
    for n, p in R.items(): p.data.materials[0] = oyna if 'oyna' in n else tin if n == 'fara' else qiz if n == 'orqachiroq' else ql if n == 'qirra' and 0 else qp if n in ('diffuzor', 'etak') else b
    for n, oq, Rr in (('panjara', -1, .024), ('havo', -1, .017), ('orqapanjara', 1, .017)): p = R.pop(n); panjara(p, ql, ich, Rr, .0030, .016, .020, oq); bpy.data.objects.remove(p)
    for n, oq, e in (('fara', -1, .060), ('orqachiroq', 1, .050)): orq(R[n], M('chiroqich', (.03, .03, .032), .5, .3) if n == 'fara' else M('qizilich', (.12, .004, .004), .2, .35), e, oq)
    dg = bpy.context.evaluated_depsgraph_get(); oqn = nurli('led', (.80, .90, 1.), 14 * chiroq); qn = nurli('stop', (1., .02, .01), 7 * chiroq); F = BVHTree.FromObject(R['fara'], dg); B = BVHTree.FromObject(R['orqachiroq'], dg)
    C = np.array([q.co for q in R['fara'].data.vertices]); C = C[(C[:, 1] > 0) & (C[:, 0] < -1.9)]
    def che(y, t): s = C[abs(C[:, 1] - y) < .012]; return s[:, 2].min() * (1 - t) + s[:, 2].max() * t if len(s) else None
    ys = [y for y in np.linspace(C[:, 1].min() + .02, .80, 24) if che(y, .5)]
    for s in (1, -1):
        L = chiziq(F, [(s * y, che(y, .20)) for y in ys], -1, .014, 60); L and naycha('led', L, .0038, oqn)
        for i, y in enumerate((.60, .665, .725)):
            z = che(y, .60); h = F.ray_cast(V((-4, s * y, z)), V((1, 0, 0)))[0]
            if h:
                l = charx('linza', [(.0005, .012), (.010, .010), (.016, .004), (.018, -.004), (.022, -.004), (.023, -.02)], M('linza', (.5, .55, .6), 1, .05), 48); l.rotation_euler = 0, 0, math.pi / 2; l.location = h + V((.040, 0, 0))
    C2 = np.array([q.co for q in R['orqachiroq'].data.vertices]); zo = lambda y, t: (lambda q: q[:, 2].min() * (1 - t) + q[:, 2].max() * t)(C2[(abs(abs(C2[:, 1]) - y) < .03) & (C2[:, 0] > 2.0)])
    for t in (.28, .72): L = chiziq(B, [(y, zo(abs(y), t)) for y in np.linspace(-.80, .80, 41)], 1, .014, 120); naycha('stop', L, .0045, qn)
    G = gildirak(); W = []
    for c in (AF, AR):
        for s in (1, -1):
            e = bpy.data.objects.new(f'g_{"old" if c < 0 else "orqa"}_{"c" if s > 0 else "o"}', None); bpy.context.collection.objects.link(e); e.location = c, s * ((.965 if c < 0 else .990) - .1425), .345; e.rotation_euler = 0, 0, 0 if s > 0 else math.pi; W.append(e)
            for q in list(G.children):
                n = q.copy(); bpy.context.collection.objects.link(n); n.parent = e
            a = np.linspace(-.35, math.pi + .35, 40); vv = [(c + RA * 1.0 * math.cos(t), s * y, .345 + (RA + .004) * math.sin(t)) for t in a for y in (.55, .93)]; mesh('kamar', vv, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(39)], ich); mesh('kamar2', [(c, s * .55, .345)] + [(c + .42 * math.cos(t), s * .55, .345 + .42 * math.sin(t)) for t in np.linspace(0, 2 * math.pi, 40)], [(0, i, i + 1) for i in range(1, 40)], ich)
    [bpy.data.objects.remove(q) for q in list(G.children) + [G]]
    def quti(a, b, m, be=.02, rot=0):
        bpy.ops.mesh.primitive_cube_add(size=1, location=[(p + q) / 2 for p, q in zip(a, b)], rotation=(0, rot, 0)); q = bpy.context.object; q.dimensions = [abs(y - x) for x, y in zip(a, b)]; bpy.ops.object.transform_apply(location=False, rotation=False); q.data.materials.append(m); z = q.modifiers.new('b', 'BEVEL'); z.width = be; z.segments = 4; q.data.polygons.foreach_set('use_smooth', [True] * 6); return q
    te = M('charm', (.035, .022, .018), 0, .5); quti((-2.0, -.70, .17), (2.0, .70, .21), ich, .01); quti((-.78, -.66, .20), (-.45, .66, .80), ich, .06); quti((.62, -.7, .2), (.72, .7, .86), ich, .02)
    for s in (1, -1): quti((-.20, s * .18, .26), (.32, s * .62, .42), te, .06); quti((.28, s * .19, .36), (.42, s * .61, .90), te, .06, .28); quti((.46, s * .29, .90), (.54, s * .50, 1.02), te, .04, .2)
    bpy.ops.mesh.primitive_torus_add(major_radius=.165, minor_radius=.014, location=(-.36, .40, .80), rotation=(0, math.radians(-68), 0)); bpy.context.object.data.materials.append(qp)
    for s in (1, -1):                                                                          # koʻzgu: siyrak quti + subdivision
        vv = [(-.50, .86, .86), (-.50, 1.06, .875), (-.50, 1.07, .965), (-.50, .87, .955), (-.395, .85, .855), (-.395, 1.07, .87), (-.395, 1.08, .985), (-.395, .86, .975), (-.56, .90, .885), (-.56, 1.03, .895), (-.56, 1.035, .94), (-.56, .905, .935)]; ff = [(8, 9, 10, 11), (0, 1, 9, 8), (1, 2, 10, 9), (2, 3, 11, 10), (3, 0, 8, 11), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)]
        q = mesh('kozgu', [(x, s * y, z) for x, y, z in vv], ff, b); z = q.modifiers.new('s', 'SUBSURF'); z.levels = z.render_levels = 3; q = mesh('kozguoyna', [(-.405, s * y, z) for y, z in ((.875, .875), (1.05, .885), (1.06, .965), (.88, .955))], [(0, 1, 2, 3)], al); naycha('dasta', [V((-.47, s * .80, .845)), V((-.47, s * .86, .868)), V((-.46, s * .92, .885))], .013, qp)
    p = R.pop('yonhavo'); q = p.copy(); q.data = p.data.copy(); bpy.context.collection.objects.link(q); q.data.materials[0] = ich; q.scale.y = .94; bpy.data.objects.remove(p)
    for s in (1, -1):
        for i in range(4): z = .36 + i * .075; quti((.50, s * .885, z), (.69, s * .905, z + .012), ql, .004)
        quti((-.02 + .25, s * .893, .705), (.40, s * .905, .722), b, .006)
    for s in (1, -1):
        for e in (.0, .17): o = charx('quvur', [(.030, -.06), (.034, .0), (.040, .006), (.045, .0), (.045, -.08)], al, 48); o.rotation_euler = 0, 0, -math.pi / 2; o.scale = 1.35, 1, .85; o.location = 2.155, s * (.40 + e * .8), .345
    yy = np.linspace(-.80, .80, 41); vv = [(OLD_X(5 * min(abs(q) / .80, 1) ** .9, 5) + dx, q, z) for q in yy for dx, z in ((-.030, .170), (-.034, .177), (-.030, .184), (.25, .184), (.25, .170))]; burchak(mesh('old_lab', vv, [(i * 5 + k, i * 5 + (k + 1) % 5, i * 5 + 5 + (k + 1) % 5, i * 5 + 5 + k) for i in range(40) for k in range(5)], ql))
    for i in (-2.5, -1.5, -.5, .5, 1.5, 2.5): mesh('qanotcha', [(1.80, i * .10 + t, .215) for t in (-.004, .004)] + [(2.11, i * .10 + t, .225) for t in (-.004, .004)] + [(2.135, i * .10 + t, .325) for t in (-.004, .004)] + [(1.9, i * .10 + t, .30) for t in (-.004, .004)], [(0, 2, 4, 6), (1, 7, 5, 3), (0, 1, 3, 2), (2, 3, 5, 4)], ql, False)
    return R, W
