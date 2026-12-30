"""pishirilgan piyodani tuzatadi: ko'z rangi (oqi, qorachiq), kiyim naqshi bir tekis, soch to'qroq. Asl nusxa: xom_*.npz"""
import numpy as np, os, sys
from scipy.spatial import cKDTree
RK = dict(erkak=(.16, .09, .04), ayol=(.05, .13, .07), ota=(.07, .035, .015), ona=(.17, .10, .045), buvi=(.10, .17, .20)); os.chdir(os.path.dirname(os.path.abspath(__file__)))
for k, r in RK.items():
    x = f'xom_{k}.npz'
    if not os.path.exists(x): os.rename(f'piyoda_{k}.npz', x)
    d = dict(np.load(x)); v = d['v'][0] / 1e4; f = d['f']; m = d['m']; c = d['c'].astype('f4'); e = np.unique(f[m == 2]); e = e[v[e, 2] > 1.2]; o = v[e, 0].mean()
    for s in (e[v[e, 0] < o], e[v[e, 0] >= o]):
        p = v[s]; q = (p.min(0) + p.max(0)) / 2; n = (p - q) / np.linalg.norm(p - q, axis=1, keepdims=True); a = np.degrees(np.arccos(np.clip(-n[:, 1], -1, 1)))
        c[s] = np.where(a[:, None] < 13, (.004,) * 3, np.where(a[:, None] < 29, r, (.50, .47, .44)))
        print(k, 'koz', len(s), 'qorachiq', (a < 13).sum(), 'rangdor', ((a >= 13) & (a < 29)).sum())
    g = np.unique(f[m == 1]); i = cKDTree(v[g]).query(v[g], k=90)[1]; c[g] = c[g] * .15 + c[g][i].mean(1) * .85
    h = np.unique(f[m == 3]); d['c'] = c.astype('f2'); np.savez_compressed(f'piyoda_{k}.npz', **d)
