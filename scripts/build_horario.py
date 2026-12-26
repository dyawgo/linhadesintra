"""Gera public/horario.json a partir do GTFS oficial da CP (só Linha de Sintra).
Uso: python scripts/build_horario.py cp.zip public/horario.json"""
import csv, io, json, math, sys, unicodedata, urllib.request, zipfile, datetime as dt

KEYS = {  # chave -> nome normalizado exato (preferido) e alternativas "contém"
 'sin':(['sintra'],[]),'pos':(['portela de sintra','portela sintra'],['portela']),
 'alg':([],['algueirao']),'mer':(['merces'],[]),'rio':(['rio de mouro'],['rio de mouro']),
 'mel':([],['melecas']),'cac':([],['cacem']),'mas':([],['massama']),'mab':([],['monte abraao']),
 'que':([],['queluz']),'ama':(['amadora'],[]),'reb':(['reboleira'],[]),'dam':([],['damaia']),
 'ben':(['benfica'],[]),'cmp':(['campolide'],[]),'ros':([],['rossio']),'str':(['sete rios'],['sete rios']),
 'ent':(['entrecampos'],[]),'roa':([],['areeiro']),'ori':([],['oriente'])}
TRUNK = {'sin','pos','alg','mer','rio','mel','cac','mas','mab','que','ama','reb','dam','ben'}

def norm(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii','ignore').decode().lower()
    return ' '.join(''.join(c if c.isalnum() else ' ' for c in s).split())

def rows(z, name):
    with z.open(name) as f:
        yield from csv.DictReader(io.TextIOWrapper(f, encoding='utf-8-sig'))

def mins(t):
    h,m,*_ = t.split(':'); return int(h)*60+int(m)

def main(src, out):
    z = zipfile.ZipFile(src); names = set(z.namelist())
    stops = list(rows(z,'stops.txt'))
    sid = {}; found = {}
    for k,(exact,contains) in KEYS.items():
        ids = [s['stop_id'] for s in stops if norm(s['stop_name']) in exact]
        if not ids: ids = [s['stop_id'] for s in stops if any(c in norm(s['stop_name']) for c in contains)]
        found[k] = sorted({s['stop_name'] for s in stops if s['stop_id'] in ids})
        for i in ids: sid[i] = k
    stopname = {s['stop_id']: s['stop_name'] for s in stops}
    trips = {t['trip_id']: t for t in rows(z,'trips.txt')}
    st = {}; last = {}
    for r in rows(z,'stop_times.txt'):
        tid = r['trip_id']; seq = int(r['stop_sequence'])
        if tid not in last or seq > last[tid][0]: last[tid] = (seq, r['stop_id'])
        k = sid.get(r['stop_id'])
        if k and (r.get('departure_time') or r.get('arrival_time')):
            st.setdefault(tid, []).append((seq, k, mins(r.get('departure_time') or r['arrival_time'])))
    # calendário
    today = dt.datetime.now(dt.timezone.utc).date()
    dates = [today + dt.timedelta(days=d) for d in range(-1, 22)]
    active = {d: set() for d in dates}
    if 'calendar.txt' in names:
        wd = ['monday','tuesday','wednesday','thursday','friday','saturday','sunday']
        for c in rows(z,'calendar.txt'):
            a = dt.datetime.strptime(c['start_date'],'%Y%m%d').date(); b = dt.datetime.strptime(c['end_date'],'%Y%m%d').date()
            for d in dates:
                if a <= d <= b and c[wd[d.weekday()]] == '1': active[d].add(c['service_id'])
    if 'calendar_dates.txt' in names:
        for c in rows(z,'calendar_dates.txt'):
            d = dt.datetime.strptime(c['date'],'%Y%m%d').date()
            if d in active:
                (active[d].add if c['exception_type']=='1' else active[d].discard)(c['service_id'])
    out_trips = []; idx = {}
    for tid, lst in st.items():
        lst.sort(); keys = [k for _,k,_ in lst]
        if len(set(keys)) < 2 or not (set(keys) & TRUNK): continue
        t = trips.get(tid)
        if not t: continue
        ks = set(keys)
        num = t.get('trip_short_name') or ''
        urb = num.isdigit() and 16000 <= int(num) < 20000
        code = 'RG' if not urb else 'LO' if ks & {'str','ent','roa','ori'} else 'LM' if 'mel' in ks else 'LS'
        lastk = sid.get(last[tid][1])
        dest = lastk or (t.get('trip_headsign') or stopname.get(last[tid][1], ''))
        seen = []; so = []
        for _,k,m in lst:
            if k in seen: continue
            seen.append(k); so.append([k, m])
        idx[tid] = len(out_trips)
        out_trips.append([t.get("trip_short_name") or tid, code, dest, so, t["service_id"]])
    days = {d.isoformat(): [i for tid,i in idx.items() if out_trips[i][4] in active[d]] for d in dates}
    for tr in out_trips: tr.pop()
    # outras linhas/serviços que param em cada estação (comboios que não são da Linha de Sintra)
    routes = {r['route_id']: r for r in rows(z, 'routes.txt')} if 'routes.txt' in names else {}
    outras = {}
    for tid, lst in st.items():
        ks = {k for _, k, _ in lst}; t = trips.get(tid)
        if not t: continue
        num = t.get('trip_short_name') or ''
        if (ks & TRUNK) and num.isdigit() and 16000 <= int(num) < 20000: continue
        r = routes.get(t.get('route_id'), {})
        label = (r.get('route_long_name') or r.get('route_short_name') or '').strip()
        for k in ks: outras.setdefault(k, {}).setdefault(label, 0); outras[k][label] += 1
    print('outras linhas:', json.dumps({k: v for k, v in outras.items()}, ensure_ascii=False))
    # partidas planeadas dos Urbanos da Azambuja (comboios urbanos que não passam no tronco da Linha de Sintra), hoje e nos 2 dias seguintes
    udep = {}
    for d in dates[1:4]:
        iso = d.isoformat()
        for tid, lst in st.items():
            t = trips.get(tid)
            if not t or t['service_id'] not in active[d]: continue
            ks = {k for _, k, _ in lst}; num = t.get('trip_short_name') or ''
            if (ks & TRUNK) or not (num.isdigit() and 16000 <= int(num) < 20000): continue
            lst2 = sorted(lst); lastk = sid.get(last[tid][1])
            dest = stopname.get(last[tid][1], '') or t.get('trip_headsign') or ''
            for seq, k, m in lst2:
                if seq == last[tid][0]: continue  # termina aqui: não é partida
                udep.setdefault(k, {}).setdefault(iso, []).append([m, dest])
    for k in udep:
        for iso in udep[k]: udep[k][iso].sort()
    print('urbanos azambuja:', {k: sum(len(v) for v in d.values()) for k, d in udep.items()})
    print('routes exemplo:', list(routes.values())[:5])
    data = {'gen': dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), 'source': 'CP – Comboios de Portugal (GTFS público)',
            'stations': found, 'trips': out_trips, 'days': days, 'outras': {k: sorted(v, key=lambda x: -v[x]) for k, v in outras.items()}, 'udep': udep}
    with open(out, 'w') as f: json.dump(data, f, ensure_ascii=False, separators=(',',':'))
    print('estações:', json.dumps(found, ensure_ascii=False))
    print('comboios:', len(out_trips), {d: len(v) for d,v in list(days.items())[:3]})

