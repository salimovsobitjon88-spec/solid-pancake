"""Shina naqshi (haqiqiy relyef) va karbon toʻqima: hammasi kod bilan"""
from detal import *
def shina(ota, rez, R=.345, en=.245, disk=.262, N=720):
    h = en / 2; yon = [(disk + .002, h - .012), (disk + .010, h - .002), (disk + .025, h + .006), (disk + .0262, h + .0068), (disk + .0285, h + .0068), (disk + .030, h + .0066), (R - .045, h + .008), (R - .030, h + .0055), (R - .018, h - .001), (R - .009, h - .010)]
    Y = np.linspace(h - .016, -h + .016, 73); pr = [(r, y, 0) for r, y in yon] + [(R - .004 * abs(y / (h - .016)) ** 6, y, 1) for y in Y] + [(r, -y, 0) for r, y in yon[::-1]]
    r, y, t = np.array(pr).T; a = np.linspace(0, 2 * np.pi, N, endpoint=False)[:, None]; W = h - .016; d = np.zeros((N, len(r)))
    st = lambda x, w, k=.0011: 1 / (1 + np.exp(-(w - np.abs(x)) / (k * .35)))                    # yumshoq qirrali ariq
    for c, w in ((.018, .0042), (.056, .0048)): d = np.maximum(d, np.maximum(st(y - c, w), st(y + c, w)))
    s = a * R; q = .0315; v = (s + .55 * np.abs(y) + .010 * np.sin(y * 34)) % q - q / 2; yel = (np.abs(y) > .062)
    d = np.maximum(d, st(v, .0021) * yel); v2 = (s - .9 * y) % q - q / 2; d = np.maximum(d, st(v2, .0012) * ((np.abs(y) > .024) & (np.abs(y) < .050)) * .8); v3 = (s + q / 2 + .55 * np.abs(y)) % q - q / 2; d = np.maximum(d, st(v3, .0007, .0005) * (np.abs(y) > .068) * .6)
    rr = r - .0062 * d * t; X = np.stack([rr * np.cos(a), np.broadcast_to(y, rr.shape), rr * np.sin(a)], -1).reshape(-1, 3); q = len(r); i, j = np.meshgrid(np.arange(N), np.arange(q - 1), indexing='ij'); i2 = (i + 1) % N; f = np.stack([i * q + j, i * q + j + 1, i2 * q + j + 1, i2 * q + j], -1).reshape(-1, 4)
    return burchak(mesh('shina', X, f.tolist(), rez, ota=ota), 50)
def karbon(n='karbon', tow=.0042):
    """2x2 twill: har bir ip dumaloq, tolalari yoʻnalishi boʻyicha yaltiraydi"""
    m = M(n, (.015, .015, .016), .0, .34, Coat_Weight=1., Coat_Roughness=.03, Coat_IOR=1.5)
    if 'karbon' in bpy.data.images: return m
    S, K = 1024, 8; p = S // K; yy, xx = np.mgrid[:S, :S]; i, j = xx // p, yy // p; u, v = (xx % p) / p - .5, (yy % p) / p - .5; ust = ((i - j) % 4) < 2; f = lambda g: np.random.default_rng(3).normal(size=S)[g]                # ustda boʻylama ipmi
    kx = np.where(ust, u, v); z = np.sqrt(np.maximum(1 - (kx * 1.9) ** 2, 0)) * .5 + .05 * np.where(ust, f(xx), f(yy)); ph = np.where(ust, (yy / p - ((i) % 4)) % 4, (xx / p - ((j + 2) % 4)) % 4); z += .35 * np.sin(np.clip(ph / 2, 0, 1) * np.pi)
    gx, gy = (np.roll(z, -1, 1) - np.roll(z, 1, 1)) * p * .10, (np.roll(z, -1, 0) - np.roll(z, 1, 0)) * p * .10; nn = np.stack([-gx, -gy, np.ones_like(gx)], -1); nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
    def im(nom, a, c): g = bpy.data.images.new(nom, S, S, is_data=c); g.pixels.foreach_set(np.concatenate([a, np.ones((S, S, 1))], -1).astype('f').ravel()); g.pack(); return g
    N_ = im('karbon', nn * .5 + .5, True); C = im('karbon_rang', np.repeat((np.where(ust, .030, .010) * (.6 + .5 * z))[..., None], 3, -1), True); t = m.node_tree; L = t.links.new; b = t.nodes['Principled BSDF']; c = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = [1 / (K * tow)] * 3; L(c.outputs['Object'], mp.inputs[0])
    for g, k in ((N_, 'n'), (C, 'c')):
        x = t.nodes.new('ShaderNodeTexImage'); x.image = g; x.projection = 'BOX'; x.projection_blend = .1; L(mp.outputs[0], x.inputs[0])
        if k == 'c': L(x.outputs[0], b.inputs['Base Color'])
        else: w = t.nodes.new('ShaderNodeBump'); w.inputs['Strength'].default_value = .35; w.inputs['Distance'].default_value = .0006; L(x.outputs[0], w.inputs['Height']); L(w.outputs[0], b.inputs['Normal'])
    return m
