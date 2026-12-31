"""Haqiqiy odam: tabiiy nisbat, suratdan olingan teri, tayyor bichimli kiyim (hammasi CC0). bola.py va tanaq.py ustiga."""
import sys, os, json, gzip, struct; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tanaq import *
A = os.environ.get('INSON', os.path.dirname(os.path.abspath(__file__)) + '/inson_asos/'); MAN = json.load(open(A + 'manifest.json')); PRX = {(p['kind'], p['id']): p for p in MAN['proxies']}; PRX['clothes', 'male_koylak01'] = dict(PRX['clothes', 'male_casualsuit03'], id='male_koylak01', texture='textures/clothes-male_koylak01.webp', normalTexture=None)   # sidirg'a ko'k ko'ylak, tekis bichim
def glb(f):
    b = gzip.open(A + f).read(); n = struct.unpack('<I', b[12:16])[0]; j = json.loads(b[20:20 + n]); d = b[28 + n:]; ty = {5121: 'u1', 5122: 'i2', 5123: 'u2', 5125: 'u4', 5126: 'f4'}; nc = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4); pr = j['meshes'][0]['primitives'][0]
    def ac(i):
        a = j['accessors'][i]; v = j['bufferViews'][a['bufferView']]; t = np.dtype(ty[a['componentType']]); k = nc[a['type']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); st = v.get('byteStride', t.itemsize * k)
        r = np.lib.stride_tricks.as_strided(np.frombuffer(d, 'u1')[o:], (a['count'], st)) if 0 else np.stack([np.frombuffer(d, 'u1', t.itemsize * k, o + st * i) for i in range(a['count'])]); r = np.ascontiguousarray(r).view(t).reshape(-1, k); return r / np.iinfo(t).max if a.get('normalized') else r
    return {k: ac(i) for k, i in pr['attributes'].items()}, ac(pr['indices']).reshape(-1, 3).astype(int)
def rasm(t, yo, rangsiz=False):
    n = t.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(A + yo, check_existing=True); n.interpolation = 'Cubic'
    if rangsiz: n.image.colorspace_settings.name = 'Non-Color'
    return n
def asl_(o):                                       # tinch holatdagi joy: g'ovak va to'qima harakatda sirpanmaydi
    X = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', X); a = o.data.attributes.get('asl') or o.data.attributes.new('asl', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', X)
def asl_c(t): a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'asl'; return a.outputs['Vector']
def yangi(nom):
    m = bpy.data.materials.new(nom); m.use_nodes = True; return m, m.node_tree, m.node_tree.nodes['Principled BSDF']
def qism(m, O, tur, nom, mt, r=None, kalit=False, silliq=1, surish=0.):
    """tayyor qism (kiyim, tish, qosh...) shu odamning tanasiga moslanadi: uchta tayanch nuqta + o'lchamga mos siljish"""
    p = PRX[tur, nom]; a, F = glb(p['file']); R = a['_REFS'].astype(int); w = a['_REFW']; of = a['_OFFS'] * 10; B = m['B']; MH = np.stack([B[:, 0], B[:, 2], -B[:, 1]], 1); s = np.array([abs(MH[x, k] - MH[y, k]) / (d * 10) for k, (x, y, d) in enumerate(p['scale'])])
    Q = (MH[R] * w[..., None]).sum(1) + of * s; Q = np.stack([Q[:, 0], -Q[:, 2], Q[:, 1]], 1); _, i0, inv = np.unique(np.c_[R, np.round(np.c_[w, of], 5)], axis=0, return_index=True, return_inverse=True); inv = inv.ravel(); f = inv[F]; ok = (f[:, 0] != f[:, 1]) & (f[:, 1] != f[:, 2]) & (f[:, 0] != f[:, 2]); f, F = f[ok], F[ok]; o = O[nom] = yuz.obj(nom, Q[i0], f.tolist(), mt)
    if nom == 'male_casualsuit01': u = a['TEXCOORD_0'][F].mean(1); t_ = ~(((u[:, 0] < .32) & (u[:, 1] > .07) & (u[:, 1] < .31)) | ((u[:, 0] > .72) & (u[:, 0] < .89) & (u[:, 1] > .115) & (u[:, 1] < .2))); f, F = f[t_], F[t_]; bpy.data.objects.remove(o); o = O[nom] = yuz.obj(nom, Q[i0], f.tolist(), mt)   # ichidagi ortiqcha poyabzal
    uv = a['TEXCOORD_0'][F].reshape(-1, 2).copy(); uv[:, 1] = 1 - uv[:, 1]; o.data.uv_layers.new(name='UVMap').data.foreach_set('uv', uv.astype(np.float32).ravel()); W = (m['W'][R[i0]] * w[i0][..., None]).sum(1) if 'W' in m else None
    if kalit: K = {k: (d[R[i0]] * w[i0][..., None]).sum(1) for k, d in m['K'].items()}; yuz.kalit(o, {k: d for k, d in K.items() if np.abs(d).max() > 1e-4}, Q[i0])
    b = bmesh.new() if not kalit else None
    if b: b.from_mesh(o.data); bmesh.ops.join_triangles(b, faces=b.faces[:], angle_face_threshold=.7, angle_shape_threshold=.7); b.to_mesh(o.data); b.free()
    if silliq: o.modifiers.new('s', 'SUBSURF').render_levels = silliq
    if r is not None:
        W = np.clip(W, 0, 1); W /= W.sum(1, keepdims=True) + 1e-9
        for k, n in enumerate(m['WN']):
            z = np.where(W[:, k] > .003)[0]
            if len(z): g = o.vertex_groups.new(name=n); [g.add([int(x)], float(W[x, k]), 'REPLACE') for x in z]
        q = o.modifiers.new('suyak', 'ARMATURE'); q.object = r; o.modifiers.move(len(o.modifiers) - 1, 0); o.parent = r
    return o, p
