"""Kechki ko'cha: erkak yo'lakda kameraga qarab yuradi. Tezligi 1.25x"""
import sys, os; sys.path[:0] = [p for p in (os.getcwd(), os.path.join(os.getcwd(), 'namunalar')) if os.path.isdir(p)]; sys.argv = ['t']
from joy import *
from kocha import kocha
try: from odamlar import ODAM
except ImportError: from p1 import ODAM
bpy.ops.wm.read_factory_settings(use_empty=True); m, O = inson(ODAM['erkak']); r = O['suyak']; r.location.z = 1.43 - m['tag_z']; J = m['J']; TO = 130
sc, c = yuz.studiya(1280, 720, 40); sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = 144; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .4; sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 4; sc.view_settings.use_white_balance = True; sc.view_settings.white_balance_temperature = 5900; sc.cycles.denoising_prefilter = 'ACCURATE'
import harakat as HR
from tanaq import erkin_barmoq
turish(r); [erkin_barmoq(r, n_, .35) for n_ in 'lr']; BV = next(p for p in ('inson_asos/mocap/02_01.bvh', '/home/' + 'claude/real/mocap/b/02_01.bvh') if os.path.exists(p)); TO = HR.harakat(r, BV, 1, (44, 40), yon=0, tezlik=1.04, bosh=.1, uzun=4.5, simm=True, tizza=9, qol=(19, .55, 2.5))
mk = dict(kulgi=.10)
for f, k in ((1, dict(qara_x=.35)), (34, dict(qara_x=.35)), (38, dict(koz_yum_L=1, koz_yum_R=1)), (42, dict(qara_x=-.1)), (74, dict(qara_x=-.1)), (77, dict(koz_yum_L=1, koz_yum_R=1)), (81, dict(qara_x=-.15, kulgi=.25)), (TO, dict(qara_x=-.15, kulgi=.35))): mimk(O, f, **{**mk, **k})
[bpy.data.objects.remove(l) for l in list(sc.objects) if l.type == 'LIGHT']; kocha(sc); w = bpy.data.worlds.new('kech'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.20, .27, .42, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55; sc.view_settings.exposure = .55; sc.view_settings.white_balance_temperature = 5200; sc.cycles.volume_bounces = 0
z = m['koz'][1][0][2] - m['tag_z'] + 1.43
def oy(f): sc.frame_set(f); p = r.matrix_world @ r.pose.bones['head'].matrix @ V((0, 0, 0)); return p.x, p.y
c.data.dof.use_dof = True; c.data.dof.aperture_fstop = .45; c.data.clip_end = 5000
for i, f in enumerate(range(1, TO + 6, 6)):
    X, Y = oy(f); k = min(1, i * 6 / TO); d = 34 - 15 * k; p = V((X - 5.5 + 2 * k, Y - d, z * (.86 + .10 * k))); n = V((X - 1.6, Y, z * (.70 + .22 * k))); c.location = p; c.rotation_euler = (n - p).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = 38 + 10 * k; [c.keyframe_insert(q, frame=f) for q in ('location', 'rotation_euler')]; c.data.keyframe_insert('lens', frame=f); c.data.dof.focus_distance = (V((X, Y - .9, z)) - p).length; c.data.dof.keyframe_insert('focus_distance', frame=f)
l = bpy.data.lights.new('yuz', 'AREA'); l.size = 7; l.energy = 560; l.color = (1, .80, .58); q = bpy.data.objects.new('yuz', l); q.parent = c; q.location = (-9, 5, 6); q.rotation_euler = (0, math.radians(-18), 0); q.visible_camera = False; sc.collection.objects.link(q)
sc.frame_end = TO; sc.frame_set(1)
sc.view_settings.look = 'AgX - High Contrast'; sc.view_settings.exposure += 0.30      # haqiqiy videoga solishtirib: kontrast va yorug'lik
