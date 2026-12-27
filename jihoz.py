"""Tayyor buyumlar to'plami (Blender 5.3, oynasiz). Har funksiya bitta obyekt qaytaradi: tagi z=0 da, o'lchami metrda.
Usullar (darslardan): aylanma profil, bevel+subdivision, wireframe, burama (twist), yuzaga sochish, shovqinli material, Object Info random."""
import bpy, bmesh, math, numpy as np
from mathutils import Vector as V, Matrix as M
PI = math.pi
def mat(n, rang=(.8, .8, .8), rough=.5, **k):
    if n in bpy.data.materials: return bpy.data.materials[n]
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*rang, 1); b.inputs['Roughness'].default_value = rough
    for a, v in k.items(): b.inputs[a.replace('_', ' ')].default_value = v
    return m
def yogoch(n='yogoch', a=(.30, .13, .045), b=(.52, .27, .11), tola=(1, 14, 1), rough=.5):
    """protsedura yog'och: cho'zilgan shovqin -> Color Ramp; rasm kerak emas"""
    if n in bpy.data.materials: return bpy.data.materials[n]
    m = mat(n, a, rough); t = m.node_tree; N = t.nodes.new; c = N('ShaderNodeTexCoord'); p = N('ShaderNodeMapping'); p.inputs['Scale'].default_value = tola; z = N('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = 2.2; z.inputs['Detail'].default_value = 6; z.inputs['Distortion'].default_value = .6
    r = N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .32; r.color_ramp.elements[0].color = (*a, 1); r.color_ramp.elements[1].position = .68; r.color_ramp.elements[1].color = (*b, 1); u = N('ShaderNodeBump'); u.inputs['Strength'].default_value = .12; u.inputs['Distance'].default_value = .01; B = t.nodes['Principled BSDF']; L = t.links.new
    L(c.outputs['Object'], p.inputs[0]); L(p.outputs[0], z.inputs['Vector']); L(z.outputs[0], r.inputs[0]); L(r.outputs[0], B.inputs['Base Color']); L(z.outputs[0], u.inputs['Height']); L(u.outputs[0], B.inputs['Normal']); return m
def obj(n, vs, fs, m=None, silliq=True):
    d = bpy.data.meshes.new(n); d.from_pydata([tuple(map(float, v)) for v in vs], [], fs); d.validate(); d.update(); o = bpy.data.objects.new(n, d); bpy.context.collection.objects.link(o)
    d.polygons.foreach_set('use_smooth', [silliq] * len(d.polygons)); m and d.materials.append(m); return o
def qot(o):                                   # modifikatorlarni qotirish
    g = bpy.context.evaluated_depsgraph_get(); g.update(); d = bpy.data.meshes.new_from_object(o.evaluated_get(g)); o.modifiers.clear(); o.data = d; return o
def mod(o, tur, **k):
    m = o.modifiers.new(tur, tur)
    for a, v in k.items(): setattr(m, a, v)
    return o
def bevel(o, w=.01, seg=3, sub=0): mod(o, 'BEVEL', width=w, segments=seg, limit_method='ANGLE', harden_normals=False); sub and mod(o, 'SUBSURF', levels=sub, render_levels=sub); return qot(o)
def quti(x, y, z, c=(0, 0, 0), m=None, w=.01, seg=3, bur=None):
    vs = [((i - .5) * x, (j - .5) * y, (k - .5) * z) for i in (0, 1) for j in (0, 1) for k in (0, 1)]; o = obj('q', vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], m)
    if w: bevel(o, min(w, .45 * min(x, y, z)), seg)
    if bur: o.data.transform(M.Rotation(bur[1], 4, bur[0]))
    o.data.transform(M.Translation(c)); return o
def aylanma(pr, m=None, n=48, c=(0, 0, 0), f=None, sub=0):
    """profil [(radius, z)...] ni o'q atrofida aylantiradi (Screw/spin); f(burchak, i) radius ko'paytmasi"""
    vs = [((r * (f(a, i) if f else 1)) * math.cos(a) + c[0], (r * (f(a, i) if f else 1)) * math.sin(a) + c[1], z + c[2]) for i, (r, z) in enumerate(pr) for a in np.linspace(0, 2 * PI, n, endpoint=False)]
    fs = [(i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j) for i in range(len(pr) - 1) for j in range(n)]
    if pr[0][0] > 1e-4: fs.append(list(range(n))[::-1])
    if pr[-1][0] > 1e-4: fs.append([len(vs) - n + j for j in range(n)])
    o = obj('a', vs, fs, m); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free()
    if sub: mod(o, 'SUBSURF', levels=sub, render_levels=sub); qot(o); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    return o
