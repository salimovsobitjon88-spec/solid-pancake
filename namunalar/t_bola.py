import sys,os;sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bola import *
loy=len(sys.argv)>1 and sys.argv[1]=='loy';sp=int(sys.argv[2]) if len(sys.argv)>2 else 12
bpy.ops.wm.read_factory_settings(use_empty=True);m=belgi(model());O={}
print('koz',m['koz'],'chin',m['chin'],'burun',m['burun'],'lab',m['lab'],m['labw'].sum(),'quloq',m['quloq'])
T=yuz.teri();o,use=bolak('bosh',m,['body'],T,lambda c:c[2]>m['chin']-1.6);O['bosh']=o;o.modifiers.new('s','SUBSURF').render_levels=2;rang(o,m,use);kozlar(m,O)
sc,c=yuz.studiya(640,720,sp)
if not loy:
    sifat.teri_pardoz(T,1.,burun=None);qm=yuz.mat('qm',(.018,.009,.005),.45)[0];tukla(m,O,qm);soch(m,O,sifat.soch_mat(.93,.3));kiyim(m,O)
sifat.yorug(sc,'courtyard',.75,40,fon=(.20,.17,.14))
for l in sc.objects:
    if l.type=='LIGHT':l.data.energy*={'asosiy':.75,'toldiruvchi':.35,'kontur':1.3}[l.name.split('.')[0]];l.location.z+=m['koz'][1][0][2]
for x in O.values():
    if x and x.type=='MESH' and x.data.shape_keys:
        for q in x.data.shape_keys.key_blocks[1:]:q.value=0
for k,v in (dict(kulgi=.55) if len(sys.argv)<4 else eval(sys.argv[3])).items():
    for x in O.values():
        if x and x.type=='MESH' and x.data.shape_keys and k in x.data.shape_keys.key_blocks:x.data.shape_keys.key_blocks[k].value=v
z=m['koz'][1][0][2]-.18;a=.42;c.location=(math.sin(a)*11,-math.cos(a)*11,z+.3);c.rotation_euler=(V((0,0,z))-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=100
sc.render.filepath='/tmp/bola.png';bpy.context.view_layer.update();sifat.fokus(sc,(.3,m['burun'][1]+.25,m['koz'][1][0][2]),2.,.35)
bpy.ops.render.render(write_still=True)
