// linhadesintra.pt — worker
// - De 2 em 2 minutos (cron) vai buscar partidas e chegadas à Infraestruturas de Portugal (IP)
//   para todas as estações da Linha de Sintra e guarda um "snapshot" em KV.
// - Serve esse snapshot em /api/snapshot (rápido, em cache) e o site estático (pasta public/).

const BASE = 'https://servicos.infraestruturasdeportugal.pt/negocios-e-servicos';

// Estações. Onde já sabemos o NodeID da IP, fica fixo; as outras são procuradas uma vez e guardadas.
const STATIONS = {
  sin: { id: 9461101 },
  pos: { q: 'PORTELA', re: /PORTELA.*SINTRA|PORTELA SINT/ },
  alg: { q: 'ALGUEIR', re: /ALGUEIR/ },
  mer: { q: 'MERC', re: /MERC[EÊ]S/ },
  rio: { q: 'RIO DE MOURO', re: /RIO DE MOURO/ },
  cac: { q: 'AGUALVA', re: /AGUALVA|CAC[EÉ]M/ },
  mas: { id: 9460137 },
  mab: { q: ['MONTE ABRAAO', 'MONTE ABRAÃO', 'ABRAAO', 'MONTE'], re: /MONTE.?ABRA/ },
  que: { q: 'QUELUZ', re: /QUELUZ/ },
  ama: { q: 'AMADORA', re: /^AMADORA/ },
  reb: { q: 'REBOLEIRA', re: /REBOLEIRA/ },
  dam: { q: 'DAMAIA', re: /DAMAIA/ },
  ben: { q: 'BENFICA', re: /^BENFICA/ },
  cmp: { q: 'CAMPOLIDE', re: /CAMPOLIDE/ },
  ros: { id: 9459006 },
  str: { q: 'SETE RIOS', re: /SETE RIOS/ },
  ent: { q: 'ENTRECAMPOS', re: /^ENTRECAMPOS/ },
  roa: { q: 'AREEIRO', re: /AREEIRO/ },
  ori: { id: 9431039 },
  mel: { id: 9462042 },
};

const WINDOW_BEFORE = 20;   // minutos para trás
const WINDOW_AFTER = 100;   // minutos para a frente
const TIMEOUT = 45000;      // a IP é lenta: até 45 s por pedido


