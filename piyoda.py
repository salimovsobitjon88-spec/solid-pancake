"""Piyodalar: oldindan pishirilgan 24 holatli yurish (piyoda_*.npz). 1 birlik = 1 m. Oldi -y tomonga."""
import bpy, numpy as np, math, os, glob
from mathutils import Matrix
J = os.path.dirname(os.path.abspath(__file__)); _K = {}
def material(Mt, nom, rough, tus=None, tukli=0.):
    a = Mt(nom); q = a.N('Attribute', attribute_name='rang'); c = q.outputs['Color']
    if tus: h = a.N('Mix', data_type='RGBA', blend_type='MULTIPLY'); h.inputs[0].default_value = 1.; a.L(c, h.inputs[6]); h.inputs[7].default_value = (*tus, 1); c = h.outputs[2]
    a.L(c, a.B.inputs['Base Color']); a.B.inputs['Roughness'].default_value = rough
    if tukli: a.B.inputs['Sheen Weight'].default_value = tukli
    if nom == 'pteri': a.B.inputs['Subsurface Weight'].default_value = .2; a.B.inputs['Subsurface Scale'].default_value = .01
    if nom == 'psoch':                              # soch tolalari: tik cho'zilgan chiziqlar rangda va bo'rtmada
        mp = a.N('Mapping'); mp.inputs['Scale'].default_value = (420, 420, 14); a.L(a.N('TexCoord').outputs['Object'], mp.inputs[0]); z = a.shov(1., 3, mp.outputs[0]); k = a.N('MapRange'); k.inputs[1].default_value = .3; k.inputs[2].default_value = .7; k.inputs[3].default_value = .25; k.inputs[4].default_value = 1.25; a.L(z, k.inputs[0]); h = a.N('VectorMath', operation='SCALE'); a.L(c, h.inputs[0]); a.L(k.outputs[0], h.inputs[3]); a.L(h.outputs[0], a.B.inputs['Base Color'])
        b = a.N('Bump'); b.inputs['Strength'].default_value = .8; b.inputs['Distance'].default_value = .004; a.L(z, b.inputs['Height']); a.L(b.outputs[0], a.B.inputs['Normal']); a.B.inputs['Specular IOR Level'].default_value = .35
    return a.tayyor()
def soch_mat(d):
    m = bpy.data.materials.new('piyoda_tola'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); h = t.nodes.new('ShaderNodeBsdfHairPrincipled'); o = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(h.outputs[0], o.inputs[0]); oq = d['oq']
    h.parametrization = 'COLOR' if oq.any() else 'MELANIN'; [setattr(x, 'default_value', (*map(float, oq), 1)) for x in h.inputs if x.name == 'Color' and oq.any()]
    for k, v in (('Melanin', float(d['mel'])), ('Melanin Redness', float(d['qiz'])), ('Roughness', .36), ('Radial Roughness', .48), ('Random Color', .25), ('Random Roughness', .2)):
        if k in h.inputs: h.inputs[k].default_value = v
    return m
_S = {}
def _boshi(f, m): t = np.where(m != 3)[0].max() + 1; return f[t:].min() if t < len(m) else 0     # qobiq eng oxirgi bo'lak
def soch(kim):                                      # haqiqiy tolalar: bitta egri chiziq to'plami, hamma nusxaga umumiy; 24 ta bosh matritsasi
    if kim in _S: return _S[kim]
    d = np.load(f'{J}/soch_{kim}.npz'); p = d['p'].astype('f4') / 2e4; n, k = p.shape[:2]; cu = bpy.data.hair_curves.new('piyoda_soch_' + kim); cu.add_curves([k] * n); cu.points.foreach_set('position', p.ravel())
    a = cu.attributes.get('radius') or cu.attributes.new('radius', 'FLOAT', 'POINT'); a.data.foreach_set('value', (d['r'].astype('f4') / 1e7).ravel()); cu.materials.append(soch_mat(d)); _S[kim] = cu, [Matrix(x.tolist()) for x in d['M']]; return _S[kim]
