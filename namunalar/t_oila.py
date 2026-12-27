import sys,os;sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from bola import *
XIL={'bola':dict(m=dict(),soch='bola',mel=.93,kiy=(.10,.25,.42)),
'qiz':dict(m=dict(erkak=0.,nishon=[('mouth/mouth-upperlip-volume-incr',.4)]+LR_('eyes/*-eye-eyefold-up',.4)),soch='uzun',mel=.80,qosh=dict(qalin=.75),qiz=.55,kiy=(.62,.16,.22)),
'ota':dict(m=dict(yosh={'young':.75,'old':.25},mushak=.2,bosh=1.12,nishon=[('chin/chin-width-incr',.4),('nose/nose-scale-vert-incr',.25)]),soch='orqaga',mel=.95,qosh=dict(qalin=1.25),soqol=dict(L=.10,mor=.08,soni=40000),kiy=(.12,.16,.13)),
'bobo':dict(m=dict(yosh={'old':1.},bosh=1.12,vazn=.4,nishon=[('nose/nose-volume-incr',.5),('nose/nose-scale-vert-incr',.3)]),soch='keksa',mel=.04,soqol=dict(L=.55,mor=.20),qosh=dict(qalin=1.3,uz_=1.35),kiy=(.30,.25,.18))}
XIL['ona']=dict(m=dict(yosh={'young':1.},erkak=0.,bosh=1.12,nishon=[('mouth/mouth-lowerlip-volume-incr',.3),('chin/chin-width-decr',.3)]),soch='orta',mel=.92,qosh=dict(qalin=.65),kiy=(.10,.30,.27))
def chiz(nom,sp=16,W=360,H=400,yuz_=None,burch=.42,fayl=None,uz=11,dz=-.2,lens=100):
    X=XIL[nom];bpy.ops.wm.read_factory_settings(use_empty=True);m=bogim(belgi(model(**X['m'])));O={};T=yuz.teri()
    o,use=bolak('bosh',m,['body'],T,lambda c:c[2]>m['boyin'][2]-1.0);O['bosh']=o;o.modifiers.new('s','SUBSURF').render_levels=2;rang(o,m,use);kozlar(m,O);sc,c=yuz.studiya(W,H,sp);sifat.teri_pardoz(T,1.,burun=None)
    qm=yuz.mat('qm',(.018,.009,.005) if X['mel']>.3 else (.45,.42,.40),.45)[0];tukla(m,O,qm,**X.get('qosh',{}));'soqol' in X and soqol(m,O,sifat.soch_mat(X['mel'],.2,'soqol_m'),**X['soqol']);soch(m,O,sifat.soch_mat(X['mel'],X.get('qiz',.3)),X['soch']);kiyim(m,O,X['kiy'],etak=m['boyin'][2]-2.4)
    sifat.yorug(sc,'courtyard',.75,40,fon=(.20,.17,.14));z=m['koz'][1][0][2]
    for l in sc.objects:
        if l.type=='LIGHT':l.data.energy*={'asosiy':.75,'toldiruvchi':.35,'kontur':1.3}[l.name.split('.')[0]];l.location.z+=z
    for x in O.values():
        if x and x.type=='MESH' and x.data.shape_keys:
            for q in x.data.shape_keys.key_blocks[1:]:q.value=(yuz_ or dict(kulgi=.5)).get(q.name,0)
    z+=dz;c.location=(math.sin(burch)*uz,-math.cos(burch)*uz,z+.3);c.rotation_euler=(V((0,0,z))-c.location).to_track_quat('-Z','Y').to_euler();c.data.lens=lens
    sc.render.filepath=fayl or f'/tmp/x_{nom}.png';bpy.ops.render.render(write_still=True);return m,O
if __name__=='__main__':
    for a in sys.argv[1].split(','):chiz(a,int(sys.argv[2]) if len(sys.argv)>2 else 16)
