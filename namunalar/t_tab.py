import sys,os;sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy,tabiat as T,yuz,math,numpy as np
from mathutils import Vector as V
bpy.ops.wm.read_factory_settings(use_empty=True);q=sys.argv[1]
sc,c=yuz.studiya(960,540,16 if q=="tog" else 24)
for l in [o for o in sc.objects if o.type=='LIGHT']:bpy.data.objects.remove(l)
def kam(p,m,l):c.location=p;c.rotation_euler=(V(m)-V(p)).to_track_quat('-Z','Y').to_euler();c.data.lens=l;c.data.clip_end=3000
rng=np.random.default_rng(0)
if q=='tog':
    tm=dict(boshi=50,oxiri=620,kuch=.6,nur=.6)
    def f(x,y):
        a=T.relyef(x*.0125+4.2,y*.0125+1.3,3,8,.42); q=T.sm(np.hypot(x*.45,np.maximum(0,y-46))/62-.42); q=q*T.sm((y+20)/55+np.abs(x)/130-.2)
        d=np.hypot(x*.5,(y-44)*.9)+4*T.shovqin(x*.05,y*.05,7)[0]; return -2.2+3.6*T.sm((d-30)/12)+q*np.maximum(.05,a-.5)*50*(1+.8*T.sm((y-90)/110))+T.shovqin(x*.12,y*.12,5)[0]*.5
    Y=T.Yer(f,-190,190,-25,330,560,T.tog_mat(qor=34,ot_z=30,tm=tm));T.kol(0,300,200,(0,70),kattalik=1.6,tolqin=.10)
    P=[]
    while len(P)<2600:
        x,y=rng.uniform(-130,130),rng.uniform(-14,220);z=Y.z(x,y)
        if z>1. and z<44 and Y.nz(x,y)>.72 and (y>30 or abs(x)>9+rng.uniform(0,8)) and T.shovqin(np.array([x*.05]),np.array([y*.05]),8)[0][0]>-.25: P.append((x,y,z-.1))
    T.sep([T.archa_mesh(i,6,tm=tm) for i in range(4)],P,'archa')
    G=[]
    while len(G)<1500:
        x,y=rng.uniform(-13,13),rng.uniform(-13,18);z=Y.z(x,y)
        if z>.7:G.append((x,y,z-.02))
    T.sep([T.ot_mesh(i,80,.42,.8,gul=(i%3==0)*7) for i in range(6)],G,'ot');T.sep([T.tosh_mesh(i,.7) for i in range(3)],[(x,y,Y.z(x,y)) for x,y in zip(rng.uniform(-14,14,26),rng.uniform(8,34,26))],'tosh',h=(.3,1.5))
    if 1:
        for k,(x,y,e,b,z) in enumerate([(-45,75,110,20,-3),(40,110,130,26,0),(-20,150,170,32,4),(50,190,200,38,8)]): T.tuman_parda((x,y,z),e,b,sid=k,chet=9,nur=.62)
    T.osmon(sc,(32,235),.24);kam((0,-15,Y.z(0,-15)+2.6),(3,60,10),28)
if q=='kuz':
    def f(x,y): return -1.6+2.6*T.sm((np.hypot((x+6)*.8,y-2)-9)/6)+T.shovqin(x*.15,y*.15,3)[0]*.35+22*T.sm((y-40)/70)*np.maximum(0,T.relyef(x*.02+1,y*.02,4)-.3)
    tm=dict(boshi=22,oxiri=130,kuch=.88,rang=(.86,.70,.52),nur=.8)
    Y=T.Yer(f,-90,90,-20,130,420,T.tog_mat(ot=(.20,.15,.04),ot_z=40,tm=tm));T.kol(0,200,60,(-6,4),rang=(.03,.045,.04),tm=tm)
    a,b=(-14.5,-3),(2.8,5);T.koprik((*a,.75),(*b,.95),1.9,.9,2.4)
    k=((.42,.03,.012),(.80,.20,.03));D=[T.daraxt_mesh(i,8,k,'kuz',9000,egri=.34) for i in range(2)]
    T.sep(D,[(7.2,5.5,Y.z(7.2,5.5)-.1),(-19,13,Y.z(-19,13)-.1),(16,16,Y.z(16,16)),(-4,20,Y.z(-4,20)),(27,24,Y.z(27,24)),(-30,26,Y.z(-30,26))],'kuz',2,(1,1.2))
    G=[(x,y,Y.z(x,y)-.02) for x,y in zip(rng.uniform(-22,20,2600),rng.uniform(-11,20,2600)) if Y.z(x,y)>.25]
    T.sep([T.ot_mesh(i,60,.35,.7,rang=((.20,.13,.02),(.42,.28,.06))) for i in range(4)],G,'ot');vs=[(x,y,max(.02,Y.z(x,y)+.03)) for x,y in zip(rng.normal(3,7,900),rng.normal(4,5,900))]
    vf,ff=[],[]
    for p in vs+[(x,y,z) for x,y,z in zip(rng.uniform(-10,12,70),rng.uniform(-6,8,70),rng.uniform(1.5,8,70))]:
        n=V(rng.normal(0,.25,3)+[0,0,1]).normalized() if p[2]<1.6 else V(rng.normal(0,1,3)).normalized();u=n.orthogonal();w=n.cross(u);j=len(vf);p=V(p);vf+=[p-u*.14,p+w*.08,p+u*.15,p-w*.08];ff.append((j,j+1,j+2,j+3))
    T.J.obj('tokilgan',vf,ff,bpy.data.materials['barg_kuz'],False)
    T.osmon(sc,(14,20),.26,((.95,.72,.46),(.40,.48,.62)),.5,5.,(1,.66,.36));kam((-11,-15,2.6),(-1.5,6,3.2),32)
if q=='quyun':
    Y=T.Yer(lambda x,y:T.shovqin(x*.05,y*.05,2)[0]*1.2+T.shovqin(x*.4,y*.4,3)[0]*.12,-150,150,-20,220,300,T.tog_mat('cho',ot=(.30,.22,.10),ot_z=90,tm=dict(boshi=40,oxiri=230,kuch=.8,rang=(.52,.47,.42),nur=.5)))
    T.quyun((6,75,0),44,14);T.osmon(sc,(28,250),.15,((.62,.55,.47),(.22,.25,.31)),1.1,3.);kam((0,-15,3),(3,75,18),30);sc.cycles.volume_step_rate=2;sc.cycles.volume_bounces=1
if len(sys.argv)>2:sc.render.resolution_percentage=60;sc.cycles.samples=6
sc.render.filepath=f'/tmp/tab_{q}.png';bpy.ops.render.render(write_still=True)