def til_past(O, h=.045):                             # til pastki tish orqasida yotadi: gapirganda tepaga chiqib qolmasin
    for o in O.values():
        if getattr(o, 'type', '') == 'MESH' and 'tongue' in o.name:
            for b in (o.data.shape_keys.key_blocks if o.data.shape_keys else [o.data.vertices]):
                L_ = b.data if hasattr(b, 'data') else b
                for v in L_: v.co.z -= h
def tish_til(O, ust=.046, ost=.026):
    """tish va til joyi: ustki tishlar lab ostidan 3-4 mm ko'rinadi, til pastki tish ortida qoladi va jag' bilan aynan birga tushadi (ilgari oldinga chiqib tishni yopardi)"""
    t = O['teeth_base']; q = O['tongue01']; g = lambda d: np.array([v.co for v in d]); K = t.data.shape_keys.key_blocks; P = g(K[0].data); A = lambda X: np.c_[X[:, 1:], np.ones(len(X))]; D = {k.name: g(k.data) - P for k in K[1:]}
    Do = D['ogiz_och']; mv = (np.abs(Do).max(1) > .05); F = np.linalg.lstsq(A(P[mv]), Do[mv], rcond=None)[0]; e = (A(P) @ F)[:, 2]; u = np.clip(1 - Do[:, 2] / np.minimum(e, -.02), 0, 1); sur = np.zeros_like(P); sur[:, 2] = -ust * u - ost * (1 - u)
    for k in K: k.data.foreach_set('co', (g(k.data) + sur).astype('f4').ravel())
    QK = q.data.shape_keys.key_blocks; T = g(QK[0].data); Y = T.copy(); y0, y1 = T[:, 1].min(), -.85; tish = P[mv & (P[:, 1] < -1.18)][:, 1].max(); a = np.clip((y1 - T[:, 1]) / (y1 - y0), 0, 1); Y[:, 1] = T[:, 1] + a * (-1.150 - y0); Y[:, 0] *= 1 - .18 * a; z0 = T[:, 2].min(); Y[:, 2] = z0 + (T[:, 2] - z0) * (.62 - .14 * a) - .01
    for k in QK:
        d = A(Y) @ np.linalg.lstsq(A(P[mv]), D[k.name][mv], rcond=None)[0] if k.name in D else (g(k.data) - T if k.name != 'Basis' else 0 * T); d[:, 0] = 0; k.data.foreach_set('co', (Y + d).astype('f4').ravel())
def koks_tekis(m, o, kuch=1., past=None, qat=.03):
    """erkak kiyimi: gavda qismi past darajali silliq shakl bilan qayta quriladi (ko'krak do'ngi, osti va yonidagi yoy chiziq qolmaydi). Tugma va hoshiya qalinligi saqlanadi"""
    J = m['J']; me = o.data; n = len(me.vertices); X = np.empty(n * 3); me.vertices.foreach_get('co', X); X = X.reshape(-1, 3); sh = J['l-shoulder']; z1 = sh[2] + .15; z0 = J['pelvis'][2] + .1; gi = {g.index for g in o.vertex_groups if any(k in g.name for k in ('arm', 'hand', 'index', 'middle', 'ring', 'pinky', 'thumb'))}; q = np.array([sum(g.weight for g in v.groups if g.group in gi) for v in me.vertices]); kl = np.array([sum(g.weight for g in v.groups if g.group in gi) for v in me.vertices]) < .30; B = m['B'][:13380]; cy = B[(np.abs(B[:, 2] - (z0 + z1) / 2) < 1.) & (np.abs(B[:, 0]) < .5)][:, 1]; cy = (cy.min() + cy.max()) / 2
    th = np.arctan2(X[:, 0], -(X[:, 1] - cy)); R = np.hypot(X[:, 0], X[:, 1] - cy); zz = (X[:, 2] - (z0 + z1) / 2) / ((z1 - z0) / 2); G = kl & (np.abs(zz) < 1.08) & (np.abs(X[:, 0]) < sh[0] * 1.02)
    def asos_(t, z): F = [np.ones_like(t)] + [np.cos(k * t) for k in range(1, 7)]; return np.stack([f * z ** p for f in F for p in range(3)], 1)      # chap-o'ng bir xil, balandlik bo'yicha parabola
    w0 = np.ones(G.sum()); Ag, bg = asos_(th[G], zz[G]), R[G]
    for _ in range(4): c = np.linalg.lstsq(Ag * w0[:, None], bg * w0, rcond=None)[0]; r = bg - Ag @ c; w0 = 1 / (1 + (r / .08) ** 2)
    Rf = asos_(th, zz) @ c; Rf = Rf * (1 - .075 * sm((.55 - zz) / 1.1) * sm((np.cos(th) + .1) / .9)); idx = np.where(G)[0]; t = cKDTree(X[idx]); nb = t.query_ball_point(X[idx], .30); loc = np.array([R[idx[k]].mean() for k in nb]); hf = np.zeros(n); hf[idx] = np.clip(R[idx] - loc, -qat, qat); w = np.zeros(n); w[idx] = (sm((z1 - X[idx, 2]) / .75) * sm((X[idx, 2] - z0) / .5) * sm((.30 - q[idx]) / .18) * sm((2.3 - np.abs(th[idx])) / .5)) * kuch
    for _ in range(3): E = np.array([e.vertices[:] for e in me.edges]); d = np.bincount(E.ravel(), minlength=n).clip(1); S = np.zeros(n); np.add.at(S, E[:, 0], w[E[:, 1]]); np.add.at(S, E[:, 1], w[E[:, 0]]); w = np.minimum(w, .5 * w + .5 * S / d)
    Rn = R * (1 - w) + (Rf + hf) * w; Y = X.copy(); Y[:, 0] = Rn * np.sin(th); Y[:, 1] = cy - Rn * np.cos(th); me.vertices.foreach_set('co', Y.astype(np.float32).ravel()); me.update(); ql = sm((q - .55) / .45) * sm((sh[2] - 1.0 - X[:, 2]) / 1.2); bu = np.maximum(sm((.05 - zz) / .7) * .9 * (1 - ql), .5 * ql) * sm((X[:, 2] - z0 + .4) / .3)
    for _ in range(12): S = np.zeros(n); np.add.at(S, E[:, 0], bu[E[:, 1]]); np.add.at(S, E[:, 1], bu[E[:, 0]]); bu = .4 * bu + .6 * S / d
    at = me.attributes.new('burma', 'FLOAT', 'POINT'); at.data.foreach_set('value', bu.astype(np.float32)); return Y
