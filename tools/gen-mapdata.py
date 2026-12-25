#!/usr/bin/env python3
"""يبني assets/mapdata.js من بيانات Natural Earth 10m (حدود الدول + نهر النيل + قناة السويس).
الإسقاط: مركاتور (نفس معادلة mdXY في game.js). فلسطين = دولة واحدة من النهر للبحر."""
import json, math, sys

R = 6378137.0
LON0, LON1 = -19.4, 63.0
LAT0, LAT1 = -13.6, 38.8
W = 1000.0
TOL = 700.0          # تبسيط المسار بالمتر
ARAB = ['MAR','DZA','TUN','LBY','EGY','SDN','MRT','SOM','DJI','COM','SAU','YEM','OMN','ARE',
        'QAT','BHR','KWT','IRQ','SYR','JOR','LBN','PSE','PSX','ISR']
NAMES = {
 'SDS':'جنوب السودان','MAR':'المغرب','DZA':'الجزائر','TUN':'تونس','LBY':'ليبيا','EGY':'مصر','SDN':'السودان',
 'MRT':'موريتانيا','SOM':'الصومال','DJI':'جيبوتي','COM':'جزر القمر','SAU':'السعودية','YEM':'اليمن',
 'OMN':'عُمان','ARE':'الإمارات','QAT':'قطر','BHR':'البحرين','KWT':'الكويت','IRQ':'العراق',
 'SYR':'سوريا','JOR':'الأردن','LBN':'لبنان','PSE':'فلسطين','PSX':'فلسطين','ISR':'فلسطين',
 'TUR':'تركيا','IRN':'إيران','ERI':'إريتريا','ETH':'إثيوبيا','TCD':'تشاد','NER':'النيجر',
 'MLI':'مالي','SEN':'السنغال','GRC':'اليونان','ITA':'إيطاليا','ESP':'إسبانيا','PRT':'البرتغال',
 'CYP':'قبرص','MLT':'مالطا','GMB':'غامبيا','BFA':'بوركينا فاسو','BEN':'بنين','NGA':'نيجيريا',
 'CMR':'الكاميرون','CAF':'أفريقيا الوسطى','COD':'الكونغو','UGA':'أوغندا','KEN':'كينيا',
 'SSD':'جنوب السودان','TZA':'تنزانيا','RWA':'رواندا','BDI':'بوروندي','MOZ':'موزمبيق',
 'MDG':'مدغشقر','ZMB':'زامبيا','ZWE':'زيمبابوي','MWI':'مالاوي','AGO':'أنغولا','COG':'الكونغو',
 'GAB':'الجابون','GIN':'غينيا','SLE':'سيراليون','LBR':'ليبيريا','TGO':'توجو','GHA':'غانا',
 'CIV':'ساحل العاج','GEO':'جورجيا','ARM':'أرمينيا','AZE':'أذربيجان','TKM':'تركمانستان',
 'UZB':'أوزبكستان','KAZ':'كازاخستان','AFG':'أفغانستان','PAK':'باكستان','IND':'الهند',
 'LKA':'سريلانكا','MDV':'المالديف','NPL':'نيبال','BGD':'بنغلاديش','CHN':'الصين','RUS':'روسيا',
 'UKR':'أوكرانيا','ROU':'رومانيا','BGR':'بلغاريا','SRB':'صربيا','HRV':'كرواتيا','BIH':'البوسنة',
 'MNE':'الجبل الأسود','ALB':'ألبانيا','MKD':'مقدونيا','HUN':'هنغاريا','SVN':'سلوفينيا',
 'AUT':'النمسا','CHE':'سويسرا','FRA':'فرنسا','DEU':'ألمانيا','BEL':'بلجيكا','NLD':'هولندا',
 'GBR':'بريطانيا','IRL':'أيرلندا','NOR':'النرويج','SWE':'السويد','FIN':'فنلندا','POL':'بولندا',
 'CZE':'التشيك','SVK':'سلوفاكيا','MDA':'مولدوفا','BLR':'بيلاروسيا','LTU':'ليتوانيا',
 'LVA':'لاتفيا','EST':'إستونيا','DNK':'الدنمارك','GRL':'غرينلاند','ISL':'آيسلندا','MNG':'منغوليا',
 'PRK':'كوريا الشمالية','KOR':'كوريا الجنوبية','JPN':'اليابان','THA':'تايلاند','MMR':'ميانمار',
 'VNM':'فيتنام','LAO':'لاوس','KHM':'كمبوديا','MYS':'ماليزيا','IDN':'إندونيسيا','PHL':'الفلبين',
 'AUS':'أستراليا','NZL':'نيوزيلندا','BTN':'بوتان','TJK':'طاجيكستان','KGZ':'قيرغيزستان',
 'XKX':'كوسوفو','TLS':'تيمور','SGP':'سنغافورة','BRN':'بروناي','SWZ':'إسواتيني','LSO':'ليسوتو',
 'BWA':'بوتسوانا','NAM':'ناميبيا','ZAF':'جنوب أفريقيا','SYC':'سيشل','MUS':'موريشيوس',
}

