import sys,os;sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy,xona,yuz,math
from mathutils import Vector as V
bpy.ops.wm.read_factory_settings(use_empty=True);ml=sys.argv[1]=='1'
sc,c=yuz.studiya(960,540,48)
for l in [o for o in sc.objects if o.type=='LIGHT']:bpy.data.objects.remove(l)
sc.world.node_tree.nodes['Background'].inputs[1].default_value=.5
xona.xona(milliy=ml);p=V((-.25 if not ml else .0,-5.0,1.5));c.location=p;c.rotation_euler=(V((.1 if not ml else 0,1,1.05))-p).to_track_quat('-Z','Y').to_euler();c.data.lens=30
sc.render.filepath=f'/tmp/xona{sys.argv[1]}.png';bpy.ops.render.render(write_still=True)
