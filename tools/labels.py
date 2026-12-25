"""توزيع أسماء الدول على الخريطة بلا أي تداخل: الاسم يتحرك لمكان فاضي وخط منقط رفيع يوصله لمكانه الحقيقي."""
import math

def est_w(t, size):
    w = 0.0
    for ch in t:
        w += 0.32 if ch == ' ' else 0.58
    return w * size + 7.0

def box(cx, cy, w, h):
    return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)

def hit(a, b, pad=3.0):
    return not (a[2] + pad <= b[0] or b[2] + pad <= a[0] or a[3] + pad <= b[1] or b[3] + pad <= a[1])

def place(items, W, H, obstacles):
    """items: [{'t','ax','ay','size','prio','kind'}] → نفس العناصر مع x,y,lead"""
    placed = []
    for it in sorted(items, key=lambda z: -z['prio']):
        w, h = est_w(it['t'], it['size']), it['size'] * 1.38
        best = None
        for r in range(0, 210, 6):
            angs = [0] if r == 0 else [i * math.pi / 8 for i in range(16)]
            for a in angs:
                cx = it['ax'] + r * math.cos(a)
                cy = it['ay'] + r * math.sin(a) * 0.8
                b = box(cx, cy, w, h)
                if b[0] < 26 or b[1] < 12 or b[2] > W - 26 or b[3] > H - 20:
                    continue
                if any(hit(b, p) for p in placed) or any(hit(b, p) for p in obstacles):
                    continue
                best = (cx, cy, b)
                break
            if best:
                break
        if not best:
            b = box(it['ax'], it['ay'], w, h)
            best = (it['ax'], it['ay'], b)
        placed.append(best[2])
        it['x'], it['y'] = round(best[0], 1), round(best[1], 1)
        d = math.hypot(best[0] - it['ax'], best[1] - it['ay'])
        if d > 5:
            # الخط من حافة الاسم لأقرب نقطة لمكانه الحقيقي
            bx = min(max(it['ax'], best[2][0]), best[2][2])
            by = min(max(it['ay'], best[2][1]), best[2][3])
            it['lead'] = [round(bx, 1), round(by, 1), round(it['ax'], 1), round(it['ay'], 1)]
    return items
