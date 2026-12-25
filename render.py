"""Multfilm 3D -> Blender render.
python render.py --size 720 --samples 32 --chunk 0 --chunks 8 --out frames
scene.py (yoki scene.txt) bo'lsa o'sha skript, aks holda scene.glb render qilinadi."""
import argparse, json, math, os, struct, runpy, warnings
warnings.filterwarnings('ignore', category=DeprecationWarning)
import bpy
from mathutils import Vector

a = argparse.ArgumentParser()
a.add_argument('--size', type=int, default=720); a.add_argument('--samples', type=int, default=32)
a.add_argument('--chunk', type=int, default=0); a.add_argument('--chunks', type=int, default=1)
a.add_argument('--out', default='frames'); a.add_argument('--frame', type=int); a.add_argument('--glb', default='scene.glb'); a.add_argument('--dan', type=int); a.add_argument('--gacha', type=int)
A = a.parse_args()

def lin(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c] + [1]

def meta(path):
    with open(path, 'rb') as f:
        f.read(12); n, _ = struct.unpack('<II', f.read(8)); j = json.loads(f.read(n))
    return j['scenes'][0].get('extras', {}).get('multfilm', {})

os.chdir(os.path.dirname(os.path.abspath(__file__))) if A.glb == 'scene.glb' else None
PY = None if A.glb != 'scene.glb' else next((p for p in ('scene.py', 'scene.txt') if os.path.exists(p)), None); use_py = bool(PY)
M = {} if use_py else meta(A.glb)

bpy.ops.wm.read_factory_settings(use_empty=True)
if use_py:
    runpy.run_path(PY, run_name='__main__')
    S = bpy.context.scene
    if not S.camera:
        S.camera = next((o for o in S.objects if o.type == 'CAMERA'), None)
    assert S.camera, 'scene.py kamera yaratmagan'
    k = A.size / min(S.render.resolution_x, S.render.resolution_y)
    S.render.resolution_x = round(S.render.resolution_x * k / 2) * 2; S.render.resolution_y = round(S.render.resolution_y * k / 2) * 2
else:
    S = bpy.context.scene; S.render.fps = M.get('fps', 24)
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(A.glb))
    S.frame_start = 0; S.frame_end = M.get('frames', 144) - 1
    r = {'9:16': (9, 16), '16:9': (16, 9), '1:1': (1, 1)}[M.get('ratio', '9:16')]; k = A.size / min(r)
    S.render.resolution_x = round(r[0] * k / 2) * 2; S.render.resolution_y = round(r[1] * k / 2) * 2
    S.camera = next(o for o in S.objects if o.type == 'CAMERA')
    night = M.get('env') == 'tun'
    # osmon: ufqda ochroq, tepada to'qroq
    W = bpy.data.worlds.new('Osmon'); S.world = W; W.use_nodes = True; N = W.node_tree; bg = N.nodes['Background']
    tc = N.nodes.new('ShaderNodeTexCoord'); sp = N.nodes.new('ShaderNodeSeparateXYZ'); rp = N.nodes.new('ShaderNodeValToRGB')
    sky = lin(M.get('sky', '#9ed8f2')); rp.color_ramp.elements[0].position = 0; rp.color_ramp.elements[1].position = .7
    rp.color_ramp.elements[0].color = [min(1, c * (1.5 if night else 1.0) + (.02 if night else .12)) for c in sky[:3]] + [1]
    rp.color_ramp.elements[1].color = [c * (.55 if night else .62) for c in sky[:3]] + [1]
    N.links.new(tc.outputs['Generated'], sp.inputs[0]); N.links.new(sp.outputs[2], rp.inputs[0]); out = rp.outputs[0]
    if night:
        v = N.nodes.new('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value = 90
        lt = N.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = .06
        mx = N.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (1.6, 1.7, 2, 1)
        N.links.new(tc.outputs['Generated'], v.inputs['Vector']); N.links.new(v.outputs['Distance'], lt.inputs[0]); N.links.new(lt.outputs[0], mx.inputs[0]); N.links.new(out, mx.inputs[6]); out = mx.outputs[2]
    N.links.new(out, bg.inputs[0]); bg.inputs[1].default_value = 3 if night else .9
    L = bpy.data.lights.new('Quyosh', 'SUN'); L.energy = 5 if night else 3.6; L.angle = math.radians(4); L.color = lin(M.get('sun', '#fff3d6'))[:3]
    so = bpy.data.objects.new('Quyosh', L); so.rotation_euler = Vector((-4, 6, -8)).to_track_quat('-Z', 'Y').to_euler(); S.collection.objects.link(so)
    if night:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=3, location=(-9, 55, 17), segments=48, ring_count=24); mo = bpy.context.object; bpy.ops.object.shade_smooth()
        mm = bpy.data.materials.new('Oy'); mm.use_nodes = True; b = mm.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (1, .93, .7, 1); b.inputs['Emission Strength'].default_value = 3; mo.data.materials.append(mm)
    for q in M.get('lights', []):
        l = bpy.data.lights.new('Chiroq', {'point': 'POINT', 'sun': 'SUN', 'spot': 'SPOT'}[q['k']]); l.color = lin(q['c'])[:3]
        l.energy = q['e'] if q['k'] == 'sun' else q['e'] * 6
        if q['k'] != 'sun': l.shadow_soft_size = .25
        if q['k'] == 'spot': l.spot_size = 1.2; l.spot_blend = .4
        lo = bpy.data.objects.new('Chiroq', l); S.collection.objects.link(lo); x, y, z = q['p']; lo.location = (x, -z, y)
        from mathutils import Euler
        d = Euler(q['r'], 'YXZ').to_matrix() @ Vector((0, -1, 0)); lo.rotation_euler = Vector((d.x, -d.z, d.y)).to_track_quat('-Z', 'Y').to_euler()
    if M.get('noground'): so.hide_render = True; bg.inputs[1].default_value = 1.1
    # yer
    bpy.ops.mesh.primitive_plane_add(size=240); g = bpy.context.object; g.name = 'Yer'
    gm = bpy.data.materials.new('Yer'); gm.use_nodes = True; T = gm.node_tree; pb = T.nodes['Principled BSDF']; pb.inputs['Roughness'].default_value = .95
    c = lin(M.get('ground', '#7cbf5b')); nz = T.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 55; nz.inputs['Detail'].default_value = 6
    cr = T.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = [x * .72 for x in c[:3]] + [1]; cr.color_ramp.elements[1].color = [min(1, x * 1.12) for x in c[:3]] + [1]
    T.links.new(nz.outputs[0], cr.inputs[0]); T.links.new(cr.outputs[0], pb.inputs['Base Color']); g.data.materials.append(gm)
    if M.get('noground'): g.hide_render = True
    # maysa: kunduz, shafaq va tunda haqiqiy o't
    if M.get('env') in ('kun', 'tong', 'tun'):
        bpy.ops.mesh.primitive_plane_add(size=30, location=(0, 3, .001)); f = bpy.context.object; f.name = 'Maysazor'; f.data.materials.append(gm);
        f.modifiers.new('Maysa', 'PARTICLE_SYSTEM'); ps = f.particle_systems[0].settings; ps.type = 'HAIR'; ps.count = 60000; ps.hair_length = .085; ps.child_type = 'NONE'; ps.brownian_factor = .02
        ps.root_radius = .35; ps.tip_radius = 0; ps.radius_scale = .045
    if M.get('haqiqiy'):
        import haqiqiy
        print('haqiqiy modellar:', haqiqiy.qosh(S, M)); S.frame_set(0)
        if M.get('env') in ('haqiqiy', 'kun'):
            haqiqiy.dunyo(S, M, g); so.hide_render = True
            for o in S.objects:
                if o.name.startswith('Maysazor'): o.hide_render = True
    # yumshoq o'yinchoq materiali
    for m in bpy.data.materials:
        if m.name.startswith('rang_') and m.node_tree:
            p = m.node_tree.nodes.get('Principled BSDF')
            if p: p.inputs['Subsurface Weight'].default_value = .12; p.inputs['Subsurface Radius'].default_value = (.05, .03, .02); p.inputs['Roughness'].default_value = .5; p.inputs['Sheen Weight'].default_value = .25
    for o in S.objects:
        if o.type == 'MESH' and o.name.startswith('qism') and len(o.data.polygons) > 200: o.data.shade_smooth()

