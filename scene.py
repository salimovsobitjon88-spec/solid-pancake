"""Mimika namunasi: yuz.py qahramoni, driver orqali jonlanadi"""
import sys, os; sys.path.insert(0, os.getcwd())
import bpy, yuz
bpy.ops.wm.read_factory_settings(use_empty=True)
O = yuz.qahramon(); sc, c = yuz.studiya(540, 600, 24); sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = 120
n=dict(kulgi=.25,koz_yum=.05)
T=[(1,n),(8,n),(11,dict(n,koz_yum=1)),(14,n),(20,dict(n,qara_x=1)),(28,dict(n,qara_x=1)),(33,dict(n,qosh_kotar=1,ogiz_O=.9)),(42,dict(qosh_kotar=1,ogiz_O=1)),(48,dict(kulgi=.9,ogiz_och=.9,qosh_kotar=.5)),(60,dict(kulgi=1,ogiz_och=.6,koz_yum=.2)),(66,dict(kulgi=1,ogiz_och=.85,koz_yum=.15)),(74,dict(kulgi=.4,koz_yum=1)),(80,dict(xafa=.9,qosh_xafa=1,koz_yum=.2,qara_z=-.7)),(92,dict(xafa=.9,qosh_xafa=1,koz_yum=.15,qara_z=-.5)),(97,dict(koz_yum=1)),(102,dict(kulgi=.9,koz_yum_L=1,qosh_kotar_R=.8)),(110,dict(kulgi=.9,koz_yum_L=1,qosh_kotar_R=.8)),(116,n),(120,n)]
for f,k in T: yuz.mimika(O,kadr=f,**k)
for f,a in ((1,.25),(60,-.2),(120,.25)): yuz.kamera(c,a); c.keyframe_insert('location',frame=f); c.keyframe_insert('rotation_euler',frame=f)