def burmali(m, o, nom, kuch=1., qalin=.035):
    """mato.py hisoblagan haqiqiy burma + chetlarga qalinlik"""
    p = os.path.dirname(os.path.abspath(__file__)) + '/inson_asos/' + 'joy/burma_' + nom + '.npy'
    if os.path.exists(p) and not os.environ.get('BURMASIZ'):
        import mato; D = np.load(p).astype(float); mato.tayyor(o)
        X = mato.co(o.data); D, d0 = mato.joyla(X, D); print('BURMA', nom, len(X), 'joy farqi o\'rtacha %.4f eng katta %.3f' % (d0.mean(), d0.max())); o.data.vertices.foreach_set('co', (X + D * kuch).astype(np.float32).ravel()); o.data.update(); [setattr(q, 'use_smooth', True) for q in o.data.polygons]
        so = o.modifiers.new('qalin', 'SOLIDIFY'); so.thickness = qalin; so.offset = -1; so.use_even_offset = False; q = o.modifiers.new('s2', 'SUBSURF'); q.render_levels = 1; q.levels = 0
MIKRO = os.path.exists(A + 'textures/teri_mikro.jpg')
def teri(nom, tus=(1, 1, 1), det=1., m_=None):
    """suratdan teri: kuchaytirilgan rang tafsiloti, uch xil o'lchamdagi g'ovak, joyiga qarab yog'li yaltirash ('yog' atributi). 1 birlik = 10 sm"""
    m, t, B = yangi('teri'); L = t.links.new; N = t.nodes.new; I = B.inputs; g = rasm(t, f'skins2/{nom}_2k.jpg' if det > .7 else f'skins/{nom}_2k.webp'); mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = 1.; mx.inputs[7].default_value = (*tus, 1); L(g.outputs[0], mx.inputs[6]); c = asl_c(t)
    def ov(sc, sm_=.3): v = N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = sc; v.feature = 'SMOOTH_F1'; v.inputs['Smoothness'].default_value = sm_; L(c, v.inputs['Vector']); return v.outputs[0]
    def sh(sc, d=4): v = N('ShaderNodeTexNoise'); v.inputs['Scale'].default_value = sc; v.inputs['Detail'].default_value = d; L(c, v.inputs['Vector']); return v.outputs[0]
    def mr(x, a, b, p, q): r = N('ShaderNodeMapRange'); [setattr(r.inputs[i + 1], 'default_value', v) for i, v in enumerate((a, b, p, q))]; L(x, r.inputs[0]); return r.outputs[0]
    v1, v2 = ov(85), ov(190); n1, n2, n3 = sh(420, 2), sh(30, 5), sh(6, 6); h = N('ShaderNodeHueSaturation'); L(mx.outputs[2], h.inputs['Color']); po = mr(v1, .0, .35, 1 - .14 * det, 1.03); k = N('ShaderNodeMath'); k.operation = 'MULTIPLY'; L(po, k.inputs[0]); L(mr(n2, .3, .7, .95, 1.05), k.inputs[1]); h.inputs['Saturation'].default_value = .86; L(k.outputs[0], h.inputs['Value']); L(h.outputs[0], I['Base Color'])
    I['Subsurface Weight'].default_value = 1.; I['Subsurface Radius'].default_value = (1., .32, .17); I['Subsurface Scale'].default_value = .011; I['Specular IOR Level'].default_value = .5; I['Coat Weight'].default_value = .0; I['Diffuse Roughness'].default_value = .3
    bw = N('ShaderNodeRGBToBW'); L(g.outputs[0], bw.inputs[0]); aj = [(__import__('mimik_v').ajin_mat(m_, t, B, c, L), 1., .022)] if m_ else []; sifat._bump(t, B, aj + [(n3, .25, .02), (bw.outputs[0], .7 * det, .012), (n2, .5 * det, .004), (v1, (.10 if MIKRO else .85) * det, .0034), (v2, (.08 if MIKRO else .7) * det, .0016), (n1, .5 * det, .0010)], c)
    if MIKRO:                                          # naqsh.py: burma to'ri va g'ovak (formuladan)
        z = rasm(t, 'textures/teri_mikro.jpg', True); z.projection = 'BOX'; z.projection_blend = .35; mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / .24,) * 3; L(c, mp.inputs[0]); L(mp.outputs[0], z.inputs[0]); es = I['Normal'].links[0].from_socket; b = N('ShaderNodeBump'); b.inputs['Strength'].default_value = .75 * min(1., det * 1.2); b.inputs['Distance'].default_value = .011; L(z.outputs[0], b.inputs['Height']); L(es, b.inputs['Normal']); L(b.outputs[0], I['Normal'])
    at = N('ShaderNodeAttribute'); at.attribute_name = 'yog'; r = N('ShaderNodeMath'); r.operation = 'ADD'; L(mr(at.outputs['Fac'], 0, 1, .56, .33), r.inputs[0]); L(mr(v2, 0, .5, .08, -.05), r.inputs[1]); L(r.outputs[0], I['Roughness']); return m
