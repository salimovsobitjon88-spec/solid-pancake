# Alpomish: Multfilm 3D ilovasining "erkak" modelidan (suyak, harakatlar, mimika saqlanadi) quriladi.
import bpy, bmesh, math, random, sys
import numpy as np
from mathutils import Vector, Matrix, kdtree

SRC = '/home/claude/work/glb/erkak.glb'
TEX = '/home/claude/work/tex/'
OUT_GLB = '/home/claude/work/out/alpomish.glb'
OUT_BLEND = '/home/claude/work/out/alpomish.blend'
random.seed(3)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
O = bpy.data.objects
for o in list(O):
    if o.name.startswith('Icosphere'):
        bpy.data.objects.remove(o)
ARM = O['Suyak']
ROOT = [o for o in O if o.name.startswith('ILDIZ_')][0]
ROOT.name = 'ILDIZ_alpomish'
BONES = [b.name for b in ARM.data.bones]

# ---------- yordamchilar ----------
def world_verts(o):
    M = o.matrix_world
    return [M @ v.co for v in o.data.vertices]

def world_normals(o):
    R = o.matrix_world.to_3x3()
    return [(R @ v.normal).normalized() for v in o.data.vertices]

def weights_of(o):
    names = {g.index: g.name for g in o.vertex_groups}
    out = []
    for v in o.data.vertices:
        out.append({names[g.group]: g.weight for g in v.groups if g.weight > 1e-4})
    return out

def smat(name, color=(0.8, 0.8, 0.8), metal=0.0, rough=0.5, tex=None, uvscale=None):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(b.outputs[0], out.inputs[0])
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Metallic'].default_value = metal
    b.inputs['Roughness'].default_value = rough
    if tex:
        t = nt.nodes.new('ShaderNodeTexImage')
        img = bpy.data.images.load(TEX + tex)
        img.pack()
        t.image = img
        nt.links.new(t.outputs[0], b.inputs['Base Color'])
    return m

def make_obj(name, verts, faces, uvs=None, mats=None, face_mat=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    if uvs is not None:
        uvl = me.uv_layers.new(name='UVMap')
        for poly in me.polygons:
            for li in poly.loop_indices:
                vi = me.loops[li].vertex_index
                uvl.data[li].uv = uvs[vi] if not isinstance(uvs, dict) else uvs[li]
    for m in (mats or []):
        me.materials.append(m)
    if face_mat:
        for i, p in enumerate(me.polygons):
            p.material_index = face_mat[i]
    for p in me.polygons:
        p.use_smooth = True
    o = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(o)
    o.parent = ARM
    o.matrix_parent_inverse = ARM.matrix_world.inverted()
    mod = o.modifiers.new('Armature', 'ARMATURE')
    mod.object = ARM
    for bn in BONES:
        o.vertex_groups.new(name=bn)
    return o

def set_weights(o, wlist):
    for i, w in enumerate(wlist):
        s = sum(w.values()) or 1
        for bn, val in w.items():
            o.vertex_groups[bn].add([i], val / s, 'REPLACE')

def dup_region(src, name, keep_face, inflate, mat, uv_fn=None, extra=None, relax=0):
    """manbadan yuzalarni nusxalaydi, normal bo'yicha shishiradi, og'irliklarni ko'chiradi"""
    P = world_verts(src); N = world_normals(src); Wt = weights_of(src)
    me = src.data
    faces = [list(p.vertices) for p in me.polygons if keep_face([P[i] for i in p.vertices])]
    used = sorted({i for f in faces for i in f})
    remap = {old: new for new, old in enumerate(used)}
    verts = []
    for i in used:
        d = inflate(P[i]) if callable(inflate) else inflate
        v = P[i] + N[i] * d
        if extra:
            v = extra(v, P[i])
        verts.append(v)
    nf = [[remap[i] for i in f] for f in faces]
    if relax:
        from collections import defaultdict
        ec = defaultdict(int)
        for f in nf:
            for k in range(len(f)):
                e = tuple(sorted((f[k], f[(k + 1) % len(f)]))); ec[e] += 1
        nb = defaultdict(set)
        for (a_, b_), c_ in ec.items():
            if c_ == 1: nb[a_].add(b_); nb[b_].add(a_)
        for _ in range(relax):
            new = {}
            for v_, ns in nb.items():
                if len(ns) == 2:
                    m_ = sum((verts[n_] for n_ in ns), Vector()) / 2
                    new[v_] = verts[v_] * 0.4 + m_ * 0.6
            for v_, p_ in new.items(): verts[v_] = p_
    uvs = [uv_fn(v) for v in verts] if uv_fn else None
    o = make_obj(name, verts, nf, uvs=uvs, mats=[mat])
    set_weights(o, [Wt[i] for i in used])
    return o

def cyl_uv(n_rep, vscale, cy=-0.02):
    def f(v):
        a = math.atan2(v.x, -(v.y - cy)) / (2 * math.pi) + 0.5
        return (a * n_rep, v.z * vscale)
    return f

def smooth(t):
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)

