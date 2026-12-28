"""Videodan olingan mimikani odamga ko'chirish va mimikaga bog'liq ajinlar (dars 53338)"""
import bola, asos, numpy as np, json, math
sm = asos.sm; U = 'expression/units/caucasian/'
# ARKit nomi: (MPFB birligi, kuch, tomon: 0 ikkalasi, 1 chap (+x), -1 o'ng)
XAR = {'eyeBlinkLeft': ('eye-left-closure', 1.32, 0), 'eyeBlinkRight': ('eye-right-closure', 1.32, 0), 'eyeWideLeft': ('eye-left-opened-up', .8, 0), 'eyeWideRight': ('eye-right-opened-up', .8, 0), 'eyeSquintLeft': ('eye-left-slit', .55, 0), 'eyeSquintRight': ('eye-right-slit', .55, 0), 'browDownLeft': ('eyebrows-left-down', .55, 0), 'browDownRight': ('eyebrows-right-down', .55, 0), 'browOuterUpLeft': ('eyebrows-left-extern-up', .75, 0), 'browOuterUpRight': ('eyebrows-right-extern-up', .75, 0), 'browInnerUpL': ('eyebrows-left-inner-up', .9, 0), 'browInnerUpR': ('eyebrows-right-inner-up', .9, 0), 'jawOpen': ('mouth-open', 1.15, 0), 'mouthPucker': ('mouth-pursing', 1.0, 0), 'mouthFunnel': ('mouth-protusion', .8, 0),
       'mouthSmileLeft': ('mouth-corner-puller', 1.1, 1), 'mouthSmileRight': ('mouth-corner-puller', 1.1, -1), 'mouthFrownLeft': ('mouth-depression', .8, 1), 'mouthFrownRight': ('mouth-depression', .8, -1), 'mouthUpperUpLeft': ('mouth-elevation', .6, 1), 'mouthUpperUpRight': ('mouth-elevation', .6, -1), 'mouthLowerDownLeft': ('mouth-depression-retraction', .5, 1), 'mouthLowerDownRight': ('mouth-depression-retraction', .5, -1), 'mouthPressLeft': ('mouth-compression', .5, 1), 'mouthPressRight': ('mouth-compression', .5, -1), 'mouthStretchLeft': ('mouth-retraction', .5, 1), 'mouthStretchRight': ('mouth-retraction', .5, -1), 'noseSneerLeft': ('nose-left-elevation', .8, 0), 'noseSneerRight': ('nose-right-elevation', .8, 0)}
def shakllar(m):
    B = m['B']; tg = {}
    for n, (u, k, t) in XAR.items():
        if u not in tg: d = asos.tgt(U + u, m['N']); tg[u] = np.stack([d[:, 0], -d[:, 2], d[:, 1]], 1)
        w = 1. if not t else sm(.5 + t * B[:, 0] / .30)[:, None]; m['K']['a_' + n] = tg[u] * k * w
