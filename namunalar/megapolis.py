"""Protsedurali shahar: shahar(sid) -> har son boshqa shahar. 1 birlik = 1 m. Tashqi model yo'q, hammasi qoida."""
import bpy, math, numpy as np
from mathutils import Vector as V
MAT = ['gisht', 'tosh', 'beton', 'oq', 'oyna', 'dokon', 'tom', 'metall', 'yogoch', 'yolak', 'asfalt', 'chiziq', 'ot', 'soyabon', 'temir']
class Tor:                                              # bitta katta to'r: qutilar va aylana jismlar yig'iladi
    def __init__(s): s.v = []; s.f = []; s.m = []; s.uv = []; s.r = []; s.n = 0
    def quti(s, x0, y0, z0, x1, y1, z1, mat, rn=0., uv=None, tag=False):
        s.v.append(np.array([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], float)); n = s.n
        F = [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)] + ([(3, 2, 1, 0)] if tag else []); s.f += [tuple(n + i for i in f) for f in F]; k = len(F); s.m += [MAT.index(mat)] * k; s.r += [rn] * k
        if uv: bx, by, fl = uv; q = [[(0, 0), (bx, 0), (bx, fl), (0, fl)], [(bx, 0), (bx + by, 0), (bx + by, fl), (bx, fl)], [(50, 0), (50 + bx, 0), (50 + bx, fl), (50, fl)], [(90, 0), (90 + by, 0), (90 + by, fl), (90, fl)], [(0, 0)] * 4, [(0, 0)] * 4][:k]
        else: q = [[(0, 0), (1, 0), (1, 1), (0, 1)]] * k
        s.uv += [p for t in q for p in t]; s.n += 8
    def silindr(s, x, y, z0, z1, r0, r1, mat, rn=0., k=14):
        a = np.linspace(0, 2 * math.pi, k, endpoint=False); s.v.append(np.r_[np.c_[x + r0 * np.cos(a), y + r0 * np.sin(a), 0 * a + z0], np.c_[x + r1 * np.cos(a), y + r1 * np.sin(a), 0 * a + z1]]); n = s.n
        s.f += [(n + i, n + (i + 1) % k, n + k + (i + 1) % k, n + k + i) for i in range(k)] + [tuple(n + k + i for i in range(k))]; s.m += [MAT.index(mat)] * (k + 1); s.r += [rn] * (k + 1); s.uv += [(0, 0)] * (5 * k); s.n += 2 * k
    def yoz(s, nom, mats):
        me = bpy.data.meshes.new(nom); me.from_pydata(np.concatenate(s.v).tolist(), [], s.f); [me.materials.append(mats[k]) for k in MAT]; me.polygons.foreach_set('material_index', s.m); u = me.uv_layers.new(name='uv'); u.data.foreach_set('uv', np.array(s.uv, np.float32).ravel()); a = me.attributes.new('rn', 'FLOAT', 'FACE'); a.data.foreach_set('value', np.array(s.r, np.float32)); o = bpy.data.objects.new(nom, me); bpy.context.collection.objects.link(o); return o
