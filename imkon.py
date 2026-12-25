"""Blender 5.3 imkoniyatlari: ilovadagi S.bl ro'yxatini haqiqiy Blender amallariga aylantiradi.
Har element: {"ish":"mato","id":3,"x":{...}}"""
import bpy, math, os, random
from mathutils import Vector, Matrix
SIM = False  # fizika bo'lsa kadrlar ketma-ket hisoblanadi
def lin(h): return [(lambda x: x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)]
def rang(h, d='#ffffff'): return (*lin(h if isinstance(h, str) and len(h) == 7 else d), 1)

class Ish:
    def __init__(s, S, M): s.S = S; s.M = M; s.fps = M.get('fps', 24); s.A = {}; s.vl = bpy.context.view_layer
    # --- yordamchilar ---
    def ildiz(s, i): return next((o for o in s.S.objects if o.get('mid') == i), None)
    def meshlar(s, i):
        r = s.ildiz(i); return [o for o in ([r] + list(r.children_recursive)) if o.type == 'MESH' and not o.hide_render] if r else []
    def bir(s, i, ajrat=False):
        """obyekt bo'laklarini bitta meshga yig'adi; ajrat: ota-onadan uzib, joyini saqlaydi"""
        l = s.meshlar(i)
        if not l: raise ValueError(f'{i}: shakl topilmadi')
        o = l[0]
        if len(l) > 1:
            for q in l: q.data = q.data.copy()
            with bpy.context.temp_override(active_object=o, object=o, selected_objects=l, selected_editable_objects=l): bpy.ops.object.join()
        o.data = o.data.copy(); import bmesh
        b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5 * max(1, s.olcham(o))); b.to_mesh(o.data); b.free()
        if o.data.has_custom_normals:
            with bpy.context.temp_override(object=o, active_object=o): bpy.ops.mesh.customdata_custom_splitnormals_clear()
        if len(o.data.polygons) > 60: o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=.8)
        if ajrat:
            W = o.matrix_world.copy(); o.parent = None; o.animation_data_clear(); o.matrix_world = W; q = s.ildiz(i)
            if q and q != o: q['mid'] = 0
            o['mid'] = i
        return o
    def olcham(s, o): return max(o.dimensions)
    def tugun(s, nm, tur='GeometryNodeTree'):
        g = bpy.data.node_groups.new(nm, tur); return g
    def kes(s, o, n=1):
        if n: m = o.modifiers.new('mayda', 'SUBSURF'); m.levels = m.render_levels = int(n); m.subdivision_type = 'SIMPLE'
    # --- material ---
    def material(s, i, x):
        T = {'shisha': dict(tr=1, r=.0, ior=1.5, c='#ffffff'), 'rangli_shisha': dict(tr=1, r=0, ior=1.5, c='#5fb7d8'), 'olmos': dict(tr=1, r=0, ior=2.42, disp=1, abbe=15, c='#ffffff'), 'prizma': dict(tr=1, r=0, ior=1.6, disp=1, abbe=12, c='#ffffff'), 'suv': dict(tr=1, r=.02, ior=1.33, c='#e8f6fa'), 'muz': dict(tr=.9, r=.18, ior=1.31, c='#dff2fb', ss=.2), 'oltin': dict(m=1, r=.16, c='#ffc24a'), 'kumush': dict(m=1, r=.12, c='#eeeeee'), 'mis': dict(m=1, r=.2, c='#e08a5a'), 'temir': dict(m=1, r=.38, c='#8f9297'), 'oyna': dict(m=1, r=0, c='#ffffff'), 'baxmal': dict(r=.9, sh=1, c='#7a1230'), 'mum': dict(ss=1, r=.4, c='#f2dfb8'), 'chinni': dict(r=.08, coat=1, c='#f7f7f4'), 'lak': dict(r=.35, coat=1, c='#b0121b'), 'pufak': dict(tr=1, r=0, ior=1.0, film=420, thin=1, c='#ffffff'), 'rezina': dict(r=.85, c='#1d1d1f'), 'nur': dict(em=12, c='#ffd9a0')}
        q = {**T.get(x.get('tur'), {}), **{k: v for k, v in x.items() if k != 'tur'}}
        m = bpy.data.materials.new('bl_' + str(x.get('tur', 'm'))); m.use_nodes = True; I = m.node_tree.nodes['Principled BSDF'].inputs; c = rang(q.get('c'))
        def z(n, v):
            if v is not None and n in I: I[n].default_value = v
        z('Base Color', c); z('Transmission Weight', q.get('tr')); z('Roughness', q.get('r')); z('IOR', q.get('ior')); z('Metallic', q.get('m')); z('Transmission Dispersion Scale', q.get('disp')); z('Transmission Dispersion Abbe Number', q.get('abbe')); z('Subsurface Weight', q.get('ss')); z('Sheen Weight', q.get('sh')); z('Coat Weight', q.get('coat')); z('Thin Film Thickness', q.get('film')); z('Alpha', q.get('a'))
        if q.get('film'): z('Thin Film IOR', 1.45)
        if q.get('thin') and 'Thin Wall' in I: I['Thin Wall'].default_value = True
        if q.get('ss'): z('Subsurface Radius', (1, .6, .4)); z('Subsurface Scale', .08)
        if q.get('em'): z('Emission Color', c); z('Emission Strength', q['em'])
        for k, v in (q.get('xossa') or {}).items(): z(k, tuple(v) if isinstance(v, list) else v)
        for o in s.meshlar(i): o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(m)
    # --- modifikatorlar: Blender'dagi istalgan turi ---
    def modifikator(s, i, x):
        for o in s.meshlar(i):
            m = o.modifiers.new('bl', x['tur'].upper())
            for k, v in (x.get('xossa') or {}).items():
                p = m.bl_rna.properties.get(k)
                if not p: continue
                if p.type == 'POINTER':
                    if p.fixed_type.identifier == 'Object': v = (s.meshlar(v) or [None])[0]
                    else: continue
                setattr(m, k, tuple(v) if isinstance(v, list) else v)
            if x['tur'].upper() in ('DISPLACE',) and not m.texture:
                t = bpy.data.textures.new('t', 'CLOUDS'); t.noise_scale = x.get('mayda', .4); m.texture = t
    # --- fizika ---
    def _sim(s):
        global SIM; SIM = True
    def _kesh(s, pc): pc.frame_start = 0; pc.frame_end = s.S.frame_end + 1
    def mato(s, i, x):
        s._sim(); o = s.bir(i, True); n = len(o.data.vertices)
        if n < 1500: s.kes(o, min(5, max(1, math.ceil(math.log(1500 / max(4, n), 4)))))
        with bpy.context.temp_override(object=o, active_object=o):
            for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
        Z = [(o.matrix_world @ v.co).z for v in o.data.vertices]; hi, lo = max(Z), min(Z); q = x.get('mahkam', 'yoq'); vg = o.vertex_groups.new(name='mahkam'); P = [o.matrix_world @ v.co for v in o.data.vertices]; xs = [p.x for p in P]; ys = [p.y for p in P]; eps = max(1e-3, .02 * max(o.dimensions))
        def bor(p):
            cx = min(p.x - min(xs), max(xs) - p.x) < eps; cy = min(p.y - min(ys), max(ys) - p.y) < eps
            return {'tepa': p.z > hi - max(eps, (hi - lo) * .02), 'burchak': cx and (cy or p.z > hi - eps) , 'chap': p.x < min(xs) + eps, 'yoq': False}.get(q, False)
        k = [j for j, p in enumerate(P) if bor(p)]; vg.add(k, 1, 'REPLACE')
        c = o.modifiers.new('Mato', 'CLOTH'); C = c.settings; T = {'ipak': (.15, 5, .05), 'paxta': (.3, 15, .5), 'charm': (.4, 80, 150), 'jinsi': (1, 40, 10)}[x.get('tur', 'paxta')]; C.mass = T[0]; C.tension_stiffness = C.compression_stiffness = T[1]; C.bending_stiffness = T[2]; C.quality = 8
        if k: C.vertex_group_mass = 'mahkam'
        c.collision_settings.use_self_collision = True; c.collision_settings.distance_min = .008; c.collision_settings.self_distance_min = .006; s._kesh(c.point_cache)
        if x.get('bosim'): C.use_pressure = True; C.uniform_pressure_force = float(x['bosim'])
        t = o.modifiers.new('sil', 'SUBSURF'); t.levels = t.render_levels = 1; o.modifiers.new('q', 'SOLIDIFY').thickness = .006; o.data.shade_smooth()
    def tosiq(s, i, x):
        for o in s.meshlar(i): o.modifiers.new('Tosiq', 'COLLISION'); o.collision.thickness_outer = .012; o.collision.cloth_friction = x.get('ishqalanish', 12)
    def _yer(s):
        g = bpy.data.objects.get('FizikaYer')
        if g: return g
        bpy.ops.mesh.primitive_plane_add(size=80); g = bpy.context.object; g.name = 'FizikaYer'; g.hide_render = True; g.modifiers.new('Tosiq', 'COLLISION'); return g
    def _rw(s):
        if not s.S.rigidbody_world: bpy.ops.rigidbody.world_add()
        s._kesh(s.S.rigidbody_world.point_cache); s.S.rigidbody_world.substeps_per_frame = 12; return s.S.rigidbody_world
    def _rb(s, o, tur, x):
        s._rw(); o.data = o.data.copy()
        for q in s.S.objects: q.select_set(False)
        o.select_set(True); s.vl.objects.active = o
        if tur == 'ACTIVE':
            with bpy.context.temp_override(object=o, active_object=o, selected_editable_objects=[o], selected_objects=[o]): bpy.ops.object.transform_apply(location=False, rotation=False, scale=True); bpy.ops.object.origin_set(type='ORIGIN_CENTER_OF_VOLUME')
        with bpy.context.temp_override(object=o, active_object=o): bpy.ops.rigidbody.object_add()
        r = o.rigid_body; r.type = tur; r.collision_shape = 'CONVEX_HULL' if tur == 'ACTIVE' else 'MESH'; r.mass = float(x.get('massa', 1)); r.friction = float(x.get('ishqalanish', .6)); r.restitution = float(x.get('sakrash', .25)); r.use_margin = True; r.collision_margin = .002; return r
    def qattiq(s, i, x):
        """tushadigan, urilib yumalaydigan jism"""
        s._sim(); g = s._yer()
        if not g.rigid_body: s._rb(g, 'PASSIVE', {})
        n = int(x.get('soni', 1)); o = s.bir(i, True); L = [o]; rnd = random.Random(3)
        for k in range(1, n):
            q = o.copy(); q.data = o.data; s.S.collection.objects.link(q); d = s.olcham(o) * 1.15; q.matrix_world = Matrix.Translation((rnd.uniform(-.35, .35) * d, rnd.uniform(-.35, .35) * d, d * k)) @ o.matrix_world @ Matrix.Rotation(rnd.uniform(0, 6), 4, 'Z'); L.append(q)
        for q in L: s._rb(q, 'ACTIVE', x)
    def devor(s, i, x):
        s._sim()
        for o in s.meshlar(i):
            r = s._rb(o, 'PASSIVE', x); r.kinematic = True
    def yumshoq(s, i, x):
        s._sim(); s._yer(); o = s.bir(i, True)
        if len(o.data.vertices) < 300: s.kes(o, 2)
        c = o.modifiers.new('Yumshoq', 'SOFT_BODY'); C = c.settings; C.use_goal = False; C.use_edges = True; C.pull = C.push = x.get('qattiqlik', .85); C.bend = .4; C.use_stiff_quads = True; C.mass = 1; C.friction = .02; C.use_self_collision = False; s._kesh(c.point_cache); o.modifiers.new('sil', 'SUBSURF').render_levels = 1; o.data.shade_smooth()
    def shamol(s, i, x):
        s._sim(); bpy.ops.object.effector_add(type='WIND', location=x.get('p', (0, 0, 1))); o = bpy.context.object; o.rotation_euler = Vector(gz(x.get('yon', (1, 0, 0)))).to_track_quat('Z', 'Y').to_euler(); o.field.strength = x.get('kuch', 300); o.field.noise = x.get('tartibsiz', 3); o.field.flow = .4
    # --- jun, sochish, zarra ---
    def jun(s, i, x):
        if not s.ildiz(i).get('haqiqiy'): s.bir(i)
        for o in s.meshlar(i)[:1] if x.get('faqat1') else s.meshlar(i):
            D = s.olcham(o) or 1; L_ = x.get('uzunlik', .06) * D; m = bpy.data.materials.new('junrang'); m.use_nodes = True; t = m.node_tree; p = t.nodes['Principled BSDF']; b0 = o.data.materials[0].node_tree.nodes.get('Principled BSDF') if o.data.materials and o.data.materials[0] and o.data.materials[0].node_tree else None; c = rang(x['c']) if x.get('c') else tuple(b0.inputs['Base Color'].default_value) if b0 else (.5, .35, .2, 1)
            h = t.nodes.new('ShaderNodeHairInfo'); r = t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*[a * .8 for a in c[:3]], 1); r.color_ramp.elements[1].color = (*[min(1, a * 2) for a in c[:3]], 1); t.links.new(h.outputs['Random'], r.inputs[0]); t.links.new(r.outputs[0], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .55; o.data = o.data.copy(); o.data.materials.append(m)
            o.modifiers.new('Jun', 'PARTICLE_SYSTEM'); q = o.particle_systems[-1].settings; q.type = 'HAIR'; q.count = int(x.get('soni', 6000)); q.use_advanced_hair = True; q.hair_step = 4; q.normal_factor = L_; q.object_align_factor = (0, 0, -L_ * .4 * x.get('egilish', .6)); q.brownian_factor = L_ * .15; q.hair_length = L_; q.child_type = 'INTERPOLATED'; q.rendered_child_count = 10; q.root_radius = .6; q.tip_radius = .05; q.radius_scale = .004 * D; q.roughness_2 = L_ * .12; q.clump_factor = x.get('tutam', .6); q.length_random = .5; q.roughness_endpoint = L_ * .3; q.child_length = 1; q.material = len(o.data.materials)
    def sochish(s, i, x):
        """bir obyektni boshqasining ustiga Geometry Nodes bilan sochadi"""
        src = s.bir(i, True)
        with bpy.context.temp_override(object=src, active_object=src, selected_editable_objects=[src], selected_objects=[src]): bpy.ops.object.transform_apply(location=False, rotation=True, scale=True)
        src.location = (0, 0, -100); T = s.meshlar(x['ustiga']) if x.get('ustiga') else []
        if not T:
            bpy.ops.mesh.primitive_plane_add(size=x.get('maydon', 14)); T = [bpy.context.object]; T[0].name = 'SochishYeri'; yer = True
        else: yer = False
        g = s.tugun('Sochish'); g.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); N = g.nodes; a = N.new('NodeGroupInput'); b = N.new('NodeGroupOutput'); d = N.new('GeometryNodeDistributePointsOnFaces'); n = N.new('GeometryNodeInstanceOnPoints'); oi = N.new('GeometryNodeObjectInfo'); oi.inputs[0].default_value = src; rr = N.new('FunctionNodeRandomValue'); rr.data_type = 'FLOAT'; rs = N.new('FunctionNodeRandomValue'); rs.data_type = 'FLOAT_VECTOR'; j = N.new('GeometryNodeJoinGeometry'); K = g.links
        d.inputs['Density'].default_value = x.get('zichlik', 1.5); fl = [k for k in rr.inputs if k.type == 'VALUE' and k.enabled]; o_, h_ = x.get('olcham', [.6, 1.3]); fl[0].default_value = o_; fl[1].default_value = h_; ve = [k for k in rs.inputs if k.type == 'VECTOR']; ve[0].default_value = (0, 0, 0); ve[1].default_value = (0, 0, 6.283)
        K.new(a.outputs[0], d.inputs[0]); K.new(d.outputs['Points'], n.inputs['Points']); K.new(oi.outputs['Geometry'], n.inputs['Instance']); K.new(next(k for k in rs.outputs if k.type == 'VECTOR'), n.inputs['Rotation']); K.new(next(k for k in rr.outputs if k.type == 'VALUE' and k.enabled), n.inputs['Scale']); K.new(n.outputs[0], j.inputs[0])
        if not yer: K.new(a.outputs[0], j.inputs[0])
        K.new(j.outputs[0], b.inputs[0])
        for o in T: o.modifiers.new('Sochish', 'NODES').node_group = g
    def zarra(s, i, x):
        """obyektdan otiladigan zarralar: uchqun, qor, changal"""
        s._sim(); o = s.bir(i); bpy.ops.mesh.primitive_ico_sphere_add(radius=.5, location=(0, 0, -100), subdivisions=2); z = bpy.context.object; m = bpy.data.materials.new('zarra'); m.use_nodes = True; I = m.node_tree.nodes['Principled BSDF'].inputs; I['Base Color'].default_value = rang(x.get('c', '#ffb347')); I['Emission Color'].default_value = rang(x.get('c', '#ffb347')); I['Emission Strength'].default_value = x.get('nur', 0); z.data.materials.append(m)
        o.modifiers.new('Zarra', 'PARTICLE_SYSTEM'); p = o.particle_systems[-1]; q = p.settings; q.count = int(x.get('soni', 800)); q.frame_start = round(x.get('t', 0) * s.fps); q.frame_end = max(q.frame_start + 1, round(x.get('t2', s.S.frame_end / s.fps) * s.fps)); q.lifetime = round(x.get('umr', 2) * s.fps); q.normal_factor = x.get('tezlik', 2); q.factor_random = x.get('tarqoq', 1); q.effector_weights.gravity = x.get('ogirlik', 1); q.render_type = 'OBJECT'; q.instance_object = z; q.particle_size = x.get('olcham', .03); q.size_random = .6; q.physics_type = 'NEWTON'; s._kesh(p.point_cache)
    # --- havo, osmon, suv ---
    def _hajm(s, o, dens, col=None, em=None, up=0, scale=1., yum=0):
        m = bpy.data.materials.new('hajm'); m.use_nodes = True; t = m.node_tree; N = t.nodes; N.clear(); K = t.links; ou = N.new('ShaderNodeOutputMaterial'); v = N.new('ShaderNodeVolumePrincipled'); K.new(v.outputs[0], ou.inputs['Volume']); v.inputs['Color'].default_value = col or (.8, .8, .8, 1); v.inputs['Anisotropy'].default_value = .35
        o.data.materials.clear(); o.data.materials.append(m); o.visible_shadow = True; return m, t, N, K, v
    def tuman(s, i, x):
        bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.object; o.name = 'Tuman'; H = x.get('balandlik', 9); o.scale = (70, 70, H); o.location = (0, 0, H / 2 - .05); m, t, N, K, v = s._hajm(o, 1, rang(x.get('c', '#dfe6ee'))); d = x.get('quyuq', .02)
        c = N.new('ShaderNodeTexCoord'); n = N.new('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.inputs['Scale'].default_value = .35; n.inputs['Detail'].default_value = 4; w = n.inputs['W']; w.default_value = 0; w.keyframe_insert('default_value', frame=0); w.default_value = s.S.frame_end / s.fps * .12; w.keyframe_insert('default_value', frame=s.S.frame_end + 1); r = N.new('ShaderNodeMapRange'); r.inputs[1].default_value = .35; r.inputs[2].default_value = .75; r.inputs[3].default_value = d * .35; r.inputs[4].default_value = d * 1.8; g = N.new('ShaderNodeNewGeometry'); K.new(g.outputs['Position'], n.inputs['Vector']); K.new(n.outputs[0], r.inputs[0]); K.new(r.outputs[0], v.inputs['Density']); s.S.cycles.volume_bounces = 1
    def tutun(s, i, x, olov=False):
        """tutun ustuni yoki alanga: harakatlanuvchi hajm"""
        o0 = s.ildiz(i); p = o0.matrix_world.translation.copy() if o0 else Vector(gz(x.get('p', (0, 0, 0)))); h = x.get('balandlik', 1.6 if olov else 4); e = x.get('eni', .7 if olov else 1.4); bpy.ops.mesh.primitive_cube_add(size=2); o = bpy.context.object; o.name = 'Olov' if olov else 'Tutun'; o.scale = (e, e, h / 2); o.location = p + Vector((0, 0, h / 2)); m, t, N, K, v = s._hajm(o, 1, (.05, .045, .04, 1) if olov else rang(x.get('c', '#8b8b8b')))
        f = lambda op, a, b=None, c=None: (lambda q: (setattr(q, 'operation', op), [K.new(z, q.inputs[k]) if hasattr(z, 'links') and not isinstance(z, (int, float)) else setattr(q.inputs[k], 'default_value', z) for k, z in enumerate((a, b, c)) if z is not None], q.outputs[0])[2])(N.new('ShaderNodeMath'))
        c = N.new('ShaderNodeTexCoord'); sp = N.new('ShaderNodeSeparateXYZ'); K.new(c.outputs['Object'], sp.inputs[0]); X, Y, Z = sp.outputs; z01 = f('MULTIPLY_ADD', Z, .5, .5); mp = N.new('ShaderNodeMapping'); K.new(c.outputs['Object'], mp.inputs[0]); mp.inputs['Scale'].default_value = (e, e, h / 2 * (.55 if olov else .8)); L = mp.inputs['Location']; tz = x.get('tezlik', 1.9 if olov else .9); L.default_value = (0, 0, 0); L.keyframe_insert('default_value', frame=0); L.default_value = (0, 0, -tz * s.S.frame_end / s.fps); L.keyframe_insert('default_value', frame=s.S.frame_end)
        ac = t.animation_data.action
        for lay in getattr(ac, 'layers', []):
            for stp in lay.strips:
                for cb in stp.channelbags:
                    for fc in cb.fcurves:
                        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
        n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3.2 if olov else 1.5; n.inputs['Detail'].default_value = 7; n.inputs['Roughness'].default_value = .58; n.inputs['Distortion'].default_value = .9 if olov else .5; K.new(mp.outputs[0], n.inputs['Vector']); nv = f('SUBTRACT', n.outputs[0], .5)
        rad = f('SQRT', f('ADD', f('MULTIPLY', X, X), f('MULTIPLY', Y, Y)))
        if olov: w = f('MULTIPLY', f('POWER', f('SUBTRACT', 1.0, z01), .8), .62)
        else: w = f('MULTIPLY_ADD', z01, .55, .16)
        body = f('SUBTRACT', w, f('ADD', rad, f('MULTIPLY', nv, f('MULTIPLY_ADD', z01, 1.5 if olov else 1.1, .45)))); cl = N.new('ShaderNodeClamp'); K.new(f('MULTIPLY', body, 5.0), cl.inputs[0]); B = cl.outputs[0]; pas = N.new('ShaderNodeClamp'); K.new(f('MULTIPLY', z01, 14.0), pas.inputs[0]); tep = N.new('ShaderNodeClamp'); K.new(f('MULTIPLY', f('SUBTRACT', 1.0, z01), 3.0), tep.inputs[0]); D = f('MULTIPLY', f('MULTIPLY', B, pas.outputs[0]), tep.outputs[0])
        if olov:
            K.new(f('MULTIPLY', D, .8), v.inputs['Density']); r = N.new('ShaderNodeValToRGB'); E = r.color_ramp.elements; E[0].position = 0; E[0].color = (.6, .03, 0, 1); E[1].position = 1; E[1].color = (1, .75, .28, 1); q = E.new(.45); q.color = (1, .22, .02, 1); K.new(D, r.inputs[0]); K.new(r.outputs[0], v.inputs['Emission Color']); K.new(f('MULTIPLY', f('POWER', D, 1.4), x.get('nur', 14.0)), v.inputs['Emission Strength'])
            l = bpy.data.lights.new('OlovNuri', 'POINT'); l.color = (1, .45, .14); l.energy = x.get('yorit', 260); l.shadow_soft_size = .25; lo = bpy.data.objects.new('OlovNuri', l); lo.location = p + Vector((0, 0, h * .4)); s.S.collection.objects.link(lo)
            for k in range(0, s.S.frame_end + 2, 3): l.energy = x.get('yorit', 260) * (.75 + .5 * random.Random(k).random()); l.keyframe_insert('energy', frame=k)
        else: K.new(f('MULTIPLY', D, f('MULTIPLY', f('SUBTRACT', 1.15, z01), float(x.get('quyuq', 5)))), v.inputs['Density'])
        s.S.cycles.volume_bounces = max(1, s.S.cycles.volume_bounces)
    def olov(s, i, x): s.tutun(i, x, True)
    def okean(s, i, x):
        bpy.ops.mesh.primitive_plane_add(size=2, location=(0, 0, x.get('sath', .0))); o = bpy.context.object; o.name = 'Okean'; m = o.modifiers.new('Okean', 'OCEAN'); m.geometry_mode = 'GENERATE'; m.repeat_x = m.repeat_y = 7; m.spatial_size = 28; m.resolution = m.viewport_resolution = int(x.get('sifat', 12)); m.wave_scale = x.get('tolqin', .6); m.choppiness = x.get('otkir', 1); m.wind_velocity = x.get('shamol', 9); m.time = 1; m.keyframe_insert('time', frame=0); m.time = 1 + s.S.frame_end / s.fps * x.get('tezlik', 1); m.keyframe_insert('time', frame=s.S.frame_end); o.location = (-84, -84, o.location.z)
        q = bpy.data.materials.new('okean'); q.use_nodes = True; I = q.node_tree.nodes['Principled BSDF'].inputs; I['Base Color'].default_value = rang(x.get('c', '#0f3a46')); I['Roughness'].default_value = .06; I['IOR'].default_value = 1.33; o.data.materials.append(q); o.data.shade_smooth()
        a, b, z = 95, 3000, o.location.z; V = [(-b, -b), (b, -b), (b, b), (-b, b), (-a, -a), (a, -a), (a, a), (-a, a)]; me = bpy.data.meshes.new('OkeanUfq'); me.from_pydata([(p, r_, z) for p, r_ in V], [], [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]); h = bpy.data.objects.new('OkeanUfq', me); s.S.collection.objects.link(h); q2 = q.copy(); t = q2.node_tree; b2 = t.nodes['Principled BSDF'].inputs; b2['Roughness'].default_value = .5; b2['Base Color'].default_value = tuple(min(1, k * 2.2 + .02) for k in rang(x.get('c', '#0f3a46'))[:3]) + (1,); b2['Transmission Weight'].default_value = 0; me.materials.append(q2)
        s.S.camera.data.clip_end = 6000
        for n in ('Yer', 'HaqiqiyYer', 'Maysazor'):
            for g in s.S.objects:
                if g.name.startswith(n) or any(z.name.startswith('Maysa') for z in g.modifiers): g.hide_render = True
    def osmon(s, i, x):
        W = s.S.world or bpy.data.worlds.new('w'); s.S.world = W; W.use_nodes = True; N = W.node_tree.nodes; bg = next(n for n in N if n.type == 'BACKGROUND'); k = N.new('ShaderNodeTexSky'); k.sky_type = 'MULTIPLE_SCATTERING'; k.sun_elevation = math.radians(x.get('quyosh', 12)); k.sun_rotation = math.radians(x.get('tomon', 150)); k.sun_size = math.radians(1.2); k.sun_intensity = x.get('quyosh_kuchi', .6)
        for a, b in (('air_density', x.get('havo', 1)), ('aerosol_density', x.get('chang', 1)), ('dust_density', x.get('chang', 1))):
            if hasattr(k, a): setattr(k, a, b)
        W.node_tree.links.new(k.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = x.get('kuch', .1)
        for o in s.S.objects:
            if o.type == 'LIGHT' and o.data.type == 'SUN' and o.name.startswith('Quyosh'): o.hide_render = True
    def suv(s, i, x):
        """quyiladigan suv: haqiqiy suyuqlik hisobi (suv.c). oqim: obyekt joyidan oqib tushadi; toldir: obyekt shakli suvga aylanadi"""
        import ctypes, subprocess, tempfile, numpy as np
        from mathutils.bvhtree import BVHTree
        s._sim(); so = os.path.join(tempfile.mkdtemp(), 'suv.so'); subprocess.check_call(['gcc', '-O3', '-march=native', '-ffast-math', '-fopenmp', '-shared', '-fPIC', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'suv.c'), '-o', so, '-lm']); L = ctypes.CDLL(so); F = ctypes.c_float; FP = ctypes.POINTER(F)
        S = s.S; o0 = s.ildiz(i); src = s.meshlar(i); bpy.context.view_layer.update(); q0 = o0.matrix_world.translation.copy(); W = float(x.get('maydon', 2.4)); n = int(x.get('sifat', 80)); h = W / n; top = max((o.matrix_world @ Vector(c)).z for o in src for c in o.bound_box) if src else q0.z; nz = int(min(n * 2, max(12, (max(top, q0.z) + 4 * h) / h + 6))); org = Vector((q0.x - W / 2, q0.y - W / 2, -3 * h)); dim = (ctypes.c_int * 3)(n, n, nz)
        T = [o for o in S.objects if o.type == 'MESH' and not o.hide_render and o not in src and o.name not in ('Yer', 'HaqiqiyYer', 'SochishYeri', 'OkeanUfq', 'Okean', 'Tuman', 'Tutun', 'Olov') and max(o.dimensions) < 20]
        def tosiq_maydoni():
            D = np.full((n, n, nz), 9., np.float32); dg = bpy.context.evaluated_depsgraph_get(); lo, hi = org, org + Vector((W, W, nz * h))
            for o in T:
                e = o.evaluated_get(dg); me = e.to_mesh(); M_ = o.matrix_world; V = [M_ @ v.co for v in me.vertices]; PL = [tuple(p.vertices) for p in me.polygons]; e.to_mesh_clear()
                if not PL: continue
                a = [min(v[k] for v in V) for k in range(3)]; b = [max(v[k] for v in V) for k in range(3)]
                if any(b[k] < lo[k] or a[k] > hi[k] for k in range(3)): continue
                bv = BVHTree.FromPolygons(V, PL); I0 = [max(0, int((a[k] - lo[k]) / h) - 3) for k in range(3)]; I1 = [min((n, n, nz)[k], int((b[k] - lo[k]) / h) + 4) for k in range(3)]
                for u in range(I0[0], I1[0]):
                    for v in range(I0[1], I1[1]):
                        for w in range(I0[2], I1[2]):
                            d = bv.find_nearest((lo[0] + u * h, lo[1] + v * h, lo[2] + w * h), 4 * h)[3]
                            if d is not None and d - .7 * h < D[u, v, w]: D[u, v, w] = d - .7 * h
            return D
        r = np.random.default_rng(2); K = L.suv_olcham(); st = {'P': np.zeros((0, K), np.float32), 'f': -1, 'D': None, 'k': None}; rad = float(x.get('eni', .16)) / 2; v0 = float(x.get('tezlik', 1.2)); yon = Vector(gz(x.get('yon', (0, -1, 0)))).normalized(); t1, t2 = x.get('t', 0) * s.fps, x.get('t2', S.frame_end / s.fps) * s.fps; sp = h / 2
        def zarralar(X, v):
            A = np.zeros((len(X), K), np.float32); A[:, :3] = X; A[:, 3:6] = v; A[:, 15] = 1; return A
        if x.get('tur') == 'toldir':
            dg = bpy.context.evaluated_depsgraph_get(); X = []
            for o in src:
                iv = o.matrix_world.inverted(); B = [o.matrix_world @ Vector(c) for c in o.bound_box]; a = [min(c[k] for c in B) for k in range(3)]; b = [max(c[k] for c in B) for k in range(3)]; G = np.stack(np.meshgrid(*[np.arange(a[k] + sp / 2, b[k], sp) for k in range(3)], indexing='ij'), -1).reshape(-1, 3)
                for g in G:
                    ok, c, nn, _ = o.closest_point_on_mesh(iv @ Vector(g))
                    if ok and (iv @ Vector(g) - c).dot(nn) < 0: X.append(g)
            X = np.array(X) + r.uniform(-.2, .2, (len(X), 3)) * sp; st['P'] = zarralar(X - np.array(org), 0)
        for o in src: o.hide_render = True
        me = bpy.data.meshes.new('Suv'); ob = bpy.data.objects.new('Suv', me); S.collection.objects.link(ob); ob.location = org; ng = s.tugun('Suv'); ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); N = ng.nodes; k = ng.links; a = N.new('NodeGroupInput'); b = N.new('NodeGroupOutput'); mp = N.new('GeometryNodeMeshToPoints'); pv = N.new('GeometryNodePointsToVolume'); vm = N.new('GeometryNodeVolumeToMesh'); ss = N.new('GeometryNodeSetShadeSmooth'); sm = N.new('GeometryNodeSetMaterial'); m = bpy.data.materials.new('suv'); m.use_nodes = True; I = m.node_tree.nodes['Principled BSDF'].inputs
        I['Base Color'].default_value = rang(x.get('c', '#e6f5fa')); I['Transmission Weight'].default_value = 0 if x.get('xira') else 1; I['Roughness'].default_value = .15 if x.get('xira') else .0; I['IOR'].default_value = 1.33; sm.inputs['Material'].default_value = m
        def qy(nd, nm, v):
            for z in nd.inputs:
                if z.name == nm and z.enabled:
                    try: z.default_value = v
                    except Exception: pass
        qy(pv, 'Resolution Mode', 'Size'); qy(pv, 'Voxel Size', h * .45); qy(pv, 'Radius', h * 1.05)
        if hasattr(pv, 'resolution_mode'): pv.resolution_mode = 'VOXEL_SIZE'
        for z in pv.inputs:
            if z.name == 'Voxel Size': z.default_value = h * .45
        qy(vm, 'Threshold', .1); k.new(a.outputs[0], mp.inputs[0]); k.new(mp.outputs[0], pv.inputs[0]); k.new(pv.outputs[0], vm.inputs[0]); k.new(vm.outputs[0], ss.inputs[0]); k.new(ss.outputs[0], sm.inputs[0]); k.new(sm.outputs[0], b.inputs[0]); ob.modifiers.new('Suv', 'NODES').node_group = ng; z = ob.modifiers.new('tekis', 'SMOOTH'); z.factor = .5; z.iterations = 14
        c0 = 14.; dt0 = .28 * h / c0; Q = max(1, math.ceil(1 / s.fps / dt0)); dt = 1 / s.fps / Q
        def kadr(sc, dg=None):
            f = sc.frame_current
            if f <= st['f']: return
            st['f'] = f
            kk = [tuple(v for q in o.matrix_world for v in q) for o in T]
            if kk != st['k']: st['k'] = kk; st['D'] = tosiq_maydoni()
            if x.get('tur') != 'toldir' and t1 <= f < t2:
                l = v0 / s.fps; c = int(l * math.pi * rad * rad / sp ** 3); e = yon.orthogonal().normalized(); e2 = yon.cross(e); R = rad * np.sqrt(r.random(c)); th = r.random(c) * 6.2832; al = r.random(c) * l; X = np.array(q0 - org) + R[:, None] * (np.cos(th)[:, None] * np.array(e) + np.sin(th)[:, None] * np.array(e2)) + al[:, None] * np.array(yon); st['P'] = np.concatenate([st['P'], zarralar(X, np.array(yon) * v0)])
            P = np.ascontiguousarray(st['P']); D = np.ascontiguousarray(st['D'])
            if len(P): L.suv_qadam(P.ctypes.data_as(FP), len(P), F(h), dim, D.ctypes.data_as(FP), F(dt), Q, F(9.81), F(1000 * c0 * c0 / 7), F(float(x.get('yopishqoq', .5))))
            e_ = 3.2 * h; ich = (P[:, 0] > e_) & (P[:, 1] > e_) & (P[:, 0] < W - e_ - h) & (P[:, 1] < W - e_ - h); st['P'] = P = P[ich]; me.clear_geometry()
            if len(P): me.vertices.add(len(P)); me.vertices.foreach_set('co', P[:, :3].ravel())
            me.update()
        kadr.__name__ = 'suv'; bpy.app.handlers.frame_change_post.append(kadr); kadr(S)
    # --- kamera, chiroq, matn, splat ---
    def kamera(s, i, x):
        c = s.S.camera.data
        if x.get('mm'): c.lens = x['mm']
        if x.get('f'):
            c.dof.use_dof = True; c.dof.aperture_fstop = x['f']; s.S['bl_fokus'] = x.get('fokus') or -1; s.S['bl_masofa'] = float(x.get('masofa') or 0)
        if x.get('xira'): s.S.render.use_motion_blur = True; s.S.render.motion_blur_shutter = x['xira'] if isinstance(x['xira'], (int, float)) and x['xira'] <= 1 else .5
        if x.get('tebranish'):
            e = bpy.data.objects.new('Tebranish', None); s.S.collection.objects.link(e); cm = s.S.camera; k = x['tebranish'] * .012; r = random.Random(5)
            a = [r.uniform(0, 6) for _ in range(6)]
            for f in range(0, s.S.frame_end + 2, 2): T = f / s.fps; cm.delta_rotation_euler = (k * (math.sin(T * 2.1 + a[0]) + .5 * math.sin(T * 4.7 + a[1])), k * .4 * math.sin(T * 1.7 + a[2]), k * (math.sin(T * 1.6 + a[3]) + .5 * math.sin(T * 5.3 + a[4]))); cm.keyframe_insert('delta_rotation_euler', frame=f)
    def chiroq(s, i, x):
        l = bpy.data.lights.new('Chiroq', x.get('tur', 'AREA').upper()); l.energy = x.get('kuch', 200); l.color = lin(x.get('c', '#ffffff'))
        if l.type == 'AREA': l.size = x.get('olcham', 1)
        elif l.type != 'SUN': l.shadow_soft_size = x.get('olcham', .2)
        o = bpy.data.objects.new('Chiroq', l); s.S.collection.objects.link(o); o.location = gz(x.get('p', (2, 3, 2))); o.rotation_euler = (Vector(gz(x.get('q', (0, 1, 0)))) - o.location).to_track_quat('-Z', 'Y').to_euler()
    def matn(s, i, x):
        c = bpy.data.curves.new('Matn', 'FONT'); c.body = str(x.get('text', 'Salom')); c.align_x = 'CENTER'; c.size = x.get('olcham', .8); c.extrude = x.get('qalin', .1); c.bevel_depth = x.get('qirra', .015); c.bevel_resolution = 4
        for f in ('/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'):
            if os.path.exists(f): c.font = bpy.data.fonts.load(f); break
        o = bpy.data.objects.new('Matn', c); s.S.collection.objects.link(o); o.location = gz(x.get('p', (0, 1, 0))); o.rotation_euler = (math.pi / 2, 0, x.get('bur', 0)); m = o; o['mid'] = x.get('mid', -1); me = bpy.data.meshes.new_from_object(o); q = bpy.data.objects.new('Matn3D', me); q.location = o.location; q.rotation_euler = o.rotation_euler; s.S.collection.objects.link(q); q['mid'] = 'matn'; bpy.data.objects.remove(o); s.material('matn', {'tur': x.get('material', 'oltin'), **({'c': x['c']} if x.get('c') else {})}); q['mid'] = 0
    def splat(s, i, x):
        """3D Gaussian Splat: telefon bilan suratga olingan haqiqiy joy (.ply, .spz)"""
        f = os.path.abspath(os.path.join('fayllar', os.path.basename(x['fayl']))); old = set(bpy.data.objects); (bpy.ops.wm.spz_import if f.endswith('.spz') else bpy.ops.wm.ply_import)(filepath=f)
        for o in set(bpy.data.objects) - old: o.location = gz(x.get('p', (0, 0, 0))); k = x.get('olcham', 1); o.scale = (k, k, k); o.rotation_euler = tuple(x.get('r', (0, 0, 0)))
    # --- rang va yakuniy effektlar (Compositor) ---
    def kino(s, i, x):
        S_ = s.S; g = bpy.data.node_groups.new('Kino', 'CompositorNodeTree'); g.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); N = g.nodes; K = g.links; r = N.new('CompositorNodeRLayers'); out = N.new('NodeGroupOutput'); cur = r.outputs['Image']
        def nx(t, **kw):
            nonlocal cur
            n = N.new(t); K.new(cur, n.inputs['Image'])
            for k, v in kw.items():
                k = k.replace('_', ' ')
                for q in n.inputs:
                    if q.name == k and q.enabled:
                        try: q.default_value = v
                        except TypeError: continue
                        break
            cur = n.outputs[0]; return n
        if x.get('porlash', .25): nx('CompositorNodeGlare', Type=x.get('porlash_tur', 'Bloom'), Threshold=x.get('chegara', 1.0), Strength=x.get('porlash', .25), Size=.6)
        if x.get('linza', 0): nx('CompositorNodeLensdist', Distortion=x['linza'] * .1, Dispersion=x['linza'] * .04, Fit=True)
        t, k = x.get('issiq', 0), x.get('kontrast', .08)
        if t or k:
            b = N.new('CompositorNodeColorBalance'); K.new(cur, b.inputs['Image'])
            try: b.inputs['Type'].default_value = 'Offset/Power/Slope (ASC-CDL)'
            except Exception: pass
            for q in b.inputs:
                if q.name == 'Slope' and q.type == 'RGBA': q.default_value = (1 + k + t * .10, 1 + k, 1 + k - t * .12, 1)
                if q.name == 'Power' and q.type == 'RGBA': q.default_value = (1 + k, 1 + k, 1 + k, 1)
            cur = b.outputs[0]
        if x.get('toyinganlik', 1) != 1: nx('CompositorNodeHueSat', Saturation=x['toyinganlik'])
        if x.get('vinyet', .35):
            m = N.new('CompositorNodeEllipseMask'); m.inputs['Size'].default_value = (1.0, 1.0); bl = N.new('CompositorNodeBlur'); K.new(m.outputs[0], bl.inputs['Image']); W_ = S_.render.resolution_x
            try: bl.inputs['Size'].default_value = (W_ * .22, W_ * .22)
            except Exception: bl.inputs['Size'].default_value = W_ * .22
            mr = N.new('ShaderNodeMapRange'); K.new(bl.outputs[0], mr.inputs[0]); mr.inputs[3].default_value = 1 - x.get('vinyet', .35); mu = N.new('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = 1; K.new(cur, mu.inputs[6]); K.new(mr.outputs[0], mu.inputs[7]); cur = mu.outputs[2]
        if x.get('rasm'): nx('CompositorNodeKuwahara', Size=x['rasm'] * 4)
        K.new(cur, out.inputs[0])
        try: S_.compositing_node_group = g
        except Exception: S_.compositor_effects.new(name='Kino').node_group = g
        S_.render.use_compositing = True
    def dvigatel(s, i, x):
        s.S['bl_dvigatel'] = {'eevee': 'BLENDER_EEVEE', 'cycles': 'CYCLES', 'workbench': 'BLENDER_WORKBENCH'}[x.get('tur', 'cycles')]
        if x.get('namuna'): s.S['bl_namuna'] = int(x['namuna'])
    def python(s, i, x):
        """Blender'ning qolgan hamma imkoniyati: bpy kodi (repo egasi yozgan fayl yoki matn)"""
        exec(compile(x['kod'], 'bl', 'exec'), {'bpy': bpy, 'S': s.S, 'topish': s.ildiz, 'shakllar': s.meshlar, 'math': math, 'Vector': Vector, 'fps': s.fps})

def gz(p): return (p[0], -p[2], p[1])  # ilova (y tepaga) -> Blender (z tepaga)
def fokusla(S):
    """har kadrda: tanlangan qahramonning yuziga, bo'lmasa kameraga eng yaqin yuzga aniqlik beradi"""
    c = S.camera; p = c.matrix_world.translation; fw = c.matrix_world.to_3x3() @ Vector((0, 0, -1)); k = S['bl_fokus']; d = S['bl_masofa']
    def yuz(o): b = o.pose.bones['head']; return (o.matrix_world @ ((b.head + b.tail) / 2) - p).dot(fw) - .085
    r = next((o for o in S.objects if o.get('mid') == k), None) if k != -1 else None
    if not d and r:
        a = next((o for o in [r] + list(r.children_recursive) if o.type == 'ARMATURE' and 'head' in o.pose.bones), None); d = yuz(a) if a else (r.matrix_world.translation - p).dot(fw)
    if not d:
        L = []
        for o in S.objects:
            if o.type == 'ARMATURE' and 'head' in o.pose.bones:
                q = o.matrix_world @ o.pose.bones['head'].head - p
                if q.dot(fw) > .2 and q.normalized().dot(fw) > .85: L.append(yuz(o))
        d = min(L) if L else 0
    c.data.dof.focus_distance = max(.15, d or 6)
def qoy(S, M):
    w = Ish(S, M); er = []
    import bmesh; bor = set()
    for o in S.objects:
        if o.type == 'MESH' and o.name.startswith('qism') and o.data not in bor and len(o.data.polygons) > 200 and not o.data.shape_keys and not any(m.type == 'ARMATURE' for m in o.modifiers):
            bor.add(o.data); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); b.to_mesh(o.data); b.free()
            if o.data.has_custom_normals:
                with bpy.context.temp_override(object=o, active_object=o): bpy.ops.mesh.customdata_custom_splitnormals_clear()
            o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=.8)
    # to'siq va devor fizikadan oldin, kino va dvigatel oxirida
    tart = {'tosiq': 0, 'devor': 0, 'okean': 1, 'material': 3, 'jun': 4, 'kino': 9, 'dvigatel': 9, 'python': 8, 'suv': 7}
    if not any(o.name in ('Yer', 'HaqiqiyYer') and not o.hide_render for o in S.objects) and not any(b.get('ish') == 'okean' for b in M['bl']): g = w._yer(); g.hide_render = False; g.is_shadow_catcher = True; g.location.z = -.004
    for b in sorted(M.get('bl') or [], key=lambda b: tart.get(b.get('ish'), 2)):
        f = b.get('ish', '')
        try:
            if f.startswith('_') or f in ('ildiz', 'meshlar', 'bir', 'olcham', 'tugun', 'kes') or not hasattr(w, f): raise ValueError('bunday imkoniyat yo\'q')
            getattr(w, f)(b.get('id'), b.get('x') or {}); print('blender:', f, 'OK', flush=True)
        except Exception as e:
            import traceback; er.append(f); print('blender:', f, 'XATO', repr(e), flush=True); traceback.print_exc()
    return er