def nay(yo, r, m=None, n=12, yopiq=False):     # yo'l bo'ylab naycha
    c = bpy.data.curves.new('n', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r if np.isscalar(r) else 1; c.bevel_resolution = n // 4; c.use_fill_caps = True; s = c.splines.new('POLY'); s.points.add(len(yo) - 1); s.use_cyclic_u = yopiq
    for i, p in enumerate(yo): s.points[i].co = (*p, 1); s.points[i].radius = 1 if np.isscalar(r) else r[i]
    o = bpy.data.objects.new('n', c); bpy.context.collection.objects.link(o); g = bpy.context.evaluated_depsgraph_get(); g.update(); d = bpy.data.meshes.new_from_object(o.evaluated_get(g)); bpy.data.objects.remove(o); q = bpy.data.objects.new('n', d); bpy.context.collection.objects.link(q); d.polygons.foreach_set('use_smooth', [True] * len(d.polygons)); m and d.materials.append(m); return q
def bir(nom, L, joy=(0, 0, 0), bur=0., k=1.):  # qismlarni bitta obyektga yig'ish
    if any(o.data.uv_layers for o in L) and not L[0].data.uv_layers: L[0].data.uv_layers.new(name='UVMap')      # join faqat birinchisidagi UV qatlamini saqlaydi
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in L: o.select_set(True)
    bpy.context.view_layer.objects.active = L[0]; len(L) > 1 and bpy.ops.object.join(); o = L[0]; o.name = nom; o.select_set(False); o.location = joy; o.rotation_euler[2] = bur; o.scale = (k,) * 3; return o
def shakl(o, f): P = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', P); P = f(P.reshape(-1, 3)); o.data.vertices.foreach_set('co', P.ravel()); o.data.update(); return o
def panjara(nx, ny, f, m=None, qal=0., sub=1): # f(u, v) -> nuqta; egilgan plastinka, Solidify, Subdivision
    vs = [f(i / nx, j / ny) for i in range(nx + 1) for j in range(ny + 1)]; o = obj('p', vs, [(i * (ny + 1) + j, (i + 1) * (ny + 1) + j, (i + 1) * (ny + 1) + j + 1, i * (ny + 1) + j + 1) for i in range(nx) for j in range(ny)], m)
    if qal: mod(o, 'SOLIDIFY', thickness=qal, offset=0)
    if sub: mod(o, 'SUBSURF', levels=sub, render_levels=sub)
    return qot(o)
sm = lambda t: (lambda t: t * t * (3 - 2 * t))(np.clip(t, 0, 1))
# ---------------- buyumlar ----------------
def stul(rang=None, **k):
    m = mat('stul', rang, .5) if rang else yogoch(); L = [quti(.42, .42, .04, (0, 0, .45), m, .015)] + [quti(.045, .045, .45, (x * .18, y * .18, .22), m, .008) for x in (1, -1) for y in (1, -1)]
    L += [quti(.045, .04, .52, (x * .18, .2, .72), m, .01, 3) for x in (1, -1)] + [quti(.36, .022, .07, (0, .2, z), m, .01) for z in (.62, .76, .92)]; return bir('stul', L, **k)
def stol(x=1.2, y=.7, z=.74, **k): m = yogoch(); return bir('stol', [quti(x, y, .04, (0, 0, z), m, .012), quti(x - .12, y - .12, .08, (0, 0, z - .06), m, .005)] + [quti(.065, .065, z - .02, (a * (x / 2 - .08), b * (y / 2 - .08), z / 2 - .01), m, .01) for a in (1, -1) for b in (1, -1)], **k)
def xontaxta(x=1.1, y=.8, **k): return stol(x, y, .34, **k)
def savat(rang=(.62, .08, .06), **k):          # wireframe modifikatori: katakli yuza -> panjara
    m = mat('savat%g' % rang[0], rang, .4); pr = [(.10 + .045 * t, .27 * t) for t in np.linspace(0, 1, 13)]; o = aylanma([(1e-5, 0), (.05, 0)] + pr, m, 36); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[f for f in b.faces if len(f.verts) > 4], context='FACES'); b.to_mesh(o.data); b.free()
    mod(o, 'WIREFRAME', thickness=.007); qot(o); return bir('savat', [o, nay([(.147 * math.cos(a), .147 * math.sin(a), .272) for a in np.linspace(0, 2 * PI, 48, endpoint=False)], .008, m, yopiq=True)], **k)
