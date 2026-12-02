"""Formen für die kleine Karte (Umriss der Schweiz und der fünf Gletscher, stark vereinfacht).

Quellen:
- Gletscher: GLAMOS, Swiss Glacier Inventory 2016 (SGI2016), release 2020,
  doi:10.18750/inventory.sgi2016.r2020, Datei inventory_sgi2016_r2020.zip
- Landesgrenze: swisstopo swissBOUNDARIES3D (GeoJSON von api3.geo.admin.ch, LV95)

Die Linien der Schweiz heben sich dort, wo viel Gletscherfläche liegt (keine Höhendaten).
Die Schichten in den Gletschern sind Abstände zum Rand (keine Höhenlinien, keine Eisdicke).

Starten:  python3 -I daten/karte.py ORDNER_MIT_SGI LANDESGRENZE.json > karte.json
"""
import json, math, struct, sys

IDS = {"aletsch": "B36-26", "corbassiere": "B83-03", "rhone": "B43-03", "findel": "B56-03", "otemma": "B82-27"}
sgi, grenze = sys.argv[1], sys.argv[2]

def dbf(p):
    b = open(p, "rb").read(); n, h, r = struct.unpack("<IHH", b[4:12]); f = []; i = 32; o = 1
    while b[i] != 13:
        f.append((b[i:i+11].split(b"\0")[0].decode(), o, b[i+16])); o += b[i+16]; i += 32
    return [{k: b[h+j*r+a:h+j*r+a+l].decode("utf8", "replace").strip() for k, a, l in f} for j in range(n)]

def shp(p):
    b = open(p, "rb").read(); i = 100; out = []
    while i < len(b):
        n = struct.unpack(">i", b[i+4:i+8])[0]*2; c = b[i+8:i+8+n]; i += 8+n
        if struct.unpack("<i", c[:4])[0] == 0: out.append([]); continue
        np_, nv = struct.unpack("<2i", c[36:44]); st = list(struct.unpack("<%di" % np_, c[44:44+4*np_]))+[nv]
        o = 44+4*np_; pt = [struct.unpack("<2d", c[o+16*k:o+16*k+16]) for k in range(nv)]
        out.append([pt[st[k]:st[k+1]] for k in range(np_)])
    return out

def area(r): return sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(r, r[1:]))/2

def rdp(p, e):
    if len(p) < 3: return p
    a, b = p[0], p[-1]; L = math.hypot(b[0]-a[0], b[1]-a[1]); m = k = 0
    for i in range(1, len(p)-1):
        d = abs((b[0]-a[0])*(a[1]-p[i][1])-(a[0]-p[i][0])*(b[1]-a[1]))/L if L else math.hypot(p[i][0]-a[0], p[i][1]-a[1])
        if d > m: m, k = d, i
    return rdp(p[:k+1], e)[:-1]+rdp(p[k:], e) if m > e else [a, b]

def crossings(rings, y):
    xs = []
    for r in rings:
        for a, b in zip(r, r[1:]):
            if (a[1] > y) != (b[1] > y): xs.append(a[0]+(y-a[1])*(b[0]-a[0])/(b[1]-a[1]))
    return sorted(xs)

