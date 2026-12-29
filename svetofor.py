"""Svetofor: harakat +y tomonga, ustun o'ng yo'lakda (0,0), qo'l -x tomonga, chiroqlar haydovchiga (-y) qaraydi. 1 birlik = 1 m."""
import bpy, math
from mathutils import Matrix, Vector as V
def tor(uz, yashil):
    v, f, m = [], [], []
    def nay(a, b, r0, r1, mt, k=12):
        a, b = V(a), V(b); q = (b - a).to_track_quat('Z', 'Y').to_matrix(); n = len(v)
        for p, r in ((a, r0), (b, r1)): v.extend(tuple(p + q @ V((r * math.cos(t * 2 * math.pi / k), r * math.sin(t * 2 * math.pi / k), 0))) for t in range(k))
        f.extend((n + i, n + (i + 1) % k, n + k + (i + 1) % k, n + k + i) for i in range(k)); f.append(tuple(range(n + k, n + 2 * k))); f.append(tuple(range(n + k - 1, n - 1, -1))); m.extend([mt] * (k + 2))
    def quti(x0, y0, z0, x1, y1, z1, mt):
        n = len(v); v.extend([(x, y, z) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]); f.extend([(n + 3, n + 2, n + 1, n), (n + 4, n + 5, n + 6, n + 7)] + [(n + i, n + (i + 1) % 4, n + 4 + (i + 1) % 4, n + 4 + i) for i in range(4)]); m.extend([mt] * 6)
    def bosh(x, z, yoq, r=.105):                        # uch chiroq, har biriga soyabon
        quti(x - .17, -.14, z, x + .17, .10, z + 1.02, 1)
        for i, (yo, so) in enumerate(((2, 5), (3, 6), (4, 7))[::-1]):
            c = z + .18 + .33 * i; nay((x, -.135, c), (x, -.15, c), r, r * .96, yo if i == yoq else so, 20)
            n = len(v); k = 14                             # soyabon: yarim nay
            for y in (-.14, -.34): v.extend((x + (r + .02) * math.cos(t * math.pi / k * 1.3 - .47), y, c + (r + .02) * math.sin(t * math.pi / k * 1.3 - .47)) for t in range(k + 1))
            f.extend((n + j, n + j + 1, n + k + 2 + j, n + k + 1 + j) for j in range(k)); m.extend([1] * k)
    nay((0, 0, .1), (0, 0, .42), .20, .17, 0); nay((0, 0, .4), (0, 0, 6.1), .115, .085, 0); nay((0, 0, 5.75), (-uz * .5, 0, 6.12), .07, .06, 0); nay((-uz * .5, 0, 6.12), (-uz, 0, 6.2), .06, .04, 0)
    i = 0 if yashil else 2
    for x in ((-uz + .3, -uz + 3.8) if uz > 6 else (-uz + .3,)): nay((x, 0, 6.2), (x, 0, 6.05), .03, .03, 0); bosh(x, 5.05, i)
    bosh(-.33, 2.75, i); quti(-.30, -.03, 3.2, 0, .03, 3.26, 0); return v, f, m
def mesh(Mt, uz, yashil):
    v, f, m = tor(uz, yashil); me = bpy.data.meshes.new('svetofor'); me.from_pydata(v, [], f)
    me.materials.append(Mt('ustun').rang((.05, .055, .055), .45, .5).tayyor()); me.materials.append(Mt('quticha').rang((.022, .022, .022), .5).tayyor())
    for c, e in (((1, .03, .015), 14), ((1, .42, .02), 10), ((.03, 1, .42), 9), ((.10, .008, .006), 0), ((.10, .045, .005), 0), ((.004, .07, .035), 0)):
        q = Mt('lampa').rang(tuple(x * .5 for x in c) if e else c, .15); q.B.inputs['Emission Color'].default_value = (*c, 1); q.B.inputs['Emission Strength'].default_value = e; me.materials.append(q.tayyor())
    me.polygons.foreach_set('material_index', m); me.shade_smooth(); me.set_sharp_from_angle(angle=math.radians(35)); return me
def qoy(Mt, C, KX, KY):
    ms = {}; s = 0
    for ox, KK, BB in ((0, KX, KY), (1, KY, KX)):
        for a, b in KK:
            en = b - a; uz = 9. if en > 25 else 4.6
            for k0, k1 in BB:
                keng = (en > 25) or (k1 - k0 <= 25 and ox == 0); kl = (uz, keng)      # keng ko'chaga yashil, kesishganiga qizil
                if kl not in ms: ms[kl] = mesh(Mt, *kl)
                for s_ in (-1, 1):
                    r = s_ if ox == 0 else -s_; u = (b + .55 if s_ > 0 else a - .55); w = k1 + .55 if r > 0 else k0 - .55
                    q = bpy.data.objects.new('svetofor', ms[kl]); q.location = (u, w, .1) if ox == 0 else (w, u, .1); q.rotation_euler[2] = (0 if s_ > 0 else math.pi) if ox == 0 else (-math.pi / 2 if s_ < 0 else math.pi / 2); C.objects.link(q); s += 1
    return s