def yog(o, m, use):                                # peshona, burun, iyak va lab yog'liroq
    P = m['B'][use]; X = np.c_[np.abs(P[:, 0]), P[:, 1:]]; e, r = m['koz'][1]; bn, lb = m['burun'], m['lab']; w = .75 * g_(X, (.1, bn[1] + .15, e[2] + .55), (.45, .5, .28)) + .9 * g_(X, (0, bn[1], bn[2] + .05), (.17, .3, .25)) + .45 * g_(X, (0, lb[1], lb[2] - .32), (.2, .3, .14)) + .35 * g_(X, (e[0] + .1, e[1], bn[2] + .15), (.25, .4, .18)); w = np.maximum(w, .85 * m['labw'][use]); a = o.data.attributes.new('yog', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.clip(w, 0, 1).astype(np.float32))
def koz(m, O, rang='brown', r=None):
    k, t, B = yangi('koz'); g = rasm(t, f'eyes/{rang}.webp'); L = t.links.new; L(g.outputs[0], B.inputs['Base Color']); B.inputs['Roughness'].default_value = .25; B.inputs['Subsurface Weight'].default_value = .15; B.inputs['Subsurface Scale'].default_value = .01; gl = t.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .02; tr = t.nodes.new('ShaderNodeBsdfTransparent'); fr = t.nodes.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.376; bf = t.nodes.new('ShaderNodeNewGeometry'); mf = t.nodes.new('ShaderNodeMath'); mf.operation = 'SUBTRACT'; mf.use_clamp = True; L(fr.outputs[0], mf.inputs[0]); L(bf.outputs['Backfacing'], mf.inputs[1]); B.inputs['Specular IOR Level'].default_value = 0; hx = t.nodes.new('ShaderNodeHueSaturation'); hx.inputs['Value'].default_value = .80; hx.inputs['Saturation'].default_value = .95 if rang[:5] == 'brown' else .45; L(g.outputs[0], hx.inputs['Color']); L(hx.outputs[0], B.inputs['Base Color'])
    a = t.nodes.new('ShaderNodeMixShader'); L(mf.outputs[0], a.inputs[0]); L(tr.outputs[0], a.inputs[1]); L(gl.outputs[0], a.inputs[2]); a2 = t.nodes.new('ShaderNodeMixShader'); L(mf.outputs[0], a2.inputs[0]); L(B.outputs[0], a2.inputs[1]); L(gl.outputs[0], a2.inputs[2]); q = t.nodes.new('ShaderNodeMixShader'); L(g.outputs[1], q.inputs[0]); L(a.outputs[0], q.inputs[1]); L(a2.outputs[0], q.inputs[2]); L(q.outputs[0], t.nodes['Material Output'].inputs[0]); o = qism(m, O, 'eyes', 'high-poly', k, r)[0]; P = np.array([v.co[:] for v in o.data.vertices]); K = {}
    for n, ax, an in (('qara_x', 2, .42), ('qara_z', 0, -.30)):
        D = np.zeros_like(P)
        for sd in (1, -1): i = P[:, 0] * sd > 0; q = P[i]; c0 = (q.max(0) + q.min(0)) / 2; R = np.array(M.Rotation(an, 3, 'Z' if ax == 2 else 'X')); D[i] = (q - c0) @ R.T + c0 - q
        K[n] = D
    yuz.kalit(o, K, P)
    for q in o.data.shape_keys.key_blocks[1:]: q.slider_min = -1.; q.value = 0
    return o
def bukilma(m, o):                                 # haqiqiy videodagidek burma joylari: tirsak ichi, qo'ltiq, yelka boshi, bel, tizza, to'piq. b_al = suyak bo'ylab, b_ay = aylana, b_ku = kuch
    J = m['J']; X = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', X); X = X.reshape(-1, 3); n = len(X); al = np.zeros(n); ay = np.zeros(n); ku = np.zeros(n); eng = np.full(n, 1e9)
    for s in 'lr':
        for a, b, mk in (('shoulder', 'elbow', ((0., .8, .20), (1., 1.1, 1.))), ('elbow', 'hand', ((0., 1.1, 1.), (1., .55, .7))), ('upper-leg', 'knee', ((0., .9, .7), (1., 1., .8))), ('knee', 'ankle', ((0., 1., .8), (1., 1.1, 1.)))):
            if f'{s}-{a}' not in J or f'{s}-{b}' not in J: continue
            A_, B_ = np.array(J[f'{s}-{a}'], float), np.array(J[f'{s}-{b}'], float); d = B_ - A_; L_ = np.linalg.norm(d); d /= L_; q = X - A_; t = q @ d; tc = np.clip(t, 0, L_); r_ = np.linalg.norm(q - tc[:, None] * d, axis=1); w = r_ < eng; eng[w] = r_[w]; u = np.cross(d, [0, 1., 0]); u /= np.linalg.norm(u) + 1e-9; v = np.cross(d, u); al[w] = t[w]; ay[w] = np.arctan2(q[w] @ u, q[w] @ v); k = np.zeros(n)
            for tt, en, kc in mk: k = np.maximum(k, kc * np.exp(-((t - tt * L_) / en) ** 2))
            ku[w] = k[w] * (np.clip((1.45 - r_[w]) / .55, 0, 1) if a in ('shoulder', 'elbow') else np.clip((1.3 - r_[w]) / .4, 0, 1)) * np.clip((np.abs(X[w, 0]) - .35) / .7, 0, 1)
    for nm, v in (('b_al', al), ('b_ay', ay), ('b_ku', ku)): a = o.data.attributes.new(nm, 'FLOAT', 'POINT'); a.data.foreach_set('value', v.astype(np.float32))
