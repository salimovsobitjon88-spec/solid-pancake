import bpy, bmesh, math, random
from mathutils import Vector as V
D = bpy.data; X = lambda: bpy.context
def _yangi(n, d, mat=None):
    o = D.objects.new(n, d); X().scene.collection.objects.link(o)
    if mat: d.materials.append(mat)
    return o
def _panjara(n, w, h, a, b, mat=None):                        # zich to'r (mato, yer uchun)
    m = D.meshes.new(n); bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=a, y_segments=b, size=1)
    for v in bm.verts: v.co.x *= w / 2; v.co.y *= h / 2
    bm.to_mesh(m); bm.free(); [setattr(p, 'use_smooth', True) for p in m.polygons]; return _yangi(n, m, mat)
def egri(o):                                                  # F-curve'lar (Blender 5: slotli action)
    a = o.animation_data.action; return a.layers[0].strips[0].channelbags[0].fcurves
def kalit(o, yol, qadam, egr='BEZIER', yum='AUTO', ix=-1):    # qadam: {kadr: qiymat}; egr: LINEAR BEZIER BACK BOUNCE ELASTIC EXPO
    for f, q in qadam.items():
        if ix < 0: setattr(o, yol, q)
        else: getattr(o, yol)[ix] = q
        o.keyframe_insert(yol, index=ix, frame=f)
    for c in egri(o):
        if c.data_path == yol and (ix < 0 or c.array_index == ix):
            for k in c.keyframe_points: k.interpolation = egr; k.easing = yum
def ergash(o, nishon, dan, ga, oq='ZX', tur='LOCATION', tur2='LOCATION', davom=False):
    """Transformation constraint: nishon oq[0] bo'yicha dan=(min,max) yursa, o oq[1] bo'yicha ga=(min,max) yuradi."""
    c = o.constraints.new('TRANSFORM'); c.target = nishon; c.use_motion_extrapolate = davom
    c.target_space = c.owner_space = 'LOCAL'; c.map_from, c.map_to = tur, tur2
    s = {'LOCATION': '', 'ROTATION': '_rot', 'SCALE': '_scale'}; a, b = oq.lower()
    setattr(c, f'from_min_{a}{s[tur]}', dan[0]); setattr(c, f'from_max_{a}{s[tur]}', dan[1])
    setattr(c, f'map_to_{b}_from', a.upper()); setattr(c, f'to_min_{b}{s[tur2]}', ga[0]); setattr(c, f'to_max_{b}{s[tur2]}', ga[1]); return c
def oshkor(o, boshqar, r=1., chet=.12, rang=(1, .3, .03), kuch=4):
    """Boshqaruvchi (Empty) doirasi ichida obyekt ko'rinmaydi, chegarasi yonib turadi. Doira kattarsa yo'qoladi, kichraysa paydo bo'ladi."""
    for s in o.material_slots:
        nt = s.material.node_tree; N = nt.nodes; L = nt.links; out = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); eski = out.inputs[0].links[0].from_socket
        t = N.new('ShaderNodeTexCoord'); t.object = boshqar; u = N.new('ShaderNodeVectorMath'); u.operation = 'LENGTH'; L.new(t.outputs['Object'], u.inputs[0])
        z = N.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = 3; q = N.new('ShaderNodeMath'); q.operation = 'MULTIPLY_ADD'; q.inputs[1].default_value = .5
        L.new(t.outputs['Object'], z.inputs['Vector']); L.new(z.outputs[0], q.inputs[0]); L.new(u.outputs['Value'], q.inputs[2])
        def chek(x):
            g = N.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = x; L.new(q.outputs[0], g.inputs[0]); return g.outputs[0]
        e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*rang, 1); e.inputs[1].default_value = kuch
        a = N.new('ShaderNodeMixShader'); L.new(chek(r + .25 + chet), a.inputs[0]); L.new(e.outputs[0], a.inputs[1]); L.new(eski, a.inputs[2])
        b = N.new('ShaderNodeMixShader'); L.new(chek(r + .25), b.inputs[0]); L.new(N.new('ShaderNodeBsdfTransparent').outputs[0], b.inputs[1]); L.new(a.outputs[0], b.inputs[2]); L.new(b.outputs[0], out.inputs[0])