class Mt:                                               # material yozuvchi, uzoqdagi narsaga havo tumani qo'shadi
    tuman = (.62, .70, .80); uzoq = 1500.
    def __init__(s, nom): s.m = bpy.data.materials.new(nom); s.m.use_nodes = True; s.t = s.m.node_tree; s.B = s.t.nodes['Principled BSDF']
    def N(s, tur, **k): n = s.t.nodes.new('ShaderNode' + tur); [setattr(n, a, b) for a, b in k.items()]; return n
    def L(s, a, b): s.t.links.new(a, b)
    def M(s, op, *x):
        q = s.N('Math', operation=op); [(s.L(w, q.inputs[i]) if hasattr(w, 'links') else setattr(q.inputs[i], 'default_value', w)) for i, w in enumerate(x)]; return q.outputs[0]
    def ar(s, f, a, b, tur='MIX'):
        q = s.N('Mix', data_type='RGBA', blend_type=tur); [(s.L(w, q.inputs[i]) if hasattr(w, 'links') else setattr(q.inputs[i], 'default_value', w if i == 0 else (*w, 1))) for i, w in ((0, f), (6, a), (7, b))]; return q.outputs[2]
    def rn(s): return s.N('Attribute', attribute_name='rn').outputs['Fac']
    def shov(s, sc, det=4, co=None): n = s.N('TexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; s.L(co or s.N('NewGeometry').outputs['Position'], n.inputs[0]); return n.outputs[0]
    def ranglar(s, f, cs):
        c = s.N('ValToRGB'); c.color_ramp.interpolation = 'CONSTANT'
        while len(c.color_ramp.elements) < len(cs): c.color_ramp.elements.new(.5)
        for i, q in enumerate(cs): c.color_ramp.elements[i].position = i / len(cs); c.color_ramp.elements[i].color = (*q, 1)
        s.L(f, c.inputs[0]); return c.outputs[0]
    def rang(s, c, rough=.8, metal=0.):
        (s.L(c, s.B.inputs['Base Color']) if hasattr(c, 'links') else setattr(s.B.inputs['Base Color'], 'default_value', (*c, 1))); (s.L(rough, s.B.inputs['Roughness']) if hasattr(rough, 'links') else setattr(s.B.inputs['Roughness'], 'default_value', rough)); s.B.inputs['Metallic'].default_value = metal; return s
    def bump(s, h, k=.3, d=.02): b = s.N('Bump'); b.inputs['Strength'].default_value = k; b.inputs['Distance'].default_value = d; s.L(h, b.inputs['Height']); s.L(b.outputs[0], s.B.inputs['Normal']); return s
    def tayyor(s):
        d = s.N('CameraData').outputs['View Distance']; f = s.M('MULTIPLY', s.M('SUBTRACT', 1., s.M('EXPONENT', s.M('MULTIPLY', d, -1 / s.uzoq))), .985); e = s.N('Emission'); e.inputs[0].default_value = (*s.tuman, 1); e.inputs[1].default_value = 1.; x = s.N('MixShader'); s.L(f, x.inputs[0]); s.L(s.B.outputs[0], x.inputs[1]); s.L(e.outputs[0], x.inputs[2]); lp = s.N('LightPath').outputs['Is Camera Ray']; y = s.N('MixShader'); s.L(lp, y.inputs[0]); s.L(s.B.outputs[0], y.inputs[1]); s.L(x.outputs[0], y.inputs[2]); s.L(y.outputs[0], s.t.nodes['Material Output'].inputs[0]); return s.m
def materiallar(R, kech):
    D = {}
    def devor(nom, cs, mayda, k=.25, gisht=False):
        m = Mt(nom); r = m.rn(); c = m.ranglar(r, cs); kir = m.shov(.12, 6); dona = m.shov(mayda, 3); c = m.ar(m.M('MULTIPLY', m.M('SUBTRACT', kir, .35), .9), c, (.13, .11, .095)); c = m.ar(.25, c, m.ar(dona, (.75, .75, .75), (1.2, 1.2, 1.2)), 'MULTIPLY')
        if gisht:
            g = m.N('NewGeometry').outputs['Position']; sp = m.N('SeparateXYZ'); m.L(g, sp.inputs[0]); cb = m.N('CombineXYZ'); m.L(m.M('ADD', sp.outputs[0], sp.outputs[1]), cb.inputs[0]); m.L(sp.outputs[2], cb.inputs[1]); b = m.N('TexBrick'); m.L(cb.outputs[0], b.inputs['Vector']); b.inputs['Scale'].default_value = 1.; b.inputs['Brick Width'].default_value = .42; b.inputs['Row Height'].default_value = .14; b.inputs['Mortar Size'].default_value = .012; m.L(c, b.inputs['Color1']); m.L(m.ar(.35, c, (.10, .04, .03)), b.inputs['Color2']); b.inputs['Mortar'].default_value = (.34, .31, .28, 1); c = b.outputs[0]
        D[nom] = m.rang(c, .85).bump(dona, k).tayyor()
    devor('gisht', [(.30, .095, .055), (.24, .075, .05), (.36, .15, .085), (.19, .10, .075), (.42, .24, .15)], 14, gisht=True)
    devor('tosh', [(.46, .40, .32), (.38, .34, .29), (.54, .48, .39), (.33, .30, .27)], 5); devor('beton', [(.36, .36, .35), (.28, .28, .28), (.44, .42, .39)], 4); devor('oq', [(.66, .63, .57), (.60, .53, .42), (.55, .57, .57), (.62, .48, .36)], 6)
    def shisha(nom, yoq, dokon):                        # har deraza alohida: parda, qorong'i xona yoki yoqilgan chiroq
        m = Mt(nom); u = m.N('UVMap', uv_map='uv').outputs[0]; sp = m.N('SeparateXYZ'); m.L(u, sp.inputs[0]); cb = m.N('CombineXYZ'); m.L(m.M('FLOOR', sp.outputs[0]), cb.inputs[0]); m.L(m.M('FLOOR', sp.outputs[1]), cb.inputs[1]); m.L(m.M('MULTIPLY', m.rn(), 977.), cb.inputs[2]); w = m.N('TexWhiteNoise', noise_dimensions='3D'); m.L(cb.outputs[0], w.inputs[0]); sc = m.N('SeparateColor'); m.L(w.outputs[1], sc.inputs[0]); a, b, c = sc.outputs[:3]; fy = m.M('FRACT', sp.outputs[1])
        parda = m.M('MULTIPLY', m.M('GREATER_THAN', a, .58), m.M('GREATER_THAN', fy, m.M('SUBTRACT', 1.05, m.M('MULTIPLY', b, .9)))); ich = m.ar(parda, (.018, .024, .030), m.ar(c, (.20, .18, .15), (.40, .39, .36))); m.rang(ich, .07); m.B.inputs['Specular IOR Level'].default_value = .9; m.B.inputs['Coat Weight'].default_value = .6; m.B.inputs['Coat Roughness'].default_value = .03
        q = m.M('LESS_THAN', c, yoq); m.L(m.ar(b, (1., .62, .30), (1., .82, .60)), m.B.inputs['Emission Color']); m.L(m.M('MULTIPLY', q, m.M('ADD', m.M('MULTIPLY', a, dokon), dokon * .35)), m.B.inputs['Emission Strength'])
        if nom == 'dokon':                              # vitrina: oyna ortida chuqurlikdagi javon va mollar, tepada chiroqlar (parallaks bilan)
            g = m.N('NewGeometry'); vm = lambda op, x, y: (lambda n: (m.L(x, n.inputs[0]), m.L(y, n.inputs[1]) if hasattr(y, 'links') else setattr(n.inputs[1], 'default_value', y), n)[-1])(m.N('VectorMath', operation=op)); I_, N_ = g.outputs['Incoming'], g.outputs['Normal']; T_ = vm('CROSS_PRODUCT', N_, (0, 0, 1)).outputs[0]; zz = m.N('SeparateXYZ'); m.L(I_, zz.inputs[0]); dn = m.M('MAXIMUM', vm('DOT_PRODUCT', I_, N_).outputs['Value'], .12); hx = m.M('DIVIDE', vm('DOT_PRODUCT', I_, T_).outputs['Value'], dn); hz = m.M('DIVIDE', zz.outputs[2], dn)
            px = vm('DOT_PRODUCT', g.outputs['Position'], T_).outputs['Value']; pz = m.N('SeparateXYZ'); m.L(g.outputs['Position'], pz.inputs[0]); pz = pz.outputs[2]
            def qat(ch, en, bo, zich, z1):               # chuqurligi ch metr qatlam: en x bo katakdagi mollar
                X = m.M('DIVIDE', m.M('SUBTRACT', px, m.M('MULTIPLY', hx, ch)), en); Z = m.M('DIVIDE', m.M('SUBTRACT', pz, m.M('MULTIPLY', hz, ch)), bo); cc = m.N('CombineXYZ'); m.L(m.M('FLOOR', X), cc.inputs[0]); m.L(m.M('FLOOR', Z), cc.inputs[1]); cc.inputs[2].default_value = ch; n = m.N('TexWhiteNoise', noise_dimensions='3D'); m.L(cc.outputs[0], n.inputs[0]); s3 = m.N('SeparateColor'); m.L(n.outputs[1], s3.inputs[0]); fx, fz = m.M('FRACT', X), m.M('FRACT', Z)
                bor = m.M('MULTIPLY', m.M('LESS_THAN', m.M('ABSOLUTE', m.M('SUBTRACT', fx, .5)), m.M('ADD', .22, m.M('MULTIPLY', s3.outputs[0], .24))), m.M('LESS_THAN', fz, m.M('ADD', .35, m.M('MULTIPLY', s3.outputs[1], .5)))); bor = m.M('MULTIPLY', bor, m.M('LESS_THAN', s3.outputs[2], zich)); bor = m.M('MULTIPLY', bor, m.M('LESS_THAN', m.M('MULTIPLY', m.M('FLOOR', Z), bo), z1)); return bor, s3.outputs[0], m.M('GREATER_THAN', fz, .93)
            dv = m.ar(m.M('DIVIDE', pz, 4.), (.16, .11, .07), (.62, .47, .31)); b1, r1, t1 = qat(2.6, .30, .46, .86, 2.4); rg = lambda r: m.ranglar(r, [(.42, .10, .07), (.70, .62, .50), (.08, .16, .26), (.55, .36, .12), (.14, .24, .15), (.75, .72, .68), (.10, .09, .09)])
            kitob = m.ar(b1, m.ar(m.M('MULTIPLY', t1, m.M('LESS_THAN', pz, 2.6)), dv, (.16, .10, .06)), rg(r1))
            tn = m.N('TexWhiteNoise', noise_dimensions='1D'); m.L(m.M('FLOOR', m.M('DIVIDE', px, 7.3)), tn.inputs['W']); tur = tn.outputs[0]      # do'kon turi: har 7 metrda boshqa
            oq = m.ar(m.M('DIVIDE', pz, 4.), (.34, .33, .31), (.74, .73, .70)); kiyim = m.ar(m.M('DIVIDE', pz, 4.), (.20, .17, .14), (.50, .45, .39))
            def ilgich(ch, en, tepa, uz, guruh, zich, old):       # ch metr chuqurdagi ilgich: kiyimlar tepadan osiladi, etagi har xil
                X = m.M('DIVIDE', m.M('SUBTRACT', px, m.M('MULTIPLY', hx, ch)), en); Z = m.M('SUBTRACT', m.M('SUBTRACT', pz, m.M('MULTIPLY', hz, ch)), .16); n = m.N('TexWhiteNoise', noise_dimensions='2D'); cc = m.N('CombineXYZ'); m.L(m.M('FLOOR', X), cc.inputs[0]); cc.inputs[1].default_value = ch; m.L(cc.outputs[0], n.inputs[0]); s3 = m.N('SeparateColor'); m.L(n.outputs[1], s3.inputs[0]); fx = m.M('ABSOLUTE', m.M('SUBTRACT', m.M('FRACT', X), .5)); T0 = m.M('SUBTRACT', tepa, Z)
                eni = m.M('MINIMUM', m.M('ADD', .10, m.M('MULTIPLY', T0, 1.9)), m.M('ADD', .33, m.M('MULTIPLY', T0, .09))) if old else .43
                g2 = m.N('TexWhiteNoise', noise_dimensions='1D'); m.L(m.M('ADD', m.M('FLOOR', m.M('DIVIDE', X, guruh)), ch * 7), g2.inputs['W']); bor = m.M('MULTIPLY', m.M('MULTIPLY', m.M('LESS_THAN', fx, eni), m.M('GREATER_THAN', T0, 0.)), m.M('MULTIPLY', m.M('LESS_THAN', T0, m.M('ADD', uz, m.M('MULTIPLY', s3.outputs[1], .42))), m.M('LESS_THAN', g2.outputs[0], zich)))
                rl = m.M('LESS_THAN', m.M('ABSOLUTE', m.M('ADD', T0, .05)), .016); soya = m.M('ADD', .62, m.M('MULTIPLY', m.M('SINE', m.M('MULTIPLY', X, 26. if old else 6.283)), .10 if old else .3)); return bor, s3.outputs[0], rl, soya
            KR = [(.05, .06, .10), (.58, .54, .47), (.26, .06, .07), (.17, .22, .17), (.66, .64, .61), (.09, .09, .10), (.34, .25, .15), (.12, .20, .34)]
            for ch, en, tepa, uz, gu, zi, old in ((1.7, .15, 1.72, .80, 11, .85, 0), (.75, .62, 1.66, .62, 2, .5, 1)):
                b_, r_, rl_, so_ = ilgich(ch, en, tepa, uz, gu, zi, old); rk = m.ranglar(r_, KR); mx = m.N('Mix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = 1.; gc = m.N('CombineColor'); [m.L(so_, gc.inputs[t_]) for t_ in range(3)]; ci = [x for x in mx.inputs if x.type == 'RGBA']; m.L(rk, ci[0]); m.L(gc.outputs[0], ci[1]); kiyim = m.ar(b_, m.ar(rl_, kiyim, (.06, .06, .06)), next(x for x in mx.outputs if x.type == 'RGBA'))
            qf = m.ar(m.M('DIVIDE', pz, 4.), (.09, .05, .03), (.34, .20, .11)); b5, r5, _ = qat(2.4, 1.15, .98, .75, .9); kafe = m.ar(b5, qf, m.ranglar(r5, [(.12, .07, .04), (.20, .12, .07), (.05, .06, .06)]))
            Xl = m.M('DIVIDE', m.M('SUBTRACT', px, m.M('MULTIPLY', hx, 1.3)), 1.4); Zl = m.M('SUBTRACT', m.M('SUBTRACT', pz, m.M('MULTIPLY', hz, 1.3)), 2.55); lm = m.M('ADD', m.M('POWER', m.M('MULTIPLY', m.M('SUBTRACT', m.M('FRACT', Xl), .5), 1.4), 2.), m.M('POWER', Zl, 2.)); kafe = m.ar(m.M('LESS_THAN', lm, .022), kafe, (6., 3.6, 1.6))
            b6, r6, t6 = qat(2.0, .19, .36, .97, 2.2); oziq = m.ar(b6, m.ar(m.M('MULTIPLY', t6, m.M('LESS_THAN', pz, 2.5)), oq, (.52, .52, .52)), m.ranglar(r6, [(.52, .07, .05), (.60, .42, .05), (.10, .30, .08), (.70, .68, .62), (.62, .24, .04), (.05, .16, .34), (.34, .36, .10)]))
            col = m.ar(m.M('GREATER_THAN', tur, .25), kitob, kiyim); col = m.ar(m.M('GREATER_THAN', tur, .52), col, kafe); col = m.ar(m.M('GREATER_THAN', tur, .78), col, oziq); m.L(col, m.B.inputs['Emission Color']); m.L(m.M('MULTIPLY', m.M('ADD', m.M('MULTIPLY', a, .5), .75), (1.1 if kech else .55)), m.B.inputs['Emission Strength'])
        D[nom] = m.tayyor()
    shisha('oyna', .20 if kech else .03, 1.5 if kech else 1.); shisha('dokon', .85 if kech else .5, 3.2 if kech else 1.6)
    m = Mt('tom'); D['tom'] = m.rang(m.ar(m.shov(.25, 6), m.ranglar(m.rn(), [(.07, .07, .07), (.15, .14, .135), (.21, .19, .17), (.10, .085, .08)]), (.16, .15, .14)), .95).tayyor()
    for nom, c, r, me in (('metall', (.42, .43, .44), .45, .8), ('temir', (.045, .05, .05), .5, .6), ('chiziq', (.62, .60, .55), .7, 0)): D[nom] = Mt(nom).rang(c, r, me).tayyor()
    m = Mt('yogoch'); D['yogoch'] = m.rang(m.ar(m.shov(2.), (.20, .11, .06), (.32, .20, .12)), .85).tayyor(); m = Mt('soyabon'); D['soyabon'] = m.rang(m.ranglar(m.rn(), [(.30, .03, .03), (.03, .14, .08), (.04, .08, .22), (.50, .42, .30), (.36, .15, .03)]), .8).tayyor()
    m = Mt('yolak'); p = m.N('NewGeometry').outputs['Position']; b = m.N('TexBrick'); b.offset = 0; m.L(p, b.inputs['Vector']); b.inputs['Scale'].default_value = 1.; b.inputs['Brick Width'].default_value = 1.6; b.inputs['Row Height'].default_value = 1.6; b.inputs['Mortar Size'].default_value = .02; b.inputs['Color1'].default_value = (.36, .35, .33, 1); b.inputs['Color2'].default_value = (.30, .295, .285, 1); b.inputs['Mortar'].default_value = (.14, .14, .13, 1); D['yolak'] = m.rang(m.ar(m.M('MULTIPLY', m.shov(.4, 6), .6), b.outputs[0], (.20, .19, .18)), .9).tayyor()
    m = Mt('asfalt'); k = m.shov(.09, 7); D['asfalt'] = m.rang(m.ar(k, (.035, .036, .038), (.105, .102, .098)), m.M('ADD', .45, m.M('MULTIPLY', k, .6))).bump(m.shov(30, 2), .2, .01).tayyor()
    m = Mt('ot'); D['ot'] = m.rang(m.ar(m.shov(.6, 7), (.035, .075, .018), (.13, .17, .05)), .95).tayyor(); return D
def bino(T, R, x0, y0, x1, y1, H, tur):                 # bitta bino: shisha o'zak ustiga ustun va qavat belbog'lari, tepada karniz va tom buyumlari
    rn = float(R.random()); w, d = x1 - x0, y1 - y0; qb = float(R.choice([3.1, 3.4, 3.8])); mt = {'gisht': 'gisht', 'tosh': 'tosh', 'beton': 'beton', 'oq': 'oq', 'shisha': 'metall'}[tur]; z = 0.; bol = [(0., H)]
    if H > 60 and tur != 'shisha' and R.random() < .8: a = R.uniform(.45, .65); b = R.uniform(.75, .9); bol = [(0., a), (.11, b), (.22, 1.)]
    elif H > 60: bol = [(0., R.uniform(.12, .3)), (.10, 1.)]
    else: bol = [(0., 1.)]
    T.quti(x0, y0, 0, x1, y1, .5, 'tosh', rn)
    for bi, (sh, hz) in enumerate(bol):
        sx, sy = w * sh, d * sh; X0, X1, Y0, Y1 = x0 + sx, x1 - sx, y0 + sy, y1 - sy; W, Dd = X1 - X0, Y1 - Y0; nf = max(1, int(round((H * hz - z) / qb))); z1 = z + nf * qb; bw = R.uniform(1.3, 1.7) if tur == 'shisha' else R.uniform(2.3, 3.3); nx, ny = max(2, int(W / bw)), max(2, int(Dd / bw)); ch = .12 if tur == 'shisha' else .32
        T.quti(X0 + ch, Y0 + ch, z, X1 - ch, Y1 - ch, z1, 'oyna', rn, (nx, ny, nf))
        if bi == 0: T.quti(X0 + ch - .02, Y0 + ch - .02, .5, X1 - ch + .02, Y1 - ch + .02, qb * .98, 'dokon', rn, (max(1, nx // 2), max(1, ny // 2), 1))
        en = .10 if tur == 'shisha' else R.uniform(.45, .62) * W / nx; bh = .38 if tur == 'shisha' else R.uniform(.95, 1.35)
        for f in range(nf + 1):                         # qavat belbog'i
            q = z + f * qb; a, b = (q - bh * .55, q + bh * .45); a = max(a, z); b = min(b, z1 + .05); T.quti(X0 + .03, Y0 + .03, a, X1 - .03, Y1 - .03, b, mt, rn) if f else None
        pz = z if bi or tur != 'gisht' else z
        for i in range(nx + 1):
            c = X0 + W * i / nx; a, b = max(X0, c - en / 2), min(X1, c + en / 2)
            if bi == 0 and 0 < i < nx and i % 2: pp = qb
            else: pp = z
            T.quti(a, Y0, pp, b, Y0 + ch + .1, z1, mt, rn); T.quti(a, Y1 - ch - .1, pp, b, Y1, z1, mt, rn)
        for i in range(ny + 1):
            c = Y0 + Dd * i / ny; a, b = max(Y0, c - en / 2), min(Y1, c + en / 2); pp = qb if bi == 0 and 0 < i < ny and i % 2 else z; a, b = max(a, Y0 + .015), min(b, Y1 - .015); T.quti(X0 - .012, a, pp, X0 + ch + .1, b, z1 - .01, mt, rn); T.quti(X1 - ch - .1, a, pp, X1 + .012, b, z1 - .01, mt, rn)
        k = .12 if tur == 'shisha' else R.uniform(.25, .6); T.quti(X0 - k, Y0 - k, z1 - .1, X1 + k, Y1 + k, z1 + .35, mt, rn, tag=True); T.quti(X0, Y0, z1 + .35, X1, Y1, z1 + .4, 'tom', float(R.random()))
        for a, b, c, e in ((X0 - .02, Y0 - .02, X1 + .02, Y0 + .3), (X0 - .02, Y1 - .3, X1 + .02, Y1 + .02), (X0 - .01, Y0 + .3, X0 + .3, Y1 - .3), (X1 - .3, Y0 + .3, X1 + .01, Y1 - .3)): T.quti(a, b, z1 + .3, c, e, z1 + 1.25, mt, rn)
        z = z1 + .4
    if tur != 'shisha' and R.random() < .55:            # do'kon soyabonlari
        s_ = float(R.random()); [T.quti(x0 + 1 + i * 5.2, y0 - 1.5, 2.7, x0 + 4.9 + i * 5.2, y0 + .1, 3.05, 'soyabon', s_, tag=True) for i in range(int((w - 1) / 5.2))]; [T.quti(x0 - 1.5, y0 + 1 + i * 5.2, 2.7, x0 + .1, y0 + 4.9 + i * 5.2, 3.05, 'soyabon', s_, tag=True) for i in range(int((d - 1) / 5.2))]
    J = lambda s_: (R.uniform(X0 + 1.2, max(X0 + 1.3, X1 - 1.2 - s_)), R.uniform(Y0 + 1.2, max(Y0 + 1.3, Y1 - 1.2 - s_)))
    a, b = J(4); T.quti(a, b, z, a + 3.6, b + 4.4, z + 2.9, mt, rn); T.quti(a - .15, b - .15, z + 2.9, a + 3.75, b + 4.55, z + 3.1, 'tom', rn)
    for _ in range(int(W * Dd / 70) + 1): a, b = J(2.4); s_ = R.uniform(1.2, 2.4); T.quti(a, b, z + .3, a + s_, b + s_ * .8, z + .3 + R.uniform(.8, 1.7), 'metall', rn)
    if tur in ('gisht', 'tosh') and H < 70 and R.random() < .45:   # suv minorasi
        a, b = J(3.6); a += 1.8; b += 1.8; [T.silindr(a + u, b + v, z, z + 3., .1, .1, 'temir', k=6) for u in (-1.1, 1.1) for v in (-1.1, 1.1)]; T.silindr(a, b, z + 3., z + 6.2, 1.75, 1.7, 'yogoch'); T.silindr(a, b, z + 6.2, z + 7.5, 1.9, .1, 'tom')
    if H > 110: c, e = (X0 + X1) / 2, (Y0 + Y1) / 2; T.silindr(c, e, z, z + R.uniform(12, 30), .5, .08, 'metall', k=8)
def bol(R, x0, y0, x1, y1, mn, mx):                     # kvartalni uchastkalarga bo'lish
    w, d = x1 - x0, y1 - y0
    if w <= mx and d <= mx: return [(x0, y0, x1, y1)]
    t = R.uniform(.38, .62)
    if w > d: m = x0 + w * t; return bol(R, x0, y0, m, y1, mn, mx) + bol(R, m, y0, x1, y1, mn, mx)
    m = y0 + d * t; return bol(R, x0, y0, x1, m, mn, mx) + bol(R, x0, m, x1, y1, mn, mx)
def kamay(me, k):                                   # mayda to'rda yasalgan shaklni qirrasini saqlab siyraklashtirish
    o = bpy.data.objects.new('kamay', me); bpy.context.collection.objects.link(o); d = o.modifiers.new('d', 'DECIMATE'); d.ratio = k; q = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); bpy.data.meshes.remove(me); q.shade_smooth(); return q
def daraxt(R, i, ran):                                  # daraxt: shoxlar rekursiv, barglar yaproqcha yuzalar
    v = []; f = []; mi = []; uc = []
    def shox(p, d, L_, r, lv):
        q = p + d * L_; a = np.cross(d, [0, .3, 1.]); a /= np.linalg.norm(a) + 1e-9; b = np.cross(d, a); n = len(v)
        for c, rr in ((p, r), (q, r * .66)): v.extend([c + rr * (math.cos(t) * a + math.sin(t) * b) for t in np.linspace(0, 2 * math.pi, 5, endpoint=False)])
        f.extend([(n + j, n + (j + 1) % 5, n + 5 + (j + 1) % 5, n + 5 + j) for j in range(5)]); mi.extend([0] * 5)
        if lv == 0: uc.append(q); return
        for _ in range(3 if lv < 3 else 4): e = d + R.normal(0, .55, 3) + np.array([0, 0, .15]); shox(q, e / np.linalg.norm(e), L_ * R.uniform(.62, .82), r * .6, lv - 1)
    shox(np.zeros(3), np.array([0, 0, 1.]), 2.3, .16, 3)
    for c in uc:
        for _ in range(150):                        # yaproq: uchli, o'rta tomiri bo'ylab buklangan
            p = c + R.normal(0, .43, 3); a = R.normal(0, 1, 3); a[2] -= .5; a /= np.linalg.norm(a); b = np.cross(a, R.normal(0, 1, 3)); b /= np.linalg.norm(b); h = np.cross(a, b); s_ = R.uniform(.045, .085); w_ = s_ * .52; n = len(v)
            v.extend([p - a * s_, p + a * s_ * 1.15 - h * s_ * .25, p - a * s_ * .35 + b * w_ + h * s_ * .22, p + a * s_ * .35 + b * w_ * .8 + h * s_ * .16, p - a * s_ * .35 - b * w_ + h * s_ * .22, p + a * s_ * .35 - b * w_ * .8 + h * s_ * .16]); f.extend([(n, n + 2, n + 3, n + 1), (n, n + 1, n + 5, n + 4)]); mi.extend([1, 1])
    me = bpy.data.meshes.new(f'daraxt{i}'); me.from_pydata([tuple(q) for q in v], [], f); m = Mt('poya'); me.materials.append(m.rang((.09, .065, .045), .9).tayyor()); m = Mt('barg'); oi = m.N('ObjectInfo').outputs['Random']; m.rang(m.ar(m.shov(1.2, 2), m.ranglar(oi, ran), (.10, .13, .03)), .6); m.B.inputs['Transmission Weight'].default_value = 0; m.B.inputs['Subsurface Weight'].default_value = 0; me.materials.append(m.tayyor()); me.polygons.foreach_set('material_index', mi); return me
def mashina(i, rang):
    pr = [(-2.2, .45), (-2.25, .85), (-1.55, 1.0), (-.95, 1.45), (.75, 1.5), (1.45, 1.05), (2.15, .92), (2.25, .5), (2.1, .3), (-2.1, .3)]; v = []; f = []; mi = []; k = len(pr)
    for y, ic in ((-.88, 0), (-.80, 1), (.80, 1), (.88, 0)): v += [(x, y * (.84 if z > 1.2 else 1.), z + (.03 if ic else 0)) for x, z in pr]
    for a in range(3): f += [(a * k + j, a * k + (j + 1) % k, (a + 1) * k + (j + 1) % k, (a + 1) * k + j) for j in range(k)]; mi += [1 if j in (2, 4) and a == 1 else 0 for j in range(k)]
    f += [tuple(range(k))[::-1], tuple(range(3 * k, 4 * k))]; mi += [0, 0]
    for y in (-.895, .895): n = len(v); s_ = .845 / .88; v += [(-1.35, y * .96, 1.02), (-.90, y * .88, 1.38), (.68, y * .88, 1.42), (1.2, y * .96, 1.06)]; f.append((n, n + 1, n + 2, n + 3)); mi.append(1)
    for x in (-1.4, 1.4):
        for y in (-.8, .8): n = len(v); t = np.linspace(0, 2 * math.pi, 14, endpoint=False); v += [(x + .34 * math.cos(q), y - .13, .34 + .34 * math.sin(q)) for q in t] + [(x + .34 * math.cos(q), y + .13, .34 + .34 * math.sin(q)) for q in t]; f += [(n + j, n + (j + 1) % 14, n + 14 + (j + 1) % 14, n + 14 + j) for j in range(14)] + [tuple(range(n, n + 14)), tuple(range(n + 14, n + 28))]; mi += [2] * 16
    for x, mt in ((2.26, 3), (-2.27, 4)):
        for y in (-.62, .62): n = len(v); v += [(x, y - .2, .66), (x, y + .2, .66), (x, y + .2, .80), (x, y - .2, .80)]; f.append((n, n + 1, n + 2, n + 3)); mi.append(mt)
    me = bpy.data.meshes.new(f'mashina{i}'); me.from_pydata(v, [], f); a = Mt('boyoq').rang(rang, .3, .2); a.B.inputs['Coat Weight'].default_value = 1.; me.materials.append(a.tayyor()); me.materials.append(Mt('moyna').rang((.012, .015, .018), .05).tayyor()); me.materials.append(Mt('shina').rang((.015, .015, .015), .9).tayyor())
    for c, e in (((1, .85, .6), 6), ((1, .03, .01), 3)): q = Mt('chiroq').rang(c, .3); q.B.inputs['Emission Color'].default_value = (*c, 1); q.B.inputs['Emission Strength'].default_value = e; me.materials.append(q.tayyor())
    me.polygons.foreach_set('material_index', mi); me.validate(); return me
def shahar(sid, olcham=9, vaqt=None, joy=0.):
    R = np.random.default_rng(sid); kech = (R.random() < .4) if vaqt is None else vaqt == 'kech'; Mt.tuman = (.60, .40, .29) if kech else tuple(np.array([(.60, .70, .82), (.74, .71, .66)][R.integers(2)]) * R.uniform(.9, 1.05)); Mt.uzoq = R.uniform(1900, 2800) if kech else R.uniform(2200, 4200); D = materiallar(R, kech); T = Tor(); C = bpy.context.collection; eski = {q.name for q in C.objects}
    def oq():                                           # kvartal va ko'cha kengliklari
        p = [0.]; k = []; bl = []; o = olcham // 2
        for i in range(olcham): kv = R.uniform(48, 92); bl.append((p[-1], p[-1] + kv)); ko = 30. if i == o else R.uniform(13, 19); k.append((p[-1] + kv, p[-1] + kv + ko)); p.append(p[-1] + kv + ko)
        s_ = (k[o][0] + k[o][1]) / 2; return [(a - s_, b - s_) for a, b in bl], [(a - s_, b - s_) for a, b in k]
    BX, KX = oq(); BY, KY = oq(); mx = np.array([R.uniform(-160, 160), R.uniform(60, 260)]); yoy = R.uniform(120, 230); bal = R.uniform(90, 230); ulush = R.dirichlet(np.array([3, 2.5, 1.6, 2, 1.6]) * R.uniform(.4, 2., 5)); tur = ['gisht', 'tosh', 'beton', 'oq', 'shisha']; bogl = {(int(R.integers(1, olcham - 1)), int(R.integers(olcham // 2 + 1, olcham - 1))) for _ in range(int(R.integers(1, 4)))}; past = R.uniform(14, 26); X0, X1, Y0, Y1 = BX[0][0], KX[-1][1], BY[0][0], KY[-1][1]
    T.quti(X0 - 7000, Y0 - 7000, -.6, X1 + 7000, Y1 + 8000, 0, 'asfalt'); dar = []; nb = 0
    for i, (a, b) in enumerate(BX):
        for j, (c, e) in enumerate(BY):
            T.quti(a, c, 0, b, e, .16, 'yolak'); yl = 3.4
            if (i, j) in bogl:
                T.quti(a + yl, c + yl, 0, b - yl, e - yl, .24, 'ot'); dar += [(R.uniform(a + 5, b - 5), R.uniform(c + 5, e - 5), .2, R.uniform(1., 1.7)) for _ in range(int((b - a) * (e - c) / 55))]; q = (a + b) / 2; T.quti(q - 1.6, c + yl, 0, q + 1.6, e - yl, .27, 'yolak'); q = (c + e) / 2; T.quti(a + yl, q - 1.6, 0, b - yl, q + 1.6, .27, 'yolak'); T.silindr((a + b) / 2, q, .2, .8, 6, 6, 'tosh', .2, 36); T.silindr((a + b) / 2, q, .2, 3.2, .7, .4, 'tosh', .2)
            else:
                for x0, y0, x1, y1 in bol(R, a + yl, c + yl, b - yl, e - yl, 14, 30):
                    dd = np.hypot((x0 + x1) / 2 - mx[0], (y0 + y1) / 2 - mx[1]); H = past * R.uniform(.7, 1.5) + bal * math.exp(-(dd / yoy) ** 2) * R.beta(1.6, 1.8); p = ulush.copy(); p[4] *= 3 if H > 70 else .35; p[0] *= .15 if H > 70 else 1.4; bino(T, R, x0, y0, x1 - R.choice([0, 0, 0, 1.5]), y1, H, tur[R.choice(5, p=p / p.sum())]); nb += 1
            for x in np.arange(a + 6, b - 4, R.uniform(9, 13)): dar += [(x, q, .16, R.uniform(.75, 1.15)) for q in (c + .9, e - .9) if R.random() < .75]
            for y in np.arange(c + 6, e - 4, R.uniform(9, 13)): dar += [(q, y, .16, R.uniform(.75, 1.15)) for q in (a + .9, b - .9) if R.random() < .75]
            for x, y, s_ in [(a + .5, y, -1) for y in np.arange(c + 10, e, 26)] + [(b - .5, y, 1) for y in np.arange(c + 10, e, 26)]: T.silindr(x, y, .1, 7.5, .09, .06, 'temir', k=6); T.quti(min(x, x + s_ * 2.), y - .08, 7.4, max(x, x + s_ * 2.), y + .08, 7.55, 'temir', tag=True); T.quti(x + s_ * 1.5 - .3, y - .15, 7.28, x + s_ * 1.5 + .3, y + .15, 7.4, 'chiziq', tag=True)
    M_ = []
    for ox, KK, (l0, l1), BB in ((0, KX, (Y0, Y1), KY), (1, KY, (X0, X1), KX)):     # yo'l chiziqlari, o'tish joyi, mashinalar
        def qy(u0, w0, u1, w1, z=.012): T.quti(*((u0, w0) if ox == 0 else (w0, u0)), 0, *((u1, w1) if ox == 0 else (w1, u1)), z, 'chiziq')
        for a, b in KK:
            en = b - a; n = 2 if en > 25 else 1; o = (a + b) / 2; bosh = lambda w, z_=7: any(k0 - z_ < w < k1 + z_ for k0, k1 in BB)
            for w in np.arange(l0, l1, 7.):
                if not bosh(w): [qy(o + s_ * 3.5 * k - .07, w, o + s_ * 3.5 * k + .07, w + 3) for s_ in (-1, 1) for k in range(1, n + 1)]
                if not bosh(w, 4): qy(o - .22, w, o - .1, w + 7); qy(o + .1, w, o + .22, w + 7)
            for k0, k1 in BB: [qy(u, k0 - 4.2, u + .5, k0 - 1.2, .017) or qy(u, k1 + 1.2, u + .5, k1 + 4.2, .017) for u in np.arange(a + .8, b - .8, 1.1)]
            for s_ in (-1, 1):
                for k in range(n):
                    w = l0 + R.uniform(0, 20)
                    while w < l1: (not bosh(w, 6) or R.random() < .25) and M_.append((ox, o + s_ * (1.9 + 3.5 * k), w, s_, ox == 0 and en > 25)); w += R.exponential(26 if en > 25 else 45) + 7
                w = l0
                while w < l1: R.random() < .62 and not bosh(w, 9) and M_.append((ox, o + s_ * (en / 2 - 1.15), w, s_, None)); w += 6.1
    o = T.yoz('shahar', D); import avto; me = [kamay(avto.mashina(Mt, i, c, .015), .24) for i, c in enumerate([(.55, .55, .55), (.02, .02, .022), (.62, .62, .60), (.20, .015, .015), (.03, .07, .18), (.12, .12, .13), (.60, .34, .02)])]
    me0 = []                                            # turgan mashina: chiroqlari o'chiq
    for q in me:
        q = q.copy(); me0.append(q)
        for k in (3, 4):
            mm = q.materials[k].copy(); q.materials[k] = mm; bs = mm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; [mm.node_tree.links.remove(l) for l in list(bs.links)]; bs.default_value = 0.
    for ox, u, w, s_, yur in M_: q = bpy.data.objects.new('m', (me0 if yur is None else me)[R.choice(7, p=[.18, .2, .2, .08, .09, .13, .12])]); q.location = (u, w, 0) if ox == 0 else (w, u, 0); q.rotation_euler[2] = (math.pi / 2 * (1 if s_ > 0 else -1)) if ox == 0 else (0 if s_ < 0 else math.pi); q['yur'] = float(s_) if yur else 0.; C.objects.link(q)
    import svetofor; svetofor.qoy(Mt, C, KX, KY)
    kuz = R.random() < .3; ran = [(.30, .13, .02), (.36, .20, .03), (.14, .14, .03), (.26, .07, .02)] if kuz else [(.045, .10, .02), (.07, .13, .025), (.035, .08, .025)]; tm = [daraxt(R, i, ran) for i in range(4)]
    for x, y, z, k in dar: q = bpy.data.objects.new('d', tm[R.integers(4)]); q.location = (x, y, z); q.scale = (k, k, k * R.uniform(.9, 1.2)); q.rotation_euler[2] = R.uniform(0, 6.3); C.objects.link(q)
    if joy:
        for q in C.objects:
            if q.name not in eski: q.location.x += joy
    print('SHAHAR', sid, 'bino', nb, 'daraxt', len(dar), 'mashina', len(M_), 'yuza', len(T.f), 'kech' if kech else 'kunduz'); return dict(tuman=Mt.tuman, R=R, kech=kech, KX=KX, KY=KY, Y0=Y0, Y1=Y1, X0=X0, X1=X1)
def osmon(S, en=960, bo=540, nam=32):
    sc = bpy.context.scene; R = S['R']; sc.render.engine = 'CYCLES'; sc.cycles.samples = nam; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5; sc.render.resolution_x, sc.render.resolution_y = en, bo; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree; k = t.nodes.new('ShaderNodeTexSky'); el = math.radians(R.uniform(3.5, 6) if S['kech'] else R.uniform(24, 46)); az = R.choice([-1, 1]) * R.uniform(.8, 1.9)
    for a, b in (('sun_disc', False), ('sun_elevation', el), ('sun_rotation', az)): hasattr(k, a) and setattr(k, a, b)
    bg = t.nodes['Background']; t.links.new(k.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .16 if S['kech'] else .11; l = bpy.data.lights.new('quyosh', 'SUN'); l.energy = 3.2 if S['kech'] else 4.2; l.angle = .01; l.color = (1, .60, .34) if S['kech'] else (1, .93, .82); q = bpy.data.objects.new('quyosh', l); bpy.context.collection.objects.link(q); q.rotation_euler = V((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))).to_track_quat('Z', 'Y').to_euler(); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .25
    b2 = t.nodes.new('ShaderNodeBackground'); b2.name = 'Ufq'; b2.inputs[0].default_value = (*S['tuman'], 1); g = t.nodes.new('ShaderNodeNewGeometry'); sp = t.nodes.new('ShaderNodeSeparateXYZ'); mr = t.nodes.new('ShaderNodeMapRange'); mr.interpolation_type = 'SMOOTHSTEP'; t.links.new(g.outputs['Incoming'], sp.inputs[0]); t.links.new(sp.outputs[2], mr.inputs[0]); mr.inputs[1].default_value = -.09; mr.inputs[2].default_value = -.004; ms = t.nodes.new('ShaderNodeMixShader'); t.links.new(mr.outputs[0], ms.inputs[0]); t.links.new(bg.outputs[0], ms.inputs[1]); t.links.new(b2.outputs[0], ms.inputs[2]); t.links.new(ms.outputs[0], t.nodes['World Output'].inputs[0])      # ufqda osmon tumanga silliq ulanadi
    c = bpy.data.cameras.new('k'); o = bpy.data.objects.new('k', c); bpy.context.collection.objects.link(o); sc.camera = o; c.lens = 30; c.clip_end = 9000; S.update(el=el, az=az); return sc, o
