import bpy, math, sys, os
from mathutils import Vector
FULL = os.environ.get("MODE") == "full"
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(name, col, rough=0.75, metal=0.0, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*col, 1)
        b.inputs["Emission Strength"].default_value = emit
    return m
white = mat("white", (.97, .95, .90), .95, 0, .09); black = mat("black", (.012, .011, .012), .9)
navy = mat("navy", (.022, .032, .085)); orange = mat("orange", (.85, .17, .005), .5)
grey = mat("reflect", (.55, .57, .6), .3, .5); sweater = mat("sweater", (.008, .008, .01), .95)
pants = mat("pants", (.115, .07, .035)); boot = mat("boot", (.014, .012, .011), .55)
sole = mat("sole", (.05, .045, .04)); iris = mat("iris", (.18, .35, .5), .2); gold = mat("gold", (.5, .35, .08), .35, 1)

def weave(m, scale, strength, dark=.6):
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); no = nt.nodes.new("ShaderNodeTexNoise")
    no.inputs["Scale"].default_value = scale; no.inputs["Detail"].default_value = 8
    bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = strength; bp.inputs["Distance"].default_value = .03
    nt.links.new(tc.outputs["Object"], no.inputs["Vector"]); nt.links.new(no.outputs["Fac"], bp.inputs["Height"])
    nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 4; n2.inputs["Detail"].default_value = 6
    nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
    rm = nt.nodes.new("ShaderNodeValToRGB"); col = tuple(b.inputs["Base Color"].default_value)
    rm.color_ramp.elements[0].position = .35; rm.color_ramp.elements[0].color = (col[0]*dark, col[1]*dark, col[2]*dark, 1)
    rm.color_ramp.elements[1].position = .65; rm.color_ramp.elements[1].color = col
    nt.links.new(n2.outputs["Fac"], rm.inputs["Fac"]); nt.links.new(rm.outputs["Color"], b.inputs["Base Color"])
for _m, _s, _k in ((navy, 55, .5), (pants, 45, .6), (orange, 40, .4), (boot, 30, .35), (sweater, 70, .8)): weave(_m, _s, _k)

parts = []
def done(o, m, smooth=True):
    o.data.materials.append(m)
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    parts.append(o); return o

def ball(loc, scale, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=24, location=loc, rotation=rot)
    o = bpy.context.object; o.scale = scale
    return done(o, m)

def box(loc, size, m, bevel=.05, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    md = o.modifiers.new("b", "BEVEL"); md.width = bevel; md.segments = 3
    return done(o, m)

def tube(a, b, r0, r1, m, caps=True):
    a, b = Vector(a), Vector(b); d = b - a
    bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=r0, radius2=r1, depth=d.length,
                                    location=(a + b) / 2, end_fill_type='NGON')
    o = bpy.context.object; o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = d.to_track_quat('Z', 'Y')
    done(o, m)
    if caps: ball(a, (r0,) * 3, m); ball(b, (r1,) * 3, m)
    return o

def ring(loc, r, th, m, sy=.85):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=th, location=loc, major_segments=64)
    o = bpy.context.object; o.scale = (1, sy, 1)
    return done(o, m)

def pivot(name, loc, parent=None):
    e = bpy.data.objects.new(name, None); sc.collection.objects.link(e); e.location = loc
    if parent:
        bpy.context.view_layer.update()
        e.parent = parent; e.matrix_parent_inverse = parent.matrix_world.inverted()
    return e

