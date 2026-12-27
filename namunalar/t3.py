import sys;sys.path[:0]=[__import__('os').path.dirname(__import__('os').path.abspath(__file__)),__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__)))];sys.argv,A=['t'],sys.argv
import t2
from tanaq import *
def sahna(L,fayl,W=520,H=720,sp=16,hol=None,mk=None,kam=None,mimi=None):
    bpy.ops.wm.read_factory_settings(use_empty=True);R=[]
    for i,n in enumerate(L):
        m,O=odam(t2.XIL[n]);r=O['suyak'];(hol or (lambda r,m:tik(r)))(r,m);mimika(O,**(mimi or dict(kulgi=.6)));r.location.z=-m['tag_z'];r.location.x+=(i-(len(L)-1)/2)*7;R.append((m,O))
    sc,c=yuz.studiya(W,H,sp);sifat.yorug(sc,'courtyard',.55,40,fon=(.13,.115,.10))
    for l in sc.objects:
        if l.type=='LIGHT':l.location*=3.2;l.location.z+=9;l.data.size*=2.5;l.data.energy*={'asosiy':11,'toldiruvchi':2,'kontur':16}[l.name.split('.')[0]]
    import jihoz;q=jihoz.quti(400,400,.1,(0,0,-.05),yuz.mat('pol',(.16,.14,.12),.7)[0],0)
    p,t,ln=kam or ((9,-34,9),(0,0,6.6),58);c.location=p;c.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler();c.data.lens=ln;sc.render.filepath=fayl;bpy.ops.render.render(write_still=True);return R
def yurkadr(f):
    def h(r,m): r.location.z=-m['tag_z'];yurish(r,m,1,1,joy=(0,0));bpy.context.scene.frame_set(f)
    return h
if __name__=='__main__':
    if A[1]=='yur':
        for f in (1,4,7,10,13,19): sahna(['bola'],f'/tmp/yu{f:02d}.png',260,420,6,yurkadr(f),kam=((26,-22,7),(0,-2,6.3),62))
    elif A[1]=='oila': sahna('bobo,buvi,ota,ona,bola,qiz'.split(','),'/tmp/oila.png',1200,620,20,kam=((4,-62,11),(0,0,8.2),52))
    else: sahna(A[1].split(','),'/tmp/t3.png',sp=int(A[2]) if len(A)>2 else 16,kam=((9,-34,9),(0,0,6.6),68))
