# Multfilm 3D: Blender render serveri

Bu shox Nazoratchi ilovasining kodidan butunlay alohida. Sahnani haqiqiy Blender 5.3 (Cycles) bilan render qiladi.

## Claude'siz, qo'lda
1. Ilovada: Render > Export GLB. `scene.glb` telefonga tushadi.
2. Shu yerga yuklanadi: Add file > Upload files (shox: `blender`), keyin Commit changes.
3. Render o'zi boshlanadi. Tayyor video: `tayyor` shoxidagi `multfilm.mp4` (faqat oxirgisi turadi, eskilari Actions > Artifacts ichida).

## Claude orqali
Claude Blender skriptini `scene.py` nomi bilan yozadi (`scene.txt` ham bo'ladi) yoki shu shoxga o'zi yuklaydi.

Ovoz: `ovoz.mp3`. Sifat: `sozlama.env` faylidagi SIZE (540, 720, 1080) va SAMPLES (16 tez, 32 o'rtacha, 96 chiroyli).
Oxirgi yuklangan sahna render qilinadi. Repozitoriy ochiq: bu yerdagi fayllarni hamma ko'ra oladi.

## Haqiqiyga o'xshash modellar
Ilovadagi "Haqiqiy model" tugmasidan qo'yilgan odam, hayvon, uy, mashina va jihozlar `modellar/` papkasidan to'liq sifatda qo'yiladi (`haqiqiy.py`). Mualliflar va litsenziyalar: `LITSENZIYALAR.md`.

## Multfilm yuzi (yuz.py)
`import yuz; O = yuz.qahramon(soch=(r,g,b), doppi=True, kiyim=(r,g,b)); sc, c = yuz.studiya(); yuz.kamera(c, .3)`
Mimika: `yuz.mimika(O, kadr=20, kulgi=.8, koz_yum_L=1)`. Nomlar: kulgi, xafa, qosh_kotar, qosh_xafa, qosh_jahl, koz_yum (har biri _L/_R bilan ham), ogiz_och, ogiz_O, qara_x, qara_z.
Namuna: `scene.py`.

## Tana va yurish (tana.py)
`O = tana.odam(koylak=, shim=, botinka=, soch=, doppi=)`, `r = O['skelet']`; harakatlar `tana.yurish(r)`, `tana.turish(r)`, `tana.salom(r)`; ulash `tana.ulash(r, [(harakat, boshlanish, takror, kirish, chiqish), ...])`; muhit `tana.hovli()`, yorug'lik `tana.kunduz()`. Namuna: `scene.py`.
