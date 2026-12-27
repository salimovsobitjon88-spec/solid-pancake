import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, asos, yuz, sifat
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
PI = math.pi; sm = asos.sm; g_ = lambda P, c, r: np.exp(-(((P - np.array(c)) / np.array(r)) ** 2).sum(-1))
U_ = 'expression/units/caucasian/'
IFODA = {'kulgi': [('mouth-corner-puller', 1.), ('eye-left-slit', .25), ('eye-right-slit', .25)], 'ogiz_och': [('mouth-open', 1.)], 'ogiz_O': [('mouth-pursing', 1.), ('mouth-open', .35)], 'xafa': [('mouth-depression', .9)], 'koz_yum_L': [('eye-left-closure', 1.)], 'koz_yum_R': [('eye-right-closure', 1.)], 'qosh_kotar': [('eyebrows-left-up', 1.), ('eyebrows-right-up', 1.)], 'qosh_jahl': [('eyebrows-left-down', 1.), ('eyebrows-right-down', 1.)], 'qosh_xafa': [('eyebrows-left-inner-up', 1.), ('eyebrows-right-inner-up', 1.)]}
def model(bosh=1.30, koz=1.22, **k):
    qosh = [('proportions/x', 0)][:0] + [('macrodetails/proportions/male-child-averagemuscle-averageweight-idealproportions', .5), ('nose/nose-scale-vert-decr', .25), ('nose/nose-point-up', .45), ('nose/nose-volume-incr', .25), ('nose/nose-curve-concave', .4), ('chin/chin-width-decr', .35), ('chin/chin-height-decr', .3), ('cheek/l-cheek-volume-incr', .35), ('cheek/r-cheek-volume-incr', .35), ('eyes/l-eye-scale-incr', 1.7), ('eyes/r-eye-scale-incr', 1.7), ('eyes/l-eye-height1-incr', .7), ('eyes/r-eye-height1-incr', .7), ('eyes/l-eye-height3-incr', .7), ('eyes/r-eye-height3-incr', .7), ('eyes/l-eye-trans-out', .2), ('eyes/r-eye-trans-out', .2), ('eyes/l-eye-bag-decr', 1.), ('eyes/r-eye-bag-decr', 1.), ('eyes/l-eye-bag-in', .6), ('eyes/r-eye-bag-in', .6), ('head/head-round', .5), ('head/head-fat-incr', .15), ('mouth/mouth-scale-horiz-incr', .15), ('mouth/mouth-lowerlip-volume-incr', .35), ('eyes/l-eye-height2-incr', 1.), ('eyes/r-eye-height2-incr', 1.), ('ears/l-ear-scale-incr', .35), ('ears/r-ear-scale-incr', .35)] + k.pop('nishon', [])
    P, UV, F, FU, G, N, idx = asos.yasa(qosh=qosh, **k); el, er = idx('helper-l-eye'), idx('helper-r-eye'); c0 = {s: (P[i].max(0) + P[i].min(0)) / 2 for s, i in ((1, el), (-1, er))}; r0 = np.ptp(P[el], 0)[1] / 2; body = idx('body'); hz = P[body, 1].max(); chin = P[body][(np.abs(P[body, 0]) < .05) & (P[body, 2] > c0[1][2] - .35) & (P[body, 1] < c0[1][1] - .6) & (P[body, 1] > c0[1][1] - 1.35)]; chy = chin[chin[:, 2] > chin[:, 2].max() - .25, 1].min()
    def T(P):
        Q = P.copy()
        for s in (1, -1):
            a = c0[s] + [0, 0, r0 * .92]; dx = P[:, 0] - a[0]; ic = sm(-dx * s / (r0 * 1.2)); d = np.hypot(dx * (1 + .25 * ic), (P[:, 1] - a[1]) * .95); w = 1 - sm((d - r0 * 1.0) / (r0 * 2.4)); wz = 1 - sm((d - r0 * .95) / (r0 * .75)); w = w * sm(s * P[:, 0] / .12); fr = sm((P[:, 2] - (c0[s][2] - r0 * 3)) / (r0 * 1.5)); w, wz = w * fr, wz * fr; ko = np.zeros(len(P), bool); ko[el if s > 0 else er] = True; w[ko] = wz[ko] = 1
            Q[:, :2] += (P - a)[:, :2] * ((koz - 1) * w)[:, None] + np.array([s * .05, .015]) * w[:, None]; Q[:, 2] += (P[:, 2] - a[2]) * (koz - 1) * wz
        m = np.array([0, chy - .15, c0[1][2] - .75]); w = sm((P[:, 1] - (chy - .55)) / .6) * (P[:, 1] > chy - .6); Q += (Q - m) * ((bosh - 1) * w)[:, None]; return Q
    Q = T(P); E = {}
    for n, L in IFODA.items(): E[n] = T(P + sum(w * asos.tgt(U_ + t, N) for t, w in L)) - Q
    ax = lambda A: np.stack([A[:, 0], -A[:, 2], A[:, 1]], 1); ey = {}
    for s, i in ((1, el), (-1, er)): q = ax(Q)[i]; ey[s] = ((q.max(0) + q.min(0)) / 2, np.ptp(q[:, 2]) / 2)
    return dict(B=ax(Q), K={n: ax(d) for n, d in E.items()}, F=F, FU=FU, UV=UV, G=G, idx=idx, koz=ey, chin=chy, N=N)
