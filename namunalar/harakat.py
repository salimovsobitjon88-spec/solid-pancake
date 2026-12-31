"""Haqiqiy odam harakati (dars 54793): CMU mocap BVH -> bizning skelet. Baza: github.com/una-dinosauria/cmu-mocap, istalgan ishda bepul
harakat(r, 'fayl.bvh', kadr0=1, joy=(x, y), yon=gradus, bosh=soniya, tugash=soniya, tezlik=1.) -> oxirgi kadr"""
import numpy as np, math, bpy
from scipy.spatial.transform import Rotation as Ro
AX = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]], float)       # BVH (Y tepa, Z old) -> Blender (Z tepa, -Y old)
XAR = dict(pelvis='Hips', spine_01='LowerBack', spine_02='Spine', spine_03='Spine1', neck_01='Neck1', head='Head')
for s, S in (('l', 'Left'), ('r', 'Right')): XAR.update({'clavicle_' + s: S + 'Shoulder', 'upperarm_' + s: S + 'Arm', 'lowerarm_' + s: S + 'ForeArm', 'hand_' + s: S + 'Hand', 'thigh_' + s: S + 'UpLeg', 'calf_' + s: S + 'Leg', 'foot_' + s: S + 'Foot', 'ball_' + s: S + 'ToeBase'})
def oqi(f):
    J, st, L = [], [], open(f).read().split('\n'); i = 0
    while 'MOTION' not in L[i]:
        w = L[i].split()
        if w and w[0] in ('ROOT', 'JOINT'): J.append([w[1], st[-1] if st else -1, None, 0]); nx = len(J) - 1
        elif w and w[0] == 'End': nx = -2
        elif w and w[0] == '{': st.append(nx)
        elif w and w[0] == '}': st.pop()
        elif w and w[0] == 'OFFSET' and st[-1] >= 0: J[st[-1]][2] = np.array(w[1:], float)
        elif w and w[0] == 'CHANNELS': J[st[-1]][3] = int(w[1])
        i += 1
    dt = float(L[i + 2].split()[2]); D = np.array([x.split() for x in L[i + 3:] if x.strip()], float); G = {}; P = {}; k = 0
    for n, p, o, c in J:
        q = D[:, k:k + c]; k += c; R = Ro.from_euler('ZYX', q[:, -3:], degrees=True).as_matrix()
        if p < 0: G[n], P[n] = R, q[:, :3] + o
        else: pn = J[p][0]; G[n] = G[pn] @ R; P[n] = P[pn] + G[pn] @ o
    return {n: AX @ g @ AX.T for n, g in G.items()}, {n: v @ AX.T for n, v in P.items()}, dt
