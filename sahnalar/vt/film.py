"""Film usullari (mromidev/claude-blender-skills, MIT, asosida, istalgan sahna uchun qayta yozilgan).

import film as F
F.gil_yigilish(obyektlar, kamera, boshi=1, oxiri=100)   # oq gil: sahna osmondan bo'lak-bo'lak tushib yig'iladi
F.qol_kamera(kamera, kuch=1.)                           # qo'lda ushlangandek yengil titrash
F.gildirak(gildiraklar, mashina, radius)                # g'ildirak yurgan masofaga qarab aylanadi
F.uchish(obyekt, kadrlar)                               # uchayotgan narsa tezlanish va burilishga qarab og'adi
"""
import math, random
import bpy
from mathutils import Matrix, Vector


def egri(o):
    from bpy_extras import anim_utils
    ad = o.animation_data
    b = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot) if ad and ad.action else None
    return list(b.fcurves) if b else []


def gil(vl=None):
    m = bpy.data.materials.get("GIL") or bpy.data.materials.new("GIL")
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (.8, .8, .8, 1); b.inputs["Roughness"].default_value = .55
    (vl or bpy.context.view_layer).material_override = m
    return m


def gil_yigilish(obs, kamera, boshi=1, oxiri=100, balandlik=None, davom=11, oq=True, sid=3):
    """Kameraga yaqinidan boshlab navbat bilan tushadi. Sahna nusxasida ishlatiladi: kalitlar ustiga qo'shiladi."""
    r = random.Random(sid)
    if oq: gil()
    bpy.context.view_layer.update()
    k = kamera.matrix_world.translation
    obs = sorted((o for o in obs if o.parent is None), key=lambda o: (o.matrix_world.translation - k).length)
    n = max(1, len(obs) - 1); son = []
    for i, o in enumerate(obs):
        a = max(boshi + 1, round(boshi + 1 + (oxiri - davom - 4 - boshi) * (i / n) ** .85 + r.uniform(-1.5, 1.5)))
        h = balandlik or max(6, 2.5 * max(o.dimensions)); L = o.location.copy(); chuk = .006 * h
        for x in [o, *o.children_recursive]:
            x.hide_render = True; x.keyframe_insert("hide_render", frame=boshi)
            x.hide_render = False; x.keyframe_insert("hide_render", frame=a)
        for dz, f in ((h, a), (-chuk, a + davom), (0, a + davom + 3)):
            o.location = L + Vector((0, 0, dz)); o.keyframe_insert("location", index=2, frame=f)
        for fc in egri(o):
            if fc.data_path == "location" and fc.array_index == 2:
                p = {round(q.co.x): q for q in fc.keyframe_points}
                p[a].interpolation = "QUAD"; p[a].easing = "EASE_IN"
                p[a + davom].interpolation = "SINE"; p[a + davom].easing = "EASE_OUT"
        son.append((o.name, a))
    return son


def qol_kamera(kam, kuch=1., sid=0):
    """delta_* ga sinuslar yig'indisi driver bilan: kadr mustaqil, 8 mashinada ham bir xil. Asosiy harakatga tegmaydi."""
    r = random.Random(sid); fps = bpy.context.scene.render.fps
    for yol, amp in (("delta_rotation_euler", .0032), ("delta_location", .006)):
        for ax in range(3):
            kam.driver_remove(yol, ax)
            d = kam.driver_add(yol, ax).driver; d.type = "SCRIPTED"
            d.expression = "+".join(f"{amp*kuch*w:.6f}*sin(frame*{2*math.pi*hz*r.uniform(.85,1.15)/fps:.6f}+{r.uniform(0,6.28):.4f})"
                                    for hz, w in ((.35, 1), (.9, .55), (2.1, .22), (4.7, .07)))


def gildirak(gild, mashina, radius, kadrlar=None, oq=0):
    """Mashina bosib o'tgan yo'l / radius = burilish. oq: g'ildirakning aylanish o'qi (0 = X)."""
    sc = bpy.context.scene; a, b = kadrlar or (sc.frame_start, sc.frame_end)
    bur, old = 0., None
    asos = {g: g.rotation_euler[oq] for g in gild}
    for f in range(a, b + 1):
        sc.frame_set(f); p = mashina.matrix_world.translation.copy()
        if old is not None:
            v = p - old; oldi = -(mashina.matrix_world.to_3x3() @ Vector((0, 1, 0)))
            bur += v.length / radius * (1 if v.dot(oldi) >= 0 else -1)
        old = p
        for g in gild:
            g.rotation_euler[oq] = asos[g] + bur; g.keyframe_insert("rotation_euler", index=oq, frame=f)
    return bur


def uchish(o, kadrlar=None, g=9.81, yumshoq=4):
    """Dron yoki qush: tik o'q = tezlanish + og'irlik kuchi, burni tezlik yo'nalishida (-Y old tomon)."""
    sc = bpy.context.scene; a, b = kadrlar or (sc.frame_start, sc.frame_end); fps = sc.render.fps
    P = []
    for f in range(a, b + 1): sc.frame_set(f); P.append(o.matrix_world.translation.copy())
    n = len(P); at = lambda i: P[min(n - 1, max(0, i))]; s = yumshoq
    o.rotation_mode = "QUATERNION"; q0 = None
    for i in range(n):
        v = (at(i + s) - at(i - s)) * fps / (2 * s); w = (at(i + s) - 2 * at(i) + at(i - s)) * (fps / s) ** 2
        z = (w + Vector((0, 0, g))).normalized()
        old = v - z * v.dot(z)
        if old.length < 1e-3: old = q0 @ Vector((0, -1, 0)) if q0 else Vector((0, -1, 0))
        y = -(old - z * old.dot(z)).normalized(); x = y.cross(z).normalized()
        q = Matrix((x, y, z)).transposed().to_quaternion()
        if q0 and q.dot(q0) < 0: q.negate()
        o.rotation_quaternion = q; o.keyframe_insert("rotation_quaternion", frame=a + i); q0 = q