def bolak(nom, m, guruh, mat, kes=None, kalit=True):
    ids = [i for i, g in enumerate(m['G']) if g in guruh and (kes is None or kes(m['B'][m['F'][i]].mean(0)))]; use = np.unique([v for i in ids for v in m['F'][i]]); mp = {v: k for k, v in enumerate(use)}; o = yuz.obj(nom, m['B'][use], [[mp[v] for v in m['F'][i]] for i in ids], mat); u = o.data.uv_layers.new(name='UVMap'); u.data.foreach_set('uv', np.array([m['UV'][t] for i in ids for t in m['FU'][i]], np.float32).ravel())
    if kalit: yuz.kalit(o, {k: d[use] for k, d in m['K'].items() if np.abs(d[use]).max() > 1e-4}, m['B'][use])
    return o, use
def rang(o, m, use, asosiy=(.62, .345, .225)):
    P = m['B'][use]; X = np.c_[np.abs(P[:, 0]), P[:, 1:]]; e, r = m['koz'][1]; C = np.tile(asosiy, (len(P), 1)).astype(float); lb = m['lab']; bn = m['burun']
    def bo(w, c): nonlocal C; w = np.clip(w, 0, 1)[:, None]; C = C * (1 - w) + np.array(c) * w
    bo(.55 * g_(X, (e[0] + .08, e[1] + .05, bn[2] + .02), (.24, .4, .19)), (.78, .27, .19)); bo(.55 * g_(X, (0, bn[1], bn[2]), (.13, .16, .11)), (.76, .27, .20)); bo(.35 * g_(X, (e[0], e[1] - .1, e[2]), (r * 1.7, .4, r * 1.35)), (.50, .24, .17)); bo(m['labw'][use] * .85, (.60, .19, .165)); bo(.5 * (X[:, 0] > m['quloq']) * sm((X[:, 0] - m['quloq']) / .12), (.74, .28, .21)); a = o.data.color_attributes.new('rang', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[C, np.ones(len(C))].astype(np.float32).ravel())
def lab_top(m, lb):                                # lab chizig'idan halqama-halqa o'sish: yuqori va pastki lab
    B = m['B']; nb = {}
    for f, g in zip(m['F'], m['G']):
        if g == 'body':
            for i in range(len(f)): nb.setdefault(f[i], set()).add(f[i - 1]); nb.setdefault(f[i - 1], set()).add(f[i])
    Kz = m['K']['ogiz_och'][:, 2]; S = set(lb); qat = set(); mn = Kz[lb].min()
    ch = [(i, j) for i in lb for j in lb if i < j and np.linalg.norm(B[i] - B[j]) < .05 and Kz[i] - Kz[j] > -mn * .55 or i < j and np.linalg.norm(B[i] - B[j]) < .05 and Kz[j] - Kz[i] > -mn * .55]; w = np.zeros(m['N']); fr = {v for p in ch for v in p}
    for k, v in enumerate((1, 1, .95, .8, .35)):
        for i in fr: w[i] = max(w[i], v)
        fr = {j for i in fr for j in nb.get(i, ()) if j in S and w[j] == 0}
    return w