def toqima(m, k=1.):                              # mato to'qimasi: ip notekisligi (zig'ir), mayda g'ijim; asl koordinatada, kiyim bilan birga yuradi
    t = m.node_tree; N, L = t.nodes.new, t.links.new; B = t.nodes['Principled BSDF']; c = asl_c(t)
    def ip(sx, sy, sz, det=2, sc=1.): p = N('ShaderNodeMapping'); p.inputs['Scale'].default_value = (sx, sy, sz); L(c, p.inputs[0]); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; L(p.outputs[0], n.inputs[0]); return n.outputs[0]
    def ar(op, a, b): q = N('ShaderNodeMath'); q.operation = op; [(L(w, q.inputs[i]) if hasattr(w, 'links') else setattr(q.inputs[i], 'default_value', w)) for i, w in enumerate((a, b))]; return q.outputs[0]
    bo, en, gj, dg = ip(95, 95, 5), ip(6, 6, 95), ip(1, 1, .7, 4, 2.6), ip(1, 1, 1, 3, .9); y = ar('ADD', ar('MULTIPLY', bo, .5), ar('MULTIPLY', en, .5)); v = ar('ADD', ar('MULTIPLY', ar('SUBTRACT', y, .5), 1.5 * k), ar('ADD', ar('MULTIPLY', ar('SUBTRACT', dg, .5), .35), 1.))
    at = lambda n_: (lambda q: (setattr(q, 'attribute_name', n_), q.outputs['Fac'])[1])(N('ShaderNodeAttribute')); cb = N('ShaderNodeCombineXYZ'); L(ar('MULTIPLY', at('b_al'), 2.6), cb.inputs[0]); L(ar('MULTIPLY', ar('COSINE', at('b_ay'), 0), .55), cb.inputs[1]); L(ar('MULTIPLY', ar('SINE', at('b_ay'), 0), .55), cb.inputs[2]); bn = N('ShaderNodeTexNoise'); bn.inputs['Scale'].default_value = 1.; bn.inputs['Detail'].default_value = 1.5; bn.inputs['Distortion'].default_value = .15; L(cb.outputs[0], bn.inputs[0]); br = ar('SUBTRACT', 1., ar('MULTIPLY', ar('ABSOLUTE', ar('SUBTRACT', bn.outputs[0], .5), 0), 5.)); br = ar('MULTIPLY', ar('MAXIMUM', br, 0.), at('b_ku'))      # qirrali burma
    s = B.inputs['Base Color'].links[0].from_socket; h = N('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = .88; L(s, h.inputs['Color']); L(v, h.inputs['Value']); L(h.outputs[0], B.inputs['Base Color']); old = B.inputs['Normal'].links; pr = old[0].from_socket if old else None
    for hh, st, d in ((br, .75, .16), (gj, .55, .05), (y, .7, .006)): b = N('ShaderNodeBump'); b.inputs['Strength'].default_value = st; b.inputs['Distance'].default_value = d; L(hh, b.inputs['Height']); pr and L(pr, b.inputs['Normal']); pr = b.outputs[0]
    L(pr, B.inputs['Normal']); B.inputs['Sheen Weight'].default_value = .25; B.inputs['Sheen Roughness'].default_value = .5; B.inputs['Roughness'].default_value = .88
def rasmli(tur, nom, tus=None, dag=.8, shaffof=False, nm=1., yalt=.3, tukli=0.):
    p = PRX[tur, nom]; m, t, B = yangi(nom); L = t.links.new; g = rasm(t, p['texture']); s = g.outputs[0]
    if tus: x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*tus, 1); L(s, x.inputs[6]); s = x.outputs[2]
    L(s, B.inputs['Base Color']); B.inputs['Roughness'].default_value = dag; B.inputs['Specular IOR Level'].default_value = yalt; B.inputs['Sheen Weight'].default_value = tukli; shaffof and L(g.outputs[1], B.inputs['Alpha'])
    nq = None
    if p.get('normalTexture') and nm: n = t.nodes.new('ShaderNodeNormalMap'); n.inputs[0].default_value = nm; L(rasm(t, p['normalTexture'], True).outputs[0], n.inputs[1]); nq = n.outputs[0]; L(nq, B.inputs['Normal'])
    if tur == 'clothes' and nom[:5] != 'shoes':          # ip to'qimasi, tolasi va mayda g'ijim
        c = asl_c(t); W = []
        for yo, sc in (('DIAGONAL', 48.), ('Z', 70.)): w = t.nodes.new('ShaderNodeTexWave'); w.bands_direction = yo; w.inputs['Scale'].default_value = sc; w.inputs['Distortion'].default_value = .6; w.inputs['Detail'].default_value = 1; L(c, w.inputs['Vector']); W.append(w.outputs[1])
        a_ = t.nodes.new('ShaderNodeMath'); a_.operation = 'MULTIPLY'; L(W[0], a_.inputs[0]); L(W[1], a_.inputs[1]); n1 = t.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 95; n1.inputs['Detail'].default_value = 4; n2 = t.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 1.9; n2.inputs['Detail'].default_value = 6; n2.inputs['Distortion'].default_value = 1.2; [L(c, x.inputs['Vector']) for x in (n1, n2)]
        mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1.25, 1.25, .30); L(c, mp.inputs[0]); n3 = t.nodes.new('ShaderNodeTexNoise'); n3.inputs['Scale'].default_value = 1.15; n3.inputs['Detail'].default_value = 2.5; n3.inputs['Roughness'].default_value = .45; n3.inputs['Distortion'].default_value = .5; L(mp.outputs[0], n3.inputs['Vector']); at = t.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'burma'; bm = t.nodes.new('ShaderNodeMath'); bm.operation = 'MULTIPLY'; L(n3.outputs[0], bm.inputs[0]); L(at.outputs['Fac'], bm.inputs[1])
        sifat._bump(t, B, [(bm.outputs[0], .85, .42), (n2.outputs[0], .20, .05), (a_.outputs[0], .55, .004), (n1.outputs[0], .35, .004)], c)
        if nq is not None: b0 = [x for x in t.nodes if x.type == 'BUMP' and not x.inputs['Normal'].links][0]; L(nq, b0.inputs['Normal'])
        r = t.nodes.new('ShaderNodeMapRange'); [setattr(r.inputs[i + 1], 'default_value', v) for i, v in enumerate((0, 1, .80, 1.12))]; L(a_.outputs[0], r.inputs[0]); r2 = t.nodes.new('ShaderNodeMapRange'); [setattr(r2.inputs[i + 1], 'default_value', v) for i, v in enumerate((.3, .7, .88, 1.10))]; L(n1.outputs[0], r2.inputs[0]); q = t.nodes.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; L(r.outputs[0], q.inputs[0]); L(r2.outputs[0], q.inputs[1]); h = t.nodes.new('ShaderNodeHueSaturation'); L(s, h.inputs['Color']); L(q.outputs[0], h.inputs['Value']); L(h.outputs[0], B.inputs['Base Color'])
    return m