def bayroq(w=1.8, h=1.1, kuch=.13, tez=.32, mat=None, n=60):
    """Hilpiragan bayroq/parda: chap cheti ustunda, to'lqin uchiga qarab kuchayadi. Istalgan kadr alohida chiziladi (kesh kerak emas)."""
    o = _panjara('bayroq', w, h, n, int(n * h / w), mat); o.rotation_euler.x = math.pi / 2; K = [o.shape_key_add(name=k, from_mix=False) for k in ('asos', 'c1', 's1', 'c2', 's2')]
    for i, v in enumerate(o.data.vertices):
        u = max(0., v.co.x / w + .5); y = v.co.y / h; g = kuch * w * u ** .8
        for j, (tol, qiy, k) in enumerate(((1.45, .9, 1), (2.9, -1.3, .38))):                     # sin(q - t) = sin q * cos t - cos q * sin t
            q = math.tau * tol * u + qiy * y; d = V((-.35 * g * u, -.10 * h * u * u * (1 - j), 0))
            K[1 + 2 * j].data[i].co = v.co + V((0, 0, g * k * math.sin(q))) ; K[2 + 2 * j].data[i].co = v.co + V((0, 0, -g * k * math.cos(q)))
        K[0].data[i].co = v.co + d + V((-.12 * w * u * u * kuch * 4, -.12 * h * u ** 1.6, 0))
    f = K[0].data
    for k in K[1:]:
        k.slider_min = -1; e, t = ('cos', 'sin')[k.name[0] == 's'], tez * (1 if k.name[1] == '1' else 1.73); k.driver_add('value').driver.expression = f'{e}(frame*{t:.4f})'
        for i, v in enumerate(o.data.vertices): k.data[i].co += f[i].co - v.co
    o.modifiers.new('s', 'SUBSURF').render_levels = 1; return o
