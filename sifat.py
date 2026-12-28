"""Professional pardoz: tola-tola soch, qosh, kiprik, teri g'ovagi, qatlamli ko'z, mato to'qimasi, HDRI yorug'lik, fokus.
O = tana.odam(...) yoki yuz.qahramon(...) dan keyin: sifat.pardoz(O, soch=...)"""
import bpy, bmesh, math, os, numpy as np, yuz
from mathutils import Vector as V, Matrix as M
PI = math.pi; sm = yuz.sm
def tolalar(nom, P, R, mat, ota=None):            # P: (tola, nuqta, 3), R: (nuqta,) yoki (tola, nuqta); Cycles haqiqiy soch sifatida chizadi
    n, k = P.shape[:2]; c = bpy.data.hair_curves.new(nom); c.add_curves([k] * n); c.position_data.foreach_set('vector', P.astype(np.float32).ravel()); a = c.attributes.get('radius') or c.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', np.broadcast_to(R, (n, k)).astype(np.float32).ravel()); o = bpy.data.objects.new(nom, c); bpy.context.collection.objects.link(o); c.materials.append(mat)
    if ota: o.parent = ota.parent; o.parent_type = ota.parent_type; o.parent_bone = ota.parent_bone; o.matrix_parent_inverse = ota.matrix_parent_inverse.copy(); o.matrix_basis = ota.matrix_basis.copy()
    return o
def soch_mat(melanin=.92, qizil=.35, nom='soch_tola'):
    m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; t.nodes.remove(t.nodes['Principled BSDF']); h = t.nodes.new('ShaderNodeBsdfHairPrincipled'); h.model = 'CHIANG'; h.parametrization = 'MELANIN'
    for k, v in (('Melanin', melanin), ('Melanin Redness', qizil), ('Roughness', .36), ('Radial Roughness', .48), ('Coat', .0), ('Random Color', .25), ('Random Roughness', .2)): h.inputs[k].default_value = v
    i = t.nodes.new('ShaderNodeHairInfo'); t.links.new(i.outputs['Random'], h.inputs['Random']); t.links.new(h.outputs[0], t.nodes['Material Output'].inputs[0]); return m