def bone_head(n): return ARM.matrix_world @ ARM.data.bones[n].head_local

# ---------- materiallar ----------
M_chopon = smat('REAL_koylak', (1, 1, 1), 0, 0.85, 'chopon.png')
M_sovut = smat('REAL_sovut', (1, 1, 1), 0.85, 0.38, 'sovut.png')
M_halqa = smat('REAL_halqa', (1, 1, 1), 0.9, 0.42, 'sovut_halqa.png')
M_belbog = smat('REAL_belbog', (1, 1, 1), 0, 0.55, 'belbog.png')
M_charm = smat('REAL_charm', (1, 1, 1), 0, 0.6, 'charm.png')
M_dubulga = smat('REAL_dubulga', (0.42, 0.42, 0.44), 0.9, 0.45)
M_oltin = smat('REAL_oltin', (0.83, 0.62, 0.25), 1.0, 0.3)
M_kamon = smat('REAL_kamon', (0.16, 0.07, 0.035), 0.0, 0.35)
M_tor = smat('REAL_tor', (0.85, 0.80, 0.68), 0.0, 0.6)
M_pat = smat('REAL_pat', (0.32, 0.02, 0.02), 0.0, 0.8)
M_yogoch = smat('REAL_yogoch', (0.48, 0.33, 0.18), 0.0, 0.6)
smat('REAL_poyabzal', (0.075, 0.042, 0.024), 0.0, 0.5)

Koylak, Shim, Teri = O['Koylak'], O['Shim'], O['Teri']

# ---------- teri: bug'doyrang va qisqa soqol ----------
def paint_skin():
    img = bpy.data.images['teri_erkak']
    w, h = img.size
    a = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
    # quyoshda qoraygan bug'doyrang
    a[..., 0] *= 0.86; a[..., 1] *= 0.70; a[..., 2] *= 0.56
    P = world_verts(Teri); me = Teri.data; uv = me.uv_layers.active.data
    nose = min([p for p in P if p.z > 1.55], key=lambda p: p.y)
    nz = nose.z
    mask = np.zeros((h, w), dtype=np.float32)
    from PIL import Image, ImageDraw
    mimg = Image.new('L', (w, h), 0); dr = ImageDraw.Draw(mimg)
    def beard_strength(p):
        if p.z < 1.50 or p.z > nz + 0.02: return 0
        if p.y > nose.y + 0.13: return 0                       # boshning orqa yarmi
        # mo'ylov: burun ostidan labgacha
        if abs(p.x) < 0.036 and nz - 0.030 < p.z < nz - 0.010: return 0.95
        # lablar ochiq qoladi
        if abs(p.x) < 0.033 and nz - 0.060 < p.z <= nz - 0.030: return 0
        # yonoqning yuqori qismi ochiq
        if p.z > nz - 0.01 and abs(p.x) < 0.06: return 0
        # bo'yin ostiga qarab so'nadi
        s = smooth((p.z - 1.505) / 0.025)
        return 0.95 * s
    for poly in me.polygons:
        st = [beard_strength(P[i]) for i in poly.vertices]
        val = sum(st) / len(st)
        if val <= 0.02: continue
        pts = [(uv[li].uv.x * w, (1 - uv[li].uv.y) * h) for li in poly.loop_indices]
        dr.polygon(pts, fill=int(val * 255))
    from PIL import ImageFilter
    mimg = mimg.filter(ImageFilter.GaussianBlur(3.5))
    mask = np.array(mimg, dtype=np.float32)[::-1] / 255.0  # Blender pikseli pastdan
    noise = np.random.default_rng(5).random((h, w)).astype(np.float32)
    stub = np.clip(mask * (0.82 + 0.18 * noise), 0, 1) * 0.85
    dark = np.array([0.05, 0.034, 0.024], dtype=np.float32)
    if '--redtest' in sys.argv: dark = np.array([1.0, 0, 0], dtype=np.float32)
    for c in range(3):
        a[..., c] = a[..., c] * (1 - stub * 0.93) + dark[c] * stub * 0.93
    img.pixels[:] = a.ravel()
    img.pack()
