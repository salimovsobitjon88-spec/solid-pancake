/* Multfilm 3D: Shaxmat efiri. Bot o'zi o'ynaydi; YouTube jonli efir chatida tomoshabin "ha" desa, u bilan o'ynaydi.
   Qoidalar va yurishlar: chess.js (chess-lib.js). YouTube so'rovlari: tarmoq.js'dagi Tarmoq.api orqali (Java tomoni). */
(() => {
  const C = window.ChessJS;
  // ---------- Bot: alfa-beta qidiruv ----------
  const QIYMAT = { p: 100, n: 320, b: 330, r: 500, q: 900, k: 0 };
  const PST = { // oq uchun, a8..h1 tartibida
    p: [0,0,0,0,0,0,0,0, 50,50,50,50,50,50,50,50, 10,10,20,30,30,20,10,10, 5,5,10,25,25,10,5,5, 0,0,0,20,20,0,0,0, 5,-5,-10,0,0,-10,-5,5, 5,10,10,-20,-20,10,10,5, 0,0,0,0,0,0,0,0],
    n: [-50,-40,-30,-30,-30,-30,-40,-50, -40,-20,0,0,0,0,-20,-40, -30,0,10,15,15,10,0,-30, -30,5,15,20,20,15,5,-30, -30,0,15,20,20,15,0,-30, -30,5,10,15,15,10,5,-30, -40,-20,0,5,5,0,-20,-40, -50,-40,-30,-30,-30,-30,-40,-50],
    b: [-20,-10,-10,-10,-10,-10,-10,-20, -10,0,0,0,0,0,0,-10, -10,0,5,10,10,5,0,-10, -10,5,5,10,10,5,5,-10, -10,0,10,10,10,10,0,-10, -10,10,10,10,10,10,10,-10, -10,5,0,0,0,0,5,-10, -20,-10,-10,-10,-10,-10,-10,-20],
    r: [0,0,0,0,0,0,0,0, 5,10,10,10,10,10,10,5, -5,0,0,0,0,0,0,-5, -5,0,0,0,0,0,0,-5, -5,0,0,0,0,0,0,-5, -5,0,0,0,0,0,0,-5, -5,0,0,0,0,0,0,-5, 0,0,0,5,5,0,0,0],
    q: [-20,-10,-10,-5,-5,-10,-10,-20, -10,0,0,0,0,0,0,-10, -10,0,5,5,5,5,0,-10, -5,0,5,5,5,5,0,-5, 0,0,5,5,5,5,0,-5, -10,5,5,5,5,5,0,-10, -10,0,5,0,0,0,0,-10, -20,-10,-10,-5,-5,-10,-10,-20],
    k: [-30,-40,-40,-50,-50,-40,-40,-30, -30,-40,-40,-50,-50,-40,-40,-30, -30,-40,-40,-50,-50,-40,-40,-30, -30,-40,-40,-50,-50,-40,-40,-30, -20,-30,-30,-40,-40,-30,-30,-20, -10,-20,-20,-20,-20,-20,-20,-10, 20,20,0,0,0,0,20,20, 20,30,10,0,0,10,30,20],
  };
  function baho(g) { // oq nuqtai nazaridan
    if (g.isCheckmate()) return g.turn() === "w" ? -99999 : 99999;
    if (g.isDraw()) return 0;
    let s = 0; const b = g.board();
    for (let r = 0; r < 8; r++) for (let f = 0; f < 8; f++) { const p = b[r][f]; if (!p) continue; const v = QIYMAT[p.type] + PST[p.type][p.color === "w" ? r * 8 + f : (7 - r) * 8 + f]; s += p.color === "w" ? v : -v; }
    return s;
  }
  function tartib(m) { return m.sort((a, b) => (b.captured ? QIYMAT[b.captured] * 10 - QIYMAT[b.piece] : 0) + (b.promotion ? 800 : 0) - ((a.captured ? QIYMAT[a.captured] * 10 - QIYMAT[a.piece] : 0) + (a.promotion ? 800 : 0))); }
  function negamax(g, d, al, be, rang, tugash) {
    if (d === 0 || g.isGameOver() || performance.now() > tugash) return rang * baho(g);
    let eng = -Infinity;
    for (const m of tartib(g.moves({ verbose: true }))) { g.move(m); const v = -negamax(g, d - 1, -be, -al, -rang, tugash); g.undo(); if (v > eng) eng = v; if (v > al) al = v; if (al >= be) break; }
    return eng;
  }
  function botYurish(g, daraja) {
    const m = g.moves({ verbose: true }); if (!m.length) return null;
    const rang = g.turn() === "w" ? 1 : -1, chuqur = [1, 2, 3][daraja - 1] || 2, tugash = performance.now() + 2500;
    const nat = tartib(m).map((x) => { g.move(x); const v = -negamax(g, chuqur - 1, -Infinity, Infinity, -rang, tugash); g.undo(); return [x, v + Math.random() * (daraja === 1 ? 120 : 25)]; });
    nat.sort((a, b) => b[1] - a[1]); return nat[0][0];
  }

  // ---------- Holat ----------
  const S = { manba: "yt", igNom: "", g: new C(), oq: "Bot", qora: "Bot", tomon: { w: null, b: null }, navbat: [], holat: "toxtagan", daraja: 2, chat: false, chatId: "", sahifa: "", oxirgiYurish: null, vaqt: 0, matn: "", tarix: [], hisob: { odam: 0, bot: 0, durang: 0 } };
  let oyna, el = {}, taymer = 0, chatTaymer = 0, sanoq = 0;
  const API = () => window.Tarmoq && Tarmoq.api;
  const kut = (ms) => new Promise((r) => setTimeout(r, ms));
  const HA = /^(ha+|xa+|yes|ok|men|play|o'?ynayman|oynayman|o‘ynayman|ha o'ynayman|da|давай|хочу)[!.\s]*$/i;

  // ---------- YouTube chat ----------
  async function yt(usul, yol, tana) {
    const a = API(); if (!a) throw Error("Tarmoq moduli yo'q");
    const at = await a.ytToken(), url = "https://www.googleapis.com/youtube/v3/" + yol;
    const r = await a.so(usul, url, { h: { Authorization: "Bearer " + at, ...(tana ? { "Content-Type": "application/json" } : {}) }, tana: tana ? JSON.stringify(tana) : "" });
    if (r.s >= 300) { const x = r.j?.error?.errors?.[0]?.reason || r.j?.error?.message || "HTTP " + r.s; throw Error(String(x)); }
    return r.j;
  }
  async function ig(yol, p) { const a = API(); if (!a?.igApi) throw Error("Tarmoq moduli yo'q"); return a.igApi("GET", yol, p); }
  async function chatTop() {
    if (S.manba === "ig") {
      const g = API()?.ol?.().ig || {};
      if (!g.tok || !g.id) throw Error("Avval «YouTube, Instagram, TikTok» oynasida Instagram'ga ulaning");
      if (g.tur !== "fb") throw Error("Instagram efir izohlarini o'qish uchun Facebook orqali olingan kalit (EAA bilan boshlanadi) kerak. Instagram kaliti bilan buni o'qib bo'lmaydi");
      const j = await ig(g.id + "/live_media", { fields: "id" });
      const id = j?.data?.[0]?.id; if (!id) throw Error("Faol Instagram efiri topilmadi. Avval Instagram'da efirni boshlang");
      S.igNom = g.nom; return id;
    }
    const id = API()?.efirId?.();
    let b = id ? await yt("GET", "liveBroadcasts?part=snippet,status&id=" + id) : null;
    let it = b?.items?.[0];
    if (!it || it.status?.lifeCycleStatus === "complete") { b = await yt("GET", "liveBroadcasts?part=snippet,status&broadcastStatus=active&broadcastType=all&maxResults=5"); it = b?.items?.[0]; }
    if (!it?.snippet?.liveChatId) throw Error("Faol jonli efir topilmadi. Avval «Jonli efir»da efirni boshlang");
    return it.snippet.liveChatId;
  }
  let oxirgiYozuv = 0;
  // Har bir e'lon ekranda ko'rinadi; YouTube'da chatga ham yoziladi (Instagram efiriga API orqali yozib bo'lmaydi)
  async function yoz(t) {
    if (el.elon) el.elon.textContent = t;
    if (!S.chat || !S.chatId || S.manba !== "yt") return;
    try { await yt("POST", "liveChat/messages?part=snippet", { snippet: { liveChatId: S.chatId, type: "textMessageEvent", textMessageDetails: { messageText: t.slice(0, 200) } } }); oxirgiYozuv = Date.now(); }
    catch (e) { holatMatn("Chatga yozilmadi: " + e.message); }
  }
  const korilgan = new Set();
  async function chatOqi() {
    clearTimeout(chatTaymer); if (!S.chat || !oyna) return;
    let kutish = 8000;
    try {
      if (S.manba === "ig") {
        const j = await ig(S.chatId + "/comments", { fields: "id,text,username,timestamp", limit: "50" });
        const birinchi = !S.sahifa; S.sahifa = "bor";
        const r = (j?.data || []).filter((m) => !korilgan.has(m.id)).sort((x, y) => String(x.timestamp).localeCompare(String(y.timestamp)));
        for (const m of r) { korilgan.add(m.id); if (!birinchi) xabarKeldi("ig:" + m.username, m.username || "tomoshabin", (m.text || "").trim(), m.username === S.igNom); }
      } else {
        const j = await yt("GET", "liveChat/messages?" + new URLSearchParams({ liveChatId: S.chatId, part: "snippet,authorDetails", maxResults: "200", ...(S.sahifa ? { pageToken: S.sahifa } : {}) }));
        const birinchi = !S.sahifa; S.sahifa = j.nextPageToken || S.sahifa; kutish = Math.max(6000, j.pollingIntervalMillis || 6000);
        if (!birinchi) for (const m of j.items || []) xabarKeldi(m.authorDetails?.channelId, m.authorDetails?.displayName || "tomoshabin", (m.snippet?.displayMessage || "").trim(), m.authorDetails?.isChatOwner);
      }
    } catch (e) {
      if (/liveChatEnded|liveChatNotFound|forbidden|does not exist|Unsupported get request/i.test(e.message)) { S.chat = false; holatMatn("Efir tugadi yoki izohlar yopildi. Bot o'zi o'ynashda davom etadi"); chiz(); return; }
      holatMatn("Chat o'qilmadi: " + e.message); kutish = 15000;
    }
    chatTaymer = setTimeout(chatOqi, kutish);
  }
  function xabarKeldi(id, nom, t, egasi) {
    if (!t || egasi) return;
    const oyinda = (x) => S.tomon.w?.id === x || S.tomon.b?.id === x;
    if (HA.test(t)) {
      if (oyinda(id) || S.navbat.some((x) => x.id === id)) return;
      if (S.holat === "ikkinchi") { S.tomon.b = { id, nom }; return oyinniBoshla(); }
      S.navbat.push({ id, nom }); chiz();
      if (S.holat === "taklif") odamlarniTayyorla();
      return;
    }
    const navbatdagi = S.tomon[S.g.turn()];
    if (S.holat === "odam" && navbatdagi && navbatdagi.id === id) {
      if (/^(taslim|resign|сдаюсь)/i.test(t)) return tugat("taslim");
      const m = yurishniTop(t); if (!m) return;
      S.g.move(m); S.oxirgiYurish = m; S.vaqt = Date.now(); sanoq++; chiz(); setTimeout(navbatniDavomEt, 500);
    }
  }
  function yurishniTop(t) {
    const x = t.replace(/[\s\-–—]+/g, "").replace(/0/g, "O").replace(/[!?+#]+$/, "");
    const v = [x, x.charAt(0).toUpperCase() + x.slice(1), x.toLowerCase()];
    const u = /^([a-h][1-8])x?([a-h][1-8])([qrbn])?$/i.exec(x);
    for (const s of v) { try { const g = new C(S.g.fen()); const m = g.move(s); if (m) return { from: m.from, to: m.to, promotion: m.promotion }; } catch {} }
    if (u) { try { const g = new C(S.g.fen()); const m = g.move({ from: u[1].toLowerCase(), to: u[2].toLowerCase(), promotion: (u[3] || "q").toLowerCase() }); if (m) return { from: m.from, to: m.to, promotion: m.promotion }; } catch {} }
    return null;
  }

  // ---------- O'yin oqimi ----------
  function holatMatn(t) { S.matn = t; if (el.holat) el.holat.textContent = t; }
  async function taklif() {
    S.holat = "taklif"; S.g = new C(); S.oxirgiYurish = null; S.tomon = { w: null, b: null }; chiz();
    if (!S.chat) return botBilanBoshla();
    if (S.navbat.length) return odamlarniTayyorla();
    holatMatn("Kim o'ynaydi? Chatga «ha» deb yozing");
    await yoz("♟ Shaxmat o'ynaysizmi? Chatga «ha» deb yozing: birinchi yozgan oq, ikkinchisi qora donalarda o'ynaydi. Bitta bo'lsa, botga qarshi. (Play chess? type: yes)");
    const meniki = ++sanoq; kutish(60, "taklif", meniki, "Kim o'ynaydi? Chatga «ha» yoki «o'ynayman» yozing", () => { if (!S.navbat.length) { holatMatn("Hech kim yozmadi, bot o'zi o'ynaydi"); botBilanBoshla(); } });
  }
  // Birinchi tomoshabin oq bo'ladi; ikkinchisi 20 soniya ichida «ha» desa qora, bo'lmasa qorani bot o'ynaydi
  function odamlarniTayyorla() {
    S.tomon = { w: S.navbat.shift(), b: null }; S.oq = S.tomon.w.nom;
    if (S.navbat.length) { S.tomon.b = S.navbat.shift(); return oyinniBoshla(); }
    S.holat = "ikkinchi"; S.qora = "?"; chiz(); holatMatn(S.tomon.w.nom + " oq donalarda. Qora uchun yana kimdir «ha» yozsinmi? 20 soniya");
    yoz("♟ @" + S.tomon.w.nom + " oq donalarda. Yana bir kishi «ha» yozsa, qora donalarda o'ynaydi, aks holda bot o'ynaydi (20 soniya)");
    const meniki = ++sanoq; kutish(20, "ikkinchi", meniki, "Qora donalar uchun chatga «ha» yozing", oyinniBoshla);
  }
  async function oyinniBoshla() {
    S.holat = "odam"; S.g = new C(); S.oq = S.tomon.w.nom; S.qora = S.tomon.b ? S.tomon.b.nom : "Bot"; S.oxirgiYurish = null; S.vaqt = Date.now(); sanoq++; chiz();
    holatMatn(S.oq + " (oq) – " + S.qora + " (qora). Oq yuradi");
    await yoz("♟ O'yin boshlandi: @" + S.oq + " (oq) va " + (S.tomon.b ? "@" + S.qora : "bot") + " (qora). Yurishni chatga yozing: e4, Nf3, O-O yoki e2e4. Har yurishga 2 daqiqa. Taslim: «taslim»");
    navbatniDavomEt();
  }
  function botBilanBoshla() { S.holat = "bot"; S.tomon = { w: null, b: null }; S.g = new C(); S.oq = "Bot 1"; S.qora = "Bot 2"; S.oxirgiYurish = null; chiz(); holatMatn("Bot o'zi bilan o'ynayapti" + (S.chat ? ". O'ynamoqchi bo'lsangiz, chatga «ha» yozing" : "")); setTimeout(navbatniDavomEt, 1500); }
  // Taklifdan keyin ekranda katta teskari sanoq; vaqt tugasa oxir() chaqiriladi
  function kutish(sekund, holat, meniki, yozuv, oxir) {
    clearTimeout(taymer); const tugash = Date.now() + sekund * 1000;
    const qadam = () => {
      if (S.holat !== holat || sanoq !== meniki || !oyna) return;
      const q = Math.max(0, Math.ceil((tugash - Date.now()) / 1000));
      if (el.soat) el.soat.innerHTML = '<div style="font-size:44px;font-weight:900;color:' + (q <= 10 ? "#ff6b6b" : "#ffd166") + '">⏳ ' + Math.floor(q / 60) + ":" + String(q % 60).padStart(2, "0") + '</div><div style="font-size:15px">' + yozuv + "</div>";
      if (q <= 0) return oxir();
      taymer = setTimeout(qadam, 250);
    };
    qadam();
  }
  function soat() {
    clearTimeout(taymer);
    const qadam = () => {
      if (S.holat !== "odam" || !oyna) return;
      const qoldi = 120 - Math.floor((Date.now() - S.vaqt) / 1000);
      const kim = S.tomon[S.g.turn()];
      if (kim) { if (el.soat) el.soat.textContent = "⏱ " + kim.nom + ": " + Math.max(0, qoldi) + " s"; if (qoldi <= 0) return tugat("vaqt"); }
      taymer = setTimeout(qadam, 1000);
    };
    qadam();
  }
  function navbatniDavomEt() {
    if (!oyna || S.holat === "toxtagan" || S.holat === "tugadi") return;
    if (S.g.isGameOver() || S.g.history().length >= 240) return tugat("oxir");
    if (S.holat === "odam" && S.tomon[S.g.turn()]) { S.vaqt = Date.now(); holatMatn((S.g.turn() === "w" ? "Oq: " : "Qora: ") + S.tomon[S.g.turn()].nom + " yuradi" + (S.g.inCheck() ? " (shoh!)" : "")); return soat(); }
    if (S.holat !== "odam" && S.holat !== "bot") return;
    const meniki = sanoq;
    setTimeout(() => {
      if (sanoq !== meniki || !oyna || S.holat === "toxtagan") return;
      const m = botYurish(S.g, S.holat === "bot" ? 2 : S.daraja); if (!m) return tugat("oxir");
      S.g.move(m); S.oxirgiYurish = m; chiz();
      if (S.holat === "bot" && S.chat && S.navbat.length) return tugat("navbat");
      navbatniDavomEt();
    }, S.holat === "bot" ? 1800 : 900);
  }
  async function tugat(sabab) {
    clearTimeout(taymer); const g = S.g; let t;
    if (sabab === "navbat") t = "Bot o'yini to'xtatildi, endi tomoshabin o'ynaydi";
    else if (sabab === "vaqt" || sabab === "taslim") { const k = S.tomon[g.turn()], yutgan = g.turn() === "w" ? S.qora : S.oq; t = "@" + k.nom + (sabab === "vaqt" ? " vaqti tugadi" : " taslim bo'ldi") + ". " + yutgan + " yutdi"; S.tomon[g.turn() === "w" ? "b" : "w"] ? S.hisob.odam++ : S.hisob.bot++; }
    else if (g.isCheckmate()) { const yutgan = g.turn() === "b" ? "w" : "b"; t = "Mat! " + (yutgan === "w" ? S.oq : S.qora) + " yutdi"; if (S.holat === "odam") S.tomon[yutgan] ? S.hisob.odam++ : S.hisob.bot++; }
    else { t = "Durang" + (g.isStalemate() ? " (pat)" : g.isThreefoldRepetition() ? " (uch marta takror)" : g.isInsufficientMaterial() ? " (dona yetmaydi)" : ""); if (S.holat === "odam") S.hisob.durang++; }
    const odamOyini = S.holat === "odam";
    S.tarix = [[new Date().toLocaleTimeString("ru").slice(0, 5), S.oq + " – " + S.qora, t], ...S.tarix].slice(0, 6);
    S.holat = "tugadi"; chiz(); holatMatn(t);
    if (odamOyini || sabab === "vaqt") await yoz("♟ " + t + (S.navbat.length ? "" : ". Yangi o'yin uchun chatga «ha» deb yozing!"));
    await kut(sabab === "navbat" ? 1500 : 6000);
    if (oyna && S.holat === "tugadi") taklif();
  }

  // ---------- Ko'rinish ----------
  const BELGI = { wk: "♔", wq: "♕", wr: "♖", wb: "♗", wn: "♘", wp: "♙", bk: "♚", bq: "♛", br: "♜", bb: "♝", bn: "♞", bp: "♟" };
  function E(t, p = {}, ...b) { const e = Object.assign(document.createElement(t), p); e.append(...b.flat(Infinity).filter((x) => x != null && x !== false)); return e; }
  function chiz() {
    if (!oyna) return;
    const b = S.g.board(), om = S.oxirgiYurish; const kv = [];
    for (let r = 0; r < 8; r++) for (let f = 0; f < 8; f++) {
      const sq = "abcdefgh"[f] + (8 - r), p = b[r][f], och = (r + f) % 2 === 0, bel = om && (om.from === sq || om.to === sq);
      kv.push(E("div", { style: `display:flex;align-items:center;justify-content:center;position:relative;background:${bel ? (och ? "#f6f07a" : "#d8c94a") : och ? "#f0d9b5" : "#b58863"};font-size:min(9.5vw,5.2dvh);line-height:1;color:${p?.color === "w" ? "#fff" : "#111"};text-shadow:${p?.color === "w" ? "0 0 2px #000,0 0 1px #000" : "none"}` },
        p ? BELGI[p.color + p.type] : "", f === 0 ? E("span", { textContent: 8 - r, style: "position:absolute;left:2px;top:1px;font-size:10px;color:#333;text-shadow:none" }) : null, r === 7 ? E("span", { textContent: "abcdefgh"[f], style: "position:absolute;right:2px;bottom:0;font-size:10px;color:#333;text-shadow:none" }) : null));
    }
    el.taxta.replaceChildren(...kv);
    el.oq.textContent = "♔ Oq: " + S.oq; el.qora.textContent = "♚ Qora: " + S.qora;
    el.holat.textContent = S.matn; if (!["odam", "taklif", "ikkinchi"].includes(S.holat) && el.soat) el.soat.textContent = "";
    el.navbat.textContent = S.chat ? "Navbatda: " + (S.navbat.length ? S.navbat.map((x) => x.nom).join(", ") : "hech kim") + " · Hisob: tomoshabinlar " + S.hisob.odam + ", bot " + S.hisob.bot + ", durang " + S.hisob.durang : "Chat ulanmagan: bot o'zi o'ynaydi";
    const h = S.g.history(); el.yurish.textContent = h.slice(-12).map((x, i) => ((h.length - Math.min(12, h.length) + i) % 2 === 0 ? Math.floor((h.length - Math.min(12, h.length) + i) / 2) + 1 + ". " : "") + x).join(" ");
    el.tarix.textContent = S.tarix.map((x) => x.join(" · ")).join("\n");
    el.chatTug.textContent = S.chat ? "Efir chatini uzish" : "YouTube efir chatiga ulash"; el.igTug.hidden = S.chat;
    el.boshTug.textContent = S.holat === "toxtagan" ? "Boshlash" : "To'xtatish";
  }
  function tug(t, f, s = "") { const b = E("button", { textContent: t, style: "flex:1;min-height:40px;border-radius:8px;background:#4772b3;color:#fff;font-weight:600;padding:0 8px;" + s }); b.onclick = async () => { if (b.disabled) return; b.disabled = true; try { await f(); } catch (e) { holatMatn(e.message); } b.disabled = false; }; return b; }
  function toxtat() { S.holat = "toxtagan"; sanoq++; clearTimeout(taymer); chiz(); holatMatn("To'xtatildi"); }
  function och() {
    if (!C) return alert("Shaxmat kutubxonasi yuklanmadi");
    if (oyna) oyna.remove();
    el.taxta = E("div", { style: "display:grid;grid-template-columns:repeat(8,1fr);grid-template-rows:repeat(8,1fr);width:min(96vw,58dvh);aspect-ratio:1;margin:6px auto;border:3px solid #5a3a1a;border-radius:4px;overflow:hidden" });
    el.oq = E("div", { style: "font-weight:700;font-size:16px" }); el.qora = E("div", { style: "font-weight:700;font-size:16px" });
    el.holat = E("div", { style: "font-weight:800;font-size:18px;text-align:center;margin:6px 0;color:#ffd166;min-height:24px" }); el.soat = E("div", { style: "text-align:center;font-weight:700;font-size:16px" });
    el.navbat = E("div", { style: "font-size:13px;color:#ccc;text-align:center" }); el.yurish = E("div", { style: "font:13px monospace;color:#ddd;text-align:center;margin-top:4px;min-height:18px" });
    el.tarix = E("div", { style: "font-size:12px;color:#aaa;white-space:pre-line;margin-top:6px" });
    el.boshTug = tug("Boshlash", async () => { if (S.holat === "toxtagan") { S.holat = "tugadi"; await taklif(); } else toxtat(); });
    const ulan = async (manba) => {
      if (S.chat) { S.chat = false; clearTimeout(chatTaymer); S.navbat = []; holatMatn("Chat uzildi"); chiz(); return; }
      S.manba = manba; holatMatn(manba === "ig" ? "Instagram efiri qidirilmoqda..." : "Efir chati qidirilmoqda...");
      try { S.chatId = await chatTop(); } catch (e) { holatMatn(e.message); return; }
      S.sahifa = ""; korilgan.clear(); S.chat = true; chiz(); holatMatn(manba === "ig" ? "Instagram efir izohlariga ulandi" : "Efir chatiga ulandi"); chatOqi();
      if (S.holat === "bot" || S.holat === "toxtagan" || S.holat === "tugadi") { sanoq++; S.holat = "tugadi"; taklif(); }
    };
    el.chatTug = tug("YouTube efir chatiga ulash", () => ulan("yt"), "background:#c4302b");
    el.igTug = tug("Instagram efir izohlariga ulash", () => ulan("ig"), "background:#c13584");
    el.elon = E("div", { style: "text-align:center;font-weight:800;font-size:17px;color:#fff;background:#2b4a6f;border-radius:8px;padding:6px;margin-top:6px;min-height:22px" });
    const daraja = E("select", { style: "flex:1;min-height:40px;border-radius:8px;background:#282828;color:#fff;border:1px solid #4a4a4a" }, [["1", "Bot: oson"], ["2", "Bot: o'rta"], ["3", "Bot: kuchli"]].map(([v, t]) => E("option", { value: v, textContent: t })));
    daraja.value = String(S.daraja); daraja.onchange = () => { S.daraja = Number(daraja.value); };
    const boshqaruv = E("div", { style: "display:flex;flex-wrap:wrap;gap:6px;margin-top:8px" }, el.boshTug, el.chatTug, el.igTug, daraja, tug("Yopish", () => { toxtat(); S.chat = false; clearTimeout(chatTaymer); oyna.remove(); oyna = null; if (window.Droid && Droid.awake) Droid.awake(false); }, "background:#444"));
    const yashir = tug("Tugmalarni yashirish", () => { boshqaruv.hidden = !boshqaruv.hidden; yashir.textContent = boshqaruv.hidden ? "⚙" : "Tugmalarni yashirish"; }, "flex:none;background:#333;min-height:32px;font-size:12px");
    oyna = E("div", { style: "position:fixed;inset:0;z-index:9999;background:#1b1b1b;color:#eee;overflow:auto;padding:10px;font:500 14px Roboto,system-ui,sans-serif;touch-action:pan-y" },
      E("div", { textContent: "♟ Shaxmat efiri", style: "text-align:center;font-weight:800;font-size:20px" }), el.holat, el.qora, el.taxta, el.oq, el.soat, el.elon, el.navbat, el.yurish,
      E("div", { textContent: "O'ynash uchun chatga «ha» yoki «o'ynayman» yozing. Birinchi yozgan oq, ikkinchisi qora. Yurish: e4, Nf3, O-O yoki e2e4", style: "text-align:center;font-size:13px;color:#9cf;margin-top:6px" }),
      boshqaruv, yashir, el.tarix);
    document.body.append(oyna); if (window.Droid && Droid.awake) Droid.awake(true);
    chiz(); holatMatn(S.holat === "toxtagan" ? "«Boshlash»ni bosing. Efir chatiga ulansangiz, tomoshabinlar o'ynay oladi" : S.matn);
  }
  // Claude boshqaruvi: {ish: "och|boshla|toxtat|yop|chat|holat", manba: "yt|ig", daraja: 1-3}
  async function boshqar({ ish = "holat", manba = "yt", daraja } = {}) {
    if (ish === "holat") return { ochiq: !!oyna, holat: S.holat, chat: S.chat, oq: S.oq, qora: S.qora, hisob: S.hisob, xabar: S.matn };
    if (ish !== "yop" && !oyna) och(); if (daraja) S.daraja = Math.max(1, Math.min(3, +daraja));
    if (ish === "boshla" && S.holat === "toxtagan") el.boshTug.click(); if (ish === "toxtat" && S.holat !== "toxtagan") toxtat();
    if (ish === "chat" && !S.chat) { (manba === "ig" ? el.igTug : el.chatTug).click(); await new Promise((r) => setTimeout(r, 4000)); if (!S.chat) throw Error(S.matn); }
    if (ish === "yop" && oyna) { toxtat(); S.chat = false; clearTimeout(chatTaymer); oyna.remove(); oyna = null; }
    return boshqar({});
  }
  window.Shaxmat = { och, boshqar, _test: { S, botYurish, yurishniTop, xabarKeldi, taklif, tugat, odamlarniTayyorla } };
})();