def fuzz(o, count, length, children, tag):
    vg = o.vertex_groups.new(name="d")
    for v in o.data.vertices:
        c = o.matrix_world @ v.co; w = 1.0
        if tag == "head":
            for e in ((-.215, -.55, 3.355), (.215, -.55, 3.355)):
                w = min(w, max(0, min(1, ((c - Vector(e)).length - .085) / .05)))
            if (c - Vector((0, -.68, 3.17))).length < .15: w = 0
            if c.z > 3.72: w = 0
        vg.add([v.index], w, 'REPLACE')
    o.modifiers.new("fur", 'PARTICLE_SYSTEM')
    ps = o.particle_systems[-1]; st = ps.settings; st.type = 'HAIR'
    st.count = count; st.hair_length = length; st.child_type = 'INTERPOLATED'
    st.rendered_child_count = children; st.child_percent = 2
    st.roughness_2 = .012; st.roughness_endpoint = .008; st.clump_factor = .25
    st.root_radius = 1.0; st.tip_radius = 0.05; st.radius_scale = .0045
    ps.vertex_group_density = "d"

def fuse(start):
    for m in (white, black, navy, pants, boot):
        group = [o for o in parts[start:] if o.data.materials[0] == m and not o.modifiers
                 and "Torus" not in o.name and max(o.dimensions) > .17]
        if not group: continue
        bpy.ops.object.select_all(action='DESELECT')
        for o in group: o.select_set(True)
        bpy.context.view_layer.objects.active = group[0]
        for o in group[1:]: parts.remove(o)
        if len(group) > 1: bpy.ops.object.join()
        o = group[0]
        md = o.modifiers.new("r", 'REMESH'); md.mode = 'VOXEL'; md.voxel_size = .02; md.use_smooth_shade = True
        bpy.ops.object.modifier_apply(modifier="r")
        sm = o.modifiers.new("s", 'SMOOTH'); sm.factor = .6; sm.iterations = 4
        bpy.ops.object.modifier_apply(modifier="s")
        bpy.context.view_layer.update()
        big = max(o.dimensions)
        if m == white and big > .6: fuzz(o, 6000, .06, 14, "head")
        elif m == white: fuzz(o, 1500, .04, 12, "muz")
        elif m == black and .3 < big < 1.3 and o.location.z > 1: fuzz(o, 1800, .028 if big < .5 else .04, 12, "head")

def attach(p, start):
    bpy.context.view_layer.update()
    fuse(start)
    bpy.context.view_layer.update()
    for o in parts[start:]:
        o.parent = p; o.matrix_parent_inverse = p.matrix_world.inverted()

root = pivot("Pandavoy", (0, 0, 0))
hips = pivot("hips", (0, 0, 1.45), root)
chest = pivot("chest", (0, 0, 1.65), hips)
head = pivot("head", (0, 0, 2.85), chest)

n = len(parts)   # tos
ball((0, 0, 1.47), (.66, .47, .36), pants)
ring((0, 0, 1.66), .63, .065, black, .74); box((0, -.49, 1.66), (.2, .05, .15), gold, .02)
attach(hips, n)

n = len(parts)   # ko'krak va kurtka
ball((0, 0, 2.22), (.80, .53, .74), navy)
tube((0, 0, 1.76), (0, 0, 2.2), .68 , .80, navy, False) if False else None
ball((0, -.19, 2.17), (.40, .37, .66), sweater)          # qora sviter
for s in (-1, 1):
    ball((s * .48, -.02, 2.66), (.40, .42, .24), orange, (0, s * math.radians(22), 0))  # to'q sariq yelka
    box((s * .48, -.485, 2.40), (.42, .06, .085), grey, .02, (0, s * math.radians(8), s * math.radians(17)))
    box((s * .33, -.535, 2.20), (.07, .05, .95), navy, .02, (0, s * math.radians(-6), 0))  # zamok cheti
    box((s * .52, -.455, 1.98), (.04, .05, .3), orange, .012, (0, s * math.radians(25), s * math.radians(25)))
    box((s * .25, -.45, 2.77), (.34, .09, .14), navy, .04, (math.radians(10), s * math.radians(-32), 0))  # yoqa
    for z in (2.45, 2.15, 1.85):
        if s > 0: ball((.335, -.57, z), (.028, .02, .028), grey)
attach(chest, n)