def belgi(m):                                      # yuz nuqtalari: lab, burun, quloq
    B = m['B']; b = m['idx']('body'); e, r = m['koz'][1]; f = b[(np.abs(B[b, 0]) < .03) & (B[b, 2] > m['chin']) & (B[b, 2] < e[2]) & (B[b, 1] < e[1] + .1)]; m['burun'] = B[f[B[f, 1].argmin()]]; d = np.linalg.norm(m['K']['kulgi'], axis=1) * 0
    Kb = np.abs(m['K']['ogiz_och'][:, 2]); cand = b[(np.abs(B[b, 0]) < .5) & (B[b, 2] < m['burun'][2] - .1) & (B[b, 1] < e[1] + .25) & (B[b, 2] > m['chin'] + .1)]
    mid = cand[np.abs(B[cand, 0]) < .02]; j = mid[np.argsort(-B[mid, 2])]; fw = mid[B[mid, 1] < m['burun'][1] + .42]; z = B[fw, 2]; k = Kb[fw]; up, lo = z[k < k.max() * .35].min(), z[k > k.max() * .6].max(); m['lab'] = np.array([0, B[fw, 1].min(), (up + lo) / 2]); import json
    W = json.load(open(asos.D + 'mesh_metadata/basemesh_vertex_groups.json')) if os.path.exists(asos.D + 'mesh_metadata/basemesh_vertex_groups.json') else {}; w = np.zeros(m['N'])
    if 'lips' in W:
        for q in W['lips']: a_ = q if isinstance(q, list) else [q, q]; w[a_[0]:a_[-1] + 1] = 1
    lb = b[(np.linalg.norm((B[b] - m['lab']) / [1, 1, 1], axis=1) < .75)]; kx = m['K']['ogiz_och'][lb]; m['labw'] = lab_top(m, lb); h = b[(B[b, 2] > e[2] - .5) & (B[b, 2] < e[2] + .3)]; x = np.abs(B[h, 0]); m['quloq'] = x.max() - .16; return m
def kozlar(m, O):
    for s, n in ((1, 'kozL'), (-1, 'kozR')): c, r = m['koz'][s]; o = O[n] = yuz.koz(s, 0, kes=.25); o.location = c + np.array([0, -.004, 0]); o.scale = (r * 1.13 / yuz.ER,) * 3
    sifat.koz_pardoz(O, ((.012, .005, .002), (.085, .030, .009), (.20, .085, .026)))