def get_json(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'linhadesintra.pt (horario e estacoes)'})
    with urllib.request.urlopen(req, timeout=60) as r: return json.load(r)

def dist(a, b):
    R = 6371000; la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    h = math.sin((la2-la1)/2)**2 + math.cos(la1)*math.cos(la2)*math.sin((lo2-lo1)/2)**2
    return 2*R*math.asin(math.sqrt(h))

def overpass(q):
    import time, urllib.parse
    for url in ('https://overpass-api.de/api/interpreter', 'https://overpass.private.coffee/api/interpreter', 'https://overpass.kumi.systems/api/interpreter'):
        try:
            req = urllib.request.Request(url, data=urllib.parse.urlencode({'data': q}).encode(), headers={'User-Agent': 'linhadesintra.pt (estacoes; github.com/dyawgo/linhadesintra)'})
            with urllib.request.urlopen(req, timeout=180) as r: return json.load(r).get('elements', [])
        except Exception as e:
            print('overpass falhou em', url, e); time.sleep(5)
    return None

def osm(pos):
    parts = []
    for k, p in pos.items():
        la, lo = p['lat'], p['lon']
        parts.append(f'nwr["amenity"="parking"](around:450,{la},{lo});nwr["railway"="station"](around:250,{la},{lo});nwr["highway"="elevator"](around:200,{la},{lo});nwr["railway"="platform"](around:250,{la},{lo});')
    el = overpass('[out:json][timeout:120];(' + ''.join(parts) + ');out center tags;')
    if el is None: print('OpenStreetMap indisponível'); return False
    for p in pos.values(): p['park'], p['acc'] = [], {'wc': [], 'lifts': 0}
    for e in el:
        t = e.get('tags', {}); c = e.get('center') or {'lat': e.get('lat'), 'lon': e.get('lon')}
        if c.get('lat') is None: continue
        k, d = min(((k, dist((p['lat'], p['lon']), (c['lat'], c['lon']))) for k, p in pos.items()), key=lambda x: x[1])
        d = round(d); p = pos[k]
        if t.get('amenity') == 'parking':
            if d > 450 or t.get('access') in ('private', 'customers', 'no', 'permit') or t.get('parking') in ('street_side', 'lane', 'on_street'): continue
            p['park'].append({'n': t.get('name', ''), 'cap': t.get('capacity', ''), 'fee': t.get('fee', ''), 'pr': t.get('park_ride', ''), 'd': d})
        elif d > 250: continue
        elif t.get('highway') == 'elevator': p['acc']['lifts'] += 1
        elif t.get('wheelchair') and t['wheelchair'] not in p['acc']['wc']: p['acc']['wc'].append(t['wheelchair'])
    for p in pos.values():
        p['park'] = sorted(p['park'], key=lambda x: (x['pr'] in ('', 'no'), x['d']))[:3]
    print('parques:', {k: len(p['park']) for k, p in pos.items()})
    print('acessibilidade:', {k: p['acc'] for k, p in pos.items()})
    return True