def yoy(a, b): a, b = a / np.linalg.norm(a), b / np.linalg.norm(b); v = np.cross(a, b); s = np.linalg.norm(v); return np.eye(3) if s < 1e-6 else Ro.from_rotvec(v / s * math.atan2(s, a @ b)).as_matrix()
def davom(G, P, dt, sek, a, b):                      # qisqa yurish yozuvini silliq davom ettirish: eng o'xshash ikki holat topiladi, choki 0.25 s aralashtiriladi
    H = P['Hips']; KJ = [k for k in P if k in ('LeftLeg', 'LeftFoot', 'RightLeg', 'RightFoot', 'LeftForeArm', 'LeftHand', 'RightForeArm', 'RightHand', 'Head')]; F = np.concatenate([P[k] - H for k in KJ], 1); V_ = np.gradient(F, axis=0) / dt * .12; F = np.c_[F, V_]; w = max(2, int(.25 / dt)); lo, hi = int(.85 / dt), int(1.45 / dt); best = (1e18,)
    for i in range(a, b - lo - w, 2):
        for d in range(lo, min(hi, b - w - i), 2):
            for k in ((2, 1) if i + 2 * d + w < b else (1,)): j = i + d * k; e = ((F[i:i + w:6] - F[j:j + w:6]) ** 2).sum(1).mean(); best = min(best, (e * (1 if k == 2 else 1.15), i, j))
    e, i, j = best; print('davr', round((j - i) * dt, 2), 's; farq', round(float(e) ** .5, 2)); N = int(sek / dt); S = [np.arange(a, i)]; n = i - a
    from scipy.spatial.transform import Slerp
    src = list(range(a, j)); 
    while len(src) < N: src += list(range(i, j))
    src = np.array(src[:N]); t = np.arange(N) - (j - a); fa = np.where(t >= 0, t % (j - i), 10 ** 6); m = fa < w; u = np.where(m, fa / w, 1.); u = u * u * (3 - 2 * u); alt = np.where(m, np.minimum(j + np.where(m, fa, 0), b), src)
    def ar(q): A, B = Ro.from_matrix(q[alt]), Ro.from_matrix(q[src]); return (A * Ro.from_rotvec((A.inv() * B).as_rotvec() * u[:, None])).as_matrix()
    dv = np.gradient(H, axis=0); v = dv[alt] * (1 - u[:, None]) + dv[src] * u[:, None]; Hn = np.cumsum(v, 0); Hn += H[a] - Hn[0]; hz = H[alt][:, 2] * (1 - u) + H[src][:, 2] * u; Hn[:, 2] = hz; G2 = {k: np.concatenate([g[:1], ar(g)]) for k, g in G.items()}; P2 = {}
    for k, p in P.items(): o = p - H; P2[k] = np.concatenate([p[:1], Hn + o[alt] * (1 - u[:, None]) + o[src] * u[:, None]])
    return G2, P2
def ravon(W, x, z, dt, sek, fps, tezlik, S=8, ov=(.8, 1.5)):   # yurishni davriy va simmetrik qilish: butun yozuvga Furye qatori moslanadi, oyna aksi yarim davr surilib o'rtachalanadi
    n = len(z); t = np.arange(n) * dt; M = np.diag([-1., 1, 1]); juft = lambda k: k[:-1] + dict(l='r', r='l')[k[-1]] if k[-2:] in ('_l', '_r') else k; om = {k: Ro.from_matrix(q).mean() for k, q in W.items()}; rv = {k: (om[k].inv() * Ro.from_matrix(q)).as_rotvec() for k, q in W.items()}
    A = lambda t, T: np.concatenate([np.ones((len(t), 1))] + [np.c_[np.cos(2 * np.pi * h * t / T), np.sin(2 * np.pi * h * t / T)] for h in range(1, S + 1)], 1); F = np.concatenate([rv[k] for k in rv if k[:5] in ('thigh', 'calf_', 'upper', 'lower')], 1); xat = lambda T: ((F - A(t, T) @ np.linalg.lstsq(A(t, T), F, rcond=1e-3)[0]) ** 2).mean(); Ts = np.arange(ov[0], min(ov[1], t[-1] / 1.25), .01); T = Ts[np.argmin([xat(q) for q in Ts])]
    N = int(sek * fps) + 1; u = np.arange(N) / fps * tezlik; nh = lambda k: 6 if k[:5] in ('thigh', 'calf_', 'foot_', 'ball_') else 3 if k[:5] in ('upper', 'lower', 'hand_') else 2; mos = lambda Y, v, H=S: A(v, T)[:, :1 + 2 * H] @ np.linalg.lstsq(A(t, T), Y, rcond=1e-3)[0][:1 + 2 * H]; R1 = {k: om[k] * Ro.from_rotvec(mos(rv[k], u, nh(k))) for k in W}; R2 = {k: om[k] * Ro.from_rotvec(mos(rv[k], u + T / 2, nh(k))) for k in W}; Y = {}
    for k in W: a = R1[k]; b = Ro.from_matrix(M @ R2[juft(k)].as_matrix() @ M); Y[k] = (a * Ro.from_rotvec((a.inv() * b).as_rotvec() * .5)).as_matrix()
    to = lambda y, q: (mos(y[:, None], u, 2)[:, 0] + q * mos(y[:, None], u + T / 2, 2)[:, 0]) / 2; pt = np.polyfit(t, x, 1); print('davr', round(float(T), 2), 's; qoldiq', round(math.degrees(xat(T) ** .5), 1), 'gradus'); return Y, to(x - np.polyval(pt, t), -1), to(z, 1), N
