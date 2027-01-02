"""Choʻl togʻlari: suv yemirishi (oqim-kuch tenglamasi), qatlamli qoya, etakda qum, masofa tumani.
tog(sc, bal, YM, yaqin) -> obyektlar. bal(x,y): yoʻl yonidagi yer balandligi (ulanish uchun)"""
import bpy, math, heapq, numpy as np
from scipy import ndimage as ND
try:
    from numba import njit
except ImportError:
    njit = lambda f: f
def shov(s, sh, oct_, k0, H=.5):
    r = np.random.RandomState(s); o = np.zeros(sh); a = 1.
    for i in range(oct_):
        n0, n1 = [max(4, int(q / (k0 / 2 ** i)) + 4) for q in sh]; g = r.normal(size=(n0, n1)); c = ND.zoom(g, (sh[0] / (n0 - 3), sh[1] / (n1 - 3)), order=3)
        o += a * c[:sh[0], :sh[1]]; a *= H
    return o / 1.6
@njit
def oqim(h, n0, n1, dx):
    """chetdan boshlab suv bosish (priority flood): har nuqtaning chiqish yoʻli bor, koʻl qolmaydi"""
    N = n0 * n1; rec = np.arange(N); dl = np.ones(N) * dx; A = np.ones(N); tar = np.empty(N, np.int64); bor = np.zeros(N, np.bool_); q = [(0., 0)]; q.pop(); t = 0
    for i in range(n0):
        for j in range(n1):
            if i == 0 or j == 0 or i == n0 - 1 or j == n1 - 1: p = i * n1 + j; bor[p] = True; heapq.heappush(q, (h[p], p))
    while q:
        z, p = heapq.heappop(q); tar[t] = p; t += 1; i, j = p // n1, p % n1
        if h[p] < z: h[p] = z
        for a in range(-1, 2):
            for c in range(-1, 2):
                i2, j2 = i + a, j + c
                if (a or c) and 0 <= i2 < n0 and 0 <= j2 < n1:
                    r = i2 * n1 + j2
                    if not bor[r]: bor[r] = True; rec[r] = p; dl[r] = dx * (1.41421 if a and c else 1.); heapq.heappush(q, (max(h[r], z + 1e-3), r))
    for p in range(N):                                                     # eng tik qoʻshni (koʻl ichida bosqich yoʻli qoladi)
        i, j = p // n1, p % n1; b = (h[p] - h[rec[p]]) / dl[p]
        if 0 < i < n0 - 1 and 0 < j < n1 - 1:
            for a in range(-1, 2):
                for c in range(-1, 2):
                    if a or c:
                        l = dx * (1.41421 if a and c else 1.); r = (i + a) * n1 + j + c; k = (h[p] - h[r]) / l
                        if k > b + 1e-9: b = k; rec[p] = r; dl[p] = l
    for k in range(N - 1, -1, -1):
        p = tar[k]
        if rec[p] != p: A[rec[p]] += A[p]
    return rec, dl, A * dx * dx, tar
@njit
def yem(h, rec, dl, A, tar, K, m, dt):
    for p in tar:
        q = rec[p]
        if q != p: f = K * dt * A[p] ** m / dl[p]; h[p] = (h[p] + f * h[q]) / (1 + f)
    return h
def relyef(nx, ny, dx, s, qad=60):
    u = np.clip(np.arange(ny) * dx, 0, None)[None].repeat(nx, 0); big = shov(s, (nx, ny), 3, 150 / dx, .5); w = shov(s + 5, (nx, ny), 4, 60 / dx, .5) * 26
    front = 190 + 80 * shov(s + 9, (nx, ny), 3, 260 / dx, .5); U = np.clip((u - front + w) / 260, 0, 1); U = U * U * (3 - 2 * U) * np.clip(.72 + .42 * big, .12, 1.7)
    h = U * 60 + shov(s + 2, (nx, ny), 5, 50 / dx, .55) * 5; n0, n1 = h.shape
    for i in range(qad):
        f = h.ravel().copy(); rec, dl, A, tar = oqim(f, n0, n1, dx); f += (U * 4.3).ravel(); f = yem(f, rec, dl, A, tar, .050, .46, 1.); h = f.reshape(n0, n1)
        g0, g1 = np.gradient(h, dx); sl = np.hypot(g0, g1); h += .20 * np.clip(sl - .95, 0, 1) * (ND.uniform_filter(h, 3) - h) * 2
    h = h * .40                                                                               # past quyosh yoʻlga tushsin
    # qatlam zinalari: qattiq jins tik, yumshogʻi yotiq
    z = h + 5 * shov(s + 3, h.shape, 3, 120 / dx); q = 6.5; t = z / q; fr = t - np.floor(t); zin = (np.floor(t) + np.clip((fr - .55) / .45, 0, 1) ** .8 * .62 + fr * .38) * q - z; k = np.clip((h - 9) / 14, 0, 1); h = h + zin * .62 * k
    _, _, A, _ = oqim(h.ravel().copy(), n0, n1, dx); return h, np.clip(np.log(A.reshape(h.shape) / (dx * dx)) / 7.5, 0, 1), U