def koptok(r=.11, **k):                         # ikosaedr uchlarini kesish -> 12 beshburchak + 20 oltiburchak
    b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=1, radius=1); bmesh.ops.bevel(b, geom=b.verts[:], offset=1.0515 / 3, segments=1, affect='VERTICES'); q = [len(f.verts) == 5 for f in b.faces]; b.faces.ensure_lookup_table(); vs, fs, mi = [], [], []
    for i, f in enumerate(b.faces):               # har bo'lak alohida: chok chiqadi
        c = f.calc_center_median(); P = [v.co for v in f.verts]; n = len(P); K = 6
        for j in range(n):
            A, B = P[j], P[(j + 1) % n]; id_ = {}
            for a in range(K + 1):
                for e in range(K + 1 - a): u, w = a / K, e / K; p = c + (A - c) * u + (B - c) * w; t = max(0, u + w - .8) / .2; id_[a, e] = len(vs); vs.append(p.normalized() * r * (1 - .022 * t ** 2.2))
            for a in range(K):
                for e in range(K - a):
                    fs.append((id_[a, e], id_[a + 1, e], id_[a, e + 1])); mi.append(q[i])
                    if e < K - a - 1: fs.append((id_[a + 1, e], id_[a + 1, e + 1], id_[a, e + 1])); mi.append(q[i])
    b.free(); o = obj('koptok', vs, fs, mat('oq_charm', (.85, .85, .83), .35, Coat_Weight=.3)); o.data.materials.append(mat('qora_charm', (.012, .012, .014), .35, Coat_Weight=.3)); o.data.polygons.foreach_set('material_index', [int(x) for x in mi]); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free()
    o.data.transform(M.Rotation(.4, 4, 'X') @ M.Rotation(.3, 4, 'Y')); o.data.transform(M.Translation((0, 0, r))); return bir('koptok', [o], **k)
def qadah(metall=True, **k): m = mat('polat', (.62, .63, .65), .16, Metallic=1.) if metall else mat('shisha', (1, 1, 1), .02, Transmission_Weight=1., IOR=1.45); return bir('qadah', [aylanma([(1e-5, 0), (.034, 0), (.036, .003), (.03, .008), (.012, .018), (.010, .035), (.016, .05), (.034, .066), (.038, .09), (.037, .12), (.043, .15), (.0445, .152), (.0415, .15), (.035, .12), (.0355, .09), (.03, .07), (1e-5, .058)], m, 48, sub=2)], **k)
def piyola(**k): m = mat('chinni', (.86, .87, .88), .12, Coat_Weight=.6); g = mat('kok_naqsh', (.02, .09, .42), .15, Coat_Weight=.6); return bir('piyola', [aylanma([(1e-5, .004), (.022, .004), (.022, 0), (.026, 0), (.027, .008), (.045, .022), (.054, .044), (.057, .062), (.0565, .064), (.055, .062), (.051, .044), (.042, .025), (1e-5, .013)], m, 48, sub=2)] + [nay([(.0545 * math.cos(a), .0545 * math.sin(a), .045) for a in np.linspace(0, 2 * PI, 48, endpoint=False)], .0016, g, yopiq=True)] + [nay([((.0508 + .0031 * math.cos(q)) * math.cos(a + .1 * math.sin(q)), (.0508 + .0031 * math.cos(q)) * math.sin(a + .1 * math.sin(q)), .034 + .008 * math.cos(q)) for q in np.linspace(0, 2 * PI, 14, endpoint=False)], .0013, g, 8, True) for a in np.linspace(0, 2 * PI, 9, endpoint=False)], **k)
def shaxmat(**k):
    a, b = mat('shax_oq', (.78, .62, .42), .3, Coat_Weight=.4), mat('shax_qora', (.06, .025, .012), .3, Coat_Weight=.4); s = .045; o = quti(.42, .42, .022, (0, 0, .011), yogoch(), .006); return bir('shaxmat', [o] + [quti(s, s, .004, ((i - 3.5) * s, (j - 3.5) * s, .023), (a, b)[(i + j) % 2 == 0], 0) for i in range(8) for j in range(8)], **k)