def harakat(r, f, kadr0=1, joy=(0, 0), yon=None, bosh=0., tugash=None, tezlik=1., fps=24, qol_yaqin=0., qadam=1, togri=True, bosh_kotar=0., oxirga=False, umumiy=None, uzun=None, kaft=0., imo=1., tush=1., simm=False, bosh_tinch=.2, tizza=0., qol=None, nigoh=None, bosh_qism=.35, engash=None, silliq=None, tinch=None):
    G, P, dt = oqi(f)
    if uzun and not simm: G, P = davom(G, P, dt, uzun * tezlik + .1, max(4, int(bosh / dt)), min(len(P['Hips']) - 1, int((tugash or 1e9) / dt))); bosh, tugash = 0., None
    a = max(4, int(bosh / dt)); b = min(len(P['Hips']) - 1, int((tugash or 1e9) / dt)); n = int((b - a) * dt * fps / tezlik); ix = np.clip((a + np.arange(n) / fps * tezlik / dt).round().astype(int), 1, b); ix = np.arange(a, b) if simm else ix; B = r.data.bones; NB = ['Root', *[x.name for x in B if x.name in XAR]]
    P0 = {k: v[0] for k, v in P.items()}; yn = lambda k: np.array(B[k].tail_local - B[k].head_local); W = {}
    cho = {'upperarm': 'ForeArm', 'lowerarm': 'Hand', 'thigh': 'Leg', 'calf': 'Foot'}
    H = P['Hips'][ix]; yv = H[-1] - H[0]; al = 0.                                                  # yurish yo'nalishi -Y (kameraga) ga buriladi, yon: qo'shimcha burchak
    if yon is not None:
        if np.hypot(*yv[:2]) > 8: al = -math.pi / 2 - math.atan2(yv[1], yv[0])
        else: o = G['Hips'][ix].mean(0) @ np.array([0, -1, 0]); al = -math.pi / 2 - math.atan2(o[1], o[0])
        al += math.radians(yon)
    if umumiy: al = math.radians(umumiy[2])           # (x, y, burchak): ikki kishining yozuvida o'zaro joylashuv saqlanadi
    Z = Ro.from_euler('z', al).as_matrix()
    BUR = {}
    for bn in NB[1:]:
        s = XAR[bn]; k = bn.split('_')[0]; D = np.eye(3)
        if k in cho: t = s.replace('UpLeg', '').replace('Leg', '').replace('ForeArm', '').replace('Arm', '') + cho[k]; D = yoy(yn(bn) if k != 'lowerarm' else np.array(B['hand_' + bn[-1]].head_local - B[bn].head_local), P0[t] - P0[s])
        elif k == 'hand': D = yoy(np.array(B['hand_' + bn[-1]].head_local - B['lowerarm_' + bn[-1]].head_local), P0[s] - P0[s.replace('Hand', 'ForeArm')])
        if k in ('hand', 'lowerarm'):               # T holatda kaft pastga qaraydi: bilak o'qi atrofidagi burilish shunga moslanadi (aks holda kaft oldinga qarab qoladi)
            e = bn[-1]; hh = np.array(B['hand_' + e].head_local); nk = np.cross(np.array(B['index_01_' + e].head_local) - hh, np.array(B['pinky_01_' + e].head_local) - hh) * (-1 if e == 'l' else 1); u = D @ (hh - np.array(B['lowerarm_' + e].head_local)); u /= np.linalg.norm(u); x = D @ nk; x -= u * (x @ u); y = np.array([0, 0, -1.]); y -= u * (y @ u); an = math.atan2(np.cross(x, y) @ u, x @ y); an += math.radians(kaft) * (1 if e == 'l' else -1); BUR[bn] = round(math.degrees(an)); D = Ro.from_rotvec(u * an * (1. if k == 'hand' else .5)).as_matrix() @ D
        W[bn] = Z @ G[s][ix] @ G[s][0].T @ D
    if bosh_kotar:                                 # bosh pastga qaragan yozuvda nigohni ko'tarish (boshning o'z o'qi bo'yicha)
        for k, u in (('head', .6), ('neck_01', .4)): W[k] = W[k] @ Ro.from_euler('x', -bosh_kotar * u, degrees=True).as_matrix()
        W['head'] = W['head'] @ Ro.from_euler('x', -bosh_kotar * .4, degrees=True).as_matrix()
    ly = lambda k: np.linalg.norm(yn(k)); sk = (ly('thigh_l') + ly('calf_l')) / (np.linalg.norm(P0['LeftLeg'] - P0['LeftUpLeg']) + np.linalg.norm(P0['LeftFoot'] - P0['LeftLeg'])); mid = (P['LeftUpLeg'][ix] + P['RightUpLeg'][ix]) / 2; mid = (mid - np.r_[umumiy[:2] if umumiy else mid[-1 if oxirga else 0][:2], 0]) @ Z.T * sk; ph = np.array(B['pelvis'].head_local); th = np.array(B['thigh_l'].head_local); th[0] = 0; pos = mid + (W['pelvis'] @ (ph - th))
    if simm:
        W, sx, sz, n = ravon(W, mid[:, 0], mid[:, 2], dt, uzun or (b - a) * dt, fps, tezlik); I_ = np.repeat(np.eye(3)[None], n, 0); e_ = Ro.from_matrix(W['head']); qa = Ro.from_euler('x', 2., degrees=True); W['head'] = (qa * Ro.from_rotvec((qa.inv() * e_).as_rotvec() * np.array([.3, 1, 1]) * bosh_tinch)).as_matrix()   # nigoh oldinda: tana qimirlaydi, bosh deyarli tik
        for s, q in (('l', 1), ('r', -1)) if qol else ():   # qol=(eng kichik tirsak, ulush, yonga gradus): tirsak ochiladi, qo'l son yonida tebranadi, panja bilak bilan bir chiziqda
            t0, ul, yn_ = qol; u = W['upperarm_' + s] @ yn('upperarm_' + s); v = W['lowerarm_' + s] @ np.array(B['hand_' + s].head_local - B['lowerarm_' + s].head_local); u, v = [x / np.linalg.norm(x, axis=1, keepdims=True) for x in (u, v)]; k = np.arccos(np.clip((u * v).sum(1), -1, 1)); hd = t0 + (np.degrees(k) - np.degrees(k).min()) * ul; o = np.cross(v, u); o /= np.linalg.norm(o, axis=1, keepdims=True) + 1e-9; g = Ro.from_rotvec(o * (k - np.radians(hd))[:, None]).as_matrix(); h = Ro.from_matrix(W['lowerarm_' + s].transpose(0, 2, 1) @ W['hand_' + s]); hm = h.mean(); hm = Ro.from_rotvec(hm.as_rotvec() * np.array([1, .35, .35])); W['lowerarm_' + s] = g @ W['lowerarm_' + s]; W['hand_' + s] = W['lowerarm_' + s] @ (hm * Ro.from_rotvec((h.mean().inv() * h).as_rotvec() * .5)).as_matrix()
            fw = -(W['lowerarm_' + s] @ np.array(B['hand_' + s].head_local - B['lowerarm_' + s].head_local))[:, 1]; R = Ro.from_euler('y', (-q * (yn_ + 1.2 * np.clip(fw, 0, 9)))[:, None], degrees=True).as_matrix().reshape(-1, 3, 3)
            for kk in ('upperarm_', 'lowerarm_', 'hand_'): W[kk + s] = R @ W[kk + s]
        for s in 'lr' if tizza else '':              # tayanch oyoq to'g'rilanadi: son orqaga, boldir oldinga, teng yarmidan
            u, v = W['thigh_' + s] @ yn('thigh_' + s), W['calf_' + s] @ yn('calf_' + s); k = np.degrees(np.arccos(np.clip((u * v).sum(1) / np.linalg.norm(u, axis=1) / np.linalg.norm(v, axis=1), -1, 1))); g = np.clip((60 - k) / 40, 0, 1); g = np.minimum(tizza * g * g * (3 - 2 * g), np.maximum(k - 2, 0)) / 2
            for kk, q in (('thigh_', 1), ('calf_', -1)): W[kk + s] = Ro.from_euler('x', q * g[:, None], degrees=True).as_matrix().reshape(-1, 3, 3) @ W[kk + s]
        c = Ro.from_matrix(W['spine_03']); W['neck_01'] = (c * Ro.from_rotvec((c.inv() * Ro.from_matrix(W['head'])).as_rotvec() * .5)).as_matrix(); pos = np.c_[sx, np.zeros(n), sz] + (W['pelvis'] @ (ph - th))
        nq = []                                                                                    # oldinga siljish tayanch oyoqdan olinadi: oyoq sirpanmaydi
        for s in 'lr':
            o = W['pelvis'] @ (np.array(B['thigh_' + s].head_local) - ph) + W['thigh_' + s] @ yn('thigh_' + s) + W['calf_' + s] @ yn('calf_' + s) + np.c_[np.zeros((n, 2)), pos[:, 2]]; nq += [(o, B['foot_' + s].head_local.z), (o + W['foot_' + s] @ yn('foot_' + s), B['ball_' + s].head_local.z)]
        bl = np.array([o[:, 2] - z0 for o, z0 in nq]); bl = (bl[:, 1:] + bl[:, :-1]) / 2; wt = np.exp(-(bl - bl.min(0)) / .06); wt /= wt.sum(0); vy = -(np.array([np.diff(o[:, 1]) for o, _ in nq]) * wt).sum(0); vy = __import__('scipy.ndimage', fromlist=['x']).gaussian_filter1d(vy, .09 * fps, mode='nearest'); pos[:, 1] = np.r_[0, np.cumsum(vy)] + pos[0, 1]
    if silliq:                                      # titroqni yo'qotish: silliq=(gavda, qo'l, oyoq) soniya; yozuvdagi mayda silkinish suziladi, katta ma'noli harakat qoladi
        from scipy.ndimage import gaussian_filter1d as gs
        for k in list(W):
            sg = silliq[1] if k[:5] in ('upper', 'lower', 'hand_') else silliq[2] if k[:5] in ('thigh', 'calf_', 'foot_', 'ball_') else silliq[0]; q_ = Ro.from_matrix(W[k]).as_quat(); q_ *= np.cumprod(np.r_[1, np.where((q_[1:] * q_[:-1]).sum(1) < 0, -1, 1)])[:, None]; q_ = gs(q_, sg * fps, axis=0, mode='nearest'); W[k] = Ro.from_quat(q_ / np.linalg.norm(q_, axis=1, keepdims=True)).as_matrix()
        pos = gs(pos, silliq[2] * fps, axis=0, mode='nearest')
    if tinch is not None:                           # gavda tebranishi: tinch = ulush (0..1), o'rtacha holatdan og'ish shunga kamayadi; qo'llar gavda bilan birga
        eski = Ro.from_matrix(W['spine_03'])
        for k in ('pelvis', 'spine_01', 'spine_02', 'spine_03'): q_ = Ro.from_matrix(W[k]); m_ = q_.mean(); W[k] = (m_ * Ro.from_rotvec((m_.inv() * q_).as_rotvec() * tinch)).as_matrix()
        D3 = (Ro.from_matrix(W['spine_03']) * eski.inv()).as_matrix(); pos = pos.mean(0) + (pos - pos.mean(0)) * tinch
        for k in [k for k in W if k[:5] in ('clavi', 'upper', 'lower', 'hand_', 'neck_', 'head')]: W[k] = D3 @ W[k]
    if engash:                                      # gavda egilishi: engash=(chegara, ulush), chegaradan ortig'i ulushga kamayadi, qo'llar gavda bilan birga buriladi
        def tekis(q): z = q[:, :, 2]; ti = np.degrees(np.arccos(np.clip(z[:, 2], -1, 1))); x = np.cross(z, [0, 0, 1.]); x /= np.linalg.norm(x, axis=1, keepdims=True) + 1e-9; o_ = np.maximum(ti - engash[0], 0); return Ro.from_rotvec(x * np.radians(o_ - engash[0] * 1.2 * np.tanh(o_ * engash[1] / engash[0] / 1.2))[:, None]).as_matrix()
        D3 = tekis(W['spine_03'])
        for k in ('pelvis', 'spine_01', 'spine_02', 'spine_03'): W[k] = tekis(W[k]) @ W[k]
        for k in [k for k in W if k[:5] in ('clavi', 'upper', 'lower', 'hand_')]: W[k] = D3 @ W[k]
    if nigoh is not None:                          # suhbat, o'tirish: bosh qiyshaymaydi. nigoh = qarash burchagi (0 = kameraga, -Y) yoki 'ozi' (yozuvdagi yo'nalish); yozuvdagi harakatning bir qismi, silliqlangan holda qoladi
        from scipy.ndimage import gaussian_filter1d as gf
        def bur3(q): o = -q[:, :, 1]; ya = np.unwrap(np.arctan2(o[:, 0], -o[:, 1])); pi_ = np.arcsin(np.clip(o[:, 2], -1, 1)); rt = np.c_[-o[:, 1], o[:, 0], 0 * ya]; rt /= np.linalg.norm(rt, axis=1, keepdims=True); return ya, pi_, np.arcsin(np.clip((q[:, :, 2] * rt).sum(1), -1, 1))
        ya, pi_, ro = [gf(x, fps * (max(.14, silliq[0]) if silliq else .14)) for x in bur3(W['head'])]; cy = gf(bur3(W['spine_03'])[0], fps * .2); Y0 = np.full(n, math.radians(nigoh)) if nigoh != 'ozi' else gf(ya, fps * .3); Y0 = Y0 + 2 * math.pi * round((cy.mean() - Y0.mean()) / 2 / math.pi)
        ya = Y0 + np.clip((ya - np.median(ya)) * (bosh_qism if nigoh != 'ozi' else 0), -.21, .21); ya = cy + np.clip(ya - cy, -.87, .87); pi_ = math.radians(bosh_kotar * .5 - 1) + np.clip((pi_ - np.median(pi_)) * bosh_qism, -.10, .10); ro = np.clip((ro - ro.mean()) * bosh_qism, -.07, .07)
        W['head'] = (Ro.from_euler('z', ya[:, None]) * Ro.from_euler('x', -pi_[:, None]) * Ro.from_euler('y', ro[:, None])).as_matrix(); c = Ro.from_matrix(W['spine_03']); W['neck_01'] = (c * Ro.from_rotvec((c.inv() * Ro.from_matrix(W['head'])).as_rotvec() * .5)).as_matrix()
    from mathutils import Matrix, Vector
    def yur(k, w=None):                                                                           # oldinga kinematika: tovon va uch balandligi
        pp = {}; pp['pelvis'] = pos
        for s in 'lr':
            h = pos + (W['pelvis'] @ (np.array(B['thigh_' + s].head_local) - ph)); q = h + W['thigh_' + s] @ yn('thigh_' + s); o = q + W['calf_' + s] @ yn('calf_' + s); u = o + W['foot_' + s] @ yn('foot_' + s); pp[s] = (o, u)
        return pp
    Q = yur(0); rf, rb = B['foot_l'].head_local.z, B['ball_l'].head_local.z; past = np.minimum.reduce([Q['l'][0][:, 2] - rf, Q['l'][1][:, 2] - rb, Q['r'][0][:, 2] - rf, Q['r'][1][:, 2] - rb]); kr = np.ones(7) / 7; e = np.convolve(np.pad(past, 3, 'edge'), kr, 'valid') if togri else np.full(n, np.percentile(past, 10)); e = __import__('scipy.ndimage', fromlist=['x']).gaussian_filter1d(e, (.05 if simm else .10) * fps, mode='nearest'); pos[:, 2] -= e
    if imo != 1.:                                   # imo-ishora kuchi: qo'l o'zining o'rtacha holati atrofida kamroq harakatlanadi, vaqti o'zgarmaydi
        for yo in 'lr':
            old = W['spine_03'].copy()
            for k in ('upperarm_', 'lowerarm_', 'hand_'):
                q = Ro.from_matrix(old.transpose(0, 2, 1) @ W[k + yo]); o = q.mean(); W[k + yo] = old @ (o * Ro.from_rotvec((o.inv() * q).as_rotvec() * imo)).as_matrix()
    if tush != 1.:                                  # yelka-tirsak tanaga yaqinlashadi, bilakning bukilishi saqlanadi: tinch suhbatdagi qo'l
        for yo, q in (('l', 1), ('r', -1)):
            u = W['upperarm_' + yo] @ yn('upperarm_' + yo); u /= np.linalg.norm(u, axis=1, keepdims=True); d = W['spine_03'] @ np.array([q * .16, -.06, -1.]); d /= np.linalg.norm(d, axis=1, keepdims=True); an = np.arccos(np.clip((u * d).sum(1), -1, 1)); ax_ = np.cross(u, d); ax_ /= np.linalg.norm(ax_, axis=1, keepdims=True) + 1e-9; g = Ro.from_rotvec(ax_ * (an * (1 - tush))[:, None]).as_matrix(); [W.__setitem__(k + yo, g @ W[k + yo]) for k in ('upperarm_', 'lowerarm_', 'hand_')]
    if qol_yaqin:
        for s, q in (('l', 1), ('r', -1)):
            R = Ro.from_euler('y', q * qol_yaqin, degrees=True).as_matrix(); C = W['spine_03']; [W.__setitem__(k + s, C @ R @ C.transpose(0, 2, 1) @ W[k + s]) for k in ('upperarm_', 'lowerarm_', 'hand_')]
    I = np.repeat(np.eye(3)[None], n, 0); W['Root'] = I; AL = np.array([math.nan])
    for bn in NB[1:]:
        bo = B[bn]; A = np.array(bo.matrix_local.to_3x3()); pa = bo.parent; pa = pa.name if pa else None; Wp = W.get(pa, I); q = Ro.from_matrix(A.T @ Wp.transpose(0, 2, 1) @ W[bn] @ A).as_quat()[:, [3, 0, 1, 2]]
        for i in range(1, n): q[i] *= 1 if q[i] @ q[i - 1] >= 0 else -1
        p = r.pose.bones[bn]; p.rotation_mode = 'QUATERNION'
        if bn == 'pelvis': lo = (pos - ph) @ A
        for i in range(0, n, 1):
            if i % qadam and i != n - 1: continue
            p.rotation_quaternion = q[i]; p.keyframe_insert('rotation_quaternion', frame=kadr0 + i)
            if bn == 'pelvis': p.location = lo[i]; p.keyframe_insert('location', frame=kadr0 + i)
    r.location.x, r.location.y = joy[0], joy[1]
    ox = [np.array(Q[s][1][:, :2]) for s in 'lr']; ye = [np.diff(o, axis=0)[(Q[s][1][1:, 2] - rb - e[1:]) < .12] for o, s in zip(ox, 'lr')]; print('kaft burilishi', BUR); print('HARAKAT', f.split('/')[-1], n, 'kadr; masofa', (pos[-1] - pos[0]).round(1), 'sirpanish', [round(float(np.linalg.norm(y, axis=1).mean()), 3) if len(y) else None for y in ye]); return kadr0 + n - 1
