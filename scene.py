"""Mehmonxona, yaqin plan: videodan olingan mimika"""
import sys, os; sys.path[:0] = [p for p in (os.getcwd(), os.path.join(os.getcwd(), 'namunalar')) if os.path.isdir(p)]; sys.argv = ['t']
from joy import *
try: from odamlar import ODAM
except ImportError: from p1 import ODAM
bpy.ops.wm.read_factory_settings(use_empty=True); m, O = inson(ODAM['erkak']); r = O['suyak']; r.location.z = -m['tag_z']; J = m['J']; TO = 66
sc, c = yuz.studiya(1280, 720, 40); sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = 144; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .4; sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 4; sc.view_settings.use_white_balance = True; sc.view_settings.white_balance_temperature = 5900; sc.cycles.denoising_prefilter = 'ACCURATE'
import mimik_v as MV, json
r.location.x, r.location.y = 8, -4; xy = r.location.copy(); D_ = json.load(open(next(p for p in ('mimika.json', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mimika.json')) if os.path.exists(p))))
turish(r, 1); N_ = MV.qoy(O, r, D_, 1, boshlash=4.2, bur=bur, sekin=.9)
for fr in range(1, N_ + 8, 6):                     # nafas va og'irlik
    p = r.pose.bones['pelvis']; p.location = p.bone.matrix_local.to_3x3().inverted() @ V((.06 * math.sin(fr / 21), 0, -.012 + .010 * math.sin(fr / 10))); p.keyframe_insert('location', frame=fr); bur(r, 'spine_03', .9 * math.sin(fr / 10), 0, 1.2 * math.sin(fr / 33), fr); bur(r, 'spine_01', 0, .8 * math.sin(fr / 21), 0, fr)
[bpy.data.objects.remove(l) for l in list(sc.objects) if l.type == 'LIGHT']; mehmonxona(sc)
z = m['koz'][1][0][2] - m['tag_z']; Y = xy.y; X = xy.x; sc.view_settings.exposure = .05
l = bpy.data.lights.new('yuz', 'AREA'); l.size = 9; l.energy = 700; l.color = (1, .93, .84); q = bpy.data.objects.new('yuz', l); q.location = (X - 13, Y - 15, z + 5); q.rotation_euler = (V((X, Y, z - 1)) - q.location).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(q)
l = bpy.data.lights.new('soch', 'AREA'); l.size = 5; l.energy = 1500; l.color = (1, .95, .88); q = bpy.data.objects.new('soch', l); q.location = (X + 7, Y + 9, z + 8); q.rotation_euler = (V((X, Y, z + .8)) - q.location).to_track_quat('-Z', 'Y').to_euler(); q.visible_camera = False; sc.collection.objects.link(q)
def kam(f, p, n, ln):
    c.location = p; c.rotation_euler = (V(n) - V(p)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = ln; [c.keyframe_insert(q, frame=f) for q in ('location', 'rotation_euler')]; c.data.keyframe_insert('lens', frame=f); c.data.dof.focus_distance = (V((X, Y - .9, z)) - V(p)).length; c.data.dof.keyframe_insert('focus_distance', frame=f)
c.data.dof.use_dof = True; c.data.dof.aperture_fstop = .9; c.data.clip_end = 3000; 
kam(1, (X + 1.6, Y - 16.5, z + .1), (X - .9, Y, z - .62), 60); kam(N_, (X + 1.0, Y - 13.5, z + .05), (X - .7, Y, z - .40), 60)
sc.frame_end = N_; sc.frame_set(1)