paint_skin()

# ---------- yuz tuzilishi: kengroq jag', oldinga chiqqan iyak (mimika kalitlari ham birga suriladi) ----------
def reshape_face():
    me = Teri.data; M = Teri.matrix_world; Mi = M.inverted(); R = Mi.to_3x3()
    P = world_verts(Teri)
    nose = min([p for p in P if p.z > 1.55], key=lambda p: p.y)
    nz = nose.z
    deltas = {}
    for i, p in enumerate(P):
        if p.z < 1.50 or p.z > nz + 0.03: continue
        # jag': burun ostidan iyakkacha kuchli, yuqoriga so'nadi
        t = smooth((nz + 0.03 - p.z) / 0.06) * smooth((p.z - 1.50) / 0.03)
        if t <= 0: continue
        front = smooth((nose.y + 0.16 - p.y) / 0.08)
        d = Vector((p.x * 0.07 * t, 0, 0))
        if p.z < nz - 0.06:
            d.y -= 0.005 * t * front * (1 - min(1, abs(p.x) / 0.05))
        deltas[i] = R @ d
    kb = me.shape_keys.key_blocks if me.shape_keys else []
    for i, d in deltas.items():
        me.vertices[i].co += d
        for k in kb:
            k.data[i].co += d
reshape_face()

# ---------- soqol-mo'ylov: Ergash bobo soqolining tolalari qisqartirilib, qora rangda ----------
def build_soqol():
    B = np.load('/home/claude/work/beard.npz', allow_pickle=True)
    V, F, isl, root = B['V'], B['F'], B['isl'], B['root']
    P = world_verts(Teri)
    noseE = min([p for p in P if p.z > 1.55], key=lambda p: p.y)
    noseB = Vector((0.0, -0.1605, 1.5106))
    sc = 1.02; k = 0.36
    def tr(arr):
        out = np.empty_like(arr)
        w = (arr - np.array(noseB)) * sc + np.array(noseE)
        r = w[root[isl]]
        out = r + (w - r) * k
        # yuzdan biroz tashqariga
        return out
    Vb = tr(V)
    keys = {n[2:]: tr(B[n]) for n in B.files if n.startswith('k_')}
    o = make_obj('Soqol', [Vector(v) for v in Vb], [list(f) for f in F], mats=[bpy.data.materials['REAL_soch']])
    # og'irlik: tola ildiziga eng yaqin teri nuqtasidan
    kd = kdtree.KDTree(len(P))
    for i, p in enumerate(P): kd.insert(p, i)
    kd.balance()
    TW = weights_of(Teri)
    rootw = {}
    for s_, ri in enumerate(root):
        rootw[s_] = TW[kd.find(Vector(Vb[ri]))[1]]
    set_weights(o, [rootw[isl[i]] for i in range(len(Vb))])
    o.shape_key_add(name='Basis')
    for n, arr in keys.items():
        kb = o.shape_key_add(name=n)
        for i, v in enumerate(arr): kb.data[i].co = Vector(v)
    ca = o.data.color_attributes.new('Color', 'BYTE_COLOR', 'CORNER')
    rnd = np.random.default_rng(2)
    shade = rnd.random(len(root)) * 0.5 + 0.75
    for li, l in enumerate(o.data.loops):
        s_ = isl[l.vertex_index]; g = shade[s_]
        ca.data[li].color = (0.022 * g, 0.014 * g, 0.010 * g, 1)
    return o
