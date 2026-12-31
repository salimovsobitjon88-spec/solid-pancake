"""Koʻz: formuladan yasalgan kamalak parda (iris). Tolalar, yoqa, chuqurchalar va halqalar relyefi bilan, ustida sindiruvchi shox parda.
Dars: 1000055970 ("Procedural iris"). koz3(joy, R, rang) -> [shox parda+oq, iris]; -Y ga qaraydi"""
import bpy, numpy as np, math
from scipy.ndimage import map_coordinates, gaussian_filter
RANG = dict(yashil=((.105, .150, .100), (.25, .135, .05)), kok=((.10, .17, .26), (.26, .20, .11)), jigar=((.050, .021, .009), (.105, .046, .016)), och=((.095, .045, .018), (.18, .090, .032)))
def iris(na=1000, nr=120, sid=3, rang='yashil', q0=.36):
    rg = np.random.default_rng(sid); a = np.linspace(0, 2 * np.pi, na, endpoint=False); u = np.linspace(0, 1, nr); U, A = np.meshgrid(u, a, indexing='ij')
    def N(ka, ku, w=0.):                              # aylana bo'ylab davriy, radius bo'ylab sekin shovqin
        T = rg.normal(0, 1, (int(ku) + 6, int(ka))); T /= 1.9; return map_coordinates(T, [U * ku + 2, (A + w) / (2 * np.pi) * ka], order=3, mode='grid-wrap')
    wob = .040 * N(9, 2) + .012 * N(34, 5); coll = .27 + .040 * N(17, 1) + .018 * N(60, 2)
    rid = lambda ka, ku, p: (1 - np.clip(np.abs(N(ka, ku, wob)), 0, 1)) ** p
    f1, f2, f3 = rid(80, 1.6, 2.), rid(170, 2.4, 2.2), rid(330, 4., 2.); fib = .46 * f1 + .36 * f2 + .20 * f3; cr = np.zeros_like(fib)
    for _ in range(30):                               # chuqurchalar: yoqa atrofidagi romb teshiklar
        c, w, e, u0 = rg.uniform(0, 2 * np.pi), rg.uniform(.022, .060), rg.uniform(.035, .095), rg.uniform(.30, .60) if rg.random() < .8 else rg.uniform(.7, .85); d = np.abs((A + wob - c + np.pi) % (2 * np.pi) - np.pi) / w + np.abs(U - u0) / e; cr = np.maximum(cr, np.clip(1.15 - d, 0, 1) ** .7)
    hal = np.sin(U * 34 + 2.2 * N(7, 2)) * np.clip((U - .5) / .3, 0, 1) * .5 + .5; yo = np.exp(-((U - coll) / .045) ** 2); ich = 1 / (1 + np.exp((U - coll - .02) / .035))
    h = .55 * fib + .55 * yo - .95 * cr - .13 * hal * (U > .5) + .1 * ich * f2; tas, ic = map(np.array, RANG[rang]); mx = np.clip(ich + .30 * np.clip(N(26, 2), 0, 1) * np.exp(-((U - coll) / .16) ** 2), 0, 1)[..., None]
    c = tas * (1 - mx) + ic * mx; c = c * (.30 + 1.25 * fib[..., None] ** 1.3) * (1 - .82 * cr[..., None]) * (1 + .35 * yo[..., None]) * (1 - .82 * np.clip((U - .84) / .15, 0, 1)[..., None] ** 1.5) * (1 - .9 * np.clip((.035 - U) / .035, 0, 1)[..., None]); r = q0 + (1 - q0) * U
    return A, r, h, c
