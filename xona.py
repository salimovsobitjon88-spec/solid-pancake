"""Uy ichi (xona) sahnasi. O'lcham metrda, z=0 pol, kamera -y tomondan qaraydi (old devor yo'q). xona.xona(milliy=False/True, ...)"""
import bpy, bmesh, math, numpy as np, jihoz as J, uy
from mathutils import Vector as V, Matrix as M
PI = math.pi
def _t(m): t = m.node_tree; return t, t.nodes.new, t.links.new, t.nodes['Principled BSDF']
def parket(a=(.23, .105, .042), b=(.46, .25, .11), eni=.12, boy=.9):
    m = J.mat('parket%g' % a[0], rough=.32, Coat_Weight=.25); t, N, L, B = _t(m); c = N('ShaderNodeTexCoord'); br = N('ShaderNodeTexBrick'); br.offset = .37; br.inputs['Color1'].default_value = (0, 0, 0, 1); br.inputs['Color2'].default_value = (1, 1, 1, 1); br.inputs['Mortar'].default_value = (.5, .5, .5, 1); br.inputs['Scale'].default_value = 1; br.inputs['Mortar Size'].default_value = .0022; br.inputs['Brick Width'].default_value = boy; br.inputs['Row Height'].default_value = eni
    p = N('ShaderNodeMapping'); p.inputs['Scale'].default_value = (1.2, 16, 1); z = N('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = 2.4; z.inputs['Detail'].default_value = 6; z.inputs['Distortion'].default_value = .5; ad = N('ShaderNodeVectorMath'); ad.operation = 'ADD'; sc = N('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs['Scale'].default_value = 31.
    r = N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[0].color = (*a, 1); r.color_ramp.elements[1].position = .7; r.color_ramp.elements[1].color = (*b, 1); h = N('ShaderNodeHueSaturation'); mr = N('ShaderNodeMapRange'); mr.inputs[3].default_value = .72; mr.inputs[4].default_value = 1.12; mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (.05, .022, .01, 1); bu = N('ShaderNodeBump'); bu.invert = True; bu.inputs['Strength'].default_value = .5; bu.inputs['Distance'].default_value = .003
    L(c.outputs['Object'], br.inputs['Vector']); L(br.outputs['Color'], sc.inputs[0]); L(c.outputs['Object'], ad.inputs[0]); L(sc.outputs[0], ad.inputs[1]); L(ad.outputs[0], p.inputs[0]); L(p.outputs[0], z.inputs['Vector']); L(z.outputs[0], r.inputs[0]); L(br.outputs['Color'], mr.inputs[0]); L(mr.outputs[0], h.inputs['Value']); L(r.outputs[0], h.inputs['Color']); L(h.outputs[0], mx.inputs[6]); L(br.outputs['Fac'], mx.inputs[0]); L(mx.outputs[2], B.inputs['Base Color']); L(br.outputs['Fac'], bu.inputs['Height']); L(bu.outputs[0], B.inputs['Normal']); return m
def mato(n, rang, qat=220, kuch=.25, rough=.9):  # to'qima: ikki yo'nalishli to'lqin bump
    if n in bpy.data.materials: return bpy.data.materials[n]
    m = J.mat(n, rang, rough, Sheen_Weight=.35); t, N, L, B = _t(m); c = N('ShaderNodeTexCoord'); z = N('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = qat; b = N('ShaderNodeBump'); b.inputs['Strength'].default_value = kuch; b.inputs['Distance'].default_value = .003; L(c.outputs['Object'], z.inputs[0]); L(z.outputs[0], b.inputs['Height']); L(b.outputs[0], B.inputs['Normal']); return m
def _sil(o, w, s=4, sub=0): return J.bevel(o, w, s, sub)
def yostiq(x, y, z, c, m, bur=(0, 0, 0)):        # yumshoq yostiq: superellips, chetlari yupqa
    f = lambda s: (lambda u, v: (lambda a, b: (a * x / 2 * (1 - .06 * b * b), b * y / 2 * (1 - .06 * a * a), s * z / 2 * ((1 - abs(a) ** 2.6) * (1 - abs(b) ** 2.6)) ** .42))(2 * u - 1, 2 * v - 1)); o = J.bir('y', [J.panjara(18, 18, f(1), m, 0, 1), J.panjara(18, 18, f(-1), m, 0, 1)]); o.data.transform(M.Translation(c) @ M.Rotation(bur[2], 4, 'Z') @ M.Rotation(bur[0], 4, 'X') @ M.Rotation(bur[1], 4, 'Y')); return o
def divan(w=2.1, rang=(.10, .20, .22), yostiqlar=((.72, .33, .07), (.80, .76, .66)), **k):
    m, t = mato('divan%g' % rang[0], rang), J.yogoch(); n = 3 if w > 1.8 else 2; s = (w - .4) / n; L = [J.quti(w, .88, .2, (0, 0, .24), m, .05, 5), J.quti(w - .1, .24, .56, (0, .33, .55), m, .1, 6)] + [J.quti(.2, .9, .36, (q * (w / 2 - .1), 0, .44), m, .085, 6) for q in (1, -1)]
    for i in range(n): x = (i - (n - 1) / 2) * s; a = J.quti(s - .015, .64, .16, (x, -.1, .40), m, .06, 5); L += [a, yostiq(s, .46, .26, (x, .16, .70), m, (PI / 2 - .22, 0, 0))]
    for i, r in enumerate(yostiqlar): L.append(yostiq(.42, .42, .19, ((-1) ** i * (w / 2 - .42), -.02, .67), mato('yos%d%g' % (i, r[0]), r), (PI / 2 - .45, .1 * (-1) ** i, .25 * (-1) ** i)))
    return J.bir('divan', L + [J.aylanma([(.016, 0), (.026, .15)], t, 16, (a * (w / 2 - .12), b * .34, 0)) for a in (1, -1) for b in (1, -1)], **k)
def gilam_mat(a=(.36, .022, .022), b=(.02, .035, .12), c=(.78, .60, .34), W=2.4, D=1.6):
    """naqshli gilam: bitta rasm kodda chiziladi (hoshiya, turunj, bodom gullar)"""
    w, h = 1200, int(1200 * D / W); y, x = np.mgrid[0:h, 0:w].astype(np.float32); u = (x + .5) / w * W - W / 2; v = (y + .5) / h * D - D / 2; C = np.zeros((h, w, 3), np.float32) + a; d = np.minimum(W / 2 - abs(u), D / 2 - abs(v)); q = lambda m, r: C.__setitem__(m, r)
    U, X = abs(u), abs(v); q(np.abs(np.sin(u * 13) * np.sin(v * 13)) > .93, c); q((np.abs(np.sin(u * 13 + PI / 2) * np.sin(v * 13 + PI / 2)) > .96), b)
    R = np.hypot(u / 1.25, v); th = np.arctan2(v, u / 1.25); r0 = .42 * D * (.86 + .10 * np.cos(8 * th) + .04 * np.cos(16 * th)); q(R < r0, c); q(R < r0 - .025, b); q((R < r0 - .06) & (np.cos(16 * th + 22 * R) > .55), c); q(R < r0 * .55, a); q((R < r0 * .52) & (np.cos(8 * th) * .5 + .5 > (R / (r0 * .52)) ** 1.4), c); q(R < r0 * .16, b)
    U2, X2 = W / 2 - U, D / 2 - X; R2 = np.hypot(U2 / 1.25, X2); t2 = np.arctan2(X2, U2 / 1.25); q((R2 < .30 * D * (.9 + .1 * np.cos(8 * t2))), c); q((R2 < .30 * D * (.9 + .1 * np.cos(8 * t2)) - .02), b); q((R2 < .24 * D) & (np.cos(12 * t2 + 15 * R2) > .5), a)
    s = np.where(D / 2 - abs(v) < W / 2 - abs(u), u, v); q(d < .235, c); q(d < .222, b); e = np.abs(((s / .16) % 1) - .5) * .16; q((d < .222) & (np.hypot(e, d - .135) < .052), c); q((d < .222) & (np.hypot(e, d - .135) < .033), a); q((d < .222) & (np.hypot(.08 - e, d - .135) < .022), c); q(d < .055, c); q(d < .043, a); q((d < .043) & (((s / .04) % 1) < .5), b); q(d < .012, b)
    im = bpy.data.images.new('gilam%g' % a[0], w, h); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.concatenate([C, np.ones((h, w, 1), np.float32)], 2).astype(np.float32).ravel()); im.pack(); m = J.mat('gilam%g' % a[0], rough=.95, Sheen_Weight=.5); t, N, L, B = _t(m); g = N('ShaderNodeTexImage'); g.image = im; co = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Location'].default_value = (.5, .5, 0); mp.inputs['Scale'].default_value = (1 / W, 1 / D, 1); z = N('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = 330; bu = N('ShaderNodeBump'); bu.inputs['Strength'].default_value = .5; bu.inputs['Distance'].default_value = .004; L(co.outputs['Object'], mp.inputs[0]); L(mp.outputs[0], g.inputs[0]); L(g.outputs[0], B.inputs['Base Color']); L(co.outputs['Object'], z.inputs[0]); L(z.outputs[0], bu.inputs['Height']); L(bu.outputs[0], B.inputs['Normal']); return m
def gilam(W=2.4, D=1.6, joy=(0, 0, .001), bur=0., tik=False, **r):   # tik=True: devorga
    m = gilam_mat(W=W, D=D, **r); o = J.quti(W, D, .014, (0, 0, .007), m, .005, 2); p = J.mat('popuk', (.72, .62, .46), .9); L = [o] + [J.nay([(s * W / 2, y, .006), (s * (W / 2 + .035), y + .004 * math.sin(y * 90), .008), (s * (W / 2 + .06), y, .003)], .0025, p, 4) for s in (1, -1) for y in np.arange(-D / 2 + .01, D / 2, .022)]; b = J.bir('gilam', L, joy, bur)
    if tik: b.rotation_euler = (PI / 2, 0, 0)
    return b
def parda(w, h, rang, m=None, ochiq=.34, joy=(0, 0, 0)):     # ikki tomonga yig'ilgan to'lqinli parda
    m = m or mato('parda%g' % rang[0], rang, 160, .15); L = []
    for s in (1, -1):
        def f(u, v, s=s): x = w / 2 - u * w * ochiq; g = 1 - .34 * math.exp(-((v - .36) / .16) ** 2); xx = w / 2 - (w / 2 - x) * g; return (s * xx, -.045 * math.sin(u * 2 * PI * 7 + .5 * math.sin(v * 3)) * (.75 + .25 * (1 - v)) - .01, v * h)
        L.append(J.panjara(110, 14, f, m, .004, 1)); L.append(J.nay([(s * (w / 2 + .01), -.06, h * .36), (s * (w / 2 - w * ochiq * .33), -.075, h * .345), (s * (w / 2 - w * ochiq * .68), -.05, h * .36)], .016, J.mat('oltin', (.8, .5, .12), .2, Metallic=1.)))
    return J.bir('parda', L + [J.nay([(-w / 2 - .15, 0, h + .02), (w / 2 + .15, 0, h + .02)], .016, J.mat('oltin', (.8, .5, .12), .2, Metallic=1.))], joy)
def kitob_javon(w=1., h=1.9, d=.3, **k):
    m = J.yogoch(); rng = np.random.default_rng(2); L = [J.quti(.03, d, h, (s * (w / 2 - .015), 0, h / 2), m, .004) for s in (1, -1)] + [J.quti(w - .05, .012, h, (0, d / 2 - .006, h / 2), m, 0)]; n = 5; rg = [(.45, .05, .04), (.04, .12, .3), (.06, .25, .12), (.7, .5, .14), (.75, .72, .64), (.25, .08, .22), (.05, .05, .06)]
    for i in range(n + 1):
        z = .06 + (h - .09) * i / n; L.append(J.quti(w - .05, d, .026, (0, 0, z), m, .003)); x = -w / 2 + .05
        while i < n and x < w / 2 - .09 and rng.random() < .97: q = rng.uniform(.018, .045); b = rng.uniform(.19, .28); c = rng.integers(7); og = rng.uniform(.0, .12) * (rng.random() < .1); L.append(J.quti(q, .19, b, (x + q / 2, .02, z + .013 + b / 2), J.mat('kitob%d' % c, rg[c], .55), .003, 2)); x += q + .002 + (.13 if rng.random() < .06 else 0)
    return J.bir('kitob_javon', L, **k)
def gul_tuvak(h=.9, rang=(.72, .70, .66), **k):
    rng = np.random.default_rng(4); t, b = J.mat('tuvak%g' % rang[0], rang, .5), J.mat('barg_x', (.035, .16, .03), .35, Subsurface_Weight=.1, Subsurface_Scale=.01); L = [J.aylanma([(1e-5, 0), (.10, 0), (.115, .02), (.15, .26), (.16, .28), (.15, .285), (.14, .25), (1e-5, .24)], t, 40, sub=1), J.aylanma([(1e-5, .255), (.142, .25)], J.mat('tuproq', (.05, .03, .02), .95), 24)]
    for i in range(15):
        a = 2.4 * i; l = h * rng.uniform(.55, .95) * (.65 + .35 * i / 15); e = rng.uniform(.25, .6) * (1.25 - i / 15)
        def f(u, v): s = v; r = .02 + l * e * s ** 1.3; z = .25 + l * (s - .28 * e * s ** 3); w = .068 * math.sin(PI * min(1, .06 + s * .95)) ** .8; x = (u - .5) * 2 * w; c, q = math.cos(a), math.sin(a); return (r * c - x * q, r * q + x * c, z + abs(u - .5) * w * .9)
        L.append(J.panjara(4, 14, f, b, .0015, 1))
    return J.bir('gul_tuvak', L, **k)
def osma_chiroq(z=2.7, uz=.7, kuch=2.5, soni=3, r=.12, **k):
    q, s = J.mat('qora_metall', (.02, .02, .022), .4, Metallic=.8), J.mat('abajur%g' % kuch, (.9, .85, .75), .4, Emission_Color=(1, .74, .45, 1), Emission_Strength=kuch); L = [J.quti(.12 + .42 * (soni - 1), .09, .03, (0, 0, z - .015), q, .01)]
    for i in range(soni): x = (i - (soni - 1) / 2) * .4; zz = z - uz + .12 * (i % 2); L += [J.nay([(x, 0, z), (x, 0, zz + r)], .004, q), J.aylanma([(.02, zz + r * .9), (.03, zz + r * 1.15), (1e-5, zz + r * 1.2)], q, 24, (x, 0, 0)), J.aylanma([(1e-5, zz - r)] + [(r * math.sin(b), zz - r * math.cos(b)) for b in np.linspace(.12, PI - .2, 16)], s, 40, (x, 0, 0))]
    return J.bir('osma_chiroq', L, **k)
def korpacha(x=2.2, y=.7, rang=(.45, .03, .10), **k): m = mato('korpa%g' % rang[0], rang, 120, .1, .6); f = lambda u, v: (lambda a, b: (a * x / 2, b * y / 2, .035 + .05 * ((1 - abs(a) ** 6) * (1 - abs(b) ** 4)) ** .5 * (1 - .28 * math.exp(-((math.sin(PI * u * round(x / .28)) / .28) ** 2)))))(2 * u - 1, 2 * v - 1); o = J.panjara(90, 16, f, m, 0, 1); return J.bir('korpacha', [o, J.quti(x, y, .045, (0, 0, .028), m, .02, 4)], **k)
def xona(W=5.4, D=4.4, H=2.75, milliy=False, devor=None, joy=(0, 0, 0), k=1., kun=True, jihozli=True):
    devor = devor or ((.80, .70, .54) if milliy else (.60, .66, .62)); m, o_, sh = J.mat('devor_x%g' % devor[0], devor, .85), J.mat('oq_boyoq', (.86, .86, .84), .5), J.mat('ship', (.88, .87, .84), .9); L = [J.quti(W, D, .1, (0, 0, -.05), parket(), 0), J.quti(W, D, .1, (0, 0, H + .05), sh, 0), J.quti(.12, D, H, (-W / 2 - .06, 0, H / 2), m, 0), J.quti(.12, D, H, (W / 2 + .06, 0, H / 2), m, 0)]
    w, h, z0 = 1.9, 1.45, .85; xd = 0 if milliy else -.9; Y = D / 2 + .06          # orqa devor: deraza o'rni ochiq
    for a, b, c, d in ((-W / 2, xd - w / 2, 0, H), (xd + w / 2, W / 2, 0, H), (xd - w / 2, xd + w / 2, 0, z0), (xd - w / 2, xd + w / 2, z0 + h, H)): L.append(J.quti(b - a, .12, d - c, ((a + b) / 2, Y, (c + d) / 2), m, 0))
    for a, b, c, d in ((xd, w, z0, 0), (xd, w, z0 + h, 0)): L.append(J.quti(w + .1, .16, .05, (xd, Y, b * 0 + c), o_, .008))
    L += [J.quti(.055, .13, h, (xd + s * (w / 2 - .02), Y, z0 + h / 2), o_, .006) for s in (1, -1)] + [J.quti(.05, .07, h, (xd + x, Y, z0 + h / 2), o_, .006) for x in (-w / 6, w / 6)] + [J.quti(w + .3, .3, .045, (xd, D / 2 - .06, z0 - .03), o_, .012)]
    for q, (bx, by, c, r) in enumerate(((W, .022, (0, D / 2 - .011), 0), (.022, D, (-W / 2 + .011, 0), 0), (.022, D, (W / 2 - .011, 0), 0))): L += [J.quti(bx, by, .11, (*c, .055), o_, .006), J.quti(max(bx, .07) if bx < 1 else bx, max(by, .07) if by < 1 else by, .09, (*c, H - .045), o_, .025, 5)]
    if not milliy:                                # devor romlari (molding)
        def rom(x, z, a, b, yon=0):
            for u, v, p, q in ((0, b / 2, a, .025), (0, -b / 2, a, .025), (a / 2, 0, .025, b), (-a / 2, 0, .025, b)):
                L.append(J.quti(p + .025 * (q < p), .02, q + .025 * (q > p), (x + u, D / 2 - .01, z + v), m, .006) if not yon else J.quti(.02, p + .025 * (q < p), q + .025 * (q > p), (yon * (W / 2 - .01), x + u, z + v), m, .006))
        rom(1.45, 1.55, 1.9, 1.9); [rom(y, 1.55, 1.1, 1.9, s) for s in (1, -1) for y in (-1.35, 0, 1.35)]
    b = bpy.data.objects.new('xona', None); bpy.context.collection.objects.link(b)
    if jihozli and not milliy:
        L += [divan(joy=(1.35, D / 2 - .62, 0)), gilam(2.6, 1.8, (.5, .1, .002), a=(.62, .52, .38), b=(.10, .20, .22), c=(.85, .80, .70)), J.stol(.95, .55, .40, joy=(.95, .15, .014)), kitob_javon(joy=(W / 2 - .17, -.7, 0), bur=-PI / 2), gul_tuvak(joy=(-W / 2 + .4, D / 2 - .45, 0)), parda(w + .5, 2.35, (.62, .45, .20), joy=(xd, D / 2 - .13, .06)), osma_chiroq(H, joy=(.9, .15, 0)), J.kreslo((.45, .16, .05), joy=(-1.05, .25, 0), bur=2.2 - PI / 2 - .3, k=1.02)]
        r = J.quti(1.0, .03, .7, (1.45, D / 2 - .03, 1.72), J.yogoch(), .008); L += [r, J.quti(.9, .01, .6, (1.45, D / 2 - .05, 1.72), manzara(), 0), J.piyola(joy=(.8, .12, .435), k=1.5), J.piyola(joy=(1.15, .25, .435), k=1.5), J.sham(joy=(.98, .02, .435))]
    if jihozli and milliy:
        L += [gilam(3.6, 2.5, (0, -.1, .002)), J.xontaxta(1.2, .85, joy=(0, .15, .015)), parda(w + .5, 2.35, (.50, .05, .06), joy=(xd, D / 2 - .13, .06)), osma_chiroq(H, .55, soni=1, r=.17, joy=(0, .15, 0)), gilam(1.9, 1.25, (-W / 2 + .02, .1, 1.5), a=(.03, .06, .16), b=(.36, .03, .03))]; L[-1].rotation_euler = (PI / 2, 0, PI / 2)
        for i, (x, y, r, l, q) in enumerate(((0, 1.0, 0, 2.3, (.45, .03, .10)), (-1.15, .1, PI / 2, 1.6, (.03, .16, .36)), (1.15, .1, PI / 2, 1.6, (.05, .27, .12)))): L.append(korpacha(l, .68, q, joy=(x, y, .015), bur=r))
        L += [yostiq(.5, .36, .22, (x, 1.24, .22), mato('bolish%d' % i, r), (PI / 2 - .5, 0, .1 * (i - 1))) for i, (x, r) in enumerate(((-.7, (.72, .45, .08)), (0, (.10, .30, .32)), (.7, (.60, .08, .20))))]; L += [J.piyola(joy=(x, y, .355), k=1.6) for x, y in ((-.35, 0), (.3, -.1), (.35, .35), (-.3, .38))] + [choynak(joy=(0, .15, .355), k=1.35), non(joy=(-.02, -.12, .357))]
        # taxmon: devordagi tokcha va taxlangan ko'rpalar
        x0 = W / 2 - .28; L += [J.quti(.5, 1.5, .5, (x0, .75, .25), J.yogoch(), .012)] + [J.quti(.46, 1.36, .085, (x0, .75, .545 + i * .088), mato('korpa_t%d' % (i % 5), ((.5, .03, .08), (.03, .16, .36), (.75, .5, .1), (.05, .27, .12), (.4, .06, .28))[i % 5], 120, .1, .6), .035, 5) for i in range(8)]
    for o in L: o.parent = b
    if kun:                                       # deraza ortidan quyosh va osmon yorug'ligi (portal o'rniga katta Area)
        for n, t, c, e, s, r, g in (('osmon_nuri', 'AREA', (xd, D / 2 + .5, z0 + h / 2 + .1), 300, w, (-PI / 2, 0, 0), (.80, .90, 1)), ('oldi_nuri', 'AREA', (0, -D / 2 - 1.2, H * .75), 135, 3.4, (1.25, 0, 0), (1, .93, .84))):
            l = bpy.data.objects.new(n, bpy.data.lights.new(n, t)); l.data.energy = e * k * k; l.data.size = s * k; l.data.color = g; l.location = c; l.rotation_euler = r; l.visible_camera = False; bpy.context.collection.objects.link(l); l.parent = b
        l = bpy.data.objects.new('quyosh_x', bpy.data.lights.new('quyosh_x', 'SUN')); l.data.energy = 5; l.data.angle = .02; l.data.color = (1, .86, .66); l.rotation_euler = V((.38, -1, -.72)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(l); l.parent = b
        f = J.quti(9, .02, 5, (xd, D / 2 + 4, 2.), manzara('tashqi', 1.6), 0); f.parent = b; f.visible_shadow = False
    b.location = joy; b.scale = (k,) * 3; return b
def manzara(n='rasm', nur=0.):                     # kodda chizilgan tog'li manzara
    if n in bpy.data.materials: return bpy.data.materials[n]
    w, h = 900, 600; v, u = np.mgrid[0:h, 0:w].astype(np.float32); u /= w; v /= h; C = np.array([.80, .62, .42]) * (1 - v[..., None]) + np.array([.20, .42, .72]) * v[..., None]; C[np.hypot((u - .7) * 1.5, v - .68) < .05] = (1, .86, .55); rng = np.random.default_rng(6)
    for i in range(5):
        y = .62 - .11 * i + sum(rng.uniform(.3, 1) * (.075 - .008 * i) / (j + 1) ** 1.1 * np.sin(2 * PI * (j + 1) * u * (1 + .3 * i) + rng.uniform(0, 6)) for j in range(9)); C[v < y] = [(.36, .46, .62), (.24, .36, .46), (.14, .28, .26), (.10, .24, .12), (.06, .17, .05)][i]
    im = bpy.data.images.new(n, w, h); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_set(np.concatenate([C, np.ones((h, w, 1))], 2).astype(np.float32).ravel()); im.pack(); m = J.mat(n, rough=.6); t, N, L, B = _t(m); g = N('ShaderNodeTexImage'); g.image = im; c = N('ShaderNodeTexCoord'); s = N('ShaderNodeSeparateXYZ'); q = N('ShaderNodeCombineXYZ'); L(c.outputs['Generated'], s.inputs[0]); L(s.outputs[0], q.inputs[0]); L(s.outputs[2], q.inputs[1]); L(q.outputs[0], g.inputs[0]); L(g.outputs[0], B.inputs['Base Color'])
    if nur: L(g.outputs[0], B.inputs['Emission Color']); B.inputs['Emission Strength'].default_value = nur
    return m
def choynak(**k):
    m, g = J.mat('chinni', (.86, .87, .88), .12, Coat_Weight=.6), J.mat('kok_naqsh', (.02, .09, .42), .15, Coat_Weight=.6); L = [J.aylanma([(1e-5, 0), (.04, 0), (.045, .006), (.07, .03), (.08, .06), (.07, .095), (.042, .118), (.036, .122), (1e-5, .124)], m, 48, sub=2), J.aylanma([(.038, .122), (.036, .130), (.012, .138), (.009, .145), (.014, .153), (.010, .162), (1e-5, .164)], g, 32, sub=1), J.nay([(.065, 0, .045), (.10, 0, .062), (.118, 0, .095), (.138, 0, .118)], [.019, .014, .010, .0085], m, 16), J.nay([(-.06, 0, .092), (-.10, 0, .102), (-.118, 0, .078), (-.105, 0, .048), (-.07, 0, .036)], .007, m, 12)]
    return J.bir('choynak', L + [J.nay([(r * math.cos(a), r * math.sin(a), z) for a in np.linspace(0, 2 * PI, 48, endpoint=False)], .0018, g, yopiq=True) for r, z in ((.0785, .045), (.0765, .082))], **k)
def non(r=.15, **k): m = J.mat('non', (.60, .28, .07), .55, Subsurface_Weight=.2, Subsurface_Scale=.01); u = J.mat('sedana', (.02, .015, .01), .6); rng = np.random.default_rng(1); o = J.aylanma([(1e-5, .002), (r * .9, 0), (r, .018), (r * .94, .036), (r * .72, .040), (r * .5, .018), (1e-5, .014)], m, 48, f=lambda a, i: 1 + .02 * math.sin(9 * a) * (i > 1), sub=2); return J.bir('non', [o] + [J.quti(.0035, .002, .0015, (q * math.cos(a), q * math.sin(a), .0165), u, .0004, 2) for q, a in zip(rng.uniform(0, r * .45, 40), rng.uniform(0, 6.3, 40))], **k)
