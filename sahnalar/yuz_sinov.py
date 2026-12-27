import bpy, yuz
O = yuz.qahramon(soch=(.035, .018, .01), kiyim=(.1, .3, .52))
sc, c = yuz.studiya(540, 960, 24); sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = 40
yuz.mimika(O, kadr=1, kulgi=.05); yuz.mimika(O, kadr=16, kulgi=.8); yuz.mimika(O, kadr=20, kulgi=.8, koz_yum=1); yuz.mimika(O, kadr=24, kulgi=.8)
yuz.kamera(c, .25)
