# Alpomish (Multfilm 3D qahramoni)

Ilovada: Qo'shish → "Dostonlar" → Alpomish. Claude buyrug'ida: `{"kind":"real","d":{"k":"alpomish"}}`.

Asos: ilovadagi "Erkak" modeli. Suyak, 10 ta harakat (turish, yurish, yugurish, sakrash, gapirish, salom, raqs, o'tirish, ishlash, yotish) va yuz mimikasi (ko'z yumish, og'iz, kulgi, qosh) saqlangan.

O'zgartirilgan: bo'y 1.85 m, yelka va bilak kengroq, bug'doyrang teri, kengroq jag', qora qisqa soqol va mo'ylov (Ergash bobo soqoli tolalaridan), soch dubulg'a ostida olib tashlangan.
Kiyim: ko'k chopon (etagi bilan), po'lat sovut, ko'krak ko'zgusi, qizil belbog', charm etik, dubulg'a va to'r yoqa, orqada kamon, o'ng son orqasida o'qdon.

Qayta yig'ish (Blender 5, `pip install bpy`):
1. `python -I textures.py` (tekstura/ ichidagi rasmlar)
2. `python -I extract_beard.py` (ilovadagi bobo.glb dan soqol tolalari, tayyori: soqol_tolalari.npz)
3. `python -I alpomish.py` → alpomish.glb va alpomish.blend
4. `gltf-transform quantize` bilan siqiladi, `patch_app.py` index.html ga qo'shadi.
Skriptlardagi /home/claude/... yo'llarini o'z papkangizga moslang.
