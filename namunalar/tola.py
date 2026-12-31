"""Tayyor soch bichimidan haqiqiy tolalar: suratdagi yo'nalish maydoni bo'yicha yuzada o'stiriladi"""
from inson import *
import cv2
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def _moslash(m, p, a):
    R = a['_REFS'].astype(int); w = a['_REFW']; of = a['_OFFS'] * 10; B = m['B']; MH = np.stack([B[:, 0], B[:, 2], -B[:, 1]], 1); s = np.array([abs(MH[x, k] - MH[y, k]) / (d * 10) for k, (x, y, d) in enumerate(p['scale'])]); Q = (MH[R] * w[..., None]).sum(1) + of * s; return np.stack([Q[:, 0], -Q[:, 2], Q[:, 1]], 1)
def _xarita(Q, uv, F, N):                          # UV -> 3D joy xaritasi
    P = np.zeros((N, N, 3)); M_ = np.zeros((N, N), bool); T = uv * (N - 1)
    for f in F:
        t = T[f]; x0, y0 = np.floor(t.min(0)).astype(int); x1, y1 = np.ceil(t.max(0)).astype(int); x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, N - 1), min(y1, N - 1); d = (t[1, 1] - t[2, 1]) * (t[0, 0] - t[2, 0]) + (t[2, 0] - t[1, 0]) * (t[0, 1] - t[2, 1])
        if abs(d) < 1e-9 or x1 < x0 or y1 < y0: continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1)); a = ((t[1, 1] - t[2, 1]) * (X - t[2, 0]) + (t[2, 0] - t[1, 0]) * (Y - t[2, 1])) / d; b = ((t[2, 1] - t[0, 1]) * (X - t[2, 0]) + (t[0, 0] - t[2, 0]) * (Y - t[2, 1])) / d; c = 1 - a - b; k = (a > -.02) & (b > -.02) & (c > -.02); P[Y[k], X[k]] = a[k][:, None] * Q[f[0]] + b[k][:, None] * Q[f[1]] + c[k][:, None] * Q[f[2]]; M_[Y[k], X[k]] = True
    return P, M_
def _yonalish(nom, N):
    g = cv2.imread(A + PRX['hair', nom]['texture'], -1); al = g[..., 3].astype(np.float32) / 255 if g.shape[2] == 4 else np.ones(g.shape[:2], np.float32); q = cv2.cvtColor(g[..., :3], cv2.COLOR_BGR2GRAY).astype(np.float32) / 255 * al; q = q - cv2.GaussianBlur(q, (0, 0), 6); gx, gy = cv2.Sobel(q, 5, 1, 0), cv2.Sobel(q, 5, 0, 1); S = [cv2.GaussianBlur(x, (0, 0), 9) for x in (gx * gx, gy * gy, gx * gy)]; an = .5 * np.arctan2(2 * S[2], S[0] - S[1]) + PI / 2; c2, s2 = np.cos(2 * an), np.sin(2 * an); ko = np.sqrt((S[0] - S[1]) ** 2 + 4 * S[2] ** 2) / (S[0] + S[1] + 1e-6); rs = lambda x: cv2.resize(x, (N, N), interpolation=cv2.INTER_AREA)
    c2, s2 = rs(cv2.GaussianBlur(c2 * ko, (0, 0), 5)), rs(cv2.GaussianBlur(s2 * ko, (0, 0), 5)); an = .5 * np.arctan2(s2, c2); return np.stack([np.cos(an), np.sin(an)], -1), rs(al), rs(q)
