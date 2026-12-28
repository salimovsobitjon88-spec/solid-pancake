"""Haqiqiy mato fizikasi bilan burma (dars 53582 + Cloth). python3 mato.py -> inson/joy/burma_<kiyim>.npy
Ko'ylak o'zining ichkariga surilgan nusxasi ustida osiladi, mato sal kattaroq: ortiqcha mato burma bo'ladi"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ARG = list(sys.argv); AYOL = len(ARG) > 2 and ARG[2] == 'ayol'; TUGMA = .97 if AYOL else .55; MANJET = .9 if AYOL else 0      # manjet butunlay ushlanadi
if __name__ == '__main__': os.environ['BURMASIZ'] = '1'
import numpy as np, bpy
from mathutils import Quaternion
def tayyor(o):                                     # subsurf qo'llanadi, vazn va UV saqlanadi
    bpy.context.view_layer.objects.active = o; [q.select_set(q == o) for q in bpy.context.view_layer.objects]
    for md in [x for x in o.modifiers if x.type == 'SUBSURF']: 
        while o.modifiers[0] != md: bpy.ops.object.modifier_move_up(modifier=md.name)
        md.levels = 1; bpy.ops.object.modifier_apply(modifier=md.name)
def co(me): X = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', X); return X.reshape(-1, 3).astype(float)
def yangi(nom, X, F): me = bpy.data.meshes.new(nom); me.from_pydata(X.tolist(), [], F); me.update(); o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); return o
def matr(o, r):                                    # har nuqtaning suyak matritsasi (chiziqli aralashma)
    G = [g.name for g in o.vertex_groups]; P = {n: np.array(r.pose.bones[n].matrix @ r.pose.bones[n].bone.matrix_local.inverted()) for n in G if n in r.pose.bones}; A = np.zeros((len(o.data.vertices), 4, 4))
    for i, v in enumerate(o.data.vertices):
        s = sum(g.weight for g in v.groups if G[g.group] in P) or 1
        for g in v.groups:
            if G[g.group] in P: A[i] += P[G[g.group]] * g.weight / s
    return A
def shim(o, X):                                    # alohida orol va butunlay belgacha bo'lsa - shim
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as C
    E = np.array([e.vertices[:] for e in o.data.edges]); n = len(X); k, l = C(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), (n, n))); t = X[:, 2].max(); return np.isin(l, [i for i in range(k) if X[l == i, 2].max() < t - 3.5])
def ish(o, r, qoy, kattalik=.05, sekin=26, tin=30, S=.1, nom=None, qalin=.45, ostki=()):
    """qoy(k): suyaklarni k (0-1) ulushda turish holatiga olib boradi"""
    tayyor(o); X0 = co(o.data); F = [list(p.vertices) for p in o.data.polygons]; n = len(X0); H = np.c_[X0, np.ones(n)]; K = []; KQ = []; SH = shim(o, X0)
    for k in np.linspace(0, 1, 7): qoy(k); bpy.context.view_layer.update(); A = matr(o, r); K.append(np.einsum('nij,nj->ni', A, H)[:, :3])
    sc = bpy.context.scene; fr = [1 + int(sekin * i / 6) for i in range(7)]; oxir = sekin + tin
    def kalitli(ob, D):
        ob.shape_key_add(name='B')
        for i, Y in enumerate(D[1:], 1):
            kb = ob.shape_key_add(name=str(i)); kb.data.foreach_set('co', Y.astype(np.float32).ravel()); 
            for j, f in enumerate(fr): kb.value = float(i == j); kb.keyframe_insert('value', frame=f)
    def nor(Y): me = bpy.data.meshes.new('_'); me.from_pydata(Y.tolist(), [], F); me.update(); N = np.empty(n * 3, np.float32); me.vertices.foreach_get('normal', N); bpy.data.meshes.remove(me); return N.reshape(-1, 3)
    SF = np.where(SH, .03, -.10)[:, None]
    kol = yangi('kol', (K[0] + nor(K[0]) * SF) * S, F); kalitli(kol, [(Y + nor(Y) * SF) * S for Y in K]); md = kol.modifiers.new('c', 'COLLISION'); kol.collision.thickness_outer = .002; kol.collision.cloth_friction = 12; kol.collision.use_culling = False
    for q in ostki:                                # ostidagi kiyim (shim) ham to'siq
        me = bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())); Z = co(me); NZ = np.empty(len(Z) * 3, np.float32); me.vertices.foreach_get('normal', NZ); kq = yangi('kol2', (Z + NZ.reshape(-1, 3) * .05) * S, [list(p.vertices) for p in me.polygons]); kq.modifiers.new('c', 'COLLISION'); kq.collision.thickness_outer = .002; kq.collision.cloth_friction = 5; kq.collision.use_culling = False; KQ.append(kq)
    ma = yangi('mato', K[0] * S, F); kalitli(ma, [Y * S for Y in K])
    E = np.array([e.vertices[:] for e in o.data.edges]); cnt = {}
    for p in F:
        for a, b in zip(p, p[1:] + p[:1]): cnt[min(a, b), max(a, b)] = cnt.get((min(a, b), max(a, b)), 0) + 1
    ch = np.zeros(n, bool); [ch.__setitem__(list(e), True) for e, c in cnt.items() if c == 1]
    pin = np.where(SH, 1., PIN(X0, ch, o)); g = ma.vertex_groups.new(name='pin'); [g.add([i], float(w), 'REPLACE') for i, w in enumerate(pin) if w > .01]
    cl = ma.modifiers.new('cl', 'CLOTH'); s = cl.settings; s.quality = 10; s.mass = .25; s.tension_stiffness = s.compression_stiffness = 18; s.shear_stiffness = 6; s.bending_stiffness = qalin; s.tension_damping = s.compression_damping = 8; s.air_damping = 1.5; s.vertex_group_mass = 'pin'; s.pin_stiffness = 1.; s.shrink_min = -kattalik; s.use_dynamic_mesh = True
    c = cl.collision_settings; c.use_collision = True; c.distance_min = .002; c.collision_quality = 4; c.use_self_collision = False; cl.point_cache.frame_start = 1; cl.point_cache.frame_end = oxir; sc.gravity = (0, 0, -9.8); sc.frame_start = 1; sc.frame_end = oxir; sc.render.fps = 25
    for q in list(bpy.context.scene.objects): 
        if q not in (kol, ma, o, r, *KQ): q.hide_viewport = True
    for f in range(1, oxir + 1): sc.frame_set(f)
    e = ma.evaluated_get(bpy.context.evaluated_depsgraph_get()); Y = co(e.data) / S; A = matr(o, r); R = np.einsum('nij,nj->ni', np.linalg.inv(A), np.c_[Y, np.ones(n)])[:, :3]; D = R - X0; D[SH] = 0; NS = nor(X0); hz = X0[~SH, 2].min(); D[SH] -= NS[SH] * (.10 * np.clip((X0[SH, 2] - hz - .02) / .15, 0, 1))[:, None]; print('SURILISH', np.abs(D).max(), np.linalg.norm(D, axis=1).mean(), 'nan', np.isnan(D).any(), n)
    return np.concatenate([X0, D], 1)              # joyi bilan birga: boshqa mashinada nuqta tartibi boshqacha bo'lishi mumkin
def joyla(X, T):                                   # burma nuqta raqami emas, joyi bo'yicha olinadi
    from scipy.spatial import cKDTree; d, j = cKDTree(T[:, :3]).query(X, k=4); w = 1 / (d ** 2 + 1e-7); w /= w.sum(1, keepdims=True); return (T[j, 3:] * w[..., None]).sum(1), d[:, 0]
def PIN(X, ch, o):
    z = X[:, 2]; t = z.max(); G = {g.index: g.name for g in o.vertex_groups}; w = np.clip((z - (t - 1.15)) / .5, 0, 1); yq = (np.abs(X[:, 0]) < 1.25) & (X[:, 1] < np.median(X[:, 1])); w = np.maximum(w, np.where(yq, np.clip((z - (t - 2.6)) / .5, 0, 1), 0)); old = (np.abs(X[:, 0]) < .22) & (X[:, 1] < np.median(X[:, 1])); w = np.maximum(w, np.where(old, TUGMA, 0))        # yoqa, yelka va tugma chizig'i ushlab turiladi
    qo = np.array([sum(g.weight for g in v.groups if 'hand' in G[g.group] or 'lowerarm' in G[g.group]) for v in o.data.vertices]); mj = ch & (qo > .3)
    if not MANJET or not mj.any(): return np.maximum(w, np.where(mj, .8, 0))
    from scipy.spatial import cKDTree; d = cKDTree(X[mj]).query(X)[0]; return np.maximum(w, np.clip((MANJET - d) / (MANJET * .4), 0, 1) * (qo > .3))
if __name__ == '__main__':
    import p1
    KIM, KIY = (ARG[2:4] + ['erkak', 'male_koylak01'][len(ARG[2:4]):]); m, O = p1.portret(KIM, '/tmp/x.png', W=64, H=64, sp=1); o = O[KIY]; r = O['suyak']; T = {b.name: (b.rotation_mode, b.rotation_quaternion.copy() if b.rotation_mode == 'QUATERNION' else b.rotation_euler.copy(), b.location.copy()) for b in r.pose.bones}; r.animation_data_clear()
    def qoy(k):
        for b in r.pose.bones:
            md, q, l = T[b.name]
            if md == 'QUATERNION': b.rotation_quaternion = Quaternion().slerp(q, k)
            else: b.rotation_euler = [v * k for v in q]
            b.location = l * k
    D = ish(o, r, qoy, ostki=[q for n, q in O.items() if isinstance(n, str) and ('jean' in n or 'pants' in n or 'shim' in n) and hasattr(q, 'modifiers')], kattalik=float(ARG[1]) if len(ARG) > 1 else .05); np.save(os.path.dirname(os.path.abspath(__file__)) + '/inson_asos/joy/burma_' + KIY + '.npy', D.astype(np.float32))