def merc(lon, lat):
    x = math.radians(lon) * R
    lat = max(min(lat, 85.0), -85.0)
    y = math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) * R
    return x, y

BX0, BYTOP = merc(LON0, LAT1)      # يسار أعلى
BX1, BYBOT = merc(LON1, LAT0)      # يمين أسفل
BY0, BY1 = BYTOP, BYBOT
H = W * (BYTOP - BYBOT) / (BX1 - BX0)

def to_px(lon, lat):
    x, y = merc(lon, lat)
    return ((x - BX0) / (BX1 - BX0) * W, (BYTOP - y) / (BYTOP - BYBOT) * H)

def seg_dist(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay
    if dx == 0 and dy == 0:
        return math.hypot(px - ax, py - ay)
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - (ax + t * dx), py - (ay + t * dy))

def rdp(pts, tol):
    if len(pts) < 3:
        return pts
    dmax, idx = 0.0, 0
    for i in range(1, len(pts) - 1):
        d = seg_dist(pts[i], pts[0], pts[-1])
        if d > dmax:
            dmax, idx = d, i
    if dmax > tol:
        return rdp(pts[:idx + 1], tol)[:-1] + rdp(pts[idx:], tol)
    return [pts[0], pts[-1]]

def rings(geom):
    t, c = geom['type'], geom['coordinates']
    if t == 'Polygon':
        return c
    if t == 'MultiPolygon':
        return [r for poly in c for r in poly]
    return []

def area(ring):
    a = 0.0
    for i in range(len(ring) - 1):
        a += ring[i][0] * ring[i + 1][1] - ring[i + 1][0] * ring[i][1]
    return abs(a) / 2

def path_of(geom, tol_m, min_area_px=0.0):
    tol = tol_m / (BX1 - BX0) * W
    out = []
    for r in rings(geom):
        if len(r) < 4:
            continue
        if min_area_px and area([to_px(p[0], p[1]) for p in r]) < min_area_px:
            continue
        pts = [to_px(p[0], p[1]) for p in r]
        if max(p[0] for p in pts) < -40 or min(p[0] for p in pts) > W + 40:
            continue
        if max(p[1] for p in pts) < -40 or min(p[1] for p in pts) > H + 40:
            continue
        pts = rdp(pts, tol)
        if len(pts) < 3:
            continue
        d = 'M%d %d' % (round(pts[0][0]), round(pts[0][1]))
        d += ''.join('L%d %d' % (round(p[0]), round(p[1])) for p in pts[1:])
        out.append(d + 'Z')
    return ''.join(out)


def _clip_poly(pts, x0, y0, x1, y1):
    def clip(poly, edge):
        out = []
        for i in range(len(poly)):
            a, b = poly[i], poly[(i + 1) % len(poly)]
            ina = edge(a) >= 0
            inb = edge(b) >= 0
            if ina:
                out.append(a)
            if ina != inb:
                t = edge(a) / (edge(a) - edge(b))
                out.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1])))
        return out
    poly = list(pts)
    for e in (lambda p: p[0] - x0, lambda p: x1 - p[0], lambda p: p[1] - y0, lambda p: y1 - p[1]):
        if not poly:
            return []
        poly = clip(poly, e)
    return poly

def _clip_line(pts, x0, y0, x1, y1):
    runs, cur = [], []
    for i, p in enumerate(pts):
        inside = x0 <= p[0] <= x1 and y0 <= p[1] <= y1
        if inside:
            cur.append(p)
        else:
            if cur:
                runs.append(cur); cur = []
    if cur:
        runs.append(cur)
    return [r for r in runs if len(r) > 1]