def inson(X):
    """X: m=model parametrlari, teri, koz, soch, mel, kiy=[kiyim nomlari], soqol..."""
    rg = np.random.default_rng(X.get('sid', 7)); mk = dict(X['m']); q_ = X.get('asim', 1.); mk['nishon'] = list(mk.get('nishon', ())) + [(f"asym/asym-{n}-{rg.integers(1, k + 1)}-{rg.choice(['l', 'r'])}", q_ * rg.uniform(.25, .5)) for n, k in (('brown', 2), ('cheek', 2), ('eye', 8), ('jaw', 3), ('mouth', 2), ('nose', 4), ('temple', 2), ('ear', 4))]
    m = bogim(belgi(model(tabiiy=True, **mk))); __import__('mimik_v').shakllar(m); O = {}; r = O['suyak'] = suyak(m); yop = set()
    for n in X.get('kiy', ()):
        qism(m, O, 'clothes', n, rasmli('clothes', n, X.get('tus', {}).get(n), tukli=.15), r); X['m'].get('erkak', 1.) > .5 and n[:5] != 'shoes' and koks_tekis(m, O[n]); asl_(O[n]); n[:5] != 'shoes' and (bukilma(m, O[n]), toqima(O[n].data.materials[0])); burmali(m, O[n], n); d = PRX['clothes', n].get('deleteVerts') or []; [yop.update(range(a, b + 1)) for a, b in d]
    for n in X.get('kiy', ()) if X.get('oyoq_yop') else ():
        if n[:5] == 'shoes': b = bmesh.new(); b.from_mesh(O[n].data); zt = m['J']['l-ankle'][2] + .35; bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.z > zt], context='VERTS'); b.to_mesh(O[n].data); b.free()     # shim ichidagi paypoq
    if X.get('oyoq_yop'): J = m['J']; zz = J['l-knee'][2] + (J['l-upper-leg'][2] - J['l-knee'][2]) * .8; yop.update(np.where((m['B'][:13380, 2] < zz) & (np.abs(m['B'][:13380, 0]) < J['l-ankle'][0] + 1.2))[0].tolist())
    T = teri(X['teri'], X.get('tteri', (1, 1, 1)), X.get('det', .45 if X['m'].get('yosh', {}).get('child', 0) > .5 else 1.), m); G = m['G']; F0, FU0 = m['F'], m['FU']; keep = [i for i, g in enumerate(G) if g != 'body' or not all(v in yop for v in F0[i])]; mm = dict(m, F=[F0[i] for i in keep], FU=[FU0[i] for i in keep], G=[G[i] for i in keep]); o, use = bolak('tana', mm, ['body'], T); O['bosh'] = o; asl_(o); yog(o, m, use); o.modifiers.new('s', 'SUBSURF').render_levels = 2
    W = m['W'][use]; W = W / (W.sum(1, keepdims=True) + 1e-9)
    for k, n in enumerate(m['WN']):
        z = np.where(W[:, k] > .003)[0]
        if len(z): g = o.vertex_groups.new(name=n); [g.add([int(x)], float(W[x, k]), 'REPLACE') for x in z]
    q = o.modifiers.new('suyak', 'ARMATURE'); q.object = r; o.modifiers.move(len(o.modifiers) - 1, 0); o.parent = r
    koz(m, O, X.get('koz', 'brown'), r)
    if X.get('k3', 1): import koz3; koz3.ulash(O, X.get('koz', 'brown'), r)
    qism(m, O, 'teeth', 'teeth_base', rasmli('teeth', 'teeth_base', tus=(1.86, 1.86, 1.70), dag=.18, yalt=.5), r, True, 2); qism(m, O, 'tongue', 'tongue01', rasmli('tongue', 'tongue01', dag=.3, yalt=.5), r, True, 1); til_past(O, 0.) if X.get('tt', 1) else til_past(O); X.get('tt', 1) and tish_til(O)
    for tur, n, c in (('eyebrows', 'eyebrow%03d' % X.get('qosh', 1), X.get('qr', (.03, .018, .011) if X['mel'] > .3 else (.25, .22, .19))), ('eyelashes', 'eyelashes%02d' % X.get('kiprik', 1), (.012, .008, .006))):
        k, t, Bq = yangi(n); g = rasm(t, PRX[tur, n]['texture']); Bq.inputs['Base Color'].default_value = (*c, 1); Bq.inputs['Roughness'].default_value = .55; Bq.inputs['Specular IOR Level'].default_value = .2; e = t.nodes.new('ShaderNodeMath'); e.operation = 'MULTIPLY'; e.use_clamp = True; e.inputs[1].default_value = X.get('qz', 1.) if tur == 'eyebrows' else 1.; t.links.new(g.outputs[1], e.inputs[0]); t.links.new(e.outputs[0], Bq.inputs['Alpha']); q = qism(m, O, tur, n, k, r, True, 1)[0]; q.visible_shadow = tur != 'eyebrows'
        if tur == 'eyelashes' and X.get('kt', 1): import kiprik3; O['kiprik_tola'] = kiprik3.tolali(q, **(dict(uz=.066, uz_ost=.038, ust=85, ost=42) if X['m'].get('erkak', 1.) > .5 else {}), drv=False)
    if 'soqol' in X: soqol(m, O, sifat.soch_mat(X.get('smel', X['mel']), .25, 'soqol_m'), **X['soqol']); [bogla(O[k], m, r) for k in O if 'soqol' in k]
    if X.get('tola'):
        import tola; hm = sifat.soch_mat(X['mel'], X.get('qiz', .35)); q = next(n for n in hm.node_tree.nodes if n.type == 'BSDF_HAIR_PRINCIPLED'); 'oq' in X and (setattr(q, 'parametrization', 'COLOR'), setattr(q.inputs['Color'], 'default_value', (*X['oq'], 1))); getattr(tola, X['tola'])(m, O, hm, **X.get('to', {})) if X['tola'] in ('farqli', 'erkakcha') else tola.tolali(m, O, X['tola'], hm, **X.get('to', {}))
    if X.get('hsoch') and not X.get('tola'):
        n = X['hsoch']; hr = X.get('hr', (.10, .065, .045)); k = rasmli('hair', n, hr, .58, True, 1., .22); q = qism(m, O, 'hair', n, k, r, False, 1)[0]
        z = k.node_tree; b = z.nodes['Principled BSDF']; b.inputs['Anisotropic'].default_value = .6; b.inputs['Subsurface Weight'].default_value = 0; ad = z.nodes.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; ad.use_clamp = True; ad.inputs[1].default_value = 1.5; ad.inputs[2].default_value = -.15; al = b.inputs['Alpha'].links[0].from_socket; z.links.new(al, ad.inputs[0]); z.links.new(ad.outputs[0], b.inputs['Alpha'])
    if X.get('soch'): soch(m, O, sifat.soch_mat(X['mel'], X.get('qiz', .3)), X['soch'], X.get('ns', 90000), **X.get('so', {}))
    if X.get('tuk', 1): tuk(m, O)
    [bogla(O[k], m, r) for k in O if k.startswith('soch') or k == 'tuk']
    m['tag_z'] = min((v.co.z for k in X.get('kiy', ()) for v in O[k].data.vertices), default=m['B'][:13380, 2].min()); return m, O
