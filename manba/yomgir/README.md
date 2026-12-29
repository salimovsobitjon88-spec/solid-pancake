# Yomg'ir haykaltarosh (Rain Carves)
Yomg'ir tomchilari toshni notalarga mos yo'nadi, chaqmoqda ichidan jonli bo'ri chiqadi, 12 soniya, 30 kadr/s.
- `y.cpp`: ilova uchun manba, `kadr(W,H,kadr,AA)` RGBA qaytaradi. Yig'ish (`pip install ziglang`):
  `python3 -m ziglang c++ -target wasm32-wasi -mexec-model=reactor -O3 -ffast-math -msimd128 -fno-exceptions -fno-rtti -DNDEBUG -Wl,--export=kadr -Wl,--max-memory=1073741824 -Wl,-s y.cpp -o ../../app/src/main/assets/yomgir/y.wasm`
- `server.cpp`: kompyuter/server uchun: `g++ -O3 -march=native -ffast-math -fopenmp server.cpp -o r && ./r 1080 1920 0 360 1 2 kadr/f`
- `ovoz.py`: kuy, yomg'ir, chaqmoq, uvlash (`drops.txt` tomchi vaqtlari), natija `a.wav`.
- Yangi hayvon: `y.cpp` dagi `wolfb` (tana), `headd0` (bosh), `flow` (jun yo'nalishi), `coat` (rang) va kadr boshidagi `P.` (harakat) almashtiriladi.
- Oyna: `app/src/main/assets/yomgir/yomgir.js`. `index.html` da ikki qator: `<script src="yomgir/yomgir.js"></script>` va Fayl menyusidagi `Yomgir.och()`. index.html qayta yig'ilsa, shu ikki qator saqlanishi kerak.
