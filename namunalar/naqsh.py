"""Teri mikro-relyefi, faqat numpy: burma toʻri (ikki yoʻnalishli egatlar) + kesishgan joyda gʻovak. Choksiz takrorlanadi. 2048 px = 2,4 sm"""
import numpy as np, sys
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter as G
def teri(n=2048, hu=30, sid=5):
    rg = np.random.default_rng(sid); g = (np.stack(np.meshgrid(np.arange(hu), np.arange(hu)), -1).reshape(-1, 2) + .5 + rg.uniform(-.42, .42, (hu * hu, 2))) / hu; X = np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1).reshape(-1, 2) / n
    def sh(s): a = G(rg.normal(size=(n, n)), s, mode='wrap'); return a / a.std()
    X = X + np.stack([sh(n / 34), sh(n / 34)], -1).reshape(-1, 2) * .0052 + np.stack([sh(n / 150), sh(n / 150)], -1).reshape(-1, 2) * .0011
    def to(P, k): Q = np.concatenate([P + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]); return cKDTree(Q).query(X, k, workers=-1)[0]
    d = to(g, 3) * hu; e1 = (d[:, 1] - d[:, 0]).reshape(n, n); e2 = (d[:, 2] - d[:, 0]).reshape(n, n)
    ku = np.clip(1 + .45 * sh(n / 20), .25, 1.7); eg = np.exp(-(e1 / .085) ** 1.4) * ku; h = -.55 * eg + .24 * np.clip(1 - d[:, 0].reshape(n, n) ** 2, 0, 1)
    g2 = (np.stack(np.meshgrid(np.arange(hu * 3), np.arange(hu * 3)), -1).reshape(-1, 2) + .5 + rg.uniform(-.45, .45, (hu * hu * 9, 2))) / hu / 3; dd = to(g2, 2) * hu * 3; h -= .16 * np.exp(-((dd[:, 1] - dd[:, 0]).reshape(n, n) / .16) ** 1.4)
    r = rg.random((hu * hu,)); P = g[r < .34] + rg.normal(0, .3 / hu, (int((r < .34).sum()), 2)); q = to(P % 1, 1).reshape(n, n) * hu; gv = np.exp(-(q / .15) ** 2); h -= 1.05 * gv; h += .10 * sh(3) * .5 + .05 * sh(1.2)
    h = (h - np.percentile(h, .3)) / np.ptp(np.percentile(h, (.3, 99.7))); return np.clip(h, 0, 1), gv
if __name__ == '__main__':
    import cv2; h, g = teri(); cv2.imwrite(sys.argv[1], (h * 65535).astype('u2')); cv2.imwrite('/tmp/nq.png', cv2.resize((h[:1024, :1024] * 255).astype('u1'), (700, 700)))