def sochlar(O, m, soni=420, uz=1., sid=0):
    rng = np.random.default_rng(sid); L = []; K = 18
    for yo, rad, up in yuz.TUT:
        T = np.gradient(yo, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); S = np.cross(T, up); S /= np.linalg.norm(S, axis=1, keepdims=True) + 1e-9; U = np.cross(S, T); t = np.linspace(0, 1, len(yo)); q = np.sqrt(rng.random(soni)); a = rng.uniform(0, 2 * PI, soni); lo = rng.integers(0, 4, soni) * PI / 2 + .4; x, y = q * np.cos(a), q * np.sin(a)
        x = x * .72 + .28 * np.cos(lo); y = y * .72 + .28 * np.sin(lo)              # tutam ichida mayda tutamchalar
        oxir = np.clip(1.08 - rng.gamma(2., .085, soni), .45, 1.08); u = np.linspace(0, 1, K)[None] * oxir[:, None]; f = lambda A: np.stack([np.interp(u, t, A[:, i]) for i in range(3)], -1); r = np.interp(u, t, np.maximum(rad, rad.max() * .30 * t ** 2 * (1 - .75 * t ** 3))) * 1.06
        fz = rng.uniform(0, 6.3, (soni, 1)); ch = u ** 2 * .012 * rng.normal(0, 1, (soni, 1)); P = f(yo) + f(S) * (r * x[:, None] + .006 * np.sin(u * 9 + fz) + ch)[..., None] + f(U) * (r * y[:, None] * .62 + .005 * np.sin(u * 7 + fz * 2) + np.abs(ch) * .5)[..., None]
        L.append(P)
        e = max(3, soni // 45); s = rng.integers(0, soni, e); Q = P[s] + (u[s] ** 2)[..., None] * rng.normal(0, .045, (e, 1, 3)); L.append(Q)   # chiqib turgan yakka tolalar
    P = np.concatenate(L); R = .0021 * np.concatenate([np.linspace(1, .9, K - 7), np.linspace(.85, .08, 7)]); o = tolalar('sochlar', P, R, m, O['soch']); O['soch'].hide_render = True; O['soch'].hide_viewport = True; return o
def mayin_tuk(O, m, soni=20000, sid=3):            # yuzdagi mayin tuklar: yon yorug'likda chetini yumshatadi
    rng = np.random.default_rng(sid); B = yuz.OXIR['B']; F = np.array(yuz.OXIR['F']); c = B[F].mean(1); g = (c[:, 1] < .5) & (c[:, 2] < .75) & (c[:, 2] > -1.05); e = np.minimum(np.hypot((np.abs(c[:, 0]) - yuz.EX) / .33, (c[:, 2] - yuz.EZ) / .27), np.hypot(c[:, 0] / .32, (c[:, 2] - yuz.MZ) / .16)); g &= e > 1; F = F[g]; A = np.linalg.norm(np.cross(B[F[:, 1]] - B[F[:, 0]], B[F[:, 3]] - B[F[:, 0]]), axis=1); i = rng.choice(len(F), soni, p=A / A.sum()); u, v = rng.random((2, soni, 1)); f = F[i]; p = (B[f[:, 0]] * (1 - u) + B[f[:, 1]] * u) * (1 - v) + (B[f[:, 3]] * (1 - u) + B[f[:, 2]] * u) * v; n = np.cross(B[f[:, 1]] - B[f[:, 0]], B[f[:, 3]] - B[f[:, 0]]); n /= np.linalg.norm(n, axis=1, keepdims=True); n *= np.sign((n * p).sum(1, keepdims=True)); d = n * .45 + np.array([0, 0, -1.]) * .8 + np.sign(p[:, :1]) * [[.35, .3, 0]] + rng.normal(0, .18, (soni, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); l = rng.uniform(.005, .012, (soni, 1)); s = np.linspace(0, 1, 4)[None, :, None]
    return tolalar('mayin_tuk', p[:, None] - n[:, None] * .002 + d[:, None] * l[:, None] * s - np.array([0, 0, .35]) * l[:, None] * s ** 2, .00022 * np.array([1, .8, .5, .1]), m, O['bosh'])
def qosh_kiprik(O, m, sid=1):
    rng = np.random.default_rng(sid); r = yuz.OXIR; L = []; sirt = r['fy']; n4 = lambda p, d, l, w: _tuk(p, d, l, w)
    for s in (1, -1):                              # qosh: ichkarida tik, tashqariga yotiq tuklar
        for i in range(520):
            t = rng.beta(1.15, 1.25); x = s * (.17 + .47 * t); z0 = .435 + .10 * math.sin(PI * min(1, max(0, t * .8 + .1))) - .07 * t * t; e = .052 * math.sin(PI * (t * .8 + .14)) ** .6; v = rng.uniform(-1, 1); z = z0 + e * v; p = np.array([x, sirt(x, z) - .052, z]); a = (1.25 * (1 - t) ** 1.6 + .15) - v * .55 + rng.normal(0, .12); d = np.array([s * math.cos(a), -.12, math.sin(a)]); L.append(_tuk(p, d, rng.uniform(.07, .115) * (1 - .3 * t), .0042, np.array([s * .25, .15, -.35])))
    v, f = yuz.birlash(L); v = np.array(v); O['qosh'].hide_render = True; q = yuz.obj('qosh_t', v, f, m); yuz.kalit(q, {n: d for n, d in r['mim'](v).items() if n[:4] == 'qosh'}, v); _ulash(O, q, O['qosh']); O['qosh_t'] = q
    from scipy.interpolate import CubicSpline
    for s in (1, -1):                              # kiprik: har biri alohida, uchi yuqoriga qayrilgan, qovoq bilan birga yuradi
        W = [(rng.uniform(.03, .985), rng.uniform(.8, 1.15), rng.normal(0, .12)) for _ in range(120)]; vv = {}
        for k, X in r['kirp'][s].items():
            cs = CubicSpline(np.arange(len(X)), X); L = []
            for t, l, c in W:
                p = cs(t * (len(X) - 1)); x = (p[0] - s * yuz.EX) / .235; yo = (1 if k == '' else .15); d = np.array([x * .75 + c * .4, -1., .25 * yo - (0 if k == '' else .35)]); L.append(_tuk(p + [0, -.012, 0], d, (.040 + .038 * (s * x + 1) / 2) * l, .0036, np.array([0, .1, .95 if k == '' else .35])))
            v, f = yuz.birlash(L); vv[k] = np.array(v)
        b = vv.pop(''); nm = 'kiprik' + 'LR'[s < 0]; q = yuz.obj('kiprik_t', b, f, m); yuz.kalit(q, {k: v - b for k, v in vv.items()}, b); _ulash(O, q, O[nm]); O[nm].scale = (1,) * 3; O[nm + '_t'] = q
        O[nm].hide_render = True
def _tuk(p, d, l, w, egi=np.zeros(3), k=5):
    d = np.array(d, float); d /= np.linalg.norm(d); t = np.linspace(0, 1, k); yo = [p + d * l * u + egi * l * u * u * .8 for u in t]; return yuz.naycha(yo, w * (1 - t) ** .7 + .0003, 4, 1., [np.cross(d, (.3, .2, 1.)) + 1e-3] * k)
def _ulash(O, q, eski):                            # bosh suyagi va mimika driverlari eski obyektdan
    q.parent = eski.parent; q.parent_type = eski.parent_type; q.parent_bone = eski.parent_bone; q.matrix_parent_inverse = eski.matrix_parent_inverse.copy(); q.matrix_basis = eski.matrix_basis.copy(); c = O['boshqaruv']
    for kb in q.data.shape_keys.key_blocks[1:]:
        d = kb.driver_add('value').driver; d.type = 'SCRIPTED'; v = d.variables.new(); v.name = 'k'; v.targets[0].id = c; yar = 'yarim' in kb.name; v.targets[0].data_path = '["%s"]' % kb.name.replace('yarim', 'yum'); d.expression = '4*k*(1-k)' if yar else 'k*(2*k-1)' if 'koz_yum' in kb.name else 'k'; kb.slider_min = -1
def _n(t, tur, **k):
    n = t.nodes.new(tur)
    for a, v in k.items(): n.inputs[a.replace('_', ' ')].default_value = v
    return n
def _bump(t, B, qism, vek):                        # bir necha masshtabdagi notekislik zanjiri
    oldin = None
    for h, st, ds in qism:
        b = t.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = st; b.inputs['Distance'].default_value = ds; t.links.new(h, b.inputs['Height']); oldin and t.links.new(oldin, b.inputs['Normal']); oldin = b.outputs[0]
    t.links.new(oldin, B.inputs['Normal'])
def teri_pardoz(m, k=1., burun=-.292):
    t = m.node_tree; B = t.nodes['Principled BSDF']; L = t.links.new; c = t.nodes.new('ShaderNodeTexCoord').outputs['Object']; I = B.inputs; I['Subsurface Weight'].default_value = .55; I['Subsurface Scale'].default_value = .055 * k; I['Subsurface Radius'].default_value = (1, .30, .16); I['Specular IOR Level'].default_value = .5; I['Coat Weight'].default_value = .08; I['Coat Roughness'].default_value = .32
    v = _n(t, 'ShaderNodeTexVoronoi', Scale=62 / k); v.feature = 'SMOOTH_F1'; v.inputs['Smoothness'].default_value = .35; n1 = _n(t, 'ShaderNodeTexNoise', Scale=150 / k, Detail=3); n2 = _n(t, 'ShaderNodeTexNoise', Scale=9 / k, Detail=5); n3 = _n(t, 'ShaderNodeTexNoise', Scale=3.2 / k, Detail=3); dw = _n(t, 'ShaderNodeTexNoise', Scale=26 / k, Detail=2)
    for x in (n1, n2, n3, dw): L(c, x.inputs['Vector'])
    ad = t.nodes.new('ShaderNodeVectorMath'); ad.operation = 'MULTIPLY_ADD'; ad.inputs[1].default_value = (.02 * k,) * 3; L(dw.outputs['Color'], ad.inputs[0]); L(c, ad.inputs[2]); L(ad.outputs[0], v.inputs['Vector']); _bump(t, B, [(n2.outputs[0], .06, .02 * k), (v.outputs[0], .11, .010 * k), (n1.outputs[0], .10, .003 * k)], c)
    s = I['Base Color'].links[0].from_socket; h = t.nodes.new('ShaderNodeHueSaturation'); L(s, h.inputs['Color']); r = _n(t, 'ShaderNodeMapRange'); r.inputs[1].default_value = .3; r.inputs[2].default_value = .7; r.inputs[3].default_value = .90; r.inputs[4].default_value = 1.08; L(n2.outputs[0], r.inputs[0]); L(r.outputs[0], h.inputs['Value']); r2 = _n(t, 'ShaderNodeMapRange'); r2.inputs[1].default_value = .3; r2.inputs[2].default_value = .7; r2.inputs[3].default_value = .492; r2.inputs[4].default_value = .507; L(n3.outputs[0], r2.inputs[0]); L(r2.outputs[0], h.inputs['Hue'])
    fr = _n(t, 'ShaderNodeTexVoronoi', Scale=17 / k); L(c, fr.inputs['Vector']); fm = _n(t, 'ShaderNodeMapRange'); fm.inputs[1].default_value = .13; fm.inputs[2].default_value = .05; L(fr.outputs[0], fm.inputs[0]); sp = t.nodes.new('ShaderNodeSeparateColor'); L(fr.outputs['Color'], sp.inputs[0]); gt = t.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = .72; L(sp.outputs[0], gt.inputs[0]); ml = t.nodes.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; L(fm.outputs[0], ml.inputs[0]); L(gt.outputs[0], ml.inputs[1]); m2 = t.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = .22; L(ml.outputs[0], m2.inputs[0]); x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[7].default_value = (.34, .13, .06, 1); L(m2.outputs[0], x.inputs[0]); L(h.outputs[0], x.inputs[6]); L(x.outputs[2], I['Base Color'])   # sepkil
    if burun:                                  # burun teshigi: aniq ellips niqob, chuqur ko'rinishi uchun qoramtir va xira
        sx = t.nodes.new('ShaderNodeSeparateXYZ'); L(c, sx.inputs[0])
        def F(op, a, b=0.): n = t.nodes.new('ShaderNodeMath'); n.operation = op; [L(v, n.inputs[i]) if hasattr(v, 'links') else setattr(n.inputs[i], 'default_value', v) for i, v in enumerate((a, b))]; return n.outputs[0]
        ax = F('DIVIDE', F('SUBTRACT', F('ABSOLUTE', sx.outputs[0]), .062), .036); az = F('DIVIDE', F('SUBTRACT', F('ADD', sx.outputs[2], F('MULTIPLY', F('ABSOLUTE', sx.outputs[0]), .25)), burun), .021); d = F('SQRT', F('ADD', F('MULTIPLY', ax, ax), F('MULTIPLY', az, az))); mm = _n(t, 'ShaderNodeMapRange'); mm.interpolation_type = 'SMOOTHSTEP'; mm.inputs[1].default_value = 1.25; mm.inputs[2].default_value = .55; L(d, mm.inputs[0]); ff = F('MULTIPLY', mm.outputs[0], F('LESS_THAN', sx.outputs[1], -.5)); y = t.nodes.new('ShaderNodeMix'); y.data_type = 'RGBA'; y.inputs[7].default_value = (.030, .006, .004, 1); L(ff, y.inputs[0]); L(x.outputs[2], y.inputs[6]); L(y.outputs[2], I['Base Color']); sw = F('MULTIPLY', F('SUBTRACT', 1., ff), .55); L(sw, I['Subsurface Weight'])
    q = _n(t, 'ShaderNodeMapRange'); q.inputs[1].default_value = .3; q.inputs[2].default_value = .7; q.inputs[3].default_value = .36; q.inputs[4].default_value = .54; L(n2.outputs[0], q.inputs[0]); L(q.outputs[0], I['Roughness'])
def koz_pardoz(O, rang=((.030, .010, .003), (.20, .075, .018), (.42, .19, .055))):
    """oq parda + chuqur kamalak parda (tolalari bilan) + tiniq shox parda + qovoq chetidagi namlik"""
    R = yuz.ER; m = bpy.data.materials.new('koz2'); m.use_nodes = True; t = m.node_tree; B = t.nodes['Principled BSDF']; L = t.links.new; c = t.nodes.new('ShaderNodeTexCoord'); s = t.nodes.new('ShaderNodeSeparateXYZ'); L(c.outputs['Object'], s.inputs[0])
    def F(op, a, b=0.): n = t.nodes.new('ShaderNodeMath'); n.operation = op; [L(v, n.inputs[i]) if hasattr(v, 'links') else setattr(n.inputs[i], 'default_value', v) for i, v in enumerate((a, b))]; return n.outputs[0]
    q = F('DIVIDE', F('SQRT', F('ADD', F('MULTIPLY', s.outputs[0], s.outputs[0]), F('MULTIPLY', s.outputs[2], s.outputs[2]))), R); a = F('ARCTAN2', s.outputs[2], s.outputs[0]); cv = t.nodes.new('ShaderNodeCombineXYZ'); L(F('COSINE', a), cv.inputs[0]); L(F('SINE', a), cv.inputs[1]); L(F('MULTIPLY', q, .55), cv.inputs[2]); fb = _n(t, 'ShaderNodeTexNoise', Scale=11, Detail=5, Roughness=.65); L(cv.outputs[0], fb.inputs['Vector']); f2 = _n(t, 'ShaderNodeTexNoise', Scale=4, Detail=2); L(cv.outputs[0], f2.inputs['Vector']); q2 = F('ADD', q, F('MULTIPLY', F('SUBTRACT', f2.outputs[0], .5), .035))
    ir = t.nodes.new('ShaderNodeValToRGB'); e = ir.color_ramp.elements; e[0].position = .175; e[0].color = (.0015, .001, .001, 1); e[1].position = .20; e[1].color = (*rang[1], 1)
    for p, col in ((.27, rang[2]), (.37, rang[1]), (.42, rang[0]), (.445, tuple(v * .5 for v in rang[0])), (.475, (.50, .44, .42)), (.52, (.74, .69, .66)), (.80, (.70, .56, .52)), (1., (.62, .36, .32))): e.new(p).color = (*col, 1)
    L(q2, ir.inputs[0]); h = t.nodes.new('ShaderNodeHueSaturation'); ich = F('LESS_THAN', q, .44); mr = _n(t, 'ShaderNodeMapRange'); mr.inputs[1].default_value = .32; mr.inputs[2].default_value = .68; mr.inputs[3].default_value = .45; mr.inputs[4].default_value = 1.75; L(fb.outputs[0], mr.inputs[0]); L(F('ADD', F('MULTIPLY', mr.outputs[0], ich), F('SUBTRACT', 1., ich)), h.inputs['Value']); L(ir.outputs[0], h.inputs['Color'])
    vn = _n(t, 'ShaderNodeTexNoise', Scale=16, Detail=5, Distortion=1.6); L(c.outputs['Object'], vn.inputs['Vector']); tm = F('MULTIPLY', F('LESS_THAN', F('ABSOLUTE', F('SUBTRACT', vn.outputs[0], .5)), .012), F('MULTIPLY', F('GREATER_THAN', q, .58), .28)); x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[7].default_value = (.55, .08, .06, 1); L(tm, x.inputs[0]); L(h.outputs[0], x.inputs[6]); L(x.outputs[2], B.inputs['Base Color']); B.inputs['Roughness'].default_value = .35; B.inputs['Subsurface Weight'].default_value = .12; B.inputs['Subsurface Scale'].default_value = .02
    g = bpy.data.materials.new('shox_parda'); g.use_nodes = True; tg = g.node_tree; b = tg.nodes['Principled BSDF']; tr = tg.nodes.new('ShaderNodeBsdfTransparent'); gl = _n(tg, 'ShaderNodeBsdfGlossy', Roughness=.015); fr = _n(tg, 'ShaderNodeFresnel', IOR=1.42); mx = tg.nodes.new('ShaderNodeMixShader'); tg.links.new(fr.outputs[0], mx.inputs[0]); tg.links.new(tr.outputs[0], mx.inputs[1]); tg.links.new(gl.outputs[0], mx.inputs[2]); tg.links.new(mx.outputs[0], tg.nodes['Material Output'].inputs[0])
    for n in ('kozL', 'kozR'):
        o = O[n]; P = np.array([v.co[:] for v in o.data.vertices]); d = np.hypot(P[:, 0], P[:, 2]) / R; W = P.copy(); W[:, 1] += R * (.16 * sm((.45 - d) / .10) - .05 * sm((.40 - d) / .4)); W *= .992; o.data.vertices.foreach_set('co', W.astype(np.float32).ravel()); o.data.materials.clear(); o.data.materials.append(m); C = P.copy(); C[:, 1] -= R * .075 * sm((.50 - d) / .30); C *= 1.006; q_ = yuz.obj(n + '_shox', C, [list(p.vertices) for p in o.data.polygons], g); q_.modifiers.new('s', 'SUBSURF').render_levels = 1; o.modifiers.new('s', 'SUBSURF').render_levels = 1; q_.parent = o; O[n + '_shox'] = q_
def mato_pardoz(m, tur='ip', k=1., ajin=.35):
    """tur: 'ip' (to'qima), 'jinsi' (diagonal), 'trik' (futbolka), 'charm'"""
    t = m.node_tree; B = t.nodes['Principled BSDF']; L = t.links.new; c = t.nodes.new('ShaderNodeTexCoord').outputs['Object']; n = _n(t, 'ShaderNodeTexNoise', Scale=420 / k, Detail=2); L(c, n.inputs['Vector']); b = _n(t, 'ShaderNodeTexNoise', Scale=2.2 / k, Detail=5, Distortion=1.1); L(c, b.inputs['Vector']); mp = _n(t, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, .55); L(c, mp.inputs[0]); L(mp.outputs[0], b.inputs['Vector']); Q = []
    if tur == 'charm': v = _n(t, 'ShaderNodeTexVoronoi', Scale=75 / k); v.feature = 'DISTANCE_TO_EDGE'; L(c, v.inputs['Vector']); r = _n(t, 'ShaderNodeMapRange'); r.inputs[2].default_value = .08; L(v.outputs[0], r.inputs[0]); Q = [(b.outputs[0], ajin * .6, .05 * k), (r.outputs[0], .30, .006 * k), (n.outputs[0], .1, .002 * k)]; ip = r.outputs[0]
    else:
        W = []
        for d, sc in (('X', 1.), ('Z', 1.)) if tur != 'jinsi' else (('DIAGONAL', 1.), ('X', 1.8)): w = _n(t, 'ShaderNodeTexWave', Scale=(30 if tur != 'trik' else 22) * sc / k, Distortion=.6, Detail=1); w.bands_direction = d; L(c, w.inputs['Vector']); W.append(w.outputs[1])
        x = t.nodes.new('ShaderNodeMath'); x.operation = 'MULTIPLY'; L(W[0], x.inputs[0]); L(W[1], x.inputs[1]); ip = x.outputs[0]; Q = [(b.outputs[0], ajin, .07 * k), (ip, .45, .009 * k), (n.outputs[0], .25, .003 * k)]
    _bump(t, B, Q, c); s = B.inputs['Base Color']; h = t.nodes.new('ShaderNodeHueSaturation'); L(s.links[0].from_socket, h.inputs['Color']) if s.is_linked else setattr(h.inputs['Color'], 'default_value', s.default_value); r = _n(t, 'ShaderNodeMapRange'); r.inputs[3].default_value = .74; r.inputs[4].default_value = 1.12; L(ip, r.inputs[0]); r2 = _n(t, 'ShaderNodeMapRange'); r2.inputs[1].default_value = .3; r2.inputs[2].default_value = .7; r2.inputs[3].default_value = .86; r2.inputs[4].default_value = 1.1; L(b.outputs[0], r2.inputs[0]); u = t.nodes.new('ShaderNodeMath'); u.operation = 'MULTIPLY'; L(r.outputs[0], u.inputs[0]); L(r2.outputs[0], u.inputs[1]); L(u.outputs[0], h.inputs['Value']); L(h.outputs[0], s)
    if tur != 'charm': B.inputs['Roughness'].default_value = .88; B.inputs['Sheen Weight'].default_value = .45; B.inputs['Sheen Roughness'].default_value = .4
    else: B.inputs['Roughness'].default_value = .42
def yorug(sc, nom='courtyard', kuch=1., bur=0., fon=None):
    """Blender ichidagi haqiqiy HDRI (CC0): courtyard city forest interior night studio sunrise sunset. fon: kamera ko'radigan rang"""
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(os.path.join(bpy.utils.system_resource('DATAFILES'), 'studiolights', 'world', nom + '.exr'), check_existing=True); c = t.nodes.new('ShaderNodeTexCoord'); p = t.nodes.new('ShaderNodeMapping'); p.inputs['Rotation'].default_value[2] = math.radians(bur); b = _n(t, 'ShaderNodeBackground', Strength=kuch); o = t.nodes.new('ShaderNodeOutputWorld'); L = t.links.new; L(c.outputs['Generated'], p.inputs[0]); L(p.outputs[0], e.inputs[0]); L(e.outputs[0], b.inputs[0]); L(b.outputs[0], o.inputs[0])
    if fon: b2 = t.nodes.new('ShaderNodeBackground'); b2.inputs[0].default_value = (*fon, 1); lp = t.nodes.new('ShaderNodeLightPath'); x = t.nodes.new('ShaderNodeMixShader'); L(lp.outputs['Is Camera Ray'], x.inputs[0]); L(b.outputs[0], x.inputs[1]); L(b2.outputs[0], x.inputs[2]); L(x.outputs[0], o.inputs[0])
def fokus(sc, nuqta, f=2.8, k=1.): c = sc.camera; c.data.dof.use_dof = True; c.data.dof.focus_distance = (V(nuqta) - c.matrix_world.translation).length; c.data.dof.aperture_fstop = f / k
def pardoz(O, melanin=.92, qizil=.35, soni=420, tuk=True, kiyim='trik', shim='jinsi', k=1.):
    bpy.context.view_layer.update(); hm = soch_mat(melanin, qizil); O['sochlar'] = sochlar(O, hm, soni); qm = yuz.mat('qosh_m', (.018, .009, .005), .45)[0]; qosh_kiprik(O, qm)
    if tuk: O['mayin_tuk'] = mayin_tuk(O, soch_mat(.12, .5, 'tuk'))
    teri_pardoz(O['bosh'].data.materials[0]); koz_pardoz(O); g = set()
    for n, tur in (('koylak', kiyim), ('tana', kiyim), ('shim', shim), ('botinka', 'charm'), ('kamar', 'charm'), ('paypoq', 'trik'), ('doppi', 'ip')):
        if n in O and O[n].data.materials and O[n].data.materials[0].name not in g: g.add(O[n].data.materials[0].name); mato_pardoz(O[n].data.materials[0], tur)
    return O