soqol = build_soqol()

# sochni olib tashlaymiz: dubulg'a ostida qoladi
bpy.data.objects.remove(O['Soch'])

# ---------- yelkani biroz kengaytirish (pahlavon qomati) ----------
def broaden(o):
    M = o.matrix_world; Mi = M.inverted()
    for v in o.data.vertices:
        p = M @ v.co
        t = smooth((p.z - 1.05) / 0.25) * (1 - smooth((p.z - 1.47) / 0.06))
        if t <= 0: continue
        p2 = Vector((p.x * (1 + 0.07 * t), p.y + (p.y + 0.02) * 0.05 * t, p.z))
        v.co = Mi @ p2
for nm in ('Koylak',):
    broaden(O[nm])

# ---------- choponning yuqori qismi ----------
def in_upper(pts):
    return all(p.z > 0.86 for p in pts)
chopon = dup_region(Koylak, 'Chopon', in_upper, lambda p: 0.007 + 0.009 * smooth((abs(p.x) - 0.17) / 0.05) * smooth((p.z - 1.05) / 0.1) * (1 - smooth((p.z - 1.42) / 0.05)), M_chopon, uv_fn=cyl_uv(14, 7))

# ---------- sovut (zirh) ----------
def in_torso(pts):
    c = sum(pts, Vector()) / len(pts)
    if not (0.96 < c.z < 1.47): return False
    lim = 0.195 if c.z < 1.36 else 0.21
    return abs(c.x) < lim
sovut = dup_region(Koylak, 'Sovut', in_torso, 0.020, M_sovut, uv_fn=cyl_uv(10, 4.5), relax=25)

# ko'krak ko'zgusi (oltin hoshiyali po'lat doira)
def build_kozgu():
    SP = world_verts(sovut)
    cz = 1.285
    near = [p for p in SP if abs(p.x) < 0.02 and abs(p.z - cz) < 0.02]
    fy = min(p.y for p in near) - 0.004
    verts, faces, fm = [], [], []
    seg = 40
    rings = [(0.004, -0.012, 0), (0.045, -0.009, 0), (0.06, -0.006, 1), (0.075, -0.003, 1), (0.078, 0.004, 1)]
    for r, dy, m in rings:
        for k in range(seg):
            ang = 2 * math.pi * k / seg
            verts.append(Vector((math.cos(ang) * r, fy + dy, cz + math.sin(ang) * r)))
    for i in range(len(rings) - 1):
        for k in range(seg):
            a0 = i * seg + k; a1 = i * seg + (k + 1) % seg
            faces.append([a0, a0 + seg, a1 + seg, a1]); fm.append(rings[i + 1][2])
    o = make_obj('Kozgu', verts, faces, uvs=[(0, 0)] * len(verts), mats=[M_dubulga, M_oltin], face_mat=fm)
    set_weights(o, [{'spine_03': 0.85, 'spine_02': 0.15}] * len(verts))
    return o
kozgu = build_kozgu()

