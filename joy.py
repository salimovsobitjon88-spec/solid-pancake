"""Haqiqiy joylar. 1 birlik = 10 sm. mehmonxona(sc): amerikacha yorug' mehmonxona, chapda derazalar"""
from inson import *
J_ = A + 'joy/'
def model_(f, joy, bur_=0., k=10., nom=None):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=J_ + f); y = [o for o in bpy.data.objects if o not in old]; e = bpy.data.objects.new(nom or f, None); bpy.context.collection.objects.link(e); bpy.context.view_layer.update(); P = np.array([(o.matrix_world @ V(c))[:] for o in y if o.type == 'MESH' for c in o.bound_box]); lo, hi = P.min(0), P.max(0)
    for o in y:
        if o.parent is None: o.parent = e
        if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
    c = V(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2])); e.rotation_euler[2] = math.radians(bur_); e.scale = (k,) * 3; e.location = V(joy) - M.Rotation(math.radians(bur_), 3, 'Z') @ (c * k); return e, (hi - lo) * k
def quti(a, b, mt, q=.06):                       # ikki burchak bo'yicha, qirrasi yumaloq
    a, b = np.minimum(a, b), np.maximum(a, b); bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.scale = V(b - a); o.location = V((a + b) / 2); bpy.ops.object.transform_apply(scale=True); o.data.materials.append(mt)
    if q: w = o.modifiers.new('b', 'BEVEL'); w.width = min(q, float((b - a).min()) * .3); w.segments = 3; w.harden_normals = True; o.data.polygons.foreach_set('use_smooth', [True] * 6)
    return o
