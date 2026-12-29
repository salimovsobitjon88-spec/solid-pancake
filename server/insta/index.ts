// Multfilm 3D: videoni Instagramga joylash serveri (ilova uchun API + Claude uchun MCP ulagich).
// Kalitlar ochiq saqlanmaydi: qurilma va ulagich kaliti faqat hash, Instagram tokeni Supabase Vault'da.
import postgres from "npm:postgres@3.4.5";
import { createClient } from "npm:@supabase/supabase-js@2";

const env = (k) => Deno.env.get(k) || "";
const URL0 = env("SUPABASE_URL");
const XIZMAT = env("SUPABASE_SERVICE_ROLE_KEY") || (() => { try { return JSON.parse(env("SUPABASE_SECRET_KEYS")).default || ""; } catch { return ""; } })();
const sql = postgres(env("SUPABASE_DB_URL"), { prepare: false, max: 2, idle_timeout: 20 });
const ombor = createClient(URL0, XIZMAT, { auth: { persistSession: false } }).storage.from("insta");
const G = "https://graph.instagram.com/v27.0/";
const MAX = 50 * 1024 * 1024;
const CORS = { "access-control-allow-origin": "*", "access-control-allow-headers": "content-type,x-kalit,authorization,mcp-protocol-version,mcp-session-id", "access-control-allow-methods": "POST,OPTIONS" };
const json = (d, s = 200) => new Response(JSON.stringify(d), { status: s, headers: { ...CORS, "content-type": "application/json" } });
class Xato extends Error {}
const xato = (m) => { throw new Xato(m); };
const hash = async (t) => [...new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(t)))].map((b) => b.toString(16).padStart(2, "0")).join("");
const tasodif = (n) => [...crypto.getRandomValues(new Uint8Array(n))].map((b) => b.toString(16).padStart(2, "0")).join("");
const UUID = /^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i;
const idmi = (v) => UUID.test(String(v || "")) ? String(v) : xato("id noto'g'ri");
const matnmi = (v) => { const t = String(v ?? "").trim(); if (t.length > 2200) xato("Matn 2200 belgidan oshmasin"); if ((t.match(/#[^\s#]+/g) || []).length > 30) xato("Heshteg 30 tadan oshmasin"); return t; };

async function ig(yol, token, body) {
  const r = await fetch(G + yol, { method: body ? "POST" : "GET", headers: { authorization: "Bearer " + token, ...(body ? { "content-type": "application/json" } : {}) }, body: body ? JSON.stringify(body) : undefined, signal: AbortSignal.timeout(40000) });
  const d = await r.json();
  if (!r.ok || d.error) xato("Instagram: " + String(d.error?.error_user_msg || d.error?.message || r.status).slice(0, 300));
  return d;
}

// ---- Instagram tokeni ----
async function akkQosh(token) {
  token = String(token || "").trim();
  if (token.length < 50 || token.length > 1000 || /\s/.test(token)) xato("Kalit to'liq nusxalanmagan");
  let m = await ig("me?fields=user_id,username", token);
  if (Array.isArray(m.data)) m = m.data[0];
  const igId = String(m.user_id || m.id), nom = String(m.username);
  await sql.begin(async (q) => {
    const [bor] = await q`select sir from insta.akk where ig_id = ${igId} for update`;
    if (bor) { await q`select vault.update_secret(${bor.sir}::uuid, ${token})`; await q`update insta.akk set nom = ${nom}, tugaydi = now() + interval '59 days', yangilandi = now() where ig_id = ${igId}`; }
    else { const [s] = await q`select vault.create_secret(${token}, ${"insta_" + igId}) as id`; await q`insert into insta.akk(ig_id, nom, sir, tugaydi) values (${igId}, ${nom}, ${s.id}, now() + interval '59 days')`; }
  });
  return nom;
}
async function tokenOl(igId) {
  const [a] = await sql`select a.*, s.decrypted_secret as t, a.yangilandi < now() - interval '7 days' as eski, a.tugaydi < now() as tugagan from insta.akk a join vault.decrypted_secrets s on s.id = a.sir where a.ig_id = ${igId}`;
  if (!a) xato("Bu akkaunt ulanmagan");
  if (a.tugagan) xato(a.nom + " kaliti muddati tugagan: ilovada yangi kalit kiriting");
  if (a.eski) try {
    const r = await fetch("https://graph.instagram.com/refresh_access_token?grant_type=ig_refresh_token&access_token=" + encodeURIComponent(a.t), { signal: AbortSignal.timeout(20000) });
    const d = await r.json();
    if (r.ok && d.access_token) { await sql`select vault.update_secret(${a.sir}::uuid, ${d.access_token})`; await sql`update insta.akk set yangilandi = now(), tugaydi = now() + make_interval(secs => ${Number(d.expires_in) || 5000000}) where ig_id = ${igId}`; return d.access_token; }
  } catch { /* eski kalit hali amal qiladi */ }
  return a.t;
}

// ---- Videolar ----
async function tozala() {
  const e = await sql`select id, yol from insta.video v where yaratildi < now() - interval '3 days' and not exists (select 1 from insta.post p where p.video = v.id and p.holat in ('tayyorlanmoqda','chiqmoqda')) limit 50`;
  if (!e.length) return;
  const { error } = await ombor.remove(e.map((v) => v.yol));
  if (!error) await sql`delete from insta.video where id in ${sql(e.map((v) => v.id))}`;
}
async function videoOchir(id) {
  const [v] = await sql`select yol from insta.video where id = ${id}`;
  if (!v) return;
  const [b] = await sql`select 1 from insta.post where video = ${id} and holat in ('tayyorlanmoqda','chiqmoqda')`;
  if (b) xato("Bu video hozir joylanmoqda");
  const { error } = await ombor.remove([v.yol]); if (error) xato("Video o'chmadi: " + error.message);
  await sql`delete from insta.video where id = ${id}`;
}
async function yuklash({ nom, olcham, matn, ai }) {
  olcham = Number(olcham);
  if (!(olcham > 0) || olcham > MAX) xato("Video 50 MB dan katta. Sifatini pasaytirib chiqaring yoki «Ulashish» tugmasidan foydalaning");
  const [j] = await sql`select coalesce(sum(olcham), 0)::bigint as s from insta.video`;
  if (Number(j.s) + olcham > 800 * 1024 * 1024) xato("Serverda joy qolmadi: eski videolarni o'chiring");
  const id = crypto.randomUUID(), yol = id + ".mp4";
  const { data, error } = await ombor.createSignedUploadUrl(yol); if (error) xato("Server: " + error.message);
  await sql`insert into insta.video(id, nom, yol, olcham, matn, ai) values (${id}, ${String(nom || "multfilm.mp4").slice(0, 120)}, ${yol}, ${olcham}, ${matnmi(matn)}, ${!!ai})`;
  return { id, url: data.signedUrl };
}
async function yuklandi(id) {
  const { data, error } = await ombor.list("", { search: id, limit: 1 });
  if (error || !data?.length) xato("Video serverga yetib kelmadi, qayta urinib ko'ring");
  const [v] = await sql`update insta.video set yuklandi = true where id = ${id} returning id`; if (!v) xato("Video topilmadi");
}
async function havola(id, soniya = 86400) {
  const [v] = await sql`select yol from insta.video where id = ${id} and yuklandi`; if (!v) xato("Video topilmadi (3 kundan keyin o'chadi)");
  const { data, error } = await ombor.createSignedUrl(v.yol, soniya); if (error) xato("Havola chiqmadi: " + error.message);
  return data.signedUrl;
}

// ---- Joylash ----
async function joyla({ id, akk, matn, ai }) {
  id = idmi(id);
  const nom = String(akk || "").replace(/^@/, "").trim();
  const [a] = await sql`select ig_id, nom from insta.akk where ig_id = ${nom} or lower(nom) = lower(${nom})`; if (!a) xato("Bunday akkaunt ulanmagan: " + nom);
  const [v] = await sql`select * from insta.video where id = ${id} and yuklandi`; if (!v) xato("Video topilmadi");
  const t = matnmi(matn ?? v.matn), aib = ai == null ? v.ai : !!ai;
  const token = await tokenOl(a.ig_id), url = await havola(id, 3600);
  let p;
  try { [p] = await sql`insert into insta.post(video, nom, ig_id, akk, matn, ai) values (${id}, ${v.nom}, ${a.ig_id}, ${a.nom}, ${t}, ${aib}) returning id`; }
  catch (e) { if (e.code === "23505") xato("Bu video shu akkauntga allaqachon yuborilgan"); throw e; }
  try {
    const k = await ig(a.ig_id + "/media", token, { media_type: "REELS", video_url: url, caption: t, ...(aib ? { is_ai_generated: true } : {}) });
    await sql`update insta.post set konteyner = ${k.id}, ozgardi = now() where id = ${p.id}`;
  } catch (e) { await sql`update insta.post set holat = 'xato', xato = ${String(e.message).slice(0, 400)}, ozgardi = now() where id = ${p.id}`; throw e; }
  // Instagram videoni qayta ishlaguncha fonda kutamiz; vaqt yetmasa, keyingi holat so'rovi davom ettiradi
  EdgeRuntime.waitUntil((async () => { for (let i = 0; i < 20; i++) { await new Promise((r) => setTimeout(r, 6000)); if ((await post(p.id)).holat !== "tayyorlanmoqda") break; } })().catch(() => {}));
  return await post(p.id);
}
async function post(id) {
  let [p] = await sql`select * from insta.post where id = ${id}`; if (!p) xato("Post topilmadi");
  if (p.holat === "chiqmoqda") [p] = await sql`update insta.post set holat = case when ozgardi < now() - interval '3 minutes' then 'noaniq' else holat end where id = ${id} returning *`;
  if (p.holat === "tayyorlanmoqda" && !p.konteyner) [p] = await sql`update insta.post set holat = case when ozgardi < now() - interval '3 minutes' then 'xato' else holat end, xato = case when ozgardi < now() - interval '3 minutes' then 'Server uzilib qoldi, qayta urinib ko''ring' else xato end where id = ${id} returning *`;
  if (p.holat === "tayyorlanmoqda" && p.konteyner) {
    let token, s;
    try { token = await tokenOl(p.ig_id); s = await ig(p.konteyner + "?fields=status_code,status", token); } catch (e) { return korin({ ...p, xato: e instanceof Xato ? e.message : null }); }
    if (s.status_code === "ERROR" || s.status_code === "EXPIRED") [p] = await sql`update insta.post set holat = 'xato', xato = ${"Instagram videoni qabul qilmadi: " + String(s.status || s.status_code).slice(0, 300)}, ozgardi = now() where id = ${id} and holat = 'tayyorlanmoqda' returning *`;
    else if (s.status_code === "FINISHED") {
      const [bizniki] = await sql`update insta.post set holat = 'chiqmoqda', ozgardi = now() where id = ${id} and holat = 'tayyorlanmoqda' returning id`;
      if (bizniki) {
        let h, x = null, m = null;
        try { m = (await ig(p.ig_id + "/media_publish", token, { creation_id: p.konteyner })).id; h = "joylandi"; }
        catch (e) { h = e instanceof Xato ? "xato" : "noaniq"; x = e instanceof Xato ? e.message : "Javob kelmadi. Qayta joylashdan oldin Instagramni tekshiring"; }
        await sql`update insta.post set holat = ${h}, xato = ${x}, media_id = ${m}, ozgardi = now() where id = ${id}`;
      }
    }
    [p] = await sql`select * from insta.post where id = ${id}`;
  }
  return korin(p);
}
const korin = (p) => ({ id: p.id, video: p.nom, akkaunt: p.akk, holat: p.holat, xato: p.xato, media_id: p.media_id, vaqt: p.yaratildi });
async function umumiy() {
  await tozala().catch(() => {});
  const [akk, videolar, postlar, u] = await Promise.all([
    sql`select ig_id, nom, tugaydi from insta.akk order by nom`,
    sql`select id, nom, olcham, matn, ai, yaratildi from insta.video where yuklandi order by yaratildi desc limit 30`,
    sql`select * from insta.post order by yaratildi desc limit 10`,
    sql`select 1 from insta.ulagich`]);
  return { akk, videolar, postlar: postlar.map(korin), ulagich: !!u.length };
}

// ---- Ilova API ----
async function api(b, kalit) {
  if (b.op === "ulan") {
    await sql`delete from insta.qurilma where not ok and yaratildi < now() - interval '1 hour'`;
    const [n] = await sql`select count(*)::int as n from insta.qurilma where not ok`; if (n.n >= 20) xato("Hozir juda ko'p so'rov, bir soatdan keyin urinib ko'ring");
    const k = tasodif(32), H = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789", kod = [...crypto.getRandomValues(new Uint8Array(6))].map((x) => H[x % 32]).join("");
    await sql`insert into insta.qurilma(hash, kod) values (${await hash(k)}, ${kod})`;
    return { kalit: k, kod };
  }
  const [q] = kalit ? await sql`update insta.qurilma set korildi = now() where hash = ${await hash(kalit)} returning id, ok, kod` : [];
  if (!q) return { ulanmagan: true };
  if (!q.ok) return { kutilmoqda: true, kod: q.kod };
  switch (b.op) {
    case "holat": return await umumiy();
    case "yuklash": return await yuklash(b);
    case "yuklandi": await yuklandi(idmi(b.id)); return {};
    case "havola": return { url: await havola(idmi(b.id)) };
    case "joyla": return await joyla(b);
    case "post": return await post(idmi(b.id));
    case "video_ochir": await videoOchir(idmi(b.id)); return {};
    case "akk_qosh": return { nom: await akkQosh(b.token) };
    case "akk_ochir": await sql.begin(async (t) => { const [a] = await t`delete from insta.akk where ig_id = ${String(b.ig_id)} returning sir`; if (a) await t`delete from vault.secrets where id = ${a.sir}`; }); return {};
    case "ulagich": { const k = tasodif(32); await sql`insert into insta.ulagich(id, hash) values (1, ${await hash(k)}) on conflict (id) do update set hash = excluded.hash, yaratildi = now()`; return { url: URL0 + "/functions/v1/insta/mcp/" + k }; }
    case "ulagich_ochir": await sql`delete from insta.ulagich`; return {};
    case "uzil": await sql`delete from insta.qurilma where id = ${q.id}`; return {};
  }
  xato("Noma'lum buyruq");
}

// ---- Claude uchun MCP ulagich ----
const ob = (properties, required = []) => ({ type: "object", properties, required, additionalProperties: false });
const VOSITA = [
  { name: "videolar", description: "Multfilm 3D ilovasidan serverga yuborilgan videolar, ulangan Instagram akkauntlari va oxirgi postlar holati.", inputSchema: ob({}), annotations: { title: "Videolar va akkauntlar", readOnlyHint: true, openWorldHint: false } },
  { name: "joyla", description: "Serverdagi videoni Instagramga Reels qilib DARHOL va OMMAVIY joylaydi. Avval 'videolar' ni chaqiring. Foydalanuvchi akkaunt, video va matnni shu suhbatda tasdiqlagandan keyingina ishlating. Keyin 'post_holati' bilan natijani tekshiring.", inputSchema: ob({ video_id: { type: "string", description: "'videolar' qaytargan id" }, akkaunt: { type: "string", description: "Instagram nomi" }, matn: { type: "string", description: "Post matni va heshteglar, 2200 belgigacha" }, ai_belgisi: { type: "boolean", description: "Instagramning AI belgisi" } }, ["video_id", "akkaunt", "matn"]), annotations: { title: "Instagramga joylash", readOnlyHint: false, destructiveHint: true, idempotentHint: false, openWorldHint: true } },
  { name: "post_holati", description: "Post joylandimi, tekshiradi. Holat 'tayyorlanmoqda' bo'lsa, yarim daqiqadan keyin yana chaqiring. 'noaniq' bo'lsa, qayta joylamang: foydalanuvchi Instagramni tekshirsin.", inputSchema: ob({ post_id: { type: "string" } }, ["post_id"]), annotations: { title: "Post holati", readOnlyHint: false, destructiveHint: false, openWorldHint: true } },
  { name: "video_havolasi", description: "Videoning 24 soatlik havolasi: boshqa ulagich (masalan Windsor.ai) orqali joylash yoki ko'rish uchun.", inputSchema: ob({ video_id: { type: "string" } }, ["video_id"]), annotations: { title: "Video havolasi", readOnlyHint: true, openWorldHint: false } },
];
async function vosita(nom, a = {}) {
  if (nom === "videolar") { const u = await umumiy(); return { akkauntlar: u.akk.map((x) => x.nom), videolar: u.videolar, postlar: u.postlar }; }
  if (nom === "joyla") return await joyla({ id: a.video_id, akk: a.akkaunt, matn: a.matn, ai: a.ai_belgisi });
  if (nom === "post_holati") return await post(idmi(a.post_id));
  if (nom === "video_havolasi") return { url: await havola(idmi(a.video_id)), muddat: "24 soat" };
  xato("Bunday vosita yo'q: " + nom);
}
async function mcp(req, kalit) {
  const [u] = kalit ? await sql`select 1 from insta.ulagich where hash = ${await hash(kalit)}` : [];
  if (!u) return json({ error: "Ulagich kaliti noto'g'ri" }, 403);
  if (req.method !== "POST") return new Response(null, { status: 405, headers: { ...CORS, allow: "POST" } });
  let b; try { b = await req.json(); } catch { return json({ jsonrpc: "2.0", id: null, error: { code: -32700, message: "JSON xato" } }, 400); }
  const bir = async (m) => {
    if (m?.id == null) return null;
    const ok = (result) => ({ jsonrpc: "2.0", id: m.id, result });
    if (m.method === "initialize") return ok({ protocolVersion: ["2024-11-05", "2025-03-26", "2025-06-18", "2025-11-25"].includes(m.params?.protocolVersion) ? m.params.protocolVersion : "2025-06-18", capabilities: { tools: {} }, serverInfo: { name: "Multfilm 3D Instagram", version: "1.0.0" }, instructions: "Multfilm 3D videolarini Instagramga joylaydi. Joylashdan oldin akkaunt, video va matnni foydalanuvchiga ko'rsatib, tasdiq oling." });
    if (m.method === "ping") return ok({});
    if (m.method === "tools/list") return ok({ tools: VOSITA });
    if (m.method === "tools/call") try { return ok({ content: [{ type: "text", text: JSON.stringify(await vosita(m.params?.name, m.params?.arguments)) }] }); }
      catch (e) { if (!(e instanceof Xato)) console.error(e.message); return ok({ isError: true, content: [{ type: "text", text: e instanceof Xato ? e.message : "Serverda xato" }] }); }
    return { jsonrpc: "2.0", id: m.id, error: { code: -32601, message: "Noma'lum usul" } };
  };
  const j = Array.isArray(b) ? (await Promise.all(b.slice(0, 10).map(bir))).filter(Boolean) : await bir(b);
  return !j || (Array.isArray(j) && !j.length) ? new Response(null, { status: 202, headers: CORS }) : json(j);
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response(null, { status: 204, headers: CORS });
  const yol = new URL(req.url).pathname.split("/insta").slice(1).join("/insta");
  try {
    if (yol.startsWith("/mcp")) return await mcp(req, yol.split("/")[2] || (req.headers.get("authorization") || "").replace(/^Bearer /i, ""));
    if (yol === "/api" && req.method === "POST") return json(await api(await req.json(), req.headers.get("x-kalit")));
    return json({ error: "Topilmadi" }, 404);
  } catch (e) {
    if (e instanceof Xato) return json({ xato: e.message });
    console.error(e.message); return json({ xato: "Serverda xato, birozdan keyin urinib ko'ring" }, 500);
  }
});