def orindiq_(m, z0=.43, naqsh=False):          # egilgan bitta plastinka: o'rindiq + suyanchiq
    def f(u, v):
        x = (u - .5) * 2; t = v; w = .235 - .03 * sm((t - .75) / .25); y = -.24 + .43 * min(t / .5, 1) + .10 * max(0, (t - .5) / .5); z = z0 + .02 - .035 * math.sin(PI * min(t / .5, 1)) + .47 * max(0, t - .45) / .55 * sm((t - .43) / .1); e = abs(x) ** 3; q = 0
        if naqsh and t > .55: q = -.022 * max(math.exp(-((math.sin(2 * PI * u * 1.5)) / .16) ** 2), math.exp(-(math.sin(PI * (t - .55) / .45 * 4) / .2) ** 2)) + .012
        if naqsh and t <= .55: q = .02 * math.sin(PI * u) * math.sin(PI * t / .55)
        return (x * w * (1 - .12 * sm((t - .85) / .15) * abs(x)), y - .05 * e * sm((t - .45) / .3) - q * sm((t - .4) / .2), z + .045 * e * (1 - sm((t - .5) / .3)) + q * (1 - sm((t - .4) / .2)))
    return panjara(36 if naqsh else 14, 48 if naqsh else 18, f, m, .065 if naqsh else .016, 1)
def kutish_orindigi(n=3, rang=(.02, .07, .45), **k):
    m, t = mat('plastik%g' % rang[2], rang, .3), mat('qora_metall', (.02, .02, .022), .4, Metallic=.8); L = []
    for i in range(n): o = orindiq_(m); o.data.transform(M.Translation(((i - (n - 1) / 2) * .52, 0, 0))); L.append(o)
    w = n * .52; return bir('kutish_orindigi', L + [quti(w, .06, .05, (0, .0, .385), t, .008)] + [q for s in (1, -1) for q in (quti(.05, .05, .36, (s * (w / 2 - .12), 0, .19), t, .006), quti(.06, .46, .035, (s * (w / 2 - .12), 0, .018), t, .012))], **k)
def kreslo(rang=(.018, .016, .016), **k): x = mat('xrom', (.75, .76, .78), .12, Metallic=1.); return bir('kreslo', [orindiq_(mat('charm%g' % rang[0], rang, .32, Coat_Weight=.25), .42, True), aylanma([(1e-5, 0), (.2, 0), (.205, .008), (.18, .018), (.06, .03), (.032, .06), (.028, .2), (.03, .36), (.07, .39), (1e-5, .39)], x, 48)], **k)
def qoshiq(**k):
    m = mat('polat', (.62, .63, .65), .16, Metallic=1.)
    def f(u, v): x = (u - .5) * 2; t = v; ko = t < .3; w = .0205 * math.sqrt(max(1e-3, 1 - ((t - .15) / .152) ** 2)) if ko else 0; w = max(w, .0032 + .0045 * sm((t - .35) / .65)) * (1 - .5 * sm((t - .95) / .05)); d = -.009 * (1 - x * x) * max(0, 1 - ((t - .15) / .152) ** 2) if ko else 0; return (x * w, t * .19 - .03, .010 + d + .012 * sm((t - .25) / .2) - .008 * sm((t - .5) / .5))
    return bir('qoshiq', [panjara(12, 60, f, m, .0016, 1)], **k)
