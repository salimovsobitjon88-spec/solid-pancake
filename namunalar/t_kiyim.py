import sys,os;sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy,tana,yuz
from mathutils import Vector as V
bpy.ops.wm.read_factory_settings(use_empty=True)
P=[dict(kalta_yeng=True,shorti=True,kamar=(.13,.045,.018),koylak=(.75,.74,.70),shim=(.05,.10,.22),doppi=False),dict(kamar=(.03,.02,.015),koylak=(.45,.07,.06),shim=(.03,.05,.11))]
for i,k in enumerate(P):
    O=tana.odam(**k);r=O['skelet'];s=tana.salom(r) if i==0 else tana.yurish(r);r.animation_data_create();r.animation_data.action=s
    if len(s.slots):r.animation_data.action_slot=s.slots[0]
    r.location=(-1.6+3.2*i,0,0);r.rotation_euler[2]=.3-.75*i;yuz.mimika(O,kulgi=.7)
tana.yer((.5,.42,.33));sc,c=tana.kunduz(720,680,20);sc.frame_set(12);c.location=(0,-17,-1.6);c.rotation_euler=(V((0,0,-2.1))-V((0,-17,-1.6))).to_track_quat('-Z','Y').to_euler();c.data.lens=78
sc.render.filepath='/tmp/kiyim.png';bpy.ops.render.render(write_still=True)