n = len(parts)   # bosh
ball((0, -.02, 3.30), (.62, .53, .53), white)
for s in (-1, 1):
    ball((s * .30, -.10, 3.12), (.34, .36, .29), white)             # yonoq
    ball((s * .50, .02, 3.74), (.20, .14, .20), black)              # quloq
    ball((s * .255, -.485, 3.34), (.185, .075, .125), black, (0, s * math.radians(28), 0))  # ko'z dog'i
    ball((s * .215, -.555, 3.355), (.062, .035, .055), white)
    ball((s * .208, -.585, 3.353), (.038, .022, .038), iris)
    ball((s * .206, -.603, 3.353), (.018, .012, .018), black)
    ball((s * .192, -.615, 3.372), (.009, .006, .009), white)
    box((s * .245, -.575, 3.455), (.26, .07, .065), black, .025, (0, s * math.radians(-20), 0))  # qosh
ball((0, -.49, 3.12), (.29, .20, .19), white)
ball((0, -.68, 3.19), (.115, .07, .072), black)
box((0, -.686, 3.09), (.022, .02, .09), black, .006)
for s in (-1, 1): box((s * .066, -.672, 3.035), (.135, .02, .022), black, .006, (0, s * math.radians(-12), 0))
# kaska
bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24, location=(0, 0, 3.66))
h = bpy.context.object
import bmesh
bm = bmesh.new(); bm.from_mesh(h.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -.02], context='VERTS'); bm.to_mesh(h.data); bm.free()
h.scale = (.52, .52, .40); done(h, orange)
ring((0, -.03, 3.66), .545, .035, orange, 1.02); ball((0, -.45, 3.66), (.36, .22, .035), orange)
box((0, 0, 4.02), (.13, .72, .10), orange, .045)
attach(head, n)

arms, legs = [], []
for s, tag in ((-1, "L"), (1, "R")):
    sh = pivot("shoulder" + tag, (s * .72, 0, 2.58), chest)
    n = len(parts)
    tube((s * .72, 0, 2.58), (s * 1.02, 0, 1.98), .29, .23, navy)
    ball((s * .74, 0, 2.66), (.31, .33, .24), orange, (0, s * math.radians(40), 0))
    attach(sh, n)
    el = pivot("elbow" + tag, (s * 1.02, 0, 1.98), sh)
    n = len(parts)
    tube((s * 1.02, 0, 1.98), (s * 1.12, -.04, 1.45), .235, .21, navy)
    tube((s * 1.083, -.025, 1.64), (s * 1.105, -.035, 1.53), .236, .228, grey, False)
    ball((s * 1.14, -.05, 1.27), (.23, .24, .24), black)
    ball((s * 1.00, -.19, 1.31), (.09, .09, .13), black)
    attach(el, n)
    hp = pivot("hip" + tag, (s * .34, 0, 1.42), hips)
    n = len(parts)
    tube((s * .34, 0, 1.42), (s * .46, 0, .88), .33, .27, pants)
    box((s * .70, -.02, 1.02), (.15, .32, .34), pants, .05, (0, s * math.radians(-10), 0))
    attach(hp, n)
    kn = pivot("knee" + tag, (s * .46, 0, .88), hp)
    n = len(parts)
    tube((s * .46, 0, .88), (s * .52, 0, .44), .27, .24, pants)
    tube((s * .52, 0, .46), (s * .53, 0, .22), .24, .25, boot)
    ball((s * .54, -.14, .20), (.27, .43, .17), boot)
    box((s * .54, -.14, .065), (.55, .86, .11), sole, .05)
    for z in (.30, .37, .44): box((s * .525, -.245, z), (.2, .03, .022), grey, .008)
    attach(kn, n)
    arms.append((s, sh, el)); legs.append((s, hp, kn))

# ---------- harakat ----------
FPS, DUR = 24, 9.0
sc.frame_start, sc.frame_end, sc.render.fps = 1, int(FPS * DUR), FPS
def keys(t, K):
    if t <= K[0][0]: return K[0][1]
    for (a, va), (b, vb) in zip(K, K[1:]):
        if t < b:
            u = (t - a) / (b - a); u = u * u * (3 - 2 * u); return va + (vb - va) * u
    return K[-1][1]