def mim(O, **k):
    for x in O.values():
        if x and getattr(x.data, 'shape_keys', None):
            for q in x.data.shape_keys.key_blocks[1:]: q.value = k.get(q.name, 0)
    mi = __import__('mimik_v'); nt = mi._tugun(O)
    if nt: [setattr(nt.nodes[a].outputs[0], 'default_value', v) for a, v in mi.ajin_kuch({**k, **{a[2:]: v for a, v in k.items() if a[:2] == 'a_'}}, k.get('ajin', 1.)).items()]

def turish(r, f=None):
    """erkin turish: qo'llar yonda erkin osilgan"""
    for s, n in ((1, 'l'), (-1, 'r')): qol_osma(r, n, 2. if n == 'l' else -1., f); bur(r, 'thigh_' + n, 0, s * 4, 0, f); bur(r, 'foot_' + n, 0, s * -4, s * 5, f)
def mimk(O, f, **k):
    """mimika kaliti: aytilmagan ifodalar 0 bo'ladi"""
    for x in O.values():
        if x and getattr(x.data, 'shape_keys', None):
            for q in x.data.shape_keys.key_blocks[1:]: q.value = k.get(q.name, 0); q.keyframe_insert('value', frame=f)
def qol(r, n, T, dirs, f=None, tirsak=(1.2, .4, -1.), bukil=.12):
    """qo'l T nuqtaga boradi (skelet fazosida). dirs=(barmoqlar yo'nalishi, kaft qaragan tomon)"""
    A = r.data.bones; s = 1 if n == 'l' else -1; C, U, L, H = (A[k + n] for k in ('clavicle_', 'upperarm_', 'lowerarm_', 'hand_')); bur(r, C.name, 0, s * 2, 0, f); Rc = M.Rotation(math.radians(s * 2), 3, 'Y'); S = C.head_local + Rc @ (U.head_local - C.head_local); l1 = (L.head_local - U.head_local).length; l2 = (H.head_local - L.head_local).length; d = V(T) - S; dl = min(d.length, (l1 + l2) * .998); d.normalize(); al = math.acos(max(-1, min(1, (l1 * l1 + dl * dl - l2 * l2) / (2 * l1 * dl)))); p = V((tirsak[0] * s, tirsak[1], tirsak[2])); p = (p - d * p.dot(d)).normalized(); K = S + (d * math.cos(al) + p * math.sin(al)) * l1; T = S + d * dl
    def bas(x, z): x = x.normalized(); z = (z - x * z.dot(x)).normalized(); return M((x, z, x.cross(z))).transposed()
    v1 = L.head_local - U.head_local; v2 = H.head_local - L.head_local; h0 = v1.cross(v2); h1 = (K - S).cross(T - K); R1 = bas(K - S, h1) @ bas(v1, h0).transposed(); R2 = bas(T - K, h1) @ bas(v2, h0).transposed()
    fd = A['middle_01_' + n].tail_local - H.head_local; nk = (A['index_01_' + n].head_local - H.head_local).cross(A['pinky_01_' + n].head_local - H.head_local) * -s; R3 = bas(V(dirs[0]), V(dirs[1])) @ bas(fd, nk).transposed()
    q = R2.inverted() @ R3; e = v2.normalized(); tw = (R3 @ bas(fd, nk)).col[1]; w0 = (R2 @ bas(fd, nk)).col[1]; ax = (T - K).normalized(); a = (w0 - ax * w0.dot(ax)); b_ = (tw - ax * tw.dot(ax)); an = math.atan2(ax.dot(a.cross(b_)), a.dot(b_)); R2 = M.Rotation(an * .6, 3, ax) @ R2
    for b, G, P in ((U, R1, Rc), (L, R2, R1), (H, R3, R2)): B = b.matrix_local.to_3x3(); q = r.pose.bones[b.name]; q.rotation_quaternion = (B.inverted() @ P.inverted() @ G @ B).to_quaternion(); f is not None and q.keyframe_insert('rotation_quaternion', frame=f)
    barmoq(r, n, bukil, .1, f)

