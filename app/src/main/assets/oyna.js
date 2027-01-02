/* Multfilm 3D: bosh oyna, pastki bo'limlar belgilari va har bo'limga tegishli varaqlar. */
(() => {
  const C = { // 24x24 chiziqli belgilar
    uy: '<path d="M4 11 12 4l8 7"/><path d="M6 10v9.5h12V10"/><path d="M10 19.5v-5h4v5"/>',
    mod: '<path d="M12 3 20 7.5v9L12 21l-8-4.5v-9z"/><path d="M4 7.5 12 12l8-4.5M12 12v9"/>',
    hay: '<path d="M14 4.5 19.5 10 11 18.5a4 4 0 0 1-5.5-5.5z"/><path d="M5.5 18.5 3.5 20.5M12 6.5l5.5 5.5"/>',
    anim: '<circle cx="14.5" cy="5" r="2"/><path d="M13 9l-3.5 4 4 2.5-1 5M9.5 13 6 15.5M13 9l2.5 3H19M13 9 9 8.5 7 11"/>',
    ovz: '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5.5 11.5a6.5 6.5 0 0 0 13 0M12 18v3"/>',
    chq: '<path d="M12 15V4M8 8l4-4 4 4"/><path d="M5 13v6.5h14V13"/>',
    mont: '<circle cx="6.5" cy="6.5" r="2.5"/><circle cx="6.5" cy="17.5" r="2.5"/><path d="M8.5 8 20 18M8.5 16 20 6"/>',
    cl: '<path d="M4 5.5h16v11h-8.5L7 20.5v-4H4z"/><path d="M8.5 9.5h7M8.5 12.5h4.5"/>',
    sehr: '<rect x="3" y="6" width="13" height="12" rx="2.5"/><path d="M16 10.5 21 7.5v9L16 13.5"/><path d="M8.3 9.5v5l3.8-2.5z"/>',
    qalam: '<path d="M4 20l1-4.5L16 4.5l3.5 3.5L8.5 19z"/><path d="M13.5 7l3.5 3.5"/>',
    odam: '<circle cx="12" cy="7.5" r="3.5"/><path d="M5 20c.5-4.5 3.5-6.5 7-6.5s6.5 2 7 6.5"/>',
    sahna: '<path d="M3.5 18.5 9 9.5l4 6 2.5-3.5 5 6.5z"/><circle cx="16.5" cy="6.5" r="2"/>',
    yangi: '<path d="M6 3.5h8l4.5 4.5v12.5H6z"/><path d="M12 11v6M9 14h6"/>',
    och: '<path d="M3.5 18.5v-12h6l2 2.5h9v9.5z"/>', saqla: '<path d="M5 4h11l3.5 3.5V20H5z"/><path d="M8.5 4v5h6V4M8.5 20v-6h7v6"/>',
    video: '<rect x="3.5" y="5" width="17" height="14" rx="2.5"/><path d="M10 9v6l5-3z"/>', rasm: '<rect x="3.5" y="4.5" width="17" height="15" rx="2.5"/><path d="M4 16l5-4.5 4 3.5 3-2.5 4.5 4"/><circle cx="15.5" cy="8.5" r="1.3"/>',
    glb: '<path d="M12 3 20 7.5v9L12 21l-8-4.5v-9z"/>', yubor: '<path d="M20.5 3.5 3.5 10.5l6.5 3 3 6.5z"/><path d="M10 13.5l10.5-10"/>',
    izoh: '<path d="M4 5h16v11h-9l-4 4v-4H4z"/>', efir: '<circle cx="12" cy="12" r="2.5"/><path d="M7.5 7.5a6.5 6.5 0 0 0 0 9M16.5 7.5a6.5 6.5 0 0 1 0 9M4.8 4.8a10.2 10.2 0 0 0 0 14.4M19.2 4.8a10.2 10.2 0 0 1 0 14.4"/>',
    shax: '<path d="M8 20h9M9 17.5h7c0-5 .5-7-1.5-10L12 4.5 11.5 7 7.5 11l1.5 2 3-1c0 2-3 3-3 5.5z"/>', tomchi: '<path d="M12 3.5c3.5 4.5 5.5 7.5 5.5 10.5a5.5 5.5 0 0 1-11 0c0-3 2-6 5.5-10.5z"/>',
    olov: '<path d="M12 3.5c1 3.5 5.5 5.5 5.5 10.5a5.5 5.5 0 0 1-11 0c0-2 1-3.5 2-4.5.5 1.5 1.2 2 2 2.2C10.2 8.5 10.5 6 12 3.5z"/>',
    kitob: '<path d="M4 5.5c3-1 6-.5 8 1 2-1.5 5-2 8-1V18c-3-1-6-.5-8 1-2-1.5-5-2-8-1z"/><path d="M12 6.5V19"/>', barmoq: '<path d="M9 12V5.5a1.5 1.5 0 0 1 3 0V11l5 1.2c1.2.3 1.8 1.2 1.6 2.4l-.8 4.4H10l-4-5c-1-1.5.7-2.7 1.8-1.7z"/>',
    plyus: '<path d="M12 5v14M5 12h14"/>', x: '<path d="M6 6l12 12M18 6 6 18"/>',
  };
  const ic = (n) => '<svg viewBox="0 0 24 24" aria-hidden="true">' + (C[n] || C.glb) + "</svg>";
  const E = (t, p = {}, ...b) => { const e = Object.assign(document.createElement(t), p); e.append(...b.flat(9).filter((x) => x != null && x !== false)); return e; };
  const belgili = (cls, n, t, izoh, f) => { const b = E("button", { className: cls, innerHTML: ic(n), onclick: f }); b.append(E("span", {}, t, izoh ? E("small", { textContent: izoh }) : null)); return b; };
  // Har bo'limda faqat shu ishga kerakli varaqlar
  const TB = { mod: ["outl", "obj", "mod", "mate", "world"], hay: ["mate", "outl"], anim: ["anim", "outl", "obj", "world"], ovz: ["ovoz", "txt"], chq: ["rend", "world"], cl: ["ai"] };
  // Ilovaning eski menyusidagi ishlar (nomi bo'yicha)
  function ishlar() { const r = {}; window.__ushla = (q) => q.forEach((x) => { if (Array.isArray(x)) r[x[0]] = x[1]; }); try { window.__t.mu.file(); } finally { window.__ushla = null; } return r; }
  let el, rasmi = "";

  async function surat() {
    const T = window.__t; if (!T || !T.S) return;
    try { await T.ready(); if (!el || el.hidden) return; const [w, h] = T.size(360), t = T.time; T.begin(w, h); try { await T.frame(t); rasmi = T.oc.toDataURL("image/jpeg", .8); } finally { T.end(); T.seek(t); } const i = el.querySelector(".ekran img"); if (i) { i.src = rasmi; i.hidden = false; } } catch {}
  }
  const yop = () => { if (el) el.hidden = true; };
  const ket = (f) => async () => { yop(); try { await f(); } catch (e) { window.__t.toast(e.message || String(e)); } };
  const bolim = (k) => { window.__t.setWs("3d"); [...document.querySelectorAll("#wsp button")].find((b) => b.dataset.k === k)?.click(); };

  function bosh() {
    const T = window.__t, M = ishlar(), S = T.S;
    if (!el) { el = E("div", { id: "bosh" }); document.body.append(el); }
    const A = window.Avto ? Avto.qisqa() : "", tarmoq = (b) => () => window.Tarmoq && Tarmoq.och(null, "", b);
    const r = E("img", { alt: "", hidden: !rasmi }); if (rasmi) r.src = rasmi;
    el.replaceChildren(
      E("div", { className: "bt" }, E("b", { textContent: "Multfilm 3D" }), E("button", { className: "ib", innerHTML: ic("barmoq"), ariaLabel: "Barmoq harakatlari", onclick: () => M["Barmoq harakatlari"]() })),
      E("button", { className: "ekran", onclick: yop }, r, E("div", {}, E("span", {}, "Oxirgi sahna", E("small", { textContent: S.objs.length + " ta obyekt, " + S.dur + " soniya" })), E("i", { textContent: "Davom etish" }))),
      belgili("avtob", "sehr", "Avto video", A || "Mavzu yozing, server o'zi video yig'adi", () => Avto.och()),
      E("div", { className: "ishlar" }, [
        ["odam", "Qahramon", ket(() => { T.setWs("3d"); T.setMode("object"); const r = {}; window.__ushla = (q) => q.forEach((x) => { if (Array.isArray(x)) r[x[0]] = x[1]; }); try { T.mu.add(); } finally { window.__ushla = null; } r["Qahramonlar"](); })],
        ["qalam", "Chizish", ket(() => { T.setWs("3d"); T.openDraw(); })], ["sahna", "Tayyor sahna", ket(() => M["Tayyor sahnalar"]())], ["mont", "Montaj", ket(() => T.setWs("mont"))],
      ].map(([n, t, f]) => E("button", { innerHTML: ic(n) + "<span>" + t + "</span>", onclick: f }))),
      E("h3", { textContent: "Joylash va efir" }), E("div", {},
        belgili("qator", "yubor", "Video joylash", "Instagram, YouTube, TikTok", () => Tarmoq.och(window.__last || null, window.__lastNom || "", "ig")),
        belgili("qator", "izoh", "Izohlarga javob", "YouTube va Instagram", tarmoq("iz")), belgili("qator", "efir", "Jonli efir", "telefon ekrani", tarmoq("ef")), belgili("qator", "shax", "Shaxmat efiri", "bot va tomoshabinlar", () => M["Shaxmat efiri"]())),
      E("h3", { textContent: "Loyiha" }), E("div", {},
        belgili("qator", "yangi", "Yangi sahna", "", ket(() => { T.setWs("3d"); M["Yangi sahna"](); T.toast("Yangi sahna. Eskisi kerak bo'lsa: orqaga qaytarish"); })), belgili("qator", "och", "Loyihani ochish", "", ket(() => M["Loyihani ochish"]())), belgili("qator", "saqla", "Loyihani saqlash", "fayl qilib", () => M["Loyihani saqlash"]()),
        belgili("qator", "video", "Video chiqarish", "MP4, 4K gacha", ket(() => { T.setWs("3d"); M["Video chiqarish"](); })), belgili("qator", "rasm", "Rasm chiqarish", "PNG", () => M["Rasm chiqarish"]()), belgili("qator", "glb", "3D fayl chiqarish", "GLB, Blender uchun", () => M["3D fayl chiqarish (GLB)"]())),
      E("h3", { textContent: "Yana" }), E("div", {},
        belgili("qator", "cl", "Claude boshqaruvi", "ilovani suhbatdan boshqarish", () => M["Claude boshqaruvi"]()), belgili("qator", "ovz", "AI chat", "", tarmoq("ai")), belgili("qator", "tomchi", "Yomg'ir haykaltarosh", "tosh ichidan bo'ri", () => M["Yomg'ir haykaltarosh"]()),
        belgili("qator", "sahna", "Namuna multfilm", "", ket(() => { T.setWs("3d"); M["Namuna multfilm"](); })), belgili("qator", "olov", "Blender serveri", "fizika, olov, okean, jun", ket(() => { T.setWs("3d"); M["Blender 5.3 imkoniyatlari"](); })), belgili("qator", "kitob", "Modellar mualliflari", "", () => M["Modellar mualliflari"]())));
    el.hidden = false; el.scrollTop = 0; setTimeout(surat, 60);
  }

  window.Oyna = { ic, TB, bosh, yop, ochiqmi: () => !!el && !el.hidden };
  addEventListener("load", () => {
    const q = document.querySelector("#mbtn_add"); q.innerHTML = ic("plyus"); document.querySelector("#view").append(q);
    const eski = window.ortga;
    window.ortga = () => { if (document.querySelector(".sheet")) return eski(); if (Oyna.ochiqmi()) return false; if (eski()) return true; bosh(); return true; };
    bosh();
  });
})();
