# Ovoz klonlash (Multfilm 3D)
1. Ilova → Dublyaj → «Ovoz klonlash»: namuna, rozilik, gaplar → «So'rov fayli» (`ovoz-sorov.json`).
2. `pip install pynacl; python3 klonla.py ovoz-sorov.json ovoz-javob.json` — so'rov bir martalik kalit bilan shifrlanib serverga boradi.
3. Ilova → «Tayyor ovozlarni qo'yish» → `ovoz-javob.json`.

Faqat o'z ovozingiz yoki egasi rozi bo'lgan ovoz uchun. Model: k2-fsa/OmniVoice.

Bir nechta ohang: so'rovda `namunalar` {nom: {namuna, matn}}, har gapda `ohang` nomi.
