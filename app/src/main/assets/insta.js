/* Multfilm 3D: "Instagramga joylash" oynasi. Server kodi: server/insta/index.ts */
(() => {
  const S = "https://dhnhbgsjzrvtqggyswxw.supabase.co/functions/v1/insta/api", K = "insta_kalit", MAX = 50 * 1024 * 1024;
  const xot = { ol: (k) => { try { return localStorage.getItem(k) || ""; } catch { return ""; } }, qoy: (k, v) => { try { v ? localStorage.setItem(k, v) : localStorage.removeItem(k); } catch {} } };
  const E = (t, p = {}, ...b) => { const e = Object.assign(document.createElement(t), p); e.append(...b.filter((x) => x != null)); return e; };
  const matn = (t, s = "") => E("p", { textContent: t, style: "margin:6px 0;line-height:1.45;color:var(--mut);user-select:text;-webkit-user-select:text;overflow-wrap:anywhere;" + s });
  const bosh = (t) => E("div", { textContent: t, style: "font-weight:700;font-size:15px;margin:16px 0 4px" });
  const tug = (t, f, ikki) => { const b = E("button", { className: "big" + (ikki ? " alt" : ""), textContent: t, style: "width:100%;min-height:44px;margin-top:8px" }); b.onclick = async () => { if (b.disabled) return; b.disabled = true; try { await f(b); } catch (e) { xabar(e.message); } b.disabled = false; }; return b; };
  // Qaytarib bo'lmaydigan ish: ikkinchi bosishda bajariladi
  const ikkiBos = (t, savol, f, ikki) => { let v = 0, s; const b = tug(t, async () => { if (!v) { v = 1; b.textContent = savol; s = setTimeout(() => { v = 0; b.textContent = t; }, 5000); return; } clearTimeout(s); v = 0; b.textContent = t; await f(b); }, ikki); return b; };
  const maydon = (q, joy, qator = 3) => E("textarea", { value: q || "", placeholder: joy, rows: qator, maxLength: 2200, style: "width:100%;margin:6px 0;padding:10px;border-radius:8px;background:var(--box);color:inherit;border:1px solid var(--fld);user-select:text;-webkit-user-select:text;touch-action:auto" });
  let oyna, ich, xab, taymer, navbat = null;
  const xabar = (t) => { if (!xab) return; xab.textContent = t || ""; xab.hidden = !t; if (t) xab.scrollIntoView({ block: "nearest" }); };
  async function nusxa(t, dedi) { try { await navigator.clipboard.writeText(t); } catch { const a = E("textarea", { value: t, style: "position:fixed;opacity:0" }); document.body.append(a); a.select(); document.execCommand("copy"); a.remove(); } xabar(dedi || "Nusxalandi"); }
  async function so(op, b = {}) {
    let r, d; const k = xot.ol(K);
    try { r = await fetch(S, { method: "POST", headers: { "content-type": "application/json", ...(k ? { "x-kalit": k } : {}) }, body: JSON.stringify({ op, ...b }) }); d = await r.json(); }
    catch { throw Error("Serverga ulanib bo'lmadi. Internetni tekshiring"); }
    if (d.xato && !d.id) throw Error(d.xato);
    if (!r.ok) throw Error("Server javob bermadi (" + r.status + ")");
    return d;
  }
  function yop() { clearTimeout(taymer); oyna && oyna.remove(); oyna = null; navbat = null; }
  function chiz(...b) { ich.replaceChildren(...b.filter(Boolean)); }

  async function yangila() {
    clearTimeout(taymer); if (!oyna) return;
    if (!xot.ol(K)) return ulanmagan();
    chiz(matn("Yuklanmoqda..."));
    let d; try { d = await so("holat"); } catch (e) { if (oyna) chiz(matn(e.message), tug("Qayta urinish", yangila)); return; }
    if (!oyna) return;
    if (d.ulanmagan) { xot.qoy(K, ""); return ulanmagan(); }
    d.kutilmoqda ? kod(d.kod) : asosiy(d);
  }
  function ulanmagan() {
    chiz(matn("Video shu yerdan Instagramga ketadi. Avval telefonni bir marta serverga ulash kerak."),
      tug("Serverga ulash", async () => { const d = await so("ulan"); xot.qoy(K, d.kalit); kod(d.kod); }));
  }
  function kod(k) {
    const m = "Multfilm kodi " + k;
    chiz(matn("Shu yozuvni Claude suhbatiga yuboring. Claude tasdiqlagach, oyna o'zi ochiladi. Kod 1 soat amal qiladi."),
      E("div", { textContent: k, style: "font:700 30px monospace;letter-spacing:5px;text-align:center;margin:14px 0;user-select:text;-webkit-user-select:text" }),
      tug("Nusxalash", () => nusxa(m, "Nusxalandi: " + m)), tug("Yangi kod olish", () => { xot.qoy(K, ""); ulanmagan(); }, 1));
    const qara = async () => { if (!oyna) return; try { const d = await so("holat"); if (!oyna) return; if (d.ulanmagan) { xot.qoy(K, ""); return ulanmagan(); } if (!d.kutilmoqda) return asosiy(d); } catch {} taymer = setTimeout(qara, 5000); };
    clearTimeout(taymer); taymer = setTimeout(qara, 5000);
  }

  function yubor(d) {
    const { blob, nom } = navbat, mb = (blob.size / 1e6).toFixed(1) + " MB";
    if (blob.size > MAX) return [bosh("Yangi video"), matn(`Bu video ${mb}. Server 50 MB gacha qabul qiladi. Videoni pastroq sifatda qayta chiqaring yoki oldingi oynadagi «Ulashish» tugmasi bilan Instagramni tanlang.`)];
    const t = maydon("", "Post matni va heshteglar"), ai = E("input", { type: "checkbox" }), yo = E("div", { style: "height:6px;background:var(--or);border-radius:3px;width:0;margin-top:8px" });
    return [bosh("Yangi video"), matn(nom + ", " + mb), t, E("label", { style: "display:flex;gap:8px;align-items:center" }, ai, "AI yordamida yasalgan (Instagram belgisi)"), yo,
      tug("Serverga yuborish", async (b) => {
        const y = await so("yuklash", { nom, olcham: blob.size, matn: t.value, ai: ai.checked });
        b.textContent = "Yuborilmoqda...";
        try {
          await new Promise((ha, yoq) => { const x = new XMLHttpRequest(); x.open("PUT", y.url); x.setRequestHeader("content-type", "video/mp4"); x.upload.onprogress = (p) => { yo.style.width = p.loaded / p.total * 100 + "%"; }; x.onload = () => x.status < 300 ? ha() : yoq(Error("Video yuborilmadi (" + x.status + ")")); x.onerror = () => yoq(Error("Internet uzildi, video yuborilmadi")); x.send(blob); });
          await so("yuklandi", { id: y.id });
        } catch (e) { b.textContent = "Qayta yuborish"; yo.style.width = 0; throw e; }
        navbat = null; await yangila(); xabar("Video serverda. Endi joylasangiz bo'ladi");
      })];
  }
  function kuzat(id) {
    clearTimeout(taymer);
    const q = async () => {
      if (!oyna) return; let p; try { p = await so("post", { id }); } catch { taymer = setTimeout(q, 8000); return; }
      if (!oyna) return;
      if (p.holat === "joylandi") { await yangila(); return xabar("@" + p.akkaunt + " ga joylandi"); }
      if (p.holat === "xato" || p.holat === "noaniq") { await yangila(); return xabar(p.xato || "Natija noaniq. Instagramni tekshiring"); }
      xabar("Instagram videoni tayyorlamoqda, 1-3 daqiqa kuting..."); taymer = setTimeout(q, 6000);
    };
    q();
  }
  const HOLAT = { tayyorlanmoqda: "tayyorlanmoqda", chiqmoqda: "chiqmoqda", joylandi: "joylandi", xato: "xato", noaniq: "noaniq, Instagramni tekshiring" };
  function asosiy(d) {
    const tanla = E("input", { type: "file", accept: "video/mp4,video/quicktime", hidden: true });
    tanla.onchange = () => { const f = tanla.files[0]; if (f) { navbat = { blob: f, nom: f.name }; asosiy(d); } };
    const videolar = d.videolar.flatMap((v) => {
      const t = maydon(v.matn, "Post matni va heshteglar", 2);
      return [E("div", { style: "border-top:1px solid var(--fld);margin-top:12px;padding-top:8px" }, E("b", { textContent: v.nom }), matn((v.olcham / 1e6).toFixed(1) + " MB, serverdan 3 kunda o'chadi"), t,
        ...d.akk.map((a) => ikkiBos("@" + a.nom + " ga joylash", "Hammaga ko'rinadi. Joylaymi?", async () => { const p = await so("joyla", { id: v.id, akk: a.ig_id, matn: t.value, ai: v.ai }); kuzat(p.id); })),
        tug("Claude uchun buyruqni nusxalash", async () => { const h = await so("havola", { id: v.id }); await nusxa(`Windsor.ai ulagichi orqali shu videoni Instagramga Reels qilib joyla.\nAkkaunt: ${d.akk[0]?.nom || "(akkaunt nomini yozing)"}\nVideo (havola 24 soat ishlaydi): ${h.url}\nMatn: ${t.value || "(matnini yozib, menga ko'rsat)"}`, "Nusxalandi. Endi Claude'ga qo'ying va akkaunt nomini tekshiring"); }, 1),
        ikkiBos("Serverdan o'chirish", "Rostdan o'chsinmi?", async () => { await so("video_ochir", { id: v.id }); await yangila(); }, 1))];
    });
    const tok = maydon("", "Instagram kaliti (token)", 2); tok.maxLength = 1000; tok.autocomplete = "off";
    const soz = E("details", { style: "margin-top:16px" }, E("summary", { textContent: "Sozlamalar", style: "font-weight:700;padding:8px 0" }),
      bosh("Instagram akkauntlari"), ...(d.akk.length ? d.akk.map((a) => E("div", {}, matn("@" + a.nom + ", kalit " + new Date(a.tugaydi).toLocaleDateString("ru") + " gacha"), ikkiBos("@" + a.nom + " ni uzish", "Rostdan uzilsinmi?", async () => { await so("akk_ochir", { ig_id: a.ig_id }); await yangila(); }, 1))) : [matn("Hali akkaunt ulanmagan. Kalitsiz ham «Claude uchun buyruq» orqali joylash mumkin.")]),
      tok, tug("Kalitni saqlash", async () => { const r = await so("akk_qosh", { token: tok.value }); tok.value = ""; await yangila(); xabar("@" + r.nom + " ulandi"); }),
      matn("Kalitni faqat shu yerga qo'ying, suhbatga yozmang."),
      bosh("Claude ulagichi"), matn("Claude'da Connectors bo'limiga «Custom» ulagich qilib qo'shiladi. Havola parol kabi: uni bilgan odam akkauntingizga post qo'ya oladi."),
      ikkiBos(d.ulagich ? "Yangi ulagich havolasi" : "Ulagich havolasini olish", d.ulagich ? "Eski havola ishlamay qoladi. Davom etaymi?" : "Havola nusxalanadi. Olaymi?", async () => { const u = await so("ulagich"); await nusxa(u.url, "Ulagich havolasi nusxalandi"); }),
      d.ulagich ? ikkiBos("Ulagichni o'chirish", "Rostdan o'chsinmi?", async () => { await so("ulagich_ochir"); await yangila(); }, 1) : null,
      ikkiBos("Bu telefonni uzish", "Rostdan uzilsinmi?", async () => { await so("uzil"); xot.qoy(K, ""); ulanmagan(); }, 1));
    chiz(...(navbat ? yubor(d) : []), tug(navbat ? "Boshqa video tanlash" : "Galereyadan video tanlash", () => tanla.click(), navbat ? 1 : 0), tanla,
      ...(d.videolar.length ? [bosh("Serverdagi videolar"), ...videolar] : []),
      ...(d.postlar.length ? [bosh("Oxirgi postlar"), ...d.postlar.map((p) => matn(`${p.video} → @${p.akkaunt}: ${HOLAT[p.holat]}${p.xato ? ". " + p.xato : ""}`))] : []), soz);
    const k = d.postlar.find((p) => p.holat === "tayyorlanmoqda" || p.holat === "chiqmoqda"); if (k) kuzat(k.id);
  }
  window.Insta = { och(blob, nom) {
    yop(); navbat = blob ? { blob, nom: nom || "multfilm.mp4" } : null;
    xab = E("div", { hidden: true, role: "status", style: "position:sticky;top:0;z-index:1;background:var(--sel);color:#fff;border-radius:8px;padding:10px;margin:8px 0;overflow-wrap:anywhere" }); ich = E("div");
    const quti = E("div", { style: "max-height:86dvh;overflow:auto;touch-action:pan-y" }, E("div", { textContent: "Instagramga joylash", style: "font-weight:700;font-size:17px" }), xab, ich, tug("Yopish", yop, 1));
    oyna = E("div", { className: "sheet" }, quti); document.body.append(oyna); yangila();
  } };
})();
