import bpy,sys
exec(open('/home/claude/scripts/preview.py').read().split("views=args[2]")[0])
sc.render.resolution_x=480;sc.render.resolution_y=480
c=cam('c',(1.2,-2.6,1.45),(0,0,1.25),50);sc.camera=c
w.node_tree.nodes['Background'].inputs[0].default_value=(0.35,0.37,0.40,1)
sc.render.filepath=out+'_thumb.png';bpy.ops.render.render(write_still=True)
