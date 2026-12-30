import bpy,sys,mathutils
args=sys.argv[sys.argv.index('--')+1:]
src,out=args[0],args[1]
exec(open('/home/claude/scripts/preview.py').read().split("views=args[2]")[0].replace("args=sys.argv[sys.argv.index('--')+1:]","").replace("src,out=args[0],args[1]","").replace("sc.render.resolution_x=900","sc.render.resolution_x=700"))
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
c=cam('c',(3.0,-3.0,H*0.6),(0,0,H*0.48),45);sc.camera=c
for spec in args[2].split(','):
    act,fr=spec.split(':')
    a=bpy.data.actions[act]; arm.animation_data.action=a
    sc.frame_set(int(fr)); sc.render.filepath=f"{out}_{act}_{fr}.png"; bpy.ops.render.render(write_still=True)
