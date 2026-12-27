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
