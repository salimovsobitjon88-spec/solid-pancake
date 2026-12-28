"""Yomg'irdan keyingi kechki ko'cha (darslar 53328, 53398, 53665, 53421). kocha(sc)"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, random, numpy as np
from kolmak import kolmak
def mt(nom, rang, r=.7, metal=0., nur=0., notekis=0., olch=1., kir=0., gisht=False):
    m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*rang, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = metal
    if nur: b.inputs['Emission Color'].default_value = (*rang, 1); b.inputs['Emission Strength'].default_value = nur
    if notekis:                                    # kir, dog' va g'adir
        N, L = t.nodes.new, t.links.new; g = N('ShaderNodeNewGeometry'); a = N('ShaderNodeTexNoise'); a.inputs['Scale'].default_value = .09 * olch; a.inputs['Detail'].default_value = 9; L(g.outputs['Position'], a.inputs['Vector']); x = N('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'OVERLAY'; x.inputs[0].default_value = notekis; x.inputs[6].default_value = (*rang, 1); L(a.outputs[0], x.inputs[7]); L(x.outputs[2], b.inputs['Base Color']); q = N('ShaderNodeBump'); q.inputs['Distance'].default_value = .08; c = N('ShaderNodeTexNoise'); c.inputs['Scale'].default_value = 3; c.inputs['Detail'].default_value = 6; L(g.outputs['Position'], c.inputs['Vector']); L(c.outputs[0], q.inputs['Height']); L(q.outputs[0], b.inputs['Normal'])
    if gisht:                                      # g'isht terimi: 21x6.5 sm, choki 1 sm ichkarida; har g'isht rangi sal boshqa
        sx = N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'], sx.inputs[0]); ad = N('ShaderNodeMath'); L(sx.outputs[0], ad.inputs[0]); L(sx.outputs[1], ad.inputs[1]); cx = N('ShaderNodeCombineXYZ'); L(ad.outputs[0], cx.inputs[0]); L(sx.outputs[2], cx.inputs[1]); br = N('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 1.; br.inputs['Brick Width'].default_value = 2.2; br.inputs['Row Height'].default_value = .75; br.inputs['Mortar Size'].default_value = .05; br.inputs['Mortar Smooth'].default_value = .3; br.inputs['Bias'].default_value = 0.; br.inputs['Color1'].default_value = (.62, .60, .60, 1); br.inputs['Color2'].default_value = (1.35, 1.25, 1.15, 1); br.inputs['Mortar'].default_value = (1.5, 1.9, 2.1, 1); L(cx.outputs[0], br.inputs['Vector']); gx = N('ShaderNodeMix'); gx.data_type = 'RGBA'; gx.blend_type = 'MULTIPLY'; gx.inputs[0].default_value = 1; L(x.outputs[2], gx.inputs[6]); L(br.outputs['Color'], gx.inputs[7]); L(gx.outputs[2], b.inputs['Base Color']); q2 = N('ShaderNodeBump'); q2.invert = True; q2.inputs['Distance'].default_value = .10; q2.inputs['Strength'].default_value = .8; L(br.outputs['Fac'], q2.inputs['Height']); L(q.outputs[0], q2.inputs['Normal']); L(q2.outputs[0], b.inputs['Normal']); x = gx
    if kir:                                        # dars 53661: karniz va tokcha ostida to'plangan kir + pastga oqqan izlar, takror naqsh sezilmaydi
        ao = N('ShaderNodeAmbientOcclusion'); ao.samples = 6; ao.inputs['Distance'].default_value = 9.; mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.55, .55, .035); L(g.outputs['Position'], mp.inputs[0]); d = N('ShaderNodeTexNoise'); d.inputs['Scale'].default_value = 1.; d.inputs['Detail'].default_value = 7; L(mp.outputs[0], d.inputs['Vector']); h = N('ShaderNodeMath'); h.operation = 'MULTIPLY_ADD'; L(d.outputs[0], h.inputs[0]); h.inputs[1].default_value = .9; L(ao.outputs['AO'], h.inputs[2]); p = N('ShaderNodeMapRange'); p.interpolation_type = 'SMOOTHSTEP'; p.inputs[1].default_value = .85; p.inputs[2].default_value = 1.5; p.inputs[3].default_value = 1 - kir; L(h.outputs[0], p.inputs[0]); z = N('ShaderNodeMix'); z.data_type = 'RGBA'; z.blend_type = 'MULTIPLY'; z.inputs[0].default_value = 1; L(x.outputs[2], z.inputs[6]); cc = N('ShaderNodeCombineColor'); [L(p.outputs[0], i) for i in cc.inputs[:3]]; L(cc.outputs[0], z.inputs[7]); L(z.outputs[2], b.inputs['Base Color'])
    return m
def vitrina(m):                                    # do'kon ichi: tokchalarda rang-barang buyumlar, tepada yorug'roq
    t = m.node_tree; N, L = t.nodes.new, t.links.new; b = t.nodes['Principled BSDF']; g = N('ShaderNodeNewGeometry'); s = N('ShaderNodeSeparateXYZ'); L(g.outputs['Position'], s.inputs[0]); a = N('ShaderNodeMath'); a.operation = 'ADD'; L(s.outputs[0], a.inputs[0]); L(s.outputs[1], a.inputs[1]); c = N('ShaderNodeCombineXYZ'); L(a.outputs[0], c.inputs[0]); L(s.outputs[2], c.inputs[1])
    def f(op, x, y=None, z_=None):
        q = N('ShaderNodeMath'); q.operation = op
        for k, w in enumerate((x, y, z_)):
            if w is not None: (L(w, q.inputs[k]) if hasattr(w, 'links') else setattr(q.inputs[k], 'default_value', w))
        return q.outputs[0]
    def rn(x, y, s_): w = N('ShaderNodeTexWhiteNoise'); w.noise_dimensions = '3D'; v = N('ShaderNodeCombineXYZ'); L(x, v.inputs[0]); L(y, v.inputs[1]); v.inputs[2].default_value = s_; L(v.outputs[0], w.inputs[0]); return w.outputs[0]
    X, Z = a.outputs[0], s.outputs[2]; RH, W = 3.3, .42; qv = f('FLOOR', f('DIVIDE', Z, RH)); fz = f('MULTIPLY', f('FRACT', f('DIVIDE', Z, RH)), RH); u = f('ADD', f('DIVIDE', X, W), f('MULTIPLY', qv, 7.37)); u = f('ADD', u, f('MULTIPLY', f('SINE', f('MULTIPLY', u, 1.3)), .32)); i = f('FLOOR', u); fx = f('FRACT', u)   # kitoblar: eni, bo'yi, rangi tasodifiy
    tp = f('FLOOR', f('DIVIDE', i, 6.)); h = f('ADD', f('MULTIPLY', rn(tp, qv, 3.), .8), f('ADD', f('MULTIPLY', rn(i, qv, 1.), .45), 1.45)); bor = f('MULTIPLY', f('LESS_THAN', f('SUBTRACT', fz, .16), h), f('GREATER_THAN', rn(tp, qv, 9.), .10))
    q = f('SUBTRACT', f('MULTIPLY', fx, 2), 1); yum = f('SUBTRACT', 1, f('MULTIPLY', f('POWER', f('ABSOLUTE', q), 3.), .85)); cr = N('ShaderNodeValToRGB'); cr.color_ramp.interpolation = 'CONSTANT'; rg = [(.16, .035, .025), (.045, .07, .10), (.50, .42, .30), (.05, .075, .045), (.30, .16, .07), (.62, .58, .50), (.09, .05, .035), (.36, .07, .035), (.13, .16, .19)]
    while len(cr.color_ramp.elements) < len(rg): cr.color_ramp.elements.new(.5)
    for k, c_ in enumerate(rg): cr.color_ramp.elements[k].position = k / len(rg); cr.color_ramp.elements[k].color = (*c_, 1)
    L(rn(i, qv, 5.), cr.inputs[0]); nz = f('DIVIDE', f('SUBTRACT', fz, .16), h); oraliq = lambda y, a_, b_: f('MULTIPLY', f('GREATER_THAN', y, a_), f('LESS_THAN', y, b_)); yoz = f('MULTIPLY', oraliq(nz, .42, .80), f('MULTIPLY', oraliq(fx, .36, .64), f('GREATER_THAN', rn(f('FLOOR', f('MULTIPLY', nz, 26.)), i, 2.), .3))); hosh = f('ADD', oraliq(nz, .10, .125), oraliq(nz, .88, .905)); zar = f('MULTIPLY', f('MINIMUM', f('ADD', yoz, hosh), 1), f('GREATER_THAN', rn(i, qv, 7.), .35))
    def ar(fac, A, B_): x = N('ShaderNodeMix'); x.data_type = 'RGBA'; L(fac, x.inputs[0]); [(L(w, x.inputs[k]) if hasattr(w, 'links') else setattr(x.inputs[k], 'default_value', (*w, 1))) for k, w in ((6, A), (7, B_))]; return x.outputs[2]
    kt = ar(zar, cr.outputs[0], (.62, .47, .22)); sy = N('ShaderNodeMix'); sy.data_type = 'RGBA'; sy.blend_type = 'MULTIPLY'; sy.inputs[0].default_value = 1; kt = ar(f('ADD', f('MULTIPLY', fx, 0), .45), kt, (.05, .035, .025)); L(kt, sy.inputs[6]); g3 = N('ShaderNodeCombineColor'); [L(yum, g3.inputs[k]) for k in range(3)]; L(g3.outputs[0], sy.inputs[7]); rang = ar(bor, (.030, .018, .010), sy.outputs[2]); rang = ar(f('LESS_THAN', fz, .16), rang, (.20, .105, .05)); L(rang, b.inputs['Base Color']); iq = N('ShaderNodeMix'); iq.data_type = 'RGBA'; iq.blend_type = 'MULTIPLY'; iq.inputs[0].default_value = 1; L(rang, iq.inputs[6]); iq.inputs[7].default_value = (1, .66, .38, 1); L(iq.outputs[2], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .5
class To:
    def __init__(s): s.v, s.f, s.m = [], [], []
    def q(s, x0, x1, y0, y1, z0, z1, m): n = len(s.v); s.v += [(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]; s.f += [tuple(n + i for i in f) for f in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7))]; s.m += [m] * 6
    def ob(s, nom, mats, bev=.12):
        me = bpy.data.meshes.new(nom); me.from_pydata(s.v, [], s.f); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', s.m); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o)
        if bev: b = o.modifiers.new('b', 'BEVEL'); b.width = bev; b.segments = 2; b.limit_method = 'ANGLE'
        return o
def bino(joy, bur, en, qavat, rang, sid=0, M=None):
    """old tomoni -y. Bitta qavat shakli takrorlanadi: g'isht devor ichidagi deraza, tokcha, karniz; pastda do'kon"""
    R = random.Random(sid); t = To(); n = max(2, int(en / 24)); w = en / n; H, h0 = 32., 42.; mats = [mt('dev%d' % sid, rang, .85, notekis=.7, kir=.9, gisht=rang[0] > 2 * rang[2]), M['tosh'], M['rom'], M['qora'], M['iliq'], M['iliq2'], M['oyna'], M['vit'], M['parda']]
    t.q(0, en, 6, 90, h0 - 6, h0 + H * qavat, 3); t.q(0, en, 24, 90, 0, h0 - 6, 3); t.q(0, .5, 1, 24, 0, h0 - 6, 3); t.q(en - .5, en, 1, 24, 0, h0 - 6, 3); t.q(0, en, 6, 24, 0, 5.5, 1)
    def dev(x0, x1, z0, z1): t.q(x0, x1, 0, 6.2, z0, z1, 0)
    for k in range(qavat):
        z = h0 + k * H; dev(0, en, z, z + 9); dev(0, en, z + 27, z + H)
        for i in range(n):
            x = i * w; a, b = x + w * .27, x + w * .73; dev(x, a, z + 9, z + 27); dev(b, x + w, z + 9, z + 27); t.q(a - 1, b + 1, -1.2, 5, z + 8, z + 9.2, 1); t.q(a - .8, b + .8, -.7, 5, z + 27, z + 29.2, 1); y = R.random(); t.q(a, b, 4.2, 4.6, z + 9, z + 27, 4 if y < .22 else 5 if y < .34 else 3); t.q(a, b, 3.4, 3.5, z + 9, z + 27, 6)
            u = R.random(); e = b - a                # har derazada parda boshqacha ochilgan (dars 53661)
            if u < .30: t.q(a, b, 3.95, 4.05, z + 27 - R.uniform(3, 15), z + 27, 8)                  # rulon parda
            elif u < .82:
                for x0, d in ((a, 1), (b, -1)):
                    for f in range(max(1, int(e * R.uniform(.08, .46) / .7))): xx = x0 + d * f * .7; t.q(*sorted((xx, xx + d * .72)), 3.92 + .14 * (f % 2), 4.12 + .06 * (f % 2), z + 9.4, z + 27, 8)
            for c0, c1, d0, d1 in ((a, a + .9, 9, 27), (b - .9, b, 9, 27), ((a + b) / 2 - .4, (a + b) / 2 + .4, 9, 27), (a, b, 9, 9.9), (a, b, 26.1, 27), (a, b, 17.6, 18.4)): t.q(c0, c1, 2.6, 3.9, z + d0, z + d1, 2)
    zt = h0 + H * qavat; t.q(-1, en + 1, -3, 8, zt, zt + 3, 1); t.q(-1.8, en + 1.8, -4.2, 8, zt + 3, zt + 5, 1); [t.q(x, x + 1.8, -2.6, 1, zt - 3, zt, 1) for x in np.arange(1, en - 2, 5.)]
    t.q(-.5, en + .5, -1.6, 7, h0 - 7, h0 - 1, 2); t.q(-.6, en + .6, -2.2, 7, h0 - 1, h0, 1); [t.q(x - 1.4, x + 1.4, -.8, 7, 0, h0 - 7, 2) for x in np.linspace(1.4, en - 1.4, n + 1)]; t.q(0, en, 0, 6, 0, 6, 2); t.q(0, en, 22, 23, 6, h0 - 7, 7); t.q(0, en, 1.4, 1.6, 6, h0 - 7, 6)
    for i in range(int(en / 9)): x = 3 + i * 9 + R.random() * 3; hh = R.uniform(4, 13); t.q(x, x + R.uniform(2, 5), 9 + R.random() * 6, 13 + R.random() * 5, 6, 6 + hh, R.choice([0, 1, 2]))
    o = t.ob('bino%d' % sid, mats); o.location = joy; o.rotation_euler.z = bur; return o
def soyabon(joy, bur, en, mat, ch=16.):            # mato osilishi formula bilan: har mashinada bir xil
    n, k = 60, 16; U, V_ = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, k)); X = U * en; Y = -V_ * ch; Z = -V_ * 8 - 1.3 * np.sin(V_ * math.pi) - .5 * np.abs(np.sin(U * math.pi * 6)) * V_; v = np.stack([X, Y, Z], -1).reshape(-1, 3).tolist(); d = np.stack([X[-1], Y[-1], Z[-1] - 3 - .35 * np.sin(U[-1] * 90)], -1).tolist(); v += d; I = np.arange(n * k).reshape(k, n); I = np.r_[I, [np.arange(n * k, n * k + n)]]
    me = bpy.data.meshes.new('soyabon'); me.from_pydata(v, [], [(int(I[a, b]), int(I[a, b + 1]), int(I[a + 1, b + 1]), int(I[a + 1, b])) for a in range(k) for b in range(n - 1)]); me.materials.append(mat); [setattr(p, 'use_smooth', True) for p in me.polygons]; o = bpy.data.objects.new('soyabon', me); bpy.context.scene.collection.objects.link(o); o.location = joy; o.rotation_euler.z = bur; o.modifiers.new('q', 'SOLIDIFY').thickness = .15
def kocha(sc, uzun=5, en=62., zp=0., sid=3, miqdor=.50, tuman=.00035):
    R = random.Random(sid); g = mt('yer', (.05, .05, .053), .75); t = g.node_tree; N, L = t.nodes.new, t.links.new; b = t.nodes['Principled BSDF']; ge = N('ShaderNodeNewGeometry'); a = N('ShaderNodeTexNoise'); a.inputs['Scale'].default_value = 2.6; a.inputs['Detail'].default_value = 8; L(ge.outputs['Position'], a.inputs['Vector']); vo = N('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 5.; L(ge.outputs['Position'], vo.inputs['Vector']); h = N('ShaderNodeMath'); h.operation = 'MULTIPLY'; L(a.outputs[0], h.inputs[0]); L(vo.outputs[0], h.inputs[1]); u = N('ShaderNodeBump'); u.inputs['Distance'].default_value = .10; L(h.outputs[0], u.inputs['Height']); L(u.outputs[0], b.inputs['Normal']); rr = N('ShaderNodeValToRGB'); rr.color_ramp.elements[0].color = (.028, .028, .030, 1); rr.color_ramp.elements[1].color = (.085, .083, .080, 1); L(a.outputs[0], rr.inputs[0]); L(rr.outputs[0], b.inputs['Base Color']); kolmak(g, miqdor, a.outputs[0], olcham=.045)
    pl = mt('plita', (.20, .19, .18), .8, notekis=.6, olch=4); kolmak(pl, miqdor - .12, None, olcham=.06)
    y = To(); y.q(-en / 2, en / 2, -60, 1200, zp - 2, zp, 0); y.ob('yer', [g], 0); y = To()
    for s in (-1, 1):
        x0, x1 = sorted((s * en / 2, s * (en / 2 + 32))); y.q(*sorted((s * en / 2, s * (en / 2 + 2))), -60, 1200, zp - 1, zp + 1.4, 1)
        for j in range(105):
            for i in range(3): y.q(x0 + (2 if s > 0 else 0) + i * 10, x0 + (2 if s > 0 else 0) + i * 10 + 9.9, -60 + j * 12, -60 + j * 12 + 11.9, zp, zp + 1.38 + R.uniform(0, .05), 0)
    y.ob('yolak', [pl, mt('hoshiya', (.27, .26, .25), .8, notekis=.6)], .06)
    M = dict(tosh=mt('tosh', (.36, .33, .28), .8, notekis=.6, kir=.6), parda=mt('parda', (.62, .57, .48), .9), rom=mt('rom', (.018, .022, .020), .4), qora=mt('ichi', (.012, .014, .018), .5), iliq=mt('iliq', (1, .62, .30), nur=2.2), iliq2=mt('iliq2', (1, .78, .52), nur=1.1), vit=mt('vit', (1, .66, .36), nur=.9, notekis=0), oyna=mt('oyna', (1, 1, 1), .03)); vitrina(M['vit']); q = M['oyna'].node_tree.nodes['Principled BSDF']; q.inputs['Transmission Weight'].default_value = 1; q.inputs['IOR'].default_value = 1.12
    RG = [(.23, .075, .045), (.30, .22, .15), (.16, .055, .04), (.33, .29, .24), (.20, .11, .07), (.12, .10, .095)]; k = 0
    for s in (-1, 1):
        yy = -50.
        for i in range(uzun):
            e = R.choice([96, 120, 144]); k += 1; x = s * (en / 2 + 32); bino((x, yy + e, zp) if s < 0 else (x, yy, zp), -math.pi / 2 if s > 0 else math.pi / 2, e, R.randint(3, 5), RG[(k * 5 + sid) % 6], k, M) if s > 0 else bino((x, yy, zp), math.pi / 2, e, R.randint(3, 5), RG[(k * 5 + sid) % 6], k, M)
            yy += e + 1
    jonli(en, zp, uzun, sid, M)
    # ko'cha oxiri: ko'ndalang binolar, havoda yengil tuman
    [bino((-150 + i * 101, yy + 60, zp), 0, 100, 4 + i % 2, RG[i], 40 + i, M) for i in range(3)]
    fonar(sc, [(s * (en / 2 + 5), -10 + j * 110 + (55 if s > 0 else 0), zp + 1.4) for s in (-1, 1) for j in range(5)], M)
    for s in (-1, 1):                              # vitrinadan yo'lakka iliq yorug'lik tushadi
        for j in range(5): l = bpy.data.lights.new('vitrina', 'AREA'); l.shape = 'RECTANGLE'; l.size = 26; l.size_y = 40; l.energy = 9000; l.color = (1, .74, .46); o = bpy.data.objects.new('vitrina', l); o.location = (s * (en / 2 + 31.5), -20 + j * 75, zp + 19); o.rotation_euler = (0, s * math.pi / 2, 0); o.visible_camera = o.visible_glossy = False; sc.collection.objects.link(o)
    sm = [mt('mato1', (.16, .022, .025), .85), mt('mato2', (.025, .075, .055), .85), mt('mato3', (.05, .06, .11), .85)]
    for s in (-1, 1):
        for j in range(4): yj = -30 + j * 125 + (48 if s > 0 else 0); soyabon((s * (en / 2 + 31.), yj if s < 0 else yj + 44, zp + 34), math.pi / 2 if s < 0 else -math.pi / 2, 44, sm[(j + (s > 0)) % 3])
    tm = bpy.data.materials.new('tuman'); tm.use_nodes = True; t = tm.node_tree; t.nodes.clear(); v = t.nodes.new('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value = tuman; v.inputs['Color'].default_value = (.80, .87, 1, 1); v.inputs['Anisotropy'].default_value = .45; ou = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(v.outputs[0], ou.inputs['Volume']); y = To(); y.q(-200, 200, -140, 1300, zp - 1, zp + 170, 0); y.ob('tuman', [tm], 0)
    return M
def jonli(en, zp, uzun, sid, M):                   # dars 53651: binolar ulangan bo'lsa shahar tirik ko'rinadi - sim, quvur, konditsioner, quti, osma belgi
    R = random.Random(sid + 77); t = To(); bx = en / 2 + 32; kul = mt('kul', (.17, .17, .16), .6, notekis=.5, olch=6); qo = mt('kabel', (.012, .012, .013), .6); zang = mt('quvur', (.10, .085, .075), .5, .4, notekis=.6, olch=5); Y1 = -50 + uzun * 118
    for s in (-1, 1):
        q = lambda a0, a1, y0, y1, z0, z1, m: t.q(*sorted((s * (bx - a1), s * (bx - a0))), y0, y1, zp + z0, zp + z1, m)      # a: devordan ko'cha tomonga masofa
        y = -44.
        while y < Y1:
            q(.1, 1.2, y, y + 1.1, 3, 140, 2); [q(0, 1.4, y - .2, y + 1.3, z, z + .8, 1) for z in range(12, 138, 26)]; q(.2, 1.9, y, y + 1.1, 2, 3.2, 2)                                      # tarnov
            if R.random() < .8: w = R.uniform(4, 6); q(.1, 1.6, y + 3, y + 3 + w, 14, 14 + w * 1.3, 0); q(.3, .7, y + 4, y + 4.4, 14 + w * 1.3, 38, 1)                            # elektr qutisi va kabel
            for k in range(3):
                if R.random() < .45: a = y + R.uniform(6, 30); z = 42 + k * 32 + 1.5; q(.3, 3.6, a, a + 8, z, z + 5.6, 0); q(3.6, 3.75, a + .8, a + 5.2, z + .7, z + 4.9, 1); q(.2, .6, a + 8.2, a + 8.5, z - 14, z + 3, 1); q(0, 3.4, a + .8, a + 1.2, z - .5, z, 1); q(0, 3.4, a + 6.8, a + 7.2, z - .5, z, 1)
            y += R.uniform(38, 62)
    t.ob('jonli', [kul, qo, zang], .08); cu = bpy.data.curves.new('sim', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = .09; cu.bevel_resolution = 1; cu.materials.append(qo)
    def sim(a, b, os): sp = cu.splines.new('POLY'); n = 14; sp.points.add(n - 1); [setattr(sp.points[i], 'co', (*[a[k] + (b[k] - a[k]) * i / (n - 1) for k in (0, 1)], a[2] + (b[2] - a[2]) * i / (n - 1) - os * 4 * (i / (n - 1)) * (1 - i / (n - 1)), 1)) for i in range(n)]
    for i in range(int((Y1 + 40) / 46)):
        y = -30 + i * 46
        if R.random() < .75: y2 = y + R.uniform(-25, 25); z = R.uniform(74, 112); [sim((-bx + .5, y + d, zp + z - d), (bx - .5, y2 + d * 2, zp + z + R.uniform(-9, 9)), R.uniform(3, 7)) for d in (0, .8, 1.9)[:R.randint(1, 3)]]
        for s in (-1, 1): sim((s * (bx - .4), y, zp + 40.6), (s * (bx - .4), y + 46, zp + 40.6), 1.1); sim((s * (bx - .5), y, zp + 39.9), (s * (bx - .5), y + 46, zp + 40.2), 1.8)
    o = bpy.data.objects.new('sim', cu); bpy.context.scene.collection.objects.link(o)
def fonar(sc, J, M):
    ch = mt('fonar', (1, .70, .40), nur=28.); t = To(); u = To()
    for x, y, z in J:
        s = -1 if x > 0 else 1; t.q(x - .8, x + .8, y - .8, y + .8, z, z + 5, 0); t.q(x - .35, x + .35, y - .35, y + .35, z + 5, z + 52, 0); a, b = sorted((x, x + s * 9)); t.q(a, b, y - .25, y + .25, z + 51, z + 51.6, 0); a, b = sorted((x + s * 6.5, x + s * 11)); t.q(a, b, y - .9, y + .9, z + 50.8, z + 51.8, 0); u.q(a + .4, b - .4, y - .6, y + .6, z + 50.6, z + 50.8, 0)
        l = bpy.data.lights.new('fonar', 'AREA'); l.size = 4; l.energy = 17000; l.color = (1, .70, .42); l.spread = math.radians(150); o = bpy.data.objects.new('fonar', l); o.location = (x + s * 8.7, y, z + 50.2); sc.collection.objects.link(o); o.visible_camera = False
    t.ob('ustun', [M['rom']], .15); u.ob('fonar_', [ch], 0)
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; M = kocha(sc); w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.20, .27, .42, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
    c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; co.location = (-6, -40, 15); co.rotation_euler = (math.radians(91), 0, math.radians(-2)); c.lens = 32; c.clip_end = 5000; sc.render.engine = 'CYCLES'; sc.cycles.samples = 40; sc.view_settings.exposure = .5; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.render.resolution_x, sc.render.resolution_y = 960, 540; sc.render.filepath = '/tmp/kocha.png'; bpy.ops.render.render(write_still=True)