def tukla(m, O, qm):                               # qosh va kiprik: asos to'rida, mimika bilan yuradi
    B = m['B']; rng = np.random.default_rng(1); b = m['idx']('body'); fs = [f for f, g in zip(m['F'], m['G']) if g == 'body' and B[f][:, 2].mean() > m['chin']]; bv = BVHTree.FromPolygons([V(p) for p in B], fs); tr = cKDTree(B[b]); L = []; root = []; e, r = m['koz'][1]
    for s in (1, -1):
        for i in range(900):
            t = rng.beta(1.2, 1.25); x = s * (e[0] - r * 1.02 + r * 2.25 * t); z = e[2] + r * (1.50 + .34 * math.sin(PI * min(1, t * .85 + .05)) - .22 * t * t); v = rng.uniform(-1, 1); z += v * r * .165 * math.sin(PI * (t * .82 + .12)) ** .7; h = bv.ray_cast(V((x, -9, z)), V((0, 1, 0)))
            if not h[0]: continue
            n = np.array(h[1]); n *= -np.sign(n[1]); a = 1.2 * (1 - t) ** 1.7 + .12 - v * .5 + rng.normal(0, .12); d = np.array([s * math.cos(a), 0, math.sin(a)]); d = d - n * (d @ n) + n * .22; L.append(sifat._tuk(np.array(h[0]) - n * .004, d, r * rng.uniform(.26, .42) * (1 - .3 * t), .0036, -n * .35 + np.array([0, 0, -.25]))); root.append((h[0][:], len(L[-1][0])))
    v, f = yuz.birlash(L); v = np.array(v); K = {}
    R = np.array([p for p, n in root]); rep = [n for p, n in root]; dd, ii = tr.query(R, 6); w = 1 / (dd + 1e-3); w /= w.sum(1, keepdims=True)
    for k, d in m['K'].items():
        q = (d[b][ii] * w[..., None]).sum(1)
        if np.abs(q).max() > 1e-4: K[k] = np.repeat(q, rep, 0)
    o = O['qosh_t'] = yuz.obj('qosh_t', v, f, qm); yuz.kalit(o, K, v)
    # kiprik: asosdagi kiprik chizig'i bo'ylab alohida tuklar; ildizi ham, uchi ham mimika bilan yuradi
    L, D = [], {k: [] for k in m['K']}; c_ = {1: m['koz'][1], -1: m['koz'][-1]}
    for s, sd in ((1, 'l'), (-1, 'r')):
        c, r = c_[s]
        for q in ('1', '2'):
            Fq = [f for f, g in zip(m['F'], m['G']) if g == f'helper-{sd}-eyelashes-{q}']; X = np.array([sorted(f, key=lambda i: np.linalg.norm(B[i] - c))[:4] for f in Fq]); ust = B[X[:, :2]].mean() if 0 else B[X[:, 0], 2].mean() > c[2]; n = 130 if ust else 26; bd = np.linalg.norm(B[X[:, :2]].mean(1) - c, axis=1); X = X[bd < np.percentile(bd, 50) + .01]
            for i in range(n):
                f = X[rng.integers(len(X))]; u = rng.random(); a0, a1 = f[0], f[1]; b0, b1 = (f[2], f[3]) if np.linalg.norm(B[f[2]] - B[a0]) < np.linalg.norm(B[f[3]] - B[a0]) else (f[3], f[2]); ro = B[a0] * (1 - u) + B[a1] * u; ti = B[b0] * (1 - u) + B[b1] * u; d = ti - ro; d /= np.linalg.norm(d) + 1e-9; t = np.clip(((ro[0] - c[0]) * s / r + 1) / 2, 0, 1); l = r * ((.13 + .15 * t) if ust else .08) * rng.uniform(.8, 1.15); v = sifat._tuk(ro, d + rng.normal(0, .06, 3), l, .0036 if ust else .0022, np.array([0, -.05, .75 if ust else -.3])); L.append(v)
                for k in D: D[k].append(np.repeat((m['K'][k][a0] * (1 - u) + m['K'][k][a1] * u)[None], len(v[0]), 0))
    v, f = yuz.birlash(L); K = {k: np.concatenate(d) for k, d in D.items()}; K = {k: d for k, d in K.items() if np.abs(d).max() > 1e-4}; o = O['kiprik_t'] = yuz.obj('kiprik_t', np.array(v), f, qm); yuz.kalit(o, K, np.array(v))
