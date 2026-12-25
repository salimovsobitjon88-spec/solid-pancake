"""Haqiqiyga o'xshash modellarni sahnaga to'liq sifatda qo'yadi (modellar/*.blend)."""
import bpy, json, math, os
import random
HERE = os.path.dirname(os.path.abspath(__file__))
CL = {'tur': 'turish', 'yur': 'yurish', 'chop': 'yugurish', 'sakra': 'sakrash', 'gapir': 'gapirish', 'salom': 'salom', 'raqs': 'raqs', 'otir': 'otirish', 'ishla': 'ishlash', 'uxla': 'yotish'}

def lin(h): return [(lambda x: x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4)(int(h[i:i + 2], 16) / 255) for i in (1, 3, 5)]

def trik(nt, I):
    """to'qilgan mato: mayda ustun-ustun halqalar"""
    c = nt.nodes.new('ShaderNodeTexCoord'); w = nt.nodes.new('ShaderNodeTexWave'); w.bands_direction = 'X'; w.inputs['Scale'].default_value = 95; w.inputs['Distortion'].default_value = .7; w.inputs['Detail'].default_value = 1; w2 = nt.nodes.new('ShaderNodeTexWave'); w2.bands_direction = 'Z'; w2.inputs['Scale'].default_value = 120; w2.inputs['Distortion'].default_value = .8
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1400; ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; a2 = nt.nodes.new('ShaderNodeMath'); a2.operation = 'MULTIPLY_ADD'; a2.inputs[1].default_value = .5
    for x in (w, w2, nz): nt.links.new(c.outputs['Object'], x.inputs['Vector'])
    ad.inputs[1].default_value = .35; nt.links.new(w2.outputs[1], ad.inputs[0]); nt.links.new(w.outputs[1], ad.inputs[2]); nt.links.new(nz.outputs[0], a2.inputs[0]); nt.links.new(ad.outputs[0], a2.inputs[2])
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .5; b.inputs['Distance'].default_value = .0014; nt.links.new(a2.outputs[0], b.inputs['Height']); nt.links.new(b.outputs[0], I['Normal'])

def fokus(S):
    """yaqin planda obyektiv yuzga fokuslanadi, orqa fon yumshaydi"""
    import mathutils
    cam = S.camera; p = cam.matrix_world.translation; fw = cam.matrix_world.to_3x3() @ mathutils.Vector((0, 0, -1)); best = None
    for o in S.objects:
        if o.type == 'ARMATURE' and 'head' in o.pose.bones:
            h = o.matrix_world @ ((o.pose.bones['head'].head + o.pose.bones['head'].tail) / 2); d = (h - p).dot(fw)
            if d > .2 and ((h - p).normalized().dot(fw) > .9) and (best is None or d < best): best = d
    if best and best < 3.2: cam.data.dof.use_dof = True; cam.data.dof.focus_distance = max(.2, best - .085); cam.data.dof.aperture_fstop = 2.8
    else: cam.data.dof.use_dof = False

def material(m, rang):
    nt = m.node_tree; p = nt and nt.nodes.get('Principled BSDF')
    if not p: return
    I = p.inputs; n = m.name.split('.')[0]
    def bump(sc, st, dist):
        if I['Normal'].is_linked: return
        c = nt.nodes.new('ShaderNodeTexCoord'); t = nt.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value = sc; b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = st; b.inputs['Distance'].default_value = dist
        nt.links.new(c.outputs['Object'], t.inputs['Vector']); nt.links.new(t.outputs[0], b.inputs['Height']); nt.links.new(b.outputs[0], I['Normal'])
    if n == 'REAL_teri':
        I['Subsurface Weight'].default_value = .20; I['Subsurface Radius'].default_value = (1, .32, .16); I['Subsurface Scale'].default_value = .0065; I['Specular IOR Level'].default_value = .45; I['Coat Weight'].default_value = .06; I['Coat Roughness'].default_value = .28
        c = nt.nodes.new('ShaderNodeTexCoord')
        def tx(kind, sc, dt=2):
            t = nt.nodes.new(kind); t.inputs['Scale'].default_value = sc
            if 'Detail' in t.inputs: t.inputs['Detail'].default_value = dt
            nt.links.new(c.outputs['Object'], t.inputs['Vector']); return t.outputs[0]
        prev = None
        for out, st, ds in ((tx('ShaderNodeTexVoronoi', 1250), .45, .0004), (tx('ShaderNodeTexNoise', 420, 5), .30, .0006), (tx('ShaderNodeTexNoise', 75, 4), .14, .0016)):
            bn = nt.nodes.new('ShaderNodeBump'); bn.inputs['Strength'].default_value = st; bn.inputs['Distance'].default_value = ds; nt.links.new(out, bn.inputs['Height'])
            if prev: nt.links.new(prev, bn.inputs['Normal'])
            prev = bn.outputs[0]
        nt.links.new(prev, I['Normal'])
        mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs[1].default_value = .3; mr.inputs[2].default_value = .7; mr.inputs[3].default_value = .36; mr.inputs[4].default_value = .56; nt.links.new(tx('ShaderNodeTexNoise', 160, 4), mr.inputs[0]); nt.links.new(mr.outputs[0], I['Roughness'])
    if n == 'REAL_koz': I['Roughness'].default_value = .22; I['Subsurface Weight'].default_value = .1; I['Subsurface Scale'].default_value = .002
    if n == 'REAL_muguz':
        N = nt.nodes; N.clear(); o = N.new('ShaderNodeOutputMaterial'); tr = N.new('ShaderNodeBsdfTransparent'); gl = N.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = .02; fr = N.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.38; mx = N.new('ShaderNodeMixShader')
        nt.links.new(fr.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); return
    if n in ('REAL_koylak', 'REAL_shim'): trik(nt, I); I['Sheen Weight'].default_value = .25; I['Sheen Roughness'].default_value = .4
    if n == 'REAL_soch': I['Roughness'].default_value = .42; I['Specular IOR Level'].default_value = .3
    if n == 'REAL_koylak' and rang: I['Base Color'].default_value = (*[a * b for a, b in zip(lin(rang), I['Base Color'].default_value)], 1)

