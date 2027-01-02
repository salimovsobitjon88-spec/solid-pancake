/* Multfilm 3D: Avto video. Mavzu GitHub serveriga buyurtma bo'lib ketadi (yoqlama ombori, zavod shoxi, ish.json),
   server klip, ovoz va subtitrdan video yig'adi va «avto» relizi arxiviga qo'yadi. Ilova yopiq bo'lsa ham ish davom etadi. */
(() => {
  const OMBOR = "salimovsobitjon88-spec/yoqlama", API = "https://api.github.com/repos/" + OMBOR, K = "avto_v1";
  const KALIT_SAHIFA = "https://github.com/settings/personal-access-tokens/new?name=Multfilm3D&description=Avto+video&target_name=salimovsobitjon88-spec&expires_in=90&contents=write";
  const D = window.TarmoqDroid || null;
  const ol = () => { try { return JSON.parse(localStorage.getItem(K)) || {}; } catch { return {}; } }, qoy = (o) => { try { localStorage.setItem(K, JSON.stringify({ ...ol(), ...o })); } catch {} };
  const E = (t, p = {}, ...b) => { const e = Object.assign(document.createElement(t), p); e.append(...b.flat(9).filter((x) => x != null && x !== false)); return e; };
  const p = (t, c = "") => E("p", { textContent: t, className: c }), kut = (ms) => new Promise((r) => setTimeout(r, ms));
  const chip = (t, f, on) => E("button", { className: "chip" + (on ? " on" : ""), textContent: t, onclick: f });
  let oyna, tana, xab = "", arxiv = [], olindi = 0, taymer = 0, ochilgan = "", forma = null; const jarayon = {}, oqilgan = {}, bloblar = {};

  async function so(usul, url, tana2, kalit = true) {
    const h = { Accept: "application/vnd.github+json" }, k = ol().kalit; if (k && kalit) h.Authorization = "Bearer " + k; if (tana2) h["Content-Type"] = "application/json";
    let r; if (D) r = await Tarmoq.api.so(usul, url, { h, tana: tana2 ? JSON.stringify(tana2) : "" });
    else { const x = await fetch(url, { method: usul, headers: h, body: tana2 ? JSON.stringify(tana2) : undefined, cache: "no-store" }); r = { s: x.status, j: await x.json().catch(() => null) }; }
    return r;
  }
  const xatosi = (r) => r.s === 401 ? "GitHub kaliti noto'g'ri yoki muddati tugagan. Yangi kalit qo'ying" : r.s === 403 || r.s === 404 ? "Kalitda ruxsat yetmaydi. Kalitda «yoqlama» ombori va Contents: Read and write tanlangan bo'lsin" : "GitHub javobi: " + ((r.j && r.j.message) || r.s);

  // ---- Buyurtma ----
  async function buyurtma({ mavzu, daqiqa = 1, tik = true, matn = "", ig = false, izoh = "", ovozim = false }) {
    if (ovozim && !ovozOl()) throw Error("Avval ovozingizni yozib oling");
    mavzu = String(mavzu || "").trim(); matn = String(matn || "").trim();
    if (!matn && (/^\s*\[/m.test(mavzu) || mavzu.length > 160)) { matn = mavzu; mavzu = ""; } // mavzu o'rniga tayyor matn qo'yilgan
    if (!mavzu) mavzu = [...new Set([...matn.matchAll(/^\s*\[([^\]]+)\]/gm)].map((x) => x[1].trim()))].join(", "); if (!mavzu) throw Error(matn ? "Mavzuni ham yozing: klip shu so'zlar bo'yicha qidiriladi" : "Mavzuni yozing"); if (!ol().kalit) throw Error("Avval GitHub kalitini qo'ying");
    const d = new Date(), id = "avto-" + d.toISOString().slice(0, 19).replace(/\D/g, "") + "-" + Math.random().toString(36).slice(2, 5);
    const ish = { id, mavzu: mavzu.slice(0, 300), daqiqa: Math.max(1, Math.min(10, +daqiqa || 1)), tik: !!tik, ig: !!ig }; if (matn) ish.matn = matn.slice(0, 12000); if (izoh) ish.izoh = izoh; if (ovozim) ish.mening_ovozim = true;
    const b = btoa(unescape(encodeURIComponent(JSON.stringify(ish))));
    for (let i = 0; ; i++) {
      const e = await so("GET", API + "/contents/ish.json?ref=zavod&t=" + Date.now()); if (e.s !== 200) throw Error(xatosi(e));
      const r = await so("PUT", API + "/contents/ish.json", { message: "Ish: " + id, content: b, sha: e.j.sha, branch: "zavod" });
      if (r.s === 200 || r.s === 201) break; if (r.s !== 409 || i > 3) throw Error(xatosi(r)); await kut(900);
    }
    qoy({ kutilgan: [{ id, nom: mavzu || "Tayyor matn", vaqt: Date.now() / 1000 | 0 }, ...(ol().kutilgan || [])].slice(0, 20) }); if (ovozim) { qoy({ ovozli: [id, ...(ol().ovozli || [])].slice(0, 10) }); kuzat(20000); } return id;
  }

  // ---- Mening ovozim: namuna faqat telefonda. Server har ishda bir martalik kalit beradi, namuna shu kalit bilan shifrlanib ketadi ----
  const OK = "avto_ovoz", ovozOl = () => { try { return JSON.parse(localStorage.getItem(OK)); } catch { return null; } };
  const b64 = (b) => new Promise((ha) => { const f = new FileReader(); f.onload = () => ha(f.result.split(",")[1]); f.readAsDataURL(new Blob([b])); }), bayt = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
  async function ovozSaqla(blob) {
    if (blob.size > 2.5e6) throw Error("Fayl katta. 10-20 soniyalik yozuv yetadi");
    const A = new AudioContext(); let s; try { s = (await A.decodeAudioData(await blob.arrayBuffer())).duration; } catch { throw Error("Ovoz ochilmadi, qayta yozib ko'ring"); } finally { A.close(); }
    if (s < 6) throw Error("Ovoz juda qisqa. Kamida 8-10 soniya o'qing"); try { localStorage.setItem(OK, JSON.stringify({ a: await b64(blob), t: blob.type, s: Math.round(s) })); } catch { throw Error("Telefon xotirasida joy yetmadi"); }
  }
  let yozgich = null, kuz = 0;
  async function yozish() {
    if (yozgich) { yozgich.stop(); return; }
    let m; try { m = await navigator.mediaDevices.getUserMedia({ audio: { echoCancellation: false, noiseSuppression: true, autoGainControl: true } }); } catch { throw Error("Mikrofonga ruxsat berilmadi"); }
    const B = [], y = new MediaRecorder(m, { audioBitsPerSecond: 64000 }), v = setTimeout(() => y.state === "recording" && y.stop(), 20000);
    y.ondataavailable = (e) => B.push(e.data); y.onstop = async () => { clearTimeout(v); m.getTracks().forEach((t) => t.stop()); yozgich = null; try { await ovozSaqla(new Blob(B, { type: y.mimeType.split(";")[0] })); xab = ""; } catch (e) { xab = e.message; } ovozChiz(); if (xab) chiz(); };
    yozgich = y; y.start(); ovozChiz();
  }
  async function ovozYubor(id) {
    const n = ovozOl(), f = arxiv.find((x) => x.id === id); if (!n || !f || !f.ovoz_kalit) return false;
    const C = crypto.subtle, k = await C.importKey("spki", bayt(f.ovoz_kalit), { name: "RSA-OAEP", hash: "SHA-256" }, false, ["encrypt"]), xom = crypto.getRandomValues(new Uint8Array(32)), iv = crypto.getRandomValues(new Uint8Array(12)), a = await C.importKey("raw", xom, "AES-GCM", false, ["encrypt"]);
    const q = JSON.stringify({ kalit: await b64(await C.encrypt({ name: "RSA-OAEP" }, k, xom)), iv: await b64(iv), ovoz: await b64(await C.encrypt({ name: "AES-GCM", iv, additionalData: new TextEncoder().encode(id) }, a, bayt(n.a))) });
    const r = await so("PUT", API + "/contents/" + id + ".json", { message: "Ovoz: " + id, content: btoa(q), branch: "ovoz-sir" }); if (r.s !== 201 && r.s !== 200 && r.s !== 422) throw Error(xatosi(r)); return true;
  }
  function kuzat(ms) { clearTimeout(kuz); kuz = setTimeout(async () => { // ovozli buyurtmalar kalitini kutadi, oyna yopiq bo'lsa ham
    const L = ol().ovozli || []; if (!L.length) return; try { await yangila(); } catch {}
    for (const id of L) { const x = royxat().find((v) => v.id === id); let b = !x || x.holat === "tayyor" || x.holat === "xato"; if (!b && x.holat === "ovoz") try { b = await ovozYubor(id); if (b) { x.yuborildi = 1; window.__t.toast("Ovozingiz serverga yetdi. Endi ilovani yopsangiz bo'ladi"); } } catch {} if (b) qoy({ ovozli: (ol().ovozli || []).filter((v) => v !== id) }); }
    if (tana && !tana.querySelector("video") && !tana.contains(document.activeElement?.closest?.("textarea,input"))) chiz(); if ((ol().ovozli || []).length) kuzat(10000); }, ms); }
  addEventListener("load", () => kuzat(4000)); document.addEventListener("visibilitychange", () => { if (!document.hidden) kuzat(500); });

  // ---- Arxiv ----
  async function yangila() {
    const r = await so("GET", API + "/releases/tags/avto"); if (r.s !== 200) { if (r.s === 404) { arxiv = []; } else throw Error(r.s === 403 && !ol().kalit ? "GitHub vaqtincha cheklab qo'ydi, birozdan keyin yangilanadi" : xatosi(r)); }
    const F = (r.j && r.j.assets) || [], mp4 = Object.fromEntries(F.filter((f) => /\.mp4$/.test(f.name)).map((f) => [f.name.slice(0, -4), f]));
    const L = []; await Promise.all(F.filter((f) => /\.json$/.test(f.name)).slice(-40).map(async (f) => {
      try { let j = oqilgan[f.id]; if (!j) { j = D ? (await Tarmoq.api.so("GET", f.browser_download_url, {})).j : await (await fetch(f.browser_download_url)).json(); if (!j) return; oqilgan[f.id] = j; } const id = f.name.slice(0, -5); L.push({ ...j, id, url: mp4[id] && mp4[id].browser_download_url, hajm: mp4[id] && mp4[id].size, sana: j.vaqt || Date.parse(f.created_at) / 1000 }); } catch {}
    }));
    const bor = new Set(L.map((x) => x.id)), h = Date.now() / 1000; qoy({ kutilgan: (ol().kutilgan || []).filter((x) => !bor.has(x.id)) });
    arxiv = L.sort((a, b) => b.sana - a.sana); for (const x of arxiv) if ((x.holat === "ishlayapti" || x.holat === "ovoz") && h - x.sana > 19000) { x.holat = "xato"; x.xato = "Server ishi to'xtab qolgan"; }
    olindi = Date.now(); return royxat();
  }
  const royxat = () => [...(ol().kutilgan || []).map((x) => ({ ...x, sana: x.vaqt, holat: Date.now() / 1000 - x.vaqt > 1800 ? "xato" : "navbatda", xato: "Server javob bermadi. Buyurtmani qayta bering" })), ...arxiv];
  const ketyapti = () => royxat().some((x) => x.holat === "navbatda" || x.holat === "ishlayapti" || x.holat === "ovoz");
  const nomi = (x) => "avto_" + x.id.replace(/[^A-Za-z0-9_-]/g, "_") + ".mp4";
  async function blob(x) { // videoni bir marta yuklab oladi
    if (bloblar[x.id]) return bloblar[x.id]; if (!x.url) throw Error("Video hali tayyor emas"); const n = nomi(x);
    if (D) {
      if (!(D.hajm("fayl:" + n) > 0)) { if (!D.olib) throw Error("Ilovaning yangi versiyasi kerak"); jarayon[x.id] = 0; chiz(); try { const r = await Tarmoq.api.olib(x.url, n, (k) => { jarayon[x.id] = k / (x.hajm || 1); const i = tana && tana.querySelector('[data-j="' + x.id + '"]'); if (i) i.style.width = Math.min(100, jarayon[x.id] * 100) + "%"; }); if (r.s !== 200) throw Error("Yuklab olinmadi"); } finally { delete jarayon[x.id]; } }
      bloblar[x.id] = await (await fetch("/chiqish/" + n)).blob();
    } else bloblar[x.id] = await (await fetch(x.url)).blob();
    const k = Object.keys(bloblar); if (k.length > 2) delete bloblar[k[0]]; return bloblar[x.id];
  }
  async function montajga(x) { const b = await blob(x), T = window.__t; if (oyna) yop(); Oyna.yop(); T.setWs("mont"); const m = await T.addMedia(new File([b], (x.nom || "avto").slice(0, 40) + ".mp4", { type: "video/mp4" })); T.mui(); if (!m) throw Error("Video montajga qo'shilmadi"); T.toast("Video montajga qo'shildi"); return m.id; }

  // ---- Oyna ----
  const yop = () => { clearTimeout(taymer); oyna && oyna.remove(); oyna = tana = null; ochilgan = ""; if (Oyna.ochiqmi()) Oyna.bosh(); };
  const ish = (f) => async (ev) => { const b = ev && ev.currentTarget; if (b) b.disabled = true; xab = ""; try { await f(); } catch (e) { xab = e.message || String(e); } if (b) b.disabled = false; chiz(); };
  function kalitQismi() {
    const m = E("input", { className: "tx", type: "password", placeholder: "github_pat_...", ariaLabel: "GitHub kaliti", autocomplete: "off" });
    const saqla = async (q) => { q = String(q || "").trim(); if (!/^(github_pat_|ghp_)\w{20,}$/.test(q)) throw Error("Nusxalangan matn GitHub kalitiga o'xshamaydi. Kalit github_pat_ bilan boshlanadi"); const eski = ol().kalit; qoy({ kalit: q }); const r = await so("GET", API + "/contents/ish.json?ref=zavod"); if (r.s !== 200) { qoy({ kalit: eski || "" }); throw Error(xatosi(r)); } xab = "Kalit saqlandi. Endi mavzu yozsangiz bo'ladi"; };
    return [p("Buyurtma berish uchun GitHub kaliti bir marta kerak. Kalit faqat shu telefonda saqlanadi."),
      E("ol", {}, E("li", { textContent: "Pastdagi tugma GitHub sahifasini ochadi, ruxsat o'zi tanlangan bo'ladi." }), E("li", { textContent: "«Only select repositories»dan yoqlama omborini tanlang." }), E("li", { textContent: "«Generate token»ni bosib, kalitni nusxalang va shu yerga qayting." })),
      E("button", { className: "big asos", textContent: "GitHub sahifasini ochish", onclick: () => (D ? D.brauzer(KALIT_SAHIFA) : window.open(KALIT_SAHIFA, "_blank")) }),
      D && D.bufer ? E("button", { className: "big", style: "margin-top:8px", textContent: "Nusxalangan kalitni qo'yish", onclick: ish(() => saqla(D.bufer())) }) : null,
      E("details", {}, E("summary", { textContent: "Kalitni qo'lda kiritish" }), m, E("button", { className: "big", style: "margin-top:8px;width:100%", textContent: "Saqlash", onclick: ish(() => saqla(m.value)) }))];
  }
  let ovozQ, ovozTing;
  const NAMUNA = "Salom! Men bugun sizlarga juda qiziq bir voqeani aytib beraman. Tong otganda tog'lar ustida bulutlar suzib yurardi, daryo bo'yida esa bolalar kulib o'ynashardi. Hammasi shu kuni boshlandi.";
  function ovozChiz() {
    if (!ovozQ || !forma) return; const n = ovozOl(), s = forma.s; if (ovozTing) { ovozTing.pause(); ovozTing = null; } if (!s.ovozim) return ovozQ.replaceChildren();
    const f = E("input", { type: "file", accept: "audio/*", hidden: true }); f.onchange = ish(async () => { if (f.files[0]) await ovozSaqla(f.files[0]); ovozChiz(); });
    const yoz = (t) => E("button", { className: "big" + (yozgich ? " rcb on" : ""), style: "flex:1;min-height:46px", textContent: yozgich ? "To'xtatish" : t, onclick: ish(yozish) });
    ovozQ.replaceChildren(...(n && !yozgich ? [p("Ovozingiz saqlangan, " + n.s + " soniya. Buyurtmadan keyin ilovani 2-3 daqiqa ochiq qoldiring: ovoz serverga shifrlanib ketadi."), E("div", { className: "row" }, chip("Eshitish", () => { if (ovozTing) { ovozTing.pause(); ovozTing = null; return; } ovozTing = new Audio("data:" + n.t + ";base64," + n.a); ovozTing.play(); }), chip("Qayta yozish", ish(yozish)), chip("O'chirish", () => { localStorage.removeItem(OK); ovozChiz(); }))]
      : [p(yozgich ? "Yozilyapti. O'qib bo'lgach, to'xtating:" : "Bir marta yozib olinadi. Jim xonada, oddiy ohangda shuni o'qing:"), E("p", { style: "color:var(--tx);font-size:16px", textContent: NAMUNA }), E("div", { className: "row" }, yoz("Ovozimni yozish"), yozgich ? null : chip("Fayldan olish", () => f.click())), p("Faqat o'z ovozingiz yoki egasi rozi bo'lgan ovoz uchun."), f]));
  }
  function formaQismi() {
    if (forma) return forma.el; const s = { daqiqa: 1, tik: true, ovozim: false, ...(ol().tanlov || {}) };
    const mav = E("textarea", { className: "tx", rows: 2, maxLength: 12000, id: "avmav", placeholder: "sher, fil, jirafa" }), mat = E("textarea", { className: "tx", rows: 5, maxLength: 12000, ariaLabel: "O'z matningiz", placeholder: "Inglizcha matn. Har qator alohida sahna.\n[lion] This roar can be heard 8 km away." }), ig = E("input", { type: "checkbox", style: "width:22px;height:22px;flex:none" });
    const seg = (k, V) => { const q = E("div", { className: "sg" }, V.map(([v, t]) => { const b = E("button", { textContent: t, className: s[k] === v ? "on" : "", onclick: () => { s[k] = v; qoy({ tanlov: { daqiqa: s.daqiqa, tik: s.tik, ovozim: s.ovozim } }); if (k === "ovozim") ovozChiz(); [...q.children].forEach((c) => c.classList.toggle("on", c === b)); } }); b.setAttribute("aria-label", t); return b; })); return q; };
    let qosh; // mavzuga tayyor matn qo'yilsa, o'z maydoniga o'tkaziladi
    mav.addEventListener("input", () => { const q = mav.value; if (mat.value || !(/^\s*\[/m.test(q) || q.length > 160)) return; mat.value = q; mav.value = [...new Set([...q.matchAll(/^\s*\[([^\]]+)\]/gm)].map((x) => x[1].trim()))].join(", "); qosh.parentNode.open = true; window.__t.toast("Matn «O'z matningiz» maydoniga o'tkazildi"); });
    const el = E("div", {}, E("label", { className: "nm2", htmlFor: "avmav", textContent: "Video nima haqida?" }), mav, p("O'zbekcha yoki inglizcha, vergul bilan bir nechta. Hayvon va tabiat mavzulari eng yaxshi chiqadi."),
      E("label", { className: "nm2", textContent: "Uzunligi" }), seg("daqiqa", [[1, "1 daq"], [3, "3 daq"], [5, "5 daq"], [10, "10 daq"]]), E("label", { className: "nm2", textContent: "Shakli" }), seg("tik", [[true, "Tik 9:16"], [false, "Yotiq 16:9"]]), E("label", { className: "nm2", textContent: "Kim o'qiydi" }), seg("ovozim", [[false, "Tayyor ovoz"], [true, "Mening ovozim"]]), (ovozQ = E("div")),
      E("details", {}, (qosh = E("summary", { textContent: "O'z matningiz va qo'shimcha" })), E("label", { className: "nm2", style: "margin-top:4px", textContent: "O'z matningiz" }), mat, p("Bo'sh qolsa, matn Vikipediyadan olinadi. Yozilsa, video uzunligi matnga qarab chiqadi."),
        E("label", { style: "display:flex;gap:10px;align-items:center;min-height:44px" }, ig, "Tayyor bo'lgach Instagram'ga o'zi joylasin"), p("Video sizga ko'rsatilmasdan chiqadi. Buning uchun GitHub sirlariga IG_TOKEN qo'shilgan bo'lishi kerak."), chip("GitHub sirlarini ochish", () => (D ? D.brauzer : window.open)("https://github.com/" + OMBOR + "/settings/secrets/actions"))),
      E("button", { className: "big asos", textContent: "Videoni tayyorlash", onclick: ish(async () => { await buyurtma({ mavzu: mav.value, matn: mat.value, ig: ig.checked, ...s }); mav.value = mat.value = ""; ig.checked = false; xab = s.ovozim ? "Buyurtma ketdi. Ovozingiz serverga yetguncha ilovani 2-3 daqiqa ochiq qoldiring" : "Buyurtma ketdi. Ilovani yopsangiz ham server ishlayveradi"; rejala(8000); }) }));
    forma = { el, s }; ovozChiz(); return el;
  }
  const HOLAT = { navbatda: "Navbatda", ovoz: "Ovozingizni kutyapti. Ilovani ochiq qoldiring", ishlayapti: "Server tayyorlayapti, odatda 3-10 daqiqa", xato: "Chiqmadi" };
  function qator(x) {
    const t = new Date(x.sana * 1000).toLocaleString("ru", { day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit" }), tayyor = x.holat === "tayyor" && x.url, e = E("div", { className: "av" + (x.holat === "xato" ? " xt" : "") }, E("b", { textContent: x.nom || x.id }),
      E("small", { textContent: tayyor ? t + ", " + Math.floor(x.uzunlik / 60) + ":" + String(Math.round(x.uzunlik % 60)).padStart(2, "0") + ", " + Math.round(x.hajm / 1e6) + " MB" + (x.ig ? (x.ig.ok ? ", Instagram'ga joylandi" : ", Instagram: " + x.ig.xato) : "") : x.holat === "xato" ? t + ". " + (x.xato || HOLAT.xato) : HOLAT[x.holat] || "" }));
    if (x.id in jarayon) e.append(E("div", { className: "yur aniq" }, Object.assign(E("i", { style: "width:" + jarayon[x.id] * 100 + "%" }), {})) ), e.lastChild.firstChild.dataset.j = x.id;
    else if (x.holat === "navbatda" || x.holat === "ishlayapti" || x.holat === "ovoz") e.append(E("div", { className: "yur" }, E("i")));
    if (tayyor) {
      if (ochilgan === x.id && bloblar[x.id]) e.append(E("video", { src: URL.createObjectURL(bloblar[x.id]), controls: true, playsInline: true }));
      e.append(E("div", { className: "row" }, chip("Ko'rish", ish(async () => { if (ochilgan === x.id) { ochilgan = ""; return; } await blob(x); ochilgan = x.id; }), ochilgan === x.id), chip("Joylash", ish(async () => { const b = await blob(x); window.__last = b; window.__lastNom = nomi(x); await Tarmoq.och(b, nomi(x), "ig"); })), chip("Montajga", ish(() => montajga(x))), D ? chip("Ulashish", ish(async () => { await blob(x); D.ulash("fayl:" + nomi(x), ""); })) : null));
      if (x.manbalar && x.manbalar.length) e.append(E("details", {}, E("summary", { textContent: "Kliplar mualliflari" }), p([...new Set(x.manbalar.map((m) => (m.by || "?") + " (" + m.lic + ")"))].join(", ")), chip("Tavsif uchun nusxalash", () => { navigator.clipboard.writeText((x.matnli ? "" : "Text: Wikipedia (CC BY-SA). ") + "Video: Wikimedia Commons, " + [...new Set(x.manbalar.map((m) => (m.by || "?") + " (" + m.lic + ")"))].join(", ")); window.__t.toast("Nusxalandi"); })));
    }
    return e;
  }
  function chiz() {
    if (!tana) return; const L = royxat(), k = ol().kalit, y = tana.parentNode.scrollTop;
    tana.replaceChildren(...[xab ? Object.assign(p(xab, "xb"), { role: "status" }) : null, ...(k ? [formaQismi()] : kalitQismi()), E("h3", { textContent: "Videolar" }), L.length ? E("div", {}, L.map(qator)) : p(olindi ? "Hali video yo'q. Birinchi buyurtma shu yerda ko'rinadi." : "Ro'yxat yuklanmoqda..."), k ? E("details", {}, E("summary", { textContent: "GitHub kaliti" }), p("Kalit saqlangan. Muddati tugasa, o'chirib yangisini qo'ying."), chip("Kalitni o'chirish", ish(async () => { qoy({ kalit: "" }); xab = "Kalit o'chirildi"; }))) : null].filter(Boolean));
    tana.parentNode.scrollTop = xab ? 0 : y;
  }
  function rejala(ms) { clearTimeout(taymer); taymer = setTimeout(aylan, ms); }
  async function aylan() { if (!oyna || !oyna.isConnected) { oyna = tana = null; return; } const oldin = JSON.stringify(royxat()); try { await yangila(); } catch (e) { if (!olindi) { xab = e.message; olindi = 1; } } if (oldin !== JSON.stringify(royxat()) || olindi) { if (!tana?.querySelector("video") && !tana?.contains(document.activeElement?.closest?.("textarea,input"))) chiz(); } rejala(ketyapti() ? (ol().kalit ? 15000 : 90000) : 120000); }

  window.Avto = {
    buyurtma, yangila, royxat, montajga: async (id) => { await yangila(); const x = royxat().find((v) => v.id === id) || (!id && royxat().find((v) => v.holat === "tayyor")); if (!x) throw Error("bunday video yo'q"); return montajga(x); },
    tayyorla: async (id) => { await yangila(); const x = royxat().find((v) => v.id === id); if (!x) throw Error("bunday video yo'q"); window.__last = await blob(x); return (window.__lastNom = nomi(x)); },
    qisqa: () => { const n = royxat().filter((x) => x.holat === "navbatda" || x.holat === "ishlayapti" || x.holat === "ovoz").length; return n ? n + " ta video tayyorlanmoqda" : ""; },
    och() { document.querySelectorAll(".sheet").forEach((e) => e.lock || e.remove()); xab = ""; tana = E("div"); oyna = E("div", { className: "sheet" }, E("div", { className: "avto" }, E("div", { className: "ab" }, E("b", { textContent: "Avto video" }), E("button", { className: "ib", innerHTML: Oyna.ic("x"), ariaLabel: "Yopish", onclick: yop })), tana)); oyna.onclick = (e) => e.target === oyna && yop(); document.body.append(oyna); chiz(); aylan(); },
  };
  document.addEventListener("visibilitychange", () => { if (!document.hidden && oyna) rejala(300); });
})();
