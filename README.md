# Multfilm 3D, kompyuter versiyasi
Telefondagi ilovaning kuchli nusxasi. Shu sahna, shu qahramonlar, lekin har bir kadr bir necha marta chizilib o'rtachasi olinadi (yumshoq soya, xira orqa fon, silliq chetlar), yaqin planda to'liq sochli modellar ishlatiladi.

1. Telefondagi ilovada: Fayl -> loyihani saqlash (`loyiha.json`).
2. Fayl `loyihalar/` papkasiga yuklanadi. Bir nechta loyiha nomi tartibida (01, 02, 03...) ulanib bitta film bo'ladi.
3. GitHub filmni bo'laklarga bo'lib 20 tagacha mashinada chizadi. Tayyori: Releases -> "Tayyor film" -> `film.mp4`, ovozi bilan.

Har bir bo'lak tayyor bo'lishi bilan Releases -> "Chizilgan bo'laklar"da saqlanadi. Ish uzilsa yoki yangi sahna qo'shilsa, tayyor bo'laklar qayta chizilmaydi: faqat yangi va o'zgargan sahnalar chiziladi.

`sozlama.env`: `OLCHAM` 720 yoki 1080; `CHIZUVCHI` = `blender` (kino sifati), `ilova` (tez sinov) yoki `avto` (faqat Blender effekti bor sahnalar Blender'da); `NAMUNA` Blender sifati (24-128); `SIFAT` ilova sifati (1-16); `MASSHTAB` 0.75 (Blender shu kattalikda chizib, keyin kattalashtiradi, 1.8 baravar tez) yoki 1; `KINO=1` harakat xiraligi; `VERSIYA` raqami oshirilsa hamma sahna qaytadan chiziladi.

`kompyuter.html` faylini oddiy kompyuter brauzerida ham ochsa bo'ladi: u to'liq ilova.

Modellarning mualliflari va litsenziyalari: `blender` shoxidagi `LITSENZIYALAR.md` va ilovaning Yordam bo'limi.

Bitta rasm kerak bo'lsa loyiha `rasmlar/` papkasiga yuklanadi: birinchi kadri 160 marta chizilib, eng yuqori sifatli PNG `tayyor-rasm` shoxiga tushadi.

## Blender 5.3 imkoniyatlari
Loyihaga "Blender 5.3 imkoniyatlari" bo'limidan biror narsa qo'shilgan bo'lsa (yoki Claude'ga `blender` amali aytilgan bo'lsa), shu sahnani haqiqiy Blender 5.3.1 chizadi, qolganlarini ilova chizadi. Ikkalasi bitta filmga ulanadi.

Gaussian Splat fayllari (.ply, .spz) `fayllar/` papkasida turadi.
