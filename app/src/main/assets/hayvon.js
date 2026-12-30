/* Multfilm 3D: realistik hayvonlar uchun qo'shimcha harakatlar (chopish, sakrash, gapirish, salom, raqs, o'tirish, ishlash, uxlash).
   Modellarda faqat "turish" va "yurish" bor. Qolganini shu fayl suyaklarni hisoblab qo'yadi: oyoqlar FABRIK (IK), bo'yin, bosh, dum va tana alohida.
   oyoq: [old chap, old o'ng, orqa chap, orqa o'ng], har biri sondan tuyoqgacha bo'lgan suyaklar. qorin: yerdan qoringacha (metr). */
(() => {
  const T = {
    ot: { oyoq: [[13, 14, 15, 16, 17], [19, 20, 21, 22, 23], [26, 27, 28, 29, 30], [32, 33, 34, 35, 36]], boyin: [5, 6], bosh: [7, 8, 10], dum: [37, 38, 39, 40, 41, 42, 43, 44], qorin: .72 },
    sigir: { oyoq: [[5, 6, 7], [15, 16, 17], [20, 21, 22], [28, 29, 30]], boyin: [8], bosh: [9, 10, 11, 12, 13], dum: [23, 24, 25, 26], qorin: .62 },
    eshak: { oyoq: [[8, 9, 10, 11], [13, 14, 15, 16], [17, 18, 19, 20], [21, 22, 23, 24]], boyin: [5], bosh: [6], dum: [25, 26], qorin: .5 },
    tuya: { oyoq: [[17, 18, 19, 20], [23, 24, 25, 26], [34, 35, 36, 37, 38], [41, 42, 43, 44, 45]], boyin: [6, 7, 8], bosh: [9, 10, 11, 12, 13, 14], dum: [28, 29, 30, 31], qorin: .98 },
    qoy: { oyoq: [[16, 17, 18], [20, 21, 22], [6, 7, 8], [10, 11, 12]], boyin: [1], bosh: [2], dum: [14], qorin: .33 },
    echki: { oyoq: [[6, 7, 8], [11, 12, 13], [17, 18, 19], [21, 22, 23]], boyin: [4, 2], bosh: [3], dum: [24], qorin: .36, tik: -.95 },
    sher: { yirt: 1, oyoq: [[8, 9, 10, 11], [13, 14, 15, 16], [18, 19, 20], [22, 23, 24]], boyin: [5], bosh: [6], dum: [25, 26], qorin: .5, past: .36 },
    tulki: { yirt: 1, oyoq: [[13, 14, 15, 16], [18, 19, 20, 21], [23, 24, 25, 26], [27, 28, 29, 30]], boyin: [4, 5], bosh: [6, 7, 8, 9, 10, 11], dum: [31, 32, 33, 34], qorin: .2 },
    it: { yirt: 1, yotgan: 1, oyoq: [[19, 20, 21, 22], [24, 25, 26, 27], [34, 35, 36, 37], [38, 39, 40, 41]], boyin: [4, 5], bosh: [6, 7, 8, 11, 12, 13, 14, 15, 16], jag: 8, dum: [29, 30, 31, 32, 33], qorin: .4, tov: [.04, .2, -.32] },
    bori: { yirt: 1, yotgan: 1, oyoq: [[14, 15, 16, 17], [19, 20, 21, 22], [24, 25, 26, 27], [28, 29, 30, 31]], boyin: [8, 9], bosh: [10, 11, 12], jag: 12, dum: [0, 1, 2, 3, 4], qorin: .4, tov: [.04, .24, -.42] },
  };
  const sin = Math.sin, PI = Math.PI, qis = (a, b, c) => Math.max(b, Math.min(c, a)), sil = (x) => { x = qis(x, 0, 1); return x * x * (3 - 2 * x); };
  // Oyoqni yon ko'rinishda (y, z) nishonga yetkazadi; bo'g'inlar yerga kirmaydi
  function fabrik(p, y, z, pol) {
    const n = p.length - 1, L = p.slice(1).map((q, i) => Math.hypot(q[0] - p[i][0], q[1] - p[i][1]) || 1e-4), h = p[0].slice(), j = L.reduce((a, b) => a + b, 0);
    const m = Math.hypot(y - h[0], z - h[1]), k = m > j * .995 ? j * .995 / m : 1; y = h[0] + (y - h[0]) * k; z = h[1] + (z - h[1]) * k;
    const tort = (a, b, l) => { const d = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1e-5; return [a[0] + (b[0] - a[0]) * l / d, a[1] + (b[1] - a[1]) * l / d]; };
    for (let t = 0; t < 14; t++) {
      p[n] = [y, z]; for (let i = n - 1; i >= 0; i--) { p[i] = tort(p[i + 1], p[i], L[i]); if (p[i][0] < pol) p[i][0] = pol; }
      p[0] = h.slice(); for (let i = 1; i <= n; i++) p[i] = tort(p[i - 1], p[i], L[i - 1]);
    }
    return p;
  }
  function yarat(THREE, ildiz, tur) {
    const c = T[tur]; if (!c) return null;
    const M = THREE.Matrix4, V = THREE.Vector3, S = []; let A;
    ildiz.traverse((b) => { if (b.isBone) { const i = +b.name.replace(/\D/g, ""); S[i] = b; } });
    if (!S.length || c.oyoq.flat().some((i) => !S[i])) return null;
    const ota = S.find(Boolean).parent; A = new M(); for (let o = ota; o && o !== ildiz; o = o.parent) { o.updateMatrix(); A.premultiply(o.matrix); }
    const Ai = A.clone().invert(), saq = S.map((b) => b && [b.position.clone(), b.quaternion.clone(), b.scale.clone()]);
    const rol = new Map(); c.oyoq.forEach((o, i) => o.forEach((b) => rol.set(b, i))); [...c.boyin, ...c.bosh, ...c.dum].forEach((b) => rol.set(b, 9));
    const atrof = (p, x, y = 0, z = 0) => new M().makeTranslation(p.x, p.y, p.z).multiply(new M().makeRotationFromEuler(new THREE.Euler(x, y, z, "YXZ"))).multiply(new M().makeTranslation(-p.x, -p.y, -p.z));
    const qoy = (i, D) => { const b = S[i], m = new M().compose(...saq[i]); m.premultiply(A).premultiply(D).premultiply(Ai); m.decompose(b.position, b.quaternion, b.scale); };
    return {
      // Mikser yozishidan oldin suyaklarni o'z joyiga qaytaradi (mikser faqat o'zgarganini yozadi)
      tikla() { S.forEach((b, i) => { b.position.copy(saq[i][0]); b.quaternion.copy(saq[i][1]); b.scale.copy(saq[i][2]); }); },
      eslab() { S.forEach((b, i) => { saq[i][0].copy(b.position); saq[i][1].copy(b.quaternion); saq[i][2].copy(b.scale); }); },
      // Qaysi tayyor harakat asos bo'ladi: [nomi, vaqti] yoki null (o'zi yetarli)
      asos(act, l) { return act === "yur" || (act === "uxla" && c.yotgan) || (act === "tur" && !c.yotgan) ? null : c.yotgan ? ["yurish", 0] : ["turish", act === "otir" || act === "ishla" ? l : 0]; },
      qoy(act, l, ogiz) {
        const J = S.map((b, i) => saq[i][0].clone().applyMatrix4(A));
        const O = c.oyoq.map((o) => o.map((i) => J[i])), son = O[2][0].clone().add(O[3][0]).multiplyScalar(.5), yel = O[0][0].clone().add(O[1][0]).multiplyScalar(.5), H = son.y, uz = yel.z - son.z;
        const tov = O.map((o, i) => { const f = o[o.length - 1]; return c.tov ? [c.tov[0], c.tov[i < 2 ? 1 : 2]] : [f.y, f.z]; });
        const E = O.map((o) => o.slice(1).reduce((a, p, i) => a + Math.hypot(p.y - o[i].y, p.z - o[i].z), 0));
        let egil = 0, yon = 0, ogma = 0, dy = 0, dz = 0, bo = 0, by = 0, bh = 0, hy = 0, hz = 0, dx = .0, ds = sin(l * 2.2) * .12, og = 0, pol = .035 * H; const kaft = [0, 0, 0, 0], yoyil = [0, 0, 0, 0];
        const tik = c.tik || 0, nafas = sin(l * 1.9) * .006 * H;
        const otir = () => { const q = c.past || .58, t = Math.min(.86, Math.asin(qis(q * H / uz, 0, .8))); egil = -t; dy = -q * H + nafas; pol = .09 * H; dz = uz * (1 - Math.cos(t)) * .6; const ys = son.z + dz + uz * Math.cos(t); tov[0][1] = tov[1][1] = ys + .02 * H; tov[2][1] = tov[3][1] = son.z + dz + .42 * H; yoyil[2] = -.09 * H; yoyil[3] = .09 * H; bo = t * .55; bh = t * .3; };
        const yot = () => { dy = -(c.qorin - .02 * H) + nafas; tov[0][1] = yel.z + .1 * H; tov[1][1] = yel.z + .22 * H; tov[2][1] = son.z + .42 * H; tov[3][1] = son.z + .34 * H; yoyil[0] = -.07 * H; yoyil[1] = .07 * H; yoyil[2] = -.13 * H; yoyil[3] = .13 * H; };
        const bosh = (nish) => { // bo'yinni bosh "nish" balandlikka tushguncha egadi
          const zan = [...c.boyin, c.bosh[0]].map((i) => J[i]), hol = (a) => { let D = new M().multiply(atrof(son, egil)); D.premultiply(new M().makeTranslation(0, dy, dz)); for (let i = 0; i < c.boyin.length; i++) D = D.multiply(atrof(zan[i], a / c.boyin.length)); return zan[zan.length - 1].clone().applyMatrix4(D).y; };
          let a = 0, b = 2; for (let i = 0; i < 12; i++) { const o = (a + b) / 2; hol(o) > nish ? a = o : b = o; } return Math.min(a, c.yirt ? .75 : c.boyin.length > 1 ? 1.3 : 1); };
        if (act === "tur") { dy = nafas; hy = sin(l * .7) * .12; }
        else if (act === "chop") {
          const f = l * (H > .9 ? 1.9 : 2.5), q = .52 * E[2], faza = [.52, .62, .02, .12];
          egil = sin((f + .1) * 2 * PI) * .1; dy = (Math.cos((f + .32) * 2 * PI) * .5 + .3) * .1 * H; bo = tik * .7 - egil * .8 + .06; ds = .1 * sin(f * 2 * PI); dx = -.45;
          faza.forEach((z, i) => { const u = ((f - z) % 1 + 1) % 1, D = .38, m = (i < 2 ? yel.z : son.z) + (i < 2 ? .08 : -.02) * H; if (u < D) tov[i][1] = m + q * (1 - 2 * u / D); else { const s = (u - D) / (1 - D); tov[i][1] = m - q * Math.cos(s * PI); tov[i][0] += sin(s * PI) * .34 * E[i] + (s < .5 ? sin(s * 2 * PI) * .05 * H : 0); kaft[i] = sin(s * PI) * 1.1; } });
        } else if (act === "sakra") {
          const u = l / 1.35 % 1, h = u > .26 && u < .74 ? (u - .26) / .48 : -1, b = h < 0 ? 0 : 4 * h * (1 - h);
          const cho = h < 0 ? (u <= .26 ? sil(u / .2) * (1 - sil((u - .2) / .06)) : sin(sil((u - .74) / .26) * PI)) : 0;
          dy = b * .62 * H - cho * .2 * H; egil = h < 0 ? 0 : -.34 * Math.cos(h * PI); bo = tik * .7 - egil * .5; dx = -.4 * b;
          if (h >= 0) tov.forEach((t, i) => { t[0] += b * .62 * H + b * .3 * E[i]; t[1] += (i < 2 ? 1 : -1) * Math.cos(h * PI) * -.12 * H * (i < 2 ? -1 : 1) + (i < 2 ? .1 : .12) * H * b; kaft[i] = b * .8; });
        } else if (act === "gapir") {
          bo = tik - .12 + sin(l * 2.6) * .05; bh = sin(l * 5.2) * .07; hy = sin(l * 1.3) * .22; hz = sin(l * 1.7) * .08; dy = nafas; ds = sin(l * 7) * .35;
          og = ogiz >= 0 ? ogiz * .5 : Math.max(0, sin(l * 13) * .5 + sin(l * 7.3) * .4) * .4; bh -= og * .25;
        } else if (act === "salom") {
          const k = sin(l * 7); if (c.yirt) otir(); else { bo = tik * .8 + .1 + Math.max(0, sin(l * 2.4)) * .28; }
          const x = c.yirt ? tov[1][1] : yel.z; tov[1] = [c.yirt ? .72 * E[1] + k * .1 * E[1] : .5 * E[1] + k * .08 * E[1], x + .6 * E[1]]; kaft[1] = -.5 + k * .3; hz = .16; hy = sin(l * 1.6) * .1; ds = sin(l * 9) * .5;
        } else if (act === "raqs") {
          const f = l * 1.25, a = sin(f * 2 * PI); [0, 1, 2, 3].forEach((i) => { const w = Math.max(0, i === 0 || i === 3 ? a : -a); tov[i][0] += w * .3 * E[i]; tov[i][1] += (i < 2 ? .12 : .08) * H * w; kaft[i] = w * .7; });
          dy = Math.abs(a) * .05 * H; yon = sin(f * PI) * .2; ogma = a * .05; egil = -.04; bo = tik - .15 + Math.abs(a) * .16; hy = -yon * .8; hz = a * .14; ds = a * .6; dx = -.3;
        } else if (act === "otir") {
          if (c.yirt) otir(); else { yot(); bo = tik * .8; } hy = sin(l * .6) * .25; bh += sin(l * 1.1) * .04; ds = sin(l * 3) * .3;
        } else if (act === "uxla") {
          yot(); if (c.yirt) { tov[0][1] = yel.z + .55 * H; tov[1][1] = yel.z + .5 * H; }
          bo = bosh(c.yirt ? .2 * H : .22 * H); bh = -bo * .85; hy = .35; ds = 0;
        } else if (act === "ishla") {
          if (c.yirt) { egil = .13; dy = -.05 * H; bo = bosh(.5 * H); bh = -.1 + sin(l * 9) * .04;
            [0, 1].forEach((i) => { const u = (l * 2.6 + i * .5) % 1, b = u < .5 ? u * 2 : 2 - u * 2; tov[i][1] = yel.z + (.42 - .55 * sil(b)) * E[i]; tov[i][0] += u < .5 ? 0 : sin((u - .5) * 2 * PI) * .3 * E[i]; kaft[i] = sin(u * 2 * PI) * .5; }); ds = sin(l * 9) * .4;
          } else { bo = bosh(.3 * H); bh = -bo * .55 + sin(l * 8) * .03; hy = sin(l * .8) * .16; hz = sin(l * 8) * .03; tov[0][1] += .1 * H; ds = sin(l * 2.5) * .35; }
        }
        const B = new M().makeTranslation(0, dy, dz).multiply(atrof(son, egil, yon, ogma));
        O.forEach((o, i) => {
          const h = o[0].clone().applyMatrix4(B), f0 = o[o.length - 1], bosh0 = o.map((p) => { const q = p.clone().applyMatrix4(B); return [q.y, q.z]; }), p = fabrik(bosh0, tov[i][0], tov[i][1], act === "sakra" || act === "chop" ? -9 : pol), n = o.length - 1;
          o.forEach((q, k) => {
            let a = k < n ? Math.atan2(p[k + 1][1] - p[k][1], p[k + 1][0] - p[k][0]) - Math.atan2(o[k + 1].z - q.z, o[k + 1].y - q.y) : kaft[i]; a = Math.atan2(sin(a), Math.cos(a));
            const s = k / n, x = h.x * (1 - s) + f0.x * s + (q.x - (o[0].x * (1 - s) + f0.x * s)) + yoyil[i] * sin(s * PI * .6);
            qoy(c.oyoq[i][k], new M().makeTranslation(x, p[k][0], p[k][1]).multiply(new M().makeRotationX(a)).multiply(new M().makeTranslation(-q.x, -q.y, -q.z)));
          });
        });
        let D = B.clone(); c.boyin.forEach((i) => { D = D.multiply(atrof(J[i], bo / c.boyin.length, (by + hy * .4) / c.boyin.length)); qoy(i, D); });
        D = D.multiply(atrof(J[c.bosh[0]], bh, hy * .6, hz)); c.bosh.forEach((i) => qoy(i, i === c.jag && og ? D.clone().multiply(atrof(J[c.bosh[0]], og)) : D));
        D = B.clone(); if (egil < -.3 || act === "uxla" || (act === "otir" && !c.yirt)) D = D.multiply(atrof(J[c.dum[0]], egil < -.3 ? -egil * .9 : .1)); 
        c.dum.forEach((i, k) => { D = D.multiply(atrof(J[i], dx / c.dum.length, ds / Math.sqrt(c.dum.length))); qoy(i, D); });
        S.forEach((b, i) => { if (!rol.has(i)) qoy(i, B); });
      },
    };
  }
  window.Hayvon = { yarat, bor: (k) => !!T[k] };
})();
