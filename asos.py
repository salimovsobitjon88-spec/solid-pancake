"""MakeHuman/MPFB (CC0) asos to'ridan multfilm odami. Blender qo'shimchasiz: base.obj + target fayllari."""
import gzip, os, numpy as np
D = os.environ.get('MPFB', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'odam_asos') + '/')
def obj():
    V, UV, F, FU, G, g = [], [], [], [], [], ''
    for l in open(D + '3dobjs/base.obj'):
        p = l.split()
        if not p: continue
        if p[0] == 'v': V.append([float(x) for x in p[1:4]])
        elif p[0] == 'vt': UV.append([float(x) for x in p[1:3]])
        elif p[0] == 'g': g = p[1]
        elif p[0] == 'f': q = [x.split('/') for x in p[1:]]; F.append([int(x[0]) - 1 for x in q]); FU.append([int(x[1]) - 1 for x in q]); G.append(g)
    return np.array(V), np.array(UV), F, FU, G
def tgt(n, N):
    f = D + 'targets/' + n + '.target.gz'; d = np.zeros((N, 3))
    for l in gzip.open(f, 'rt'):
        if l[0] in '#\n': continue
        p = l.split(); d[int(p[0])] = [float(x) for x in p[1:4]]
    return d
sm = lambda t: (lambda t: t * t * (3 - 2 * t))(np.clip(t, 0, 1))
def yasa(yosh={'child': 1.}, erkak=1., irq=(.55, .45, 0), qosh=(), vazn=0., mushak=0.):
    """yosh: {'baby','child','young','old': ulush}; erkak 0..1; vazn, mushak -1..1. Shakllar aralashtiriladi"""
    P0, UV, F, FU, G = obj(); N = len(P0); P = P0.copy(); idx = lambda *n: np.unique([i for f, g in zip(F, G) if g in n for i in f]); q = lambda v, nm: {('min' if v < 0 else 'max') + nm: abs(v), 'average' + nm: 1 - abs(v)}
    for y, wy in yosh.items():
        for j, wj in (('male', erkak), ('female', 1 - erkak)):
            if wy * wj < 1e-3: continue
            for r, w in zip(('asian', 'caucasian', 'african'), irq):
                if w: P += w * wy * wj * tgt(f'macrodetails/{r}-{j}-{y}', N)
            for m, wm in q(mushak, 'muscle').items():
                for v, wv in q(vazn, 'weight').items():
                    if wm * wv > 1e-3: P += wm * wv * wy * wj * tgt(f'macrodetails/universal-{j}-{y}-{m}-{v}', N)
    for n, w in qosh: P += w * tgt(n, N)
    return P, UV, F, FU, G, N, idx
