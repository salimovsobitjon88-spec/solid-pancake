"""Faqat matematika: tog', ko'l, bulut, quyosh. Model ham, rasm ham, Blender ham yo'q."""
import numpy as np, numba as nb, time
from numba import njit, prange
fm = dict(fastmath=True, cache=False)
@njit(**fm)
def hs(x, y):
    n = np.sin(x * 127.1 + y * 311.7) * 43758.5453; return n - np.floor(n)
@njit(**fm)
def ns(x, y):                                  # shovqin va hosilasi
    i, j = np.floor(x), np.floor(y); f, g = x - i, y - j; u = f * f * f * (f * (f * 6 - 15) + 10); v = g * g * g * (g * (g * 6 - 15) + 10); du = 30 * f * f * (f * (f - 2) + 1); dv = 30 * g * g * (g * (g - 2) + 1)
    a, b, c, d = hs(i, j), hs(i + 1, j), hs(i, j + 1), hs(i + 1, j + 1); k = a - b - c + d
    return a + (b - a) * u + (c - a) * v + k * u * v, du * ((b - a) + k * v), dv * ((c - a) + k * u)
@njit(**fm)
def fbm(x, y, n):
    s = 0.; a = .5
    for _ in range(n): s += a * ns(x, y)[0]; a *= .5; x, y = 1.6 * x - 1.2 * y + 3.1, 1.2 * x + 1.6 * y + 1.7
    return s
@njit(**fm)
def yer(x, z, n):                              # yuvilgan tog': qiyalik oshsa mayda tafsilot kamayadi
    px, pz = x * .00115, z * .00115; s = 0.; a = 1.; dx = dz = 0.
    for _ in range(n):
        v, p, q = ns(px, pz); dx += p * a; dz += q * a; s += a * v / (1 + dx * dx + dz * dz); a *= .49; px, pz = 1.6 * px - 1.2 * pz, 1.2 * px + 1.6 * pz
    r = abs(x - 60 * np.sin(z * .002)); vod = min(1., max(0., (r - 60) / 900)); uz = min(1., max(0., (z - 2300) / 2200)); m = max(vod * vod * (3 - 2 * vod), uz * uz * (3 - 2 * uz)); return s * 900 * (1 + .55 * (fbm(x * .0007 + 9, z * .0007, 2) - .4)) * (.12 + .88 * m) - 150 * (1 - m) - 95
SX, SY, SZ = np.array([.42, .155, .895]) / np.linalg.norm([.42, .155, .895])
@njit(**fm)
def osm(dx, dy, dz, bulut=True):
    h = max(dy, 0.); s = max(0., dx * SX + dy * SY + dz * SZ); t = np.exp(-h * 5.5); r, g, b = .10 + .78 * t, .20 + .36 * t, .40 + .06 * t; k = s ** 6 * .45; r += k; g += k * .45; b += k * .12; k = s ** 60 * .6; r += k; g += k * .6; b += k * .25
    if s > .99965: r, g, b = 9., 6.2, 3.4
    if bulut and dy > .012:
        q = 1500 / dy; u, v = dx * q * .00021, dz * q * .00021; c = fbm(u + 3, v * 1.7, 6); e = fbm(u + 3 + SX * .16, v * 1.7 + SZ * .2, 6); m = min(1., max(0., (c - .47) * 4.2)) * min(1., (dy - .012) * 12); y = min(1., max(0., .55 + (c - e) * 5.5)); cr, cg, cb = .30 + 1.05 * y, .22 + .56 * y, .30 + .24 * y; r += (cr - r) * m; g += (cg - g) * m; b += (cb - b) * m
    return r, g, b
@njit(**fm)
def yur(ox, oy, oz, dx, dy, dz, tm):
    t = 4.; o = 0.
    for i in range(420):
        h = oy + dy * t - yer(ox + dx * t, oz + dz * t, 9)
        if h < .0009 * t:
            a, b = o, t
            for _ in range(7):
                m = (a + b) / 2
                if oy + dy * m - yer(ox + dx * m, oz + dz * m, 11) < 0: b = m
                else: a = m
            return b
        o = t; t += max(.42 * h, .0012 * t)
        if t > tm or (dy > 0 and oy + dy * t > 900): return -1.
    return -1.
