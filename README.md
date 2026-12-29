# Multfilm 3D (Android)
Shu shoxga yuklangan kod GitHub'da APK'ga aylanadi. Tayyor fayl: `multfilm-apk` shoxi, `Multfilm3D.apk`.
Nazoratchi ilovasi (`main`) va Blender serveri (`blender`) bilan aralashmaydi.
`app/kalit.p12` ochiq turadi: u faqat shaxsiy foydalanish uchun, Google Play'ga boshqa kalit kerak.

## Instagramga joylash
Oyna: `app/src/main/assets/insta.js`. Server: `server/insta/index.ts` (Supabase `insta` funksiyasi, `insta` sxemasi va yopiq `insta` ombori). Telefon ulash: ilova kodini egasi Claude'ga yozadi, `insta.qurilma` da `ok = true` qilinadi.
Instagram kaliti va ulagich havolasini bu omborga yozmang: ombor ochiq.

## YouTube, Instagram, TikTok'ga ilovaning o'zidan yuklash
Oyna: `app/src/main/assets/tarmoq.js`, telefon tomoni: `Tarmoq.java` (JS nomi `TarmoqDroid`). Claude ham, server ham kerak emas.
- YouTube: Google "TV and Limited Input devices" kaliti, kod bilan kirish (google.com/device), resumable yuklash.
- Instagram: Meta dasturchi sahifasidagi kalit. `EAA…` (Facebook) kaliti: fayl to'g'ridan-to'g'ri rupload'ga. `IG…` kaliti: video 12 soatga litterbox.catbox.moe havolasiga qo'yiladi, Instagram o'sha yerdan oladi.
- TikTok: Login Kit (Desktop), Redirect URI `http://127.0.0.1:8723/tiktok/`, qoralamaga (video.upload) yoki to'g'ridan-to'g'ri (video.publish).
Kalitlar faqat telefonning o'zida (WebView localStorage) saqlanadi, bu omborga yozilmaydi.
`multfilm-tarmoq` shoxi APK'si `multfilm-tarmoq-apk` shoxiga tushadi.