def olov(joy, eni=.9, boy=2., tutun=True, nur=250, tez=.055):
    """Hajmli alanga (shovqin yuqoriga oqadi, asosi keng, uchi ingichka), tepasida tutun, miltillaydigan chiroq."""
    H = boy * (1.9 if tutun else 1.1); bpy.ops.mesh.primitive_cube_add(size=1, location=V(joy) + V((0, 0, H / 2))); d = X().object; d.name = 'olov'; d.scale = (eni * 2.2, eni * 2.2, H)
    m = D.materials.new('olov'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes; L = nt.links
    def f(op, *q):
        n = N.new('ShaderNodeMath'); n.operation = op
        for i, x in enumerate(q):
            if isinstance(x, (int, float)): n.inputs[i].default_value = x
            else: L.new(x, n.inputs[i])
        return n.outputs[0]
    g = N.new('ShaderNodeNewGeometry'); a = N.new('ShaderNodeVectorMath'); a.operation = 'SUBTRACT'; L.new(g.outputs['Position'], a.inputs[0]); a.inputs[1].default_value = joy
    p = N.new('ShaderNodeSeparateXYZ'); L.new(a.outputs[0], p.inputs[0]); x, y, z = p.outputs; h = f('DIVIDE', z, boy)
    def shov(mas, choz, t):
        k = N.new('ShaderNodeCombineXYZ'); v = N.new('ShaderNodeValue'); v.outputs[0].driver_add('default_value').driver.expression = f'frame*{t}'
        L.new(x, k.inputs[0]); L.new(y, k.inputs[1]); L.new(f('SUBTRACT', f('MULTIPLY', z, choz), v.outputs[0]), k.inputs[2])
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = mas / eni; n.inputs['Detail'].default_value = 4; L.new(k.outputs[0], n.inputs['Vector']); return f('SUBTRACT', n.outputs[0], .5)
    n1, n2 = shov(1.9, .5, tez), shov(4.5, .55, tez * 1.5); s = f('ADD', n1, f('MULTIPLY', n2, .5)); r = f('SQRT', f('ADD', f('MULTIPLY', x, x), f('MULTIPLY', y, y)))
    q = f('ADD', f('DIVIDE', r, eni * .62), f('MULTIPLY', s, f('ADD', f('MULTIPLY', h, 2.6), .5)))                  # shovqin bilan buzilgan radius
    t = f('MAXIMUM', f('SUBTRACT', f('SUBTRACT', 1, f('MAXIMUM', h, 0)), q), 0); t = f('MINIMUM', f('MULTIPLY', t, 2.2), 1); t = f('MULTIPLY', t, f('GREATER_THAN', z, .01))
    c = N.new('ShaderNodeValToRGB'); E = c.color_ramp.elements; E[0].color = (.6, .03, 0, 1); E[1].color = (1, .55, .12, 1); E.new(.45).color = (1, .17, .01, 1); L.new(t, c.inputs[0])
    v = N.new('ShaderNodeVolumePrincipled'); v.inputs['Color'].default_value = (.16, .15, .14, 1); L.new(c.outputs[0], v.inputs['Emission Color']); L.new(f('MULTIPLY', f('POWER', t, 1.4), 14 / eni), v.inputs['Emission Strength'])
    if tutun:
        w = f('SUBTRACT', f('ADD', .40, f('MULTIPLY', h, .2)), f('ADD', f('DIVIDE', r, eni), f('MULTIPLY', s, 1.25))); w = f('MULTIPLY', f('MINIMUM', f('MAXIMUM', f('MULTIPLY', w, 3), 0), 1), f('MULTIPLY', f('MINIMUM', f('MAXIMUM', f('SUBTRACT', h, .45), 0), .4), f('MAXIMUM', f('SUBTRACT', 1.9, h), 0)))
        L.new(f('MULTIPLY', w, 5 / eni), v.inputs['Density'])
    else: v.inputs['Density'].default_value = 0
    L.new(v.outputs[0], N.new('ShaderNodeOutputMaterial').inputs['Volume']); d.data.materials.append(m)
    l = D.lights.new('olov', 'POINT'); l.color = (1, .42, .12); l.shadow_soft_size = eni * .4; o = _yangi('olov_nur', l); o.location = V(joy) + V((0, 0, boy * .35))
    l.driver_add('energy').driver.expression = f'{nur}*(1+.18*sin(frame*.9)+.12*sin(frame*2.3+1)+.08*sin(frame*4.1))'; return d
def iz(yer, narsa, r=.3, chuqur=.12, kadrlar=(1, 60), chet=.35):
    """Harakatlanayotgan narsa (shar, g'ildirak, panja) yerda iz qoldiradi: qor, qum, loy. yer: zich tekis to'r. Istalgan kadr alohida chiziladi."""
    sc = X().scene; Y = yer.matrix_world.inverted(); yo = []
    for f in range(kadrlar[0], kadrlar[1] + 1):
        for q in (0, .25, .5, .75): sc.frame_set(f, subframe=q); yo.append((f + q, Y @ narsa.matrix_world.translation))
    vaqt, chuq = [], []; R = r * 1.45
    for v in yer.data.vertices:
        t0, c0 = 1e6, 0.
        for t, p in yo:
            d = math.hypot(v.co.x - p.x, v.co.y - p.y)
            if d > R or p.z - r > .01: continue
            c = -min(chuqur, max(0, math.sqrt(max(r * r - d * d, 0)) - p.z)) if d < r else chuqur * chet * math.sin(math.pi * (d - r) / (R - r)) ** 2
            if t0 > 1e5: t0 = t
            if c < 0 and c < c0 or c0 >= 0 and c > c0: c0 = c                                   # chuqurlik chetdagi uyumdan ustun
        vaqt.append(t0); chuq.append(c0)
    for n, q in (('vaqt', vaqt), ('chuq', chuq)): yer.data.attributes.new(n, 'FLOAT', 'POINT').data.foreach_set('value', q)
    g = D.node_groups.new('iz', 'GeometryNodeTree'); [g.interface.new_socket('Geometry', in_out=k, socket_type='NodeSocketGeometry') for k in ('INPUT', 'OUTPUT')]; N = g.nodes; L = g.links
    I, O, P, T = [N.new(k) for k in ('NodeGroupInput', 'NodeGroupOutput', 'GeometryNodeSetPosition', 'GeometryNodeInputSceneTime')]
    def at(n): k = N.new('GeometryNodeInputNamedAttribute'); k.data_type = 'FLOAT'; k.inputs['Name'].default_value = n; return k.outputs['Attribute']
    m = N.new('ShaderNodeMapRange'); m.inputs['From Min'].default_value = 0; m.inputs['From Max'].default_value = 2; k = N.new('ShaderNodeMath'); L.new(T.outputs['Frame'], k.inputs[0]); L.new(at('vaqt'), k.inputs[1]); k.operation = 'SUBTRACT'
    u = N.new('ShaderNodeMath'); u.operation = 'MULTIPLY'; L.new(k.outputs[0], m.inputs['Value']); L.new(m.outputs[0], u.inputs[0]); L.new(at('chuq'), u.inputs[1])
    c = N.new('ShaderNodeCombineXYZ'); L.new(u.outputs[0], c.inputs[2]); L.new(c.outputs[0], P.inputs['Offset']); L.new(I.outputs[0], P.inputs[0]); L.new(P.outputs[0], O.inputs[0]); yer.modifiers.new('iz', 'NODES').node_group = g
def kiyim(tana, tanla, nom, mat, ochiq=.02, qalin=.012, silliq=2):
    """Tanadan kiyim: tanla(v, n) rost bo'lgan yuzlar nusxasi, tashqariga surilib qalinlashadi. Suyak og'irliklari saqlanadi."""
    o = tana.copy(); o.data = tana.data.copy(); o.name = nom; X().scene.collection.objects.link(o); bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if not tanla(f.calc_center_median(), f.normal)], context='FACES')
    chet = [v for v in bm.verts if v.is_boundary]
    for _ in range(4): bmesh.ops.smooth_vert(bm, verts=chet, factor=.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    for v in bm.verts: v.co += v.normal * ochiq
    bm.to_mesh(o.data); bm.free(); o.data.materials.clear(); o.data.materials.append(mat)
    for m in [m for m in o.modifiers if m.type in ('SUBSURF', 'SOLIDIFY')]: o.modifiers.remove(m)
    q = o.modifiers.new('qalin', 'SOLIDIFY'); q.thickness = qalin; q.offset = 1; o.modifiers.new('s', 'SUBSURF').render_levels = silliq; return o
def tutam(yol, rad=.09, mat=None, tish=5, seed=1, nom='soch'):
    """Uslubiy soch tutami: yo'l egri chizig'i + notekis kesim (bevel object), uchi ingichka."""
    R = random.Random(seed); p = D.curves.new('kesim', 'CURVE'); s = p.splines.new('POLY'); k = tish * 4; s.points.add(k - 1); s.use_cyclic_u = True
    for i, q in enumerate(s.points): a = math.tau * i / k; r = (1 if i % 4 else .72) * R.uniform(.92, 1.08); q.co = (math.cos(a) * r, math.sin(a) * r * .5, 0, 1)
    po = _yangi('kesim', p); po.hide_render = True; c = D.curves.new(nom, 'CURVE'); c.dimensions = '3D'; c.bevel_mode = 'OBJECT'; c.bevel_object = po; c.use_fill_caps = True; c.resolution_u = 10
    s = c.splines.new('NURBS'); s.points.add(len(yol) - 1); s.order_u = 4; s.use_endpoint_u = True; n = len(yol) - 1
    for i, (q, w) in enumerate(zip(s.points, yol)): q.co = (*w, 1); q.radius = rad * max(.04, math.sin(math.pi * (.22 + .78 * i / n)) ** .8); q.tilt = .25 * i / n
    return _yangi(nom, c, mat)
def yozuv(t, joy, olcham=.5, rang=(1, .35, .05), nur=1.2, qalin=.02):
    c = D.curves.new('yozuv', 'FONT'); c.body = t; c.size = olcham; c.extrude = qalin; c.bevel_depth = qalin * .2; c.align_x = 'CENTER'; m = D.materials.new('yozuv'); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF'].inputs; b['Base Color'].default_value = b['Emission Color'].default_value = (*rang, 1); b['Emission Strength'].default_value = nur
    o = _yangi('yozuv', c, m); o.location = joy; o.rotation_euler.x = math.pi / 2; return o
def vfx(video, joy, olcham=2, kuch=6, bosh=1, kadr=60, kamera=None):
    """Qora fonli video (portlash, chaqmoq, tutun) tekislikda yonadi, qora joyi ko'rinmaydi."""
    m = D.materials.new('vfx'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); N = nt.nodes; L = nt.links; i = N.new('ShaderNodeTexImage'); i.image = D.images.load(video); i.image.source = 'MOVIE'
    u = i.image_user; u.frame_duration = kadr; u.frame_start = bosh; u.use_auto_refresh = True; r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .03; r.color_ramp.elements[1].position = .5
    e = N.new('ShaderNodeEmission'); e.inputs[1].default_value = kuch; x = N.new('ShaderNodeMixShader'); L.new(i.outputs[0], r.inputs[0]); L.new(i.outputs[0], e.inputs[0]); L.new(r.outputs[0], x.inputs[0])
    L.new(N.new('ShaderNodeBsdfTransparent').outputs[0], x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], N.new('ShaderNodeOutputMaterial').inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=olcham, location=joy); o = X().object; o.data.materials.append(m); o.visible_shadow = False
    if kamera: c = o.constraints.new('TRACK_TO'); c.target = kamera; c.track_axis = 'TRACK_Z'; c.up_axis = 'UP_Y'
    return o