def material(haze):
    m = bpy.data.materials.new('chol'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; L = t.links.new
    def n(ty, **k):
        q = t.nodes.new('ShaderNode' + ty)
        for a, v in k.items(): setattr(q, a, v)
        return q
    def M(op, a, c=None, clamp=False):
        q = n('Math', operation=op, use_clamp=clamp)
        for i, v in enumerate((a, c)):
            if v is None: continue
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            else: L(v, q.inputs[i])
        return q.outputs[0]
    def R(x, a, c, lo=0, hi=1):
        q = n('MapRange', interpolation_type='SMOOTHSTEP'); L(x, q.inputs[0]); [setattr(q.inputs[i], 'default_value', v) for i, v in zip((1, 2, 3, 4), (a, c, lo, hi))]; return q.outputs[0]
    def X(f, a, c, bl='MIX'):
        q = n('Mix', data_type='RGBA', blend_type=bl)
        for i, v in zip((0, 6, 7), (f, a, c)):
            if isinstance(v, (int, float)): q.inputs[i].default_value = v
            elif isinstance(v, tuple): q.inputs[i].default_value = (*v, 1)
            else: L(v, q.inputs[i])
        return q.outputs[2]
    co = n('TexCoord').outputs['Object']; ge = n('NewGeometry'); nz = n('SeparateXYZ'); L(ge.outputs['Normal'], nz.inputs[0]); pz = n('SeparateXYZ'); L(co, pz.inputs[0])
    def N(sc_, d=6, r=.6, vec=None): q = n('TexNoise'); q.inputs['Scale'].default_value = sc_; q.inputs['Detail'].default_value = d; q.inputs['Roughness'].default_value = r; L(vec or co, q.inputs[0]); return q.outputs[0]
    katta, orta, mayda = N(.012), N(.09, 8), N(.8, 8, .7)
    # qatlam ranglari: balandlik + shovqin boʻyicha yoʻl-yoʻl
    z = M('ADD', pz.outputs[2], M('MULTIPLY', katta, 46)); z = M('ADD', z, M('MULTIPLY', orta, 7)); cv = n('CombineXYZ'); L(z, cv.inputs[2]); ql = N(.16, 5, .75, cv.outputs[0]); cr = n('ValToRGB'); e = cr.color_ramp.elements; e[0].position, e[1].position = .30, .72; e[0].color, e[1].color = (.155, .085, .052, 1), (.40, .255, .165, 1); [setattr(cr.color_ramp.elements.new(p), 'color', (*c, 1)) for p, c in ((.43, (.27, .145, .085)), (.50, (.20, .125, .085)), (.58, (.36, .205, .120)))]; L(ql, cr.inputs[0]); qoya = X(.55, cr.outputs[0], X(orta, (.55, .52, .50), (1.25, 1.2, 1.15)), 'MULTIPLY')
    qum = X(R(orta, .35, .65), (.34, .235, .145), (.47, .345, .225)); at = n('Attribute', attribute_name='oqim').outputs['Fac']
    sl = M('ADD', nz.outputs[2], M('MULTIPLY', M('SUBTRACT', mayda, .5), .16)); sf = R(sl, .74, .90); c = X(sf, qoya, qum)
    c = X(M('MULTIPLY', R(at, .42, .75), .55), c, (.50, .385, .265))                           # jilgʻa tubida och qum
    bu_ = M('MULTIPLY', M('MULTIPLY', R(N(.55, 3), .56, .64), R(nz.outputs[2], .80, .93)), .75); c = X(bu_, c, (.105, .098, .045))   # siyrak butalar
    L(c, b.inputs['Base Color']); b.inputs['Roughness'].default_value = .95; b.inputs['Specular IOR Level'].default_value = .15
    h = M('ADD', M('MULTIPLY', N(.10, 12, .68), 5.), M('MULTIPLY', ql, 2.2)); h = M('MULTIPLY', h, M('SUBTRACT', 1.15, sf)); bp = n('Bump'); bp.inputs['Strength'].default_value = .75; bp.inputs['Distance'].default_value = 1.; L(h, bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
    # masofa tumani: 1 - exp(-d/uz), faqat kamera nuriga
    cd = n('CameraData').outputs['View Distance']; f = M('SUBTRACT', 1, M('EXPONENT', M('DIVIDE', cd, -haze[1]))); f = M('MULTIPLY', f, n('LightPath').outputs['Is Camera Ray']); em = n('Emission'); em.name = 'tuman'; em.inputs[0].default_value = (*haze[0], 1); mx = n('MixShader'); L(f, mx.inputs[0]); L(b.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); L(mx.outputs[0], t.nodes['Material Output'].inputs[0]); return m
def tog(sc, bal, YM, y0, x0=-2900., x1=2700., en=1600., dx=5., haze=((.30, .30, .32), 3800.)):
    m = material(haze); O = []; nx, ny = int((x1 - x0) / dx), int(en / dx)
    for s in (1, -1):
        h, oq, U = relyef(nx, ny, dx, 11 if s > 0 else 23); X = x0 + np.arange(nx) * dx; D = np.arange(ny) * dx; Y = YM + s * (y0 + D)
        k = np.clip(D / 110, 0, 1)[None]; k = k * k * (3 - 2 * k); j1 = int(115 / dx); past = np.array([[bal(x, y) for y in Y[:j1]] for x in X]); B_ = np.zeros_like(h) + 1.5; B_[:, :j1] = past; h = B_ * (1 - k) + (h * 1.0 + 1.5) * k
        v = np.stack([np.repeat(X[:, None], ny, 1), np.repeat(Y[None], nx, 0), h], -1).reshape(-1, 3); i, j = np.mgrid[0:nx - 1, 0:ny - 1]; a = (i * ny + j).ravel(); f = np.stack([a, a + ny, a + ny + 1, a + 1] if s > 0 else [a, a + 1, a + ny + 1, a + ny], 1)
        me = bpy.data.meshes.new('chol'); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 4)); me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', [True] * len(f)); at = me.attributes.new('oqim', 'FLOAT', 'POINT'); at.data.foreach_set('value', oq.ravel().astype('f')); me.materials.append(m); o = bpy.data.objects.new('chol', me); sc.collection.objects.link(o); O.append(o); print('tog', s, h.min(), h.max(), flush=True)
    v = [(x, y, -1.2) for x in (-9000, 9000) for y in (-9000, 9000)]; me = bpy.data.meshes.new('tekis'); me.from_pydata(v, [], [(0, 2, 3, 1)]); me.materials.append(m); sc.collection.objects.link(bpy.data.objects.new('tekis', me))     # ufqqacha tekislik
    return O, m