def uycha(devor=(.10, .52, .50), tom=(.30, .07, .45), **k):    # sodda ertak uychasi
    d, t, o, y = mat('devor%g' % devor[1], devor, .7), mat('tom%g' % tom[0], tom, .6), mat('oq_boyoq', (.86, .86, .84), .5), mat('oyna', (.25, .5, .75), .06, Coat_Weight=1.); W, D, H, R = 3., 3.6, 2.6, 1.7; vs = [(x * W / 2, s * D / 2, z) for s in (-1, 1) for x, z in ((-1, 0), (1, 0), (1, H), (0, H + R), (-1, H))]
    vs = [((v[0] if abs(v[0]) > .01 and v[2] != H + R else 0), v[1], v[2]) for v in vs]; L = [obj('d', vs, [(0, 1, 2, 3, 4), (9, 8, 7, 6, 5), (0, 5, 6, 1), (1, 6, 7, 2), (2, 7, 8, 3), (3, 8, 9, 4), (4, 9, 5, 0)], d, False)]; q = math.atan2(R, W / 2); l = math.hypot(R, W / 2) + .45
    for s in (1, -1): a = quti(l, D + .7, .14, (0, 0, 0), t, .03); a.data.transform(M.Translation((0, 0, H + R + .1)) @ M.Rotation(s * q, 4, 'Y') @ M.Translation((s * l / 2, 0, 0))); L.append(a)
    def rom(x, z, w, h, eshik=False, yon=0):
        p = [quti(w, .06, h, (0, 0, 0), o if eshik else y, .01)] + [quti(w + .16, .1, .08, (0, -.01, s * h / 2), o, .015) for s in (1, -1)] + [quti(.08, .1, h + .08, (s * w / 2, -.01, 0), o, .015) for s in (1, -1)]
        p += [quti(w * .36, .03, h * .38, (sx * w * .22, -.04, sz * h * .22), d, .02) for sx in (1, -1) for sz in (1, -1)] + [aylanma([(1e-5, -.03), (.035, -.02), (.035, .02), (1e-5, .03)], mat('oltin', (.8, .5, .12), .2, Metallic=1.), 16, (w * .4, -.08, 0))] if eshik else [quti(.04, .08, h, (0, -.01, 0), o, .008), quti(w, .08, .04, (0, -.01, 0), o, .008)]
        for a in p: a.data.transform((M.Translation((yon * W / 2, x, z)) @ M.Rotation(yon * PI / 2, 4, 'Z')) if yon else M.Translation((x, -D / 2, z)))
        L.extend(p)
    rom(0, 1.05, .95, 2., True); rom(0, 3.1, .7, .7); [rom(yy, 1.5, .8, .9, yon=s) for s in (1, -1) for yy in (-.8, .9)]; L.append(quti(.42, .42, 1.3, (.85, .8, H + R - .2), mat('gisht', (.42, .13, .08), .8), .02)); L.append(quti(1.4, .7, .14, (0, -D / 2 - .4, .07), mat('tosh', (.45, .44, .42), .85), .03)); return bir('uycha', L, **k)
def donat(rang=(.20, .055, .02), sepma=170, **k):
    rng = np.random.default_rng(3); X, Yy = mat('xamir', (.72, .38, .13), .6, Subsurface_Weight=.25, Subsurface_Scale=.01), mat('glazur%g' % rang[0], rang, .18, Coat_Weight=.5); R, r = .036, .019; n, m_ = 72, 28
    tq = lambda a, b, g=0: V(((R + (r + g) * math.cos(b)) * math.cos(a), (R + (r + g) * math.cos(b)) * math.sin(a), r * .85 + (r + g) * .85 * math.sin(b) + .0012 * math.sin(3 * a + 1) * math.sin(b)))
    a = obj('x', [tq(2 * PI * i / n, 2 * PI * j / m_) for i in range(n) for j in range(m_)], [(i * m_ + j, (i + 1) % n * m_ + j, (i + 1) % n * m_ + (j + 1) % m_, i * m_ + (j + 1) % m_) for i in range(n) for j in range(m_)], X); K = 16; oq = lambda A: -.05 + .16 * math.sin(5 * A) + .13 * math.sin(8 * A + 2) + .07 * math.sin(13 * A); vs = []
    for i in range(n):
        A = 2 * PI * i / n; b0, b1 = -oq(A) - .1, PI + .1 + .5 * oq(A + 1)
        for j in range(K + 1): t = j / K; vs.append(tq(A, b0 + (b1 - b0) * t, .0026 * (1 - (2 * t - 1) ** 8) ** .5 + .0002))
    b = obj('g', vs, [(i * (K + 1) + j, (i + 1) % n * (K + 1) + j, (i + 1) % n * (K + 1) + j + 1, i * (K + 1) + j + 1) for i in range(n) for j in range(K)], Yy); mod(b, 'SUBSURF', levels=1, render_levels=1); qot(b); L = [a, b]; rg = [(.85, .1, .2), (.95, .7, .1), (.1, .55, .8), (.2, .7, .25), (.9, .88, .85), (.8, .2, .6)]
    for i in range(sepma):                       # yuzaga sochish: normalga tik, yo'nalishi tasodifiy
        A, b_ = rng.uniform(0, 2 * PI), rng.normal(PI / 2, .42); p = tq(A, b_, .0032); nn = (tq(A, b_, .01) - tq(A, b_, 0)).normalized(); T = nn.orthogonal(); T = (M.Rotation(rng.uniform(0, 6.3), 3, nn) @ T).normalized(); c = rng.integers(6); L.append(nay([p - T * .0017, p + T * .0017], .00062, mat('sepma%d' % c, rg[c], .3), 8))
    return bir('donat', L, **k)
