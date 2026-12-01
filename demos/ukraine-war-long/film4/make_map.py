"""示意地图数据：乌克兰点阵（不画国界线）+ 示意战线 + 四个州。输出 assets/ua_dots.json（画布坐标 1920×1080）。
地理数据：geoBoundaries UKR ADM1（简化版）；战线为公开报道的大致走向，仅作示意。"""
import json, math, sys
class Path:
    def __init__(self, pts): self.p = [tuple(q[:2]) for q in pts]
    def contains_point(self, pt):
        x, y = pt; ins = False; p = self.p; n = len(p)
        for i in range(n):
            x1, y1 = p[i]; x2, y2 = p[(i + 1) % n]
            if (y1 > y) != (y2 > y) and x < (x2 - x1) * (y - y1) / (y2 - y1) + x1: ins = not ins
        return ins
G = json.load(open(sys.argv[1]))
LON0, LON1, LAT0, LAT1 = 21.9, 40.4, 44.2, 52.5
K = math.cos(math.radians(48.4))
SX = 1560 / ((LON1 - LON0) * K); OX, OY = 180, 50
P = lambda lon, lat: (OX + (lon - LON0) * K * SX, OY + (LAT1 - lat) * SX)
NAMES = {'Donetsk Oblast': '顿涅茨克', 'Luhansk Oblast': '卢甘斯克', 'Zaporizhia Oblast': '扎波罗热', 'Zaporizhzhia Oblast': '扎波罗热',
         'Kherson Oblast': '赫尔松', 'Autonomous Republic of Crimea': '克里米亚', 'Sevastopol': '克里米亚'}
polys = []
for f in G['features']:
    nm = f['properties']['shapeName']; geom = f['geometry']
    rings = geom['coordinates'] if geom['type'] == 'Polygon' else [r for poly in geom['coordinates'] for r in poly[:1]]
    if geom['type'] == 'Polygon': rings = rings[:1]
    for r in rings: polys.append((NAMES.get(nm, ''), Path(r)))
print(sorted({f['properties']['shapeName'] for f in G['features']}))
FRONT26 = [(36.95, 50.33), (37.55, 49.75), (37.7, 49.35), (37.85, 49.0), (38.05, 48.85), (37.75, 48.55), (37.4, 48.4), (37.12, 48.28), (36.95, 48.05),
           (36.75, 47.85), (36.25, 47.66), (35.78, 47.56), (35.25, 47.47), (34.6, 47.45), (33.9, 47.05), (33.3, 46.72), (32.6, 46.55), (31.9, 46.45)]
FRONT23 = [(38.05, 50.0), (38.0, 49.7), (38.2, 49.1), (38.05, 48.6), (37.75, 48.14), (37.25, 47.78), (36.8, 47.75), (36.3, 47.6), (35.8, 47.55),
           (35.25, 47.47), (34.6, 47.45), (33.9, 47.05), (33.3, 46.72), (32.6, 46.55), (31.9, 46.45)]
OCC = Path(FRONT26 + [(31.5, 44.0), (41.5, 44.0), (41.5, 50.6), (37.2, 50.6)])
step = 15.0; dots = []
y = OY
while y < 1080:
    x = OX
    while x < 1800:
        lon = LON0 + (x - OX) / (K * SX); lat = LAT1 - (y - OY) / SX
        for nm, pa in polys:
            if pa.contains_point((lon, lat)):
                dots.append([round(x, 1), round(y, 1), nm, 1 if OCC.contains_point((lon, lat)) else 0]); break
        x += step
    y += step
CITY = {'基辅': (30.52, 50.45), '哈尔科夫': (36.23, 49.99), '敖德萨': (30.73, 46.48), '扎波罗热': (35.14, 47.84), '波克罗夫斯克': (37.18, 48.28)}
out = dict(dots=dots, front26=[P(*p) for p in FRONT26], front23=[P(*p) for p in FRONT23], city={k: P(*v) for k, v in CITY.items()},
           km=SX / 111.0)   # 每公里多少像素（东西向近似）
json.dump(out, open(sys.argv[2], 'w'), ensure_ascii=False)
print('dots', len(dots), 'occupied', sum(d[3] for d in dots), 'px/km', round(out['km'], 3), {n: sum(1 for d in dots if d[2] == n) for n in set(NAMES.values())})
