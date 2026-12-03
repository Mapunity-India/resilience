"""Filter air stations to those inside the corporation boundary.

The boundary is data/bscc-boundary.geojson, the GBA 2025 outline. A radius
around a point was used once and gave the wrong answer: it dropped
Kaikondrahalli and Jayanagar, both inside the city, and kept stations from
the north. Use this, not a distance.

    python tools/inside_boundary.py stations.json
"""
import json, sys, os

HERE = os.path.dirname(os.path.abspath(__file__))
BOUNDARY = os.path.join(HERE, '..', 'data', 'bscc-boundary.geojson')


def rings():
    d = json.load(open(BOUNDARY))
    return d['features'][0]['geometry']['coordinates']


def inside(lat, lon, rs=None):
    rs = rs or rings()
    def ray(ring):
        c = False
        n = len(ring)
        for i in range(n):
            x0, y0 = ring[i]
            x1, y1 = ring[(i + 1) % n]
            if (y0 > lat) != (y1 > lat):
                xi = x0 + (lat - y0) * (x1 - x0) / (y1 - y0)
                if lon < xi:
                    c = not c
        return c
    if not ray(rs[0]):
        return False
    return not any(ray(h) for h in rs[1:])


def centroid():
    ring = rings()[0]
    a = cx = cy = 0.0
    for i in range(len(ring) - 1):
        x0, y0 = ring[i]
        x1, y1 = ring[i + 1]
        cr = x0 * y1 - x1 * y0
        a += cr
        cx += (x0 + x1) * cr
        cy += (y0 + y1) * cr
    a *= 0.5
    return cy / (6 * a), cx / (6 * a)


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '--centroid':
        lat, lon = centroid()
        print('%.4f, %.4f' % (lat, lon))
    else:
        feed = json.load(open(sys.argv[1]))
        rs = rings()
        keep = [s for s in feed['stations'] if inside(s['lat'], s['lon'], rs)]
        print(json.dumps(keep, indent=1))
