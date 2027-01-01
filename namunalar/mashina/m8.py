import sys;sys.path[:0]=['/home/claude/mashina']
from studiya import *
bpy.ops.wm.read_factory_settings(use_empty=True)
mashina();sc,c=studiya(1000,560,48)
for i,(p,g,l) in enumerate((((-2.3,3.6,.62),(-1.32,.95,.35),150),((.9,3.2,1.05),(.33,.9,.70),170),((-.9,3.6,.5),(-1.31,.95,.38),300),((0,11,1.0),(0,0,.6),70))):
    qara(c,p,g,l);sc.render.filepath=f'/tmp/m{i}.png';bpy.ops.render.render(write_still=True)