def soch(m, O, hm, soni=75000, uz=.40, sid=2, soch_chizigi=None):
    """yo'naltiruvchi tolalar: tepadagi girdobdan yuza bo'ylab oqadi, ildizda ko'tariladi, boshga kirib ketmaydi; bolalari tutamlanadi"""
    B = m['B']; rng = np.random.default_rng(sid); e, r = m['koz'][1]; b = [f for f, g in zip(m['F'], m['G']) if g == 'body' and B[f][:, 2].mean() > m['chin'] - .2]; bv = BVHTree.FromPolygons([V(p) for p in B], b); top = B[m['idx']('body'), 2].max(); H = B[m['idx']('body')]; H = H[H[:, 2] > e[2] + .2]; c = np.array([0, (H[:, 1].max() + H[:, 1].min()) / 2, e[2] + .15]); hy = np.ptp(H[:, 1]) / 2; hx = np.ptp(H[:, 0]) / 2
    def ildiz(p): x = abs(p[0]) / hx; y = (p[1] - c[1]) / hy; z = p[2]; old = e[2] + r * 2.95 - .18 * x ** 2; yon = e[2] + r * .75; orqa = e[2] - r * 2.9; a = sm((y + .52) / .28); lim = old * (1 - a) + (yon * (1 - sm((y - .15) / .3)) + orqa * sm((y - .15) / .3)) * a; return z - lim + .03 * math.sin(p[0] * 23) * math.sin(p[0] * 7 + 1)
    F = np.array([f for f in b]); cen = B[F].mean(1); ok = np.array([ildiz(p) > 0 and abs(p[0]) < m['quloq'] + .0 for p in cen]); F = F[ok]; A = np.linalg.norm(np.cross(B[F[:, 2]] - B[F[:, 0]], B[F[:, 3]] - B[F[:, 1]]), axis=1)
    def nuqta(n): i = rng.choice(len(F), n, p=A / A.sum()); u, v = rng.random((2, n, 1)); f = F[i]; return (B[f[:, 0]] * (1 - u) + B[f[:, 1]] * u) * (1 - v) + (B[f[:, 3]] * (1 - u) + B[f[:, 2]] * u) * v
    gir = np.array([.10 * hx, c[1] + .42 * hy, top]); Kk = 14; NG = 2600; R = nuqta(NG); Gd = np.zeros((NG, Kk, 3))
    for i, p in enumerate(R):
        y = (p[1] - c[1]) / hy; old = sm((-y + .25) / .8); q = p.copy(); L = uz * (.74 + .18 * old) * (1 - .62 * sm((e[2] + r * 1.2 - p[2]) / .5)) * rng.uniform(.88, 1.08); st = L / (Kk - 1); fz = rng.normal(0, .12)
        for j in range(Kk):
            Gd[i, j] = q; h = bv.find_nearest(V(q)); n = np.array(q) - np.array(h[0]); d = np.linalg.norm(n); nn = np.array(h[1]); nn *= np.sign(nn @ (np.array(h[0]) - c) + 1e-9); a = q - gir; a = a / (np.linalg.norm(a) + 1e-6); sw = np.cross(nn, a) * .55 * math.exp(-np.linalg.norm(q - gir) / .5); fl = a + sw + np.array([.42 * old + fz, -.55 * old, -.35 - .5 * (1 - old)]); fl -= nn * (fl @ nn); fl /= np.linalg.norm(fl) + 1e-9; t = j / (Kk - 1); lift = (1.0 * old + .42) * (1 - t) ** 1.6 - .30 * t * (d > .05) - .12 * t; v = fl + nn * lift; v /= np.linalg.norm(v); q = q + v * st; h = bv.find_nearest(V(q)); w = q - np.array(h[0]); n2 = np.array(h[1]); n2 *= np.sign(n2 @ (np.array(h[0]) - c) + 1e-9); min_ = .015 + .06 * min(1, 2.5 * t)
            if w @ n2 < min_: q = np.array(h[0]) + n2 * min_
    # tutamlar
    kt = cKDTree(R); nc = 260; cid = rng.choice(NG, nc, replace=False); tc = cKDTree(R[cid]); X = nuqta(soni); dd, ii = kt.query(X, 3); w = 1 / (dd + .01); w /= w.sum(1, keepdims=True); P = (Gd[ii] - Gd[ii][:, :, :1]) ; P = (P * w[..., None, None]).sum(1) + X[:, None]; _, ci = tc.query(X); Ct = Gd[cid][ci]; t = np.linspace(0, 1, Kk)[None, :, None]; kuch = (.62 * sm(t * 1.25) * rng.uniform(.55, 1.15, (soni, 1, 1))); P = P * (1 - kuch) + (Ct + (X - R[cid][ci])[:, None] * (1 - t) * .7) * kuch
    ox = np.clip(1.05 - rng.gamma(2., .07, soni), .5, 1.05); u = np.linspace(0, 1, 16)[None] * ox[:, None]; ix = np.clip(u * (Kk - 1), 0, Kk - 1.001); i0 = ix.astype(int); fr = (ix - i0)[..., None]; a = np.arange(soni)[:, None]; P = P[a, i0] * (1 - fr) + P[a, i0 + 1] * fr; P += (u ** 1.5)[..., None] * rng.normal(0, .012, (soni, 1, 3)); y = rng.random(soni) < .015; P[y] += (u[y] ** 2)[..., None] * rng.normal(0, .06, (y.sum(), 1, 3))
    rad = .0021 * np.concatenate([np.linspace(1, .9, 10), np.linspace(.85, .08, 6)]); O['sochlar'] = sifat.tolalar('sochlar', P, rad, hm); O['bosh_ildiz'] = None; m['ildiz'] = ildiz; return O

