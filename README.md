# FocusGuard

Shaxsiy Android ilova: ilova qulfi, Instagram/TikTok limiti, reja va budilnik, xarajatlar, kundalik daftar.

## APK olish
1. Fayllarni GitHub repozitoriyning `main` shoxiga joylang.
2. **Actions → Build APK** tugashini kuting.
3. **Releases** bo'limidan `FocusGuard.apk` faylini yuklab o'rnating.

## Tuzilishi
`data/` Room, DataStore, shifrlangan sozlamalar • `limit/` vaqt hisobi • `service/` kuzatuv va blok
`alarm/` budilnik va 22:00 eslatma • `security/` barmoq izi/PIN • `diary/` sahifa chizish va eksport
`vm/` ViewModel • `ui/` Compose ekranlari

## Cheklovlar
- Telefon egasi Maxsus imkoniyatlar xizmatini o'chirsa yoki ilovani o'chirsa, blok ishlamaydi.
- Brauzer bloki faqat manzil satri taniladigan brauzerlarda (Chrome, Firefox, Samsung, Opera, Edge, Brave va boshqalar).
- `app/debug.keystore` faqat debug uchun; do'konga chiqarishda ishlatilmaydi.
