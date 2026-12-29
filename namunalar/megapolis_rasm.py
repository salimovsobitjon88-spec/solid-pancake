import sys,time;sys.path.insert(0,'/home/claude/shahar')
from megapolis import *
A=sys.argv[1:];t=time.time();bpy.ops.wm.read_factory_settings(use_empty=True);S=shahar(int(A[0]));sc,c=osmon(S,int(A[1]),int(A[1])*9//16,int(A[2]));print('yasash',round(time.time()-t));tur=A[3] if len(A)>3 else 'havo'
if tur=='havo': c.location=(3,-235,62);n=V((0,120,22))
else: c.location=(-9.5,-150,2.2);n=V((4,60,16));c.data.lens=26
c.rotation_euler=(n-c.location).to_track_quat('-Z','Y').to_euler();sc.render.filepath=f'/tmp/sh_{A[0]}_{tur}.png';bpy.ops.render.render(write_still=True);print('jami',round(time.time()-t))
