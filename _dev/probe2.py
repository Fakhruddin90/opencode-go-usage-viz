#!/usr/bin/env python3
"""Probe ELEMENT screenshots: count bar rows, check monotonic descending lengths,
and verify log-scale visibility (shortest bar must be a substantial fraction of chart width)."""
import sys
from PIL import Image

def probe(path, expect_rows, label, min_frac=None):
    img = Image.open(path).convert("RGB")
    w, h = img.size
    px = img.load()
    def is_bar_color(rgb):
        r, g, b = rgb
        if r > 245 and g > 245 and b > 245: return False          # white
        if abs(r - g) < 10 and abs(g - b) < 10: return False      # grays (text/grid/bg)
        return max(r, g, b) > 60
    rows = []
    for y in range(0, h, 2):
        cnt = sum(1 for x in range(0, w, 3) if is_bar_color(px[x, y]))
        if cnt >= 6:
            rows.append(y)
    bands = []
    for y in rows:
        if bands and y - bands[-1][-1] <= 4: bands[-1].append(y)
        else: bands.append([y])
    centers = [sum(b) // len(b) for b in bands]
    extents = []
    for c in centers:
        xs = [x for x in range(0, w, 2) if is_bar_color(px[x, c])]
        extents.append((min(xs), max(xs)) if xs else None)
    ends = [e[1] for e in extents if e]
    ok_count = len(centers) == expect_rows
    mono = all(ends[i] > ends[i+1] for i in range(len(ends)-1))
    print(f"[{label}] size={w}x{h} rows={len(centers)} expected={expect_rows} count_ok={ok_count} monotonic_desc={mono}")
    for i, (c, e) in enumerate(zip(centers, extents)):
        print(f"    row {i:2d} y={c:4d} x={e[0]:4d}..{e[1]:4d} len={e[1]-e[0]:4d}")
    ok = ok_count and mono
    if min_frac and extents:
        shortest = min((e[1]-e[0] for e in extents if e), default=0)
        chart_w = max((e[1] for e in extents if e), default=1) - min((e[0] for e in extents if e), default=0)
        frac = shortest / chart_w if chart_w else 0
        vis_ok = frac >= min_frac
        print(f"    shortest bar = {frac:.1%} of chart width (need >= {min_frac:.0%}) vis_ok={vis_ok}")
        ok = ok and vis_ok
    print(f"[{label}] => {'PASS' if ok else 'FAIL'}\n")
    return ok

base = r"D:\hermes-workspace\opencode-go-usage-viz\qa-shots"
r = []
r.append(probe(f"{base}\\el-mainChart.png", 27, "main-log-monthly", 0.15))
r.append(probe(f"{base}\\el-relativeChart.png", 27, "relative", 0.02))
r.append(probe(f"{base}\\el-familyChart.png", 11, "family", 0.02))
r.append(probe(f"{base}\\el-compareChart.png", 27, "compare-grouped", None))
r.append(probe(f"{base}\\el-distChart.png", 27, "distribution-scatter", None))
r.append(probe(f"{base}\\el-main-linear.png", 27, "main-linear-5h?", None))
sys.exit(0 if all(r) else 1)