def _toр(nom, P, na, nr, yop=False):
    f = np.arange((nr - 1) * na).reshape(nr - 1, na); n = np.roll(f, -1, 1); q = np.stack([f, n, n + na, f + na], -1).reshape(-1, 4); me = bpy.data.meshes.new(nom); me.vertices.add(len(P)); me.vertices.foreach_set('co', P.astype('f4').ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index', q.ravel().astype('i4')); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, q.size, 4, dtype='i4')); me.update(calc_edges=True); me.shade_smooth(); return me
def _mat_iris():
    m = bpy.data.materials.new('iris'); m.use_nodes = True; t = m.node_tree; B = t.nodes['Principled BSDF']; a = t.nodes.new('ShaderNodeAttribute'); a.attribute_name = 'rang'; t.links.new(a.outputs[0], B.inputs['Base Color']); B.inputs['Roughness'].default_value = .5; B.inputs['Specular IOR Level'].default_value = .25; return m
def _mat_qobiq():
    m = bpy.data.materials.new('shox_parda'); m.use_nodes = True; t = m.node_tree; N, L = t.nodes.new, t.links.new; B = t.nodes['Principled BSDF']; o = t.nodes['Material Output']; at = N('ShaderNodeAttribute'); at.attribute_name = 'qobiq'; s = N('ShaderNodeSeparateColor'); L(at.outputs[0], s.inputs[0])
    n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 26; n.inputs['Detail'].default_value = 8; n.inputs['Distortion'].default_value = 1.4; tc = N('ShaderNodeTexCoord'); L(tc.outputs['Object'], n.inputs[0]); w = N('ShaderNodeMath'); w.operation = 'ABSOLUTE'; s1 = N('ShaderNodeMath'); s1.operation = 'SUBTRACT'; s1.inputs[1].default_value = .5; L(n.outputs[0], s1.inputs[0]); L(s1.outputs[0], w.inputs[0]); mr = N('ShaderNodeMapRange'); mr.inputs[1].default_value = 0; mr.inputs[2].default_value = .022; mr.inputs[3].default_value = 1; mr.inputs[4].default_value = 0; L(w.outputs[0], mr.inputs[0]); k = N('ShaderNodeMath'); k.operation = 'MULTIPLY'; L(mr.outputs[0], k.inputs[0]); L(s.outputs[1], k.inputs[1])
    mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (.62, .53, .47, 1); mx.inputs[7].default_value = (.42, .10, .07, 1); L(k.outputs[0], mx.inputs[0]); L(mx.outputs[2], B.inputs['Base Color']); B.inputs['Subsurface Weight'].default_value = .35; B.inputs['Subsurface Scale'].default_value = .02; B.inputs['Subsurface Radius'].default_value = (1, .4, .3); B.inputs['Roughness'].default_value = .32; B.inputs['Coat Weight'].default_value = 1; B.inputs['Coat Roughness'].default_value = .03
    G = N('ShaderNodeBsdfGlass'); G.inputs['IOR'].default_value = 1.376; G.inputs['Roughness'].default_value = 0; T = N('ShaderNodeBsdfTransparent'); lp = N('ShaderNodeLightPath'); g = N('ShaderNodeMixShader'); L(lp.outputs['Is Shadow Ray'], g.inputs[0]); L(G.outputs[0], g.inputs[1]); L(T.outputs[0], g.inputs[2]); q = N('ShaderNodeMixShader'); L(s.outputs[0], q.inputs[0]); L(B.outputs[0], q.inputs[1]); L(g.outputs[0], q.inputs[2]); z = N('ShaderNodeBsdfGlossy'); z.inputs['Color'].default_value = (.055, .055, .055, 1); z.inputs['Roughness'].default_value = .09; w = N('ShaderNodeAddShader'); L(q.outputs[0], w.inputs[0]); L(z.outputs[0], w.inputs[1]); L(w.outputs[0], o.inputs[0]); return m
def koz3(joy, R, rang='yashil', sid=3, q0=.36, ota=None):
    C = bpy.context.collection; S = []; na, nt = 256, 150; th = np.linspace(.002, 2.0, nt); a = np.linspace(0, 2 * np.pi, na, endpoint=False); T, A = np.meshgrid(th, a, indexing='ij'); tc = .50; b = 1 / (1 + np.exp((T - tc) / .035)); r = R * (1 + .070 * np.clip(1 - (T / (tc * 1.25)) ** 2, 0, 1) ** .8); P = np.stack([r * np.sin(T) * np.cos(A), -r * np.cos(T), r * np.sin(T) * np.sin(A)], -1).reshape(-1, 3)
    me = _toр('shox_parda', P, na, nt); c = me.color_attributes.new('qobiq', 'FLOAT_COLOR', 'POINT'); v = np.clip((T - .62) / .7, 0, 1); c.data.foreach_set('color', np.stack([b, v, b * 0, b * 0 + 1], -1).astype('f4').ravel()); me.materials.append(_mat_qobiq()); S.append(bpy.data.objects.new('shox_parda', me))
    A, rr, h, col = iris(sid=sid, rang=rang, q0=q0); ri = R * math.sin(tc) * 1.03; y = -R * math.cos(tc) + .055 * R - R * .030 * (1 - (rr - q0) / (1 - q0)) * 1. - R * .020 * h; P = np.stack([rr * ri * np.cos(A), y, rr * ri * np.sin(A)], -1).reshape(-1, 3); me = _toр('iris', P, A.shape[1], A.shape[0]); k = me.color_attributes.new('rang', 'FLOAT_COLOR', 'POINT'); k.data.foreach_set('color', np.concatenate([col, col[..., :1] * 0 + 1], -1).astype('f4').ravel()); me.materials.append(_mat_iris()); S.append(bpy.data.objects.new('iris', me))
    q = bpy.data.meshes.new('ich'); an = np.linspace(0, 2 * np.pi, 48, endpoint=False); q.from_pydata([(x * ri * 1.1, -R * .72, z * ri * 1.1) for x, z in zip(np.cos(an), np.sin(an))], [], [list(range(48))]); mq = bpy.data.materials.new('ich'); mq.use_nodes = True; mq.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.001, .001, .001, 1); mq.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0; q.materials.append(mq); S.append(bpy.data.objects.new('ich', q))
    for o in S: C.objects.link(o); o.location = joy; o.parent = ota
    return S