def tolali(m, O, nom, hm, soni=110000, uz=.36, yon_uz=.16, kot=.10, rad=.00075, tut=.45, jing=.0, sid=1, uzun=False, orqa=False, K=12, chet=13., xil=.2):
    """uz: tepada tola uzunligi, yon_uz: chakkada; kot: ko'tarilish; tut: tutamlanish; uzun=True: lentalar oxirigacha"""
    p = PRX['hair', nom]; a, F = glb(p['file']); Q = _moslash(m, p, a); uv = a['TEXCOORD_0']; n = len(uv); rng = np.random.default_rng(sid); D, al, _ = _yonalish(nom, 512); _, lb = connected_components(coo_matrix((np.ones(len(F) * 3), (F.ravel(), np.roll(F, 1, 1).ravel())), (n, n)), False); cn = np.bincount(lb); e, r_ = m['koz'][1]; H = m['B'][:13380]; H = H[H[:, 2] > e[2]]; top = H[:, 2].max(); mk = np.array([0, (H[:, 1].min() + H[:, 1].max()) / 2, e[2] + .35])
    bv = BVHTree.FromPolygons([V(x) for x in m['B'][:13380]], [f for f, g in zip(m['F'], m['G']) if g == 'body']); parts = []; ar = []
    N = 512; gr = [np.where(cn[lb] >= 0)[0]] if not uzun else [np.where(lb == j)[0] for j in range(len(cn)) if cn[j] > 12]
    for g in gr:
        q = np.isin(F[:, 0], g); f = F[q]; Pm, Mk = _xarita(Q, uv, f, N); Mk &= al > .35
        if Mk.sum() < 20: continue
        Pu = np.gradient(Pm, axis=1) * (N - 1); Pv = np.gradient(Pm, axis=0) * (N - 1); ich = cv2.erode(Mk.astype('u1'), np.ones((3, 3))) > 0; nr = np.cross(Pu, Pv); A_ = np.linalg.norm(nr, axis=-1) * ich; A_ = np.minimum(A_, np.percentile(A_[ich], 97) if ich.any() else 0); nr /= np.linalg.norm(nr, axis=-1, keepdims=True) + 1e-9
        if not uzun:                                # soch chizig'i: chetda siyrak va notekis, ichkariga zichlashadi
            ds = cv2.distanceTransform(Mk.astype('u1'), cv2.DIST_L2, 5); no = cv2.GaussianBlur(rng.normal(0, 1, (N, N)).astype(np.float32), (0, 0), 5); no /= no.std(); old = (Pm[..., 1] < mk[1] - .1) | (Pm[..., 2] < e[2] + .4); A_ = A_ * np.where(old, sm((ds + 2.5 * no - 1) / chet) ** 1.5, 1); DS = np.where(old, np.clip(ds / chet, .35, 1), 1)
        else: DS = np.ones((N, N))
        nr *= np.sign(((Pm - mk) * nr).sum(-1, keepdims=True)) + 1e-9; parts.append((Pm, ich, Pu, Pv, nr, A_, DS)); ar.append(A_.sum())
    ar = np.array(ar) / sum(ar); C, L_ = [], []
    for (Pm, ich, Pu, Pv, nr, A_, DS), w in zip(parts, ar):
        k = int(soni * w)
        if k < 5: continue
        ij = rng.choice(N * N, k, p=(A_ / A_.sum()).ravel()); y, x = (ij // N + rng.random(k) - .5), (ij % N + rng.random(k) - .5); at = lambda Z, y, x: Z[np.clip(np.round(y).astype(int), 0, N - 1), np.clip(np.round(x).astype(int), 0, N - 1)]
        p0 = at(Pm, y, x); zt = np.clip((p0[:, 2] - e[2] - .15) / (top - e[2] - .25), 0, 1); l = (yon_uz + (uz - yon_uz) * sm(zt)) * rng.uniform(1.0 - xil - .05, 1.0 + xil - .05, k) * at(DS, y, x); l = l if not uzun else np.full(k, uz) * rng.uniform(.8, 1.1, k); st = l / (K - 1); X = np.zeros((k, K, 3)); cur = p0.copy(); tirik = np.ones(k, bool); v3 = np.zeros((k, 3)); off = rng.normal(0, .012 if not uzun else .03, k) - (.02 if not uzun else 0)
        # oldindan ma'lum oqim: tepada oldga, yonda va orqada pastga
        rel = p0 - mk; pr = np.stack([rel[:, 0] * .25, np.where(rel[:, 1] < .2, -.8, .3) * sm(zt), -1.1 + .8 * sm(zt)], 1); pr = np.tile([0, 0, -1.], (k, 1)) if uzun else pr
        if orqa: pr = np.stack([rel[:, 0] * .3 + .8 * sm(zt), 1.2 * sm(zt + .2), -.9 * (1 - sm(zt))], 1)
        for j in range(K):
            X[:, j] = cur + at(nr, y, x) * (off + kot * (j / (K - 1)) ** 1.3 * sm(zt + .25))[:, None]; d = at(D, y, x); pu, pv = at(Pu, y, x), at(Pv, y, x); d3 = pu * d[:, :1] + pv * d[:, 1:]; ref = np.where(np.abs(v3).sum(1, keepdims=True) > 0, v3, pr); sg = np.sign((d3 * ref).sum(1)); sg[sg == 0] = 1; sp = np.linalg.norm(d3, axis=1) + 1e-6; du = d * (sg / sp * st)[:, None]; ny, nx = y + du[:, 1] * (N - 1), x + du[:, 0] * (N - 1); ok = at(ich, ny, nx) & tirik; nv = d3 * (sg / sp)[:, None]; v3 = np.where(ok[:, None], np.where(np.abs(v3).sum(1, keepdims=True) > 0, v3 * .5 + nv * .5, nv), v3 * .97 + np.array([0, 0, -.06])); y, x = np.where(ok, ny, y), np.where(ok, nx, x); cur = np.where(ok[:, None], at(Pm, y, x) * .7 + (cur + v3 * st[:, None]) * .3, cur + v3 * (st * (.10 if uzun else 1.))[:, None]); tirik &= ok | (j < 2)
        C.append(X); L_.append(l)
    X = np.concatenate(C); t = np.linspace(0, 1, K)
    if uzun: X = X[np.linalg.norm(X[:, -1] - X[:, 0], axis=1) > .35]
    k = len(X)
    for _ in range(2): X[:, 1:-1] = X[:, 1:-1] * .5 + (X[:, 2:] + X[:, :-2]) * .25
    for nc, kk in ((max(300, k // 45), .55), (max(80, k // 420), .7)):
        ci = rng.choice(k, nc, replace=False); mid = X[:, K // 2]; _, j = cKDTree(mid[ci]).query(mid + rng.normal(0, .008, mid.shape)); w = (tut * kk * sm(t * 1.25) * rng.uniform(.4, 1.2, (k, 1)))[..., None]; X = X * (1 - w) + (X[ci][j] + (X[:, :1] - X[ci][j][:, :1]) * .55) * w
    if jing: f = rng.uniform(0, 6.3, (max(80, k // 200), 3))[cKDTree(X[rng.choice(k, max(80, k // 200), replace=False), 0]).query(X[:, 0])[1]]; s = t[None] * np.linalg.norm(np.diff(X, axis=1), axis=-1).sum(1)[:, None]; X += jing * t[None, :, None] * np.stack([np.sin(s * 9 + f[:, :1]), np.cos(s * 9 + f[:, 1:2]), np.sin(s * 7 + f[:, 2:])], -1)
    X += (t ** 1.4)[None, :, None] * rng.normal(0, .009 + .05 * max(0, xil - .2), (k, 1, 3)); y = rng.random(k) < .02; X[y] += (t ** 2)[None, :, None] * rng.normal(0, .05, (y.sum(), 1, 3))
    for i in np.where((X[:, :, 2] > e[2] - 1.).any(1))[0][:0]: pass
    O['sochlar'] = sifat.tolalar('sochlar', X, rad * np.interp(t, [0, .6, 1], [1, .95, .12]), hm); return X
def farqli(m, O, hm, soni=60000, uz=3.0, rad=.0012, farq=.18, tolqin=.035, hajm=.12, sid=3, K=30, ng=2600):   # uzun ochiq soch, yon farqli: yo'naltiruvchi tolalar bosh yuzasi bo'ylab sirpanib tushadi, yuz ochiq qoladi, qolganlari ularga ergashadi
    rng = np.random.default_rng(sid); e = m['koz'][1][0]; B = m['B'][:13380]; F = [f for f, g in zip(m['F'], m['G']) if g == 'body']; bv = BVHTree.FromPolygons([V(x) for x in B], F); H = B[B[:, 2] > e[2]]; cy = (H[:, 1].min() + H[:, 1].max()) / 2
    chiz = lambda az: np.interp(az, [0, 25, 48, 66, 80, 100, 130, 180], [.70, .69, .56, .30, -.05, .02, -.45, -.72])   # soch chizig'i: old tomondan burchak -> ko'zdan balandlik
    tri = np.array([t for f in F for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))[:len(f) - 2] if B[f[0], 2] > e[2] - 1.1 and abs(B[f[0], 0]) < 1.]); T = B[tri]; nr = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(nr, axis=1)
    def ildiz(k, chek=0): i = rng.choice(len(T), k * (40 if chek else 5), p=ar / ar.sum()); u, v = rng.random((2, len(i))); q = u + v > 1; u[q], v[q] = 1 - u[q], 1 - v[q]; p = T[i, 0] + u[:, None] * (T[i, 1] - T[i, 0]) + v[:, None] * (T[i, 2] - T[i, 0]); az = np.degrees(np.arctan2(np.abs(p[:, 0]), -(p[:, 1] - cy))); d = p[:, 2] - e[2] - chiz(az) - rng.normal(0, .035, len(p)); return p[((d > 0) & (np.abs(p[:, 0]) < .80)) if not chek else ((d > -.02) & (np.abs(p[:, 0] - farq) < .09) & (az < 95)) if chek == 1 else ((d > -.075) & (d < .07) & (az < 84) & (np.abs(p[:, 0]) < .80))][:k]
    G = ildiz(ng); n = len(G); fx = lambda p: farq + .03 * np.sin(p[:, 1] * 9) + .02 * np.sin(p[:, 1] * 23 + 1); s = np.where(G[:, 0] > fx(G), 1., -1.); od = sm((cy + .25 - G[:, 1]) / .45); s0 = s; s = s * od + (1 - od) * np.clip(G[:, 0] / .75, -1, 1) * .8; z0 = G[:, 2] - e[2]; tepa = sm((z0 - .3) / .6); old = sm((cy + .25 - G[:, 1]) / .7); off = hajm * (.25 + .75 * rng.random(n)) * (.55 + .45 * tepa); L = uz * rng.uniform(.88, 1.06, n); st = L / (K - 1); X = np.zeros((n, K, 3)); X[:, 0] = G; cur = G.copy(); v = np.stack([s * (.35 + .75 * tepa), .15 + .75 * old, .35 * tepa - .35 * (1 - tepa)], 1); v /= np.linalg.norm(v, axis=1, keepdims=True); oldga = rng.random(n) < .45 * old + .12
    for j in range(1, K):
        h = cur[:, 2] - e[2]; g = np.stack([s * .10 * (h > -.6), .5 * sm((cy + .35 - cur[:, 1]) / .6) * (h > -1.3) + np.where(h < -1.2, np.where(oldga, -.35, .20), 0), np.full(n, -1.)], 1); g[:, 0] -= np.where(h < -1.0, np.sign(cur[:, 0]) * 1.6 * np.maximum(np.abs(cur[:, 0]) - .62, 0) + np.where(cur[:, 1] > cy + .2, .35 * cur[:, 0], 0), 0); yuz_ = (cur[:, 1] < cy - .12) & (h < .55) & (h > -1.35); g[yuz_] += np.array([0, 1.5, 0]) + s0[yuz_][:, None] * np.array([.7, 0, 0]); v = v * .80 + g * .24; v /= np.linalg.norm(v, axis=1, keepdims=True); cur = cur + v * st[:, None]; of = off * min(1, j / 4) + (.10 * sm((-1.3 - h) / .6))
        for i in range(n):
            c, no, _, d = bv.find_nearest(V(cur[i])); ic = (V(cur[i]) - c).dot(no)
            if ic < of[i]: cur[i] = np.array(c + no * of[i]) if d < .6 or ic < 0 else cur[i]
        q = cur - X[:, j - 1]; v = v * .4 + .6 * q / (np.linalg.norm(q, axis=1, keepdims=True) + 1e-9); X[:, j] = cur
    for _ in range(3): X[:, 1:-1] = X[:, 1:-1] * .5 + (X[:, 2:] + X[:, :-2]) * .25
    R = ildiz(soni); n1 = len(R); Rf = ildiz(3200, 1); Rm = ildiz(5200, 2); R = np.concatenate([R, Rf, Rm]); k = len(R); sR = np.where(R[:, 0] > fx(R), 1., -1.); ort = R[:, 1] > cy + .12 + rng.normal(0, .06, k); C = np.zeros((k, K, 3)); t = np.linspace(0, 1, K)
    for q in (-1., 1., 0.):
        a, b = (np.where((s0 == q) & (G[:, 1] < cy + .5))[0], np.where((sR == q) & ~ort)[0]) if q else (np.where(G[:, 1] > cy - .1)[0], np.where(ort)[0]); dd, ii = cKDTree(G[a]).query(R[b], 4); w = 1 / (dd + .015) ** 2 * rng.uniform(.4, 1.6, dd.shape); w /= w.sum(1, keepdims=True); D = X - X[:, :1]; Y = (D[a][ii] * w[:, :, None, None]).sum(1); C[b] = R[b][:, None] + Y
    ci = rng.choice(k, k // 70, replace=False); _, j = cKDTree(C[ci, K // 2]).query(C[:, K // 2]); w = (.5 * sm(t * 1.2 - .15) * rng.uniform(.3, 1.1, (k, 1)))[..., None]; C = C * (1 - w) + (C[ci][j] + (C[:, :1] - C[ci][j][:, :1]) * .45) * w   # tutamlar
    f = rng.uniform(0, 6.3, (len(ci), 3))[j]; sl = t[None] * uz; C += tolqin * (sm(t * 1.5 - .3))[None, :, None] * np.stack([np.sin(sl * 4.2 + f[:, :1]), np.cos(sl * 3.7 + f[:, 1:2]), 0 * sl + 0 * f[:, :1]], -1); C += (t ** 1.2)[None, :, None] * rng.normal(0, .022, (k, 1, 3)); y = rng.random(k) < .015; C[y] += (t ** 2)[None, :, None] * rng.normal(0, .06, (y.sum(), 1, 3))
    m_ = C[n1 + len(Rf):]; h_ = rng.uniform(.05, .22, len(m_)) * np.where(rng.random(len(m_)) < .15, 1.8, 1.); ix = t[None] * h_[:, None] * (K - 1); i0 = np.minimum(ix.astype(int), K - 2); fr = (ix - i0)[..., None]; q_ = np.arange(len(m_))[:, None]; m_ = m_[q_, i0] * (1 - fr) + m_[q_, i0 + 1] * fr; m_ += (t ** 1.5)[None, :, None] * rng.normal(0, .03, (len(m_), 1, 3))   # soch chetidagi mayda tuklar: arrasimon chegarani yo'qotadi
    O['soch_mayda'] = sifat.tolalar('soch_mayda', m_, rad * .5 * np.interp(t, [0, .6, 1], [1, .8, .1]), hm); C = C[:n1 + len(Rf)]
    O['sochlar'] = sifat.tolalar('sochlar', C, rad * np.interp(t, [0, .7, 1], [1, .95, .25]), hm); return C
def erkakcha(m, O, hm, soni=84000, uz=.80, yon_uz=.17, rad=.0013, farq=-.30, sid=5, K=14, ng=2600):   # zamonaviy erkak sochi: yoni kalta va pastga qarab kaltalashadi, tepasi uzunroq, bir yonga va orqaga taralgan, chakka chizig'i yumaloq
    rng = np.random.default_rng(sid); e = m['koz'][1][0]; B = m['B'][:13380]; F = [f for f, g in zip(m['F'], m['G']) if g == 'body']; bv = BVHTree.FromPolygons([V(x) for x in B], F); H = B[B[:, 2] > e[2]]; cy = (H[:, 1].min() + H[:, 1].max()) / 2; tz = H[:, 2].max() - e[2]
    chiz = lambda az: np.interp(az, [0, 14, 28, 42, 54, 64, 74, 84, 96, 108, 130, 180], np.array([.60, .625, .64, .56, .36, .12, -.12, -.20, .0, -.12, -.50, -.66]) * tz / 1.06)
    tri = np.array([t for f in F for t in ((f[0], f[1], f[2]), (f[0], f[2], f[3]))[:len(f) - 2] if B[f[0], 2] > e[2] - 1.1 and abs(B[f[0], 0]) < 1.]); T = B[tri]; nr = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); ar = np.linalg.norm(nr, axis=1)
    def ildiz(k):
        i = rng.choice(len(T), k * 5, p=ar / ar.sum()); u, v = rng.random((2, len(i))); q = u + v > 1; u[q], v[q] = 1 - u[q], 1 - v[q]; p = T[i, 0] + u[:, None] * (T[i, 1] - T[i, 0]) + v[:, None] * (T[i, 2] - T[i, 0]); az = np.degrees(np.arctan2(np.abs(p[:, 0]), -(p[:, 1] - cy))); w = .035 * np.sin(np.degrees(np.arctan2(p[:, 0], 1)) * .35 + 1) * (az < 50)
        d = p[:, 2] - e[2] - chiz(az) - w; ehtimol = sm((d + .02) / .13); return p[(rng.random(len(p)) < ehtimol) & (np.abs(p[:, 0]) < .80)][:k]          # chiziqda siyrak, ichkarida zich
    G = ildiz(ng); n = len(G); z0 = (G[:, 2] - e[2]) / tz; az = np.degrees(np.arctan2(np.abs(G[:, 0]), -(G[:, 1] - cy))); tepa = sm((z0 - .46) / .34); mrk = sm((z0 - .60) / .36) * (1 - .55 * sm((np.abs(G[:, 0]) - .28) / .35)); L = (yon_uz * (.35 + .9 * sm((z0 + .5) / .9)) * (1 - tepa) + uz * tepa * (.22 + .78 * np.maximum(mrk, .55 * sm((cy - .35 - G[:, 1]) / .3))) * (1 - .55 * sm((G[:, 1] - cy + .05) / .6))) * rng.uniform(.85, 1.08, n); st = L / (K - 1)
    old = sm((cy + .1 - G[:, 1]) / .6); yn = np.clip((G[:, 0] - farq) / .16, -1, 1); no0 = np.array([bv.find_nearest(V(x))[1] for x in G]); tar = np.stack([yn * np.where(yn > 0, .50, .45), .72 + .3 * (1 - old), -.35 * (1 - old) - .08 - .5 * (1 - mrk)], 1) * tepa[:, None] + np.stack([0 * z0, .45 + 0 * z0, -1. + 0 * z0], 1) * (1 - tepa)[:, None]; tar /= np.linalg.norm(tar, axis=1, keepdims=True)
    kot = .50 * tepa * (.35 + .8 * old) + .14 * (1 - tepa); pesh = sm((cy - .30 - G[:, 1]) / .35) * tepa; v = tar + no0 * (kot * 1.9)[:, None] + np.stack([0 * z0, -.10 * pesh, 1.5 * pesh], 1); v /= np.linalg.norm(v, axis=1, keepdims=True); X = np.zeros((n, K, 3)); X[:, 0] = G; cur = G.copy(); off = .02 + .085 * tepa * (.3 + .7 * mrk) * rng.uniform(.5, 1.2, n); lim = off + .05 + tepa * (.02 + .15 * old * mrk) + .20 * sm((cy - .30 - G[:, 1]) / .35) * tepa * rng.uniform(.7, 1.1, n)
    for j in range(1, K):
        v = v * .84 + tar * .16 + np.array([0, 0, -.05]) * tepa[:, None]; v /= np.linalg.norm(v, axis=1, keepdims=True); cur = cur + v * st[:, None]; of = off * min(1, j / 3)
        for i in range(n):
            c, no, _, d = bv.find_nearest(V(cur[i])); ic = (V(cur[i]) - c).dot(no)
            if ic < of[i]: cur[i] = np.array(c + no * of[i])
            elif ic > lim[i] and j > 2: cur[i] = np.array(c + no * (lim[i] + (ic - lim[i]) * .2))
        q = cur - X[:, j - 1]; v = v * .5 + .5 * q / (np.linalg.norm(q, axis=1, keepdims=True) + 1e-9)
        X[:, j] = cur
    for _ in range(2): X[:, 1:-1] = X[:, 1:-1] * .5 + (X[:, 2:] + X[:, :-2]) * .25
    R = ildiz(soni); k = len(R); t = np.linspace(0, 1, K); dd, ii = cKDTree(G * np.array([1, 1, 1.3])).query(R * np.array([1, 1, 1.3]), 4); w = 1 / (dd + .012) ** 2 * rng.uniform(.3, 1.7, dd.shape); w /= w.sum(1, keepdims=True); D = X - X[:, :1]; C = R[:, None] + (D[ii] * w[:, :, None, None]).sum(1); tp = sm(((R[:, 2] - e[2]) / tz - .50) / .26)
    ci = rng.choice(k, k // 90, replace=False); _, j = cKDTree(C[ci, K // 2]).query(C[:, K // 2]); w = (.62 * sm(t * 1.3 - .2) * rng.uniform(.3, 1.1, (k, 1)) * tp[:, None])[..., None]; C = C * (1 - w) + (C[ci][j] + (C[:, :1] - C[ci][j][:, :1]) * .35) * w
    f = rng.uniform(0, 6.3, (len(ci), 2))[j]; C += (.030 * tp[:, None] * sm(t * 1.4 - .1))[..., None] * np.stack([np.sin(t * 5 + f[:, :1]), 0 * t + 0 * f[:, :1], np.cos(t * 4 + f[:, 1:2])], -1); C += (t ** 1.3)[None, :, None] * rng.normal(0, 1, (k, 1, 3)) * (.008 + .022 * tp)[:, None, None]
    ost = (rng.random(k) < .38) & (tp > .1); C[ost] = C[ost][:, :1] + (C[ost] - C[ost][:, :1]) * rng.uniform(.25, .6, (ost.sum(), 1, 1))      # ostki kalta qavat: bosh terisi ko'rinmaydi
    O['sochlar'] = sifat.tolalar('sochlar', C, rad * np.interp(t, [0, .7, 1], [1, .9, .25]), hm); return C