R = math.radians
for f in range(1, sc.frame_end + 1):
    t = (f - 1) / FPS; walk = t < 2.5
    ph = t * math.pi * 2.1
    jump = .85 * math.sin(math.pi * (t - 5.55) / .8) if 5.55 < t < 6.35 else 0
    squat = keys(t, [(5.1, 0), (5.45, .22), (5.6, 0), (6.3, 0), (6.45, .2), (6.75, 0)])
    root.location = (0, keys(t, [(0, 4.5), (2.5, 0)]), jump)
    root.rotation_euler = (0, 0, keys(t, [(6.9, 0), (8.6, 2 * math.pi)]))
    hips.location.z = 0
    hips.location = (0, 0, 1.45 - squat + (.07 * abs(math.sin(ph)) if walk else .012 * math.sin(t * 2.5)))
    # pivot joylashuvi ota-onaga nisbatan saqlanadi
    head.rotation_euler = (R(keys(t, [(4.9, 0), (5.3, -10), (6.8, 0)])), 0, R(6 * math.sin(t * 1.7)) if 2.6 < t < 4.6 else 0)
    chest.rotation_euler = (0, R(3 * math.sin(ph)) if walk else 0, R(6 * math.sin(ph)) if walk else 0)
    for (s, sh, el), (_, hp, kn) in zip(arms, legs):
        swing = math.sin(ph + (0 if s < 0 else math.pi)) if walk else 0
        up = keys(t, [(4.9, 0), (5.35, 125), (6.5, 125), (6.9, 0)])
        wave = keys(t, [(2.6, 0), (3.05, 1), (4.55, 1), (4.95, 0)]) if s > 0 else 0
        out = up + 118 * wave
        sh.rotation_euler = (R(-32 * swing), R(-s * out), 0)
        bend = keys(t, [(4.9, 0), (5.35, 35), (6.5, 35), (6.9, 0)]) + wave * (45 + 28 * math.sin((t - 3) * math.pi * 3))
        el.rotation_euler = (R(-22 * max(0, swing)), R(-s * bend), 0)
        step = max(0, -swing)
        tuck = 1 if jump > 0 else 0
        hp.rotation_euler = (R(-30 * swing if walk else -squat * 120 - 28 * jump * tuck), R(-s * 10 * min(jump, .6)), 0)
        kn.rotation_euler = (R(55 * step if walk else squat * 210 + 60 * jump), 0, 0)
    for o in [root, head, chest] + [x for a in arms for x in a[1:]] + [x for a in legs for x in a[1:]]:
        o.keyframe_insert("rotation_euler", frame=f)
    root.keyframe_insert("location", frame=f); hips.keyframe_insert("location", frame=f)

# ---------- eksport ----------
os.makedirs("out", exist_ok=True)
if FULL:
    bpy.ops.export_scene.gltf(filepath="out/pandavoy.glb", export_format='GLB', export_apply=True,
                              export_animations=True, export_animation_mode='SCENE',
                              export_lights=False, export_cameras=False)
parts.clear()

# ---------- sahna ----------
def scenery(o_loc, size, m, bevel=.03): return box(o_loc, size, m, bevel)
snow = mat("snow", (.62, .68, .8), .9); concrete = mat("concrete", (.07, .075, .09))
warm = mat("warm", (1.0, .55, .15), .5, 0, 3.0); flake = mat("flake", (.85, .9, 1), 1, 0, .7)
box((0, 5, -.12), (60, 60, .2), snow)
for x in (-6, -3.6, -1.2, 1.2, 3.6, 6):
    box((x, 9, 3.0), (.28, .28, 6.0), concrete)
for z in (1.6, 3.4, 5.2):
    box((0, 9, z), (12.6, 1.2, .22), concrete)
