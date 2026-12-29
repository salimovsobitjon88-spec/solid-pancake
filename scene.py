"""Mehmonxona: aktyor kelib divanga o'tiradi (CMU 14_31)"""
import sys, os; sys.path[:0] = [p for p in (os.getcwd(), os.path.join(os.getcwd(), 'namunalar')) if os.path.isdir(p)]; sys.argv = ['t']
from joy import *
from tanaq import erkin_barmoq
try: from odamlar import ODAM
except ImportError: from p1 import ODAM
bpy.ops.wm.read_factory_settings(use_empty=True); m, O = inson(ODAM['erkak']); r = O['suyak']; r.location.z = -m['tag_z']; J = m['J']; TO = 66
sc, c = yuz.studiya(1280, 720, 40); sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = 144; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .4; sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 4; sc.view_settings.use_white_balance = True; sc.view_settings.white_balance_temperature = 5900; sc.cycles.denoising_prefilter = 'ACCURATE'
import harakat as HR
turish(r); [erkin_barmoq(r, n_, .6) for n_ in 'lr']; BV = next(p for p in ('inson_asos/mocap/14_31.bvh', '/home/' + 'claude/real/mocap/b/14_31.bvh') if os.path.exists(p)); DX, DY = -6.5, 14.6
TO = HR.harakat(r, BV, 1, (DX, DY), bosh=.5, tugash=5.6, tezlik=1.1, bosh_kotar=0, nigoh='ozi', engash=(24, .5), silliq=(.12, .12, .06), oxirga=True)
for f, k in ((1, {}), (30, {}), (33, dict(koz_yum_L=1, koz_yum_R=1)), (37, {}), (64, dict(qara_x=.1)), (76, dict(kulgi=.15)), (84, dict(koz_yum_L=1, koz_yum_R=1, kulgi=.2)), (88, dict(kulgi=.3, qara_x=.25)), (TO, dict(kulgi=.4, qara_x=.25))): mimk(O, f, **k)
[bpy.data.objects.remove(l) for l in list(sc.objects) if l.type == 'LIGHT']; mehmonxona(sc, sy=-4.)
z = m['koz'][1][0][2] - m['tag_z']; X, Y = DX, DY - 2; sc.view_settings.exposure = .05
l = bpy.data.lights.new('yuz', 'AREA'); l.size = 9; l.energy = 700; l.color = (1, .93, .84); q = bpy.data.objects.new('yuz', l); q.location = (X - 13, Y - 15, z + 5); q.rotation_euler = (V((X, Y, z - 1)) - q.location).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(q)
l = bpy.data.lights.new('soch', 'AREA'); l.size = 5; l.energy = 1500; l.color = (1, .95, .88); q = bpy.data.objects.new('soch', l); q.location = (X + 7, Y + 9, z + 8); q.rotation_euler = (V((X, Y, z + .8)) - q.location).to_track_quat('-Z', 'Y').to_euler(); q.visible_camera = False; sc.collection.objects.link(q)
def kam(f, p, n, ln):
    c.location = p; c.rotation_euler = (V(n) - V(p)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = ln; [c.keyframe_insert(q, frame=f) for q in ('location', 'rotation_euler')]; c.data.keyframe_insert('lens', frame=f); c.data.dof.focus_distance = (V((X, Y - .9, z)) - V(p)).length; c.data.dof.keyframe_insert('focus_distance', frame=f)
c.data.dof.use_dof = True; c.data.dof.aperture_fstop = .9; c.data.clip_end = 3000; 
sc.frame_set(TO); bpy.context.view_layer.update(); hq = r.matrix_world @ r.pose.bones['head'].matrix @ V((0, 0, 0)); HX, HY, HZ = hq
c.data.dof.use_dof = True
for f, p, n, L_ in ((1, (HX + 13, HY - 25, 11.5), (HX - 2.2, HY + 1, 10.2), 32), (50, (HX + 11, HY - 23, 11), (HX - .7, HY, 8.4), 36), (TO, (HX + 7.5, HY - 18, 10.4), (HX + .3, HY, 8.9), 48)):
    p, n = V(p), V(n); c.location = p; c.rotation_euler = (n - p).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = L_; c.data.dof.aperture_fstop = .8; c.data.dof.focus_distance = (hq - p).length - .8; [c.keyframe_insert(q, frame=f) for q in ('location', 'rotation_euler')]; c.data.keyframe_insert('lens', frame=f); c.data.dof.keyframe_insert('focus_distance', frame=f)
sc.frame_end = TO; sc.frame_set(1)
sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure += -0.08      # haqiqiy videoga solishtirib: kontrast va yorug'lik