# ---------- etak (choponning pastki qismi) ----------
def build_etak():
    rings, seg = 24, 72
    z0, z1 = 1.03, 0.36
    verts, uvs = [], []
    for r in range(rings):
        t = r / (rings - 1)
        z = z0 + (z1 - z0) * t
        a = 0.205 + 0.115 * t ** 1.2
        b = 0.150 + 0.075 * t ** 1.2
        cy = -0.022 + 0.01 * t
        for s in range(seg):
            ang = 2 * math.pi * s / seg
            fold = 1 + 0.018 * math.sin(ang * 9 + 0.7) * t
            # old tomonda ochiq ariqcha (chopon etagi bir-birini yopadi)
            x = math.sin(ang) * a * fold
            y = cy - math.cos(ang) * b * fold
            verts.append(Vector((x, y, z)))
            uvs.append((s / seg * 14, z * 7))
    faces = []
    for r in range(rings - 1):
        for s in range(seg):
            a0 = r * seg + s; a1 = r * seg + (s + 1) % seg
            zr = z0 + (z1 - z0) * (r + 0.5) / (rings - 1)
            faces.append([a0, a1, a1 + seg, a0 + seg])
    o = make_obj('Etak', verts, faces, uvs=uvs, mats=[M_chopon])
    W = []
    for v in verts:
        wp = smooth((v.z - 0.80) / 0.20) * 0.75 + 0.25
        side = 1 / (1 + math.exp(-v.x / 0.045))
        rest = 1 - wp
        W.append({'pelvis': wp, 'thigh_l': rest * side, 'thigh_r': rest * (1 - side)})
    set_weights(o, W)
    return o
etak = build_etak()

# ---------- belbog' ----------
def build_belbog():
    seg = 72; zs = [0.955, 0.985, 1.015, 1.045, 1.07]
    verts, uvs = [], []
    for i, z in enumerate(zs):
        bulge = 0.012 * math.sin(math.pi * i / (len(zs) - 1))
        for s in range(seg):
            ang = 2 * math.pi * s / seg
            a = 0.212 + bulge + 0.003 * math.sin(ang * 13)
            b = 0.162 + bulge
            verts.append(Vector((math.sin(ang) * a, -0.025 - math.cos(ang) * b, z)))
            uvs.append((s / seg * 6, i / (len(zs) - 1)))
    faces = []
    for r in range(len(zs) - 1):
        for s in range(seg):
            a0 = r * seg + s; a1 = r * seg + (s + 1) % seg
            faces.append([a0, a1, a1 + seg, a0 + seg])
    n0 = len(verts)
    # tugun va ikki uchi (old chap tomonda)
    def tail(x0, ang_off, ln, w):
        base = len(verts)
        for k in range(7):
            t = k / 6
            cx = x0 + ang_off * t
            z = 1.0 - ln * t
            y = -0.195 - 0.02 * math.sin(t * 2.5)
            ww = w * (1 - 0.25 * t)
            verts.append(Vector((cx - ww, y, z))); uvs.append((0, t))
            verts.append(Vector((cx + ww, y, z))); uvs.append((1, t))
        for k in range(6):
            i = base + k * 2
            faces.append([i, i + 1, i + 3, i + 2])
    tail(0.09, -0.015, 0.27, 0.032)
    tail(0.125, 0.03, 0.22, 0.03)
    o = make_obj('Belbog', verts, faces, uvs=uvs, mats=[M_belbog])
    W = []
    for i, v in enumerate(verts):
        if i < n0:
            W.append({'pelvis': 0.65, 'spine_01': 0.35})
        else:
            W.append({'pelvis': 0.8, 'thigh_l': 0.2 * smooth((1.0 - v.z) / 0.25)})
    set_weights(o, W)
    return o
belbog = build_belbog()

# ---------- etik ----------
def in_boot(pts): return all(p.z < 0.50 for p in pts)
etik = dup_region(Shim, 'Etik', in_boot, lambda p: 0.006 + 0.012 * smooth((p.z - 0.40) / 0.10), M_charm,
                  uv_fn=cyl_uv(3, 3))

# ---------- dubulg'a, uning gardishi va to'r yoqa ----------
def head_section(z, tol=0.006):
    pts = [p for o in (O['SochTagi'], Teri) for p in world_verts(o) if abs(p.z - z) < tol and p.z > 1.55 and abs(p.x) < 0.12]
    xs = [p.x for p in pts]; ys = [p.y for p in pts]
    return max(abs(min(xs)), max(xs)), (min(ys) + max(ys)) / 2, (max(ys) - min(ys)) / 2

