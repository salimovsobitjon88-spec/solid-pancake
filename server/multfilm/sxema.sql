-- Multfilm 3D: ilovani Claude orqali boshqarish (Supabase). Claude multfilm.buyruq'ga yozadi, ilova multfilm_sync bilan oladi.
create schema if not exists multfilm;
revoke all on schema multfilm from public;
create table multfilm.qurilma(hash text primary key, kod text not null, ok boolean not null default false, yaratildi timestamptz not null default now(), korildi timestamptz not null default now());
create table multfilm.holat(id int primary key default 1 check (id = 1), holat jsonb not null, vaqt timestamptz not null default now());
create table multfilm.buyruq(id bigint generated always as identity primary key, amallar jsonb not null check (jsonb_typeof(amallar) = 'array'), holat text not null default 'kutmoqda' check (holat in ('kutmoqda','bajarilmoqda','tayyor','xato','eskirdi')), natija jsonb, surat text, yaratildi timestamptz not null default now(), olindi timestamptz, tugadi timestamptz);
alter table multfilm.qurilma enable row level security;
alter table multfilm.holat enable row level security;
alter table multfilm.buyruq enable row level security;

-- Ilova: holatini beradi, natijalarni topshiradi, yangi buyruqlarni oladi
create or replace function public.multfilm_sync(p_kalit text, p_holat jsonb default null, p_natija jsonb default '[]'::jsonb) returns jsonb
language plpgsql security definer set search_path to '' as $f$
declare h text; q multfilm.qurilma; r jsonb; k text; b jsonb;
begin
  if length(coalesce(p_kalit,'')) < 32 or length(p_kalit) > 128 then return jsonb_build_object('xato','kalit'); end if;
  if coalesce(octet_length(p_holat::text),0) > 2000000 or coalesce(octet_length(p_natija::text),0) > 6000000 then return jsonb_build_object('xato','katta'); end if;
  h := encode(sha256(convert_to(p_kalit,'UTF8')),'hex');
  select * into q from multfilm.qurilma where hash = h;
  if not found then
    delete from multfilm.qurilma where not ok and yaratildi < now() - interval '1 hour';
    if (select count(*) from multfilm.qurilma where not ok) >= 30 then return jsonb_build_object('xato','band'); end if;
    k := upper(substr(replace(gen_random_uuid()::text,'-',''),1,8));
    insert into multfilm.qurilma(hash,kod) values (h,k);
    return jsonb_build_object('kutilmoqda',true,'kod',k);
  end if;
  update multfilm.qurilma set korildi = now() where hash = h;
  if not q.ok then return jsonb_build_object('kutilmoqda',true,'kod',q.kod); end if;
  if p_holat is not null then
    insert into multfilm.holat(id,holat) values (1,p_holat) on conflict (id) do update set holat = excluded.holat, vaqt = now();
  end if;
  for r in select value from jsonb_array_elements(case when jsonb_typeof(p_natija) = 'array' then p_natija else '[]'::jsonb end) loop
    update multfilm.buyruq set holat = case when (r->>'ok')::boolean then 'tayyor' else 'xato' end, natija = r->'natija', surat = r->>'surat', tugadi = now()
      where id = (r->>'id')::bigint and holat = 'bajarilmoqda';
  end loop;
  update multfilm.buyruq set holat = 'eskirdi' where holat = 'kutmoqda' and yaratildi < now() - interval '1 hour';
  update multfilm.buyruq set surat = null where surat is not null and yaratildi < now() - interval '1 day';
  delete from multfilm.buyruq where yaratildi < now() - interval '14 days';
  with o as (select id from multfilm.buyruq where holat = 'kutmoqda' order by id limit 10 for update skip locked),
       u as (update multfilm.buyruq x set holat = 'bajarilmoqda', olindi = now() from o where x.id = o.id returning x.id, x.amallar)
  select coalesce(jsonb_agg(jsonb_build_object('id',id,'amallar',amallar) order by id),'[]'::jsonb) into b from u;
  return jsonb_build_object('ok',true,'buyruqlar',b);
end $f$;

create or replace function public.multfilm_uzil(p_kalit text) returns void language sql security definer set search_path to '' as $f$
  delete from multfilm.qurilma where hash = encode(sha256(convert_to(p_kalit,'UTF8')),'hex') $f$;

revoke all on function public.multfilm_sync(text,jsonb,jsonb), public.multfilm_uzil(text) from public, authenticated;
grant execute on function public.multfilm_sync(text,jsonb,jsonb), public.multfilm_uzil(text) to anon;
