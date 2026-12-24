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