// ---------- páginas por estação (para o Google) ----------
const ESTACOES = {"sin": {"n": "Sintra", "s": "sintra"}, "pos": {"n": "Portela de Sintra", "s": "portela-de-sintra"}, "alg": {"n": "Algueirão-Mem Martins", "s": "algueirao-mem-martins"}, "mer": {"n": "Mercês", "s": "merces"}, "rio": {"n": "Rio de Mouro", "s": "rio-de-mouro"}, "mel": {"n": "Mira Sintra-Meleças", "s": "mira-sintra-melecas"}, "cac": {"n": "Agualva-Cacém", "s": "agualva-cacem"}, "mas": {"n": "Massamá-Barcarena", "s": "massama-barcarena"}, "mab": {"n": "Monte Abraão", "s": "monte-abraao"}, "que": {"n": "Queluz-Belas", "s": "queluz-belas"}, "ama": {"n": "Amadora", "s": "amadora"}, "reb": {"n": "Reboleira", "s": "reboleira"}, "dam": {"n": "Santa Cruz-Damaia", "s": "santa-cruz-damaia"}, "ben": {"n": "Benfica", "s": "benfica"}, "cmp": {"n": "Campolide", "s": "campolide"}, "ros": {"n": "Rossio", "s": "rossio"}, "str": {"n": "Sete Rios", "s": "sete-rios"}, "ent": {"n": "Entrecampos", "s": "entrecampos"}, "roa": {"n": "Roma-Areeiro", "s": "roma-areeiro"}, "ori": {"n": "Oriente", "s": "oriente"}};
const GEO = {"sin": [38.79929, -9.38545], "pos": [38.80224, -9.37672], "alg": [38.79771, -9.34098], "mer": [38.79329, -9.33082], "rio": [38.78449, -9.32162], "mel": [38.78985, -9.31274], "cac": [38.76643, -9.29842], "mas": [38.75151, -9.28359], "mab": [38.75543, -9.26535], "que": [38.75881, -9.25703], "ama": [38.75983, -9.23603], "reb": [38.75085, -9.2226], "dam": [38.74693, -9.21317], "ben": [38.74431, -9.19997], "cmp": [38.73222, -9.16806], "ros": [38.71423, -9.14146], "str": [38.74005, -9.16695], "ent": [38.74468, -9.14857], "roa": [38.74572, -9.13483], "ori": [38.76776, -9.0991]};
function stationPage(request, env, key) {
  const name = ESTACOES[key].n, slug = ESTACOES[key].s, url = `https://linhadesintra.pt/estacao/${slug}`;
  const title = `Estação de ${name} · Próximos comboios e horários | Linha de Sintra`;
  const desc = `Próximos comboios na estação de ${name}, na Linha de Sintra. Horário oficial da CP, mapa da linha, metro e autocarros.`;
  const g = GEO[key];
  const ld = [{'@context':'https://schema.org','@type':'TrainStation','name':`Estação de ${name}`,'alternateName':name,'url':url,...(g?{'geo':{'@type':'GeoCoordinates','latitude':g[0],'longitude':g[1]}}:{}),'containedInPlace':{'@type':'Place','name':'Linha de Sintra'}},{'@context':'https://schema.org','@type':'BreadcrumbList','itemListElement':[{'@type':'ListItem','position':1,'name':'Linha de Sintra','item':'https://linhadesintra.pt/'},{'@type':'ListItem','position':2,'name':`Estação de ${name}`,'item':url}]}];
  const idx = new Request(new URL('/', request.url), request);
  return env.ASSETS.fetch(idx).then(res => new HTMLRewriter()
    .on('title', { element(e) { e.setInnerContent(title); } })
    .on('meta[name="description"]', { element(e) { e.setAttribute('content', desc); } })
    .on('link[rel="canonical"]', { element(e) { e.setAttribute('href', url); } })
    .on('meta[property="og:url"]', { element(e) { e.setAttribute('content', url); } })
    .on('meta[property="og:title"]', { element(e) { e.setAttribute('content', title); } })
    .on('meta[property="og:description"]', { element(e) { e.setAttribute('content', desc); } })
    .on('head', { element(e) { e.append(`<script>window.PRESEL=${JSON.stringify(key)}</script><script type="application/ld+json">${JSON.stringify(ld)}</script>`, { html: true }); } })
    .transform(res));
}

export default {
  async scheduled(event, env, ctx) {
    ctx.waitUntil(refresh(env));
  },

  async fetch(request, env, ctx) {
    return withSecurity(await route(request, env, ctx));
  },
};