def delta_inset(x0, y0, w, h, pal_geoms, feats):
    """لوحة تكبير للدلتا وفرعي النيل — مكانها في المحيط الأطلسي تحت الخريطة، مش فوق أي دولة."""
    L0, L1, B0, B1 = 29.2, 33.7, 29.35, 32.05
    MX0, MYB = merc(L0, B0)
    MX1, MYT = merc(L1, B1)
    def uv(lon, lat):
        x, y = merc(lon, lat)
        return ((x - MX0) / (MX1 - MX0) * w, (MYT - y) / (MYT - MYB) * h)
    land = []
    for f in feats.get('EGY', []):
        for r in rings(f['geometry']):
            pts = [uv(p[0], p[1]) for p in r]
            c = _clip_poly(pts, 0, 0, w, h)
            if len(c) > 3:
                land.append('M' + 'L'.join('%.1f %.1f' % (q[0], q[1]) for q in c) + 'Z')
    riv = json.load(open('/tmp/rivers.json'))
    nl = []
    for f in riv['features']:
        nm = (f['properties'].get('name_en') or '')
        if not (('Nile' in nm) or ('Damietta' in nm) or ('Rosetta' in nm) or ('Suez' in nm)):
            continue
        g = f['geometry']
        segs = g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]
        for sg in segs:
            pts = [uv(p[0], p[1]) for p in sg]
            for run in _clip_line(pts, 0, 0, w, h):
                nl.append({'d': 'M' + 'L'.join('%.1f %.1f' % (q[0], q[1]) for q in run),
                           'canal': 'Suez' in nm})
    def lp(lo, la):
        a, b = uv(lo, la)
        return round(a, 1), round(b, 1)
    labs = []
    for t, lo, la, sz in [('البحر المتوسط', 31.35, 31.94, 8.2), ('فرع رشيد', 30.42, 31.22, 7.2),
                          ('فرع دمياط', 31.62, 31.30, 7.2), ('الدلتا', 31.02, 31.02, 8.6),
                          ('القاهرة', 31.32, 30.20, 7.6), ('سيناء', 33.25, 30.15, 7.6)]:
        a, b = lp(lo, la)
        labs.append({'t': t, 'x': a, 'y': b, 'size': sz})
    cx, cy = uv(31.24, 30.04)
    return {'x': x0, 'y': y0, 'w': w, 'h': h, 'land': ''.join(land), 'lines': nl, 'labels': labs,
            'cairo': [round(cx, 1), round(cy, 1)]}

