# Multfilm 3D (Android)
Shu shoxga yuklangan kod GitHub'da APK'ga aylanadi. Tayyor fayl: `multfilm-apk` shoxi, `Multfilm3D.apk`.
Nazoratchi ilovasi (`main`) va Blender serveri (`blender`) bilan aralashmaydi.
`app/kalit.p12` ochiq turadi: u faqat shaxsiy foydalanish uchun, Google Play'ga boshqa kalit kerak.

## Instagramga joylash
Oyna: `app/src/main/assets/insta.js`. Server: `server/insta/index.ts` (Supabase `insta` funksiyasi, `insta` sxemasi va yopiq `insta` ombori). Telefon ulash: ilova kodini egasi Claude'ga yozadi, `insta.qurilma` da `ok = true` qilinadi.
Instagram kaliti va ulagich havolasini bu omborga yozmang: ombor ochiq.

## YouTube, Instagram, TikTok'ga ilovaning o'zidan yuklash
Oyna: `app/src/main/assets/tarmoq.js`, telefon tomoni: `Tarmoq.java` (JS nomi `TarmoqDroid`). Claude ham, server ham kerak emas.
- YouTube: Google "Desktop app" kaliti, brauzer orqali kirish (http://127.0.0.1:8723/google/, PKCE), 16 MB bo'laklab resumable yuklash, uzilsa davom etadi; izohlar (youtube.force-ssl).
- Instagram: Meta dasturchi sahifasidagi kalit. `EAA…` (Facebook) kaliti: fayl to'g'ridan-to'g'ri rupload'ga. `IG…` kaliti: video 12 soatga litterbox.catbox.moe havolasiga qo'yiladi, Instagram o'sha yerdan oladi.
- TikTok: Login Kit (Desktop), Redirect URI `http://127.0.0.1:8723/tiktok/`, qoralamaga (video.upload) yoki to'g'ridan-to'g'ri (video.publish).
Kalitlar faqat telefonning o'zida (WebView localStorage) saqlanadi, bu omborga yozilmaydi.
`multfilm-tarmoq` shoxi APK'si `multfilm-tarmoq-apk` shoxiga tushadi.
- Izohlar: YouTube va Instagram javobsiz izohlari, AI javob yozadi, qo'lda yoki avtomatik rejimda (oyna ochiq turganda har 10 daqiqa) yuboriladi.
- AI chat: bepul Gemini kaliti (modelni o'zi tanlaydi) yoki OpenAI-mos xizmat (Groq, OpenRouter, FreeLLMAPI).
- Jonli efir: telefon ekrani (MediaProjection) va ovoz RootEncoder (JitPack) orqali RTMP'ga uzatiladi, fon xizmati `Efir.java`. YouTube'da efirni ilova o'zi ochadi (liveBroadcasts/liveStreams/bind, autoStart/autoStop) yoki istalgan RTMP manzil.
- Shaxmat efiri: `shaxmat.js` (bot: alfa-beta, 3 daraja) + `chess-lib.js` (chess.js 1.4.0, BSD-2). Efir chatida «ha»: birinchi yozgan oq, ikkinchisi (20 s ichida) qora, bo'lmasa bot. Yurish 2 daqiqa, «taslim». Hech kim bo'lmasa bot o'zi bilan o'ynaydi, har o'yindan keyin yangi taklif.
- Shaxmat efiri: taklifdan keyin ekranda katta teskari sanoq (60 s, ikkinchi o'yinchi uchun 20 s), e'lonlar ekranda ham chiqadi. Instagram efiri: izohlar Graph API live_media + comments orqali o'qiladi (faqat Facebook Login kaliti EAA, biznes yoki ijodkor akkaunti Facebook sahifaga ulangan); Instagram efiriga API orqali yozib bo'lmaydi. Efir manzili: Instagram Live Producer (instagram.com) manzili va kaliti.

## Birlashgan versiya (2026-12-31)
`multfilm` va `multfilm-tarmoq` endi bir xil: Yomg'ir haykaltarosh, YouTube/Instagram/TikTok, jonli efir va shaxmat bitta APK'da. Yangi ish `multfilm` shoxida davom etadi.
- `hayvon.js`: 10 ta realistik hayvonning chopish, sakrash, gapirish, salom, raqs, o'tirish, ishlash va uxlash harakatlari (suyaklar formula bilan).
- Video 2K va 4K gacha. Chizish oynasi butun ekranda, ikki barmoq bilan kattalashadi (`Droid.toliq`).

## Claude boshqaruvi
`boshqar.js` ilova ochiq turganda `public.multfilm_sync` (Supabase, `server/multfilm/sxema.sql`) orqali `multfilm.buyruq` navbatidan amallarni olib bajaradi, natija, `multfilm.holat` va surat (JPEG base64) qaytaradi. Telefon ulash: ilovadagi kodni egasi Claude'ga yozadi, `multfilm.qurilma` da `ok = true` qilinadi. Obyektni `"id":"@Nomi"` bilan ham ko'rsatsa bo'ladi. Joylash (`joyla`) faqat egasi suhbatda aniq aytganda.

## Oynalar va Avto video
- `oyna.css`, `oyna.js`: bosh oyna, pastki bo'limlar, har bo'limga tegishli varaqlar (`Oyna.TB`). Uslub asosiy `<style>` dan keyin yuklanadi.
- `avto.js`: Avto video. Buyurtma `yoqlama` omborining `zavod` shoxidagi `ish.json` ga yoziladi, tayyor video `avto` relizidan `Tarmoq.java` `olib` bilan yuklab olinadi. GitHub kaliti faqat telefonda (`localStorage` `avto_v1`).
- Claude amallari: `avtovideo`, `avtoroyxat`, `avtotayyor`, `avtomontaj`, `bosh`.
- Mening ovozim: namuna telefonda (`avto_ovoz`). Server (`yoqlama`/`zavod`, `kalit.py`) bir martalik RSA kalit beradi, ilova namunani AES-GCM bilan shifrlab `ovoz-sir` shoxiga qo'yadi. Talaffuz Kokoro'dan, tus namunadan (Chatterbox VC).
