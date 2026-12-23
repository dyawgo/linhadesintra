#!/usr/bin/env python3
"""Gera public/carris.json: partidas planeadas da Carris (Lisboa) nas paragens junto às estações.

Uso: build_carris.py carris.zip public/estacoes.json public/carris.json
Fonte: GTFS público da Carris (gateway.carris.pt). Só horário planeado, não é tempo real.
"""
import csv, io, json, math, sys, zipfile
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

RAIO = 300      # metros entre a estação e a paragem
MAX_PARAGENS = 4
DIAS = 3        # hoje e os dois dias seguintes

def dist(a, b):
    R = 6371000
    la1, lo1, la2, lo2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    x = (lo2 - lo1) * math.cos((la1 + la2) / 2)
    return math.hypot(x, la2 - la1) * R

def rows(z, name):
    with z.open(name) as f:
        yield from csv.DictReader(io.TextIOWrapper(f, encoding='utf-8-sig'))

def main(zpath, est_path, out_path):
    z = zipfile.ZipFile(zpath)
    names = set(z.namelist())
    est = json.load(open(est_path))['st']

    stops = {s['stop_id']: s for s in rows(z, 'stops.txt') if s.get('stop_lat')}
    near = {}  # estação -> [(dist, stop_id)]
    for k, p in est.items():
        if p.get('lat') is None:
            continue
        c = sorted((round(dist((p['lat'], p['lon']), (float(s['stop_lat']), float(s['stop_lon'])))), sid)
                   for sid, s in stops.items() if s.get('location_type', '0') in ('', '0'))
        c = [x for x in c if x[0] <= RAIO][:MAX_PARAGENS]
        if c:
            near[k] = c
    want = {sid for c in near.values() for _, sid in c}
    print('estações com paragens Carris:', {k: len(v) for k, v in near.items()})

    routes = {r['route_id']: r for r in rows(z, 'routes.txt')}
    trips = {t['trip_id']: t for t in rows(z, 'trips.txt')}

    # serviços ativos por dia
    tz = ZoneInfo('Europe/Lisbon')
    today = datetime.now(tz).date()
    days = [today + timedelta(d) for d in range(DIAS)]
    active = {d: set() for d in days}
    if 'calendar.txt' in names:
        wd = ['monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday']
        for c in rows(z, 'calendar.txt'):
            a, b = c['start_date'], c['end_date']
            for d in days:
                ds = d.strftime('%Y%m%d')
                if a <= ds <= b and c[wd[d.weekday()]] == '1':
                    active[d].add(c['service_id'])
    if 'calendar_dates.txt' in names:
        for c in rows(z, 'calendar_dates.txt'):
            for d in days:
                if c['date'] == d.strftime('%Y%m%d'):
                    (active[d].add if c['exception_type'] == '1' else active[d].discard)(c['service_id'])

    # paragens de cada viagem que nos interessam + última paragem de cada viagem
    last = {}
    hits = []
    for st in rows(z, 'stop_times.txt'):
        tid, seq = st['trip_id'], int(st['stop_sequence'])
        if seq > last.get(tid, (-1,))[0]:
            last[tid] = (seq, st['stop_id'])
        if st['stop_id'] in want:
            hits.append((tid, seq, st['stop_id'], st['departure_time'] or st['arrival_time']))

    def mins(t):
        h, m, *_ = t.split(':')
        return int(h) * 60 + int(m)

    out = {'gen': datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), 'fonte': 'Carris (horário planeado)', 'st': {}}
    for k, c in near.items():
        sids = [sid for _, sid in c]
        idx = {sid: i for i, sid in enumerate(sids)}
        lines = {}
        per_day = {d.isoformat(): [] for d in days}
        seen = {d.isoformat(): set() for d in days}
        for tid, seq, sid, t in hits:
            if sid not in idx or tid not in trips or last.get(tid, (0,))[0] == seq:
                continue  # a viagem acaba aqui: não é uma partida
            tr = trips[tid]
            r = routes.get(tr['route_id'], {})
            ln = r.get('route_short_name') or r.get('route_id') or '?'
            hs = tr.get('trip_headsign') or stops.get(last[tid][1], {}).get('stop_name', '')
            for d in days:
                if tr['service_id'] not in active[d]:
                    continue
                key = (tid, d)
                if key in seen[d.isoformat()]:
                    continue  # a mesma viagem passa em duas paragens próximas: conta uma vez
                seen[d.isoformat()].add(key)
                per_day[d.isoformat()].append([mins(t), ln, hs, idx[sid]])
                lines[ln] = ['#' + (r.get('route_color') or 'ffd400'), '#' + (r.get('route_text_color') or '000000')]
        for v in per_day.values():
            v.sort()
        out['st'][k] = {'stops': [[sid, stops[sid]['stop_name'], d] for d, sid in c], 'lines': lines, 'days': per_day}
    json.dump(out, open(out_path, 'w'), ensure_ascii=False, separators=(',', ':'))
    print('carris.json:', {k: sum(len(v) for v in s['days'].values()) for k, s in out['st'].items()})

if __name__ == '__main__':
    main(*sys.argv[1:4])