def tuman(m, K):
    """K = {kadr: rang}: har kadrda tuman rangi (ufq rangiga mos)"""
    i = m.node_tree.nodes['tuman'].inputs[0]
    for f, c in K.items(): i.default_value = (*c, 1); i.keyframe_insert('default_value', frame=f)
    for la in m.node_tree.animation_data.action.layers:
        for st in la.strips:
            for cb in st.channelbags:
                for fc in cb.fcurves:
                    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
def nur(sc, kuch=.35):
    """quyosh atrofida yumshoq yogʻdu (Glare, Bloom)"""
    g = bpy.data.node_groups.new('yakun', 'CompositorNodeTree'); sc.compositing_node_group = g; sc.render.use_compositing = True; g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); r = g.nodes.new('CompositorNodeRLayers'); q = g.nodes.new('CompositorNodeGlare'); o = g.nodes.new('NodeGroupOutput')
    for a, v in (('Type', 'Bloom'), ('Quality', 'High'), ('Threshold', 4.), ('Strength', kuch), ('Size', .9), ('Smoothness', .5), ('Maximum', 60.)):
        if a in q.inputs: q.inputs[a].default_value = v
    g.links.new(r.outputs[0], q.inputs[0]); g.links.new(q.outputs[0], o.inputs[0]); print([i.name for i in q.inputs])