def lathe(name, prof, seg, mat, cy, ax, by, close_top=True, uvx=1.0):
    """prof: [(r_nisbat, z)], ellips bo'yicha aylantiradi"""
    verts, uvs = [], []
    for i, (r, z) in enumerate(prof):
        for s in range(seg):
            ang = 2 * math.pi * s / seg
            verts.append(Vector((math.sin(ang) * ax * r, cy - math.cos(ang) * by * r, z)))
            uvs.append((s / seg * uvx, i / (len(prof) - 1)))
    faces = []
    for r in range(len(prof) - 1):
        for s in range(seg):
            a0 = r * seg + s; a1 = r * seg + (s + 1) % seg
            faces.append([a0, a1, a1 + seg, a0 + seg])
    if close_top:
        top = len(verts); verts.append(Vector((0, cy, prof[-1][1] + 0.002))); uvs.append((0.5, 1))
        last = (len(prof) - 1) * seg
        for s in range(seg):
            faces.append([last + s, last + (s + 1) % seg, top])
    o = make_obj(name, verts, faces, uvs=uvs, mats=[mat])
    return o, verts

rim_z = 1.672
hx, hcy, hy = head_section(rim_z)
ax, by = hx + 0.016, hy + 0.016
prof = [(1.0, rim_z - 0.004), (1.01, rim_z + 0.02)]
for k in range(1, 15):
    t = k / 14
    r = math.cos(t * math.pi / 2) ** 0.85
    z = rim_z + 0.02 + 0.115 * math.sin(t * math.pi / 2) ** 0.9 + 0.035 * t ** 3
    prof.append((max(r, 0.03), z))
prof += [(0.03, prof[-1][1] + 0.035), (0.012, prof[-1][1] + 0.045)]
dubulga, dv = lathe('Dubulga', prof, 64, M_dubulga, hcy, ax, by)
set_weights(dubulga, [{'head': 1.0}] * len(dv))
gardish, gv = lathe('Gardish', [(1.0, rim_z - 0.008), (1.035, rim_z - 0.004), (1.04, rim_z + 0.014), (1.012, rim_z + 0.024)],
                    64, M_oltin, hcy, ax, by, close_top=False)
set_weights(gardish, [{'head': 1.0}] * len(gv))
# to'r yoqa (bo'yin va yelkani yopadi, yuz ochiq)
def build_yoqa():
    rows, seg = 9, 64
    verts, uvs, faces, W = [], [], [], []
    z_top, z_bot = rim_z + 0.004, 1.455
    for r in range(rows):
        t = r / (rows - 1)
        z = z_top + (z_bot - z_top) * t
        a = ax * (1.0 + 0.85 * t ** 1.4) + 0.01
        b = by * (1.0 + 0.55 * t ** 1.4) + 0.01
        cy = hcy + 0.035 * t
        for s in range(seg + 1):
            # yuz qismi ochiq: -55..+55 daraja old tomonda yo'q
            ang = math.radians(58) + (2 * math.pi - math.radians(116)) * s / seg
            verts.append(Vector((math.sin(ang) * a, cy - math.cos(ang) * b, z)))
            uvs.append((s / seg * 8, t * 2))
            wh = 1 - smooth((t - 0.25) / 0.6)
            ws = smooth((t - 0.6) / 0.4)
            W.append({'head': wh, 'neck_01': max(0.0, 1 - wh - ws), 'spine_03': ws})
    for r in range(rows - 1):
        for s in range(seg):
            a0 = r * (seg + 1) + s
            faces.append([a0, a0 + 1, a0 + seg + 2, a0 + seg + 1])
    o = make_obj('Yoqa', verts, faces, uvs=uvs, mats=[M_halqa])
    set_weights(o, W)
    return o
yoqa = build_yoqa()

