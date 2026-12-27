import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np, asos, yuz, sifat
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
PI = math.pi; sm = asos.sm; g_ = lambda P, c, r: np.exp(-(((P - np.array(c)) / np.array(r)) ** 2).sum(-1))
U_ = 'expression/units/caucasian/'
IFODA = {'kulgi': [('mouth-corner-puller', 1.), ('eye-left-slit', .25), ('eye-right-slit', .25)], 'ogiz_och': [('mouth-open', 1.)], 'ogiz_O': [('mouth-pursing', .75), ('mouth-open', .30)], 'xafa': [('mouth-depression', .9)], 'koz_yum_L': [('eye-left-closure', 1.32)], 'koz_yum_R': [('eye-right-closure', 1.32)], 'qosh_kotar': [('eyebrows-left-up', 1.), ('eyebrows-right-up', 1.)], 'qosh_jahl': [('eyebrows-left-down', 1.), ('eyebrows-right-down', 1.)], 'qosh_xafa': [('eyebrows-left-inner-up', 1.), ('eyebrows-right-inner-up', 1.)]}
LR_ = lambda n, w: [(n.replace('*', 'l'), w), (n.replace('*', 'r'), w)]
def model(yosh={'child': 1.}, erkak=1., bosh=1.22, koz=1.10, nishon=(), tabiiy=False, **k):
    """bosh, koz: multfilm nisbati (1 = tabiiy). nishon: [('nose/nose-scale-vert-incr', .4), ...] yuzga o'ziga xoslik beradi"""
    bola_ = sum(yosh.get(y, 0) for y in ('baby', 'child')); qosh = [('head/head-round', .35)] + LR_('eyes/*-eye-scale-incr', .55 + .45 * bola_) + LR_('eyes/*-eye-height2-incr', .6) + LR_('eyes/*-eye-height1-incr', .3) + LR_('eyes/*-eye-height3-incr', .4) + LR_('eyes/*-eye-bag-decr', .8 * bola_) + [('mouth/mouth-lowerlip-volume-incr', .3), ('nose/nose-point-up', .35 * bola_), ('nose/nose-curve-concave', .4 * bola_), ('nose/nose-scale-vert-decr', .2 * bola_)] + LR_('cheek/*-cheek-volume-incr', .35 * bola_) + LR_('cheek/*-cheek-bones-incr', .2) + list(nishon)
    if tabiiy: qosh = list(nishon); bosh = koz = 1.; bola_ = 0
    if bola_ > .5: qosh += [(f"macrodetails/proportions/{'male' if erkak > .5 else 'female'}-child-averagemuscle-averageweight-idealproportions", .5)]
    P, UV, F, FU, G, N, idx = asos.yasa(yosh, erkak, qosh=qosh, **k); el, er = idx('helper-l-eye'), idx('helper-r-eye'); c0 = {s: (P[i].max(0) + P[i].min(0)) / 2 for s, i in ((1, el), (-1, er))}; r0 = np.ptp(P[el], 0)[1] / 2; body = idx('body'); hz = P[body, 1].max(); chin = P[body][(np.abs(P[body, 0]) < .05) & (P[body, 2] > c0[1][2] - .35) & (P[body, 1] < c0[1][1] - .6) & (P[body, 1] > c0[1][1] - 1.35)]; chy = chin[chin[:, 2] > chin[:, 2].max() - .25, 1].min()
    def T(P):
        if tabiiy: return P.copy()
        Q = P.copy()
        for s in (1, -1):
            a = c0[s] + [0, 0, r0 * .92]; dx = P[:, 0] - a[0]; ic = sm(-dx * s / (r0 * 1.2)); d = np.hypot(dx * (1 + .25 * ic), (P[:, 1] - a[1]) * .95); w = 1 - sm((d - r0 * 1.0) / (r0 * 2.4)); wz = 1 - sm((d - r0 * .95) / (r0 * .75)); w = w * sm(s * P[:, 0] / .12); fr = sm((P[:, 2] - (c0[s][2] - r0 * 3)) / (r0 * 1.5)); w, wz = w * fr, wz * fr; ko = np.zeros(len(P), bool); ko[el if s > 0 else er] = True; w[ko] = wz[ko] = 1
            Q[:, :2] += (P - a)[:, :2] * ((koz - 1) * w)[:, None] + np.array([s * .05, .015]) * w[:, None]; Q[:, 2] += (P[:, 2] - a[2]) * (koz - 1) * wz
        m = np.array([0, chy - .15, c0[1][2] - .75]); w = sm((P[:, 1] - (chy - .55)) / .6) * (P[:, 1] > chy - .6); Q += (Q - m) * ((bosh - 1) * w)[:, None]; return Q
    Q = T(P); E = {}
    for n, L in IFODA.items(): E[n] = T(P + sum(w * asos.tgt(U_ + t, N) for t, w in L)) - Q
    E['qosh_jahl'] += sum(np.exp(-(((Q - (s * .17 * bosh, c0[1][1] * 0 + Q[el][:, 1].max() + .27, Q[el][:, 2].max())) / [.20, .16, .5]) ** 2).sum(1))[:, None] * [-s * .035, -.085, .02] for s in (1, -1))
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
    lb = b[(np.linalg.norm((B[b] - m['lab']) / [1, 1, 1], axis=1) < .75)]; kx = m['K']['ogiz_och'][lb]; m['labw'] = lab_top(m, lb); h = b[(B[b, 2] > e[2] - .5) & (B[b, 2] < e[2] + .3)]; x = np.abs(B[h, 0]); m['quloq'] = x.max() - .16; qq = h[x > x.max() - .1]; m['qy'] = B[qq, 1].mean(); return m