SIM = False
if M.get('bl'):
    import imkon
    S.frame_set(0); imkon.qoy(S, M); SIM = imkon.SIM
S.render.engine = S.get('bl_dvigatel', 'CYCLES'); C = S.cycles; C.device = 'CPU'; C.samples = S.get('bl_namuna', A.samples); C.use_adaptive_sampling = True; C.adaptive_threshold = .01 if os.environ.get('RASM') else .1 if A.samples <= 48 else .03; C.adaptive_min_samples = 0 if os.environ.get('RASM') else 8
C.use_denoising = True; C.denoiser = 'OPENIMAGEDENOISE'; C.transparent_max_bounces = 24; C.max_bounces = 5; C.diffuse_bounces = 3; S.render.use_persistent_data = True
if M.get('bl'): C.volume_biased = True; C.volume_step_rate = 2; C.max_bounces = 12; C.transmission_bounces = 12; C.glossy_bounces = 6
if S.render.use_motion_blur is False and os.environ.get('KINO'): S.render.use_motion_blur = True; S.render.motion_blur_shutter = .4
S.view_settings.view_transform = 'AgX'
try: S.view_settings.look = 'AgX - Medium High Contrast'
except TypeError: pass
S.render.image_settings.file_format = 'PNG'; S.render.resolution_percentage = 100
os.makedirs(A.out, exist_ok=True)
fr = [A.frame] if A.frame is not None else list(range(S.frame_start, S.frame_end + 1))[A.chunk::A.chunks]
if A.dan is not None: fr = list(range(A.dan, A.gacha))
RASM = os.environ.get('RASM', '')
if RASM: fr = [int(RASM)] if A.chunk == 0 else []
oldin = -1
for f in fr:
    if SIM:
        for q in range(oldin + 1, f): S.frame_set(q)
        oldin = f
    S.frame_set(f)
    if 'bl_fokus' in S: imkon.fokusla(S)
    elif M.get('haqiqiy'): haqiqiy.fokus(S)
    S.render.filepath = os.path.abspath(f'{A.out}/{0 if RASM else f - S.frame_start:05d}.png'); bpy.ops.render.render(write_still=True); print('kadr', f, flush=True)
with open(f'{A.out}/fps.txt', 'w') as f: f.write(str(S.render.fps))
