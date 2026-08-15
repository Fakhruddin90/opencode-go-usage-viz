#!/usr/bin/env python3
"""Pixel-probe chart screenshots: count distinct bar rows and verify bar lengths
are monotonic (sorted desc) — ground truth that named data items aligned."""
import sys
from PIL import Image

def probe(path, expect_rows, label):
    img = Image.open(path).convert("RGB")
    w, h = img.size
    px = img.load()
    # sample every 2nd pixel row; find rows containing >=2 "bar-colored" pixels
    # (saturated hue, not background #0a0a0e-ish and not the label text color)
    def is_bar_color(rgb):
        r, g, b = rgb
        if r > 245 and g > 245 and b > 245:  # white-ish label text
            return False
        if abs(r - g) < 14 and abs(g - b) < 14:  # grays (text, grid, bg)
            return False
        return max(r, g, b) > 70
    rows = []
    for y in range(0, h, 2):
        cnt = sum(1 for x in range(0, w, 4) if is_bar_color(px[x, y]))
        if cnt >= 8:
            rows.append(y)
    # cluster consecutive sampled rows
    bands = []
    for y in rows:
        if bands and y - bands[-1][-1] <= 4:
            bands[-1].append(y)
        else:
            bands.append([y])
    centers = [sum(b) // len(b) for b in bands]
    # per band: x extent of bar pixels (excluding right-side label text: keep pixels
    # with color, but label glyphs are light gray; bar colors are saturated)
    extents = []
    for c in centers:
        xs = [x for x in range(0, w, 2) if is_bar_color(px[x, c])]
        extents.append((min(xs), max(xs)) if xs else None)
    ok_count = len(centers) == expect_rows
    # monotonic: bar end (right edge) should strictly decrease down the chart
    ends = [e[1] for e in extents if e]
    mono = all(ends[i] > ends[i + 1] for i in range(len(ends) - 1))
    print(f"[{label}] rows={len(centers)} expected={expect_rows} count_ok={ok_count} monotonic_desc={mono}")
    for i, (c, e) in enumerate(zip(centers, extents)):
        print(f"    row {i:2d} y={c:4d} x={e[0]:4d}..{e[1]:4d} len={e[1]-e[0]:4d}")
    ok = ok_count and mono
    print(f"[{label}] => {'PASS' if ok else 'FAIL'}")
    return ok

if __name__ == "__main__":
    base = r"D:\hermes-workspace\opencode-go-usage-viz\qa-shots"
    r1 = probe(f"{base}\\01-main-log-monthly.png", 19, "main-log-monthly")
    sys.exit(0 if r1 else 1)