def main():
    countries = json.load(open('/tmp/ne.json'))
    feats = {}
    KEEP_FAR = ('TUR','IRN','ERI','ETH','TCD','NER','MLI','SEN','GRC','ITA','ESP','PRT','CYP','MLT',
                'GMB','BFA','BEN','NGA','CMR','CAF','COD','UGA','KEN','SSD','TZA','RWA','BDI','MOZ',
                'MDG','ZMB','ZWE','MWI','AGO','COG','GAB','GIN','SLE','LBR','TGO','GHA','CIV','GEO',
                'ARM','AZE','TKM','UZB','KAZ','AFG','PAK','IND','LKA','MDV','NPL','BGD','CHN','RUS',
                'UKR','ROU','BGR','SRB','HRV','BIH','MNE','ALB','MKD','HUN','SVN','AUT','CHE','FRA',
                'DEU','BEL','NLD','GBR','IRL','NOR','SWE','FIN','POL','CZE','SVK','MDA','BLR','LTU',
                'LVA','EST','DNK','ISL','MNG','PRK','KOR','JPN','THA','MMR','VNM','LAO','KHM','MYS',
                'IDN','PHL','AUS','NZL','BTN','TJK','KGZ','XKX','TLS','SGP','BRN','SWZ','LSO','BWA',
                'NAM','ZAF','SYC','MUS','BLZ','PAN','CRI','NIC','HND','SLV','GTM','MEX','CUB','JAM',
                'HTI','DOM','PRI','TTO','VEN','COL','ECU','PER','BRA','BOL','PRY','URY','ARG','CHL',
                'GUY','SUR','FJI','PNG','SLB','VUT','NCL','TWN','HKG','MAC','BHR','QAT','KWT')
    def bbox_of(g):
        xs, ys = [], []
        def walk(c):
            if isinstance(c[0], (int, float)):
                xs.append(c[0]); ys.append(c[1]); return
            for x in c:
                walk(x)
        walk(g['coordinates'])
        return min(xs), min(ys), max(xs), max(ys)
    feats = {}
    for f in countries['features']:
        a3 = f['properties'].get('ADM0_A3')
        if not a3:
            continue
        g = f['geometry']
        if g['type'] not in ('Polygon', 'MultiPolygon'):
            continue
        x0, y0, x1, y1 = bbox_of(g)
        if x1 < LON0 - 1 or x0 > LON1 + 1 or y1 < LAT0 - 1 or y0 > LAT1 + 1:
            continue
        feats.setdefault(a3, []).append(f)
    # فلسطين = إسرائيل + الضفة والقطاع مدموجين في كيان واحد
    pal_geoms = []
    for k in ('ISR', 'PSX', 'PSE'):
        for f in feats.get(k, []):
            pal_geoms.append(f['geometry'])

    out_countries = []
    labels = []
    for a3, fl in feats.items():
        if a3 in ('ISR', 'PSX', 'PSE'):
            continue
        arab = a3 in ARAB
        d = ''.join(path_of(f['geometry'], 450 if arab else 3000, 0 if arab else 2.5) for f in fl)
        if not d:
            continue
        out_countries.append({'id': a3, 'name': NAMES.get(a3, a3), 'd': d, 'arab': a3 in ARAB})
    dp = ''.join(path_of(g, 350, 0.8) for g in pal_geoms)
    out_countries.append({'id': 'PAL', 'name': 'فلسطين', 'd': dp, 'arab': True})

    # ---------- تسميات: كل الدول + البحار، بلا أي تداخل ----------
    import sys, os
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from labels import place, est_w
    SEA = [('البحر المتوسط', 17.5, 35.2, 12.5), ('البحر الأحمر', 37.9, 19.6, 11.5),
           ('الخليج العربي', 51.2, 27.6, 10.5), ('بحر العرب', 58.5, 13.6, 11),
           ('المحيط الأطلسي', -14.5, 26.0, 11), ('المحيط الهندي', 48.0, 1.0, 11),
           ('خليج عدن', 46.9, 11.9, 8.2), ('بحر عمان', 60.6, 22.0, 8.6)]
    NEAR = ('TUR','IRN','ETH','ERI','TCD','NER','MLI','SEN','KEN','UGA','MDG')
    def px_anchor(g):
        best, ba = None, 0
        for r in rings(g):
            pts0 = [to_px(p[0], p[1]) for p in r]
            if max(p[0] for p in pts0) < 0 or min(p[0] for p in pts0) > W or max(p[1] for p in pts0) < 0 or min(p[1] for p in pts0) > H:
                continue
            a = area(pts0)
            if a > ba:
                ba, best = a, r
        if not best:
            return None, 0
        pts = [to_px(p[0], p[1]) for p in best]
        return (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)), ba
    PREF = {'QAT': (51.95, 26.0), 'BHR': (50.25, 26.15), 'KWT': (48.9, 28.95), 'LBN': (35.1, 34.35),
            'DJI': (42.9, 11.55), 'ARE': (54.4, 23.9), 'COM': (43.6, -12.4),
            'PAL': (33.95, 31.35)}
    items = []
    for nm, lo, la, sz in SEA:
        x, y = to_px(lo, la)
        items.append({'t': nm, 'ax': x, 'ay': y, 'size': sz, 'prio': 5000, 'kind': 'sea'})
    for a3, fl in feats.items():
        if a3 in ('ISR', 'PSX', 'PSE'):
            continue
        g = fl[0]['geometry']
        pt, ba = px_anchor(g)
        if not pt:
            continue
        if a3 in PREF:
            pt = to_px(PREF[a3][0], PREF[a3][1])
        arab = a3 in ARAB
        if (not arab) and (a3 not in NEAR or ba < 200):
            continue
        size = 11.5 if arab else 9.5
        if arab and ba < 4000:
            size = 9.5
        items.append({'t': NAMES.get(a3, a3), 'ax': pt[0], 'ay': pt[1], 'size': size,
                      'prio': (3000 if arab else 1000) + ba / 1000.0, 'kind': 'arab' if arab else 'near'})
    _best, _ba = None, 0
    for _g in pal_geoms:
        for _r in rings(_g):
            _pts = [to_px(p[0], p[1]) for p in _r]
            _a = area(_pts)
            if _a > _ba:
                _ba, _best = _a, _pts
    pal_pt = (sum(p[0] for p in _best) / len(_best), sum(p[1] for p in _best) / len(_best))
    if 'PAL' in PREF:
        pal_pt = to_px(PREF['PAL'][0], PREF['PAL'][1])
    items.append({'t': 'فلسطين', 'ax': pal_pt[0], 'ay': pal_pt[1], 'size': 10, 'prio': 4200, 'kind': 'pal'})
    # عوائق ثابتة: دبابيس المضايق + قلب فلسطين + لوحة الدلتا
    obs = []
    for nm, (lo, la) in {'هرمز': (56.4, 26.6), 'باب المندب': (43.5, 12.6), 'جبل طارق': (-5.6, 35.95), 'السويس': (32.55, 30.4)}.items():
        x, y = to_px(lo, la)
        obs.append((x - 40, y - 34, x + 40, y + 40))
    hx, hy = to_px(35.0, 32.15)
    obs.append((hx - 12, hy - 12, hx + 12, hy + 12))
    DELTA_W, DELTA_H, DELTA_X = 250.0, 214.0, 10.0
    DELTA_Y = H - DELTA_H - 12.0
    obs.append((DELTA_X - 4, DELTA_Y - 4, DELTA_X + DELTA_W + 4, DELTA_Y + DELTA_H + 18))
    items = place(items, W, H, obs)

    # النيل + قناة السويس
    riv = json.load(open('/tmp/rivers.json'))
    nile, canal = [], []
    for f in riv['features']:
        p = f['properties']
        nm = (p.get('name_en') or p.get('name') or '')
        if p.get('featurecla') == 'Lake Centerline':
            continue
        if ('Nile' in nm) or ('Atbara' in nm) or ('Damietta' in nm) or ('Rosetta' in nm):
            nile.append(f['geometry'])
        elif nm == 'Suez Canal':
            canal.append(f['geometry'])
    def lines(geoms, tol):
        out = []
        tl = tol / (BX1 - BX0) * W
        for g in geoms:
            cs = g['coordinates']
            segs = cs if g['type'] == 'MultiLineString' else [cs]
            for s in segs:
                pts = [to_px(p[0], p[1]) for p in s]
                pts = rdp(pts, tl)
                if len(pts) < 2:
                    continue
                d = 'M%d %d' % (round(pts[0][0]), round(pts[0][1])) + ''.join('L%d %d' % (round(p[0]), round(p[1])) for p in pts[1:])
                out.append(d)
        return out

    lakes = []
    try:
        lk = json.load(open('/tmp/lakes.json'))
        for f in lk['features']:
            if (f['properties'].get('name') or '') == 'Lake Nasser':
                lakes.append(path_of(f['geometry'], 600, 0.4))
    except Exception as e:
        print('lakes skip', e)
    data = {
        'lakes': [d for d in lakes if d],
        'w': round(W, 1), 'h': round(H, 1),
        'bounds': [round(BX0, 1), round(BYBOT, 1), round(BX1, 1), round(BYTOP, 1)],
        'lonlat': [LON0, LAT0, LON1, LAT1],
        'countries': out_countries,
        'labels': items,
        'delta': delta_inset(DELTA_X, DELTA_Y, DELTA_W, DELTA_H, pal_geoms, feats),
        'nile': lines(nile, 400),
        'canal': lines(canal, 200),
    }
    js = '/* خريطة الوطن العربي — مولّدة من Natural Earth 10m (ne_10m_admin_0_countries + rivers).\n' \
         '   الإسقاط: مركاتور. فلسطين دولة واحدة من النهر للبحر (دمج ISR + الضفة والقطاع).\n' \
         '   لا تعدّل يدويًا: شغّل tools/gen-mapdata.py. */\n' \
         'window.MAPDATA = ' + json.dumps(data, ensure_ascii=False, separators=(',', ':')) + ';\n'
    open('/workspace/g6/assets/mapdata.js', 'w').write(js)
    print('countries', len(out_countries), 'labels', len(labels), 'nile segs', len(data['nile']),
          'canal', len(data['canal']), 'w/h', data['w'], data['h'], 'kb', len(js) // 1024)

if __name__ == '__main__':
    main()
