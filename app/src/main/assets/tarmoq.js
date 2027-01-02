/* Multfilm 3D: videoni YouTube, Instagram va TikTok'ga ilovaning o'zidan yuklash.
   Claude ham, server ham kerak emas: kalitlar shu telefonda saqlanadi, so'rovlar Java tomonida (TarmoqDroid) bajariladi. */
(() => {
  const D = window.TarmoqDroid || null, K = "tarmoq_v1", PORT = 8723, QAYT = "http://127.0.0.1:" + PORT + "/tiktok/", QAYT_G = "http://127.0.0.1:" + PORT + "/google/";
  const MB = 1024 * 1024;
  // ---- saqlash ----
  const ol = () => { try { return JSON.parse(localStorage.getItem(K)) || {}; } catch { return {}; } };
  const qoy = (f) => { const s = ol(); f(s); try { localStorage.setItem(K, JSON.stringify(s)); } catch {} return s; };
  // ---- kichik yordamchilar ----
  const E = (t, p = {}, ...b) => { const e = Object.assign(document.createElement(t), p); e.append(...b.flat(Infinity).filter((x) => x != null && x !== false)); return e; };
  const matn = (t, s = "") => E("p", { textContent: t, style: "margin:6px 0;line-height:1.45;color:var(--mut);user-select:text;-webkit-user-select:text;overflow-wrap:anywhere;" + s });
  const bosh = (t) => E("div", { textContent: t, style: "font-weight:700;font-size:15px;margin:16px 0 4px" });
  const tug = (t, f, ikki) => { const b = E("button", { className: "big" + (ikki ? " alt" : ""), textContent: t, style: "width:100%;min-height:44px;margin-top:8px" }); b.onclick = async () => { if (b.disabled) return; b.disabled = true; try { await f(b); } catch (e) { xabar(e.message || String(e)); } b.disabled = false; }; return b; };
  // Ommaga ko'rinadigan ish: ikkinchi bosishda bajariladi
  const ikkiBos = (t, savol, f, ikki) => { let v = 0, s; const b = tug(t, async () => { if (!v) { v = 1; b.textContent = savol; s = setTimeout(() => { v = 0; b.textContent = t; }, 6000); return; } clearTimeout(s); v = 0; b.textContent = t; await f(b); }, ikki); return b; };
  const maydon = (q, joy, qator = 1, max = 2200) => E(qator > 1 ? "textarea" : "input", { value: q || "", placeholder: joy, rows: qator, maxLength: max, autocomplete: "off", spellcheck: false, style: "width:100%;margin:6px 0;padding:10px;border-radius:8px;background:var(--box);color:inherit;border:1px solid var(--fld);user-select:text;-webkit-user-select:text;touch-action:auto" });
  const belgi = (t, yoqilgan = false) => { const c = E("input", { type: "checkbox", checked: yoqilgan }); return [c, E("label", { style: "display:flex;gap:8px;align-items:center;margin:8px 0" }, c, t)]; };
  const tanlov = (v) => E("select", { style: "width:100%;margin:6px 0;padding:10px;border-radius:8px;background:var(--box);color:inherit;border:1px solid var(--fld)" }, v.map(([q, t]) => E("option", { value: q, textContent: t })));
  const chiziq = () => { const i = E("div", { style: "height:6px;background:var(--or);border-radius:3px;width:0;transition:width .2s" }); return [E("div", { style: "background:var(--box);border-radius:3px;margin-top:8px" }, i), (x) => { i.style.width = Math.max(0, Math.min(1, x)) * 100 + "%"; }]; };
  const kut = (ms) => new Promise((r) => setTimeout(r, ms));
  const mb = (n) => (n / 1e6).toFixed(1) + " MB";
  const san = (n) => String(n || "").replace(/[^A-Za-z0-9._-]/g, "_");
  const forma = (o) => Object.entries(o).filter(([, v]) => v != null).map(([k, v]) => encodeURIComponent(k) + "=" + encodeURIComponent(v)).join("&");
  const tasodif = (n) => { const a = crypto.getRandomValues(new Uint8Array(n)); return Array.from(a, (b) => "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~"[b % 66]).join(""); };
  const b64url256 = async (t) => btoa(String.fromCharCode(...new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(t))))).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
  const hex256 = async (t) => Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(t))), (b) => b.toString(16).padStart(2, "0")).join("");
  async function nusxa(t, dedi) { try { await navigator.clipboard.writeText(t); } catch { const a = E("textarea", { value: t, style: "position:fixed;opacity:0" }); document.body.append(a); a.select(); document.execCommand("copy"); a.remove(); } xabar(dedi || "Nusxalandi"); }

  // ---- Java bilan aloqa ----
  let sana = 0; const kutilgan = new Map();
  function _j(id, j) { const k = kutilgan.get(id); if (!k) return; kutilgan.delete(id); let r; try { r = JSON.parse(j); } catch { r = { s: 0, x: "javob o'qilmadi" }; } k.ha(r); }
  function _jarayon(id, n) { const k = kutilgan.get(id); k && k.p && k.p(n); }
  function yangiId(p) { const id = "t" + ++sana; return [id, new Promise((ha) => kutilgan.set(id, { ha, p }))]; }
  const tahlil = (r) => { if (r.s === 0) throw Error("Internetga ulanib bo'lmadi" + (r.x ? ": " + r.x : "")); try { r.j = r.b ? JSON.parse(r.b) : {}; } catch { r.j = null; } return r; };
  async function so(usul, url, { h = {}, tana = "" } = {}) { const [id, p] = yangiId(); D.http(id, usul, url, JSON.stringify(h), tana); return tahlil(await p); }
  async function bolak(usul, url, h, manba, boshi, uzunlik, jarayon) { const [id, p] = yangiId(jarayon); D.yukla(id, usul, url, JSON.stringify(h), manba, boshi, uzunlik); return tahlil(await p); }
  async function formaYukla(url, maydonlar, faylMaydoni, nom, manba, jarayon) { const [id, p] = yangiId(jarayon); D.forma(id, url, JSON.stringify(maydonlar), faylMaydoni, nom, manba); return tahlil(await p); }
  const xatoMatni = (r, nima) => { const j = r.j || {}, e = j.error; let t = typeof e === "string" ? (j.error_description || e) : e && (e.error_user_msg || e.message || e.code); return (nima ? nima + ": " : "") + String(t || r.b || "HTTP " + r.s).slice(0, 300); };

  // ---- Video manbasi ----
  let V = null, oyna, ich, xab, tab = ol().tab || "yt", ishlayapti = false;
  const xabar = (t) => { if (!xab) return; xab.textContent = t || ""; xab.hidden = !t; if (t) xab.scrollIntoView({ block: "nearest" }); };
  async function blobniYoz(blob, nom) {
    if (!D.yozBosh(nom)) throw Error("Telefonda joy yetmadi");
    try {
      for (let p = 0; p < blob.size; p += 786432) {
        const v = new Uint8Array(await blob.slice(p, p + 786432).arrayBuffer()); let s = "";
        for (let d = 0; d < v.length; d += 8190) s += String.fromCharCode.apply(null, v.subarray(d, d + 8190));
        if (!D.yoz(p, btoa(s))) throw Error("Telefon xotirasi to'ldi");
      }
    } finally { D.yozOxir(); }
  }
  function _tanlandi(m, nom, hajm) { if (!m) return; if (!(Number(hajm) > 0)) return xabar("Video hajmi aniqlanmadi, boshqa joydan tanlab ko'ring"); V = { manba: m, nom: nom || "video.mp4", hajm: Number(hajm) }; chiz(); }

  // ================= YouTube =================
  const YT = {
    async token() {
      const y = ol().yt || {};
      if (!y.rt) throw Error("Avval YouTube akkauntini ulang");
      if (y.at && y.exp > Date.now() + 60000) return y.at;
      const r = await so("POST", "https://oauth2.googleapis.com/token", { h: { "Content-Type": "application/x-www-form-urlencoded" }, tana: forma({ client_id: y.cid, client_secret: y.sec, refresh_token: y.rt, grant_type: "refresh_token" }) });
      if (r.s !== 200 || !r.j?.access_token) { if (r.j?.error === "invalid_grant") throw Error("YouTube ruxsati tugagan. Sozlamalarda «Uzish»ni bosib, qayta ulang. Google loyihasi «Testing» holatida bo'lsa, ruxsat 7 kunda tugaydi"); throw Error(xatoMatni(r, "Google")); }
      qoy((s) => { s.yt.at = r.j.access_token; s.yt.exp = Date.now() + (r.j.expires_in || 3600) * 1000; });
      return r.j.access_token;
    },
    qabul(r) { const m = /bytes=0-(\d+)/.exec(r.h?.range || ""); return m ? Number(m[1]) + 1 : 0; },
    async holat(joy, at) {
      const r = await so("PUT", joy, { h: { Authorization: "Bearer " + at, "Content-Range": "bytes */" + V.hajm } });
      if (r.s === 200 || r.s === 201) return { tugadi: true, id: r.j?.id };
      if (r.s === 308) return { pos: YT.qabul(r) };
      return {};
    },
    ulanmagan() {
      const y = ol().yt || {}, cid = maydon(y.cid, "Client ID (…apps.googleusercontent.com)"), sec = maydon(y.sec, "Client secret");
      const qolda = maydon("", "Brauzer ilovaga qaytmasa: manzil satridagi to'liq havolani shu yerga qo'ying", 2, 2000);
      return [matn("YouTube kanalingizni bir marta ulaysiz. Google Cloud'da «Desktop app» turidagi kalit oling (qo'llanma pastda). Bu kalit bilan video yuklash ham, izohlarga javob ham ishlaydi."),
        cid, sec, tug("YouTube'ga kirish", async () => {
          const c = cid.value.trim(), s = sec.value.trim(); if (!c.endsWith(".apps.googleusercontent.com") || !s) throw Error("Client ID va Client secret'ni to'liq nusxalang");
          const ver = tasodif(64), hol = tasodif(24);
          qoy((x) => { x.yt = { cid: c, sec: s, ver, hol }; });
          if (!D.tingla(PORT)) throw Error("Telefonda " + PORT + "-port band. Ilovani qayta ochib ko'ring");
          D.brauzer("https://accounts.google.com/o/oauth2/v2/auth?" + forma({ client_id: c, redirect_uri: QAYT_G, response_type: "code", scope: "https://www.googleapis.com/auth/youtube.upload https://www.googleapis.com/auth/youtube.force-ssl", access_type: "offline", prompt: "consent", state: hol, code_challenge: await b64url256(ver), code_challenge_method: "S256" }));
          xabar("Brauzerda YouTube kanalingiz bor Google akkauntini tanlab, ruxsat bering. «Google bu ilovani tekshirmagan» desa, «Advanced» → «Go to …» ni bosing. Keyin shu ilovaga qayting");
        }), qolda, tug("Havolani tekshirish", () => YT.qaytdi(qolda.value.trim()), 1), qollanma("yt")];
    },
    async qaytdi(havola) {
      let u; try { u = new URL(havola); } catch { return xabar("Havola noto'g'ri"); }
      D.toxta(); const y = ol().yt || {}, q = u.searchParams;
      if (q.get("error")) return xabar(q.get("error") === "access_denied" ? "Ruxsat berilmadi" : "Google: " + q.get("error"));
      if (!q.get("code")) return xabar("Havolada kod yo'q");
      if (q.get("state") !== y.hol) return xabar("Havola bu so'rovga tegishli emas. «YouTube'ga kirish»ni qaytadan bosing");
      try {
        const r = await so("POST", "https://oauth2.googleapis.com/token", { h: { "Content-Type": "application/x-www-form-urlencoded" }, tana: forma({ client_id: y.cid, client_secret: y.sec, code: q.get("code"), redirect_uri: QAYT_G, grant_type: "authorization_code", code_verifier: y.ver }) });
        if (!r.j?.access_token) throw Error(xatoMatni(r, "Google") + (r.j?.error === "invalid_client" ? ". Kalit turi «Desktop app» bo'lishi kerak" : ""));
        if (!r.j.refresh_token) throw Error("Google uzoq muddatli ruxsat bermadi. Qayta kirib ko'ring");
        qoy((s) => { Object.assign(s.yt, { at: r.j.access_token, rt: r.j.refresh_token, exp: Date.now() + r.j.expires_in * 1000 }); delete s.yt.ver; delete s.yt.hol; });
        try { const k = await so("GET", "https://www.googleapis.com/youtube/v3/channels?part=snippet&mine=true", { h: { Authorization: "Bearer " + r.j.access_token } }); const it = k.j?.items?.[0]; qoy((s) => { s.yt.kanal = it ? it.snippet.title : "(kanal topilmadi)"; s.yt.kid = it?.id; }); if (!it) xabar("Bu Google akkauntida YouTube kanal yo'q. Avval YouTube ilovasida kanal oching"); } catch {}
        if (!xab.textContent || xab.hidden) xabar("YouTube ulandi"); tab = "yt"; chiz();
      } catch (e) { xabar(e.message); }
    },
    asosiy() {
      const y = ol().yt, nomi = maydon((V?.nom || "").replace(/\.[^.]+$/, "").replace(/[_-]+/g, " "), "Sarlavha (100 belgigacha)", 1, 100), tavsif = maydon("", "Tavsif", 4, 5000), teg = maydon("", "Teglar, vergul bilan: multfilm, 3d, uzbek", 1, 400);
      const kor = tanlov([["public", "Ochiq (hammaga)"], ["unlisted", "Havola orqali"], ["private", "Yopiq (faqat men)"]]);
      const [bola, bolaL] = belgi("Bolalar uchun mo'ljallangan (YouTube talab qiladi)"), [ch, yangi] = chiziq();
      return [matn("Kanal: " + (y.kanal || "ulangan")), matn("15 daqiqadan uzun video (3 soat va undan ko'p) uchun kanal telefon raqami bilan tasdiqlangan bo'lishi kerak: youtube.com/verify. Yuklash paytida ekran o'chmaydi, internet uzilsa o'zi davom etadi.", "font-size:12px"), nomi, tavsif, teg, kor, bolaL, ch,
        ikkiBos("YouTube'ga yuklash", "Yuklaymi? Tanlangan ko'rinish bilan chiqadi", async (b) => {
          if (!V) throw Error("Avval videoni tanlang"); if (!nomi.value.trim()) throw Error("Sarlavha yozing");
          await ish(b, async () => {
            let at = await YT.token();
            const meta = { snippet: { title: nomi.value.trim().slice(0, 100), description: tavsif.value, tags: teg.value.split(",").map((t) => t.trim()).filter(Boolean).slice(0, 30), categoryId: "1" }, status: { privacyStatus: kor.value, selfDeclaredMadeForKids: bola.checked } };
            // Uzilib qolgan yuklash bo'lsa (shu video, 6 kundan yangi), qolgan joyidan davom etadi
            const d = ol().yt.davom; let joy = null, pos = 0;
            if (d && d.manba === V.manba && d.hajm === V.hajm && Date.now() - d.vaqt < 6 * 864e5) {
              const h = await YT.holat(d.joy, at).catch(() => null);
              if (h && h.tugadi) { qoy((s) => { delete s.yt.davom; }); tarix("YouTube", "https://youtu.be/" + h.id); return xabar("Bu video oldin yuklangan ekan: https://youtu.be/" + h.id); }
              if (h && h.pos != null) { joy = d.joy; pos = h.pos; xabar("Oldingi yuklash " + Math.round(pos / V.hajm * 100) + "% dan davom etadi"); }
            }
            if (!joy) {
              xabar("YouTube'ga ulanmoqda...");
              const r = await so("POST", "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status", { h: { Authorization: "Bearer " + at, "Content-Type": "application/json; charset=UTF-8", "X-Upload-Content-Length": String(V.hajm), "X-Upload-Content-Type": "video/mp4" }, tana: JSON.stringify(meta) });
              joy = r.h?.location; if (r.s !== 200 || !joy) throw Error(xatoMatni(r, "YouTube"));
              qoy((s) => { s.yt.davom = { joy, manba: V.manba, hajm: V.hajm, vaqt: Date.now() }; });
            }
            // 16 MB bo'laklar: har bo'lakdan keyin YouTube qancha olganini aytadi, uzilsa o'sha joydan qayta yuboriladi
            const C = 16 * MB; let urinish = 0, u = null;
            while (true) {
              const n = Math.min(C, V.hajm - pos); let r;
              try { r = await bolak("PUT", joy, { Authorization: "Bearer " + at, "Content-Type": "video/mp4", "Content-Range": `bytes ${pos}-${pos + n - 1}/${V.hajm}` }, V.manba, pos, n, (k) => { yangi((pos + k) / V.hajm); xabar("Yuborilmoqda: " + ((pos + k) / V.hajm * 100).toFixed(1) + "% (" + mb(pos + k) + " / " + mb(V.hajm) + ")"); }); }
              catch { r = { s: 0 }; }
              if (r.s === 200 || r.s === 201) { u = r; break; }
              if (r.s === 308) { pos = YT.qabul(r); urinish = 0; continue; }
              if (r.s === 404 || r.s === 410) { qoy((s) => { delete s.yt.davom; }); throw Error("YouTube yuklash sessiyasi tugagan. Qayta bosing, yuklash boshidan boshlanadi"); }
              if (r.s === 401) { qoy((s) => { s.yt.exp = 0; }); at = await YT.token(); continue; }
              if (r.s && r.s < 500 && r.s !== 429) throw Error(xatoMatni(r, "YouTube"));
              if (++urinish > 20) throw Error("Internet uzildi. «YouTube'ga yuklash»ni qayta bosing, yuklash " + Math.round(pos / V.hajm * 100) + "% dan davom etadi");
              xabar("Internet uzildi, " + Math.min(60, urinish * 5) + " soniyadan keyin davom etadi..."); await kut(Math.min(60, urinish * 5) * 1000);
              try { at = await YT.token(); const h = await YT.holat(joy, at); if (h.tugadi) { u = { j: { id: h.id } }; break; } if (h.pos != null) pos = h.pos; } catch {}
            }
            qoy((s) => { delete s.yt.davom; });
            if (!u.j?.id) throw Error(xatoMatni(u, "YouTube"));
            tarix("YouTube", "https://youtu.be/" + u.j.id);
            xabar("YouTube'ga yuklandi: https://youtu.be/" + u.j.id + ". YouTube videoni bir necha daqiqa qayta ishlaydi");
          });
        }),
        tug("YouTube ilovasida ochish", () => V ? D.ulash(V.manba, "com.google.android.youtube") : xabar("Avval videoni tanlang"), 1),
        sozlama("yt", "YouTube", y.kanal)];
    },
  };

  // ================= Instagram =================
  const IG = {
    tur: (t) => (t.startsWith("EAA") ? "fb" : "ig"),
    baza: (t) => (t === "fb" ? "https://graph.facebook.com/" : "https://graph.instagram.com/"),
    async tok() {
      const g = ol().ig || {}; if (!g.tok) throw Error("Avval Instagram kalitini kiriting");
      if (g.tur === "ig" && Date.now() - (g.sana || 0) > 7 * 864e5) {
        try { const r = await so("GET", "https://graph.instagram.com/refresh_access_token?" + forma({ grant_type: "ig_refresh_token", access_token: g.tok })); if (r.j?.access_token) { qoy((s) => { s.ig.tok = r.j.access_token; s.ig.sana = Date.now(); }); return r.j.access_token; } } catch {}
      }
      return g.tok;
    },
    async api(usul, yol, p = {}) {
      const g = ol().ig, t = await IG.tok(), url = IG.baza(g.tur) + yol;
      const r = usul === "GET" ? await so("GET", url + (url.includes("?") ? "&" : "?") + forma({ ...p, access_token: t })) : await so("POST", url, { h: { "Content-Type": "application/x-www-form-urlencoded" }, tana: forma({ ...p, access_token: t }) });
      if (r.s >= 400 || r.j?.error) { const x = Error(xatoMatni(r, "Instagram")); x.r = r; throw x; }
      return r.j;
    },
    // Bir nechta Instagram akkaunti: faol akkaunt s.ig da, qolganlari s.igSaqlangan[nom] da, har biri o'z kaliti bilan
    akkauntlar: () => { const s = ol(); return [...(s.ig?.nom ? [s.ig.nom] : []), ...Object.keys(s.igSaqlangan || {})]; },
    almash(nom) {
      qoy((s) => { const k = s.igSaqlangan || {}; if (!k[nom] || s.ig?.nom === nom) return; if (s.ig?.nom) k[s.ig.nom] = s.ig; s.ig = k[nom]; delete k[nom]; s.igSaqlangan = k; });
    },
    // Hamma akkaunt kalitini yangilab turadi (kalit 60 kun yashaydi, 7 kunda bir yangilanadi), faol bo'lmaganlarini ham
    async yangilaHamma() {
      if (!D || IG.yangilanyapti) return; IG.yangilanyapti = true;
      try {
        for (const nom of IG.akkauntlar()) {
          const s0 = ol(), g = s0.ig?.nom === nom ? s0.ig : s0.igSaqlangan?.[nom]; if (!g || g.tur !== "ig" || Date.now() - (g.sana || 0) < 7 * 864e5) continue;
          let r; try { r = await so("GET", "https://graph.instagram.com/refresh_access_token?" + forma({ grant_type: "ig_refresh_token", access_token: g.tok })); } catch { continue; }
          const joy = (s) => s.ig?.nom === nom ? s.ig : s.igSaqlangan?.[nom];
          if (r.j?.access_token) qoy((s) => { const x = joy(s); if (x && x.tok === g.tok) { x.tok = r.j.access_token; x.sana = Date.now(); delete x.eski; } });
          else if (r.s === 400 || r.s === 401) qoy((s) => { const x = joy(s); if (x && x.tok === g.tok) x.eski = 1; });
        }
      } finally { IG.yangilanyapti = false; }
    },
    qoshish() { qoy((s) => { if (s.igBosqich) { delete s.igBosqich[1]; delete s.igBosqich[3]; } if (s.ig?.nom) { s.igSaqlangan = { ...(s.igSaqlangan || {}), [s.ig.nom]: s.ig }; delete s.ig; s.igQosh = true; } }); },
    akkPanel() {
      const r = IG.akkauntlar(); if (!r.length) return null;
      const sel = r.length > 1 ? tanlov(r.map((n) => { const s = ol(), g = s.ig?.nom === n ? s.ig : s.igSaqlangan?.[n]; return [n, "@" + n + (g?.eski ? " (kalit eskirgan, qayta ulang)" : "")]; })) : null;
      if (sel) { sel.value = ol().ig?.nom || r[0]; sel.onchange = () => { IG.almash(sel.value); xabar("Faol akkaunt: @" + sel.value); chiz(); }; }
      return E("div", { style: "border:1px solid #444;border-radius:8px;padding:8px;margin:6px 0" }, matn(r.length > 1 ? "Akkauntlar (" + r.length + "). Yuklash, izohlar va efir tanlangan akkauntda bo'ladi:" : "Ulangan akkaunt: @" + r[0]), sel,
        tug("+ Yana Instagram akkaunt qo'shish", () => { IG.qoshish(); chiz(); }));
    },
    // Kalitni tekshirib, akkauntni ulaydi. Hammasi telefon va Instagram orasida, oraliq server yo'q
    async ula(tok) {
      tok = String(tok || "").replace(/\s+/g, ""); if (!/^(IG|EAA)[A-Za-z0-9_-]{40,}$/.test(tok)) throw Error("Bu Instagram kaliti emas. Kalit «IG» yoki «EAA» bilan boshlanadigan uzun yozuv, uni to'liq nusxalang");
      const tur = IG.tur(tok), oldingi = ol().ig; qoy((s) => { s.ig = { tok, tur, sana: Date.now() }; });
      try {
        if (tur === "ig") { let m = await IG.api("GET", "me", { fields: "user_id,username" }); if (Array.isArray(m.data)) m = m.data[0]; qoy((s) => { s.ig.id = String(m.user_id || m.id); s.ig.nom = m.username; }); }
        else {
          // Yangi Meta ilovalari «Unified login» kalitini beradi: akkaunt me/assigned_instagram_accounts da turadi. Eski Facebook kalitida esa sahifa orqali topiladi
          let a = [], xato;
          try { a = ((await IG.api("GET", "me/assigned_instagram_accounts", { fields: "id,username" })).data || []).filter((x) => x.id && x.username); } catch (e) { xato = e; }
          if (!a.length) try { a = ((await IG.api("GET", "me/accounts", { fields: "name,instagram_business_account{id,username}" })).data || []).map((p) => p.instagram_business_account).filter(Boolean); } catch (e) { xato = xato || e; }
          if (!a.length) throw xato || Error("Bu kalitda Instagram akkaunt topilmadi. Meta'da akkauntga «Instagram Tester» berilib, taklif qabul qilinganini tekshiring");
          qoy((s) => { s.ig.id = a[0].id; s.ig.nom = a[0].username; s.ig.boshqa = a.map((x) => [x.id, x.username]); });
        }
      } catch (e) { qoy((s) => { if (oldingi?.nom) s.ig = oldingi; else delete s.ig; }); throw e; }
      qoy((s) => { s.igQosh = false; if (s.igSaqlangan) delete s.igSaqlangan[s.ig.nom]; });
      xabar("@" + ol().ig.nom + " ulandi. Endi videoni shu yerdan joylaysiz"); chiz();
    },
    ulanmagan() {
      const t = maydon("", "yoki kalitni shu yerga qo'ying", 2, 1000), s0 = ol(), bosqich = s0.igBosqich || {};
      const ortga = s0.igQosh && Object.keys(s0.igSaqlangan || {}).length ? tug("Bekor qilish", () => { const n = Object.keys(ol().igSaqlangan)[0]; qoy((s) => { s.ig = s.igSaqlangan[n]; delete s.igSaqlangan[n]; s.igQosh = false; }); chiz(); }, 1) : null;
      const qadam = (n, nom, izoh, tugma, url) => {
        const c = E("input", { type: "checkbox", checked: !!bosqich[n], style: "width:22px;height:22px;flex:none" }); c.onchange = () => qoy((s) => { s.igBosqich = { ...(s.igBosqich || {}), [n]: c.checked }; });
        return E("div", { style: "border:1px solid var(--fld);border-radius:10px;padding:10px;margin-top:10px" }, E("label", { style: "display:flex;gap:10px;align-items:center;font-weight:700" }, c, n + ". " + nom), izoh.map((x) => matn(x)), url ? tug(tugma, () => D.brauzer(url), 1) : null);
      };
      return [bosh(s0.igQosh ? "Yana bir akkauntni ulash" : "Instagram'ni ulash"), matn("Bir marta ulanadi. Keyin ilova videoni Instagram'ga o'zi joylaydi: Claude ham, pullik xizmat ham kerak emas. Kalit faqat shu telefonda saqlanadi va o'zi yangilanib turadi."), s0.igQosh ? matn("2-qadam qayta kerak emas: bitta Meta ilovasi hamma akkauntingizga yetadi. 1, 3 va 4-qadamni bajaring.") : null, ortga,
        qadam(1, "Akkauntni Professional qiling", ["Instagram ilovasida: Sozlamalar → «Akkaunt turi va vositalar» → «Professional akkauntga o'tish» → Creator. Bepul. Akkaunt ochiq (public) bo'lsin."], "Instagram'ni ochish", "https://www.instagram.com/accounts/convert_to_professional_account/"),
        qadam(2, "Meta'da ilova oching", ["Facebook akkaunt bilan kiring. «Create app» → nom va email → «Manage messaging & content on Instagram» → «Next» → «Create app». Biznes so'rasa, hozircha ulamaslikni tanlang.", "Sahifa kichik ko'rinsa, brauzer menyusida «Kompyuter versiyasi»ni yoqing."], "Meta sahifasini ochish", "https://developers.facebook.com/apps/creation/"),
        qadam(3, "Kalit oling", ["Ilovangizda «Use cases» → «Customize» → «API setup with Unified login» (eski ilovalarda «API setup with Instagram login»).", "«Generate access tokens» → «Add account» → akkaunt nomini yozib, Instagram Tester qilib taklif qiling. Taklifni pastdagi «Taklifni qabul qilish sahifasi»da qabul qiling.", "Meta sahifasini yangilang, akkaunt yonidagi «Generate token» → «Copy». Kalit bir marta ko'rsatiladi."], "Ilovalarim sahifasini ochish", "https://developers.facebook.com/apps/"),
        E("div", { style: "border:1px solid var(--fld);border-radius:10px;padding:10px;margin-top:10px" }, E("div", { textContent: "4. Kalitni qo'ying", style: "font-weight:700" }),
          tug("Nusxalangan kalit bilan ulash", async () => { let k = t.value; if (!k.trim()) k = D.bufer ? D.bufer() : ""; if (!k.trim()) throw Error("Nusxalangan kalit topilmadi. Uni maydonga barmoq bilan bosib turib qo'ying"); xabar("Tekshirilmoqda..."); await IG.ula(k); }), t),
        E("details", { style: "margin-top:12px" }, E("summary", { textContent: "Akkaunt qo'shilmayaptimi?", style: "font-weight:600;padding:6px 0" }),
          matn("Meta'dagi ilovangizda «App roles» → «Roles» → «Add people» → «Instagram Tester» → akkaunt nomini yozing."), matn("Keyin Instagram saytida taklifni qabul qiling: «Apps and websites» → «Tester invites» → «Accept». So'ng 3-qadamni takrorlang."),
          tug("Taklifni qabul qilish sahifasi", () => D.brauzer("https://www.instagram.com/accounts/manage_access/"), 1)),
        E("div", { style: "border-top:1px solid var(--fld);margin-top:14px;padding-top:8px" }, bosh("Ulamasdan joylash"), matn("Video Instagram ilovasiga o'tadi, u yerda o'zingiz «Ulashish»ni bosasiz. Kalit kerak emas."),
          tug("Instagram ilovasida ochish", () => V ? D.ulash(V.manba, "com.instagram.android") : xabar("Avval tepada videoni tanlang"), 1),
          window.Insta ? tug("Claude serveri orqali ulash", () => { yop(); Insta.och(); }, 1) : null)];
    },
    // Instagram kaliti bilan Meta faylni o'zi yuklab oladi, shuning uchun videoga vaqtinchalik ochiq havola kerak. Biri ishlamasa, ikkinchisi
    async havola(yangi) {
      const nom = san(V.nom).replace(/(\.mp4)?$/i, ".mp4"), j = (n) => { yangi(n / V.hajm * 0.6); xabar("Video yuborilmoqda: " + Math.round(n / V.hajm * 100) + "%"); }, xatolar = [];
      const yollar = [
        async () => { const r = await formaYukla("https://litterbox.catbox.moe/resources/internals/api.php", { reqtype: "fileupload", time: "12h" }, "fileToUpload", nom, V.manba, j); if (r.s !== 200) throw Error("HTTP " + r.s); return (r.b || "").trim(); },
        ...(V.hajm < 95e6 ? [async () => { const r = await formaYukla("https://tmpfiles.org/api/v1/upload", {}, "file", nom, V.manba, j); return String(r.j?.data?.url || "").replace(/^http:/, "https:").replace("tmpfiles.org/", "tmpfiles.org/dl/"); }] : []),
        ...(V.hajm < 125e6 ? [async () => { const r = await formaYukla("https://uguu.se/upload", {}, "files[]", nom, V.manba, j); return String(r.j?.files?.[0]?.url || ""); }] : []),
      ];
      for (const y of yollar) try { const u = await y(); if (/^https:\/\/\S+$/.test(u)) return u; throw Error("havola kelmadi"); } catch (e) { xatolar.push(e.message); }
      throw Error("Video vaqtinchalik havolaga chiqmadi (" + xatolar.join("; ") + "). Birozdan keyin qayta urinib ko'ring yoki «Instagram ilovasida ochish»ni bosing");
    },
    async kuzat(cid, yangi) {
      for (let i = 0; i < 60; i++) {
        const s = await IG.api("GET", cid, { fields: "status_code,status" });
        if (s.status_code === "FINISHED") return;
        if (s.status_code === "ERROR" || s.status_code === "EXPIRED") throw Error("Instagram videoni qabul qilmadi: " + (s.status || s.status_code) + ". Video MP4 (H.264), 3 soniyadan 15 daqiqagacha, 9:16 bo'lishi kerak");
        xabar("Instagram videoni tayyorlamoqda... (" + (i + 1) * 5 + " s)"); yangi && yangi(0.7 + Math.min(0.29, i / 120)); await kut(5000);
      }
      throw Error("Instagram juda uzoq tayyorlayapti. Birozdan keyin profilingizni tekshiring");
    },
    async rupload(uri, t, yangi) {
      const u = await bolak("POST", uri, { Authorization: "OAuth " + t, offset: "0", file_size: String(V.hajm) }, V.manba, 0, V.hajm, (n) => { yangi(n / V.hajm * 0.7); xabar("Instagram'ga yuborilmoqda: " + Math.round(n / V.hajm * 100) + "%"); });
      if (u.s >= 300 || u.j?.success === false || u.j?.error) throw Error(xatoMatni(u, "Instagram yuklash"));
    },
    asosiy() {
      const g = ol().ig, izoh = maydon("", "Post matni va heshteglar (30 tagacha)", 4, 2200), [lenta, lentaL] = belgi("Lentada ham ko'rinsin", true), [ch, yangi] = chiziq();
      const akkTanlov = g.boshqa && g.boshqa.length > 1 ? tanlov(g.boshqa.map(([i, n]) => [i, "@" + n])) : null;
      if (akkTanlov) { akkTanlov.value = g.id; akkTanlov.onchange = () => qoy((s) => { s.ig.id = akkTanlov.value; s.ig.nom = (s.ig.boshqa.find((x) => x[0] === akkTanlov.value) || [])[1]; }); }
      const hamma = IG.akkauntlar().length > 1 ? IG.akkauntlar().map((n) => { const [c, l] = belgi("@" + n, n === g.nom); return [n, c, l]; }) : [];
      return [IG.akkPanel(), hamma.length ? E("div", { style: "margin:8px 0" }, matn("Qaysi akkauntlarga joylansin?"), hamma.map((x) => x[2])) : matn("Akkaunt: @" + g.nom + (g.tur === "fb" ? " (Meta kaliti orqali)" : "")), hamma.length ? null : akkTanlov, izoh, lentaL, ch,
        ikkiBos("Instagram'ga joylash", "Joylaymi? Darrov hammaga ko'rinadi", async (b) => {
          if (!V) throw Error("Avval videoni tanlang");
          if ((izoh.value.match(/#[^\s#]+/g) || []).length > 30) throw Error("Heshteg 30 tadan oshmasin");
          await ish(b, async () => {
            const asl = ol().ig.nom, kimga = hamma.length > 1 ? hamma.filter(([, c]) => c.checked).map(([n]) => n) : [asl], natija = []; let havola = "", ok = 0;
            if (!kimga.length) throw Error("Kamida bitta akkauntni belgilang");
            for (const [i, nom] of kimga.entries()) {
              IG.almash(nom); const old = kimga.length > 1 ? "(" + (i + 1) + "/" + kimga.length + ") @" + nom + ": " : "";
              try {
                const g = ol().ig, t = await IG.tok(), p = { media_type: "REELS", caption: izoh.value, share_to_feed: lenta.checked ? "true" : "false" }; let cid = null;
                if (g.tur === "fb") { xabar(old + "Instagram'ga ulanmoqda..."); const k = await IG.api("POST", g.id + "/media", { ...p, upload_type: "resumable" }); if (!k.uri) throw Error("Instagram yuklash manzilini bermadi"); await IG.rupload(k.uri, t, yangi); cid = k.id; }
                else { havola ||= await IG.havola(yangi); xabar(old + "Instagram videoni olmoqda..."); cid = (await IG.api("POST", g.id + "/media", { ...p, video_url: havola })).id; }
                await IG.kuzat(cid, yangi); xabar(old + "Joylanmoqda...");
                const m = await IG.api("POST", g.id + "/media_publish", { creation_id: cid }); yangi(1); ok++;
                let link = ""; try { link = (await IG.api("GET", m.id, { fields: "permalink" })).permalink || ""; } catch {}
                tarix("Instagram", link || "@" + nom); natija.push("@" + nom + " ga joylandi" + (link ? ": " + link : ""));
              } catch (e) { if (kimga.length === 1) throw e; natija.push("@" + nom + ": " + e.message); }
            }
            IG.almash(asl); xabar(natija.join("\n"));
          });
        }),
        tug("Instagram ilovasida ochish", () => V ? D.ulash(V.manba, "com.instagram.android") : xabar("Avval videoni tanlang"), 1),
        sozlama("ig", "Instagram", "@" + g.nom)];
    },
  };

  // ================= TikTok =================
  const TT = {
    async token() {
      const t = ol().tt || {}; if (!t.rt) throw Error("Avval TikTok akkauntini ulang");
      if (t.at && t.exp > Date.now() + 60000) return t.at;
      const r = await so("POST", "https://open.tiktokapis.com/v2/oauth/token/", { h: { "Content-Type": "application/x-www-form-urlencoded" }, tana: forma({ client_key: t.key, client_secret: t.sec, grant_type: "refresh_token", refresh_token: t.rt }) });
      if (!r.j?.access_token) throw Error(xatoMatni(r, "TikTok") + ". Kerak bo'lsa, sozlamalarda uzib, qayta ulang");
      qoy((s) => { Object.assign(s.tt, { at: r.j.access_token, rt: r.j.refresh_token || s.tt.rt, exp: Date.now() + r.j.expires_in * 1000 }); });
      return r.j.access_token;
    },
    async api(yol, tana, get) {
      const at = await TT.token(), url = "https://open.tiktokapis.com" + yol;
      const r = get ? await so("GET", url, { h: { Authorization: "Bearer " + at } }) : await so("POST", url, { h: { Authorization: "Bearer " + at, "Content-Type": "application/json; charset=UTF-8" }, tana: JSON.stringify(tana || {}) });
      const kod = r.j?.error?.code;
      if (r.s >= 400 || (kod && kod !== "ok")) {
        const izoh = { unaudited_client_can_only_post_to_private_accounts: "Tekshiruvdan o'tmagan ilova faqat yopiq (private) akkauntga joylay oladi. TikTok'da akkauntni vaqtincha yopiq qiling yoki «Qoralamaga» usulini tanlang", spam_risk_too_many_pending_share: "Kutilayotgan qoralamalar ko'p (24 soatda 5 ta). Avval TikTok ilovasidagi qoralamalarni joylang", scope_not_authorized: "Bu ruxsat berilmagan. TikTok dasturchi sahifasida kerakli ruxsatni qo'shib, qayta ulang", access_token_invalid: "TikTok kaliti eskirgan, qayta ulang" }[kod];
        throw Error(izoh || xatoMatni(r, "TikTok"));
      }
      return r.j.data || {};
    },
    ulanmagan() {
      const t = ol().tt || {}, key = maydon(t.key, "Client key"), sec = maydon(t.sec, "Client secret"), [toliq, toliqL] = belgi("Ilovamda «Direct Post» (video.publish) ham yoqilgan", !!t.toliq);
      const qolda = maydon("", "Brauzer ochilmasa: manzil satridagi to'liq havolani shu yerga qo'ying", 2, 2000);
      return [matn("TikTok dasturchi sahifasida ilova ochib, Client key va secret olasiz (qo'llanma pastda). Login Kit'dagi Redirect URI aynan shunday bo'lsin:"),
        E("div", { textContent: QAYT, style: "font:600 14px monospace;margin:6px 0;user-select:text;-webkit-user-select:text" }), tug("Redirect URI'ni nusxalash", () => nusxa(QAYT), 1),
        key, sec, toliqL,
        tug("TikTok'ga kirish", async () => {
          const k = key.value.trim(), s = sec.value.trim(); if (!k || !s) throw Error("Client key va secret'ni kiriting");
          const ver = tasodif(64), hol = tasodif(24);
          qoy((x) => { x.tt = { key: k, sec: s, toliq: toliq.checked, ver, hol }; });
          if (!D.tingla(PORT)) throw Error("Telefonda " + PORT + "-port band. Ilovani qayta ochib ko'ring");
          const scope = "user.info.basic,video.upload" + (toliq.checked ? ",video.publish" : "");
          D.brauzer("https://www.tiktok.com/v2/auth/authorize/?" + forma({ client_key: k, scope, response_type: "code", redirect_uri: QAYT, state: hol, code_challenge: await hex256(ver), code_challenge_method: "S256" }));
          xabar("Brauzerda TikTok'ga kirib, ruxsat bering. Keyin shu ilovaga qayting");
        }),
        qolda, tug("Havolani tekshirish", () => TT.qaytdi(qolda.value.trim()), 1), qollanma("tt")];
    },
    async qaytdi(havola) {
      let u; try { u = new URL(havola); } catch { return xabar("Havola noto'g'ri"); }
      D.toxta(); const t = ol().tt || {}, q = u.searchParams;
      if (q.get("error")) return xabar("TikTok: " + (q.get("error_description") || q.get("error")));
      if (!q.get("code")) return xabar("Havolada kod yo'q");
      if (q.get("state") !== t.hol) return xabar("Havola bu so'rovga tegishli emas. «TikTok'ga kirish»ni qaytadan bosing");
      try {
        const r = await so("POST", "https://open.tiktokapis.com/v2/oauth/token/", { h: { "Content-Type": "application/x-www-form-urlencoded" }, tana: forma({ client_key: t.key, client_secret: t.sec, code: q.get("code"), grant_type: "authorization_code", redirect_uri: QAYT, code_verifier: t.ver }) });
        if (!r.j?.access_token) throw Error(xatoMatni(r, "TikTok"));
        qoy((s) => { Object.assign(s.tt, { at: r.j.access_token, rt: r.j.refresh_token, exp: Date.now() + r.j.expires_in * 1000, ruxsat: r.j.scope || "" }); delete s.tt.ver; delete s.tt.hol; });
        try { const i = await TT.api("/v2/user/info/?fields=open_id,display_name", null, true); qoy((s) => { s.tt.nom = i.user?.display_name || "ulangan"; }); } catch { qoy((s) => { s.tt.nom = "ulangan"; }); }
        xabar("TikTok ulandi"); tab = "tt"; chiz();
      } catch (e) { xabar(e.message); }
    },
    bolaklar(n) { if (n < 5 * MB) return [n, 1]; let c = Math.max(10 * MB, Math.ceil(n / 1000)); c = Math.min(c, 64 * MB); return [c, Math.max(1, Math.floor(n / c))]; },
    async yubor(url, yangi) {
      const [c, k] = TT.bolaklar(V.hajm);
      for (let i = 0; i < k; i++) {
        const b0 = i * c, uz = i === k - 1 ? V.hajm - b0 : c;
        let r;
        for (let urin = 0; urin < 3; urin++) {
          r = await bolak("PUT", url, { "Content-Type": "video/mp4", "Content-Range": `bytes ${b0}-${b0 + uz - 1}/${V.hajm}` }, V.manba, b0, uz, (n) => { yangi((b0 + n) / V.hajm * 0.9); xabar("TikTok'ga yuborilmoqda: " + Math.round((b0 + n) / V.hajm * 100) + "%"); });
          if (r.s === 201 || r.s === 206 || r.s === 200) break;
          if (r.s && r.s < 500) break; await kut(3000);
        }
        if (![200, 201, 206].includes(r.s)) throw Error(xatoMatni(r, "TikTok yuklash"));
      }
    },
    async kuzat(id, kutilgan, yangi) {
      for (let i = 0; i < 40; i++) {
        await kut(i < 5 ? 4000 : 10000);
        const s = await TT.api("/v2/post/publish/status/fetch/", { publish_id: id });
        if (s.status === "FAILED") throw Error("TikTok videoni qabul qilmadi: " + (s.fail_reason || "noma'lum sabab"));
        if (s.status === kutilgan || s.status === "PUBLISH_COMPLETE" || s.status === "SEND_TO_USER_INBOX") return s.status;
        xabar("TikTok videoni tayyorlamoqda..."); yangi(0.9 + Math.min(0.09, i / 400));
      }
      return "";
    },
    asosiy() {
      const t = ol().tt, toliq = (t.ruxsat || "").includes("video.publish");
      const usul = tanlov([["inbox", "Qoralamaga: TikTok ilovasida tugatib joylaysiz"], ...(toliq ? [["direct", "To'g'ridan-to'g'ri joylash"]] : [])]);
      const qism = E("div"), [ch, yangi] = chiziq(); let tugma;
      const izoh = maydon("", "Sarlavha va heshteglar", 3, 2200), [ai, aiL] = belgi("AI yordamida yasalgan (TikTok belgisi)");
      let kor = null, izohB = null, duet = null, stitch = null, yaratuvchi = null;
      async function chizUsul() {
        if (usul.value === "inbox") { qism.replaceChildren(matn("Video TikTok'dagi bildirishnomalarga (Inbox) tushadi. TikTok ilovasini ochib, bildirishnomani bosasiz, matn va musiqani qo'shib joylaysiz. 24 soatda 5 tagacha.")); tugma.textContent = "TikTok'ga yuborish"; return; }
        qism.replaceChildren(matn("Yuklanmoqda..."));
        try {
          yaratuvchi = await TT.api("/v2/post/publish/creator_info/query/", {});
          const nomlar = { PUBLIC_TO_EVERYONE: "Hammaga", MUTUAL_FOLLOW_FRIENDS: "Do'stlarga", FOLLOWER_OF_CREATOR: "Obunachilarga", SELF_ONLY: "Faqat menga" };
          kor = tanlov([["", "Kim ko'radi? (tanlang)"], ...(yaratuvchi.privacy_level_options || []).map((p) => [p, nomlar[p] || p])]);
          let a; [izohB, a] = belgi("Izohlarga ruxsat", !yaratuvchi.comment_disabled); izohB.disabled = !!yaratuvchi.comment_disabled;
          let b; [duet, b] = belgi("Duetga ruxsat", false); duet.disabled = !!yaratuvchi.duet_disabled;
          let c; [stitch, c] = belgi("Stitch'ga ruxsat", false); stitch.disabled = !!yaratuvchi.stitch_disabled;
          qism.replaceChildren(matn("Akkaunt: " + (yaratuvchi.creator_nickname || t.nom) + (yaratuvchi.max_video_post_duration_sec ? ". Eng uzun video: " + Math.round(yaratuvchi.max_video_post_duration_sec / 60) + " daqiqa" : "")), izoh, kor, a, b, c, aiL,
            matn("Ilova TikTok tekshiruvidan o'tmaguncha video faqat «Faqat menga» ko'rinishida chiqadi va akkaunt yopiq (private) bo'lishi kerak. Joylash bilan TikTok'ning musiqa foydalanish qoidalariga rozilik bildirasiz.", "font-size:12px"));
          tugma.textContent = "TikTok'ga joylash";
        } catch (e) { qism.replaceChildren(matn(e.message)); }
      }
      tugma = ikkiBos("TikTok'ga yuborish", "Yuboraymi?", async (b) => {
        if (!V) throw Error("Avval videoni tanlang");
        const direct = usul.value === "direct";
        if (direct && (!kor || !kor.value)) throw Error("Kim ko'rishini tanlang");
        await ish(b, async () => {
          const [c, k] = TT.bolaklar(V.hajm), source_info = { source: "FILE_UPLOAD", video_size: V.hajm, chunk_size: c, total_chunk_count: k };
          xabar("TikTok'ga ulanmoqda...");
          const d = direct
            ? await TT.api("/v2/post/publish/video/init/", { post_info: { title: izoh.value, privacy_level: kor.value, disable_comment: !izohB.checked, disable_duet: !duet.checked, disable_stitch: !stitch.checked, is_aigc: ai.checked, brand_content_toggle: false, brand_organic_toggle: false }, source_info })
            : await TT.api("/v2/post/publish/inbox/video/init/", { source_info });
          await TT.yubor(d.upload_url, yangi);
          const h = await TT.kuzat(d.publish_id, direct ? "PUBLISH_COMPLETE" : "SEND_TO_USER_INBOX", yangi); yangi(1);
          if (h === "PUBLISH_COMPLETE") { tarix("TikTok", "joylandi"); xabar("TikTok'ga joylandi. Ko'rinishi bir necha daqiqada yangilanadi"); }
          else if (h === "SEND_TO_USER_INBOX") { tarix("TikTok", "qoralamada"); xabar("Video TikTok bildirishnomalarida. TikTok ilovasini ochib, bildirishnomani bosing va joylang"); }
          else xabar("Video yuborildi, TikTok hali qayta ishlayapti. Birozdan keyin TikTok ilovasini tekshiring");
        });
      });
      usul.onchange = chizUsul; setTimeout(chizUsul);
      return [matn("Akkaunt: " + (t.nom || "ulangan")), usul, qism, ch, tugma,
        tug("TikTok ilovasida ochish", () => V ? D.ulash(V.manba, "com.zhiliaoapp.musically,com.ss.android.ugc.trill") : xabar("Avval videoni tanlang"), 1),
        sozlama("tt", "TikTok", t.nom)];
    },
  };

  // ================= AI (bepul Gemini kaliti yoki OpenAI-mos xizmat) =================
  const AI = {
    bor: () => !!ol().ai?.kalit,
    async model() {
      const a = ol().ai; if (a.model) return a.model;
      let tanlangan = "gemini-flash-latest";
      try {
        const r = await so("GET", "https://generativelanguage.googleapis.com/v1beta/models?pageSize=200", { h: { "x-goog-api-key": a.kalit } });
        const v = (r.j?.models || []).filter((m) => (m.supportedGenerationMethods || []).includes("generateContent")).map((m) => m.name.replace(/^models\//, ""))
          .filter((n) => /^gemini-[\d.]+-flash/.test(n) && !/lite|image|tts|live|audio|thinking|exp/.test(n));
        const son = (n) => parseFloat((/gemini-([\d.]+)/.exec(n) || [0, 0])[1]);
        v.sort((x, y) => son(y) - son(x) || /preview/.test(x) - /preview/.test(y) || x.length - y.length);
        if (v[0]) tanlangan = v[0];
      } catch {}
      qoy((s) => { s.ai.model = tanlangan; }); return tanlangan;
    },
    // xabarlar: [[rol, matn]], rol "user" yoki "model"
    async yoz(tizim, xabarlar) {
      const a = ol().ai; if (!a?.kalit) throw Error("Avval «AI» bo'limida bepul kalitni kiriting");
      if (a.tur === "oai") {
        const r = await so("POST", a.url.replace(/\/+$/, "") + "/chat/completions", { h: { Authorization: "Bearer " + a.kalit, "Content-Type": "application/json" }, tana: JSON.stringify({ model: a.model, messages: [{ role: "system", content: tizim }, ...xabarlar.map(([q, t]) => ({ role: q === "model" ? "assistant" : "user", content: t }))] }) });
        const t = r.j?.choices?.[0]?.message?.content; if (!t) throw Error(xatoMatni(r, "AI")); return t.trim();
      }
      const m = await AI.model();
      const r = await so("POST", "https://generativelanguage.googleapis.com/v1beta/models/" + m + ":generateContent", { h: { "x-goog-api-key": a.kalit, "Content-Type": "application/json" }, tana: JSON.stringify({ system_instruction: { parts: [{ text: tizim }] }, contents: xabarlar.map(([q, t]) => ({ role: q, parts: [{ text: t }] })) }) });
      if (r.s === 404) qoy((s) => { delete s.ai.model; });
      if (r.s === 429) throw Error("Bepul AI limiti tugadi, birozdan keyin (yoki ertaga) urinib ko'ring");
      const t = (r.j?.candidates?.[0]?.content?.parts || []).map((p) => p.text || "").join("").trim();
      if (!t) throw Error(r.j?.error ? xatoMatni(r, "Gemini") + (/location/i.test(r.b) ? ". Bu mamlakatda Gemini API ishlamayapti: «Boshqa xizmat»ni tanlang" : "") : "AI javob bermadi"); return t;
    },
    sozlash() {
      const a = ol().ai || {}, tur = tanlov([["gemini", "Google Gemini (bepul kalit)"], ["oai", "Boshqa xizmat (OpenAI-mos: Groq, OpenRouter, FreeLLMAPI)"]]); tur.value = a.tur || "gemini";
      const kalit = maydon("", "API kaliti", 1, 300), url = maydon(a.url || "https://api.groq.com/openai/v1", "Manzil (…/v1)", 1, 300), model = maydon(a.tur === "oai" ? a.model : "", "Model nomi (masalan llama-3.3-70b-versatile)", 1, 120);
      const qosh = E("div", {}, url, model); const kor = () => { qosh.hidden = tur.value !== "oai"; }; tur.onchange = kor; kor();
      return [matn("AI izohlarga javob yozadi va ilova ichidagi chatda savollaringizga javob beradi. Claude'ning bepul tarifiga ilova ulana olmaydi, shuning uchun bepul Gemini kaliti ishlatiladi."), tur, kalit, qosh,
        tug("Kalitni saqlash va sinash", async () => {
          const k = kalit.value.trim(); if (k.length < 20 || /\s/.test(k)) throw Error("Kalit to'liq nusxalanmagan");
          const eski = ol().ai; qoy((s) => { s.ai = { ...(eski || {}), tur: tur.value, kalit: k, ...(tur.value === "oai" ? { url: url.value.trim(), model: model.value.trim() } : { model: "" }) }; });
          try { const t = await AI.yoz("Bitta so'z bilan javob ber.", [["user", "Salom deb yoz"]]); xabar("AI ishlayapti (" + (ol().ai.model || "") + "): " + t.slice(0, 60)); kalit.value = ""; chiz(); }
          catch (e) { qoy((s) => { if (eski) s.ai = eski; else delete s.ai; }); throw e; }
        }), qollanma("ai")];
    },
    chat() {
      const a = ol().ai, tarixi = a.chat || [];
      const quti = E("div", { style: "display:flex;flex-direction:column;gap:6px;margin:8px 0" }, tarixi.length ? tarixi.map(([q, t]) => E("div", { textContent: t, style: "padding:8px 10px;border-radius:10px;max-width:88%;white-space:pre-wrap;line-height:1.45;user-select:text;-webkit-user-select:text;" + (q === "user" ? "align-self:flex-end;background:var(--sel);color:#fff" : "align-self:flex-start;background:var(--box)") })) : [matn("Savolingizni istalgan tilda yozing: o'zbekcha, inglizcha, nemischa, fransuzcha, ruscha. AI o'sha tilda javob beradi. Tilni «AI sozlamalari»da qat'iy belgilash ham mumkin.")]);
      const savol = maydon("", "Savol yozing...", 3, 4000);
      return [quti, savol,
        tug("Yuborish", async (b) => {
          const t = savol.value.trim(); if (!t) return; b.textContent = "AI yozmoqda...";
          const h = [...(ol().ai.chat || []), ["user", t]];
          try { const j = await AI.yoz(AI.tizimChat(), h.slice(-20)); qoy((s) => { s.ai.chat = [...h, ["model", j]].slice(-40); }); savol.value = ""; chiz(); }
          finally { b.textContent = "Yuborish"; }
        }),
        tarixi.length ? ikkiBos("Chatni tozalash", "Rostdan tozalansinmi?", async () => { qoy((s) => { s.ai.chat = []; }); chiz(); }, 1) : null,
        E("details", { style: "margin-top:16px" }, E("summary", { textContent: "AI sozlamalari", style: "font-weight:700;padding:8px 0" }),
          matn("Xizmat: " + (a.tur === "oai" ? a.url : "Google Gemini") + (a.model ? ", model " + a.model : "")),
          bosh("Javob tili"), matn("Chatda:"), (() => { const t = tanlov(AI.TILLAR); t.value = a.til || "avto"; t.onchange = () => qoy((s) => { s.ai.til = t.value; }); return t; })(),
          matn("Izohlarga javobda:"), (() => { const t = tanlov(AI.TILLAR); t.value = a.izohTil || "avto"; t.onchange = () => qoy((s) => { s.ai.izohTil = t.value; }); return t; })(),
          (() => { const k = maydon(a.kanal || "", "Kanalingiz haqida (AI izohlarga javobda shuni hisobga oladi): masalan, o'zbek tilidagi 3D multfilmlar, Panda seriali, har kuni yangi qism", 3, 1000); return [k, tug("Saqlash", () => { qoy((s) => { s.ai.kanal = k.value.trim(); }); xabar("Saqlandi"); }, 1)]; })(),
          ikkiBos("AI kalitini o'chirish", "Rostdan o'chsinmi?", async () => { qoy((s) => { delete s.ai; }); chiz(); }, 1),
          matn("Savollar va izohlar matni javob yozish uchun tanlangan AI xizmatiga yuboriladi. Bepul tarifda Google bu matnlardan o'z xizmatini yaxshilashda foydalanishi mumkin.", "font-size:12px")),
      ];
    },
    TILLAR: [["avto", "Savol yoki izoh tilida (avtomatik)"], ["uz", "O'zbekcha"], ["en", "English"], ["de", "Deutsch"], ["fr", "Français"], ["ru", "Русский"]],
    tilQoida(t, avto) { const n = { uz: "o'zbek (lotin yozuvi)", en: "ingliz", de: "nemis", fr: "fransuz", ru: "rus" }[t]; return n ? "Har doim faqat " + n + " tilida javob ber." : avto; },
    tizimChat: () => "Sen Multfilm 3D ilovasidagi yordamchisan. Foydalanuvchi kompyutersiz, faqat telefonda 3D multfilm yaratadi va YouTube, Instagram, TikTok'ga joylaydi. Qisqa va aniq javob ber. Bilmasang, bilmasligingni ayt. " + AI.tilQoida(ol().ai?.til, "Foydalanuvchi qaysi tilda yozsa (o'zbek, ingliz, nemis, fransuz, rus va boshqalar), o'sha tilda javob ber. U boshqa tilda javob so'rasa, o'sha tilda yoz.") + (ol().ai?.kanal ? " Kanal haqida: " + ol().ai.kanal : ""),
    tizimIzoh: () => "Sen video kanal egasi nomidan izohlarga javob yozasan. " + AI.tilQoida(ol().ai?.izohTil, "Izoh qaysi tilda yozilgan bo'lsa (o'zbek, ingliz, nemis, fransuz, rus va boshqalar), o'sha tilda javob ber.") + " 1-2 qisqa, samimiy gap. Havola, telefon raqam, narx va bajarib bo'lmaydigan va'da yozma. Izoh spam, reklama, haqorat yoki javobga arzimaydigan bo'lsa, faqat O'TKAZ deb yoz. Faqat javob matnini yoz." + (ol().ai?.kanal ? " Kanal haqida: " + ol().ai.kanal : ""),
  };

  // ================= Izohlar: YouTube va Instagram =================
  const IZ = {
    royxat: [], taymer: 0, holat: "",
    belgila: (k, id) => qoy((s) => { s.izoh = s.izoh || {}; s.izoh[k] = [id, ...(s.izoh[k] || [])].slice(0, 2000); }),
    korilgan: (id) => { const z = ol().izoh || {}; return (z.javob || []).includes(id) || (z.otkaz || []).includes(id); },
    async yuklaYT() {
      const y = ol().yt; if (!y?.rt) return [];
      const at = await YT.token(), h = { Authorization: "Bearer " + at };
      if (!y.kid) { const k = await so("GET", "https://www.googleapis.com/youtube/v3/channels?part=id&mine=true", { h }); const id = k.j?.items?.[0]?.id; if (!id) throw Error("YouTube kanal topilmadi"); qoy((s) => { s.yt.kid = id; }); }
      const kid = ol().yt.kid;
      const r = await so("GET", "https://www.googleapis.com/youtube/v3/commentThreads?" + forma({ part: "snippet,replies", allThreadsRelatedToChannelId: kid, maxResults: 50, order: "time", textFormat: "plainText" }), { h });
      if (r.s === 403 && /insufficient|scope/i.test(r.b)) throw Error("YouTube izohlariga ruxsat yo'q: YouTube sozlamalarida uzib, «Desktop app» kaliti bilan qayta kiring");
      if (r.s !== 200) throw Error(xatoMatni(r, "YouTube izohlar"));
      const v = (r.j.items || []).filter((t) => { const c = t.snippet.topLevelComment.snippet; return c.authorChannelId?.value !== kid && !(t.replies?.comments || []).some((x) => x.snippet.authorChannelId?.value === kid) && !IZ.korilgan("yt:" + t.id); });
      const ids = [...new Set(v.map((t) => t.snippet.videoId))].slice(0, 50), nomlar = {};
      if (ids.length) try { const q = await so("GET", "https://www.googleapis.com/youtube/v3/videos?" + forma({ part: "snippet", id: ids.join(",") }), { h }); (q.j?.items || []).forEach((x) => { nomlar[x.id] = x.snippet.title; }); } catch {}
      return v.map((t) => { const c = t.snippet.topLevelComment.snippet; return { k: "yt:" + t.id, p: "YouTube", id: t.id, kim: c.authorDisplayName, matn: c.textOriginal || c.textDisplay, video: nomlar[t.snippet.videoId] || "", vaqt: c.publishedAt }; });
    },
    async yuklaIG() {
      const g = ol().ig; if (!g?.tok) return [];
      const m = await IG.api("GET", g.id + "/media", { fields: "id,caption,comments_count", limit: 15 }).catch((e) => { throw e; });
      const nat = [];
      for (const md of (m.data || []).filter((x) => x.comments_count > 0)) {
        let c; try { c = await IG.api("GET", md.id + "/comments", { fields: "id,text,username,timestamp,replies{username}", limit: 50 }); }
        catch (e) { throw Error(/permission|scope|#10|#200/i.test(e.message) ? "Instagram izohlariga ruxsat yo'q: kalitni instagram_business_manage_comments ruxsati bilan qayta oling va saqlang" : e.message); }
        for (const x of c.data || []) {
          if (x.username === g.nom || (x.replies?.data || []).some((r) => r.username === g.nom) || IZ.korilgan("ig:" + x.id)) continue;
          nat.push({ k: "ig:" + x.id, p: "Instagram", id: x.id, kim: "@" + (x.username || "?"), matn: x.text || "", video: (md.caption || "").slice(0, 80), vaqt: x.timestamp });
        }
      }
      return nat;
    },
    async yukla() {
      const xatolar = [], nat = [];
      for (const [f, n] of [[IZ.yuklaYT, "YouTube"], [IZ.yuklaIG, "Instagram"]]) { try { nat.push(...await f()); } catch (e) { xatolar.push(n + ": " + e.message); } }
      nat.sort((a, b) => String(b.vaqt).localeCompare(String(a.vaqt)));
      IZ.royxat = nat.slice(0, 40).map((x) => ({ ...x, javob: (IZ.royxat.find((o) => o.k === x.k) || {}).javob || "" }));
      return xatolar;
    },
    async yozJavob(x) { const t = await AI.yoz(AI.tizimIzoh(), [["user", (x.video ? "Video: " + x.video + "\n" : "") + "Izoh muallifi: " + x.kim + "\nIzoh: " + x.matn]]); return t.replace(/^["«]|["»]$/g, "").trim(); },
    async yubor(x, matn) {
      matn = matn.trim(); if (!matn) throw Error("Javob bo'sh");
      if (x.p === "YouTube") {
        const at = await YT.token();
        const r = await so("POST", "https://www.googleapis.com/youtube/v3/comments?part=snippet", { h: { Authorization: "Bearer " + at, "Content-Type": "application/json" }, tana: JSON.stringify({ snippet: { parentId: x.id, textOriginal: matn } }) });
        if (r.s !== 200) throw Error(xatoMatni(r, "YouTube"));
      } else await IG.api("POST", x.id + "/replies", { message: matn });
      IZ.belgila("javob", x.k); IZ.royxat = IZ.royxat.filter((o) => o.k !== x.k);
      qoy((s) => { s.izohTarix = [[Date.now(), x.p, x.kim, matn], ...(s.izohTarix || [])].slice(0, 30); });
    },
    // Avtomatik rejim: oyna ochiq turganda har 10 daqiqada yangi izohlarga javob yozib yuboradi
    async aylanish() {
      if (!ol().izohAvto || !oyna) return IZ.toxtat();
      let yuborildi = 0, xato = "";
      try {
        if (window.Droid && Droid.awake) Droid.awake(true);
        const x = await IZ.yukla(); if (x.length) xato = x.join(". ");
        for (const z of IZ.royxat.slice(0, 10)) {
          if (!ol().izohAvto) break;
          try { const j = await IZ.yozJavob(z); if (/^O.?TKAZ\.?$/i.test(j)) { IZ.belgila("otkaz", z.k); IZ.royxat = IZ.royxat.filter((o) => o.k !== z.k); continue; } await IZ.yubor(z, j.slice(0, 1000)); yuborildi++; await kut(4000); }
          catch (e) { xato = e.message; if (/limit/i.test(e.message)) break; }
        }
        IZ.holat = new Date().toLocaleTimeString("ru").slice(0, 5) + " tekshirildi, " + yuborildi + " ta javob yuborildi. " + xato;
      } catch (e) { IZ.holat = e.message; }
      if (tab === "iz") chiz();
      clearTimeout(IZ.taymer); IZ.taymer = setTimeout(IZ.aylanish, 10 * 60 * 1000);
    },
    toxtat() { clearTimeout(IZ.taymer); IZ.taymer = 0; if (window.Droid && Droid.awake && !ishlayapti) Droid.awake(false); },
    panel() {
      const s = ol(), ytOk = !!s.yt?.rt, igOk = !!s.ig?.tok;
      if (!ytOk && !igOk) return [matn("Avval YouTube yoki Instagram akkauntini ulang. Izohlarga javob uchun ikkalasi ham kerak emas, bittasi yetadi.")];
      if (!AI.bor()) return [matn("AI javob yozishi uchun «AI» bo'limida bepul kalitni kiriting. Kalitsiz ham izohlarni ko'rib, javobni o'zingiz yozib yuborishingiz mumkin.")].concat(IZ.ro());
      return IZ.ro();
    },
    ro() {
      const [avto, avtoL] = belgi("Avtomatik rejim: oyna ochiq turganda har 10 daqiqada yangi izohlarga AI o'zi javob yozib yuboradi", !!ol().izohAvto);
      avto.disabled = !AI.bor();
      avto.onchange = () => { qoy((s) => { s.izohAvto = avto.checked; }); if (avto.checked) { IZ.holat = "Tekshirilmoqda..."; IZ.aylanish(); } else { IZ.holat = ""; IZ.toxtat(); } chiz(); };
      const qatorlar = IZ.royxat.map((x) => {
        const t = maydon(x.javob, "Javob", 2, 1000); t.oninput = () => { x.javob = t.value; };
        return E("div", { style: "border-top:1px solid var(--fld);margin-top:12px;padding-top:8px" },
          E("div", { style: "font-weight:700" }, x.p + " · " + x.kim), x.video ? matn(x.video, "font-size:12px") : null, matn(x.matn, "color:var(--tx)"), t,
          E("div", { style: "display:flex;gap:6px" },
            AI.bor() ? tug("AI yozsin", async (b) => { b.textContent = "Yozmoqda..."; try { const j = await IZ.yozJavob(x); x.javob = /^O.?TKAZ\.?$/i.test(j) ? "" : j; t.value = x.javob; if (!x.javob) xabar("AI bu izohga javob kerak emas deb hisobladi"); } finally { b.textContent = "AI yozsin"; } }, 1) : null,
            ikkiBos("Yuborish", "Yuboraymi?", async () => { await IZ.yubor(x, t.value); xabar("Javob yuborildi"); chiz(); }),
            tug("O'tkazish", () => { IZ.belgila("otkaz", x.k); IZ.royxat = IZ.royxat.filter((o) => o.k !== x.k); chiz(); }, 1)));
      });
      const tarixi = (ol().izohTarix || []).slice(0, 5);
      return [avtoL, IZ.holat ? matn(IZ.holat, "font-size:12px") : null,
        tug(IZ.royxat.length ? "Yangilash" : "Javobsiz izohlarni ko'rish", async (b) => { b.textContent = "Yuklanmoqda..."; const x = await IZ.yukla(); xabar(x.length ? x.join(". ") : IZ.royxat.length ? IZ.royxat.length + " ta javobsiz izoh" : "Javobsiz izoh yo'q"); chiz(); }),
        IZ.royxat.length && AI.bor() ? tug("Hammasiga AI javob yozsin (yubormaydi)", async (b) => { for (const [i, x] of IZ.royxat.entries()) { b.textContent = "Yozmoqda " + (i + 1) + "/" + IZ.royxat.length; if (x.javob) continue; try { const j = await IZ.yozJavob(x); x.javob = /^O.?TKAZ\.?$/i.test(j) ? "" : j; } catch (e) { xabar(e.message); break; } } chiz(); }, 1) : null,
        qatorlar,
        tarixi.length ? [bosh("Oxirgi javoblar"), tarixi.map(([v, p, k, m]) => matn(new Date(v).toLocaleString("ru").slice(0, 17) + " · " + p + " · " + k + ": " + m))] : null,
        matn("Avtomatik javoblar sizning nomingizdan ommaga chiqadi. Juda ko'p bir xil javob YouTube va Instagram'da spam deb hisoblanishi mumkin.", "font-size:12px")];
    },
  };

  // ================= Jonli efir: telefon ekrani YouTube'ga (yoki istalgan RTMP manzilga) =================
  const EF = {
    holat: "", matn: "",
    sabab(r) { const x = r.j?.error?.errors?.[0]?.reason || ""; return { liveStreamingNotEnabled: "Kanalingizda jonli efir yoqilmagan. YouTube Studio → «Go live» (Jonli efir) ni bir marta oching va yoqing: birinchi marta 24 soat kutiladi", insufficientLivePermissions: "Bu kanalga jonli efir ruxsati yo'q. Kanal telefon raqami bilan tasdiqlangan bo'lishi kerak (youtube.com/verify)", livePermissionBlocked: "YouTube bu kanalda jonli efirni vaqtincha cheklagan" }[x] || xatoMatni(r, "YouTube"); },
    async youtubeOch(nomi, kor, bola) {
      const at = await YT.token(), h = { Authorization: "Bearer " + at, "Content-Type": "application/json" }, A = "https://www.googleapis.com/youtube/v3/";
      xabar("YouTube'da efir ochilmoqda...");
      const b = await so("POST", A + "liveBroadcasts?part=snippet,status,contentDetails", { h, tana: JSON.stringify({ snippet: { title: nomi, scheduledStartTime: new Date().toISOString() }, status: { privacyStatus: kor, selfDeclaredMadeForKids: bola }, contentDetails: { enableAutoStart: true, enableAutoStop: true, latencyPreference: "low", enableDvr: true } }) });
      if (b.s !== 200) throw Error(EF.sabab(b));
      const st = await so("POST", A + "liveStreams?part=snippet,cdn,contentDetails", { h, tana: JSON.stringify({ snippet: { title: nomi }, cdn: { frameRate: "variable", resolution: "variable", ingestionType: "rtmp" }, contentDetails: { isReusable: false } }) });
      if (st.s !== 200) throw Error(EF.sabab(st));
      const bog = await so("POST", A + "liveBroadcasts/bind?" + forma({ id: b.j.id, part: "id,contentDetails", streamId: st.j.id }), { h });
      if (bog.s !== 200) throw Error(EF.sabab(bog));
      const ing = st.j.cdn.ingestionInfo;
      qoy((s) => { s.efir = { id: b.j.id, vaqt: Date.now() }; });
      return ing.ingestionAddress.replace(/\/+$/, "") + "/" + ing.streamName;
    },
    async yop() {
      const e = ol().efir; if (!e?.id || !ol().yt?.rt) return;
      try { const at = await YT.token(); await so("POST", "https://www.googleapis.com/youtube/v3/liveBroadcasts/transition?" + forma({ broadcastStatus: "complete", id: e.id, part: "status" }), { h: { Authorization: "Bearer " + at } }); } catch {}
    },
    _efir(holat, matn) {
      EF.holat = holat; EF.matn = matn; xabar(matn);
      if (holat === "toxtadi" || holat === "xato") { if (window.Droid && Droid.awake) Droid.awake(false); EF.yop(); }
      if (tab === "ef") chiz();
    },
    panel() {
      const s = ol(), jonli = D.efirdami && D.efirdami() && EF.holat !== "toxtadi";
      if (jonli || EF.holat === "ulanmoqda") {
        const e = s.efir;
        return [matn(EF.matn || "Efir ketmoqda"), e?.id && Date.now() - e.vaqt < 864e5 ? matn("Efir havolasi: https://youtu.be/" + e.id + " (YouTube efirni bir necha soniyada ko'rsatadi)") : null,
          matn("Endi istalgan ilovaga yoki o'yinga o'tsangiz bo'ladi: telefon ekrani efirga ketaveradi. To'xtatish uchun shu yerga qayting yoki bildirishnomani bosing."),
          tug("♟ Shaxmat efirini ochish", () => window.Shaxmat ? Shaxmat.och() : xabar("Shaxmat moduli yuklanmadi")),
          ikkiBos("Efirni to'xtatish", "Rostdan to'xtatilsinmi?", async () => { D.efirToxtat(); EF.holat = "toxtadi"; xabar("Efir to'xtatilmoqda..."); })];
      }
      const yt = !!s.yt?.rt, manba = tanlov([...(yt ? [["yt", "YouTube kanalim (" + (s.yt.kanal || "ulangan") + ")"]] : []), ["rtmp", "Boshqa efir manzili (RTMP kalit)"]]);
      const nomi = maydon(s.efirNom || "", "Efir sarlavhasi", 1, 100), kor = tanlov([["public", "Ochiq (hammaga)"], ["unlisted", "Havola orqali"], ["private", "Yopiq (sinov uchun)"]]);
      const [bola, bolaL] = belgi("Bolalar uchun mo'ljallangan"), url = maydon("", "rtmp://... manzil va kalit. Instagram uchun: manzilni, bo'sh joy, keyin kalitni qo'ying", 2, 500);
      const yon = tanlov([["v", "Vertikal (telefon tik holatda)"], ["g", "Gorizontal (o'yinlar uchun)"]]), sifat = tanlov([["720", "720p (kam internet)"], ["1080", "1080p (tez internet kerak)"]]);
      const ovoz = tanlov([["mik", "Mikrofon ovozi"], ["ichki", "Telefon ichki ovozi (o'yin ovozi)"], ["ikkala", "Ikkalasi: mikrofon va o'yin ovozi"], ["yoq", "Ovozsiz"]]);
      const ytQ = E("div", {}, nomi, kor, bolaL), rtQ = E("div", {}, url); const almash = () => { ytQ.hidden = manba.value !== "yt"; rtQ.hidden = manba.value !== "rtmp"; }; manba.onchange = almash; almash();
      return [matn("Telefon ekrani va ovoz to'g'ridan-to'g'ri jonli efirga uzatiladi, boshqa ilova kerak emas." + (yt ? "" : " YouTube kanalingizga ilovaning o'zi efir ochishi uchun avval «YouTube» bo'limida kiring.")),
        manba, ytQ, rtQ, yon, sifat, ovoz,
        ikkiBos("Efirni boshlash", "Boshlaymi? Ochiq bo'lsa, hamma ko'radi", async (b) => {
          let manzil;
          if (manba.value === "yt") { if (!nomi.value.trim()) throw Error("Efir sarlavhasini yozing"); qoy((x) => { x.efirNom = nomi.value.trim(); }); manzil = await EF.youtubeOch(nomi.value.trim(), kor.value, bola.checked); }
          else { const q = url.value.trim().split(/\s+/); manzil = q.length === 2 ? q[0].replace(/\/?$/, "/") + q[1] : q.join(""); if (!/^rtmps?:\/\/\S+$/.test(manzil)) throw Error("Manzil rtmp:// bilan boshlanishi kerak"); qoy((x) => { delete x.efir; }); }
          const j = D.efirBoshla(manzil, ovoz.value, yon.value === "v", Number(sifat.value));
          if (j === "ruxsat") return xabar("Mikrofon ruxsatini bering, keyin «Efirni boshlash»ni yana bosing");
          if (j) throw Error(j);
          EF.holat = "ulanmoqda"; xabar("Telefon «ekranni ulashish» ruxsatini so'raydi: «Butun ekran»ni tanlab, «Boshlash»ni bosing");
          if (window.Droid && Droid.awake) Droid.awake(true);
        }),
        tug("♟ Shaxmat efirini ochish", () => window.Shaxmat ? Shaxmat.och() : xabar("Shaxmat moduli yuklanmadi"), 1),
        qollanma("ef")];
    },
  };

  // ---- umumiy qismlar ----
  async function ish(b, f) { if (ishlayapti) throw Error("Boshqa yuklash tugashini kuting"); ishlayapti = true; if (oyna) oyna.lock = true; try { window.Droid && Droid.awake && Droid.awake(true); await f(); } finally { ishlayapti = false; if (oyna) oyna.lock = false; window.Droid && Droid.awake && Droid.awake(false); } }
  function tarix(p, t) { qoy((s) => { s.tarix = [[Date.now(), p, V?.nom || "", t], ...(s.tarix || [])].slice(0, 15); }); }
  function sozlama(k, nom, kim) {
    return E("details", { style: "margin-top:16px" }, E("summary", { textContent: "Sozlamalar", style: "font-weight:700;padding:8px 0" }),
      matn(nom + ": " + (kim || "ulangan") + ". Kalitlar faqat shu telefonda saqlanadi."),
      ikkiBos(nom + " akkauntini uzish", "Rostdan uzilsinmi?", async () => { qoy((s) => { const kim = s[k]?.nom; delete s[k]; const z = k === "ig" && Object.keys(s.igSaqlangan || {})[0]; if (z) { s.ig = s.igSaqlangan[z]; delete s.igSaqlangan[z]; } if (kim && k === "ig") nom = "@" + kim; }); xabar(nom + " uzildi"); chiz(); }, 1), qollanma(k));
  }
  const QOLLANMA = {
    yt: ["Google Cloud: console.cloud.google.com ga telefon brauzerida «Kompyuter versiyasi» bilan kiring va yangi loyiha oching.",
      "«APIs & Services» → «Library» → «YouTube Data API v3» → «Enable».",
      "«OAuth consent screen» (Google Auth Platform): «External», ilova nomi va emailingizni yozing. «Audience» bo'limida «Publish app» qiling (shunda ruxsat 7 kunda tugamaydi). «Testing»da qolsa, o'zingizni «Test users»ga qo'shing.",
      "«Clients» (Credentials) → «Create client» → turi «Desktop app». Client ID va Client secret'ni nusxalab, shu yerga qo'ying.",
      "«YouTube'ga kirish»ni bosing: brauzer ochiladi, kanalingiz bor Google akkauntini tanlab ruxsat bering. «Google bu ilovani tekshirmagan» desa, «Advanced» → «Go to …» ni bosing: bu sizning o'z ilovangiz. Keyin ilovaga qayting.",
      "15 daqiqadan uzun video uchun kanalni telefon raqami bilan tasdiqlang: youtube.com/verify (bir marta). Shundan keyin 12 soatgacha video yuklash mumkin.",
      "Kuniga 100 tagacha video yuklash mumkin, pul olinmaydi."],
    ig: ["Instagram'da: Sozlamalar → «Akkaunt turi va vositalar» → «Professional akkauntga o'tish» (Creator yoki Business). Bepul.",
      "developers.facebook.com ga kiring (Facebook akkaunt kerak), «Create app» → «Manage messaging & content on Instagram» (Instagram API) ni tanlang.",
      "«API setup with Unified login» (eski ilovalarda «API setup with Instagram login») → «Generate access tokens» qismida «Add account» bilan Instagram akkauntingizni qo'shing va ruxsat bering: instagram_business_content_publish va izohlarga javob uchun instagram_business_manage_comments.",
      "Akkaunt yonidagi «Generate token»ni bosing, chiqqan uzun kalitni nusxalab, shu yerga qo'ying. Ilova ishlab chiqish rejimida qolsa ham o'z akkauntingizga joylash ishlaydi.",
      "Ilova kalitni o'zi yangilab turadi (60 kunlik). Instagram kalitida video Instagram olishi uchun vaqtinchalik havolaga (litterbox.catbox.moe, tmpfiles.org yoki uguu.se, ko'pi bilan 12 soat) qo'yiladi. Facebook kaliti (EAA… bilan boshlanadi, sahifaga bog'langan akkaunt) bo'lsa, video to'g'ridan-to'g'ri Meta'ga ketadi.",
      "Kuniga 50 tagacha post mumkin (har bir akkauntga alohida).",
      "Bir nechta akkaunt: hammasiga bitta Meta ilovasi yetadi. Har bir akkaunt Professional bo'lishi kerak. «Generate access tokens» qismida har biri uchun «Add account» bosib, o'sha akkauntga kirasiz. Agar akkaunt qo'shilmasa: ilovaning «App roles» → «Roles» → «Instagram Testers» qismiga akkaunt nomini qo'shing va taklifni Instagram'da qabul qiling (Sozlamalar → «Website permissions» → «Apps and websites» → «Tester invites»). Har birining kalitini ilovada «+ Yana Instagram akkaunt qo'shish» orqali qo'ying."],
    ef: ["YouTube kanalingiz telefon raqami bilan tasdiqlangan bo'lishi kerak: youtube.com/verify.",
      "YouTube Studio'da (studio.youtube.com, «Kompyuter versiyasi») «Create» → «Go live» ni bir marta bosib, jonli efirni yoqing. Birinchi marta yoqilganda YouTube 24 soat kutdiradi.",
      "«YouTube» bo'limida «Desktop app» kaliti bilan kirgan bo'lsangiz, ilova efirni o'zi ochadi. Shu usulda telefon efiridagi 50 obunachi sharti yo'q.",
      "«Efirni boshlash»dan keyin telefon «ekranni ulashish» ruxsatini so'raydi: «Butun ekran»ni tanlang. Keyin o'yinga yoki istalgan ilovaga o'tsangiz, o'sha efirga ketadi.",
      "O'yin ovozi efirga ketishi uchun «Telefon ichki ovozi» yoki «Ikkalasi»ni tanlang (Android 10 va yangi). Ba'zi o'yinlar ichki ovozni yozishga ruxsat bermaydi, unda faqat mikrofon ishlaydi.",
      "TikTok yoki Instagram efir kalitini (RTMP) bergan bo'lsa, «Boshqa efir manzili»ga qo'yib, o'sha yerga ham uzatsa bo'ladi. Odatda bunday kalit faqat ko'p obunachili akkauntlarga beriladi.",
      "Efir paytida telefonni quvvatga ulab qo'ying, Wi-Fi yoki tez mobil internet kerak (720p uchun taxminan 3 Mbit/s)."],
    ai: ["Google Gemini: aistudio.google.com/apikey sahifasini oching va Google akkauntingiz bilan kiring.",
      "«Create API key» ni bosing, chiqqan kalitni (AIza… bilan boshlanadi) nusxalab, shu yerga qo'ying. Karta so'ramaydi, bepul.",
      "Bepul tarifda kunlik va daqiqalik limit bor: oddiy kanal izohlari va chat uchun odatda yetadi. Limit tugasa, ilova aytadi va keyinroq yana ishlaydi.",
      "Gemini ishlamasa, «Boshqa xizmat»ni tanlang: masalan console.groq.com da bepul kalit olib, manzil https://api.groq.com/openai/v1 va model nomini yozasiz."],
    tt: ["developers.tiktok.com ga TikTok akkauntingiz bilan kiring, «Manage apps» → «Connect an app».",
      "Ilovaga «Login Kit» va «Content Posting API» mahsulotlarini qo'shing. Login Kit'da platforma «Desktop», Redirect URI: " + QAYT,
      "Content Posting API'da «Upload» (video.upload) yoqing. To'g'ridan-to'g'ri joylash uchun «Direct Post» (video.publish) ni ham yoqing.",
      "«Sandbox» rejimini oching va «Target users»ga o'z TikTok akkauntingizni qo'shing. Sandbox'dagi Client key va Client secret'ni shu yerga qo'ying.",
      "TikTok tekshiruvidan (audit) o'tmagan ilova: to'g'ridan-to'g'ri joylaganda video faqat «Faqat menga» bo'ladi, akkaunt yopiq bo'lishi kerak. Shuning uchun odatda «Qoralamaga» usuli qulay: video TikTok ilovangizga tushadi, u yerdan hammaga joylaysiz.",
      "Har bir yuklashdan oldin ilova sizni TikTok'ga qayta yo'naltirmaydi: ruxsat 1 yil amal qiladi."],
  };
  function qollanma(k) { return E("details", { style: "margin-top:12px" }, E("summary", { textContent: "Kalitni qanday olaman?", style: "font-weight:600;padding:6px 0" }), E("ol", { style: "padding-left:20px;margin:4px 0" }, QOLLANMA[k].map((t) => E("li", { textContent: t, style: "margin:6px 0;line-height:1.45;color:var(--mut);user-select:text;-webkit-user-select:text" })))); }
  function bolim(...b) { ich.replaceChildren(...b.flat(Infinity).filter(Boolean)); }
  function chiz() {
    if (!oyna) return; const s = ol();
    const videoQismi = [bosh("Video"), V ? matn(V.nom + ", " + mb(V.hajm)) : matn("Video tanlanmagan."), tug(V ? "Boshqa video tanlash" : "Galereyadan video tanlash", () => D.tanla(), V ? 1 : 0)];
    const tablar = E("div", { style: "display:flex;flex-wrap:wrap;gap:6px;margin-top:14px" }, [["yt", "YouTube"], ["ig", "Instagram"], ["tt", "TikTok"], ["iz", "Izohlar"], ["ai", "AI chat"], ["ef", "Jonli efir"]].map(([k, t]) => {
      const b = E("button", { textContent: t + (s[k]?.rt || s[k]?.tok || s[k]?.kalit ? " ✓" : ""), className: "big" + (tab === k ? "" : " alt"), style: "flex:1 1 30%;min-height:40px" });
      b.onclick = () => { tab = k; qoy((x) => { x.tab = k; }); chiz(); }; return b;
    }));
    let panel;
    try {
      if (tab === "iz") panel = IZ.panel();
      else if (tab === "ai") panel = AI.bor() ? AI.chat() : AI.sozlash();
      else if (tab === "ef") panel = EF.panel();
      else { const P = { yt: YT, ig: IG, tt: TT }[tab] || YT, ulangan = tab === "ig" ? !!s.ig?.tok : !!s[tab]?.rt; panel = ulangan ? P.asosiy() : P.ulanmagan(); }
    } catch (e) { panel = [matn(e.message)]; }
    const t = (s.tarix || []).slice(0, 5), yuklashTab = ["yt", "ig", "tt"].includes(tab);
    bolim(yuklashTab ? videoQismi : null, tablar, panel, yuklashTab && t.length ? [bosh("Oxirgi yuklashlar"), t.map(([v, p, n, x]) => matn(new Date(v).toLocaleString("ru") + " · " + p + " · " + n + " · " + x))] : null);
  }
  function yop() { if (ishlayapti) return xabar("Yuklash tugashini kuting"); IZ.toxtat(); oyna && oyna.remove(); oyna = null; }

  setTimeout(() => IG.yangilaHamma().catch(() => {}), 6000);
  window.Tarmoq = {
    _j, _jarayon, _tanlandi, _qaytdi: (u) => (u.includes("/google/") ? YT.qaytdi(u) : TT.qaytdi(u)), _xabar: (t) => xabar(t), _efir: (h, m) => EF._efir(h, m), api: { so, olib: async (url, nom, jarayon) => { const [id, p] = yangiId(jarayon); D.olib(id, url, nom); return tahlil(await p); }, ytToken: () => YT.token(), igApi: (u, y, p) => IG.api(u, y, p), ol, efirId: () => ol().efir?.id },
    // ---- Claude boshqaruvi uchun ----
    holat: () => { const s = ol(); return { instagram: IG.akkauntlar(), instagram_faol: s.ig?.nom || "", youtube: s.yt?.rt ? s.yt.kanal || "ulangan" : "", tiktok: s.tt?.rt ? s.tt.nom || "ulangan" : "", oxirgi: (s.tarix || []).slice(0, 5) }; },
    async izohlar() { if (!D) throw Error("faqat Android ilovada"); const xatolar = await IZ.yukla(); return { izohlar: IZ.royxat.map(({ k, p, kim, matn, video, vaqt }) => ({ k, p, kim, matn, video, vaqt })), xatolar }; },
    async izohJavob(k, m) { const x = IZ.royxat.find((o) => o.k === k); if (!x) throw Error("bunday izoh yo'q, avval izohlar"); await IZ.yubor(x, String(m || "")); return "javob yuborildi"; },
    async joyla({ qayerga, akkaunt, matn: m = "", sarlavha = "", teglar = "", korinish = "public", bolalar = false, video }) {
      if (!D) throw Error("faqat Android ilovada"); if (ishlayapti) throw Error("boshqa yuklash ketmoqda");
      const t = { instagram: "ig", youtube: "yt", tiktok: "tt" }[qayerga]; if (!t) throw Error("qayerga: instagram, youtube yoki tiktok");
      const s = ol(); if (!(t === "ig" ? s.ig?.tok : s[t]?.rt)) throw Error(qayerga + " ilovaga ulanmagan");
      if (t === "ig" && akkaunt) { const n = String(akkaunt).replace(/^@/, ""); if (!IG.akkauntlar().includes(n)) throw Error("bunday akkaunt ulanmagan: " + n); IG.almash(n); }
      const nom = video || window.__lastNom; if (!nom) throw Error("avval video chiqaring (sahnavideo yoki montajvideo)");
      V = null; await Tarmoq.och(video ? null : window.__last, nom, t); if (!V) throw Error("video topilmadi: " + nom);
      const M = ich.querySelectorAll("textarea"), I = ich.querySelectorAll("input:not([type=checkbox])");
      if (t === "ig") M[0].value = m; if (t === "yt") { I[0].value = sarlavha || nom; I[1].value = teglar; M[0].value = m; ich.querySelector("select").value = korinish; ich.querySelector("input[type=checkbox]").checked = !!bolalar; }
      const b = [...ich.querySelectorAll("button")].find((x) => x.textContent === { ig: "Instagram'ga joylash", yt: "YouTube'ga yuklash", tt: "TikTok'ga yuborish" }[t]); if (!b) throw Error("joylash tugmasi topilmadi");
      const oldin = JSON.stringify(ol().tarix || []); b.click(); await kut(80); b.click(); await kut(300); while (ishlayapti) await kut(500);
      const x = xab?.textContent || ""; if (JSON.stringify(ol().tarix || []) === oldin && !/oldin yuklangan/.test(x)) throw Error(x || "joylanmadi"); return x;
    },
    async och(blob, nom, bolimi) {
      if (bolimi) tab = bolimi;
      if (!D) { alert("Bu qism faqat Android ilovada ishlaydi"); return; }
      if (oyna) oyna.remove();
      xab = E("div", { hidden: true, role: "status", style: "position:sticky;top:0;z-index:1;background:var(--sel);color:#fff;border-radius:8px;padding:10px;margin:8px 0;overflow-wrap:anywhere;white-space:pre-line;user-select:text;-webkit-user-select:text" }); ich = E("div");
      const quti = E("div", { style: "max-height:86dvh;overflow:auto;touch-action:pan-y" }, E("div", { textContent: "YouTube, Instagram, TikTok'ga joylash", style: "font-weight:700;font-size:17px" }), xab, ich, tug("Yopish", yop, 1));
      oyna = E("div", { className: "sheet" }, quti); document.body.append(oyna);
      if (nom) {
        const n = san(nom), h = D.hajm("fayl:" + n);
        if (h > 0) V = { manba: "fayl:" + n, nom, hajm: h };
        else if (blob) { bolim(matn("Video tayyorlanmoqda...")); try { const t = "tarmoq_" + n; await blobniYoz(blob, t); V = { manba: "fayl:" + t, nom, hajm: blob.size }; } catch (e) { xabar(e.message); } }
      }
      chiz();
    },
  };
})();