def soch_qoy(o, kim, C): cu, M = soch(kim); q = bpy.data.objects.new('piyoda_soch', cu); q.parent = o; q.matrix_basis = M[0]; C.objects.link(q); return q
def meshlar(Mt, kim, tus, i):                       # 24 holat mesh, materiallari umumiy
    if kim not in _K: d = np.load(f'{J}/piyoda_{kim}.npz'); _K[kim] = {k: d[k] for k in d.files}
    d = _K[kim]; ms = [material(Mt, 'pteri', .5), material(Mt, 'pkiyim', .85, tus, .15), material(Mt, 'ppoy', .4), material(Mt, 'psoch', .5)]; R = []; f = d['f'].astype('i4'); c = np.c_[d['c'].astype('f4'), np.ones(len(d['c']), 'f4')]
    ft = f.reshape(-1, 3); mt = d['m'].astype('i4'); b0 = _boshi(ft, mt); qob = ft.min(1) >= b0      # qobiq o'chadi, o'rniga bosh terisi soch rangiga bo'yaladi
    if b0:
        from scipy.spatial import cKDTree
        sd = np.load(f'{J}/soch_{kim}.npz'); M0 = sd['M'][0]; il = sd['p'][:, :2].reshape(-1, 3) / 2e4 @ M0[:3, :3].T + M0[:3, 3]; v0 = d['v'][0] / 1e4; dt = cKDTree(il).query(v0)[0]; te = np.zeros(len(v0), bool); te[ft[mt == 0]] = True; w = (np.clip((.011 - dt) / .007, 0, 1) * te)[:, None]; sr = c[b0:, :3].mean(0); c[:, :3] = c[:, :3] * (1 - w) + sr * w
        qo = np.unique(ft[(mt == 3) & ~qob]); te_ = c[np.unique(ft[mt == 0]), :3].mean(0); c[qo, :3] = c[qo, :3] * .3 + te_ * .7     # qosh yumshoqroq
        ft = ft[~qob]; mt = mt[~qob]; f = ft
    for h in range(24):
        v = d['v'][h].astype('f4') / 1e4; me = bpy.data.meshes.new(f'piyoda_{kim}{i}_{h}'); me.vertices.add(len(v)); me.vertices.foreach_set('co', v.ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3)); me.update(calc_edges=True); [me.materials.append(m) for m in ms]
        me.polygons.foreach_set('material_index', mt); me.shade_smooth(); a = me.color_attributes.new('rang', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', c.ravel()); R.append(me)
    return R, float(d['davr']), float(d['tez'])
TUS = [(1, 1, 1), (.55, .5, .5), (1.5, 1.25, 1.05), (.7, .95, .8)]
class Piyodalar:                                    # yo'lak bo'ylab yuruvchilar; kadr(f) har kadrda holat va joyni qo'yadi
    def __init__(s, Mt, S, C, y0, y1, zich=.09, kim=None, sid=1, joy=0., turlar=2, x_max=30.):
        R = np.random.default_rng(sid); kim = kim or sorted(os.path.basename(p)[7:-4] for p in glob.glob(J + '/piyoda_*.npz')); T = [(*meshlar(Mt, k, TUS[j], j), k) for k in kim for j in range(turlar)]; s.L = []; s.H = []; nav = []; KY = S['KY']; a, b = next((a, b) for a, b in S['KX'] if a < 0 < b)
        for e, q in ((a, -1), (b, 1)):
            for _ in range(int((y1 - y0) * zich)):
                yo = R.choice([-1, 1]); y = R.uniform(y0, y1); nav = (nav or list(R.permutation(len(T)))); m, dv, tz, km = T[nav.pop()]; k = R.uniform(.95, 1.05); x = e + q * (R.uniform(1.65, 2.15) if yo > 0 else R.uniform(2.45, 3.0))
                if any(k0 - 1.5 < y < k1 + 1.5 for k0, k1 in KY): continue
                if any(abs(x - l[2]) < .55 and abs(y - l[3]) < 1.4 for l in s.L): continue
                o = bpy.data.objects.new('piyoda', m[0]); o.scale = (k,) * 3; o.rotation_euler[2] = math.pi if yo > 0 else 0.; C.objects.link(o); s.L.append((o, m, x, y, yo, R.uniform(), dv, tz * k, joy)); s.H.append((soch_qoy(o, km, C), soch(km)[1]))
        s.kadr(1)
    def ol(s, l):                                   # bitta piyodani sochi bilan birga olib tashlash
        i = next(i for i, x in enumerate(s.L) if x is l); [bpy.data.objects.remove(o) for o in (s.H[i][0], l[0])]; s.L.pop(i); s.H.pop(i)
    def kadr(s, f, fps=24):
        t = (f - 1) / fps
        for (o, m, x, y, yo, fz, dv, tz, joy), (q, M) in zip(s.L, s.H): i = int((fz + t / dv) * 24) % 24; o.data = m[i]; q.matrix_basis = M[i]; o.location = (x + joy, y + yo * tz * t, .16)