def layers(rings, n=78):
    """Maske auf ein Raster, Abstand zum Rand, weich gezeichnet; daraus 4 Umrisse."""
    X = [p[0] for r in rings for p in r]; Y = [p[1] for r in rings for p in r]
    s = max(max(X)-min(X), max(Y)-min(Y))/n; x0, y0 = min(X)-4*s, min(Y)-4*s
    w, h = int((max(X)-x0)/s)+6, int((max(Y)-y0)/s)+6
    ins = [[False]*w for _ in range(h)]
    for j in range(h):
        xs = crossings(rings, y0+j*s)
        for a, b in zip(xs[::2], xs[1::2]):
            for i in range(w): ins[j][i] = ins[j][i] or a <= x0+i*s <= b
    seg = [(a, b) for r in rings for a, b in zip(rdp(r[:len(r)//2+1], s*.2)+rdp(r[len(r)//2:], s*.2), (rdp(r[:len(r)//2+1], s*.2)+rdp(r[len(r)//2:], s*.2))[1:])]
    def dist(x, y):
        m = 1e18
        for a, b in seg:
            dx, dy = b[0]-a[0], b[1]-a[1]; q = dx*dx+dy*dy
            t = max(0, min(1, ((x-a[0])*dx+(y-a[1])*dy)/q)) if q else 0
            m = min(m, (x-a[0]-t*dx)**2+(y-a[1]-t*dy)**2)
        return math.sqrt(m)
    f = [[dist(x0+i*s, y0+j*s)*(1 if ins[j][i] else -1) for i in range(w)] for j in range(h)]
    for _ in range(2):
        f = [[sum(f[min(h-1, max(0, j+b))][min(w-1, max(0, i+a))]*(2-abs(a))*(2-abs(b)) for a in (-1, 0, 1) for b in (-1, 0, 1))/16 for i in range(w)] for j in range(h)]
    top = max(map(max, f)); res = []
    for q in (0, .2, .42, .66):
        lv = q*top+1e-6; nxt = {}
        def e(a, b):
            t = (lv-f[a[1]][a[0]])/(f[b[1]][b[0]]-f[a[1]][a[0]]); return (round(x0+s*(a[0]+t*(b[0]-a[0]))), round(y0+s*(a[1]+t*(b[1]-a[1]))))
        for j in range(h-1):
            for i in range(w-1):
                c = [(i, j), (i+1, j), (i+1, j+1), (i, j+1)]; v = [f[b][a] > lv for a, b in c]
                cr = [k for k in range(4) if v[k] != v[(k+1) % 4]]
                P = {k: ((c[k], c[(k+1) % 4]) if c[k] < c[(k+1) % 4] else (c[(k+1) % 4], c[k])) for k in cr}
                st = [k for k in cr if v[k]]; en = [k for k in cr if not v[k]]
                for k in st:
                    m = min(en, key=lambda z: (k-z) % 4); nxt[P[k]] = P[m]
        while nxt:
            k = a = next(iter(nxt)); L = []
            while a in nxt: L.append(e(*a)); a = nxt.pop(a)
            L.append(L[0])
            if len(L) > 8 and abs(area(L)) > 25*s*s:
                m = len(L)//2; res.append((q, rdp(L[:m+1], s*.18)[:-1]+rdp(L[m:], s*.18)[:-1]))
    return res

A = dbf(sgi+"/SGI_2016_glaciers.dbf"); G = shp(sgi+"/SGI_2016_glaciers.shp")
out = {"gl": {}}
for k, i in IDS.items():
    ix = [j for j, a in enumerate(A) if a.get("sgi-id") == i]
    rings = [r for j in ix for r in G[j] if abs(area(r)) > 4e4]
    # grösstes zusammenhängendes Stück in Originalform als Schwerpunkt
    big = max(rings, key=lambda r: abs(area(r))); ar = area(big)
    cx = sum((a[0]+b[0])*(a[0]*b[1]-b[0]*a[1]) for a, b in zip(big, big[1:]))/(6*ar)
    cy = sum((a[1]+b[1])*(a[0]*b[1]-b[0]*a[1]) for a, b in zip(big, big[1:]))/(6*ar)
    L = [[[q for q in (0, .2, .42, .66)].index(q), p] for q, p in layers(rings)]
    out["gl"][k] = {"c": [round(cx), round(cy)], "km2": round(sum(-area(r) for j in ix for r in G[j])/1e6, 2), "l": L}
    print(k, [A[j] for j in ix], out["gl"][k]["km2"], sum(len(p) for _, p in L), file=sys.stderr)

ch = json.load(open(grenze))["feature"]["geometry"]["coordinates"]
land = [p for poly in ch for p in poly if abs(area(p)) > 5e7]
out["ch"] = [[(round(x/100), round(y/100)) for x, y in rdp(p[:len(p)//2+1], 700)[:-1]+rdp(p[len(p)//2:], 700)[:-1]] for p in land[:1]]
blobs = []
for g in G:
    if not g: continue
    r = max(g, key=lambda r: abs(area(r)))
    blobs.append((sum(p[0] for p in r)/len(r), sum(p[1] for p in r)/len(r), -sum(map(area, g))/1e6))
def ice(x, y): return sum(a*math.exp(-((x-u)**2+(y-v)**2)/(2*3200**2)) for u, v, a in blobs if abs(x-u) < 11000 and abs(y-v) < 11000)
rows = []; y0 = min(p[1] for p in land[0]); y = max(p[1] for p in land[0])-2000
while y > y0:
    xs = crossings(land, y)
    for a, b in zip(xs[::2], xs[1::2]):
        if b-a < 1500: continue
        n = max(1, round((b-a)/2600)); rows.append([[round((a+(b-a)*i/n)/100), round((y+min(21000, 3000*ice(a+(b-a)*i/n, y)**.55 if ice(a+(b-a)*i/n, y) > .05 else 0))/100)] for i in range(n+1)])
    y -= 6000
# gerade Stücke brauchen keine Zwischenpunkte
out["rows"] = [rdp(r, 2) for r in rows]
json.dump(out, sys.stdout, separators=(",", ":"))
