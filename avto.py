"""Yengil mashina: SDF shakl (yumaloq kuzov, g'ildirak o'yig'i, oyna o'rni), marching cubes. 1 birlik = 1 m, oldi +x."""
import bpy, numpy as np, math
from mathutils import Vector as V
def _pol(x, z, P):                                      # 2D ko'pburchakkacha masofa (ichi manfiy)
    P = np.array(P, float); d = np.full(x.shape, 1e9); s = np.ones(x.shape)
    for i in range(len(P)):
        a, b = P[i], P[i - 1]; e = b - a; wx, wz = x - a[0], z - a[1]; t = np.clip((wx * e[0] + wz * e[1]) / (e @ e), 0, 1); d = np.minimum(d, (wx - e[0] * t) ** 2 + (wz - e[1] * t) ** 2)
        c1, c2, c3 = z >= a[1], z < b[1], e[0] * wz > e[1] * wx; s = np.where((c1 & c2 & c3) | (~c1 & ~c2 & ~c3), -s, s)
    return s * np.sqrt(d)
def _egri(P, n=8):                                      # profilni silliqlash (Chaikin)
    P = np.array(P, float)
    for _ in range(2): Q = np.roll(P, -1, 0); P = np.stack([P * .75 + Q * .25, P * .25 + Q * .75], 1).reshape(-1, 2)
    return P
def _kes(a, b, r): h = np.clip(.5 - .5 * (b - a) / r, 0, 1); return b * (1 - h) + a * h + r * h * (1 - h)      # yumshoq kesishma
def _bir(a, b, r): h = np.clip(.5 + .5 * (b - a) / r, 0, 1); return b * (1 - h) + a * h - r * h * (1 - h)      # yumshoq birlashma
PAST = [(-2.22, .30), (-2.27, .62), (-2.20, .98), (-1.75, 1.04), (-.6, 1.00), (.9, .98), (1.55, .90), (2.10, .74), (2.27, .55), (2.22, .28), (1.9, .20), (-1.9, .20)]
TEPA = [(-1.95, .85), (-1.72, 1.06), (-1.12, 1.40), (-.45, 1.475), (.18, 1.44), (.62, 1.27), (1.18, .96), (1.3, .80)]
G = (-1.36, 1.38); GR = .335
def _turlar(qad):
    from skimage.measure import marching_cubes as mc
    lo, hi = np.array((-2.36, 0., .12)), np.array((2.36, 1.02, 1.56)); q = [np.arange(a, b, qad) for a, b in zip(lo, hi)]; x, y, z = np.meshgrid(*q, indexing='ij'); X2, Z2 = np.meshgrid(q[0], q[2], indexing='ij')
    ex = lambda P: _pol(X2, Z2, _egri(P))[:, None, :]
    en = .90 - .10 * np.clip((np.abs(x) - 1.35) / .95, 0, 1) ** 2 * 1.6 - .05 * np.clip((.45 - z) / .3, 0, 1) + .015 * np.exp(-((z - .80) / .05) ** 2)      # rejadagi torayish va yelka chizig'i
    past = _kes(ex(PAST) + 0 * x, y - en, .11)
    eg = .80 - .50 * np.clip(z - .95, 0, 1) - .06 * np.clip((np.abs(x + .3) - .7), 0, 2) ** 2; tepa = _kes(ex(TEPA) + 0 * x, y - eg, .09); k = _bir(past, tepa, .05)
    for g in G:
        r = np.sqrt((x - g) ** 2 + (z - GR) ** 2); k = _kes(k, -np.maximum(r - GR - .055, .60 - y), .02)                                      # g'ildirak o'yig'i
    pol = lambda P: _pol(X2, Z2, P)[:, None, :]
    yon = np.maximum(np.minimum(pol([(-1.42, 1.06), (-1.02, 1.335), (-.42, 1.40), (-.38, 1.05)]), pol([(-.31, 1.05), (-.35, 1.405), (.16, 1.375), (.52, 1.21), (.86, 1.03)])), .50 - y)
    old = np.maximum(np.maximum(pol([(.35, 1.445), (.60, 1.34), (1.25, .985), (1.05, .965), (.50, 1.24), (.26, 1.36)]), y - (.68 - .38 * (z - .95))), -10)
    orq = np.maximum(pol([(-1.70, 1.10), (-1.14, 1.42), (-1.0, 1.30), (-1.52, 1.05)]), y - (.60 - .30 * (z - .95)))
    oyna = np.minimum(np.minimum(yon, old), orq); far = np.maximum(np.maximum(pol([(1.80, .60), (1.86, .74), (2.4, .66), (2.4, .56)]), .44 - y), -10); orc = np.maximum(pol([(-2.4, .72), (-2.4, .90), (-1.98, .92), (-2.05, .76)]), .50 - y)
    pan = np.maximum(pol([(2.1, .30), (2.1, .47), (2.4, .47), (2.4, .30)]), y - .62)
    kuz = k
    for t in (oyna, far, orc, pan): kuz = np.maximum(kuz, -t)
    tir = 1e9 + 0 * x                                                                                                                          # eshik tirqishlari
    for P in ([(.88, 1.0), (.90, .40), (.78, .27), (-.33, .27), (-.33, 1.0)], [(-.33, 1.0), (-.33, .27), (-.92, .27), (-1.0, .62), (-1.30, .84), (-1.32, 1.0)]): tir = np.minimum(tir, np.abs(pol(P)) - .006)
    kuz = np.maximum(kuz, -np.maximum(np.maximum(tir, .6 - y), z - 1.03)); ich = k + .022
    R = []
    for h, m in ((np.maximum(kuz, -(k + .05)), 0), (np.maximum(ich, oyna - .03), 1), (np.maximum(k + .012, far - .01), 3), (np.maximum(k + .012, orc - .01), 4), (np.maximum(k + .03, pan - .02), 5), (np.maximum(k + .045, .3 - y * 0 + z * 0 - 1), 5)):
        v, f, _, _ = mc(h, 0.); v = v * qad + lo; R.append((v, f[:, ::-1], m))
    return R