def put(S, ph, k, d, fps):
    path = os.path.join(HERE, 'modellar', k + '.blend')
    if not os.path.exists(path): print('model yo\'q', k); return
    with bpy.data.libraries.load(path) as (src, dst): dst.objects = list(src.objects); dst.actions = [x for x in src.actions if not x.startswith('Shape')]
    obs = [o for o in dst.objects if o]; acts = {x.name.split('.')[0]: x for x in dst.actions if x}
    for o in obs: S.collection.objects.link(o)
    root = next(o for o in obs if o.name.startswith('ILDIZ')); root.parent = ph; root.matrix_parent_inverse.identity()
    seen = set()
    for o in obs:
        for s in o.material_slots:
            if s.material and s.material.name not in seen: seen.add(s.material.name); material(s.material, d.get('rang'))
        if o.type == 'MESH' and o.name.startswith('Teri'): m = o.modifiers.new('silliq', 'SUBSURF'); m.levels = m.render_levels = 1
    segs = json.loads(d.get('amal') or '[]') or [[0, 'tur', 'oddiy']]; END = S.frame_end + 2; seed = d.get('id', 1) * .37
    arm = next((o for o in obs if o.type == 'ARMATURE'), None)
    if arm and 'turish' in acts:
        ad = arm.animation_data_create(); ad.action = None
        while ad.nla_tracks: ad.nla_tracks.remove(ad.nla_tracks[0])
        for i, (t, act, mood) in enumerate(segs):
            f0 = 0 if i == 0 else round(t * fps); f1 = round(segs[i + 1][0] * fps) if i + 1 < len(segs) else END
            if f1 <= f0: continue
            c = CL.get(act, 'turish'); sp = 1
            if c not in acts: sp = 2 if act == 'chop' and 'yurish' in acts else 1; c = 'yurish' if act in ('yur', 'chop') and 'yurish' in acts else 'turish'
            a = acts[c]; a0, a1 = a.frame_range; tr = ad.nla_tracks.new(); st = tr.strips.new(c + str(i), f0, a)
            if a.slots: st.action_slot = a.slots[0]
            st.extrapolation = 'NOTHING'; k0 = fps / 24 / sp; st.scale = k0; ln = (a1 - a0) * k0; st.repeat = max(.01, (f1 - f0) / ln); st.frame_start = f0; st.frame_end = f1
    elif arm and acts:
        pass
    # yuz mimikasi: og'iz, ko'z yumish, kulgi, qosh
    keyed = [o for o in obs if o.type == 'MESH' and o.data.shape_keys and 'yum' in o.data.shape_keys.key_blocks]
    if keyed:
        lab = json.loads(d.get('lab') or '[]')
        for f in range(0, END):
            t = f / fps; act, mood = next(((a, m) for q, a, m in reversed(segs) if q <= t + 1e-6), (segs[0][1], segs[0][2])); b = (t + seed * 7) % 3.7
            v = lab[int(t * 12)] if int(t * 12) < len(lab) else -1
            og = v * .75 if v >= 0 else max(0, math.sin(t * 13) * .5 + math.sin(t * 7.3) * .4) * .55 if act == 'gapir' else .22 if mood == 'hayron' else 0
            V = {'yum': 1 if act == 'uxla' else math.sin(b / .16 * math.pi) if b < .16 else 0, 'ogiz': og, 'kulgi': .7 if mood == 'xursand' else 0, 'qosh': 1 if mood == 'jahl' else .4 if mood == 'xafa' else 0}
            for o in keyed:
                K = o.data.shape_keys.key_blocks
                for n, x in V.items():
                    if n in K: K[n].value = x; K[n].keyframe_insert('value', frame=f)