def ajin_mat(m, t, B, c, L):                       # peshona, ko'z cheti va burun-lab chizig'i; kuchi 'aj_*' tugunlarida
    N = t.nodes.new; e, r = m['koz'][1]; bn, lb = m['burun'], m['lab']
    def M_(op, *a):
        n = N('ShaderNodeMath'); n.operation = op
        for i, v in enumerate(a): L(v, n.inputs[i]) if hasattr(v, 'links') else setattr(n.inputs[i], 'default_value', v)
        return n.outputs[0]
    def val(nom): v = N('ShaderNodeValue'); v.name = nom; v.outputs[0].default_value = 0; return v.outputs[0]
    s = N('ShaderNodeSeparateXYZ'); L(c, s.inputs[0]); x, y, z = s.outputs; ax = M_('ABSOLUTE', x); no = N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 3.2; no.inputs['Detail'].default_value = 3; L(c, no.inputs['Vector']); q = M_('SUBTRACT', no.outputs[0], .5)
    ch = lambda v, a, b: M_('SMOOTH_MIN', M_('MAXIMUM', M_('DIVIDE', M_('SUBTRACT', v, a), b - a), 0.), 1., .05); old = ch(y, e[1] + .55, e[1] + .25)
    zp = M_('SUBTRACT', z, e[2] + r * 1.9); f = M_('SINE', M_('ADD', M_('MULTIPLY', zp, 2 * math.pi / .125), M_('MULTIPLY', q, 5.5))); f = M_('POWER', M_('MULTIPLY_ADD', f, .5, .5), 5.); pesh = M_('MULTIPLY', M_('MULTIPLY', f, M_('MULTIPLY', ch(zp, .10, .22), ch(zp, .72, .55))), M_('MULTIPLY', ch(ax, .62, .38), old)); pesh = M_('MULTIPLY', pesh, val('aj_pesh'))
    dx, dz = M_('SUBTRACT', ax, e[0] + r * 1.12), M_('SUBTRACT', z, e[2] - .02); an = M_('ARCTAN2', dz, dx); rr = M_('SQRT', M_('ADD', M_('MULTIPLY', dx, dx), M_('MULTIPLY', dz, dz))); g = M_('POWER', M_('MULTIPLY_ADD', M_('SINE', M_('ADD', M_('MULTIPLY', an, 8.5), M_('MULTIPLY', q, 3.))), .5, .5), 6.); kz = M_('MULTIPLY', M_('MULTIPLY', g, M_('MULTIPLY', ch(rr, .07, .13), ch(rr, .27, .15))), ch(dx, .03, .08)); kz = M_('MULTIPLY', kz, val('aj_koz'))
    # burun qanotidan lab burchagiga
    x0, z0, x1, z1 = .175, bn[2] + .02, .36, lb[2] - .02; u = M_('DIVIDE', M_('SUBTRACT', z0, z), z0 - z1); xl = M_('ADD', x0, M_('MULTIPLY', (x1 - x0), M_('POWER', M_('MAXIMUM', u, 0.), .75))); dl = M_('DIVIDE', M_('SUBTRACT', ax, M_('ADD', xl, M_('MULTIPLY', q, .03))), .022); lab = M_('MULTIPLY', M_('EXPONENT', M_('MULTIPLY', M_('MULTIPLY', dl, dl), -1.)), M_('MULTIPLY', M_('MULTIPLY', ch(u, -.05, .2), ch(u, 1.25, .85)), old)); lab = M_('MULTIPLY', lab, val('aj_lab'))
    return M_('MULTIPLY', M_('ADD', M_('ADD', pesh, kz), lab), -1.)
def ajin_kuch(K, k=1.):                            # K: ARKit yoki oddiy nomlar lug'ati
    g = lambda *n: max(K.get(i, 0) for i in n); return dict(aj_pesh=k * .7 * min(1.2, .9 * g('browInnerUp', 'browOuterUpLeft', 'browOuterUpRight', 'qosh_kotar') + .0), aj_koz=k * .28 * min(1.2, .8 * g('mouthSmileLeft', 'mouthSmileRight', 'kulgi') * .7 + .6 * g('eyeSquintLeft', 'eyeSquintRight') * .6 + .25 * g('eyeBlinkLeft', 'koz_yum_L')), aj_lab=k * .8 * min(1.2, .85 * g('mouthSmileLeft', 'mouthSmileRight', 'kulgi') + .5 * g('mouthUpperUpLeft', 'mouthUpperUpRight', 'noseSneerLeft')))
def _tugun(O=None):
    import bpy
    for mt in (O['bosh'].data.materials if O else bpy.data.materials):
        if mt and mt.use_nodes and 'aj_pesh' in mt.node_tree.nodes: return mt.node_tree