def _gild():                                            # g'ildirak: shina kesimi aylantiriladi, disk 5 juft kegay
    v, f, m = [], [], []; k = 48; a = np.linspace(0, 2 * math.pi, k, endpoint=False)
    pr = [(.225, .10), (.245, .115), (.30, .118), (.325, .10), (.335, .07), (.335, -.07), (.325, -.10), (.225, -.11)]; rm = [(.232, .10), (.222, .105), (.205, .09), (.20, -.10)]
    for P, mt in ((pr, 2), (rm, 6)):
        n = len(v); v += [(r * math.cos(t), y, r * math.sin(t)) for r, y in P for t in a]; f += [(n + i * k + j, n + i * k + (j + 1) % k, n + (i + 1) * k + (j + 1) % k, n + (i + 1) * k + j) for i in range(len(P) - 1) for j in range(k)]; m += [mt] * (k * (len(P) - 1))
    n = len(v); v += [(.21 * math.cos(t), .015, .21 * math.sin(t)) for t in a]; f.append(tuple(range(n, n + k))); m.append(5)
    for i in range(10):
        t = 2 * math.pi * (i // 2) / 5 + (.17 if i % 2 else -.17); c, s = math.cos(t), math.sin(t); n = len(v)
        for r, w, y in ((.03, .022, .085), (.215, .017, .098)):
            for yy in (y, y - .04): v += [(r * c - w * s, yy, r * s + w * c), (r * c + w * s, yy, r * s - w * c)]
        f += [(n, n + 1, n + 5, n + 4), (n, n + 4, n + 6, n + 2), (n + 1, n + 3, n + 7, n + 5)]; m += [6] * 3
    n = len(v); v += [(.045 * math.cos(t), .092, .045 * math.sin(t)) for t in a[::3]]; f.append(tuple(range(n, n + 16))); m.append(6); return np.array(v), f, m
_KESH = {}
def mashina_tor(qad=.02):
    if qad in _KESH: return _KESH[qad]
    v, f, m = [], [], []; n = 0
    for a, b, k in _turlar(qad):
        o_ = np.abs(a[:, 1]) < 1e-6; ix = np.arange(len(a)); nx = np.where(o_, ix, len(a) + np.cumsum(~o_) - 1); u = a[~o_].copy(); u[:, 1] *= -1                 # o'rta chiziq nuqtalari umumiy: chok yo'q
        v.append(np.concatenate([a, u])); f += [tuple(t) for t in (b + n).tolist()] + [tuple(t) for t in (nx[b][:, ::-1] + n).tolist()]; m += [k] * (2 * len(b)); n += len(a) + len(u)
    gv, gf, gm = _gild()
    for g in G:
        for s in (1, -1): u = gv.copy(); u[:, 1] *= s; u += (g, s * .76, GR); v.append(u); f += [tuple(i + n for i in (t if s > 0 else t[::-1])) for t in gf]; m += gm; n += len(u)
    for s in (1, -1):                                   # yon oyna: cho'zilgan tuxum
        t = np.linspace(0, math.pi, 9); p = np.linspace(0, 2 * math.pi, 14, endpoint=False); u = np.array([(.86 + .07 * math.cos(a), s * (.94 + .105 * math.sin(a) * math.cos(b)), 1.045 + .065 * math.sin(a) * math.sin(b)) for a in t for b in p]); v.append(u); f += [(n + i * 14 + j, n + i * 14 + (j + 1) % 14, n + (i + 1) * 14 + (j + 1) % 14, n + (i + 1) * 14 + j) for i in range(8) for j in range(14)]; m += [1 if i > 5 else 0 for i in range(8) for j in range(14)]; n += len(u)
    _KESH[qad] = np.concatenate(v), f, m; return _KESH[qad]
def boyoq(Mt, rang):                                    # ikki qavat: metall zarrali bo'yoq + shaffof lak, lakda juda kuchsiz notekislik
    a = Mt('boyoq').rang(rang, .38, .55); co = a.N('TexCoord').outputs['Object']; vo = a.N('TexVoronoi'); vo.inputs['Scale'].default_value = 900.; a.L(co, vo.inputs['Vector']); sp = a.N('SeparateColor'); a.L(vo.outputs['Color'], sp.inputs[0]); cm = a.N('CombineColor'); a.L(sp.outputs[0], cm.inputs[0]); a.L(sp.outputs[1], cm.inputs[1]); cm.inputs[2].default_value = 1.
    nm = a.N('NormalMap'); nm.inputs['Strength'].default_value = .16; a.L(cm.outputs[0], nm.inputs['Color']); a.L(nm.outputs[0], a.B.inputs['Normal']); a.B.inputs['Coat Weight'].default_value = 1.; a.B.inputs['Coat Roughness'].default_value = .025
    b = a.N('Bump'); b.inputs['Strength'].default_value = .05; b.inputs['Distance'].default_value = .002; a.L(a.shov(60., 2, co), b.inputs['Height']); a.L(b.outputs[0], a.B.inputs['Coat Normal']); return a.tayyor()
def mashina(Mt, i, rang, qad=.02):
    v, f, m = mashina_tor(qad); me = bpy.data.meshes.new(f'avto{i}'); me.from_pydata(v.tolist(), [], f); me.materials.append(boyoq(Mt, rang)); o = Mt('moyna').rang((.010, .013, .015), .02); me.materials.append(o.tayyor()); me.materials.append(Mt('shina').rang((.018, .018, .019), .82).tayyor())
    for c, e, bx, sh, z0 in (((1, .88, .70), 9., (.60, .76), 1., .655), ((1, .02, .01), 2.2, (.60, .72), .6, .83)):      # fara: qora ich, yumaloq chiroqlar, ustida shisha lak
        q = Mt('chiroq'); q.rang((.10, .10, .11) if sh == 1. else (.20, .006, .005), .25, .4); q.B.inputs['Coat Weight'].default_value = 1.; q.B.inputs['Coat Roughness'].default_value = .02; x = q.N('SeparateXYZ'); q.L(q.N('TexCoord').outputs['Object'], x.inputs[0]); ay = q.M('ABSOLUTE', x.outputs[1]); dz = q.M('POWER', q.M('SUBTRACT', x.outputs[2], z0), 2.); t = 0.
        for y in bx: d = q.M('SQRT', q.M('ADD', q.M('POWER', q.M('SUBTRACT', ay, y), 2.), dz)); t = q.M('ADD', t, q.M('SMOOTH_MIN', 1., q.M('MAXIMUM', 0., q.M('MULTIPLY', q.M('SUBTRACT', .052, d), 60.)), .1))
        q.B.inputs['Emission Color'].default_value = (*c, 1); q.L(q.M('MULTIPLY', t, e), q.B.inputs['Emission Strength']); me.materials.append(q.tayyor())
    me.materials.append(Mt('qora').rang((.012, .012, .013), .55).tayyor()); me.materials.append(Mt('disk').rang((.55, .56, .58), .28, .9).tayyor()); me.polygons.foreach_set('material_index', m); me.validate(); me.shade_smooth()
    try: me.set_sharp_from_angle(angle=math.radians(38))
    except Exception as e: print('sharp', e)
    return me
