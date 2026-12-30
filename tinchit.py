"""Miltillashni yo'qotish: qo'shni kadrlar optik oqim bilan shu kadrga moslanadi va faqat mos tushgan joyda o'rtachalanadi. python3 tinchit.py KIRISH_papka CHIQISH_papka [radius]"""
import cv2, numpy as np, sys, glob, os
def tinchit(F, i, R=2, s=9.):
    c = F[i]; g = cv2.cvtColor(c, 6); D = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); h, w = g.shape; X, Y = np.meshgrid(np.arange(w, dtype='f4'), np.arange(h, dtype='f4')); S = c.astype('f4'); W = np.ones((h, w, 1), 'f4'); cb = cv2.GaussianBlur(c, (0, 0), 1.6).astype('f4')
    for d in range(-R, R + 1):
        j = i + d
        if d == 0 or not 0 <= j < len(F): continue
        if np.abs(cv2.resize(F[j], (96, 54)).astype(float) - cv2.resize(c, (96, 54))).mean() > 18: continue        # boshqa kadr (kesim)
        gj = cv2.cvtColor(F[j], 6); u = D.calc(g, gj, None); b = D.calc(gj, g, None); mx, my = X + u[..., 0], Y + u[..., 1]; p = cv2.remap(F[j], mx, my, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype('f4'); bb = cv2.remap(b, mx, my, cv2.INTER_LINEAR)
        k = np.exp(-(((u + bb) ** 2).sum(-1)) / .8); e = np.abs(cv2.GaussianBlur(p, (0, 0), 1.6) - cb).max(-1); q = (k * np.exp(-(e / s) ** 2) * (.9 if abs(d) == 1 else .6))[..., None]; S += p * q; W += q
    return (S / W).round().clip(0, 255).astype('u1')
if __name__ == '__main__':
    P = sorted(glob.glob(sys.argv[1] + '/*.png')); F = [cv2.imread(p) for p in P]; os.makedirs(sys.argv[2], exist_ok=True); [cv2.imwrite(sys.argv[2] + '/' + os.path.basename(p), tinchit(F, i, int(sys.argv[3]) if len(sys.argv) > 3 else 2)) for i, p in enumerate(P)]