def qoy(O, r, d, kadr0=1, boshlash=0., tugash=None, kuch=1., bosh_k=.75, qosh_k=.75, ajin=1., sekin=1., bur=None):
    """d: yuzol.ol natijasi. Har kadrga kalit qo'yadi; tinch holat (eng past 12%) ayiriladi, shunda qosh doim ko'tarilib turmaydi"""
    import bpy; fps = d['fps']; B = np.array(d['B']); R = np.array(d['R']); nm = {n: i for i, n in enumerate(d['nom'])}; a, b = int(boshlash * fps), int((tugash or 1e9) * fps); B, R = B[a:b], R[a:b]; T = len(B); F = bpy.context.scene.render.fps; n = int(T / fps * F * sekin); t = np.linspace(0, T - 1, n); B = np.stack([np.interp(t, np.arange(T), B[:, j]) for j in range(B.shape[1])], 1); R = np.stack([np.interp(t, np.arange(T), R[:, j]) for j in range(3)], 1); C = {k: B[:, i] for k, i in nm.items()}
    for k in C:
        if k.startswith('brow'): C[k] = np.clip(C[k] - np.percentile(C[k], 12), 0, 1) * qosh_k * 1.25
        elif not k.startswith('eyeLook') and not k.startswith('eyeBlink'): C[k] = np.clip(C[k] - .5 * np.percentile(C[k], 8), 0, 1) * kuch
    pas = np.maximum(C['eyeLookDownLeft'], C['eyeLookDownRight'])
    for s in ('Left', 'Right'): C['eyeBlink' + s] = np.clip(np.clip((C['eyeBlink' + s] - .10 - .35 * pas) / .50, 0, 1) + .30 * np.clip(pas - .2, 0, 1), 0, 1)
    C['jawOpen'] = np.clip(C['jawOpen'] - C['mouthClose'], 0, 1) * (1 - .85 * np.clip(C['mouthPucker'], 0, 1))
    C['browInnerUpL'] = C['browInnerUpR'] = C['browInnerUp']; qx = (C['eyeLookOutLeft'] + C['eyeLookInRight'] - C['eyeLookInLeft'] - C['eyeLookOutRight']) / 2; qz = (C['eyeLookUpLeft'] + C['eyeLookUpRight']) / 2 - pas
    fr = np.arange(n) + kadr0
    def yoz(kb, y):
        kb.keyframe_insert('value', frame=int(fr[0])); ad = kb.id_data.animation_data; fc = next(f for l in ad.action.layers for st in l.strips for cb in st.channelbags if cb.slot == ad.action_slot for f in cb.fcurves if f.data_path == kb.path_from_id('value')); fc.keyframe_points.add(n - len(fc.keyframe_points)); fc.keyframe_points.foreach_set('co', np.stack([fr, y], 1).astype(np.float32).ravel()); fc.update()
    for o in O.values():
        ks = getattr(getattr(o, 'data', None), 'shape_keys', None)
        if not ks: continue
        for kb in ks.key_blocks[1:]:
            if kb.name[:2] == 'a_': yoz(kb, C[kb.name[2:]])
            elif kb.name == 'qara_x': kb.slider_min = -1; yoz(kb, np.clip(qx * 1.0, -1, 1))
            elif kb.name == 'qara_z': kb.slider_min = -1; yoz(kb, np.clip(qz * 1.0, -1, 1))
            else: kb.value = 0
    nt = _tugun(O)
    for i in range(0, n, 2):
        for k, v in ajin_kuch({k: C[k][i] for k in C}, ajin).items():
            if nt: s = nt.nodes[k].outputs[0]; s.default_value = v; s.keyframe_insert('default_value', frame=int(fr[i]))
    if bur:                                        # bosh: o'rtacha holatdan og'ishi, bo'yin bilan bo'lishadi
        R0 = np.median(R, 0); D = (R - R0) * bosh_k
        for i in range(0, n, 2):
            x, y, z = D[i]; bur(r, 'head', x * .6, z * .6, y * .6, int(fr[i])); bur(r, 'neck_01', x * .4, z * .4, y * .4, int(fr[i]))
    return n

def gapir(O, a, b, sid=1, asos=None, kuch=1., qadam=2):
    """ovozsiz gapirish: bo'g'inlar 4-6 Hz, gap orasida to'xtash, qosh va ko'z yumish. a-b: kadrlar; asos: doimiy ifoda"""
    import random; from inson import mimk; R = random.Random(sid); f = a; asos = asos or {}; yum = a + R.randint(15, 40); q = 0.
    while f <= b:
        if R.random() < .16: mimk(O, f, **asos); f += R.randint(4, 9)                 # nafas, vergul
        o, d = R.uniform(.12, .42) * kuch, R.random(); k = dict(asos); k['ogiz_och'] = o; k['kulgi'] = asos.get('kulgi', 0) + (R.uniform(.05, .22) if d < .5 else 0); k['ogiz_O'] = R.uniform(.25, .6) * kuch if d > .72 else 0
        if R.random() < .2: q = R.uniform(0, .45)
        k['qosh_kotar'] = q; mimk(O, f, **k); f += R.choice((2, 2, 3)); mimk(O, f, **{**k, 'ogiz_och': o * R.uniform(.1, .4), 'ogiz_O': k['ogiz_O'] * .4}); f += R.choice((2, 3))
    mimk(O, b + 3, **asos)
def kozyum(O, F):                                  # boshqa kalitlarga tegmay ko'z yumish
    for x in O.values():
        ks = getattr(getattr(x, 'data', None), 'shape_keys', None)
        for n in ('koz_yum_L', 'koz_yum_R'):
            if ks and n in ks.key_blocks:
                for f in F:
                    for j, v in ((-3, 0), (0, 1), (1, 1), (5, 0)): ks.key_blocks[n].value = v; ks.key_blocks[n].keyframe_insert('value', frame=f + j)