for x, z in ((-4.8, 2.3), (0, 4.1), (4.8, 2.3)): ball((x, 8.6, z), (.13, .13, .13), warm)
import random as _r; _r.seed(11)
dim = mat("win", (1.0, .6, .22), .5, 0, 1.4); wall = mat("wall", (.03, .04, .07)); yel = mat("crane", (.5, .3, .02), .5)
for bx, bz, bw in ((-7.5, 7.5, 4), (-2.6, 5.5, 3.4), (2.4, 8.5, 3.8), (7.6, 6.2, 4)):
    box((bx, 17, bz/2), (bw, 1, bz), wall)
    for i in range(int(bw/.7)):
        for j in range(int(bz/.9)):
            if _r.random() < .3: box((bx - bw/2 + .5 + i*.7, 16.45, .7 + j*.9), (.3, .05, .45), dim, .01)
box((5.2, 12, 4.5), (.22, .22, 9), yel); box((2.4, 12, 8.6), (7, .18, .22), yel); box((2.0, 12, 7.5), (.03, .03, 2.2), concrete, .005)
import random
random.seed(2)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1)
base = bpy.context.object; base.data.materials.append(flake); mesh = base.data
bpy.data.objects.remove(base)
for i in range(260):
    o = bpy.data.objects.new("s", mesh); sc.collection.objects.link(o)
    r = random.uniform(.008, .022); o.scale = (r, r, r)
    x, y, z, v = random.uniform(-5, 5), random.uniform(-3, 8), random.uniform(0, 7), random.uniform(.5, 1.2)
    for f in range(1, sc.frame_end + 1, 2):
        o.location = (x + .15 * math.sin(f / 20 + i), y, (z - v * f / FPS) % 7); o.keyframe_insert("location", frame=f)

w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True
bg = w.node_tree.nodes["Background"]; bg.inputs[0].default_value = (.010, .016, .045, 1); bg.inputs[1].default_value = 1.0
def area(loc, energy, size, col, target=(0, 0, 2.2)):
    l = bpy.data.lights.new("a", 'AREA'); l.energy = energy; l.size = size; l.color = col
    o = bpy.data.objects.new("a", l); sc.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - o.location).to_track_quat('-Z', 'Y').to_euler()
area((-4, -5, 6), 520, 3, (1, .9, .78))
area((5, -4, 2.5), 180, 4, (.6, .72, 1))
area((3, 3, 5), 420, 2, (1, .55, .25))
area((0, 2, 9), 500, 8, (.55, .68, 1), (0, 6, 0))
cam = bpy.data.cameras.new("c"); cam.lens = 62
c = bpy.data.objects.new("c", cam); sc.collection.objects.link(c); sc.camera = c
c.location = (0, -11.8, 2.7); cam.dof.use_dof = True; cam.dof.focus_distance = 11.4; cam.dof.aperture_fstop = .35; c.rotation_euler = (Vector((0, 0, 2.25)) - c.location).to_track_quat('-Z', 'Y').to_euler()
CLOSE = (len(sys.argv) > 99)

sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 12 if FULL else 48; sc.cycles.use_denoising = True
sc.render.use_persistent_data = True
sc.render.resolution_x, sc.render.resolution_y = 720, 1280
if FULL: sc.render.resolution_percentage = 75
sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 92
if FULL:
    sc.render.filepath = "frames/f"; bpy.ops.render.render(animation=True)
else:
    for k, t in enumerate((3.8, 5.95)):
        sc.frame_set(int(t * FPS) + 1); sc.render.filepath = f"out/still{k}.jpg"; bpy.ops.render.render(write_still=True)
    sc.frame_set(int(3.8 * FPS) + 1); c.location = (.1, -5.2, 3.35); c.rotation_euler = (Vector((0, 0, 3.15)) - c.location).to_track_quat("-Z", "Y").to_euler(); cam.dof.focus_distance = 4.65; sc.render.filepath = "out/still2.jpg"; bpy.ops.render.render(write_still=True)
