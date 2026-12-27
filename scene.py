"""Erkak yurib keladi, to'xtaydi, qo'lini ko'ksiga qo'yib salom beradi"""
import sys, os; sys.path[:0] = [p for p in (os.getcwd(), os.path.join(os.getcwd(), 'namunalar')) if os.path.isdir(p)]; sys.argv = ['t']
from inson import *
try: from odamlar import ODAM
except ImportError: from p1 import ODAM
bpy.ops.wm.read_factory_settings(use_empty=True); m, O = inson(ODAM['erkak']); r = O['suyak']; r.location.z = -m['tag_z']; J = m['J']; TO = 66
sc, c = yuz.studiya(1280, 720, 40); sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = 144; sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .4; sifat.yorug(sc, 'courtyard', .42, 120); sc.view_settings.use_white_balance = True; sc.view_settings.white_balance_temperature = 5900; sc.cycles.denoising_prefilter = 'ACCURATE'
yurish(r, m, 1, 3, joy=(0, 0), yon=0., kuch=.92, tugash=TO); f1 = TO + 1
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
# yer: beton plita, choklari bilan
pm, t, Bp = yangi('yer'); N = t.nodes.new; L = t.links.new; tc = N('ShaderNodeTexCoord').outputs['Object']; br = N('ShaderNodeTexBrick'); br.offset = .5; br.inputs['Scale'].default_value = 1.; br.inputs['Brick Width'].default_value = 6; br.inputs['Row Height'].default_value = 6; br.inputs['Mortar Size'].default_value = .035; br.inputs['Color1'].default_value = (.36, .30, .24, 1); br.inputs['Color2'].default_value = (.29, .245, .20, 1); br.inputs['Mortar'].default_value = (.07, .06, .05, 1); L(tc, br.inputs['Vector']); no = N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 1.6; no.inputs['Detail'].default_value = 12; no.inputs['Roughness'].default_value = .68; L(tc, no.inputs['Vector']); mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'OVERLAY'; mx.inputs[0].default_value = .75; L(br.outputs[0], mx.inputs[6]); L(no.outputs[0], mx.inputs[7]); L(mx.outputs[2], Bp.inputs['Base Color']); Bp.inputs['Roughness'].default_value = .82; sifat._bump(t, Bp, [(no.outputs[0], .4, .08), (br.outputs[1], -.6, .05)], tc)
bpy.ops.mesh.primitive_plane_add(size=900); bpy.context.object.data.materials.append(pm)
z = m['koz'][1][0][2] - m['tag_z']; Y = xy.y
for l in sc.objects:
    if l.type == 'LIGHT':
        k = l.name.split('.')[0]; l.location = V(l.location) * 5 + V((0, Y * .75, z)); l.data.size = 5 if k == 'asosiy' else 9; l.data.energy = {'asosiy': 5200, 'toldiruvchi': 160, 'kontur': 3400}[k]; l.data.color = {'asosiy': (1, .94, .86), 'toldiruvchi': (.88, .93, 1), 'kontur': (1, .92, .82)}[k]
def kam(f, p, n, ln):
    c.location = p; c.rotation_euler = (V(n) - V(p)).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = ln; [c.keyframe_insert(q, frame=f) for q in ('location', 'rotation_euler')]; c.data.keyframe_insert('lens', frame=f); c.data.dof.focus_distance = (V((0, r.location.y, z)) - V(p)).length if f > 1 else (V((0, 0, z)) - V(p)).length; c.data.dof.keyframe_insert('focus_distance', frame=f)
c.data.dof.use_dof = True; c.data.dof.aperture_fstop = .45
kam(1, (7, Y - 40, z * .72), (0, -4, z * .56), 52); kam(f1, (5, Y - 32, z * .86), (0, Y, z * .72), 48); kam(f1 + 24, (3.5, Y - 21, z * .97), (0, Y, z * .90), 55); kam(144, (3, Y - 19, z * .98), (0, Y, z * .92), 60)
sc.frame_set(1)
# yangi koʻrinish: tolali soch
