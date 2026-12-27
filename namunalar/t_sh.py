import sys,os;sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy,shahar,tabiat as T,tana,yuz,math,numpy as np,jihoz as J
from mathutils import Vector as V
bpy.ops.wm.read_factory_settings(use_empty=True)
sc,c=yuz.studiya(960,540,24)
for l in [o for o in sc.objects if o.type=='LIGHT']:bpy.data.objects.remove(l)
K=3.6;Y0=tana.YER;shahar.mahalla(4,4.4,joy=(0,0,Y0),k=K,sid=3)
O=tana.odam(kalta_yeng=True,kamar=(.13,.045,.018),koylak=(.70,.68,.62),shim=(.05,.10,.22));r=O['skelet'];s=tana.yurish(r);r.animation_data_create();r.animation_data.action=s
if len(s.slots):r.animation_data.action_slot=s.slots[0]
r.location=(-1.6,-1,0);r.rotation_euler[2]=.12;yuz.mimika(O,kulgi=.7);sc.frame_set(9)
Y=T.Yer(lambda x,y:Y0+T.shovqin(x*.25,y*.25,2)[0]*.06+T.shovqin(x*1.3,y*1.3,3)[0]*.02-.02,-120,120,-30,240,500,shahar.loy_mat('kocha',(.40,.29,.19),(.60,.46,.32)))
T.osmon(sc,(40,215),.24,bulut=.4);J.savat((.5,.3,.1),joy=(4.2,3,Y0),k=6);J.koptok(joy=(1.6,-2,Y0),k=4)
c.location=(1.2,-17,-1.2);c.rotation_euler=(V((-.2,30,3.6))-V((1.2,-17,-1.2))).to_track_quat('-Z','Y').to_euler();c.data.lens=27;c.data.clip_end=2000
if len(sys.argv)>1:c.location=(6,48,2);c.rotation_euler=(V((4,96,18))-V((6,48,2))).to_track_quat('-Z','Y').to_euler();c.data.lens=24
sc.render.filepath='/tmp/sh%d.png'%len(sys.argv);bpy.ops.render.render(write_still=True)