def _nod(nom):
    m, t, B = yangi(nom); L = t.links.new; tc = t.nodes.new('ShaderNodeTexCoord').outputs['Object']
    def shov(sc, k=(1, 1, 1), d=6, r=.55, dist=0.):
        mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = k; L(tc, mp.inputs[0]); n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = d; n.inputs['Roughness'].default_value = r; n.inputs['Distortion'].default_value = dist; L(mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
    def ramp(x, *st):
        r = t.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements
        while len(e) < len(st): e.new(.5)
        for q, (p, c) in zip(e, st): q.position = p; q.color = (*c, 1)
        L(x, r.inputs[0]); return r.outputs[0]
    def mr(x, a, b, p, q): r = t.nodes.new('ShaderNodeMapRange'); [setattr(r.inputs[i + 1], 'default_value', v) for i, v in enumerate((a, b, p, q))]; L(x, r.inputs[0]); return r.outputs[0]
    def mix(a, b, f, tur='MIX'):
        x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = tur
        for v, i in ((f, 0), (a, 6), (b, 7)): L(v, x.inputs[i]) if hasattr(v, 'links') else setattr(x.inputs[i], 'default_value', v if i == 0 else (*v, 1))
        return x.outputs[2]
    return m, t, B, L, tc, shov, ramp, mr, mix
def yogoch(nom='pol', ranglar=((.16, .075, .032), (.30, .155, .070), (.42, .235, .115)), taxta=True, yalt=.34):
    m, t, B, L, tc, sh, ra, mr, mix = _nod(nom); g = sh(1.1, (.12, 2.2, 2.2), 10, .62, .7); g2 = sh(6, (.05, 4, 4), 6, .6); c = ra(g, (.30, ranglar[0]), (.5, ranglar[1]), (.72, ranglar[2])); c = mix(c, ra(g2, (.35, (.45, .42, .40)), (.62, (1, 1, 1))), .75, 'MULTIPLY'); bs = [(g2, .25, .02)]
    if taxta:
        b = t.nodes.new('ShaderNodeTexBrick'); b.offset = .37; b.offset_frequency = 2
        for k, v in (('Scale', 1.), ('Brick Width', 17.), ('Row Height', 1.45), ('Mortar Size', .018), ('Mortar Smooth', .3), ('Bias', 0.)): b.inputs[k].default_value = v
        b.inputs['Color1'].default_value = (.62, .60, .58, 1); b.inputs['Color2'].default_value = (1.1, 1.08, 1.05, 1); b.inputs['Mortar'].default_value = (.10, .08, .07, 1); L(tc, b.inputs['Vector']); c = mix(c, b.outputs[0], 1., 'MULTIPLY'); bs.append((b.outputs[1], -.6, .03))
    L(c, B.inputs['Base Color']); L(mr(g2, .3, .7, yalt - .06, yalt + .14), B.inputs['Roughness']); sifat._bump(t, B, bs, tc); return m
def boyoq(nom, rang, dag=.75, don=.12):
    m, t, B, L, tc, sh, ra, mr, mix = _nod(nom); n = sh(.25, d=5); n2 = sh(14, d=3); L(mix(tuple(v * .94 for v in rang), rang, n), B.inputs['Base Color']); n3 = sh(.9, d=6); L(mr(n3, .35, .68, dag - .22, min(1, dag + .12)), B.inputs['Roughness']); sifat._bump(t, B, [(n, .15, .05), (n2, don, .012)], tc); return m
def rasm_mt(nom, sid, pal):
    m, t, B, L, tc, sh, ra, mr, mix = _nod(nom); n = sh(.16, (1 + sid * .3, 1, 1.4), 3, .5, 1.5 + sid); L(ra(n, *[(.30 + .10 * i, c) for i, c in enumerate(pal)]), B.inputs['Base Color']); B.inputs['Roughness'].default_value = .7; return m
def parda(x, y0, y1, z0, z1, mt, sid=0, n=220, burma=.45, soni=9):
    rng = np.random.default_rng(sid); u = np.linspace(0, 1, n); f = rng.uniform(0, 6, 3); K = 14; vs, fs = [], []
    for k in range(K):
        q = k / (K - 1); w = u + .012 * np.sin(6 * u + f[1]) * (1 - q); X = x + burma * (.55 + .45 * (1 - q)) * np.sin(2 * PI * soni * w + f[0]) + .18 * np.sin(2 * PI * soni * .43 * w + f[2]) * (1 - q); Y = y0 + (y1 - y0) * w; vs += [(a, b, z0 + (z1 - z0) * q) for a, b in zip(X, Y)]
    fs = [[k * n + i, k * n + i + 1, k * n + n + i + 1, k * n + n + i] for k in range(K - 1) for i in range(n - 1)]; o = yuz.obj('parda', vs, fs, mt); o.modifiers.new('s', 'SUBSURF').render_levels = 1; return o
def gilam(cx, cy, w, h, rang=(.62, .57, .50), rang2=(.30, .33, .37), soni=130000, sid=0):
    rng = np.random.default_rng(sid); quti((cx - w / 2, cy - h / 2, 0), (cx + w / 2, cy + h / 2, .08), boyoq('gilam_tag', rang, 1.), .03); x, y = rng.uniform(-w / 2, w / 2, soni), rng.uniform(-h / 2, h / 2, soni); a = rng.uniform(0, 6.3, soni); l = rng.uniform(.10, .20, soni); t = np.linspace(0, 1, 4)[None]; P = np.stack([cx + x[:, None] + np.cos(a)[:, None] * l[:, None] * .7 * t ** 1.5, cy + y[:, None] + np.sin(a)[:, None] * l[:, None] * .7 * t ** 1.5, .07 + l[:, None] * t], -1); ch = (np.abs(((x / 3.2 + y / 3.2) % 2) - 1) < .10) | (np.abs(((x / 3.2 - y / 3.2) % 2) - 1) < .10)
    for q, c in ((~ch, rang), (ch, rang2)): m, t_, B = yangi('gilam'); B.inputs['Base Color'].default_value = (*c, 1); B.inputs['Roughness'].default_value = 1; B.inputs['Specular IOR Level'].default_value = .1; sifat.tolalar('gilam', P[q], .012 * np.array([1, 1, .8, .4]), m)
def mehmonxona(sc, kun='san_giuseppe_bridge_2k.hdr', quyosh=6., osmon=1.1, W=34, Y0=-62, Y1=24, H=28, sy=0.):
    pol = yogoch(); dv = boyoq('devor', (.66, .63, .58)); ok = boyoq('oq', (.80, .79, .77), .45, .04); sh = boyoq('shift', (.80, .79, .77), .9); quti((-W, Y0, -.6), (W, Y1, 0), pol, 0); quti((-W, Y0, H), (W, Y1, H + .6), sh, 0); quti((-W, Y1, 0), (W, Y1 + 1, H), dv, 0); quti((W, Y0, 0), (W + 1, Y1, H), dv, 0); quti((-W, Y0 - 1, 0), (W, Y0, H), dv, 0)
    der = [(-52, -34), (-28, -10), (-4, 14)]; z0, z1 = 5.5, 24.; y = Y0
    for a, b in der + [(Y1, Y1)]: a > y and quti((-W - 1.6, y, 0), (-W, a, H), dv, 0); y = b
    for a, b in der:
        quti((-W - 1.6, a, 0), (-W, b, z0), dv, 0); quti((-W - 1.6, a, z1), (-W, b, H), dv, 0)
        for p, q in (((a - 1, z0 - .9), (b + 1, z0)), ((a - 1, z1), (b + 1, z1 + 1.1)), ((a - 1, z0), (a, z1)), ((b, z0), (b + 1, z1))): quti((-W - .1, p[0], p[1]), (-W + .28, q[0], q[1]), ok)
        quti((-W - .1, a - 1.3, z0 - .35), (-W + .9, b + 1.3, z0), ok); n = 3
        for i in range(n + 1): c = a + (b - a) * i / n; quti((-W - 1.1, c - .22, z0), (-W - .7, c + .22, z1), ok, .04)
        for z in (z0 + .2, (z0 + z1) / 2, z1 - .2): quti((-W - 1.1, a, z - .22), (-W - .7, b, z + .22), ok, .04)
    pm, t, B = yangi('parda'); B.inputs['Base Color'].default_value = (.86, .84, .80, 1); B.inputs['Roughness'].default_value = .9; tr = t.nodes.new('ShaderNodeBsdfTranslucent'); tr.inputs[0].default_value = (.85, .83, .78, 1); mx = t.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .5; t.links.new(B.outputs[0], mx.inputs[1]); t.links.new(tr.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], t.nodes['Material Output'].inputs[0]); qora = boyoq('qora', (.03, .03, .03), .4, .02)
    for i, (a, b) in enumerate(der): parda(-W + 1.5, a - 3.0, a + 2.2, .15, z1 + 2, pm, i, soni=6); parda(-W + 1.5, b - 2.2, b + 3.0, .15, z1 + 2, pm, i + 9, soni=6)
    bpy.ops.mesh.primitive_cylinder_add(radius=.16, depth=76, location=(-W + 1.5, -19, z1 + 2.1), rotation=(PI / 2, 0, 0)); bpy.context.object.data.materials.append(qora)
    for a, b in (((-W, Y1 - .22, 0), (W, Y1, 1.4)), ((W - .22, Y0, 0), (W, Y1, 1.4)), ((-W, Y0, 0), (-W + .22, Y1, 1.4)), ((-W, Y1 - .5, H - .9), (W, Y1, H)), ((W - .5, Y0, H - .9), (W, Y1, H)), ((-W, Y0, H - .9), (-W + .5, Y1, H))): quti(a, b, ok, .1)
    model_('SheenWoodLeatherSofa.glb', (-8, 17.5, 0), 0); model_('SheenChair.glb', (17, 10, 0), -38); model_('DiffuseTransmissionPlant.glb', (27.5, 18.5, 0), 20, k=13)
    stol = yogoch('stol', ((.10, .05, .025), (.17, .085, .04), (.24, .125, .06)), False, .28); quti((-16, 5.4 + sy, 3.6), (0, 11.2 + sy, 4.0), stol, .08); [quti((x - .22, y - .22, 0), (x + .22, y + .22, 3.6), qora, .03) for x in (-15.4, -.6) for y in (6 + sy, 10.6 + sy)]
    rng = np.random.default_rng(3); z = 4.
    for i, c in enumerate(((.10, .16, .22), (.55, .50, .42), (.35, .09, .06))): q = quti((-12.5, 7 + sy, z), (-9.6, 9.1 + sy, z + .32), boyoq(f'kitob{i}', c, .6), .04); u_ = rng.uniform(-.2, .2); q.rotation_euler[2] = u_; mk_ = V((-11.05, 8.05 + sy, 0)); q.location += mk_ - q.rotation_euler.to_matrix() @ mk_; z += .33
    model_('DiffuseTransmissionTeacup.glb', (-5.5, 8.2 + sy, 4.0), 30); gilam(-6, 6.5, 32, 21)
    quti((8.5, 16.5, 0), (13, 21, 4.9), stol, .1); model_('LightsPunctualLamp.glb', (10.7, 18.8, 4.9), 0, k=4.2)
    pal = [((.75, .70, .62), (.52, .42, .33), (.16, .22, .26), (.60, .33, .17), (.82, .78, .70)), ((.80, .77, .70), (.35, .42, .42), (.12, .18, .22), (.68, .58, .42), (.84, .80, .74)), ((.78, .74, .68), (.62, .36, .22), (.30, .20, .16), (.20, .28, .30), (.80, .75, .66))]
    for i, x in enumerate((-18, -8, 2)): quti((x - 4.1, Y1 - .42, 12.4), (x + 4.1, Y1, 22.6), qora, .05); quti((x - 3.85, Y1 - .46, 12.65), (x + 3.85, Y1 - .36, 22.35), ok, 0); quti((x - 2.9, Y1 - .48, 13.6), (x + 2.9, Y1 - .4, 21.4), rasm_mt(f'rasm{i}', i, pal[i]), 0)
    # o'ng devorda kitob javoni
    for zz in (0, 5, 10, 15, 20): quti((W - 4, -14, zz + 1.4), (W - .3, 8, zz + 1.75), stol, .04)
    for yy in (-14, 8): quti((W - 4, yy - .2, 0), (W - .3, yy + .2, 21.75), stol, .04)
    ks = [boyoq(f'k{i}', c, .7) for i, c in enumerate(((.10, .14, .20), (.45, .40, .33), (.30, .08, .06), (.08, .16, .13), (.55, .42, .22), (.62, .60, .56), (.16, .10, .08)))]
    for zz in (1.75, 6.75, 11.75, 16.75):
        yy = -13.2
        while yy < 7:
            if rng.random() < .16: yy += rng.uniform(1.2, 3.5); continue
            w = rng.uniform(.18, .5); h = rng.uniform(2.1, 3.2); d = rng.uniform(1.6, 2.4); quti((W - .8 - d, yy, zz), (W - .8, yy + w, zz + h), ks[rng.integers(7)], .03); yy += w + .03
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(J_ + kun); b = t.nodes.new('ShaderNodeBackground'); b.inputs[1].default_value = osmon * 2.2; o = t.nodes.new('ShaderNodeOutputWorld'); mp = t.nodes.new('ShaderNodeMapping'); c = t.nodes.new('ShaderNodeTexCoord'); mp.inputs['Rotation'].default_value[2] = math.radians(200); t.links.new(c.outputs['Generated'], mp.inputs[0]); t.links.new(mp.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], b.inputs[0]); t.links.new(b.outputs[0], o.inputs[0])
    l = bpy.data.lights.new('quyosh', 'SUN'); l.energy = quyosh; l.angle = math.radians(1.2); l.color = (1, .87, .70); s = bpy.data.objects.new('quyosh', l); s.rotation_euler = V((.92, .30, -.52)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(s)
    for a, b_ in der: q = bpy.data.lights.new('deraza', 'AREA'); q.shape = 'RECTANGLE'; q.size = b_ - a; q.size_y = z1 - z0; q.energy = 9000 * osmon; q.color = (.86, .92, 1.); u = bpy.data.objects.new('deraza', q); u.location = (-W - 2.2, (a + b_) / 2, (z0 + z1) / 2); u.rotation_euler = V((1, 0, -.12)).to_track_quat('-Z', 'Z').to_euler(); u.visible_camera = False; sc.collection.objects.link(u)

def tezlat(k=.8):
    """hamma harakat kalitlarini vaqt bo'yicha siqadi: .8 = 25% tezroq"""
    for a in bpy.data.actions:
        for l in a.layers:
            for st in l.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        n = len(fc.keyframe_points); X = np.empty(n * 2)
                        for q in ('co', 'handle_left', 'handle_right'): fc.keyframe_points.foreach_get(q, X); X[::2] = 1 + (X[::2] - 1) * k; fc.keyframe_points.foreach_set(q, X)
                        fc.update()