@njit(**fm)
def rang(ox, oy, oz, dx, dy, dz, t):
    x, y, z = ox + dx * t, oy + dy * t, oz + dz * t; e = max(.6, .0011 * t); a = yer(x - e, z, 14) - yer(x + e, z, 14); b = yer(x, z - e, 14) - yer(x, z + e, 14); l = np.sqrt(a * a + b * b + 4 * e * e); nx, ny, nz = a / l, 2 * e / l, b / l
    sh = 1.; q = 6.
    for _ in range(60):
        h = y + 2 + SY * q - yer(x + SX * q, z + SZ * q, 8); sh = min(sh, 14 * h / q); q += max(6., h * .6)
        if sh < .001 or q > 3500: break
    sh = max(0., sh); f = fbm(x * .02, z * .02, 5); r, g, bl = .115 + .07 * f, .098 + .05 * f, .085 + .035 * f; o = min(1., max(0., (ny - .72) * 6)) * min(1., max(0., (190 + 90 * f - y) / 90)); fo = .5 + .8 * fbm(x * .11, z * .11, 4); r += (.045 * fo - r) * o; g += (.066 * fo - g) * o; bl += (.026 * fo - bl) * o
    qr = min(1., max(0., (y - 205 - 130 * f) / 70)) * min(1., max(0., (ny - .50) * 5)); r += (.78 - r) * qr; g += (.80 - g) * qr; bl += (.86 - bl) * qr
    d = max(0., nx * SX + ny * SY + nz * SZ) * sh; am = .55 + .45 * ny; ba = max(0., -nx * SX - nz * SZ) * .12; R = r * (d * 5.2 + am * .42 + ba); G = g * (d * 3.1 + am * .50 + ba); B = bl * (d * 1.55 + am * .72 + ba)
    s = max(0., dx * SX + dy * SY + dz * SZ) ** 5; k = 1 - np.exp(-(t * .000165) ** 1.4 - t * .00009 * np.exp(-max(y, 0.) * .02)); fr, fg, fb = .50 + .75 * s, .42 + .36 * s, .47 + .02 * s; return R + (fr - R) * k, G + (fg - G) * k, B + (fb - B) * k
@njit(parallel=True, **fm)
def chiz(W, H, S):
    im = np.zeros((H, W, 3)); ox, oy, oz = 0., 24., -700.
    for j in prange(H):
        for i in range(W):
            for s in range(S * S):
                u = (i + (s % S + .5) / S - W / 2) / H * 1.02; v = (H / 2 - j - (s // S + .5) / S) / H * 1.02 + .10; L = np.sqrt(u * u + v * v + 1); dx, dy, dz = u / L, v / L, 1 / L; t = yur(ox, oy, oz, dx, dy, dz, 9000.); ts = -oy / dy if dy < -1e-5 else -1.
                if ts > 0 and (t < 0 or ts < t):   # suv: to'lqin, aks, Fresnel
                    x, z = ox + dx * ts, oz + dz * ts; am = .055 / (1 + ts * .0022); nx = nz = 0.; wx, wz = x * .22 + .4 * z * .09, z * .10; wa = am * .55
                    for _o in range(6): a, p, q = ns(wx, wz); nx += p * wa; nz += q * wa; wa *= .62; wx, wz = 1.62 * wx - .9 * wz + 5.2, .9 * wx + 1.62 * wz + 1.3
                    n = np.sqrt(nx * nx + nz * nz + 1); nx, ny, nz = nx / n, 1 / n, nz / n; c = -(dx * nx + dy * ny + dz * nz); rx, ry, rz = dx + 2 * c * nx, abs(dy + 2 * c * ny), dz + 2 * c * nz; F = .03 + .97 * (1 - max(0., c)) ** 5; tr = yur(x, .3, z, rx, ry, rz, 8000.); r, g, b = rang(x, .3, z, rx, ry, rz, tr) if tr > 0 else osm(rx, ry, rz); r, g, b = min(r, 6.), min(g, 4.5), min(b, 3.); k = (1 - np.exp(-(ts * .000165) ** 1.4)) * .5; r, g, b = r * F + .010 * (1 - F), g * F + .030 * (1 - F), b * F + .036 * (1 - F); r += (.95 - r) * k; g += (.62 - g) * k; b += (.48 - b) * k
                elif t > 0: r, g, b = rang(ox, oy, oz, dx, dy, dz, t)
                else: r, g, b = osm(dx, dy, dz)
                im[j, i, 0] += r; im[j, i, 1] += g; im[j, i, 2] += b
    return im / (S * S)
if __name__ == '__main__':
    import sys, cv2; W, H, S = map(int, sys.argv[1:4]); chiz(16, 9, 1); t = time.time(); I = chiz(W, H, S); I = np.nan_to_num(I); g = cv2.GaussianBlur(np.maximum(I - 1.1, 0), (0, 0), H / 45); I = I * .82 + g * .35; I = I * (2.51 * I + .03) / (I * (2.43 * I + .59) + .14); I = np.clip(I, 0, 1) ** (1 / 2.2); cv2.imwrite(sys.argv[4], (I[..., ::-1] * 255).astype('u1')); print('soniya', round(time.time() - t, 1))
