"""Yurish namunasi: bola yurib keladi, to'xtaydi, qo'l silkiydi"""
import sys, os, math; sys.path.insert(0, os.getcwd())
import bpy, yuz, tana
from mathutils import Vector as V
bpy.ops.wm.read_factory_settings(use_empty=True)
O = tana.odam(); r = O['skelet']; tana.hovli(); sc, c = tana.kunduz(1280, 720, 24); sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = 156
yu, tu, sa = tana.yurish(r), tana.turish(r), tana.salom(r)
tana.ulash(r, [(yu, 1, 3, 0, 0), (tu, 68, 3, 10, 0), (sa, 82, 1, 5, 5)])
bur = math.radians(-24); yon = V((math.sin(bur), -math.cos(bur), 0)); v = 2 * tana.S / 12; oxir = V((0, -.5, 0))
def joy(f, d, b):
    r.location = oxir - yon * d; r.rotation_euler[2] = b; r.keyframe_insert('location', frame=f); r.keyframe_insert('rotation_euler', frame=f)
joy(1, v * 72, bur); joy(69, v * 4, bur); joy(77, 0, bur * .45); joy(86, 0, .0)
for l in r.animation_data.action.layers if r.animation_data.action else []:
    for st in l.strips:
        for cb in st.channelbags:
            for fc in cb.fcurves:
                for k in fc.keyframe_points[:1]: k.interpolation = 'LINEAR'
n = dict(kulgi=.35, koz_yum=.05)
for f, k in [(1, n), (30, n), (33, dict(n, koz_yum=1)), (36, n), (40, dict(n, qara_x=-.8)), (46, dict(n, qara_x=-.8)), (50, dict(n, koz_yum=1)), (54, n), (76, n), (84, dict(kulgi=.9, qosh_kotar=.8, koz_yum=.05)), (90, dict(kulgi=.8, ogiz_och=.75, qosh_kotar=.8)), (95, dict(kulgi=.7, ogiz_och=.35, qosh_kotar=.6)), (100, dict(ogiz_O=.8, qosh_kotar=.6, kulgi=.2)), (106, dict(kulgi=1, koz_yum=.15, qosh_kotar=.3)), (122, dict(kulgi=1, koz_yum=.15, qosh_kotar=.3)), (125, dict(kulgi=1, koz_yum=1)), (128, dict(kulgi=1, koz_yum=.1)), (156, dict(kulgi=.8, koz_yum=.08))]: yuz.mimika(O, kadr=f, **k)
def kam(f, p, m, lens):
    c.location = p; c.rotation_euler = (V(m) - V(p)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = lens
    for q in ('location', 'rotation_euler'): c.keyframe_insert(q, frame=f)
    c.data.keyframe_insert('lens', frame=f)
kam(1, (2.6, -16, -2.9), (1.3, 3, -2.3), 42); kam(72, (1.0, -14.2, -2.5), (.1, -.5, -1.75), 44); kam(156, (.4, -12.6, -1.7), (0, -.5, -1.15), 48)
