"""Mehmonxona: erkak yurib keladi, to'xtaydi, salom beradi. Tezligi 1.25x"""
import sys, os; sys.path[:0] = [p for p in (os.getcwd(), os.path.join(os.getcwd(), 'namunalar')) if os.path.isdir(p)]; sys.argv = ['t']
from joy import *
try: from odamlar import ODAM
except ImportError: from p1 import ODAM
bpy.ops.wm.read_factory_settings(use_empty=True); m, O = inson(ODAM['erkak']); r = O['suyak']; r.location.z = -m['tag_z']; J = m['J']; TO = 66
sc, c = yuz.studiya(1280, 720, 40); sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = 144; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .4; sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 4; sc.view_settings.use_white_balance = True; sc.view_settings.white_balance_temperature = 5900; sc.cycles.denoising_prefilter = 'ACCURATE'
yurish(r, m, 1, 3, joy=(8, 13), yon=0., kuch=.92, tugash=TO); f1 = TO + 1
for f in range(0, TO + 1):
    for n, fz in (('l', 0), ('r', 12)): sw = math.cos(2 * PI * ((f + fz) % 24 - 1.5) / 24); qol_osma(r, n, 2 + 19 * sw, 1 + f, .965 - .055 * max(0, -sw), .15, .30)
xy = r.location.copy()
def tur(f, egil=0, bosh=0):
    turish(r, f)
    for n in ('l', 'r'): bur(r, 'calf_' + n, 0, 0, 0, f); bur(r, 'ball_' + n, 0, 0, 0, f)
    for b, x in (('pelvis', 0), ('spine_01', egil * .4), ('spine_02', egil * .35), ('spine_03', egil * .25), ('neck_01', bosh * .4), ('head', bosh * .6)): bur(r, b, x, 0, 0, f)
    p = r.pose.bones['pelvis']; p.location = (0, 0, 0); p.keyframe_insert('location', frame=f)
tur(f1 + 9); tur(f1 + 13)
kx = V((-.10, J['spine-1'][1] if 'spine-1' in J else -.6, 0)); ch = m['B'][:13380]; zc = m['yelka'][2] - .95; old = ch[(np.abs(ch[:, 0] - .35) < .25) & (np.abs(ch[:, 2] - zc) < .2)][:, 1].min()
for f, e, b in ((f1 + 26, 7, 3), (f1 + 40, 7, 4), (f1 + 52, 1, -1), (f1 + 77, 0, 0)):
    tur(f, e, b); f < f1 + 77 and qol(r, 'r', (-.42, old - .20, zc - .05), ((1, .12, .28), (0, 1, 0)), f)
mk = dict(kulgi=.15, qara_x=-.12)
for f, k in ((1, mk), (24, mk), (27, dict(mk, koz_yum_L=1, koz_yum_R=1)), (30, mk), (60, mk), (76, dict(kulgi=.6)), (80, dict(kulgi=.55, koz_yum_L=1, koz_yum_R=1)), (84, dict(kulgi=.6, qosh_kotar=.35)), (92, dict(kulgi=.5, ogiz_och=.35)), (95, dict(kulgi=.45, ogiz_och=.10)), (98, dict(kulgi=.4, ogiz_och=.32)), (101, dict(kulgi=.35, ogiz_O=.45)), (104, dict(kulgi=.45, ogiz_och=.08)), (107, dict(kulgi=.45, ogiz_och=.36)), (110, dict(kulgi=.5, ogiz_och=.06)), (113, dict(kulgi=.4, ogiz_O=.4)), (117, dict(kulgi=.65, ogiz_och=.05)), (124, dict(kulgi=.8, koz_yum_L=.1, koz_yum_R=.1)), (128, dict(kulgi=.8, koz_yum_L=1, koz_yum_R=1)), (132, dict(kulgi=.75)), (144, dict(kulgi=.7))): mimk(O, f, **{**dict(qara_x=-.12 if f < 70 else -.34, qara_z=0 if f != 100 else .1), **k})
# jonli harakat: nafas, og'irlik, boshning mayda siljishi (mavjud kalitlar ustiga shovqin)
for fr in range(f1 + 9, 145, 6):
    p = r.pose.bones['pelvis']; q = sm(np.clip((fr - f1 - 9) / 12, 0, 1)); p.location = p.bone.matrix_local.to_3x3().inverted() @ V((.05 * math.sin(fr / 17), 0, -.012 + .010 * math.sin(fr / 9))) * float(q); p.keyframe_insert('location', frame=fr)
[bpy.data.objects.remove(l) for l in list(sc.objects) if l.type == 'LIGHT']; mehmonxona(sc)
z = m['koz'][1][0][2] - m['tag_z']; Y = xy.y; X = xy.x; sc.view_settings.exposure = .05
l = bpy.data.lights.new('yuz', 'AREA'); l.size = 9; l.energy = 700; l.color = (1, .93, .84); q = bpy.data.objects.new('yuz', l); q.location = (X - 13, Y - 15, z + 5); q.rotation_euler = (V((X, Y, z - 1)) - q.location).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(q)
l = bpy.data.lights.new('soch', 'AREA'); l.size = 5; l.energy = 1500; l.color = (1, .95, .88); q = bpy.data.objects.new('soch', l); q.location = (X + 7, Y + 9, z + 8); q.rotation_euler = (V((X, Y, z + .8)) - q.location).to_track_quat('-Z', 'Y').to_euler(); q.visible_camera = False; sc.collection.objects.link(q)
def kam(f, p, n, ln):
    c.location = p; c.rotation_euler = (V(n) - V(p)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = ln; [c.keyframe_insert(q, frame=f) for q in ('location', 'rotation_euler')]; c.data.keyframe_insert('lens', frame=f); c.data.dof.focus_distance = (V((X, Y, z)) - V(p)).length if f > 1 else (V((8, 13, z)) - V(p)).length; c.data.dof.keyframe_insert('focus_distance', frame=f)
c.data.dof.use_dof = True; c.data.dof.aperture_fstop = .40; c.data.clip_end = 3000; f2 = f1 + 24
kam(1, (4, Y - 27, z * .80), (2, 6, z * .56), 34); kam(f1, (6, Y - 23, z * .90), (X - 2, Y, z * .74), 38); kam(f2, (6.5, Y - 17.5, z * .97), (X - .8, Y, z * .90), 46); kam(144, (6.2, Y - 15.5, z * .98), (X - .6, Y, z * .925), 48)
tezlat(.8); sc.frame_end = 116; sc.frame_set(1)
