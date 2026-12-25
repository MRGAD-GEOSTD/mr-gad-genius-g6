#!/usr/bin/env python3
"""يبني assets/mapdata.js من بيانات Natural Earth 10m (حدود الدول + نهر النيل + قناة السويس).
الإسقاط: مركاتور (نفس معادلة mdXY في game.js). فلسطين = دولة واحدة من النهر للبحر."""
import json, math, sys

R = 6378137.0
LON0, LON1 = -18.6, 60.6
LAT0, LAT1 = -13.6, 38.8
W = 1000.0
TOL = 700.0          # تبسيط المسار بالمتر
ARAB = ['MAR','DZA','TUN','LBY','EGY','SDN','MRT','SOM','DJI','COM','SAU','YEM','OMN','ARE',
        'QAT','BHR','KWT','IRQ','SYR','JOR','LBN','PSE','PSX','ISR']
NAMES = {
 'MAR':'المغرب','DZA':'الجزائر','TUN':'تونس','LBY':'ليبيا','EGY':'مصر','SDN':'السودان',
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

    # نقاط تسمية: مركز أكبر حلقة لكل دولة عربية + الجيران الكبار
    for a3, fl in feats.items():
        if a3 in ('ISR', 'PSX', 'PSE'):
            continue
        best, ba = None, 0
        for f in fl:
            for r in rings(f['geometry']):
                a = area(r)
                if a > ba:
                    ba, best = a, r
        if not best:
            continue
        lon = sum(p[0] for p in best) / len(best)
        lat = sum(p[1] for p in best) / len(best)
        labels.append({'id': a3, 'name': NAMES.get(a3, a3), 'lon': round(lon, 2), 'lat': round(lat, 2),
                       'arab': a3 in ARAB, 'area': round(ba / 1e6)})
    # فلسطين
    best, ba = None, 0
    for g in pal_geoms:
        for r in rings(g):
            a = area(r)
            if a > ba:
                ba, best = a, r
    lon = sum(p[0] for p in best) / len(best)
    lat = sum(p[1] for p in best) / len(best)
    labels.append({'id': 'PAL', 'name': 'فلسطين', 'lon': round(lon, 2), 'lat': round(lat, 2), 'arab': True, 'area': round(ba / 1e6)})

    # النيل + قناة السويس
    riv = json.load(open('/tmp/rivers.json'))
    nile, canal = [], []
    for f in riv['features']:
        p = f['properties']
        nm = (p.get('name_en') or p.get('name') or '')
        if p.get('featurecla') == 'Lake Centerline':
            continue
        if nm in ('Nile', 'Albert Nile', 'Victoria Nile', 'Blue Nile', 'White Nile', 'Atbara', 'Damietta', 'Rosetta'):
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

    data = {
        'w': round(W, 1), 'h': round(H, 1),
        'bounds': [round(BX0, 1), round(BYBOT, 1), round(BX1, 1), round(BYTOP, 1)],
        'lonlat': [LON0, LAT0, LON1, LAT1],
        'countries': out_countries,
        'labels': sorted(labels, key=lambda x: -x['area']),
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