def kubik(**k):
    r = [(.65, .02, .02), (.9, .25, .02), (.85, .85, .83), (.9, .7, .02), (.02, .35, .08), (.02, .08, .5)]; s = .019; L = [quti(s, s, s, ((i - 1) * s, (j - 1) * s, (h - .5 + .5) * s + s / 2), mat('qora_plastik', (.01, .01, .012), .3), .002, 2) for i in range(3) for j in range(3) for h in range(3) if (i, j, h) != (1, 1, 1)]
    for ax in range(3):
        for sg in (0, 1):
            for i in range(3):
                for j in range(3): c = [0, 0, 0]; c[ax] = (sg * 2 - 1) * 1.5 * s; c[(ax + 1) % 3] = (i - 1) * s; c[(ax + 2) % 3] = (j - 1) * s; d = [s * .84] * 3; d[ax] = .0012; c[2] += 1.5 * s; L.append(quti(*d, c, mat('kub%d' % (ax * 2 + sg), r[ax * 2 + sg], .25), .0005, 2))
    return bir('kubik', L, **k)
def sovga(rang=(.02, .32, .34), lenta=(.62, .03, .04), s=.3, **k):
    a, b = mat('qogoz%g' % rang[1], rang, .45), mat('lenta%g' % lenta[0], lenta, .28, Sheen_Weight=.4); L = [quti(s, s, s * .8, (0, 0, s * .4), a, .008), quti(s * 1.08, s * 1.08, s * .22, (0, 0, s * .82), a, .008)]
    for q in (0, 1): L += [quti(*((s * .2, s * 1.012) if q else (s * 1.012, s * .2)), s * .8, (0, 0, s * .402), b, .003), quti(*((s * .2, s * 1.092) if q else (s * 1.092, s * .2)), s * .23, (0, 0, s * .823), b, .003)]
    for i in range(6):                            # bant: yopiq halqalar
        az = i * PI / 3 + .2; ca, sa = math.cos(az), math.sin(az); kk = 1 if i % 2 else .82
        def f(u, v): t = 2 * PI * v; x = (.27 * (1 - math.cos(t)) / 2 ) * s * 1.6 * kk; z = s * .93 + s * .19 * math.sin(t) * (1 - math.cos(t)) / 1.4 * (1 if math.sin(t) > 0 else .15) + .004; y = (u - .5) * s * .19 * (.35 + .65 * math.sin(t / 2) ** .7); return (x * ca - y * sa, x * sa + y * ca, z)
        L.append(panjara(3, 22, f, b, .003, 1))
    o = aylanma([(1e-5, 0), (.6, .1), (.9, .4), (.8, .8), (.4, 1), (1e-5, 1.02)], b, 24, sub=1); o.data.transform(M.Translation((0, 0, s * .93)) @ M.Scale(s * .07, 4)); return bir('sovga', L + [o], **k)
def muz_qolipi(rang=(.03, .35, .5), **k):
    m = mat('qolip', rang, .25); w, l, h = .11, .25, .035; L = [quti(w, l, .003, (0, 0, .002), m, 0)] + [quti(.004, l, h, (x, 0, h / 2), m, .0015, 2) for x in (-w / 2, 0, w / 2)] + [quti(w, .004, h, (0, y, h / 2), m, .0015, 2) for y in np.linspace(-l / 2, l / 2, 7)]; return bir('muz_qolipi', L + [quti(.018, l + .036, .004, (s * (w / 2 + .008), 0, h), m, .0018) for s in (1, -1)] + [quti(w + .03, .018, .004, (0, s * (l / 2 + .009), h), m, .0018) for s in (1, -1)], **k)
