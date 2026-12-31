"""Yo'lakda yurish: piyodalar, svetofor, mashinalar (sid=7)."""
import sys, os; sys.path[:0] = [os.getcwd(), '/home/claude/shahar']
from megapolis import *
KADR = [(3, 62, ((-2, -330, 78), (0, 60, 30)), ((4, -245, 66), (0, 160, 34)), 30), (7, 62, ((0, -300, 3.4), (0, 0, 14)), ((0, -190, 34), (6, 120, 44)), 26), (2, 62, ((46, -300, 96), (-30, 80, 38)), ((8, -255, 84), (10, 160, 42)), 32), (4, 62, ((0, -310, 120), (0, 60, 40)), ((0, -215, 58), (0, 160, 52)), 28)]
KADR = [(7, 120, (0, 0, 0), (0, 0, 0), 30)]; KADR[0] = (7, 120, ((0, 0, 2), (0, 1, 2)), ((0, 5, 2), (0, 6, 2)), 30)
bpy.ops.wm.read_factory_settings(use_empty=True); f = 1; sc = None; J = []
for i, (sid, n, a, b, lens) in enumerate(KADR): S = shahar(sid, joy=i * 26000.); J.append((S, f, n, a, b, lens, i * 26000.)); f += n
import piyoda
S = J[0][0]; be = next(b for a, b in S['KX'] if a < 0 < b); k1 = sorted(S['KY'], key=lambda q: abs(q[0] + 90))[0][1]; y0 = k1 + 12.5
J[0] = (S, 1, 120, ((be + 1.95, y0, 1.62), (be + 1.55, y0 + 14, 1.45)), ((be + 1.95, y0 + 4.6, 1.62), (be + 1.35, y0 + 19, 1.6)), 28, 0.)
sc, c = osmon(J[0][0], 1280, 720, 40); q = sc.objects['quyosh']; w = sc.world.node_tree; sky = next(n for n in w.nodes if n.type == 'TEX_SKY'); bg = w.nodes['Background']
def kal(o, yo, v, fr, ip='CONSTANT'): setattr(o, yo, v); o.keyframe_insert(yo, frame=fr)
for S, f0, n, a, b, lens, x in J:
    kech = S['kech']; R = S['R']; el = math.radians(5.5 if kech else 34); az = R.choice([-1, 1]) * R.uniform(1.0, 1.9); kal(sky, 'sun_elevation', el, f0); kal(sky, 'sun_rotation', az, f0); kal(bg.inputs[1], 'default_value', .16 if kech else .11, f0); kal(w.nodes['Ufq'].inputs[0], 'default_value', (*S['tuman'], 1), f0); kal(q.data, 'energy', 3.2 if kech else 4.4, f0); kal(q.data, 'color', (1, .60, .34) if kech else (1, .93, .82), f0); kal(q, 'rotation_euler', V((math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))).to_track_quat('Z', 'Y').to_euler(), f0); kal(c.data, 'lens', lens, f0)
    for k in range(n):
        t = k / (n - 1); p, m = [V(a[j]).lerp(V(b[j]), t) for j in (0, 1)]; kal(c, 'location', p + V((x, 0, 0)), f0 + k); kal(c, 'rotation_euler', (m - p).to_track_quat('-Z', 'Y').to_euler(), f0 + k)
for S, f0, n, a, b, lens, x in J:                       # avenyuda mashinalar bir xil tezlikda yuradi (9 m/s)
    for o in sc.objects:
        if o.get('yur') and abs(o.location.x - x) < 9000:
            y = o.location.y; k = o['yur']
            for fr in (f0, f0 + n): o.location.y = y + k * 9 * (fr - f0) / 24; o.keyframe_insert('location', index=1, frame=fr)
            for l in o.animation_data.action.layers:
                for st in l.strips:
                    for bg_ in st.channelbags:
                        for fc in bg_.fcurves: [setattr(kp, 'interpolation', 'LINEAR') for kp in fc.keyframe_points]
def egri(ad):
    A = ad.action
    for fc in ([x for l in A.layers for s in l.strips for b in s.channelbags for x in b.fcurves] if hasattr(A, 'layers') else A.fcurves):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
for o in (sky.id_data, q.data, q, c.data, c): o.animation_data and egri(o.animation_data)
sc.frame_start = 1; sc.frame_end = f - 1; sc.render.fps = 24; sc.render.use_motion_blur = False; sc.render.use_persistent_data = True; print('KADRLAR', f - 1)

PY = piyoda.Piyodalar(Mt, S, bpy.context.collection, y0 - 4, y0 + 110, zich=.42, sid=5)
for l in list(PY.L):                                    # kameraning oldidagi yo'l bo'sh qoladi
    if l[4] > 0 and l[2] > 0 and l[3] < y0 + 4.5: PY.ol(l)
for l in list(PY.L):                                    # kameraga 3 m dan yaqin keladigan kishi olinadi
    if l[2] > 0 and any((lambda q: abs(l[2] - q[0]) < 2.2 and -1. < l[3] + l[4] * l[7] * (g - 1) / 24 - q[1] < 3.)((be + 1.95, y0 + 4.6 * (g - 1) / 119)) for g in range(1, 121, 4)): PY.ol(l)
for o in list(sc.objects):                              # kadr oldini to'sadigan daraxt olinadi
    if o.type == 'MESH' and o.data.name.startswith('daraxt') and 0 < o.location.x - be < 5 and y0 - 1 < o.location.y < y0 + 9: bpy.data.objects.remove(o)
def yur_(s_, *a, PY=PY): PY.kadr(s_.frame_current)
bpy.app.handlers.frame_change_pre.append(yur_); sc.render.use_persistent_data = False; sc.view_settings.exposure += 1.3; print('PIYODA', len(PY.L))
