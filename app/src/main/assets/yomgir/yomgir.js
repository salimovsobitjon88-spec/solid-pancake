/* Multfilm 3D: "Yomg'ir haykaltarosh" tayyor sahnasi. Manba: manba/yomgir/y.cpp (WebAssembly). Internetsiz ishlaydi. */
(() => {
  const F = 360, FPS = 30, Y = "yomgir/", OLCH = { 540: [540, 960, 5e6], 720: [720, 1280, 9e6], 1080: [1080, 1920, 16e6] };
  const E = (t, p = {}, ...b) => { const e = Object.assign(document.createElement(t), p); e.append(...b.filter((x) => x != null)); return e; };
  const ISHCHI = `let k,m;onmessage=async(e)=>{const d=e.data;try{if(d.mod){const im={};for(const i of WebAssembly.Module.imports(d.mod))(im[i.module]??={})[i.name]=()=>0;const x=await WebAssembly.instantiate(d.mod,im);x.exports._initialize&&x.exports._initialize();k=x.exports.kadr;m=x.exports.memory;postMessage({tayyor:1});return}
const t=performance.now(),p=k(d.w,d.h,d.f,d.aa),b=new Uint8ClampedArray(d.w*d.h*4);b.set(new Uint8Array(m.buffer,p,b.length));postMessage({f:d.f,b,vaqt:performance.now()-t},[b.buffer])}catch(x){postMessage({xato:String(x&&x.message||x),f:d.f})}}`;
  let mod;
  const modul = async () => mod ||= await WebAssembly.compile(await (await fetch(Y + "y.wasm")).arrayBuffer());
  const soni = (s) => { const c = navigator.hardwareConcurrency || 4, x = navigator.deviceMemory || 4; return Math.max(1, Math.min(c - 1, x <= 3 ? 2 : x <= 4 ? 3 : 5, s === 1080 ? (x >= 8 ? 4 : 2) : 9)); };
  async function guruh(n) {
    const m = await modul(), u = URL.createObjectURL(new Blob([ISHCHI], { type: "text/javascript" })), g = [];
    for (let i = 0; i < n; i++) { const w = new Worker(u); g.push(w); }
    try { await Promise.all(g.map((w) => new Promise((h, r) => { w.onmessage = (e) => e.data.tayyor ? h() : r(Error(e.data.xato)); w.onerror = () => r(Error("Ishchi ochilmadi")); w.postMessage({ mod: m }); }))); }
    catch (e) { g.forEach((w) => w.terminate()); throw e; } finally { URL.revokeObjectURL(u); }
    return g;
  }
  const chiz = (w, f, W, H, aa) => new Promise((h, r) => { w.onmessage = (e) => e.data.xato ? r(Error(e.data.xato)) : h(e.data); w.onerror = (e) => r(Error(e.message || "Xotira yetmadi")); w.postMessage({ f, w: W, h: H, aa }); });
  const daq = (s) => s < 90 ? Math.max(1, Math.round(s)) + " soniya" : Math.round(s / 60) + " daqiqa";
  function yoz(c, W, H, f, a, b) {
    const t = f / FPS, al = t < 2.3 ? 1 : t < 2.8 ? (2.8 - t) * 2 : 0; if (!al || !(a || b)) return;
    c.save(); c.globalAlpha = al; c.textAlign = "center"; c.lineJoin = "round"; c.strokeStyle = "rgba(5,10,20,.8)";
    for (const [s, y, o, r] of [[a, .180, .054, "#fff"], [b, .238, .026, "#96e1eb"]]) { if (!s) continue; let z = H * o; c.font = `800 ${z}px Roboto,Arial,sans-serif`; const q = c.measureText(s).width; if (q > W * .9) { z *= W * .9 / q; c.font = `800 ${z}px Roboto,Arial,sans-serif`; } c.lineWidth = H * .005; c.strokeText(s, W / 2, H * y); c.fillStyle = r; c.fillText(s, W / 2, H * y); }
    c.restore();
  }
  async function kodek(W, H, br) { for (const codec of ["avc1.640028", "avc1.4d0028", "avc1.42e028", "avc1.42001f"]) { const c = { codec, width: W, height: H, bitrate: br, framerate: FPS }; try { if ((await VideoEncoder.isConfigSupported(c)).supported) return c; } catch {} } throw Error("Bu telefon shu o'lchamda video yoza olmadi, kichikroq o'lcham tanlansa bo'ladi"); }
  function ovozQosh(mx, u, F) { let p = 0, i = 0; const q = 1024 / 48000 * 1e6, d = new Uint8Array([0x11, 0x90]); while (p + 7 < u.length && i * q < F / FPS * 1e6) { const n = ((u[p + 3] & 3) << 11) | (u[p + 4] << 3) | (u[p + 5] >> 5), h = u[p + 1] & 1 ? 7 : 9; mx.addAudioChunkRaw(u.slice(p + h, p + n), "key", Math.round(i * q), Math.round(q), i ? undefined : { decoderConfig: { codec: "mp4a.40.2", sampleRate: 48000, numberOfChannels: 2, description: d } }); p += n; i++; } }
  const skript = () => window.Mp4Muxer ? Promise.resolve() : new Promise((h, r) => document.head.append(E("script", { src: Y + "mp4-muxer.js", onload: h, onerror: () => r(Error("mp4-muxer ochilmadi")) })));
  async function video(s, a, b, holat, toxta, F = 360) {
    const [W, H, br] = OLCH[s]; if (!window.VideoEncoder) throw Error("Android System WebView yangilanishi kerak");
    await skript(); const c = await kodek(W, H, br), g = await guruh(soni(s)); let xato;
    const mx = new Mp4Muxer.Muxer({ target: new Mp4Muxer.ArrayBufferTarget(), fastStart: "in-memory", video: { codec: "avc", width: W, height: H, frameRate: FPS }, audio: { codec: "aac", sampleRate: 48000, numberOfChannels: 2 } });
    const en = new VideoEncoder({ output: (q, m) => mx.addVideoChunk(q, m), error: (e) => { xato = e; } }); 
    try {
      en.configure(c); const k = E("canvas", { width: W, height: H }), x = k.getContext("2d"), kut = new Map(), t0 = performance.now(); let nav = 0, yozildi = 0;
      const yozuv = async () => { while (kut.has(yozildi)) { const f = yozildi, d = kut.get(f); kut.delete(f); x.putImageData(new ImageData(d, W, H), 0, 0); yoz(x, W, H, f, a, b); const v = new VideoFrame(k, { timestamp: Math.round(f * 1e6 / FPS), duration: Math.round(1e6 / FPS) }); en.encode(v, { keyFrame: f % 30 === 0 }); v.close(); yozildi++; const o = (performance.now() - t0) / 1000; holat(yozildi, yozildi >= g.length * 2 ? o / yozildi * (F - yozildi) : 0, k); } };
      await Promise.all(g.map(async (w) => { while (nav < F && !toxta.t && !xato) { const f = nav++; const r = await chiz(w, f, W, H, 2); kut.set(f, r.b); await yozuv(); } }));
      if (toxta.t) return null; if (xato) throw xato; await en.flush(); if (xato) throw xato;
      ovozQosh(mx, new Uint8Array(await (await fetch(Y + "ovoz.aac")).arrayBuffer()), F); mx.finalize();
      return { blob: new Blob([mx.target.buffer], { type: "video/mp4" }), vaqt: (performance.now() - t0) / 1000 };
    } finally { g.forEach((w) => w.terminate()); try { en.close(); } catch {} }
  }
  async function saqla(blob, nom) {
    if (!window.Droid) { const a = E("a", { href: URL.createObjectURL(blob), download: nom }); document.body.append(a); a.click(); a.remove(); return nom; }
    if (!Droid.open(nom, "video/mp4")) throw Error("Fayl ochilmadi"); const Q = 786432;
    for (let p = 0; p < blob.size; p += Q) { const u = new Uint8Array(await blob.slice(p, p + Q).arrayBuffer()); let s = ""; for (let i = 0; i < u.length; i += 32768) s += String.fromCharCode.apply(0, u.subarray(i, i + 32768)); if (!Droid.write(p, btoa(s))) throw Error("Xotirada joy yetmadi"); }
    const j = Droid.close(true); if (!j || j.startsWith("xato")) throw Error(j || "Saqlanmadi"); return j;
  }
  function och() {
    document.querySelectorAll(".sheet").forEach((e) => e.remove());
    const toxta = { t: 0 }; let band = 0, olcham = 720;
    const ekran = E("canvas", { width: 270, height: 480, style: "display:block;margin:10px auto;height:34dvh;aspect-ratio:9/16;border-radius:10px;background:#0b121b" });
    const holat = E("p", { role: "status", style: "margin:8px 0;line-height:1.45;min-height:1.45em", textContent: "Namuna chizilyapti..." });
    const chiziq = E("progress", { max: F, value: 0, hidden: true, style: "width:100%;height:8px" });
    const may = (v, l) => E("input", { type: "text", value: v, maxLength: 40, ariaLabel: l, placeholder: l, style: "width:100%;min-height:44px;margin-top:6px;padding:8px 10px;border-radius:8px;background:var(--box);color:inherit;border:1px solid var(--fld);font:inherit;user-select:text;-webkit-user-select:text" });
    const a = may("WHAT'S INSIDE?", "Katta yozuv"), b = may("Guess before the lightning", "Kichik yozuv");
    const tan = E("div", { style: "display:flex;gap:8px;margin-top:10px" }); for (const s of [540, 720, 1080]) { const q = E("button", { className: "chip", textContent: s + "p", style: "flex:1;min-height:44px" }); q.onclick = () => { if (band) return; olcham = s; for (const z of tan.children) { const y = z === q; z.style.background = y ? "var(--sel)" : ""; z.setAttribute("aria-pressed", y); } }; tan.append(q); }
    const tug = (t, f, i) => { const q = E("button", { className: "big" + (i ? " alt" : ""), textContent: t, style: "width:100%;min-height:46px;margin-top:8px" }); q.onclick = f; return q; };
    const kor = (k) => ekran.getContext("2d").drawImage(k, 0, 0, 270, 480), natija = E("div");
    const qulf = (y) => { band = y; oyna.lock = !!y; sinov.hidden = boshla.hidden = yop.hidden = !!y; toxt.hidden = !y; chiziq.hidden = !y; a.disabled = b.disabled = !!y; window.Droid && Droid.awake(!!y); };
    const xatoYoz = (e) => { holat.textContent = "Bo'lmadi: " + (e.message || e); };
    const sinov = tug("Tezligini o'lchash", async () => {
      if (band) return; qulf(1); chiziq.hidden = true; toxt.hidden = true; natija.replaceChildren(); holat.textContent = "O'lchanyapti, bir daqiqagacha ketishi mumkin..."; let g;
      try { const [W, H] = OLCH[olcham]; g = await guruh(soni(olcham)); await Promise.all(g.map((w, i) => chiz(w, 20 + i, W, H, 2))); const t = performance.now(); const r = await Promise.all(g.map((w, i) => chiz(w, 60 + i * 47, W, H, 2))); const s = (performance.now() - t) / 1000 / g.length; const k = E("canvas", { width: W, height: H }); k.getContext("2d").putImageData(new ImageData(r[r.length - 1].b, W, H), 0, 0); kor(k); holat.textContent = `${olcham}p: bitta kadr ${s.toFixed(1)} soniya (${g.length} ishchi). Butun video taxminan ${daq(s * F)}.`; }
      catch (e) { xatoYoz(e); } finally { g && g.forEach((w) => w.terminate()); qulf(0); }
    }, 1);
    const boshla = tug("Videoni chizish", async () => {
      if (band) return; toxta.t = 0; natija.replaceChildren(); qulf(1); chiziq.value = 0; holat.textContent = "Boshlandi...";
      try {
        const r = await video(olcham, a.value.trim(), b.value.trim(), (n, q, k) => { chiziq.value = n; holat.textContent = `${n} / ${F} kadr` + (q ? `, taxminan ${daq(q)} qoldi` : "") + ". Ilova ochiq tursa, to'xtamaydi."; kor(k); }, toxta);
        if (!r) { holat.textContent = "To'xtatildi."; return; }
        const nom = "yomgir-bori-" + olcham + "-" + Date.now().toString(36) + ".mp4", v = E("video", { src: URL.createObjectURL(r.blob), controls: true, loop: true, playsInline: true, style: "width:100%;max-height:46dvh;border-radius:8px;background:#000;margin-top:8px" }); natija.append(v);
        const j = await saqla(r.blob, nom); holat.textContent = `Tayyor: ${daq(r.vaqt)}da chizildi, ${(r.blob.size / 1e6).toFixed(1)} MB. ${window.Droid ? "Galereyada: " + j : ""}`;
        if (window.Droid) natija.append(tug("Ulashish", () => Droid.share(), 1)); if (window.Insta) natija.append(tug("Instagramga joylash", () => Insta.och(r.blob, nom), 1));
      } catch (e) { xatoYoz(e); } finally { qulf(0); }
    });
    const toxt = tug("To'xtatish", () => { toxta.t = 1; holat.textContent = "To'xtatilyapti..."; }, 1); toxt.hidden = true;
    const yop = tug("Yopish", () => oyna.remove(), 1);
    const quti = E("div", { style: "max-height:92dvh;overflow:auto;touch-action:pan-y" }, E("div", { textContent: "Yomg'ir haykaltarosh", style: "font-weight:700;font-size:17px" }), E("p", { textContent: "Yomg'ir toshni yo'nadi, ichidan jonli bo'ri chiqadi. 12 soniya, ovozi bilan.", style: "margin:4px 0;color:var(--mut);line-height:1.45" }), ekran, holat, chiziq, natija, a, b, tan, boshla, sinov, toxt, yop);
    const oyna = E("div", { className: "sheet" }, quti); document.body.append(oyna); tan.children[1].click();
    (async () => { let g; try { g = await guruh(1); const r = await chiz(g[0], 296, 270, 480, 2); if (!band) { ekran.getContext("2d").putImageData(new ImageData(r.b, 270, 480), 0, 0); holat.textContent = "Tayyor."; } } catch (e) { xatoYoz(e); } finally { g && g[0].terminate(); } })();
  }
  window.Yomgir = { och, video };
})();
