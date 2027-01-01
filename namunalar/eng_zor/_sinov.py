import sys,os,runpy,time
n,f=sys.argv[1],int(sys.argv[2]);sys.argv=['x'];R=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));os.chdir(R);sys.path[:0]=[R,R+'/namunalar'];t=time.time()
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True);runpy.run_path(f'{R}/namunalar/eng_zor/{n}.py',run_name='__main__');s=bpy.context.scene;s.cycles.samples=12;s.render.resolution_x,s.render.resolution_y=640,360;s.render.resolution_percentage=100;s.frame_set(min(f,s.frame_end));s.render.image_settings.file_format='PNG';s.render.filepath=f'/tmp/ez_{n}.png';bpy.ops.render.render(write_still=True);print('OK',n,s.frame_start,s.frame_end,round(time.time()-t))
