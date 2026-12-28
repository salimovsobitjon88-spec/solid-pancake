"""Yog'och uy: xodalar, tom, ayvon, zina, ravoqli deraza (12 ta dars). O'lcham metrda, z=0 yer. uy.yogoch_uy(...)"""
import bpy, bmesh, math, numpy as np, jihoz as J
from mathutils import Vector as V, Matrix as M
PI = math.pi
def _tugun(m): t = m.node_tree; return t, t.nodes.new, t.links.new, t.nodes['Principled BSDF']
def xoda_mat():                                # x o'qi bo'ylab tola, uchida yillik halqa; har xoda rangi boshqa (nuqta atributi)
    if 'xoda' in bpy.data.materials: return bpy.data.materials['xoda']
    m = J.mat('xoda', rough=.62); t, N, L, B = _tugun(m); u = N('ShaderNodeAttribute'); u.attribute_name = 'joy'; p = N('ShaderNodeMapping'); p.inputs['Scale'].default_value = (.7, 9, 9); z = N('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = 2.5; z.inputs['Detail'].default_value = 5; z.inputs['Distortion'].default_value = .7
    r = N('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .3; e[0].color = (.27, .115, .038, 1); e[1].position = .7; e[1].color = (.58, .31, .125, 1); vz = N('ShaderNodeTexVoronoi'); vz.inputs['Scale'].default_value = 1.; q = N('ShaderNodeMapping'); q.inputs['Scale'].default_value = (1.7, 5, 5); kr = N('ShaderNodeMapRange'); kr.inputs[1].default_value = .05; kr.inputs[2].default_value = .16; mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (.10, .035, .012, 1)
    L(u.outputs['Vector'], p.inputs[0]); L(p.outputs[0], z.inputs['Vector']); L(z.outputs[0], r.inputs[0]); L(u.outputs['Vector'], q.inputs[0]); L(q.outputs[0], vz.inputs['Vector']); L(vz.outputs[0], kr.inputs[0]); L(kr.outputs[0], mx.inputs[0]); L(r.outputs[0], mx.inputs[7])
    c = N('ShaderNodeAttribute'); c.attribute_name = 'rang'; h = N('ShaderNodeHueSaturation'); L(c.outputs['Fac'], h.inputs['Value']); L(mx.outputs[2], h.inputs['Color']); L(h.outputs[0], B.inputs['Base Color']); b = N('ShaderNodeBump'); b.inputs['Strength'].default_value = .3; b.inputs['Distance'].default_value = .02; L(z.outputs[0], b.inputs['Height']); L(b.outputs[0], B.inputs['Normal']); return m
def uch_mat():
    if 'xoda_uchi' in bpy.data.materials: return bpy.data.materials['xoda_uchi']
    m = J.mat('xoda_uchi', rough=.7); t, N, L, B = _tugun(m); u = N('ShaderNodeAttribute'); u.attribute_name = 'joy'; s = N('ShaderNodeSeparateXYZ'); c = N('ShaderNodeCombineXYZ'); l = N('ShaderNodeVectorMath'); l.operation = 'LENGTH'; w = N('ShaderNodeMath'); w.operation = 'SINE'; k = N('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = 260; r = N('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (.50, .27, .11, 1); r.color_ramp.elements[1].color = (.72, .46, .23, 1)
    L(u.outputs['Vector'], s.inputs[0]); L(s.outputs[1], c.inputs[1]); L(s.outputs[2], c.inputs[2]); L(c.outputs[0], l.inputs[0]); L(l.outputs['Value'], k.inputs[0]); L(k.outputs[0], w.inputs[0]); L(w.outputs[0], r.inputs[0]); L(r.outputs[0], B.inputs['Base Color']); return m
class Xodalar:                                 # ko'p silindr bitta meshda
    def __init__(s, sid=1): s.v, s.f, s.mi, s.joy, s.rang, s.rng = [], [], [], [], [], np.random.default_rng(sid)
    def __call__(s, a, b, r, n=14):
        a, b = np.array(a, float), np.array(b, float); d = b - a; l = np.linalg.norm(d); d /= l; u = np.cross(d, (0, 0, 1.) if abs(d[2]) < .9 else (0, 1., 0)); u /= np.linalg.norm(u); w = np.cross(u, d); o = s.rng.uniform(-9, 9, 3); q = s.rng.uniform(.78, 1.12); k = len(s.v); st = [(0, .86), (.02, 1), (.5 * l, 1.0), (l - .02, 1), (l, .86)]; fz = s.rng.uniform(0, 6)
        for x, g in st:
            for j in range(n): t = 2 * PI * j / n; g2 = g * (1 + .03 * math.sin(2 * t + fz)); s.v.append(a + d * x + (u * math.cos(t) + w * math.sin(t)) * r * g2); s.joy.append((x + o[0] * 1., r * math.cos(t) * g + (0 if x in (0, l) else o[1] * 0), r * math.sin(t) * g)); s.rang.append(q)
        for i in range(4):
            for j in range(n): s.f.append((k + i * n + j, k + i * n + n + j, k + i * n + n + (j + 1) % n, k + i * n + (j + 1) % n)); s.mi.append(0)
        s.f += [[k + j for j in range(n)], [k + 4 * n + j for j in range(n)][::-1]]; s.mi += [1, 1]
    def yasa(s):
        o = bpy.data.objects.new('xodalar', bpy.data.meshes.new('xodalar')); bpy.context.collection.objects.link(o); d = o.data; d.from_pydata([tuple(p) for p in s.v], [], s.f); d.materials.append(xoda_mat()); d.materials.append(uch_mat()); d.polygons.foreach_set('material_index', s.mi); d.polygons.foreach_set('use_smooth', [m == 0 for m in s.mi])
        a = d.attributes.new('joy', 'FLOAT_VECTOR', 'POINT'); a.data.foreach_set('vector', np.array(s.joy, np.float32).ravel()); a = d.attributes.new('rang', 'FLOAT', 'POINT'); a.data.foreach_set('value', s.rang); d.update(); return o
def tunuka(a, b, eni, m, tolqin=.19, qadam=.35):
    """metall cherepitsa: to'lqinli profil x qator pog'onasi. a: pastki chet o'rtasi, b: tepa chet o'rtasi, eni: x bo'yicha"""
    a, b = V(a), V(b); l = (b - a).length; d = (b - a) / l; X = V((0, 1, 0)).cross(d) if abs(d.y) < .5 else V((1, 0, 0)); X.normalize(); n = X.cross(d); n = n if n.z > 0 else -n; nx = int(eni / tolqin * 8); ny = max(1, round(l / qadam)); vs, fs = [], []; pr = lambda x: .026 * max(0, math.cos(2 * PI * x / tolqin) + .35) / 1.35
    for i in range(ny):
        for e, h in ((0, .028), (.12, .024), (1, .0)):
            for j in range(nx + 1): x = -eni / 2 + eni * j / nx; vs.append(a + d * (l * (i + e) / ny) + X * x + n * (pr(x) + h + .01))
    N = nx + 1; fs = [(i * N + j, i * N + j + 1, i * N + N + j + 1, i * N + N + j) for i in range(ny * 3 - 1) for j in range(nx)]; return J.obj('tunuka', vs, fs, m)
def ravoqli(w, h, k=.18, n=14): return [(-w / 2, 0), (w / 2, 0)] + [(w / 2 - w * i / n, h - k + k * math.sin(PI * i / n) ** .8) for i in range(n + 1)]
def plastinka(pts, q, m, teshik=None):         # 2D kontur (x,z) -> y qalinlik; teshik: ichki kontur (rom)
    n = len(pts); P = list(pts) + (list(teshik) if teshik else []); vs = [(x, y, z) for y in (-q / 2, q / 2) for x, z in P]; K = len(P)
    if teshik: fs = [f for i in range(n) for f in ((i, (i + 1) % n, n + (i + 1) % n, n + i), (K + i, K + n + i, K + n + (i + 1) % n, K + (i + 1) % n), (i, K + i, K + (i + 1) % n, (i + 1) % n), (n + i, n + (i + 1) % n, K + n + (i + 1) % n, K + n + i))]
    else: fs = [list(range(n)), list(range(K, K + n))[::-1]] + [(i, K + i, K + (i + 1) % n, (i + 1) % n) for i in range(n)]
    o = J.obj('pl', vs, fs, m, False); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(o.data); b.free(); return J.bevel(o, .008, 2)
def deraza(w=1.5, h=1.35, rang=(.80, .78, .72), chiroq=0., ravoq=.18):
    r = J.mat('rom%g' % rang[0], rang, .45); g = J.mat('uy_oyna%g' % chiroq, (.10, .16, .22), .05, Coat_Weight=1., Emission_Color=(1, .62, .28, 1), Emission_Strength=chiroq); f = lambda d, z=0: [(x, y + z) for x, y in ravoqli(w - 2 * d, h - 2 * d, ravoq * (1 - d))]; L = [plastinka(ravoqli(w + .22, h + .2, ravoq + .02), .10, r, [(x, z + .09) for x, z in ravoqli(w, h, ravoq)])]; L[0].data.transform(M.Translation((0, -.05, -.09))); L.append(plastinka(ravoqli(w, h, ravoq), .07, r, f(.055, .055))); L.append(plastinka(f(.05, .05), .02, g))
    L += [J.quti(.055, .07, h - .16, (s * w * .22, 0, h / 2 - .03), r, .008) for s in (1, -1)] + [J.quti(w * .4, .05, .035, (0, 0, h * .62), r, .006), J.quti(w + .34, .2, .05, (0, -.08, -.1), r, .012)]; return J.bir('deraza', L)
def eshik(w=.95, h=2.05, rang=(.05, .17, .14)):
    m, r = J.mat('eshik_b', rang, .45), J.mat('rom0.8', (.80, .78, .72), .45); L = [J.quti(w, .07, h, (0, 0, h / 2), m, .01)] + [J.quti(.13, .12, h + .14, (s * (w / 2 + .05), -.03, h / 2 + .06), r, .012) for s in (1, -1)] + [J.quti(w + .36, .13, .15, (0, -.03, h + .07), r, .015)]
    for z, b in ((.45, .62), (1.05, .3), (1.6, .56)): L += [J.quti(w * .36, .035, b, (s * w * .22, -.04, z), m, .016) for s in (1, -1)]
    return J.bir('eshik', L + [J.nay([(w * .4, -.04, 1.0), (w * .4, -.09, 1.0), (w * .28, -.09, 1.0)], .012, J.mat('oltin', (.8, .5, .12), .2, Metallic=1.))])
def tosh_mat():
    if 'poydevor' in bpy.data.materials: return bpy.data.materials['poydevor']
    m = J.mat('poydevor', rough=.85); t, N, L, B = _tugun(m); c = N('ShaderNodeTexCoord'); v = N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 5; w = N('ShaderNodeTexVoronoi'); w.feature = 'DISTANCE_TO_EDGE'; w.inputs['Scale'].default_value = 5; r = N('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (.16, .15, .14, 1); r.color_ramp.elements[1].color = (.44, .40, .35, 1); q = N('ShaderNodeMapRange'); q.inputs[2].default_value = .06; mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (.30, .28, .25, 1); s = N('ShaderNodeSeparateColor'); b = N('ShaderNodeBump'); b.inputs['Strength'].default_value = .8; b.inputs['Distance'].default_value = .04
    L(c.outputs['Object'], v.inputs[0]); L(c.outputs['Object'], w.inputs[0]); L(v.outputs[1], s.inputs[0]); L(s.outputs[0], r.inputs[0]); L(w.outputs[0], q.inputs[0]); L(q.outputs[0], mx.inputs[0]); L(r.outputs[0], mx.inputs[7]); L(mx.outputs[2], B.inputs['Base Color']); L(q.outputs[0], b.inputs['Height']); L(b.outputs[0], B.inputs['Normal']); return m
def otmostka(x0, x1, y0, y1, eni=.8, h=.10):   # poydevor atrofidagi qiya beton, ingichka ariqcha bilan ajralgan (dars 53884)
    v = [(x + a * d, y + b * d, z) for d, z in ((.012, -.05), (.012, h), (eni, .035), (eni, -.05)) for x, y, a, b in ((x0, y0, -1, -1), (x1, y0, 1, -1), (x1, y1, 1, 1), (x0, y1, -1, 1))]
    o = bpy.data.objects.new('otmostka', bpy.data.meshes.new('otmostka')); bpy.context.collection.objects.link(o); o.data.from_pydata(v, [], [(4 * k + i, 4 * k + (i + 1) % 4, 4 * k + 4 + (i + 1) % 4, 4 * k + 4 + i) for k in range(3) for i in range(4)]); o.data.materials.append(J.mat('beton', (.36, .35, .33), .9)); return o
def yogoch_uy(W=6.4, D=5., H=2.75, r=.115, tom=(.12, .022, .016), chiroq=0., ayvon=1.8, joy=(0, 0, 0), bur=0., k=1.):
    """old tomoni -y. chiroq>0: derazadan iliq nur. Bitta bosh obyekt (empty) qaytaradi, qismlari unga bog'langan"""
    Q, L = Xodalar(), []; F = .45; hq = r * 1.78; n = int(H / hq); T = F + r + (n - 1) * hq; R = W * .0 + D * .40; ch = .32
    ochiq = {'-y': [(-W * .30, 1.5, .85, 1.42), (W * .30, 1.5, .85, 1.42), (0, .95, 0, 2.1)], 'y': [(-W * .25, 1.2, .85, 1.42), (W * .25, 1.2, .85, 1.42)], 'x': [(0, 1.5, .85, 1.42)], '-x': [(0, 1.5, .85, 1.42)]}
    for y_ in ('-y', 'y', 'x', '-x'):
        s = -1 if y_[0] == '-' else 1; xb = 'x' in y_; l = (D if xb else W) / 2 + ch; c = s * (W if xb else D) / 2
        for i in range(-1 if xb else 0, n):       # -1: poydevorga yarim botgan xoda (dars 53835)
            z = F + r + i * hq + (hq / 2 if xb else 0); iv = [(-l, l)]
            for u, w, z0, h in ochiq[y_]:
                if F + z0 - r * .5 < z < F + z0 + h + r * .3:
                    if z0 and z - r * .5 > F + z0 + h - .18: w = w * (1 - 2 * math.asin(min(1, ((z - r * .5 - F - z0 - h + .18) / .18) ** 1.25)) / PI)   # ravoq burchagi ochiq qolmasin
                    iv = [q for a, b in iv for q in ((a, min(b, u - w / 2)), (max(a, u + w / 2), b)) if q[1] - q[0] > .06]
            for a, b in iv: Q(*(((c, a, z), (c, b, z)) if xb else ((a, c, z), (b, c, z))), r)
        for u, w, z0, h in ochiq[y_]:
            o = eshik(w, h) if z0 == 0 else deraza(w, h, chiroq=chiroq); o.data.transform(M.Translation((0, 0, F + z0)) if True else M()); a = {'-y': 0, 'x': PI / 2, 'y': PI, '-x': -PI / 2}[y_]; o.data.transform(M.Translation((c, u, 0) if xb else (u, c, 0)) @ M.Rotation(a, 4, 'Z') @ M.Translation((0, -.06, 0))); L.append(o)
    # peshtoq (fronton): x tomonlarda qisqarib boradigan xodalar; tom qirrasi x bo'ylab
    q = R / (D / 2)
    for s in (1, -1):
        for i in range(99):
            z = T + r + i * hq; y = D / 2 - (z - T) / q - .02
            if y < .15: break
            iv = [(-y, y)]
            if .35 < z - T < 1.35: iv = [(-y, -.45), (.45, y)] if y > .5 else iv
            for a, b in iv: Q((s * W / 2, a, z), (s * W / 2, b, z), r)
        o = deraza(.9, .95, chiroq=chiroq, ravoq=.25); o.data.transform(M.Translation((s * W / 2, 0, T + .40)) @ M.Rotation(s * PI / 2, 4, 'Z') @ M.Translation((0, -.06, 0))); L.append(o)
    tm, tx = J.mat('tunuka%g' % tom[0], tom, .32, Metallic=.35, Coat_Weight=.3), J.yogoch('taxta', (.42, .22, .085), (.66, .40, .19), (1.5, 9, 9)); E = W + 1.3; zt = T + R + r * .6
    for s in (1, -1):                             # tom nishablari: taxta + tunuka + chet taxtalari
        y0 = s * (D / 2 + .62); z0 = zt - q * abs(y0); L.append(tunuka((0, y0, z0 + .07), (0, s * .02, zt + .06), E, tm)); a = math.atan2(q, 1) * -s; l = math.hypot(y0, zt - z0); o = J.quti(E, l, .06, (0, 0, 0), tx, .005); o.data.transform(M.Translation((0, y0 / 2, (zt + z0) / 2 + .03)) @ M.Rotation(a, 4, 'X')); L.append(o)
        for g in (1, -1): o = J.quti(.045, l + .05, .2, (0, 0, 0), tx, .008); o.data.transform(M.Translation((g * E / 2, y0 / 2, (zt + z0) / 2 + .02)) @ M.Rotation(a, 4, 'X')); L.append(o)
    L.append(J.nay([(-E / 2, 0, zt + .1), (E / 2, 0, zt + .1)], .085, tm)); L.append(J.quti(.5, .5, 1.5, (W * .24, .7, zt + .15), J.mat('gisht', (.42, .13, .08), .8), .02)); L.append(J.quti(.62, .62, .1, (W * .24, .7, zt + .92), J.mat('tosh', (.45, .44, .42), .85), .02))
    # poydevor, ayvon, zina
    L += [J.quti(W + .5, D + .5, F, (0, 0, F / 2), tosh_mat(), .02)]; ya = -D / 2 - ayvon; L.append(otmostka(-W / 2 - .25, W / 2 + .25, -D / 2 - .25 - (ayvon and ayvon + .0), D / 2 + .25))
    if ayvon:
        L += [J.quti(W + .47, ayvon + .1, F - .08, (0, -D / 2 - .2 - ayvon / 2, F / 2 - .04), tosh_mat(), .02)]; nb = int(ayvon / .14); L += [J.quti(W + .6, .13, .05, (0, -D / 2 - .16 - i * .14, F - .02), tx, .006) for i in range(nb + 1)]
        zq, zp = T - .02, F + 2.12; X = [-W / 2 - .1, -W * .17, W * .17, W / 2 + .1]
        for x in X: Q((x, ya, F), (x, ya, zp), .085)
        Q((-W / 2 - .45, ya, zp + .08), (W / 2 + .45, ya, zp + .08), .095); yo = ya - .45; b0, b1 = (0, yo, zp + .08), (0, -D / 2 - r, zp + .72); L.append(tunuka(V(b0) + V((0, 0, .08)), V(b1) + V((0, 0, .08)), E - .3, tm)); l = math.hypot(b1[1] - b0[1], b1[2] - b0[2]); o = J.quti(E - .3, l, .05, (0, 0, 0), tx, .005); o.data.transform(M.Translation((0, (b0[1] + b1[1]) / 2, (b0[2] + b1[2]) / 2 + .05)) @ M.Rotation(math.atan2(b1[2] - b0[2], b1[1] - b0[1]), 4, 'X')); L.append(o)
        for a, b in ((X[0], X[1]), (X[2], X[3])):  # to'siq
            for z in (.18, .82): Q((a, ya, F + z), (b, ya, F + z), .045, 10)
            for i in range(1, 9): x = a + (b - a) * i / 9; Q((x, ya, F + .18), (x, ya, F + .82), .025, 8)
        for s in (0, 3):
            for z in (.18, .82): Q((X[s], ya, F + z), (X[s], -D / 2 - r, F + z), .045, 10)
            for i in range(1, 8): y = ya + (ayvon - r) * i / 8; Q((X[s], y, F + .18), (X[s], y, F + .82), .025, 8)
    zy = ya - .15 if ayvon else -D / 2 - .25; L += [J.quti(W * .34 - .3, .32 * (3 - i), F / 3, (0, zy - .16 * (3 - i), F / 6 + i * F / 3), J.mat('tosh', (.45, .44, .42), .85), .02) for i in range(3)] + [J.quti(W * .34 - .24, .32 * (3 - i) + .06, .045, (0, zy - .16 * (3 - i) - .01, (i + 1) * F / 3 + .012), J.mat('zina_usti', (.33, .31, .28), .6), .012) for i in range(3)]   # usti chiqib turadi, ostida soya
    b = bpy.data.objects.new('yogoch_uy', None); bpy.context.collection.objects.link(b); b.location = joy; b.rotation_euler[2] = bur; b.scale = (k,) * 3
    for o in L + [Q.yasa()]: o.parent = b
    if chiroq:
        l = bpy.data.objects.new('uy_nuri', bpy.data.lights.new('uy_nuri', 'POINT')); l.data.energy = 60 * chiroq * k * k; l.data.color = (1, .6, .3); l.data.shadow_soft_size = .2 * k; l.location = (.9, ya + .7, F + 1.9); l.parent = b; bpy.context.collection.objects.link(l)
    return b
