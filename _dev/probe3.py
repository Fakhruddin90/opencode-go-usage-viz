#!/usr/bin/env python3
"""Per-row bar check with label allowance. For each expected row:
   - a saturated run must start at the grid left edge (bar exists)
   - its extent must cover the expected bar end (>= expected-8)
   - may extend up to +70px for the value label
"""
import math, sys
from PIL import Image

def probe(path, rows, label, grid, xlog=False, lo=0.0, hi=1.0):
    img = Image.open(path).convert("RGB")
    W, H = img.size
    px = img.load()
    L, R, T, B = grid
    plot_w = R - L
    band = (B - T) / len(rows)
    def sat(rgb):
        r, g, b = rgb
        if r > 245 and g > 245 and b > 245: return False
        if abs(r - g) < 10 and abs(g - b) < 10: return False
        return max(r, g, b) > 60
    def end_px(v):
        if xlog:
            frac = math.log10(v / lo) / math.log10(hi / lo)
        else:
            frac = (v - lo) / (hi - lo)
        return int(L + frac * plot_w)
    ok_all = True
    print(f"[{label}] {W}x{H}")
    for i, (name, v) in enumerate(rows):
        yc = int(T + (i + 0.5) * band)
        end = end_px(v)
        xs = [x for x in range(L, R, 2) if sat(px[x, yc])]
        if not xs:
            print(f"  {i:2d} {name:<18} MISSING BAR")
            ok_all = False
            continue
        a, b2 = min(xs), max(xs)
        ok = a <= L + 6 and b2 >= end - 8 and b2 <= end + 70
        if not ok: ok_all = False
        print(f"  {i:2d} {name:<18} start={a:4d} end={b2:4d} expected={end:4d} {'OK' if ok else 'BAD'}")
    print(f"[{label}] => {'PASS' if ok_all else 'FAIL'}\n")
    return ok_all

base = r"D:\hermes-workspace\opencode-go-usage-viz\qa-shots"
# main chart: log 100..200000, grid 168,104,8,34
main_rows = [
    ("DeepSeek V4 Flash", 158150), ("MiMo-V2.5", 150400), ("Qwen3.7 Plus", 21600),
    ("Hy3", 21500), ("DeepSeek V4 Pro", 17150), ("MiniMax M2.7", 17000),
    ("MiMo-V2.5-Pro", 16300), ("Qwen3.6 Plus", 16300), ("MiniMax M3", 16000),
    ("GPT 5.6 Luna", 10250), ("Kimi K2.7 Code", 6750), ("Kimi K2.6", 5750),
    ("GLM-5.2", 4300), ("GLM-5.1", 4300), ("Qwen3.7 Max", 1690),
    ("GLM-5.3", 1080), ("Qwen3.8 Max", 810), ("Grok 4.5", 600), ("Kimi K3", 490),
]
r1 = probe(f"{base}\\el-mainChart.png", main_rows, "main-log-monthly",
           (168, 1098 - 104, 8, 561 - 34), xlog=True, lo=100, hi=200000)
# relative: linear 0..100, grid 150,70,8,30
rel_rows = [
    ("DeepSeek V4 Flash", 100), ("MiMo-V2.5", 95.1), ("Qwen3.7 Plus", 13.7),
    ("Hy3", 13.6), ("DeepSeek V4 Pro", 10.8), ("MiniMax M2.7", 10.7),
    ("MiMo-V2.5-Pro", 10.3), ("Qwen3.6 Plus", 10.3), ("MiniMax M3", 10.1),
    ("GPT 5.6 Luna", 6.5), ("Kimi K2.7 Code", 4.3), ("Kimi K2.6", 3.6),
    ("GLM-5.2", 2.7), ("GLM-5.1", 2.7), ("Qwen3.7 Max", 1.1),
    ("GLM-5.3", 0.7), ("Qwen3.8 Max", 0.5), ("Grok 4.5", 0.4), ("Kimi K3", 0.3),
]
img = Image.open(f"{base}\\el-relativeChart.png"); W, H = img.size
r2 = probe(f"{base}\\el-relativeChart.png", rel_rows, "relative",
           (150, W - 70, 8, H - 30), xlog=False, lo=0, hi=100)
# family: linear 0..160000, grid 92,90,8,28
fam_rows = [
    ("DeepSeek", 158150), ("MiMo", 150400), ("Qwen", 21600), ("Hy3", 21500),
    ("MiniMax", 17000), ("GPT", 10250), ("Kimi", 6750), ("GLM", 4300), ("Grok", 600),
]
img = Image.open(f"{base}\\el-familyChart.png"); W, H = img.size
r3 = probe(f"{base}\\el-familyChart.png", fam_rows, "family",
           (92, W - 90, 8, H - 28), xlog=False, lo=0, hi=160000)
sys.exit(0 if (r1 and r2 and r3) else 1)