def kozlar(m, O):
    for s, n in ((1, 'kozL'), (-1, 'kozR')): c, r = m['koz'][s]; o = O[n] = yuz.koz(s, 0, kes=.25); o.location = c + np.array([0, -.004, 0]); o.scale = (r * 1.13 / yuz.ER,) * 3
    sifat.koz_pardoz(O, ((.012, .005, .002), (.085, .030, .009), (.20, .085, .026)))
def tukla(m, O, qm, zich=1.5, qalin=1., uz_=1.):                               # qosh va kiprik: asos to'rida, mimika bilan yuradi
    B = m['B']; rng = np.random.default_rng(1); b = m['idx']('body'); fs = [f for f, g in zip(m['F'], m['G']) if g == 'body' and B[f][:, 2].mean() > m['chin']]; bv = BVHTree.FromPolygons([V(p) for p in B], fs); tr = cKDTree(B[b]); L = []; root = []; e, r = m['koz'][1]
    for s in (1, -1):
        for i in range(int(620 * zich)):
            t = rng.beta(1.35, 1.3); x = s * (e[0] - r * 1.02 + r * 2.25 * t); z = e[2] + r * (1.50 + .34 * math.sin(PI * min(1, t * .85 + .05)) - .22 * t * t); v = float(np.clip(rng.normal(0, .48), -1.15, 1.15)); z += v * r * .25 * qalin * math.sin(PI * (t * .82 + .12)) ** .7; h = bv.ray_cast(V((x, -9, z)), V((0, 1, 0)))
            if not h[0]: continue
            n = np.array(h[1]); n *= -np.sign(n[1]); a = 1.2 * (1 - t) ** 1.7 + .12 - v * .5 + rng.normal(0, .12); d = np.array([s * math.cos(a), 0, math.sin(a)]); d = d - n * (d @ n) + n * .30; L.append(sifat._tuk(np.array(h[0]) - n * .004, d, r * rng.uniform(.28, .46) * uz_ * (1 - .3 * t), .0016, -n * .35 + np.array([0, 0, -.25]))); root.append((h[0][:], len(L[-1][0])))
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
USLUB = {   # uzunlik: old, tepa, yon, orqa (bosh birligida); tarash yo'nalishi (x, y, z) oldda; ko'tarilish; tutam kuchi; jingalak; chiziq siljishi
    'bola': dict(L=(.40, .44, .20, .22), dir=(.75, -.55, -.10), kot=.62, tut=.50, jing=.0, chiz=0.), 'orqaga': dict(L=(.62, .55, .16, .18), dir=(.25, 1.1, .15), kot=.95, tut=.55, jing=.0, chiz=.02, chakka=.55), 'uzun': dict(L=(1.75, 1.95, 1.7, 1.9), dir=(1.5, .55, -.35), kot=.22, tut=.45, jing=.02, chiz=.03, farq=.06), 'orta': dict(L=(1.0, 1.2, 1.05, 1.05), dir=(1.5, .7, -.3), kot=.25, tut=.45, jing=.03, chiz=.02, farq=-.10), 'bob': dict(L=(.42, .95, .95, .85), dir=(.25, -.6, -.2), kot=.30, tut=.40, jing=.01, chiz=0.),
    'jingalak': dict(L=(.42, .48, .30, .30), dir=(.3, -.3, .2), kot=1.0, tut=.75, jing=.055, chiz=0.), 'keksa': dict(L=(.14, .16, .17, .20), dir=(0, .6, -.2), kot=.25, tut=.12, jing=.0, chiz=.0, kal=True, chakka=.55)}
