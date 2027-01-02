/* Multfilm 3D: ilovani Claude orqali to'g'ridan-to'g'ri boshqarish. Server: server/multfilm/sxema.sql
   Ilova ochiq turganda buyruqlarni olib bajaradi, natija, sahna holati va suratni qaytaradi. */
(() => {
  const BAZA = window.__BOSHQAR_URL || "https://dhnhbgsjzrvtqggyswxw.supabase.co/rest/v1/rpc/", OCHIQ = "sb_publishable_aB08q2ALRit-FMb5FmZc8A_Lqc-d7XP", K = "boshqar_v1", VER = 1;
  const ol = () => { try { return JSON.parse(localStorage.getItem(K)) || {}; } catch { return {}; } }, qoy = (o) => { try { localStorage.setItem(K, JSON.stringify({ ...ol(), ...o })); } catch {} };
  const E = (t, p = {}, ...b) => { const e = Object.assign(document.createElement(t), p); e.append(...b.flat(9).filter((x) => x != null && x !== false)); return e; };
  const matn = (t, s = "") => E("p", { textContent: t, style: "margin:6px 0;line-height:1.45;color:var(--mut);user-select:text;-webkit-user-select:text;overflow-wrap:anywhere;" + s });
  const tug = (t, f, ikki) => { const b = E("button", { className: "big" + (ikki ? " alt" : ""), textContent: t, style: "width:100%;min-height:44px;margin-top:8px" }); b.onclick = async () => { b.disabled = true; try { await f(); } catch (e) { S.xato = e.message; chiz(); } b.disabled = false; }; return b; };
  const kut = (ms) => new Promise((r) => setTimeout(r, ms));
  const S = { ulangan: false, kod: "", xato: "", oxirgi: 0, natija: [], navbat: [], band: false, taymer: 0, oldHolat: "", tarix: [], yuborilmoqda: false };
  let oyna, ich, nuqta;

  async function rpc(nom, tana) {
    let r; try { r = await fetch(BAZA + nom, { method: "POST", headers: { "content-type": "application/json", apikey: OCHIQ }, body: JSON.stringify(tana), signal: AbortSignal.timeout(30000) }); } catch { throw Error("Internet yo'q yoki server javob bermadi"); }
    if (r.status === 404) throw Error("Server tomoni hali yoqilmagan. Claude'ga «Multfilm serverini yoq» deb yozing");
    if (!r.ok) throw Error("Server xatosi (" + r.status + ")"); const t = await r.text(); return t ? JSON.parse(t) : null;
  }
  function holat() {
    const T = window.__t, d = window.Tarmoq && Tarmoq.holat ? Tarmoq.holat() : {};
    return { ver: VER, sahna: T.slim(), montaj: T.ed(), media: (T.S.media || []).map((m) => ({ id: m.id, nomi: m.n, tur: m.k, uzunlik: m.dur })), vaqt: +T.time.toFixed(2), tanlangan: T.sel(), oxirgi_video: window.__lastNom || "", tarmoq: d, joylash_ruxsati: ol().joylash !== false, band: S.band };
  }

  // ---- Surat: sahnaning t soniyadagi kadri ----
  async function surat(a) {
    const T = window.__t; await T.ready(); const [w, h] = T.size(Math.max(240, Math.min(1080, +a.q || 540))), t = Math.max(0, Math.min(T.S.dur, a.t === undefined ? T.time : +a.t || 0)), vaqt = T.time;
    T.begin(w, h); try { await T.frame(t); return T.oc.toDataURL("image/jpeg", .8).split(",")[1]; } finally { T.end(); T.seek(vaqt); }
  }
  async function olibKel(a, tur) {
    if (!/^https:\/\//.test(a.url || "")) throw Error("url https:// bilan boshlansin");
    const r = await fetch(a.url); if (!r.ok) throw Error("fayl olinmadi (" + r.status + ")"); const b = await r.blob(); if (b.size > 3e8) throw Error("fayl 300 MB dan katta");
    const nom = String(a.nom || new URL(a.url).pathname.split("/").pop() || "fayl").slice(0, 80), q = (nom.split(".").pop() || "").toLowerCase();
    return new File([b], nom, { type: tur || { mp4: "video/mp4", webm: "video/webm", mov: "video/quicktime", png: "image/png", jpg: "image/jpeg", jpeg: "image/jpeg", webp: "image/webp", mp3: "audio/mpeg", wav: "audio/wav", m4a: "audio/mp4", ogg: "audio/ogg", aac: "audio/aac" }[q] || b.type });
  }
  const joylashmi = () => { if (ol().joylash === false) throw Error("Claude orqali joylash ilovada o'chirilgan"); if (!window.Tarmoq || !Tarmoq.joyla) throw Error("joylash faqat Android ilovada ishlaydi"); };
  // Bular ilovaning o'z 62 ta amaliga qo'shimcha
  const QOSH = {
    holat: async () => holat(),
    yordam: async () => window.__t.allPrompt("").split("\n\nHozir ochiq oyna:")[0], // barcha amallarning to'liq qo'llanmasi
    surat: async (a, j) => { j.surat = await surat(a); return "surat tayyor"; },
    mediaqosh: async (a) => { const f = await olibKel(a); await window.__t.addMedia(f); const m = (window.__t.S.media || []).slice(-1)[0]; window.__t.mui(); return { media: m && m.id, uzunlik: m && m.dur }; },
    modelqosh: async (a) => { const f = await olibKel(a, "model/gltf-binary"); await window.__t.addGlb(f); const o = window.__t.S.objs.slice(-1)[0]; return { id: o.id, nom: o.name }; },
    joyla: async (a) => { joylashmi(); return await Tarmoq.joyla(a); },
    avtovideo: async (a) => { if (a.ig) joylashmi(); return { id: await Avto.buyurtma(a) }; },
    avtoroyxat: async () => (await Avto.yangila()).slice(0, 20).map(({ id, nom, holat, xato, uzunlik, hajm }) => ({ id, nom, holat, xato: holat === "xato" ? xato : undefined, uzunlik, hajm })),
    avtomontaj: async (a) => ({ media: await Avto.montajga(a.id) }),
    avtotayyor: async (a) => ({ video: await Avto.tayyorla(a.id) }),
    bosh: async () => { Oyna.bosh(); return "bosh oyna ochildi"; },
    izohlar: async () => { joylashmi(); return await Tarmoq.izohlar(); },
    izohjavob: async (a) => { joylashmi(); return await Tarmoq.izohJavob(a.k, a.matn); },
    shaxmat: async (a) => { if (!window.Shaxmat) throw Error("shaxmat yo'q"); return Shaxmat.boshqar(a); },
    efirtoxtat: async () => { if (!window.TarmoqDroid) throw Error("faqat Android ilovada"); TarmoqDroid.efirToxtat(); return "efir to'xtatildi"; },
    yomgir: async () => { Yomgir.och(); return "Yomg'ir haykaltarosh oynasi ochildi"; },
    oynayop: async () => { document.querySelectorAll(".sheet").forEach((e) => e.lock || e.remove()); return "yopildi"; },
    xabar: async (a) => { S.tarix.unshift([Date.now(), "Claude: " + String(a.matn || "").slice(0, 300)]); chiz(); return "ko'rsatildi"; },
  };
  async function bajar(b) {
    if (window.Oyna && (b.amallar || []).some((x) => x && window.__t.CMDS[x.amal])) Oyna.yop();
    const j = { id: b.id, ok: true, natija: [] };
    for (const a of (Array.isArray(b.amallar) ? b.amallar : []).slice(0, 1000)) {
      try {
        let r; if (a && Object.hasOwn(QOSH, a.amal)) r = await QOSH[a.amal](a, j);
        else {
          if (!a || !Object.hasOwn(window.__t.CMDS, a.amal)) throw Error("noma'lum buyruq");
          if (/^(yoz|fayl)$/.test(a.amal)) throw Error("bu buyruqda telefonda barmoq kerak");
          for (const m of ["id", "o", "yaqin"]) if (/^@/.test(a[m])) { const o = window.__t.S.objs.find((x) => x.name === a[m].slice(1)); if (!o) throw Error("bunday nomli obyekt yo'q: " + a[m]); a[m] = o.id; } // "@Ot" nomi bilan ham bo'ladi
          const oldin = window.__lastNom; if (/^(sahnavideo|montajvideo|sahnamontajga)$/.test(a.amal)) window.__lastNom = "";
          const x = await window.__t.runCmds([a]); if (x.er.length) { window.__lastNom ||= oldin; throw Error(x.er.join("; ").replace(a.amal + ": ", "")); }
          if (/^(sahnavideo|montajvideo)$/.test(a.amal)) { const nom = window.__lastNom; document.querySelectorAll(".sheet").forEach((e) => e !== oyna && !e.lock && e.remove()); if (!nom) { window.__lastNom = oldin; throw Error("video yig'ilmadi: " + (document.querySelector("#toast")?.textContent || "to'xtatildi")); } r = { video: nom, hajm: window.__last ? window.__last.size : null }; }
          else if (/^(qoshish|nusxa)$/.test(a.amal)) r = { id: window.__t.sel() };
          else r = "bajarildi";
        }
        j.natija.push({ amal: a.amal, natija: r });
      } catch (e) { j.ok = false; j.natija.push({ amal: a && a.amal, xato: String(e.message || e).slice(0, 400) }); if (!a || a.davom !== 1) break; }
    }
    return j;
  }
  async function ishla() {
    if (S.band) return; S.band = true; belgi();
    try { while (S.navbat.length) { const b = S.navbat.shift(), nom = (b.amallar || []).map((a) => a && a.amal).filter((x, i, m) => m.indexOf(x) === i).slice(0, 5).join(", "); const j = await bajar(b); S.natija.push(j); S.tarix.unshift([Date.now(), (j.ok ? "✓ " : "✕ ") + nom + (j.ok ? "" : ": " + (j.natija.find((x) => x.xato) || {}).xato)]); S.tarix.length = Math.min(S.tarix.length, 12); chiz(); aylan(0); } }
    finally { S.band = false; belgi(); }
  }
  function aylan(ms) { clearTimeout(S.taymer); if (ol().yoq) S.taymer = setTimeout(sinxron, ms); }
  async function sinxron() {
    if (S.yuborilmoqda || !ol().yoq) return; S.yuborilmoqda = true; const n = S.natija.splice(0); let keyin = 6000;
    try {
      let h = null, m = ""; if (S.ulangan && !S.band) { h = holat(); m = JSON.stringify(h); if (m === S.oldHolat || m.length > 1.9e6) h = null; }
      const r = await rpc("multfilm_sync", { p_kalit: ol().kalit, p_holat: h, p_natija: n }); S.xato = "";
      if (r.xato) throw Error(r.xato === "band" ? "Hozir juda ko'p so'rov, keyinroq urinib ko'ring" : r.xato === "katta" ? "Natija juda katta" : "Kalit xato");
      const oldin = S.ulangan + S.kod; S.ulangan = !!r.ok; S.kod = r.kod || ""; if (h) S.oldHolat = m;
      if (r.ok && !oldin.startsWith("true")) keyin = 300; else if (!r.ok) keyin = 4000;
      if (r.buyruqlar && r.buyruqlar.length) { S.navbat.push(...r.buyruqlar); S.oxirgi = Date.now(); window.Droid && Droid.awake && Droid.awake(true); ishla(); }
      if (r.ok && Date.now() - S.oxirgi < 180000) keyin = Math.min(keyin, 1800);
      if (oldin !== S.ulangan + S.kod) chiz();
    } catch (e) { S.natija.unshift(...n); if (S.xato !== e.message) { S.xato = e.message; chiz(); } keyin = 10000; }
    S.yuborilmoqda = false; belgi(); aylan(S.natija.length ? Math.min(keyin, 1500) : keyin);
  }

  // ---- Oyna ----
  function belgi() { if (!nuqta) { nuqta = E("i", { title: "Claude", style: "position:fixed;right:5px;top:5px;width:8px;height:8px;border-radius:50%;z-index:6;pointer-events:none" }); document.body.append(nuqta); } nuqta.hidden = !ol().yoq; nuqta.style.background = S.xato ? "#e5534b" : S.band ? "#ffb300" : S.ulangan ? "#3fb950" : "#888"; }
  async function nusxa(t) { try { await navigator.clipboard.writeText(t); } catch { const a = E("textarea", { value: t, style: "position:fixed;opacity:0" }); document.body.append(a); a.select(); document.execCommand("copy"); a.remove(); } }
  function chiz() {
    if (!oyna) return; const o = ol(), q = [];
    if (S.xato) q.push(E("p", { textContent: S.xato, role: "alert", style: "margin:8px 0;padding:10px;border-radius:8px;background:#6b2b28;color:#fff" }));
    if (!o.yoq) q.push(matn("Yoqilsa, Claude shu ilovani o'zi boshqaradi: sahna quradi, animatsiya, ovoz va montaj qiladi, suratini ko'radi, video chiqaradi va joylaydi. Nusxa ko'chirish kerak bo'lmaydi. Ilova ekranda ochiq turishi kerak."), tug("Yoqish", () => { const a = crypto.getRandomValues(new Uint8Array(32)); qoy({ yoq: 1, kalit: o.kalit || Array.from(a, (x) => x.toString(16).padStart(2, "0")).join("") }); chiz(); aylan(0); }));
    else if (!S.ulangan) q.push(...(S.kod ? [matn("Shu yozuvni Claude suhbatiga yuboring. Claude tasdiqlagach, oyna o'zi yangilanadi. Kod 1 soat amal qiladi."), E("div", { textContent: S.kod, style: "font:700 28px monospace;letter-spacing:4px;text-align:center;margin:14px 0;user-select:text;-webkit-user-select:text" }), tug("Nusxalash", () => nusxa("Multfilm boshqaruv kodi " + S.kod))] : [matn("Serverga ulanmoqda...")]), tug("O'chirish", ochir, 1));
    else {
      const c = E("input", { type: "checkbox", checked: o.joylash !== false, style: "width:22px;height:22px" }); c.onchange = () => { qoy({ joylash: c.checked }); S.oldHolat = ""; };
      q.push(E("p", { textContent: S.band ? "● Claude ishlayapti..." : "● Claude ulangan", style: "font-weight:700;margin:8px 0;color:" + (S.band ? "#ffb300" : "#3fb950") }), matn("Bu oynani yopsangiz ham ulanish qoladi. Claude'ga oddiy gap bilan yozing, masalan: «Multfilm 3D da ot chopib kelsin, video qil»."), E("label", { style: "display:flex;gap:10px;align-items:center;margin:10px 0" }, c, "Instagram, YouTube, TikTok'ga joylashga ruxsat"), tug("Claude boshqaruvini o'chirish", ochir, 1));
    }
    if (S.tarix.length) q.push(E("div", { textContent: "Oxirgi ishlar", style: "font-weight:700;margin-top:14px" }), ...S.tarix.map(([v, t]) => matn(new Date(v).toLocaleTimeString("ru") + "  " + t, "font-size:13px")));
    ich.replaceChildren(...q);
  }
  async function ochir() { const k = ol().kalit; clearTimeout(S.taymer); qoy({ yoq: 0, kalit: "" }); S.ulangan = false; S.kod = ""; S.xato = ""; S.oldHolat = ""; belgi(); chiz(); try { if (k) await rpc("multfilm_uzil", { p_kalit: k }); } catch {} }
  window.Boshqar = { _S: S, _bajar: bajar, och() { document.querySelectorAll(".sheet").forEach((e) => e.lock || e.remove()); ich = E("div"); oyna = E("div", { className: "sheet" }, E("div", { style: "max-height:86dvh;overflow:auto;touch-action:pan-y" }, E("div", { textContent: "Claude boshqaruvi", style: "font-weight:700;font-size:17px" }), ich, tug("Yopish", () => { oyna.remove(); oyna = null; }, 1))); document.body.append(oyna); chiz(); } };
  addEventListener("load", () => setTimeout(() => { belgi(); aylan(0); }, 1500)); document.addEventListener("visibilitychange", () => { if (!document.hidden) aylan(200); });
})();