def pichoq(**k):
    t = np.linspace(0, 1, 20); us = [(-.17 * q, .016 * (1 - q ** 3.5) - .0) for q in t]; ps = [(-.17 * q, -.012 + .028 * q ** 2.6 * .55) for q in t]; vs = []
    for (x, z), (_, z2) in zip(us, ps): z2 = min(z2, z); vs += [(x, .0011, z), (x, -.0011, z), (x, -.0009, z * .45 + z2 * .55), (x, 0, z2), (x, .0009, z * .45 + z2 * .55)]
    a = obj('t', vs, [(i * 5 + j, i * 5 + (j + 1) % 5, i * 5 + 5 + (j + 1) % 5, i * 5 + 5 + j) for i in range(19) for j in range(5)], mat('polat', (.62, .63, .65), .16, Metallic=1.)); b = quti(.115, .018, .026, (.056, 0, .002), yogoch(), .006, 4); mod(b, 'SUBSURF', subdivision_type='SIMPLE', levels=3, render_levels=3); qot(b); shakl(b, lambda P: P + np.c_[P[:, 0] * 0, P[:, 0] * 0, -.010 * sm((P[:, 0] - .03) / .08) + .003 * np.sin(P[:, 0] * 90)])
    L = [a, b] + [nay([(x, -.0098, .001), (x, .0098, .001)], .0025, mat('xrom', (.75, .76, .78), .12, Metallic=1.)) for x in (.02, .056, .088)]
    for o in L: o.data.transform(M.Translation((0, 0, .011)) @ M.Rotation(PI / 2, 4, 'X'))
    return bir('pichoq', L, **k)
def sham(yoniq=True, h=.16, **k):                 # erigan oqimlar: radiusga burchakka bog'liq uzunlikdagi qobiq
    m = mat('mum', (.86, .80, .66), .4, Subsurface_Weight=.6, Subsurface_Scale=.02); rng = np.random.default_rng(5); A = [(a, rng.uniform(.25, .8), rng.uniform(.09, .15)) for a in np.linspace(0, 2 * PI, 9, endpoint=False) + rng.uniform(-.2, .2, 9)]; n, K = 96, 40; vs = []
    for i in range(K + 1):
        z = h * i / K
        for j in range(n):
            a = 2 * PI * j / n; r = .0205 + .018 * math.exp(-z / .008); g = 0
            for a0, L_, w in A: d = abs((a - a0 + PI) % (2 * PI) - PI); past = h * (1 - L_); g = max(g, math.exp(-(d / w) ** 2) * float(sm((z - past) / .012)) * (1 + .5 * math.exp(-((z - past - .012) / .009) ** 2)))
            r += .0042 * max(g, float(sm((z - h * .9) / .012)) * .9); vs.append((r * math.cos(a), r * math.sin(a), z))
    k0 = len(vs)
    for r, z in ((.0215, h + .002), (.018, h), (.012, h - .005), (.002, h - .007)): vs += [(r * math.cos(2 * PI * j / n), r * math.sin(2 * PI * j / n), z) for j in range(n)]
    N = len(vs) // n; L = [obj('m', vs, [(i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j) for i in range(N - 1) for j in range(n)] + [[len(vs) - n + j for j in range(n)]], m), nay([(0, 0, h - .01), (.001, 0, h + .004), (.003, .001, h + .013)], .0012, mat('pilik', (.01, .008, .006), .9))]
    if yoniq:
        e = mat('alanga', (0, 0, 0), 1.); t = e.node_tree
        if not any(q.type == 'EMISSION' for q in t.nodes): c = t.nodes.new('ShaderNodeTexCoord'); s = t.nodes.new('ShaderNodeSeparateXYZ'); r = t.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = h; r.inputs[2].default_value = h + .045; q = t.nodes.new('ShaderNodeValToRGB'); q.color_ramp.elements[0].color = (.05, .12, 1, 1); q.color_ramp.elements[1].color = (1, .30, .04, 1); [setattr(q.color_ramp.elements.new(p), 'color', x) for p, x in ((.22, (1, .42, .1, 1)), (.5, (1, .68, .25, 1)))]; g = t.nodes.new('ShaderNodeEmission'); g.inputs[1].default_value = 14; Q = t.links.new; Q(c.outputs['Object'], s.inputs[0]); Q(s.outputs[2], r.inputs[0]); Q(r.outputs[0], q.inputs[0]); Q(q.outputs[0], g.inputs[0]); Q(g.outputs[0], t.nodes['Material Output'].inputs[0])
        L.append(aylanma([(1e-5, h + .005), (.004, h + .008), (.0068, h + .016), (.0055, h + .027), (.0025, h + .038), (1e-5, h + .047)], e, 24, sub=2))
    return bir('sham', L, **k)