def soch(m, O, hm, uslub='bola', soni=110000, sid=2, **oz):
    """yo'naltiruvchi tolalar yuzada oqadi, og'irlik bilan tushadi, boshga kirmaydi; bolalari ikki bosqichli tutamlanadi"""
    U = dict(USLUB[uslub], **oz); B = m['B']; rng = np.random.default_rng(sid); e, r = m['koz'][1]; b = [f for f, g in zip(m['F'], m['G']) if g == 'body']; bv = BVHTree.FromPolygons([V(p) for p in B], b); H = B[m['idx']('body')]; top = H[:, 2].max(); H = H[H[:, 2] > e[2] + .2]; c = np.array([0, (H[:, 1].max() + H[:, 1].min()) / 2, e[2] + .15]); hy, hx = np.ptp(H[:, 1]) / 2, np.ptp(H[:, 0]) / 2; hz = top - e[2]; m['bosh_o'] = (c, hx, hy, top)
    def ildiz(p):
        x = abs(p[0]) / hx; y = (p[1] - c[1]) / hy; z = (p[2] - e[2]) / hz; old = .60 + U['chiz'] - .10 * x ** 2 - .05 * math.exp(-(x / .16) ** 2) + .03 * math.sin(p[0] * 9 + 1); yon = .16 - U.get('chakka', .28) * math.exp(-((y + .16) / .12) ** 2) * (x > .6); orqa = -.62; a = sm((y + .62) / .26); d = z - (old * (1 - a) + (yon * (1 - sm((y - .12) / .22)) + orqa * sm((y - .12) / .22)) * a)
        if U.get('kal') and z > .50 + .22 * sm((y - .4) / .4): return -1
        return d + .025 * math.sin(p[0] * 31 + p[2] * 17)
    F = np.array(b); cen = B[F].mean(1); qz = m['quloq']; F = F[cen[:, 2] > e[2] - 1.2]; cen = B[F].mean(1); ok = np.array([ildiz(p) > 0 and not (abs(p[0]) > qz - .14 and abs(p[1] - m['qy'] - .02) < .21 and p[2] < e[2] + .24) for p in cen]); F = F[ok]; A = np.linalg.norm(np.cross(B[F[:, 2]] - B[F[:, 0]], B[F[:, 3]] - B[F[:, 1]]), axis=1)
    def nuqta(n):
        P = []
        while sum(map(len, P)) < n:
            i = rng.choice(len(F), n, p=A / A.sum()); u, v = rng.random((2, n, 1)); f = F[i]; X = (B[f[:, 0]] * (1 - u) + B[f[:, 1]] * u) * (1 - v) + (B[f[:, 3]] * (1 - u) + B[f[:, 2]] * u) * v; d = np.array([ildiz(p) for p in X]); P.append(X[rng.random(n) < sm(d / .07 + .08)])      # chiziqda siyrakroq: keskin chet chiqmaydi
        return np.concatenate(P)[:n]
    gir = np.array([.12 * hx, c[1] + .40 * hy, top]); Kk = 16; NG = 2400; R = nuqta(NG); Gd = np.zeros((NG, Kk, 3)); D = np.array(U['dir'], float); Lo, Lt, Ly, Lq = U['L']; uz = max(U['L']) > .8
    for i, p in enumerate(R):
        y = (p[1] - c[1]) / hy; z = (p[2] - e[2]) / hz; tp = sm((z - .42) / .30); old = sm((-y + .05) / .55) * tp; or_ = sm((y - .2) / .4); L = tp * (Lo * old + Lt * (1 - old)) + (1 - tp) * (Ly * (1 - or_) + Lq * or_); L *= rng.uniform(.9, 1.06) * (1 - .35 * (1 - sm(ildiz(p) / .22)) * (not uz)); st = L / (Kk - 1); fz = rng.normal(0, .13); q = p.copy(); v_ = None
        for j in range(Kk):
            Gd[i, j] = q; h = bv.find_nearest(V(q)); hp, nn = np.array(h[0]), np.array(h[1]); d = np.linalg.norm(q - hp); a = q - gir; a = a / (np.linalg.norm(a) + 1e-6); sw = np.cross(nn, a) * .6 * math.exp(-np.linalg.norm(q - gir) / .45); t = j / (Kk - 1); fl = a * (1 - (.9 if 'farq' in U else .6) * old) + sw * (1 - .8 * ('farq' in U) * old) + (D * [np.sign(p[0] - U['farq']), 1, 1] if 'farq' in U else D) * old + np.array([fz, 0, -.25 - .6 * (1 - tp)]); fl -= nn * (fl @ nn); fl /= np.linalg.norm(fl) + 1e-9; k = U['kot'] * (.35 + .65 * tp) * (1 - t) ** 1.8; g = (.9 if uz else .35) * t * sm(d / .06); w = fl + nn * k + np.array([0, 0, -1.]) * g - nn * .25 * t * (d > .10) * (not uz); w /= np.linalg.norm(w); v_ = w if v_ is None else (v_ * .55 + w * .45); v_ = v_ / np.linalg.norm(v_); q = q + v_ * st; h = bv.find_nearest(V(q)); hp, nn = np.array(h[0]), np.array(h[1]); mn = .010 + .055 * min(1, 2.5 * t) * (.4 + .6 * tp - .25 * uz * tp); s = (q - hp) @ nn
            if s < mn: q = q + nn * (mn - s)
    kt = cKDTree(R); X = nuqta(soni); dd, ii = kt.query(X, 3); w = 1 / (dd + .01); w /= w.sum(1, keepdims=True); W = ((Gd[ii] - Gd[ii][:, :, :1]) * w[..., None, None]).sum(1); P = W + X[:, None]; t = np.linspace(0, 1, Kk)[None, :, None]
    for nc, kk, tar in ((1500, .55, .35), (230, .80, .30)):        # mayda tutam, keyin yirik lok
        cid = rng.choice(soni, nc, replace=False); _, ci = cKDTree(X[cid] * [1, 1, 1.0]).query(X + rng.normal(0, .012, X.shape)); C = P[cid][ci]; ku = U['tut'] * kk * sm(t * 1.4) * rng.uniform(.6, 1.2, (soni, 1, 1)); P = P * (1 - ku) + (C + (X - X[cid][ci])[:, None] * tar * (1 - .7 * t)) * ku
    if U['jing']: fa = rng.uniform(0, 6.3, 1500)[cKDTree(X[rng.choice(soni, 1500, replace=False)]).query(X)[1]]; s = np.linspace(0, 1, Kk)[None] * (P.shape[1] and 1) * max(2.2, np.mean(U['L']) * 9); P[..., 0] += U['jing'] * np.sin(s * 2 * PI * .6 + fa[:, None]) * sm(np.linspace(0, 1, Kk) * 2); P[..., 2] += U['jing'] * .8 * np.cos(s * 2 * PI * .6 + fa[:, None]) * sm(np.linspace(0, 1, Kk) * 2)
    K2 = 18; ox = np.clip(1.04 - rng.gamma(1.8, .075, soni), .45, 1.04); u = np.linspace(0, 1, K2)[None] * ox[:, None]; ix = np.clip(u * (Kk - 1), 0, Kk - 1.001); i0 = ix.astype(int); fr = (ix - i0)[..., None]; a = np.arange(soni)[:, None]; P = P[a, i0] * (1 - fr) + P[a, i0 + 1] * fr; P += (u ** 1.5)[..., None] * rng.normal(0, .010, (soni, 1, 3)); y = rng.random(soni) < .012; P[y] += (u[y] ** 2)[..., None] * rng.normal(0, .05, (y.sum(), 1, 3)); O['sochlar'] = sifat.tolalar('sochlar', P, U.get('rad', .0014) * np.concatenate([np.linspace(1, .9, 11), np.linspace(.85, .08, 7)]), hm); m['ildiz'] = ildiz; return O

