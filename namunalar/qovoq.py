"""Teri rasmidagi chizilgan koʻzni olib tashlaydi: qovoq yumilganda toza teri koʻrinsin. Asl nusxa *_asl.jpg da qoladi"""
import pickle, glob, os, shutil, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
P, d, B = pickle.load(open('/tmp/qv.pkl', 'rb'))
for p in sorted(glob.glob('/home/claude/real/inson/skins2/*_2k.jpg')):
    a = p.replace('_2k.jpg', '_2k_asl.jpg'); os.path.exists(a) or shutil.copy(p, a); I = np.array(Image.open(a).convert('RGB')).astype(float); H, W = I.shape[:2]; M = Image.new('L', (W, H)); D = ImageDraw.Draw(M)
    for v, u in P: D.polygon([(x * W, (1 - y) * H) for x, y in u], fill=255)
    M = np.array(M) > 0; lb, n = nd.label(nd.binary_dilation(M, iterations=6)); out = I.copy()
    for k in range(1, n + 1):
        ys, xs = np.where(lb == k); y0, y1, x0, x1 = ys.min() - 45, ys.max() + 45, xs.min() - 45, xs.max() + 45; S = I[y0:y1, x0:x1]; L = nd.gaussian_filter(S.mean(-1), 1.); ref = np.median(L); ya = nd.binary_dilation(M[y0:y1, x0:x1], iterations=24); z = (((L < ref * .91) | (S.max(-1) - S.min(-1) < 22)) & ya) | M[y0:y1, x0:x1]; z = nd.binary_fill_holes(nd.binary_dilation(z, iterations=4)) & nd.binary_dilation(ya, iterations=3); F = S.copy(); F[z] = np.median(S[~z], 0)
        for _ in range(1500): G = (np.roll(F, 1, 0) + np.roll(F, -1, 0) + np.roll(F, 1, 1) + np.roll(F, -1, 1)) / 4; F[z] = G[z]                       # garmonik toʻldirish
        rng = np.random.default_rng(k); F[z] += nd.gaussian_filter(rng.normal(size=S.shape[:2]), .8)[z][:, None] * 2; w = nd.gaussian_filter(z.astype(float), 2.)[..., None]; w = np.where(z[..., None], np.maximum(w, .0), w); ich = np.clip(nd.distance_transform_edt(z) / 9, 0, 1)[..., None]; T = F * (1 - ich * np.array([.045, .13, .13])); out[y0:y1, x0:x1] = S * (1 - w) + T * w                      # qovoq sal pushtiroq
    Image.fromarray(out.clip(0, 255).astype('uint8')).save(p, quality=96); print(os.path.basename(p), n)
