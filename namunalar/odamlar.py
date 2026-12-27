import sys;sys.path.insert(0,__import__('os').path.dirname(__import__('os').path.dirname(__import__('os').path.abspath(__file__))));ARG,sys.argv=sys.argv,['t']
from inson import *
ODAM={'erkak':dict(m=dict(yosh={'young':.8,'old':.2},irq=(.4,.6,0),mushak=.15,nishon=[('chin/chin-width-incr',.25),('nose/nose-scale-vert-incr',.15)]),teri='young_caucasian_male',hsoch='culturalibre_hair_02',so=dict(L=(.42,.40,.07,.09),dir=(.45,.9,.1),kot=.75,tut=.38,rad=.0008,chakka=.30),ns=130000,mel=.93,kiy=['male_casualsuit01','shoes01'],oyoq_yop=1,qosh=10,qz=1.3),
'ayol':dict(m=dict(yosh={'young':1.},erkak=0.,irq=(.45,.55,0)),teri='young_caucasian_female',hsoch='culturalibre_hair_01',so=dict(rad=.0008,tut=.35),ns=130000,mel=.92,kiy=['female_elegantsuit01','shoes03'],qosh=1,qz=1.3),
'bobo':dict(m=dict(yosh={'old':1.},irq=(.4,.6,0),vazn=.2),teri='old_caucasian_male',hsoch='short04',hr=(.62,.60,.57),so=dict(rad=.0008),ns=60000,mel=.08,oyoq_yop=1,kiy=['male_elegantsuit01','shoes04'],qosh=12,qz=1.5),
'buvi':dict(m=dict(yosh={'old':1.},erkak=0.,irq=(.45,.55,0),vazn=.25),teri='old_caucasian_female',mel=.1,qosh=1,qz=1.,kiy=['hijab01','jalabiya01','shoes03'],tus={'hijab01':(.50,.05,.06),'jalabiya01':(.05,.10,.14)}),
'qiz':dict(m=dict(yosh={'child':1.},erkak=0.,irq=(.5,.5,0)),teri='young_asian_female',hsoch='toigo_blunt_bob_with_bangs',mel=.92,qosh=1,qz=.9,kiy=['dress_knee01','shoes05'],tus={'dress_knee01':(.55,.12,.10)}),
'ota':dict(m=dict(yosh={'young':.45,'old':.55},irq=(.6,.4,0),mushak=.1,vazn=.3,nishon=[('nose/nose-volume-incr',.3)]),teri='middleage_asian_male',hsoch='short04',hr=(.05,.04,.035),mel=.93,qosh=12,qz=1.2,oyoq_yop=1,kiy=['male_casualsuit05','shoes04']),
'ona':dict(m=dict(yosh={'young':.7,'old':.3},erkak=0.,irq=(.6,.4,0),vazn=.1),teri='middleage_asian_female',hsoch='rehmanpolanski_hair_bun_brown',hr=(.08,.055,.04),mel=.92,qosh=2,qz=1.1,kiy=['dress_maxi01','shoes03'],tus={'dress_maxi01':(.10,.22,.20)}),
'bola':dict(m=dict(yosh={'child':1.},irq=(.45,.55,0)),teri='young_caucasian_male2',hsoch='short02',so=dict(L=(.42,.42,.12,.13),rad=.0008,tut=.36),ns=130000,mel=.92,oyoq_yop=1,kiy=['male_casualsuit06','shoes06'],qosh=5,qz=.9)}
def portret(n,fayl,W=560,H=680,sp=48,burch=.35,uz=13,lens=85,dz=-.25,mimi=None,butun=False):
    bpy.ops.wm.read_factory_settings(use_empty=True);m,O=inson(ODAM[n]);r=O['suyak'];turish(r);mim(O,**(mimi or dict(kulgi=.18)));sc,c=yuz.studiya(W,H,sp);sifat.yorug(sc,'courtyard',.55,120);z=m['koz'][1][0][2]
    for l in list(sc.objects):
        if l.type=='LIGHT':
            k=l.name.split('.')[0];l.location=V(l.location)*2.2+V((0,0,z));l.data.size*=2;l.data.energy={'asosiy':330,'toldiruvchi':25,'kontur':260}[k];l.data.color={'asosiy':(1,.95,.89),'toldiruvchi':(.9,.94,1),'kontur':(1,.93,.84)}[k]
    if butun:
        zb=m['tag_z'];jh=__import__('jihoz');jh.quti(400,400,.1,(0,0,zb-.05),yuz.mat('pol',(.22,.20,.18),.7)[0],0);h=z-zb+1.4;t=V((0,0,zb+h/2-.35));c.data.lens=60;uz=h*60/36*1.12
        for l in sc.objects:
            if l.type=='LIGHT':l.location*=1.8;l.data.energy*=4;l.data.size*=2
    else: t=V((0,0,z+dz));c.data.lens=lens
    c.location=t+V((math.sin(burch)*uz,-math.cos(burch)*uz,.2));c.rotation_euler=(t-c.location).to_track_quat('-Z','Y').to_euler();bpy.context.view_layer.update();e=m['koz'][1][0];c.data.dof.use_dof=not butun;c.data.dof.focus_distance=(V(e)-c.location).length;c.data.dof.aperture_fstop=1.1
    sc.render.filepath=fayl;bpy.ops.render.render(write_still=True);return m,O
if __name__=='__main__': portret(ARG[1],f'/tmp/p_{ARG[1]}{"_b" if len(ARG)>2 else ""}.png',butun=len(ARG)>2,**(dict(W=300,H=600,sp=20) if len(ARG)>2 else {}))