def soqol(m, O, hm, soni=42000, L=.35, mor=.16, uchli=.5, sid=5, boy=.32, qul=0., keng=0.):
    """soqol va mo'ylov: jag', iyak va lab ustida; L iyakdagi uzunlik, mor mo'ylov uzunligi"""
    B = m['B']; rng = np.random.default_rng(sid); e, r = m['koz'][1]; lb = m['lab']; bn = m['burun']; F = np.array([f for f, g in zip(m['F'], m['G']) if g == 'body']); c = B[F].mean(1); F = F[(c[:, 2] < bn[2] + .15) & (c[:, 2] > m['chin'] - .45) & (c[:, 1] < m['qy'] + .02)]; nb = np.cross(B[F[:, 2]] - B[F[:, 0]], B[F[:, 3]] - B[F[:, 1]]); A = np.linalg.norm(nb, axis=1); i = rng.choice(len(F), soni * 5, p=A / A.sum()); u, v = rng.random((2, soni * 5, 1)); f = F[i]; X = (B[f[:, 0]] * (1 - u) + B[f[:, 1]] * u) * (1 - v) + (B[f[:, 3]] * (1 - u) + B[f[:, 2]] * u) * v; n = nb[i] / A[i][:, None]; lw = m['labw'][f].max(1); x = np.abs(X[:, 0]); kn = m['quloq']; h = (X[:, 2] - lb[2]); chg = .02 + .62 * sm((x - .30) / (kn - .30)) ** 2.2; jag = sm((chg - h) / .20) * sm((X[:, 2] - m['chin'] + boy - .15 * sm(x / kn)) / .1) * (1 - sm((X[:, 1] - m['qy'] + .02 + qul) / .06) * (qul > 0)); mo = sm((h - .035 + keng * .02) / .03) * sm((bn[2] - .07 + keng * .035 - .16 * x - X[:, 2]) / .05) * sm((.40 - x) / .06) * (X[:, 1] < lb[1] + .3)
    if keng: ust = bn[2] - .06 + .02 * sm((x - .10) / .06) - .20 * np.clip(x - .22, 0, 1); lz = lb[2] + .055 - .10 * x; mo = sm((X[:, 2] - lz) / .02) * sm((ust - X[:, 2]) / .03) * sm((.36 - x) / .06) * (X[:, 1] < lb[1] + .3) * (.55 + .45 * sm(x / .05)); jag = np.maximum(jag, .75 * sm((x - .27) / .04) * sm((.42 - x) / .05) * sm((ust - X[:, 2]) / .05) * (X[:, 2] < lb[2] + .1) * (X[:, 1] < lb[1] + .3)) * (1 - (x > kn - .13) * (h > -.05))
    og = 1 - np.clip(sm((.30 - x) / .05) * sm((h + .10) / .03) * sm((.05 - h) / .03), 0, 1); w = np.clip(np.maximum(jag * og, mo), 0, 1) * np.where(mo > .3, lw < (.6 if keng else .3), lw < .3); k = rng.random(len(X)) < w; X, n, mo, x, h, chg = X[k][:soni], n[k][:soni], mo[k][:soni], x[k][:soni], h[k][:soni], chg[k][:soni]; N = len(X); K = 10; iy = sm((.55 - x) / .5) * sm((lb[2] - .1 - X[:, 2]) / .25); l = np.where(mo > .5, mor, min(L, .10) * (.45 + .55 * sm((chg - h) / .35)) + (L - min(L, .10)) * iy) * rng.uniform(.75, 1.15, N); d = n * .35 + np.where((mo > .5)[:, None], np.c_[np.sign(X[:, 0]) * .8, 0 * x - .1, 0 * x - .75], np.c_[-X[:, 0] * uchli * iy, -.12 * iy, -1. + 0 * x]); d /= np.linalg.norm(d, axis=1, keepdims=True); t = np.linspace(0, 1, K)[None, :, None]; P = X[:, None] + d[:, None] * l[:, None, None] * t + n[:, None] * l[:, None, None] * (.22 * t * (1 - t)) + np.array([0, 0, -.18]) * l[:, None, None] * t ** 2; P[..., 0] -= X[:, :1] * (uchli * iy)[:, None] * t[..., 0] ** 2 * .6
    cid = rng.choice(N, 420, replace=False); _, ci = cKDTree(X[cid]).query(X); ku = (.55 if L > .1 else .06) * t ** 1.2 * rng.uniform(.5, 1.2, (N, 1, 1)); P = P * (1 - ku) + (P[cid][ci] + (X - X[cid][ci])[:, None] * .4) * ku; ph = rng.uniform(0, 6.3, 420)[ci][:, None]; s = np.linspace(0, 1, K)[None] * 7; q_ = 1. if L > .1 else .35; P[..., 0] += q_ * .010 * np.sin(s + ph) * t[..., 0]; P += q_ * t ** 1.5 * rng.normal(0, .010, (N, 1, 3)); O['soqol'] = sifat.tolalar('soqol', P, (.0010 if L > .1 else .00075) * np.linspace(1, .15, K), hm)
