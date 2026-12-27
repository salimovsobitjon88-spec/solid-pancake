import sys,os;sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy,uy,tana,yuz,jihoz as J,math,numpy as np
from mathutils import Vector as V
bpy.ops.wm.read_factory_settings(use_empty=True);Y=tana.YER
O=tana.odam();r=O['skelet'];s=tana.salom(r);r.location=(-3,-6,0);r.rotation_euler[2]=.25;yuz.mimika(O,kulgi=.8,qosh_kotar=.5)
r.animation_data_create();r.animation_data.action=s
if len(s.slots): r.animation_data.action_slot=s.slots[0]
uy.yogoch_uy(joy=(4,12,Y),bur=.42,k=3.6)
tana.yer((.17,.28,.07));rng=np.random.default_rng(1);vs,fs=[],[]
for i in range(26000):
    x,y=rng.uniform(-24,24),rng.uniform(-13,14);h=rng.uniform(.14,.34);a=rng.uniform(0,6.28);w=np.array([math.cos(a),math.sin(a),0])*.03;b=np.array([rng.normal()*.1,rng.normal()*.1,h]);j=len(vs);p=np.array([x,y,Y]);vs+=[p-w,p+w,p+b*.55+w*.7,p+b,p+b*.55-w*.7];fs.append([j,j+1,j+2,j+3,j+4])
yuz.obj('maysa',vs,fs,yuz.mat('maysa',(.17,.36,.06),.6)[0],False)
[tana.daraxt(*q) for q in((-15,17,10,2.5,1),(-22,26,13,3,2),(26,24,13,3,3),(22,38,15,3.6,4),(-6,40,15,3.6,5),(6,44,16,3.6,6))]
J.koptok(joy=(-6,-6.5,Y),k=4);J.stul(joy=(-8.5,-2,Y),k=3.6,bur=2.6)
tana_=tana.kunduz(1280,720,32);sc,c=tana_;sc.frame_set(12);p=V((-6,-25,-.8));c.location=p;c.rotation_euler=(V((1.5,8,.9))-p).to_track_quat('-Z','Y').to_euler();c.data.lens=33
sc.render.filepath='/tmp/uy.png';bpy.ops.render.render(write_still=True)
