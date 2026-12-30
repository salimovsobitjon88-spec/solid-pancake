"""Kechki ko'cha: erkak va ayol suhbatlashadi (CMU 18_08 + 19_08)"""
import sys, os; sys.path[:0] = [p for p in (os.getcwd(), os.path.join(os.getcwd(), 'namunalar')) if os.path.isdir(p)]; sys.argv = ['t']
from joy import *
from tanaq import erkin_barmoq
from kocha import kocha
try: from odamlar import ODAM
except ImportError: from p1 import ODAM
bpy.ops.wm.read_factory_settings(use_empty=True); m, O = inson(ODAM['erkak']); r = O['suyak']; r.location.z = 1.43 - m['tag_z']; J = m['J']; TO = 130
sc, c = yuz.studiya(1280, 720, 40); sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = 144; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .4; sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 4; sc.view_settings.use_white_balance = True; sc.view_settings.white_balance_temperature = 5900; sc.cycles.denoising_prefilter = 'ACCURATE'
import harakat as HR, mimik_v as MV
BM = lambda f: next(p for p in ('inson_asos/mocap/' + f, '/home/' + 'claude/real/mocap/b/' + f) if os.path.exists(p))
turish(r); m2, O2 = inson(ODAM['ayol']); r2 = O2['suyak']; r2.location.z = 1.43 - m2['tag_z']; turish(r2); [erkin_barmoq(q_, n_, k_) for q_, k_ in ((r, .4), (r2, .7)) for n_ in 'lr']
KW = dict(silliq=(.32, .20, .32), bosh=3.33, tugash=8.05, tezlik=1.05, umumiy=(8.5, 3., -90), qadam=1); JX, JY = 47, 34
def juft(n1, n2): return min(HR.harakat(r, BM('18_08.bvh'), 1, (JX, JY), bosh_kotar=0, nigoh=n1, **KW), HR.harakat(r2, BM('19_08.bvh'), 1, (JX, JY), bosh_kotar=0, imo=.5, tush=.3, nigoh=n2, **KW))
juft('ozi', 'ozi'); sc.frame_set(50); a_, b_ = [q.matrix_world @ q.pose.bones['head'].head for q in (r, r2)]; yb = lambda p, q: math.degrees(math.atan2(q.x - p.x, -(q.y - p.y))); print('nigoh', yb(a_, b_), yb(b_, a_)); TO = juft(yb(a_, b_), yb(b_, a_))   # har biri suhbatdoshiga qaraydi
AY, ER = "Hi! I was waiting for you.", "Sorry I'm late. Let's walk."
def ayt(O_, a, b, matn, asos, urgu): z = MV.gap_uz(matn) / max(8., b - a); z = min(1.45, max(.8, z)); return MV.gap(O_, a, matn, asos, tez=z, urgu=urgu)
AA, EA = dict(kulgi=.42, qosh_kotar=.42, qosh_xafa=.10), dict(kulgi=.24, qosh_kotar=.20, qosh_xafa=.12)
print('gap', ayt(O2, 6, 56, AY, AA, ('hi', 'waiting'))); mimk(O2, 66, kulgi=.55, qosh_kotar=.35); mimk(O2, TO, kulgi=.6, qosh_kotar=.3); MV.kozyum(O2, (24, 71, 98))
mimk(O, 1, **EA); mimk(O, 50, **{**EA, 'kulgi': .32}); print('gap', ayt(O, 61, TO - 8, ER, EA, ('late', 'walk'))); mimk(O, TO, **{**EA, 'kulgi': .4}); MV.kozyum(O, (14, 58, 92))
[bpy.data.objects.remove(l) for l in list(sc.objects) if l.type == 'LIGHT']; kocha(sc); w = bpy.data.worlds.new('kech'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.20, .27, .42, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55; sc.view_settings.exposure = .55; sc.view_settings.white_balance_temperature = 5200; sc.cycles.volume_bounces = 0
def bk(R_, f): sc.frame_set(f); return R_.matrix_world @ R_.pose.bones['head'].matrix @ V((0, .5, 0))
h1, h2 = bk(r, 30), bk(r2, 30); g1, g2 = bk(r, 85), bk(r2, 85); KS = 59; c.data.dof.use_dof = True; c.data.dof.aperture_fstop = .85; c.data.clip_end = 5000
def yelka(f, orqa, yuz_, d, yon, L_):              # yelka osha: kamera bir tomonda qoladi (180 daraja qoidasi)
    u = yuz_ - orqa; u.z = 0; u.normalize(); n = V((u.y, -u.x, 0)); n = n if n.y < 0 else -n; p = orqa - u * d + n * yon; p.z = yuz_.z + .4; t = yuz_ + (orqa - yuz_) * .16; t.z = yuz_.z - .9; c.location = p; c.rotation_euler = (t - p).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = L_; c.data.dof.focus_distance = (yuz_ - p).length - .8; [c.keyframe_insert(q, frame=f) for q in ('location', 'rotation_euler')]; c.data.keyframe_insert('lens', frame=f); c.data.dof.keyframe_insert('focus_distance', frame=f)
yelka(1, h1, h2, 7.5, 4.6, 58); yelka(KS - .6, h1, h2, 6.6, 4.4, 60); yelka(KS - .4, g2, g1, 7.6, 5.2, 58); yelka(TO, g2, g1, 6.7, 5.0, 60)
[setattr(k, 'interpolation', 'LINEAR') for ow in (c, c.data) for la in ow.animation_data.action.layers for st in la.strips for cb in st.channelbags for fc in cb.fcurves for k in fc.keyframe_points]
for fonar_k in sc.objects:
    if fonar_k.type == 'LIGHT' and fonar_k.name.startswith('fonar'): fonar_k.data.energy *= .28
l = bpy.data.lights.new('yuz', 'AREA'); l.size = 6; l.energy = 680; l.color = (1, .82, .62); q = bpy.data.objects.new('yuz', l); ct = (h1 + h2) / 2; u = h2 - h1; u.z = 0; u.normalize(); nn = V((u.y, -u.x, 0)); nn = nn if nn.y < 0 else -nn; q.location = ct + nn * 10 + V((0, 0, 4.5)); q.rotation_euler = (ct - q.location).to_track_quat('-Z', 'Y').to_euler(); q.visible_camera = False; sc.collection.objects.link(q)
sc.frame_end = TO; sc.frame_set(1)
sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure += 0.15      # haqiqiy videoga solishtirib: kontrast va yorug'lik

# ---- pardoz: tish, ko'z, yon yorug'lik, fon xiraligi ----
def _rang(m, qiymat, toyin=1., nur=0.):
    t = m.node_tree
    for B in [n for n in t.nodes if n.type == 'BSDF_PRINCIPLED']:
        s = B.inputs['Base Color']
        if s.is_linked:
            a = s.links[0].from_socket; h = t.nodes.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value = qiymat; h.inputs['Saturation'].default_value = toyin
            t.links.new(a, h.inputs['Color']); t.links.new(h.outputs[0], s); t.links.new(h.outputs[0], B.inputs['Emission Color']); B.inputs['Emission Strength'].default_value = nur
for m_ in bpy.data.materials:
    if m_.node_tree is None: continue
    if 'teeth' in m_.name: _rang(m_, 1.35, 1.1, .05)
    elif m_.name.startswith('koz'): _rang(m_, 1.25, 1.0, .02)
for o_ in sc.objects:
    if o_.type != 'LIGHT': continue
    if o_.name.startswith('fonar'): o_.data.energy *= .8; o_.data.color = (1, .88, .74)
    if o_.name.startswith('vitrina'): o_.data.energy *= .4; o_.data.color = (1, .90, .78)
l.energy = 260; l.color = (.80, .88, 1.); l.size = 8
d_ = bpy.data.lights.new('asosiy', 'AREA'); d_.energy = 820; d_.color = (1, .86, .70); d_.size = 4; o_ = bpy.data.objects.new('asosiy', d_); o_.location = ct - nn * 8 + V((0, 0, 4.5)); o_.rotation_euler = (ct - o_.location).to_track_quat('-Z', 'Y').to_euler(); o_.visible_camera = False; sc.collection.objects.link(o_)
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure += .2; sc.view_settings.white_balance_temperature = 5500
c.data.dof.aperture_fstop = .4
C_ = sc.cycles; C_.adaptive_threshold = .05; C_.adaptive_min_samples = 8; C_.transparent_max_bounces = 24