def ogiz(m, O):                                    # tish, milk, til: asosdagi yordamchi shakllar, og'iz bilan birga ochiladi
    ti = yuz.mat('tish', (.80, .76, .66), .18, Subsurface_Weight=.25, Subsurface_Scale=.02, Coat_Weight=.4)[0]; tl = yuz.mat('til', (.55, .13, .12), .38, Subsurface_Weight=.4, Subsurface_Scale=.05, Coat_Weight=.3)[0]
    for n, g, mt in (('tish_t', 'helper-upper-teeth', ti), ('tish_p', 'helper-lower-teeth', ti), ('til', 'helper-tongue', tl)): o, u = bolak(n, m, [g], mt); o.data.transform(__import__('mathutils').Matrix.Translation((0, -.075, {'tish_t': -.085, 'tish_p': -.03, 'til': -.03}[n]))); [setattr(v, 'co', v.co + V((0, -.075, {'tish_t': -.085, 'tish_p': -.03, 'til': -.03}[n]))) for kb in o.data.shape_keys.key_blocks for v in kb.data] if o.data.shape_keys else None; o.modifiers.new('s', 'SUBSURF').render_levels = 2; O[n] = o
def romol(m, O, rang_=(.55, .08, .10), gul=(.85, .72, .45), sid=1):
    """ro'mol: boshni o'rab, iyak ostida yig'iladi, yelkaga tushadi. Silindrik to'r, radiusi boshga nur tashlab topiladi"""
    B = m['B']; e, r = m['koz'][1]; bv = BVHTree.FromPolygons([V(p) for p in B], [f for f, g in zip(m['F'], m['G']) if g == 'body']); H = B[m['idx']('body')]; top = H[:, 2].max(); H = H[H[:, 2] > e[2] - .1]; cy = (H[:, 1].max() + H[:, 1].min()) / 2; zb = m['boyin'][2] - .62; N, K = 180, 90; R = np.zeros((K, N)); Z = np.r_[top + .13 - (top + .13 - zb) * np.linspace(0, 1, K) ** 1.25]; A = np.linspace(0, 2 * PI, N, endpoint=False) - PI / 2
    for i, z in enumerate(Z):
        for j, a in enumerate(A): d = V((math.cos(a), math.sin(a), 0)); h = bv.ray_cast(V((0, cy, min(z, top - .02))) + d * 1.9, -d)[0]; R[i, j] = min(1.45, (V((h.x, h.y - cy, 0))).length if h else .05)
    from scipy.ndimage import gaussian_filter, maximum_filter
    R = maximum_filter(R, (3, 5), mode=('nearest', 'wrap')); R = np.array([R[i] if i == 0 else R[i] for i in range(K)])
    for i in range(1, K): R[i] = np.maximum(R[i], R[i - 1] - .055 * (1 if Z[i] < e[2] else .3))
    R = gaussian_filter(R, (2.2, 3.0), mode=('nearest', 'wrap')) + .085 + .05 * sm((m['chin'] - .1 - Z) / .4)[:, None]; tz = top + .12; z0 = tz - .75; i0 = np.argmin(np.abs(Z - z0)); cp = Z > z0; R[cp] = R[i0] * (np.clip(1 - ((Z[cp] - z0) / (tz - z0)) ** 2.3, .0002, 1) ** .5)[:, None]; q = sm((m['chin'] - .05 - Z) / .5)[:, None]; bur = A[None] + .9 * np.clip((m['chin'] - Z) / 1.2, 0, 1)[:, None]; R += q * (.030 * np.sin(bur * 11) + .018 * np.sin(bur * 23 + 1)) + (1 - q) * .010 * np.sin(A[None] * 5 + Z[:, None] * 6)
    P = np.stack([R * np.cos(A), cy + R * np.sin(A), np.repeat(Z[:, None], N, 1)], -1); zc = (e[2] + r * 2.2 + m['chin'] - .12) / 2; b_ = (e[2] + r * 2.2 - m['chin'] + .12) / 2; a_ = m['quloq'] - .16; u = P[..., 0] / a_; w = (P[..., 2] - zc) / b_; el = np.sqrt(np.abs(u) ** 2.3 + np.abs(w) ** 2.3); old = P[..., 1] < cy - .1; ich = old & (el < 1); vs = P.reshape(-1, 3).copy(); I = ich.ravel(); fs = []
    for i in range(K - 1):
        for j in range(N):
            f = [i * N + j, i * N + (j + 1) % N, i * N + N + (j + 1) % N, i * N + N + j]
            if not all(I[f]): fs.append(f)
    E_ = el.ravel()                                # chetdagi nuqtalar aniq ellips ustiga
    for k in np.where(I)[0]:
        if any(1 for d in (-1, 1, -N, N) if 0 <= k + d < len(I) and not I[k + d]) or 1: vs[k, 0] = u.ravel()[k] / max(E_[k], .05) * a_; vs[k, 2] = zc + w.ravel()[k] / max(E_[k], .05) * b_; h = bv.ray_cast(V((vs[k, 0], -9, vs[k, 2])), V((0, 1, 0)))[0]; vs[k, 1] = min(vs[k, 1], (h.y if h else 9) - .05)
    mt = yuz.mat('romol', rang_, .8)[0]; o = O['romol'] = yuz.obj('romol', vs, fs, mt); s = o.modifiers.new('q', 'SOLIDIFY'); s.thickness = .022; s.offset = 1; o.modifiers.new('s', 'SUBSURF').render_levels = 1; t = mt.node_tree; L = t.links.new; c = t.nodes.new('ShaderNodeTexCoord'); v = t.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 4.2; v.inputs['Randomness'].default_value = .35; n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 9; mr = t.nodes.new('ShaderNodeMath'); mr.operation = 'MULTIPLY_ADD'; mr.inputs[1].default_value = .16; L(c.outputs['Object'], v.inputs[0]); L(c.outputs['Object'], n.inputs[0]); L(n.outputs[0], mr.inputs[0]); L(v.outputs[0], mr.inputs[2]); rp = t.nodes.new('ShaderNodeValToRGB'); rp.color_ramp.interpolation = 'CONSTANT'; el_ = rp.color_ramp.elements; el_[0].color = (*gul, 1); el_[1].position = .14; el_[1].color = (.10, .25, .12, 1); x = el_.new(.21); x.color = (*[g * .85 for g in gul], 1); x = el_.new(.30); x.color = (*rang_, 1); L(mr.outputs[0], rp.inputs[0]); L(rp.outputs[0], t.nodes['Principled BSDF'].inputs['Base Color']); sifat.mato_pardoz(mt, 'ip', .7, .35)