// ---------- segurança ----------
const CSP = [
  "default-src 'self'",
  "script-src 'self' 'unsafe-inline' https://static.cloudflareinsights.com",
  "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com",
  "font-src 'self' https://fonts.gstatic.com",
  "img-src 'self' data: blob:",
  "connect-src 'self' https://api.carrismetropolitana.pt https://routing.openstreetmap.de https://cloudflareinsights.com",
  "frame-src https://ko-fi.com",
  "manifest-src 'self'",
  "worker-src 'self'",
  "object-src 'none'",
  "base-uri 'self'",
  "form-action 'self'",
  "frame-ancestors 'none'",
  "upgrade-insecure-requests",
].join('; ');
const SEC = {
  'content-security-policy': CSP,
  'strict-transport-security': 'max-age=31536000; includeSubDomains',
  'x-content-type-options': 'nosniff',
  'x-frame-options': 'DENY',
  'referrer-policy': 'strict-origin-when-cross-origin',
  'permissions-policy': 'geolocation=(self), camera=(), microphone=(), payment=(), usb=(), interest-cohort=()',
  'cross-origin-opener-policy': 'same-origin',
};
function withSecurity(res) {
  const r = new Response(res.body, res);
  for (const [k, v] of Object.entries(SEC)) r.headers.set(k, v);
  return r;
}
// Endpoints internos: só com a chave secreta REFRESH_KEY (Worker secret). Sem chave configurada, ficam fechados.
async function authorized(request, env) {
  const key = env.REFRESH_KEY;
  if (!key) return false;
  const got = (request.headers.get('authorization') || '').replace(/^Bearer\s+/i, '');
  const a = new TextEncoder().encode(got), b = new TextEncoder().encode(key);
  if (a.byteLength !== b.byteLength) return false;
  return crypto.subtle.timingSafeEqual(a, b);
}
const notFound = () => new Response('Not found', { status: 404, headers: { 'cache-control': 'no-store' } });


// ---------- Metro de Lisboa (API oficial EstadoServicoML, CC BY 4.0) ----------
const ML = 'https://api.metrolisboa.pt:8243';
async function mlToken(env) {
  const c = await env.KV.get('ml_token', 'json');
  if (c && c.exp > Date.now() + 60000) return c.t;
  const r = await fetch(ML + '/token', { method: 'POST', headers: { authorization: 'Basic ' + btoa(env.ML_KEY + ':' + env.ML_SECRET), 'content-type': 'application/x-www-form-urlencoded' }, body: 'grant_type=client_credentials' });
  if (!r.ok) throw new Error('token ' + r.status);
  const j = await r.json();
  await env.KV.put('ml_token', JSON.stringify({ t: j.access_token, exp: Date.now() + (j.expires_in || 3600) * 1000 }), { expirationTtl: Math.max(120, (j.expires_in || 3600)) });
  return j.access_token;
}
async function mlGet(env, path) {
  const tk = await mlToken(env);
  const r = await fetch(ML + '/estadoServicoML/1.0.1' + path, { headers: { authorization: 'Bearer ' + tk, accept: 'application/json' } });
  return { status: r.status, body: await r.text() };
}