def kiyim(m, O, rang_=(.10, .25, .42)):            # futbolka: tana yuzasidan, sal tashqariga, qalinlik va burma bilan
    B = m['B']; fs = [f for f, g in zip(m['F'], m['G']) if g == 'body']; Nn = np.zeros_like(B)
    for f in fs: n = np.cross(B[f[2]] - B[f[0]], B[f[-1]] - B[f[1]]); Nn[f] += n
    Nn /= np.linalg.norm(Nn, axis=1, keepdims=True) + 1e-9; by = m['chin'] - .62; C = B.copy(); d = .045 + .05 * sm((by - B[:, 2]) / 1.6); C += Nn * d[:, None]; w = np.sin(B[:, 2] * 9 + np.abs(B[:, 0]) * 7) * np.sin(B[:, 0] * 5 + B[:, 2] * 3); C += Nn * (.018 * w * sm((by - .3 - B[:, 2]) / .5))[:, None]; q = dict(m, B=C); o, u = bolak('koylak', q, ['body'], yuz.mat('koylak', rang_, .9)[0], lambda c: c[2] < by + .22 * min(1, abs(c[0]) / .5) + .10 * (c[1] > -.6) and c[2] > -1.2 and abs(c[0]) < 1.75, False); s = o.modifiers.new('q', 'SOLIDIFY'); s.thickness = .035; s.offset = 1; o.modifiers.new('s', 'SUBSURF').render_levels = 2; sifat.mato_pardoz(o.data.materials[0], 'trik', .8, .45); O['koylak'] = o
    bv = BVHTree.FromPolygons([V(p) for p in B], fs); c0 = np.array([0, B[m['idx']('body')][(np.abs(B[m['idx']('body'), 2] - by - .1) < .1) & (np.abs(B[m['idx']('body'), 0]) < .5), 1].mean(), 0]); N = 96; vs = []; pr = ((.05, -.13), (.13, -.12), (.15, -.04), (.125, .06), (.07, .075), (.04, .02))
    H = []
    for i in range(N):
        a = 2 * PI * i / N; z = by + .20 * abs(math.cos(a)) ** 1.5 + .16 * max(0, math.sin(a)); d = V((math.cos(a), math.sin(a), 0)); h = bv.ray_cast(V((c0[0], c0[1], z)) + d * 2.2, -d)[0]; R_ = .5 if h is None else (V((h.x - c0[0], h.y - c0[1], 0))).length; H.append((a, min(R_, .72), z))
    R_ = np.array([h[1] for h in H]); [R_.__setitem__(slice(None), (np.roll(R_, 1) + R_ * 2 + np.roll(R_, -1)) / 4) for _ in range(5)]
    for g, zz in pr: vs += [((R_[i] + g) * math.cos(a), c0[1] + (R_[i] + g) * math.sin(a), z + zz) for i, (a, _, z) in enumerate(H)]
    o = O['yoqa'] = yuz.obj('yoqa', vs, [[k * N + i, k * N + (i + 1) % N, ((k + 1) % 6) * N + (i + 1) % N, ((k + 1) % 6) * N + i] for k in range(6) for i in range(N)], O['koylak'].data.materials[0]); o.modifiers.new('s', 'SUBSURF').render_levels = 2