def kiyim(m, O, rang_=(.10, .25, .42), yeng=.42, etak=-1.6, yoqa_z=.10, bosh_=.05, mato='trik'):
    """futbolka: zichlashtirilgan tana yuzasi, tekisliklar bilan silliq kesiladi, chetiga hoshiya. yeng: 0..1 yelkadan bilakkacha"""
    import bmesh; B = m['B']; ids = [f for f, g in zip(m['F'], m['G']) if g == 'body']; b = bmesh.new(); vs = [b.verts.new(p) for p in B[:13380]]; [b.faces.new([vs[i] for i in f]) for f in ids]; b.normal_update(); L = m['chin']; bmesh.ops.delete(b, geom=[v for v in b.verts if v.co.z > L + .1 or v.co.z < etak - .3], context='VERTS'); bmesh.ops.subdivide_edges(b, edges=b.edges[:], cuts=1, use_grid_fill=True, smooth=.6); b.normal_update()
    N = {v: v.normal.copy() for v in b.verts}; by = m['boyin'][2]
    for v in b.verts: z = v.co.z; x = abs(v.co.x); past = float(sm((by - .5 - z) / 1.1)); w = math.sin(z * 8 + x * 6) * math.sin(v.co.x * 5 + z * 3.1); v.co += N[v] * (.028 + bosh_ * past * (.5 + .5 * (x < 1)) + .014 * w * float(sm((by - .3 - z) / .5)))
    for _ in range(4): bmesh.ops.smooth_vert(b, verts=[v for v in b.verts if v.co.z < by - .1], factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    kes = lambda co, no: bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=co, plane_no=no, clear_outer=True, dist=1e-5)
    kes((0, m['boyin'][1], by + yoqa_z), (0, -.52, .85)); kes((0, 0, etak), (0, 0, -1)); y0, t0 = m['yelka'], m['tirsak']
    for s in (1, -1): a_, b_ = V(y0 * [s, 1, 1]), V(t0 * [s, 1, 1]); q = a_ + (b_ - a_) * yeng * 1.3; kes(q, (b_ - a_).normalized())
    bmesh.ops.recalc_face_normals(b, faces=b.faces); me = bpy.data.meshes.new('koylak'); hal = []; E = {e for e in b.edges if e.is_boundary}
    while E:                                       # chet halqalari
        e = E.pop(); L_ = [e.verts[0], e.verts[1]]
        while True:
            n = [x for x in L_[-1].link_edges if x in E]
            if not n: break
            E.discard(n[0]); L_.append(n[0].other_vert(L_[-1]))
        if len(L_) > 20: hal.append(np.array([v.co[:] for v in L_[:-1]]))
    b.to_mesh(me); b.free(); o = bpy.data.objects.new('koylak', me); bpy.context.collection.objects.link(o); mt = yuz.mat('koylak', rang_, .9)[0]; me.materials.append(mt); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); s = o.modifiers.new('q', 'SOLIDIFY'); s.thickness = .030; s.offset = 1; o.modifiers.new('s', 'SUBSURF').render_levels = 1; O['koylak'] = o; sifat.mato_pardoz(mt, mato, .8, .5); L_ = []
    for H in hal:
        c = H.mean(0); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[H, H[:1]], axis=0), axis=1))]; t = np.linspace(0, d[-1], 121)[:-1]; Hh = np.r_[H, H[:1]]; H = np.stack([np.interp(t, d, Hh[:, i]) for i in range(3)], 1)
        for _ in range(12): H = H * .5 + (np.roll(H, 1, 0) + np.roll(H, -1, 0)) * .25
        n_ = np.cross(H - c, np.roll(H, -1, 0) - c).sum(0); n_ /= np.linalg.norm(n_); boy = c[2] > by - .3; n_ = n_ * (1 if (n_[2] > 0) == boy else -1) if abs(c[0]) < .3 else n_ * np.sign(n_[0] * c[0]); R_ = H - c; R_ -= n_ * (R_ @ n_)[:, None]; R_ /= np.linalg.norm(R_, axis=1, keepdims=True); eni = .085 if boy else .05; pr = [(-.012, -eni), (.046, -eni), (.056, -eni * .4), (.054, eni * .15), (.034, eni * .42), (-.004, eni * .40), (-.016, 0)]; K = len(pr); N_ = len(H); L_.append(([tuple(H[i] + R_[i] * g + n_ * z) for g, z in pr for i in range(N_)], [[k * N_ + i, k * N_ + (i + 1) % N_, ((k + 1) % K) * N_ + (i + 1) % N_, ((k + 1) % K) * N_ + i] for k in range(K) for i in range(N_)]))
    v, f = yuz.birlash(L_); q = O['hoshiya'] = yuz.obj('hoshiya', v, f, mt); q.modifiers.new('s', 'SUBSURF').render_levels = 1
def bogim(m):                                      # bo'yin, yelka, tirsak: asosdagi bo'g'im belgilaridan
    J = {}; 
    for f, g in zip(m['F'], m['G']):
        if g.startswith('joint-'): J.setdefault(g[6:], set()).update(f)
    m['J'] = {k: m['B'][list(v)].mean(0) for k, v in J.items()}; m['boyin'] = m['J']['neck']; m['yelka'] = m['J']['l-shoulder']; m['tirsak'] = m['J']['l-elbow']; return m