// Estações do metro junto à Linha de Sintra (nome no Metro → é mostrado no site com o mesmo nome)
const ML_ST = ['Restauradores', 'Rossio', 'Jardim Zoológico', 'Entre Campos', 'Areeiro', 'Roma', 'Oriente', 'Reboleira'];
async function mlRef(env) { // nomes das estações e destinos, guardados 1 dia
  const c = await env.KV.get('ml_ref2', 'json');
  if (c && c.at > Date.now() - 86400000) return c;
  const st = JSON.parse((await mlGet(env, '/infoEstacao/todos')).body).resposta;
  const ds = JSON.parse((await mlGet(env, '/infoDestinos/todos')).body).resposta;
  const ref = { at: Date.now(), ids: {}, line: {}, dest: {}, iv: {} };
  for (const x of st) if (ML_ST.includes(x.stop_name)) { ref.ids[x.stop_id] = x.stop_name; ref.line[x.stop_id] = (x.linha || '').replace(/[\[\]\s]/g, '').split(',')[0]; }
  // intervalos previstos por linha (S = dias úteis, F = fins de semana e feriados), em segundos
  for (const ln of [...new Set(Object.values(ref.line))]) for (const d of ['S', 'F']) {
    try { const rs = JSON.parse((await mlGet(env, '/infoIntervalos/' + ln + '/' + d)).body).resposta;
      if (Array.isArray(rs)) ref.iv[ln + d] = rs.map(r => { const [m, s2] = r.Intervalo.split(':').map(Number); return [r.HoraInicio.slice(0, 5), r.HoraFim.slice(0, 5), m * 60 + s2]; });
    } catch (_) {}
  }
  for (const d of ds) ref.dest[d.id_destino] = d.nome_destino;
  await env.KV.put('ml_ref2', JSON.stringify(ref));
  return ref;
}
// Próximos metros nas estações de ligação, com cache de 30 s na edge
async function metroApi(env, ctx) {
  const cache = caches.default, ck = new Request('https://linhadesintra.pt/api/metro');
  // ao browser vai sempre "no-store" (senão a cache do browser/Cloudflare pode servir tempos antigos); a cache de 30 s fica só na edge
  const fresh = r => new Response(r.body, { status: r.status, headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
  const hit = await cache.match(ck);
  if (hit) return fresh(hit);
  let out;
  try {
    const ref = await mlRef(env);
    const [te, el] = await Promise.all([mlGet(env, '/tempoEspera/Estacao/todos'), mlGet(env, '/estadoLinha/todos')]);
    const rows = JSON.parse(te.body).resposta || [];
    const newest = rows.reduce((m, r) => (r.hora > m ? r.hora : m), '');
    const ts = h => Date.UTC(+h.slice(0, 4), +h.slice(4, 6) - 1, +h.slice(6, 8), +h.slice(8, 10), +h.slice(10, 12), +h.slice(12, 14));
    const st = {};
    // dia e hora em Lisboa, para saber o intervalo previsto
    const lx = new Date(new Date().toLocaleString('en-US', { timeZone: 'Europe/Lisbon' }));
    const md = String(lx.getMonth() + 1).padStart(2, '0') + '-' + String(lx.getDate()).padStart(2, '0');
    const FER = ['01-01', '04-25', '05-01', '06-10', '08-15', '10-05', '11-01', '12-01', '12-08', '12-25'];
    const dt = lx.getDay() === 0 || lx.getDay() === 6 || FER.includes(md) ? 'F' : 'S';
    const hhmm = String(lx.getHours()).padStart(2, '0') + ':' + String(lx.getMinutes()).padStart(2, '0');
    const ivNow = ln => { const t = ref.iv[ln + dt]; if (!t) return 0; const x = t.find(([a, b]) => hhmm >= a && hhmm <= b); return x ? x[2] : 0; };
    for (const r of rows) {
      const nm = ref.ids[r.stop_id];
      if (!nm || !newest || ts(newest) - ts(r.hora) > 300000) continue; // ignora cais sem dados recentes
      const s = [r.tempoChegada1, r.tempoChegada2, r.tempoChegada3].map(Number).filter(n => Number.isFinite(n) && n >= 0);
      if (!s.length || r.sairServico == 1) continue;
      const lag = Math.round((ts(newest) - ts(r.hora)) / 1000); // segundos que este cais está atrás do dado mais recente
      const ss = s.map(x => Math.max(0, x - lag)), iv = ivNow(ref.line[r.stop_id]);
      // "acima do normal": o próximo demora bastante mais do que o intervalo previsto para esta hora
      (st[nm] = st[nm] || []).push({ d: ref.dest[r.destino] || '', s: ss, iv, slow: iv > 0 && ss[0] > iv * 1.5 + 60 });
    }
    const e = JSON.parse(el.body).resposta || {};
    const linhas = {};
    for (const l of ['azul', 'amarela', 'verde', 'vermelha']) linhas[l] = { ok: (e[l + '_curta'] || '').trim() === 'normal', msg: (e[l] || '').trim() };
    out = { ok: true, at: Date.now(), st, linhas };
  } catch (err) { out = { ok: false }; }
  const body = JSON.stringify(out);
  if (out.ok) ctx.waitUntil(cache.put(ck, new Response(body, { headers: { 'content-type': 'application/json', 'cache-control': 'public, max-age=30' } })));
  return fresh(new Response(body));
}

async function route(request, env, ctx) {
  const url = new URL(request.url);
  // O endereço workers.dev não serve o site: vai sempre para o domínio principal
  if (url.hostname.endsWith('.workers.dev')) return Response.redirect('https://linhadesintra.pt' + url.pathname + url.search, 301);
  // www → domínio principal (um só endereço para o Google)
  if (url.hostname === 'www.linhadesintra.pt') return Response.redirect('https://linhadesintra.pt' + url.pathname + url.search, 301);
  if (url.hostname === 'imnotfrom.linhadesintra.pt') return Response.redirect('https://linhadesintra.pt/visit-sintra/', 301);
  // Loja: shop.linhadesintra.pt serve a pasta public/shop/; o caminho /shop/ no domínio principal vai para lá
  if (url.hostname === 'shop.linhadesintra.pt') {
    const u = new URL(request.url); u.hostname = 'linhadesintra.pt'; u.pathname = '/shop' + (url.pathname === '/' ? '/' : url.pathname);
    return env.ASSETS.fetch(new Request(u, request));
  }
  if (url.pathname === '/shop' || url.pathname.startsWith('/shop/')) return Response.redirect('https://shop.linhadesintra.pt' + url.pathname.replace(/^\/shop/, '') .replace(/^$/, '/') + url.search, 301);
  if (url.pathname === '/api/snapshot') {
    // cache na edge (30 s) para que pedidos repetidos não gastem leituras do KV
    const cache = caches.default, ck = new Request('https://linhadesintra.pt/api/snapshot');
    const hit = await cache.match(ck);
    if (hit) return hit;
    const snap = await env.KV.get('snapshot');
    const res = new Response(snap || '{"stations":{},"updated":0}', {
      headers: {
        'content-type': 'application/json; charset=utf-8',
        'cache-control': 'public, max-age=30',
        'access-control-allow-origin': '*',
      },
    });
    ctx.waitUntil(cache.put(ck, res.clone()));
    return res;
  }
  if (url.pathname === '/api/metro') return metroApi(env, ctx);
  if (url.pathname === '/api/status') {
    if (!(await authorized(request, env))) return notFound();
    return new Response((await env.KV.get('status')) || '{}', { headers: { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store' } });
  }
  // Atualizar à mão: só com chave, e no máximo uma vez por minuto (para não sobrecarregar a IP)
  if (url.pathname === '/api/refresh') {
    if (request.method !== 'POST' || !(await authorized(request, env))) return notFound();
    const st = (await env.KV.get('status', 'json')) || {};
    if (st.startedAt && Date.now() - st.startedAt < 60000) return new Response('já está a atualizar, tenta daqui a um minuto', { status: 429 });
    ctx.waitUntil(refresh(env));
    return new Response('ok, a atualizar');
  }
  const m = url.pathname.match(/^\/estacao\/([a-z0-9-]+)\/?$/);
  if (m) {
    const key = Object.keys(ESTACOES).find(k => ESTACOES[k].s === m[1]);
    if (key) return stationPage(request, env, key);
    return Response.redirect(new URL('/', request.url), 302);
  }
  return env.ASSETS.fetch(request);
}

async function refresh(env) {
  const status = { startedAt: Date.now(), errors: {} };
  await env.KV.put('status', JSON.stringify(status));
  let ids = {};
  try { ids = await getIds(env, status); } catch (e) { status.errors.ids = String(e); }
  const prev = (await env.KV.get('snapshot', 'json')) || { stations: {} };
  const now = new Date();
  const from = lisbon(new Date(now.getTime() - WINDOW_BEFORE * 60000));
  const to = lisbon(new Date(now.getTime() + WINDOW_AFTER * 60000));

  const keys = Object.keys(STATIONS).filter(k => ids[k]);
  const results = await Promise.allSettled(keys.map(k => fetchStation(ids[k], from, to)));

  const stations = {};
  results.forEach((r, i) => {
    const k = keys[i];
    if (r.status === 'fulfilled') stations[k] = { id: ids[k], ...r.value, at: now.getTime() };
    else {
      status.errors[k] = String(r.reason);
      if (prev.stations && prev.stations[k]) stations[k] = { ...prev.stations[k], stale: true };
    }
  });

  if (Object.keys(stations).length) await env.KV.put('snapshot', JSON.stringify({ updated: now.getTime(), stations }));
  status.finishedAt = Date.now(); status.ok = Object.keys(stations).length; status.ids = ids;
  await env.KV.put('status', JSON.stringify(status));
}

async function fetchStation(id, from, to) {
  const types = encodeURIComponent('URB|SUBUR');
  const url = `${BASE}/partidas-chegadas/${id}/${encodeURIComponent(from)}/${encodeURIComponent(to)}/${types}`;
  const json = await getJson(url);
  const out = { dep: [], arr: [] };
  for (const block of json.response || []) {
    const list = parse(block.NodesComboioTabelsPartidasChegadas || []);
    if (block.TipoPedido === 1) out.dep = list;
    else if (block.TipoPedido === 2) out.arr = list;
  }
  return out;
}

// Converte uma entrada da IP no formato compacto do site
export function parse(list) {
  return list.map(x => {
    const [date, time] = String(x.DataHoraPartidaChegada_ToOrderBy || '').split(' ');
    const [h, m, s] = (time || '0:0:0').split(':').map(Number);
    const obs = x.Observacoes || '';
    const md = obs.match(/atraso de (\d+)\s*min/i);
    return {
      n: x.NComboio1,
      date,                       // dd-mm-aaaa (hora de Lisboa)
      t: h * 60 + m + (s || 0) / 60, // minutos desde a meia-noite
      o: x.NomeEstacaoOrigem,
      d: x.NomeEstacaoDestino,
      delay: md ? Number(md[1]) : 0,
      sup: /suprimid/i.test(obs),
      passed: !!x.ComboioPassou,
      obs,
    };
  });
}

async function getIds(env, status) {
  const ids = (await env.KV.get('ids', 'json')) || {};
  let changed = false;
  const todo = [];
  for (const [k, s] of Object.entries(STATIONS)) {
    if (s.id) { if (ids[k] !== s.id) { ids[k] = s.id; changed = true; } continue; }
    if (ids[k]) continue;
    todo.push((async () => {
      for (const q of [].concat(s.q)) {   // pode haver várias formas de escrever o nome
        try {
          const json = await getJson(`${BASE}/estacao-nome/${encodeURIComponent(q)}`);
          const hit = (json.response || []).find(r => s.re.test(r.Nome || ''));
          if (hit) { ids[k] = hit.NodeID; changed = true; return; }
        } catch (e) { if (status) status.errors['id_' + k] = String(e); }
      }
    })());
  }
  await Promise.all(todo);
  if (changed) await env.KV.put('ids', JSON.stringify(ids));
  return ids;
}

async function getJson(url) {
  const ctrl = new AbortController();
  const t = setTimeout(() => ctrl.abort(), TIMEOUT);
  try {
    const r = await fetch(url, { signal: ctrl.signal, headers: { accept: 'application/json', 'user-agent': 'linhadesintra.pt' } });
    if (!r.ok) throw new Error('HTTP ' + r.status);
    return await r.json();
  } finally { clearTimeout(t); }
}

// "aaaa-mm-dd HH:MM" na hora de Lisboa, que é o formato que a IP aceita
export function lisbon(d) {
  const p = Object.fromEntries(new Intl.DateTimeFormat('en-GB', {
    timeZone: 'Europe/Lisbon', year: 'numeric', month: '2-digit', day: '2-digit',
    hour: '2-digit', minute: '2-digit', hourCycle: 'h23',
  }).formatToParts(d).map(x => [x.type, x.value]));
  return `${p.year}-${p.month}-${p.day} ${p.hour}:${p.minute}`;
}