PRAIAS = {'sju':'sao juliao','mag':'magoito','aze':'azenhas do mar','mac':'praia das macas','peq':'praia pequena','gra':'praia grande','adr':'adraga','urs':'ursa'}
def praias(cms, cml):
    """Praias de Sintra: coordenadas (OpenStreetMap) e linhas da Carris Metropolitana a menos de 900 m."""
    import time
    el = None
    for i in range(3):
        el = overpass('[out:json][timeout:90];(nwr["natural"="beach"]["name"](38.76,-9.52,38.96,-9.38);nwr["place"]["name"="Azenhas do Mar"](38.76,-9.52,38.96,-9.38););out center tags;')
        if el: break
        time.sleep(40)
    if not el: print('praias: OpenStreetMap indisponível'); return None
    out = {}
    for k, key in PRAIAS.items():
        m = [e for e in el if key in norm(e['tags'].get('name', ''))]
        if k == 'gra': m = [e for e in m if 'pequena' not in norm(e['tags'].get('name', ''))]
        if not m: print('praia não encontrada:', key); continue
        e = m[0]; c = e.get('center') or {'lat': e.get('lat'), 'lon': e.get('lon')}
        la, lo = round(c['lat'], 6), round(c['lon'], 6)
        near = sorted(((round(dist((la, lo), (s['lat'], s['lon']))), s) for s in cms if s.get('lat')), key=lambda x: x[0])
        near = [(d, s) for d, s in near if d <= 900][:6]
        lines = {}
        for d, s in near:
            for lid in s.get('line_ids', []):
                l = cml.get(lid)
                if l and lid not in lines: lines[lid] = [l.get('short_name') or lid, l.get('long_name', ''), d]
        out[k] = {'name': e['tags'].get('name'), 'lat': la, 'lon': lo, 'lines': sorted(lines.values(), key=lambda x: x[2])}
    print('praias:', {k: (v['name'], [l[0] for l in v['lines']]) for k, v in out.items()})
    return out

def estacoes(src, out):
    z = zipfile.ZipFile(src); stops = list(rows(z, 'stops.txt'))
    print('colunas stops.txt:', list(stops[0].keys()))
    pos = {}
    for k,(exact,contains) in KEYS.items():
        m = [s for s in stops if norm(s['stop_name']) in exact] or [s for s in stops if any(c in norm(s['stop_name']) for c in contains)]
        m = [s for s in m if s.get('stop_lat')]
        if m: pos[k] = {'lat': round(sum(float(s['stop_lat']) for s in m)/len(m), 6), 'lon': round(sum(float(s['stop_lon']) for s in m)/len(m), 6),
                        'wc': sorted({s.get('wheelchair_boarding','') for s in m})}
    try:
        cms = get_json('https://api.carrismetropolitana.pt/v2/stops'); cml = {l['id']: l for l in get_json('https://api.carrismetropolitana.pt/v2/lines')}
    except Exception as e:
        print('Carris Metropolitana indisponível:', e); cms, cml = [], {}
    for k, p in pos.items():
        near = sorted(((round(dist((p['lat'], p['lon']), (s['lat'], s['lon']))), s) for s in cms if s.get('lat')), key=lambda x: x[0])
        near = [(d, s) for d, s in near if d <= 350][:8]
        lines = {}
        for d, s in near:
            for lid in s.get('line_ids', []):
                l = cml.get(lid)
                if l and lid not in lines: lines[lid] = [l.get('short_name') or lid, l.get('long_name', ''), l.get('color', '#666'), l.get('text_color', '#fff')]
        p['bus'] = {'stops': [[s['id'], s.get('long_name', ''), d] for d, s in near], 'lines': sorted(lines.values(), key=lambda x: x[0])}
    if not osm(pos):
        try:
            old = json.load(open(out)).get('st', {})
            for k, p in pos.items():
                for f in ('park', 'acc'):
                    if f in old.get(k, {}): p[f] = old[k][f]
            print('mantidos os dados anteriores do OpenStreetMap')
        except Exception as e: print('sem dados anteriores:', e)
    pr = praias(cms, cml) if cms else None
    if pr is None:
        try: pr = json.load(open(out)).get('praias')
        except Exception: pr = None
    data = {'gen': dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), 'st': pos}
    if pr: data['praias'] = pr
    with open(out, 'w') as f: json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
    print('estações com autocarros:', {k: len(p['bus']['lines']) for k, p in pos.items()})

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
    if len(sys.argv) > 3: estacoes(sys.argv[1], sys.argv[3])