def shamolda(o, kuch=.03, tez=.09, faza=0.):                  # daraxt, o't: asosi joyida, uchi tebranadi (obyekt nol nuqtasi pastda bo'lsin)
    for i, (k, f) in enumerate(((1, 0), (.6, 1.7))):
        d = o.driver_add('rotation_euler', i).driver; d.expression = f'{o.rotation_euler[i]:.4f}+{kuch*k:.4f}*(sin(frame*{tez}+{faza+f:.2f})+.45*sin(frame*{tez*2.7:.3f}+{faza*2:.2f}))'
def kesim(qator):
    """Kamera almashishi: [(kadr, kamera), ...]. Marker orqali avtomatik kesiladi."""
    s = X().scene
    for f, c in qator: s.timeline_markers.new(f'k{f}', frame=f).camera = c
    s.camera = qator[0][1]
def nusxa(o, joylar, seed=1):
    """Bir model, ko'p nusxa (xotira bir marta): daraxt, o't, tosh. joylar: [(x, y, z), ...]. Har biri biroz burilgan va kattaligi har xil."""
    R = random.Random(seed); q = []
    for p in joylar: k = o.copy(); X().scene.collection.objects.link(k); k.location = p; k.rotation_euler.z = R.uniform(0, math.tau); k.scale = o.scale * R.uniform(.8, 1.2); q.append(k)
    return q