def dunyo(S, M, yer):
    """haqiqiy osmon, quyosh, o'tloq"""
    W = bpy.data.worlds.new('Haqiqiy'); S.world = W; W.use_nodes = True; N = W.node_tree; sk = N.nodes.new('ShaderNodeTexSky'); sk.sun_elevation = math.radians(38); sk.sun_rotation = math.radians(-150); sk.sun_size = math.radians(1.2); sk.sun_intensity = .5
    c = N.nodes.new('ShaderNodeTexCoord'); mp = N.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 3.2); nz = N.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.4; nz.inputs['Detail'].default_value = 9; nz.inputs['Roughness'].default_value = .58
    cr = N.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .52; cr.color_ramp.elements[1].position = .72; mx = N.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (7.5, 7.6, 7.9, 1); ml = N.nodes.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = .8
    N.links.new(c.outputs['Generated'], mp.inputs[0]); N.links.new(mp.outputs[0], nz.inputs['Vector']); N.links.new(nz.outputs[0], cr.inputs[0]); N.links.new(cr.outputs[0], ml.inputs[0]); N.links.new(ml.outputs[0], mx.inputs[0]); N.links.new(sk.outputs[0], mx.inputs[6]); N.links.new(mx.outputs[2], N.nodes['Background'].inputs[0]); N.nodes['Background'].inputs[1].default_value = .085
    yer.hide_render = True
    bpy.ops.mesh.primitive_plane_add(size=400); g = bpy.context.object; g.name = 'HaqiqiyYer'
    m = bpy.data.materials.new('Tuproq'); m.use_nodes = True; T = m.node_tree; pb = T.nodes['Principled BSDF']; pb.inputs['Roughness'].default_value = 1; pb.inputs['Specular IOR Level'].default_value = .1
    tc = T.nodes.new('ShaderNodeTexCoord'); n1 = T.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 1.1; n1.inputs['Detail'].default_value = 12; n1.inputs['Roughness'].default_value = .7; r = T.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .32; e[1].position = .7; e[0].color = (.07, .095, .018, 1); e[1].color = (.17, .2, .05, 1)
    T.links.new(tc.outputs['Object'], n1.inputs['Vector']); T.links.new(n1.outputs[0], r.inputs[0]); T.links.new(r.outputs[0], pb.inputs['Base Color']); g.data.materials.append(m)
    # o'tlar: kameraga yaqin joyda qalin
    gm = bpy.data.materials.new('Maysa'); gm.use_nodes = True; q = gm.node_tree; p = q.nodes['Principled BSDF']; h = q.nodes.new('ShaderNodeHairInfo') if hasattr(bpy.types, 'ShaderNodeHairInfo') else None; p.inputs['Roughness'].default_value = .6; p.inputs['Subsurface Weight'].default_value = 0
    if h:
        z = q.nodes.new('ShaderNodeValToRGB'); z.color_ramp.elements[0].color = (.045, .085, .012, 1); z.color_ramp.elements[1].color = (.20, .24, .055, 1); q.links.new(h.outputs['Random'], z.inputs[0]); q.links.new(z.outputs[0], p.inputs['Base Color'])
    else: p.inputs['Base Color'].default_value = (.09, .14, .03, 1)
    co = S.camera.matrix_world.translation; fw = S.camera.matrix_world.to_3x3() @ __import__('mathutils').Vector((0, 0, -1)); d = 7
    for size, cnt, ln, dist in ((11, 60000, .055, 6), (40, 90000, .085, 22)):
        bpy.ops.mesh.primitive_plane_add(size=size, location=(co.x + fw.x * dist, co.y + fw.y * dist, .001)); f = bpy.context.object; f.data.materials.append(m); f.data.materials.append(gm); f.modifiers.new('Maysa', 'PARTICLE_SYSTEM'); s = f.particle_systems[0].settings; s.type = 'HAIR'; s.count = cnt; s.hair_length = ln; s.brownian_factor = .02; s.material = 2; s.root_radius = .5; s.tip_radius = 0; s.radius_scale = .012 if size < 20 else 0.032 if size < 60 else .07; s.child_type = 'INTERPOLATED'; s.rendered_child_count = 4 if size < 20 else 2; s.child_length = 1; s.roughness_2 = .02; s.size_random = .6
        f.show_instancer_for_render = False

def qosh(S, M):
    fps = M.get('fps', 24); n = 0
    for o in list(S.objects):
        if o.get('haqiqiy'): put(S, o, o['haqiqiy'], dict(o.items()), fps); n += 1
    return n