# ---------- kamon (yelkada, orqada) ----------
def build_kamon():
    L = 0.60  # yarim uzunlik
    n = 60; sec = 10
    def center(s):  # bukilish: tor tomonga botiq, uchlari teskari qayrilgan
        u = abs(s) / L
        y = 0.075 * (1 - u ** 2)
        if u > 0.80:
            y += 0.012 * ((u - 0.80) / 0.20) ** 2
        return Vector((s, y, 0))
    verts, faces, uvs, fm = [], [], [], []
    for i in range(n + 1):
        s = -L + 2 * L * i / n
        u = abs(s) / L
        wdt = 0.017 * (1 - 0.5 * u) + 0.007
        thk = 0.011 * (1 - 0.45 * u) + 0.005
        c = center(s)
        for k in range(sec):
            ang = 2 * math.pi * k / sec
            verts.append(c + Vector((0, math.cos(ang) * thk, math.sin(ang) * wdt)))
            uvs.append((k / sec, i / n))
    for i in range(n):
        s = -L + 2 * L * (i + 0.5) / n
        mi = 2 if abs(s) < 0.06 else (1 if abs(s) > L * 0.93 else 0)
        for k in range(sec):
            a0 = i * sec + k; a1 = i * sec + (k + 1) % sec
            faces.append([a0, a1, a1 + sec, a0 + sec]); fm.append(mi)
    # tor (ip)
    t0 = center(-L) + Vector((0.004, -0.006, 0)); t1 = center(L) + Vector((-0.004, -0.006, 0))
    base = len(verts)
    for j, p in enumerate((t0, t1)):
        for k in range(6):
            ang = 2 * math.pi * k / 6
            verts.append(p + Vector((0, math.cos(ang) * 0.0018, math.sin(ang) * 0.0018))); uvs.append((0, 0))
    for k in range(6):
        faces.append([base + k, base + (k + 1) % 6, base + 6 + (k + 1) % 6, base + 6 + k]); fm.append(3)
    # orqaga joylash: kamon tekisligi orqa bilan parallel, diagonal
    up_end = Vector((-0.24, 0, 1.52)); lo_end = Vector((0.30, 0, 0.86))
    d = (up_end - lo_end); ln = d.length; d.normalize()
    mid = (up_end + lo_end) / 2
    rot_ang = math.atan2(d.z, d.x)
    sc = ln / (2 * L)
    back_y = 0.165
    out = []
    for v in verts:
        x, y, z = v.x * sc, v.y, v.z
        # x o'qi kamon bo'ylab, y orqadan tashqariga (tor tanaga yaqin), z kamon eni
        X = mid.x + x * math.cos(rot_ang) - z * math.sin(rot_ang) * 0
        Z = mid.z + x * math.sin(rot_ang)
        Y = back_y + y + z * 0.0
        # enini tana tekisligiga perpendikulyar emas, orqa tekisligida burish
        perp = Vector((-math.sin(rot_ang), 0, math.cos(rot_ang)))
        p = Vector((X, Y, Z)) + perp * z
        out.append(p)
    o = make_obj('Kamon', out, faces, uvs=uvs, mats=[M_kamon, M_oltin, M_charm, M_tor], face_mat=fm)
    set_weights(o, [{'spine_03': 1.0}] * len(out))
    # tasma (kamon bandi) ko'krak orqali
    return o
kamon = build_kamon()