def tuk(m, O, soni=26000, sid=4):
    """yuzdagi mayin tuk: chetdan yorug'lik tushganda ko'rinadi"""
    B = m['B']; rng = np.random.default_rng(sid); e, r = m['koz'][1]; F = np.array([f for f, g in zip(m['F'], m['G']) if g == 'body']); c = B[F].mean(1); lb = m['lab']; k = (c[:, 2] > m['chin'] - .25) & (c[:, 2] < e[2] + .75) & (c[:, 1] < e[1] + .95) & (np.hypot((np.abs(c[:, 0]) - e[0]) / (r * 1.9), (c[:, 2] - e[2]) / (r * 1.4)) > 1) & (m['labw'][F].max(1) < .3) & (np.hypot(c[:, 0] / .16, (c[:, 2] - m['burun'][2] + .1) / .1) > 1); F = F[k]
    A_ = np.linalg.norm(np.cross(B[F[:, 2]] - B[F[:, 0]], B[F[:, 3]] - B[F[:, 1]]), axis=1); i = rng.choice(len(F), soni, p=A_ / A_.sum()); u, v = rng.random((2, soni, 1)); f = F[i]; P = (B[f[:, 0]] * (1 - u) + B[f[:, 1]] * u) * (1 - v) + (B[f[:, 3]] * (1 - u) + B[f[:, 2]] * u) * v; n = np.cross(B[f[:, 2]] - B[f[:, 0]], B[f[:, 3]] - B[f[:, 1]]); n /= np.linalg.norm(n, axis=1, keepdims=True); n *= np.sign((n * (P - [0, e[1] + .8, e[2] - .2])).sum(1, keepdims=True))
    d = np.stack([np.sign(P[:, 0]) * .5, np.full(soni, .35), np.full(soni, -.8)], 1) + rng.normal(0, .25, (soni, 3)); d -= n * (d * n).sum(1, keepdims=True); d /= np.linalg.norm(d, axis=1, keepdims=True); l = rng.uniform(.012, .030, (soni, 1, 1)); t = np.linspace(0, 1, 4)[None, :, None]; O['tuk'] = sifat.tolalar('tuk', P[:, None] + l * (t * d[:, None] * .85 + n[:, None] * .5 * t * (1 - .5 * t)), .00016 * np.array([1, .8, .5, .1]), sifat.soch_mat(.10, .4, 'tuk_m'))

def qol_osma(r, n, a=3., f=None, yozil=.965, yon=.13, bukil=.24):
    """qo'l yelkadan erkin osilgan: a gradus (+ orqaga, - oldinga), barmoqlar pastga, kaft songa qaragan"""
    A = r.data.bones; s = 1 if n == 'l' else -1; U, L, H = (A[k + n] for k in ('upperarm_', 'lowerarm_', 'hand_')); l = (L.head_local - U.head_local).length + (H.head_local - L.head_local).length; an = math.radians(a); d = V((s * yon, math.sin(an), -math.cos(an))).normalized(); T = U.head_local + d * l * yozil; old = min(0, a) * .012; qol(r, n, T, ((-s * .05, math.sin(an) - .22 + old, -1), (-s, .30, 0)), f, tirsak=(.35, 1., -.1), bukil=bukil)
