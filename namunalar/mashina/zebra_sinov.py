import sys;sys.path[:0]=['/home/claude/mashina']
from studiya import *
bpy.ops.wm.read_factory_settings(use_empty=True)
R,W=mashina();sc,c=studiya(1000,560,48)
for i,(p,g,l) in enumerate((((-7.0,4.6,1.25),(-.12,0,.56),62),((-3.9,3.0,.9),(-1.9,.55,.48),95))):
    qara(c,p,g,l);sc.render.filepath=f'/tmp/m{i}.png';bpy.ops.render.render(write_still=True)
# zebra sinovi
m=bpy.data.materials.new('zebra');m.use_nodes=True;t=m.node_tree;t.nodes.clear();K=t.links.new;a=t.nodes.new('ShaderNodeTexCoord');s=t.nodes.new('ShaderNodeSeparateXYZ');q=t.nodes.new('ShaderNodeMath');q.operation='MULTIPLY';q.inputs[1].default_value=34;w=t.nodes.new('ShaderNodeMath');w.operation='SINE';r=t.nodes.new('ShaderNodeMapRange');r.inputs[1].default_value=-.15;r.inputs[2].default_value=.15;e=t.nodes.new('ShaderNodeEmission');o=t.nodes.new('ShaderNodeOutputMaterial');K(a.outputs['Reflection'],s.inputs[0]);K(s.outputs['Z'],q.inputs[0]);K(q.outputs[0],w.inputs[0]);K(w.outputs[0],r.inputs[0]);K(r.outputs[0],e.inputs[0]);K(e.outputs[0],o.inputs[0])
for n,p in R.items():
    if 'oyna' not in n: p.data.materials[0]=m
sc.cycles.samples=24
for i,(p,g,l) in enumerate((((-6.5,4.6,1.5),(-.9,.1,.55),75),((6.2,4.6,1.5),(.7,.1,.58),75))):
    qara(c,p,g,l);sc.render.filepath=f'/tmp/m{i+2}.png';bpy.ops.render.render(write_still=True)