def muzqaymoq(rang=(.85, .34, .46), **k):
    m, q = mat('vafli', (.66, .33, .10), .65), mat('krem%g' % rang[1], rang, .35, Subsurface_Weight=.4, Subsurface_Scale=.01); n = 40; vs, fs = [], []; H = 20
    for i in range(H + 1):                         # vafli: kataklar extrude individual
        t = i / H; r = .004 + .026 * min(1, t / .72) + .004 * sm((t - .72) / .04); vs += [(r * math.cos(2 * PI * j / n), r * math.sin(2 * PI * j / n), .11 * t) for j in range(n)]
    a = obj('v', vs, [(i * n + j, i * n + (j + 1) % n, i * n + n + (j + 1) % n, i * n + n + j) for i in range(H) for j in range(n)] + [list(range(n))[::-1]], m); b = bmesh.new(); b.from_mesh(a.data); f0 = [f for f in b.faces if len(f.verts) == 4 and not .70 < f.calc_center_median().z / .11 < .78]; bmesh.ops.inset_individual(b, faces=f0, thickness=.0008, depth=.0011); b.to_mesh(a.data); b.free(); a.data.polygons.foreach_set('use_smooth', [False] * len(a.data.polygons))
    def f(A, i): return 1 + .2 * math.cos(5 * (A - i * .055))              # 5 qirrali profil + burama (twist)
    pr = [(.031 * (1 - (i / 40) ** 1.7) + .0002, .106 + .068 * i / 40) for i in range(41)]; return bir('muzqaymoq', [a, aylanma(pr, q, 60, f=f, sub=1)], **k)
def lampochka(yoniq=0., **k):
    b, t, q = mat('lamp_tana', (.8, .8, .8), .35), mat('polat', (.62, .63, .65), .16, Metallic=1.), mat('lamp_kolba%g' % yoniq, (.95, .94, .9), .15, Emission_Color=(1, .78, .5, 1), Emission_Strength=yoniq, Subsurface_Weight=.3, Subsurface_Scale=.01); rez = [(.0125 + .0011 * math.cos(i * PI), .006 + i * .0019) for i in range(10)]; return bir('lampochka', [aylanma([(1e-5, 0), (.004, 0), (.005, .003), (.011, .006)] + rez + [(.013, .026)], t, 32, sub=1), aylanma([(.013, .025), (.0155, .028), (.017, .04), (.023, .052), (.0245, .054)], b, 48, sub=1), aylanma([(.0245, .054), (.0285, .066), (.030, .078), (.0275, .092), (.019, .103), (.008, .108), (1e-5, .109)], q, 48, sub=2)], **k)
def telefon(ekran=((.05, .1, .6), (.9, .2, .35)), **k):
    m = mat('tel_korpus', (.03, .035, .045), .25, Metallic=.9); a = quti(.072, .148, .0082, (0, 0, .0041), m, 0); b = bmesh.new(); b.from_mesh(a.data); bmesh.ops.bevel(b, geom=[e for e in b.edges if abs(e.verts[0].co.z - e.verts[1].co.z) > .005], offset=.011, segments=8, affect='EDGES', profile=.5); b.to_mesh(a.data); b.free(); bevel(a, .0012, 3); e = mat('ekran', (0, 0, 0), .05); t = e.node_tree; B = t.nodes['Principled BSDF']; B.inputs['Emission Strength'].default_value = 1.2
    if not B.inputs['Emission Color'].is_linked: c = t.nodes.new('ShaderNodeTexCoord'); w = t.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = 5; w.inputs['Distortion'].default_value = 7; r = t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*ekran[0], 1); r.color_ramp.elements[1].color = (*ekran[1], 1); t.links.new(c.outputs['Object'], w.inputs[0]); t.links.new(w.outputs[0], r.inputs[0]); t.links.new(r.outputs[0], B.inputs['Emission Color'])
    s = quti(.066, .142, .0006, (0, 0, .0083), e, 0); b = bmesh.new(); b.from_mesh(s.data); bmesh.ops.bevel(b, geom=[x for x in b.edges if abs(x.verts[0].co.z - x.verts[1].co.z) > .0004], offset=.0085, segments=8, affect='EDGES', profile=.5); b.to_mesh(s.data); b.free(); return bir('telefon', [a, s, quti(.0014, .02, .003, (.0363, .02, .0041), m, .0006), quti(.014, .003, .0004, (0, .063, .0087), mat('qora_plastik', (.01, .01, .012), .3), 0)], **k)
HAMMA = [stul, stol, xontaxta, savat, koptok, qadah, piyola, shaxmat, kutish_orindigi, kreslo, qoshiq, uycha, donat, kubik, sovga, muz_qolipi, pichoq, sham, muzqaymoq, lampochka, telefon]