# ---------- sadoq (o'qdon) va o'qlar, o'ng son orqasida ----------
def build_sadoq():
    verts, faces, uvs, fm = [], [], [], []
    seg = 24; L = 0.58
    def ring(z, r, mi_uv):
        base = len(verts)
        for k in range(seg):
            ang = 2 * math.pi * k / seg
            verts.append(Vector((math.cos(ang) * r, math.sin(ang) * r * 0.8, z))); uvs.append((k / seg * 2, z * 2))
        return base
    prof = [(0.0, 0.035), (0.02, 0.045), (0.5, 0.055), (L, 0.06)]
    rings = [ring(z, r, 0) for z, r in prof]
    for i in range(len(rings) - 1):
        for k in range(seg):
            a0 = rings[i] + k; a1 = rings[i] + (k + 1) % seg
            faces.append([a0, a1, a1 + seg, a0 + seg]); fm.append(0)
    c = len(verts); verts.append(Vector((0, 0, 0))); uvs.append((0, 0))
    for k in range(seg): faces.append([rings[0] + (k + 1) % seg, rings[0] + k, c]); fm.append(0)
    # oltin halqalar
    for zc in (0.08, 0.30, L - 0.03):
        r = 0.047 + (0.06 - 0.047) * zc / L + 0.004
        b0 = len(verts)
        for z in (zc - 0.012, zc + 0.012):
            for k in range(seg):
                ang = 2 * math.pi * k / seg
                verts.append(Vector((math.cos(ang) * r, math.sin(ang) * r * 0.8, z))); uvs.append((0, 0))
        for k in range(seg):
            a0 = b0 + k; a1 = b0 + (k + 1) % seg
            faces.append([a0, a1, a1 + seg, a0 + seg]); fm.append(1)
    # o'qlar
    rnd = random.Random(4)
    for j in range(9):
        ang = 2 * math.pi * j / 9 + rnd.random() * 0.3
        rr = 0.03 * rnd.random() ** 0.5
        bx, by_ = math.cos(ang) * rr, math.sin(ang) * rr * 0.8
        top = L + 0.14 + rnd.random() * 0.05
        b0 = len(verts)
        for z in (L - 0.2, top):
            for k in range(5):
                a = 2 * math.pi * k / 5
                verts.append(Vector((bx + math.cos(a) * 0.004, by_ + math.sin(a) * 0.004, z))); uvs.append((0, 0))
        for k in range(5):
            faces.append([b0 + k, b0 + (k + 1) % 5, b0 + 5 + (k + 1) % 5, b0 + 5 + k]); fm.append(2)
        # pat
        for fa in range(3):
            a = 2 * math.pi * fa / 3 + ang
            dx, dy = math.cos(a), math.sin(a)
            p0 = len(verts)
            verts += [Vector((bx, by_, top - 0.09)), Vector((bx + dx * 0.016, by_ + dy * 0.016, top - 0.075)),
                      Vector((bx + dx * 0.016, by_ + dy * 0.016, top - 0.01)), Vector((bx, by_, top))]
            uvs += [(0, 0)] * 4
            faces.append([p0, p0 + 1, p0 + 2, p0 + 3]); fm.append(3)
    # joylash: o'ng tomonda orqada, og'zi yuqori-orqaga qiyshaygan
    R = Matrix.Rotation(math.radians(-13), 4, 'X') @ Matrix.Rotation(math.radians(-10), 4, 'Y')
    T = Matrix.Translation(Vector((-0.17, 0.15, 0.62)))
    out = [T @ R @ v for v in verts]
    o = make_obj('Sadoq', out, faces, uvs=uvs, mats=[M_charm, M_oltin, M_yogoch, M_pat], face_mat=fm)
    set_weights(o, [{'pelvis': 1.0}] * len(out))
    return o
sadoq = build_sadoq()

bpy.data.objects.remove(O['Koylak'])  # chopon ostida ko'rinmaydi

# ---------- bo'yini va balandligi: pahlavon 1.85 m ----------
ROOT.scale = (1.04, 1.04, 1.04)

bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT_BLEND, compress=True)

if '--noexport' not in sys.argv:
    bpy.ops.export_scene.gltf(filepath=OUT_GLB, export_format='GLB', export_animations=True,
                              export_animation_mode='ACTIONS', export_skins=True, export_morph=True,
                              export_image_format='WEBP', export_yup=True, export_apply=False,
                              export_texcoords=True, export_normals=True, export_materials='EXPORT',
                              export_extras=False, export_def_bones=False, export_optimize_animation_size=True)
print('DONE')