def ulash(O, rang, r, sid=3):
    """aktyor ko'ziga ulash: bosh bilan yuradi, qara_x / qara_z mimika kalitlari bilan aylanadi; eski ko'z yashiriladi"""
    e = O['high-poly']; v = np.array([x.co for x in e.data.vertices]); D = {'green': 'yashil', 'blue': 'kok', 'lightblue': 'kok', 'brown': 'jigar', 'brownlight': 'och'}; vg = e.vertex_groups
    for sd in (1, -1):
        k = np.where(v[:, 0] * sd > 0)[0]; w = v[k]; lo, hi = w.min(0), w.max(0); R = (hi[0] - lo[0]) / 2; ce = np.array([(lo[0] + hi[0]) / 2, lo[1] + R * 1.10, (lo[2] + hi[2]) / 2]); og = {vg[g.group].name: g.weight for g in e.data.vertices[int(k[0])].groups}
        for y in koz3((0, 0, 0), R, D.get(rang, 'jigar'), sid if sd > 0 else sid + 2):
            y.location = 0, 0, 0; P = np.empty(len(y.data.vertices) * 3); y.data.vertices.foreach_get('co', P); P = P.reshape(-1, 3); y.parent = e.parent; y.matrix_parent_inverse = e.matrix_parent_inverse.copy(); y.matrix_basis = e.matrix_basis.copy()
            y.data.vertices.foreach_set('co', (P + ce).astype('f4').ravel()); y.shape_key_add(name='Basis')
            for n, ax, an in (('qara_x', 2, .42), ('qara_z', 0, -.30)):
                c, s = math.cos(an), math.sin(an); M = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) if ax == 2 else np.array([[1, 0, 0], [0, c, -s], [0, s, c]]); q = y.shape_key_add(name=n, from_mix=False); q.data.foreach_set('co', (P @ M.T + ce).astype('f4').ravel()); q.slider_min, q.slider_max, q.value = -1., 1.2, 0
            for n, w_ in og.items(): y.vertex_groups.new(name=n).add(list(range(len(P))), w_, 'REPLACE')
            y.modifiers.new('suyak', 'ARMATURE').object = r; O[f'k3_{y.name}'] = y
    e.hide_render = True
