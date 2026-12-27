"""Nam yer va ko'lmak (dars 53665). kolmak(mat, miqdor) - tayyor materialga uch holat qo'shadi: quruq / nam (to'qroq) / suv (tekis, ko'zgudek)"""
import bpy
def kolmak(mat, miqdor=.55, balandlik=None, olcham=.12, nam=.50, tasir=.75):
    """miqdor 0-1. balandlik: material balandlik chiqishi (soket). Suv past joyga (chokka) yig'iladi: balandlik OVERLAY bilan shovqinga qo'shiladi"""
    t = mat.node_tree; N, L = t.nodes.new, t.links.new; b = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED'); g = lambda n: b.inputs[n].links[0].from_socket if b.inputs[n].links else None
    ns = N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = olcham; ns.inputs['Detail'].default_value = 5; ge = N('ShaderNodeNewGeometry'); L(ge.outputs['Position'], ns.inputs['Vector']); q = ns.outputs[0]
    def mix(f, A, B, tur='RGBA', bl='MIX'):
        m = N('ShaderNodeMix'); m.data_type = tur; m.inputs[0].default_value = 1
        if tur == 'RGBA': m.blend_type = bl
        i = {'RGBA': (6, 7, 2), 'FLOAT': (2, 3, 0), 'VECTOR': (4, 5, 1)}[tur]
        for s, v in ((0, f), (i[0], A), (i[1], B)): L(v, m.inputs[s]) if hasattr(v, 'links') else setattr(m.inputs[s], 'default_value', v)
        return m.outputs[i[2]]
    def mr(x, a, c, p=0., r=1.):
        m = N('ShaderNodeMapRange'); [setattr(m.inputs[k + 1], 'default_value', v) for k, v in enumerate((a, c, p, r))]; L(x, m.inputs[0]); return m.outputs[0]
    if balandlik: q = mix(tasir, mr(q, .30, .70), mr(balandlik, 0, 1, 1, 0), bl='OVERLAY')
    ch = 1 - miqdor; suv = mr(q, ch - .02, ch + .05); ho = mr(q, ch - .16, ch - .13)              # nam chegarasi keskin, suv chegarasi yumshoqroq
    rg = g('Base Color') or tuple(b.inputs['Base Color'].default_value); L(mix(ho, rg, mix(1., rg, (nam, nam, nam, 1), bl='MULTIPLY')), b.inputs['Base Color'])
    ro = g('Roughness') or b.inputs['Roughness'].default_value; L(mix(suv, mix(ho, ro, .38, 'FLOAT'), .02, 'FLOAT'), b.inputs['Roughness'])
    nr = g('Normal') or ge.outputs['Normal']; L(mix(suv, nr, ge.outputs['True Normal'], 'VECTOR'), b.inputs['Normal']); b.inputs['IOR'].default_value = 1.33 if miqdor > .9 else 1.45
    return suv
if __name__ == '__main__':
    import sys, math, glob; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=300); o = bpy.context.object; m = bpy.data.materials.new('tosh'); m.use_nodes = True; o.data.materials.append(m); t = m.node_tree; N, L = t.nodes.new, t.links.new; b = t.nodes['Principled BSDF']
    ge = N('ShaderNodeNewGeometry'); br = N('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = .22; br.inputs['Mortar Size'].default_value = .018; br.inputs['Mortar Smooth'].default_value = .6; br.inputs['Color1'].default_value = (.27, .23, .19, 1); br.inputs['Color2'].default_value = (.19, .17, .15, 1); br.inputs['Mortar'].default_value = (.09, .08, .07, 1); L(ge.outputs['Position'], br.inputs['Vector'])
    no = N('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 2.5; no.inputs['Detail'].default_value = 8; L(ge.outputs['Position'], no.inputs['Vector']); mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'OVERLAY'; mx.inputs[0].default_value = .7; L(br.outputs['Color'], mx.inputs[6]); L(no.outputs[0], mx.inputs[7]); L(mx.outputs[2], b.inputs['Base Color'])
    h = N('ShaderNodeMath'); h.operation = 'MULTIPLY_ADD'; L(br.outputs['Fac'], h.inputs[0]); h.inputs[1].default_value = -.75; h2 = N('ShaderNodeMapRange'); h2.inputs[3].default_value = .6; h2.inputs[4].default_value = 1; L(no.outputs[0], h2.inputs[0]); L(h2.outputs[0], h.inputs[2]); bu = N('ShaderNodeBump'); bu.inputs['Distance'].default_value = .12; L(h.outputs[0], bu.inputs['Height']); L(bu.outputs[0], b.inputs['Normal']); b.inputs['Roughness'].default_value = .8
    kolmak(m, .52, h.outputs[0])
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; e = w.node_tree.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(sys.argv[1]); w.node_tree.links.new(e.outputs[0], w.node_tree.nodes['Background'].inputs[0])
    c = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', c); sc.collection.objects.link(co); sc.camera = co; co.location = (0, -30, 9); co.rotation_euler = (math.radians(76), 0, 0); c.lens = 35; sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = True; sc.view_settings.view_transform = 'AgX'; sc.render.resolution_x, sc.render.resolution_y = 800, 450; sc.render.filepath = '/tmp/kolmak.png'; bpy.ops.render.render(write_still=True)
