#!/usr/bin/env python3
"""Write the air reading into the city file from a Mugilu feed.

The routine refresh needs no judgement: fetch one feed, keep the stations inside
the corporation boundary, write their readings. That is what this does, so it can
run on a plain scheduler instead of through a model, which took forty minutes for
four seconds of work.

    python tools/air_update.py feed.json [--city bengaluru-south] [--dry-run]

feed.json is the body of
    https://mugilu.live/near?lat=12.8889&lon=77.5949&n=12
Twelve is enough: all seven stations inside the boundary are among the nearest
twelve from the centroid, the furthest being Kaikondrahalli at 9.9 km. Ask for
forty and twenty-eight stations from the north and west come with them.

The script does not fetch. mugilu.live is not reachable from every environment
this runs in, so the caller fetches and hands over the body. It writes the file,
rebuilds, and leaves committing to the caller.
"""
import argparse
import datetime as dt
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from inside_boundary import inside  # noqa: E402

IST = dt.timezone(dt.timedelta(hours=5, minutes=30))


def normalise(name):
    """Match feed names to file names: case, spacing and commas vary."""
    return ' '.join(name.lower().replace(',', ' ').split())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('feed')
    ap.add_argument('--city', default='bengaluru-south')
    ap.add_argument('--dry-run', action='store_true')
    args = ap.parse_args()

    with open(args.feed, encoding='utf-8') as fh:
        feed = json.load(fh)
    stations = feed.get('stations') or []
    if not stations:
        sys.exit('feed has no stations')

    path = os.path.join(ROOT, 'data', 'city', '%s.json' % args.city)
    with open(path, encoding='utf-8') as fh:
        city = json.load(fh)

    known = {normalise(s['name']): dict(s) for s in city['air']['stations']}
    seen, stamps = set(), []

    def blank(row):
        # a station that is in the roster but not in this feed has not been
        # measured, so it carries no figure. It is not dropped: a sensor that
        # disappears from the list looks like it never existed.
        row['aqi'] = None
        row['band'] = 'not reporting'
        row['pm25'] = None
        row['pm10'] = None
        return row

    for st in stations:
        lat, lon = st.get('lat'), st.get('lon')
        if lat is None or lon is None or not inside(lat, lon):
            continue
        key = normalise(st.get('name', ''))
        row = known.get(key) or {'name': st.get('name'), 'net': (st.get('provider') or '').upper()}
        row['name'] = row.get('name') or st.get('name')
        row['net'] = row.get('net') or (st.get('provider') or '').upper()
        row['lat'], row['lon'] = lat, lon
        row['aqi'] = st.get('aqi')
        row['band'] = st.get('band') or ('not reporting' if st.get('aqi') is None else '')
        pol = st.get('pollutants') or {}
        row['pm25'] = pol.get('pm25')
        row['pm10'] = pol.get('pm10')
        known[key] = row
        seen.add(key)
        if st.get('ts'):
            stamps.append(st['ts'])

    # everything in the roster that this feed did not mention
    for key, row in known.items():
        if key not in seen:
            blank(row)

    rows = list(known.values())

    if not rows:
        sys.exit('no station in the feed is inside the boundary')

    rows.sort(key=lambda r: (-1 if r['aqi'] is None else -r['aqi']))
    readings = [r['aqi'] for r in rows if r['aqi'] is not None]
    if not readings:
        sys.exit('no station inside the boundary is reporting')

    worst = max((r for r in rows if r['aqi'] is not None), key=lambda r: r['aqi'])
    latest = max(stamps) if stamps else None
    if latest:
        t = dt.datetime.fromisoformat(latest).astimezone(IST)
        as_of = t.strftime('%d %b %Y, %H:%M IST').lstrip('0')
    else:
        as_of = dt.datetime.now(IST).strftime('%d %b %Y, %H:%M IST').lstrip('0')

    city['air']['stations'] = rows
    city['air']['range'] = [min(readings), max(readings)]
    city['air']['worst'] = {'name': worst['name'], 'aqi': worst['aqi'], 'band': worst['band']}
    city['air']['as_of'] = as_of
    city['status']['as_of'] = dt.datetime.now(IST).strftime('%d %b %Y, %H:%M IST').lstrip('0')

    # keep the provenance line honest: it names the air reading's own time
    src = city['status'].get('source') or ''
    src = re.sub(r'air quality from Mugilu[^;]*', 'air quality from Mugilu, read %s' % as_of, src)
    if 'air quality from Mugilu' not in src:
        src = (src.rstrip('. ') + '; ' if src else '') + 'air quality from Mugilu, read %s' % as_of
    city['status']['source'] = src

    # the note has to describe this read, not the one before it
    silent = [r['name'] for r in rows if r['aqi'] is None]
    note = ('The %d stations whose coordinates fall inside the corporation boundary, '
            'kept by tools/inside_boundary.py. %d reported at this read.' % (len(rows), len(readings)))
    if silent:
        note += ' Silent and given no figure: %s.' % ', '.join(silent)
    city['air']['note'] = note

    # the air card prints this line next to as_of, so its reading time has to
    # be this read's time and not the time of the read before it
    if latest:
        frag = 'station readings of %s on %s' % (t.strftime('%H:%M IST'),
                                                 t.strftime('%d %b %Y').lstrip('0'))
        asrc = city['air'].get('source') or ''
        if re.search(r'station readings of \d{2}:\d{2} IST on \d{1,2} \w{3} \d{4}', asrc):
            asrc = re.sub(r'station readings of \d{2}:\d{2} IST on \d{1,2} \w{3} \d{4}', frag, asrc)
        else:
            asrc = (asrc.rstrip('. ') + '; ' if asrc else '') + frag
        city['air']['source'] = asrc

    on = worst['aqi'] > 100
    for trig in city['status']['triggers']:
        if trig['id'] == 'air-quality':
            trig['state'] = 'on' if on else 'off'
            trig['evidence'] = ('Worst of the %d stations reporting inside the corporation: %s, AQI %d, %s, at %s.'
                                % (len(readings), worst['name'], worst['aqi'], worst['band'],
                                   as_of.split(', ')[-1].replace(' IST', '')))

    print('%d stations inside, %d reporting, range %d to %d, worst %s %d, air quality %s, as of %s'
          % (len(rows), len(readings), min(readings), max(readings),
             worst['name'], worst['aqi'], 'on' if on else 'off', as_of))

    if args.dry_run:
        print('dry run: nothing written')
        return

    with open(path, 'w', encoding='utf-8') as fh:
        json.dump(city, fh, indent=2, ensure_ascii=False)
        fh.write('\n')
    subprocess.run([sys.executable, os.path.join(HERE, 'build_city.py')], cwd=ROOT, check=True)
    # the public payload is built from the same data, in the same breath, so the
    # API cannot lag the page it describes
    subprocess.run([sys.executable, os.path.join(HERE, 'build_api.py')], cwd=ROOT, check=True)
    print('written and rebuilt')


if __name__ == '__main__':
    main()
