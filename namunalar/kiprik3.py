"""Alohida tolali kiprik. kiprik3.tolali(O['eyelashes']) : tekis kartani yashiradi, o'rniga tolalar; suyak va mimika (koz_yum) kartadan ko'chadi. 1 birlik = 10 sm"""
import bpy, numpy as np
from collections import defaultdict
def _chiz(P, n):                                         # nuqtalar yo'li bo'yicha teng n nuqta
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, d[-1], n) if np.isscalar(n) else np.asarray(n) * d[-1]
    return np.stack([np.interp(t, d, P[:, k]) for k in range(3)], 1)
def tolali(o, ust=105, ost=58, uz=.088, uz_ost=.05, r=.00075, rang=(.012, .008, .006), sid=4, qad=9, drv=True):
    rn = np.random.RandomState(sid); q = o.data; P = np.array([v.co for v in q.vertices]); par = list(range(len(P)))
    def f(a):
        while par[a] != a: a = par[a]
        return a
    B = defaultdict(int)
    for e in q.edges: par[f(e.vertices[0])] = f(e.vertices[1])
    for p in q.polygons:
        for e in p.edge_keys: B[e] += 1
    C = defaultdict(list); [C[f(i)].append(i) for i in range(len(P))]; M = np.array(o.matrix_world); I = np.linalg.inv(M); W = P @ M[:3, :3].T + M[:3, 3]; T = []; YU = []; KM = []; cz = {}
    for c in C.values(): s = W[c, 0].mean() > 0; cz.setdefault(s, []).append(W[c])
    mz = {s: np.concatenate(a) for s, a in cz.items()}
    for c in C.values():
        K = W[c]; s = K[:, 0].mean() > 0; M0 = mz[s]; yu = K[:, 2].mean() > M0[:, 2].mean(); x0, x1 = K[:, 0].min(), K[:, 0].max(); mx = (x0 + x1) / 2; R = (x1 - x0) / 2
        cy, cc = K[:, 1].max() + .02, (M0[:, 2].min() + M0[:, 2].max()) / 2; ch = [e for e, n in B.items() if n == 1 and e[0] in set(c)]; b = sorted({v for e in ch for v in e}); Kb = W[b]
        L = []                                           # ildiz chizig'i: har x bo'lagida ko'z markaziga eng yaqin chet nuqta
        for a, z in zip(np.linspace(x0, x1, 15)[:-1], np.linspace(x0, x1, 15)[1:]):
            k = Kb[(Kb[:, 0] >= a) & (Kb[:, 0] <= z)]
            if len(k): L.append(k[np.argmin(np.hypot(k[:, 2] - cc, (k[:, 1] - cy) * 1.0))])
        L = np.array(L); L[1:-1] = (L[:-2] + 2 * L[1:-1] + L[2:]) / 4; n = ust if yu else ost; u = np.sort(np.clip(np.linspace(.03, .97, n) + rn.normal(0, .35 / n, n), 0, 1)); D = _chiz(L, u); D[:, 2] += rn.uniform(-.0015, .0015, n); D[:, 1] += rn.uniform(-.002, .002, n)
        if not yu: D[:, 1] -= .009; D[:, 2] += .003
        g = np.cumsum(rn.rand(n) < .38); uc = []
        for i in range(n):
            e = (D[i, 0] - mx) / R * (1 if s else -1); l = (uz if yu else uz_ost) * (.62 + .38 * np.sin(np.pi * np.clip((e + 1.15) / 2.1, 0, 1))) * (1 + .28 * max(e, 0)) * rn.uniform(.72, 1.08); sp = np.sign(D[i, 0] - mx) * abs(e) ** 1.2 * .62 + rn.normal(0, .07)
            d0 = np.array([sp * .7, -1, -.18 if yu else -.42]); d1 = np.array([sp * 1.1, -.55, 1.05 if yu else -.62]); d0 /= np.linalg.norm(d0); d1 /= np.linalg.norm(d1); p = D[i]; uc.append((p, p + d0 * l * .48, p + d0 * l * .48 + d1 * l * .62))
        uc = np.array(uc)
        for k in np.unique(g): m = g == k; uc[m, 2] += (uc[m, 2].mean(0) - uc[m, 2]) * .55; uc[m, 1] += (uc[m, 1].mean(0) - uc[m, 1]) * .15
        YU += [yu] * n; KM += [f(c[0])] * n; T += [(z, r * (1. if yu else .72) * rn.uniform(.8, 1.15)) for z in uc]
    YU = np.array(YU); V, F, t = [], [], np.linspace(0, 1, qad)[:, None]
    for (a, b, c), rr in T:
        Q = (1 - t) ** 2 * a + 2 * t * (1 - t) * b + t ** 2 * c; tg = np.gradient(Q, axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True); n1 = np.cross(tg, [1, .13, .07]); n1 /= np.linalg.norm(n1, axis=1, keepdims=True); n2 = np.cross(tg, n1); w = rr * (1 - t ** 1.6 * .93); k = len(V)
        for j in range(qad): V += [Q[j] + w[j] * (np.cos(h) * n1[j] + np.sin(h) * n2[j]) for h in (0, 2.094, 4.189)]
        F += [(k + j * 3 + h, k + j * 3 + (h + 1) % 3, k + j * 3 + 3 + (h + 1) % 3, k + j * 3 + 3 + h) for j in range(qad - 1) for h in range(3)]
    V = np.array(V) @ I[:3, :3].T + I[:3, 3]; me = bpy.data.meshes.new('kiprik'); me.from_pydata(V.tolist(), [], F); me.polygons.foreach_set('use_smooth', [True] * len(F)); y = bpy.data.objects.new('kiprik_tola', me); bpy.context.collection.objects.link(y); y.parent = o.parent; y.matrix_parent_inverse = o.matrix_parent_inverse.copy(); y.matrix_basis = o.matrix_basis.copy()
    k = bpy.data.materials.new('kiprik_tola'); k.use_nodes = True; b = k.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*rang, 1); b.inputs['Roughness'].default_value = .42; b.inputs['Specular IOR Level'].default_value = .3; me.materials.append(k)
    nv = qad * 3; ild = V.reshape(-1, nv, 3); d = np.linalg.norm(ild[:, :3].mean(1)[:, None] - P[None], axis=2); d[np.array(KM)[:, None] != np.array([f(i) for i in range(len(P))])[None]] = 9e9; j = np.argsort(d, 1)[:, :4]; w = 1 / (np.take_along_axis(d, j, 1) + 1e-4) ** 2; w /= w.sum(1, keepdims=True)   # butun tola ildizi bilan yuradi
    for vg in o.vertex_groups:
        a = np.zeros(len(P))
        for v in q.vertices:
            for x in v.groups:
                if x.group == vg.index: a[v.index] = x.weight
        z = (a[j] * w).sum(1)
        if z.max() > .001:
            g = y.vertex_groups.new(name=vg.name)
            for i in np.where(z > .001)[0]: g.add(list(range(i * nv, (i + 1) * nv)), float(z[i]), 'REPLACE')
    if q.shape_keys:                                    # yumilish mimk() da 0.8: 1.0 da qovoq haddan ortiq tushadi
        y.shape_key_add(name='Basis'); bs = np.array([v.co for v in q.shape_keys.key_blocks[0].data])
        for kb in q.shape_keys.key_blocks[1:]:
            df = np.array([v.co for v in kb.data]) - bs; s = (df[j] * w[:, :, None]).sum(1); IS = ild.copy()
            if 'koz_yum' in kb.name:                     # qovoq tushganda ustki kiprik oldinga-pastga buriladi
                dz = s @ M[:3, :3].T[:, 2]; bu = np.where(YU, np.clip(-dz / (abs(dz[YU].min()) + 1e-6) * 3, .55, 1) * 1.45 if dz[YU].min() < -.02 else 0, 0); W3 = ild @ M[:3, :3].T; c0 = W3[:, :3].mean(1, keepdims=True); h = W3 - c0; ca, sa = np.cos(bu)[:, None], np.sin(bu)[:, None]; h = np.stack([h[..., 0], h[..., 1] * ca + h[..., 2] * -sa, h[..., 1] * sa + h[..., 2] * ca], -1); h[..., 1] -= bu[:, None] * .010; IS = (h + c0) @ I[:3, :3].T
            yk = y.shape_key_add(name=kb.name, from_mix=False); yk.data.foreach_set('co', (IS + s[:, None]).reshape(-1)); yk.slider_min, yk.slider_max = kb.slider_min, kb.slider_max; yk.value = kb.value
            if not drv: continue
            fc = [x for x in (q.shape_keys.animation_data.drivers if q.shape_keys.animation_data else []) if x.data_path == f'key_blocks["{kb.name}"].value']
            dr = yk.driver_add('value').driver; dr.type = 'SUM'; vr = dr.variables.new(); vr.targets[0].id_type = 'KEY'; vr.targets[0].id = q.shape_keys; vr.targets[0].data_path = f'key_blocks["{kb.name}"].value'
    for md in o.modifiers:
        if md.type == 'ARMATURE': y.modifiers.new('suyak', 'ARMATURE').object = md.object
    o.hide_render = True; return y
