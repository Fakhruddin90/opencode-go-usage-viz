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
            print(f"  {i:2d} {name:<30} MISSING BAR")
            ok_all = False
            continue
        a, b2 = min(xs), max(xs)
        ok = a <= L + 6 and b2 >= end - 8 and b2 <= end + 70
        if not ok: ok_all = False
        print(f"  {i:2d} {name:<30} start={a:4d} end={b2:4d} expected={end:4d} {'OK' if ok else 'BAD'}")
    print(f"[{label}] => {'PASS' if ok_all else 'FAIL'}\n")
    return ok_all

base = r"D:\hermes-workspace\opencode-go-usage-viz\qa-shots"
# main chart: log 100..250000, grid 168,104,8,34
main_rows = [
    ("Muse Spark 1.3 Contributor", 226600), ("Muse Spark 1.2 Contributor", 226600),
    ("MiMo-V2.5", 150400), ("DeepSeek V4 Flash", 65000), ("LongCat-2.0", 57200),
    ("DeepSeek V4.1 Flash", 32500), ("DeepSeek V4 Flash Vision Exp", 32500),
    ("GLM-5.3-Flash", 31580), ("Qwen3.8 Flash", 27000), ("Qwen3.7 Plus", 21600),
    ("Hy3", 21500), ("MiniMax M2.7", 17000), ("MiMo-V2.5-Pro", 16300),
    ("Qwen3.6 Plus", 16300), ("MiniMax M3", 16000), ("GPT 5.6 Luna", 10250),
    ("Hy4 preview", 6770), ("Kimi K2.7 Code", 6750), ("Kimi K2.6", 5750),
    ("DeepSeek V4 Pro", 5200), ("GLM-5.2", 4300), ("GLM-5.1", 4300),
    ("GLM-5.3", 1080), ("Grok 4.6", 845), ("Qwen3.7 Max", 840),
    ("Qwen3.8 Max", 810), ("Kimi K3", 490),
]
r1 = probe(f"{base}\\el-mainChart.png", main_rows, "main-log-monthly",
           (168, 1098 - 104, 8, 561 - 34), xlog=True, lo=100, hi=250000)
# relative: linear 0..100, grid 150,70,8,30
rel_rows = [
    ("Muse Spark 1.3 Contributor", 100), ("Muse Spark 1.2 Contributor", 100),
    ("MiMo-V2.5", 66.4), ("DeepSeek V4 Flash", 28.7), ("LongCat-2.0", 25.2),
    ("DeepSeek V4.1 Flash", 14.3), ("DeepSeek V4 Flash Vision Exp", 14.3),
    ("GLM-5.3-Flash", 13.9), ("Qwen3.8 Flash", 11.9), ("Qwen3.7 Plus", 9.5),
    ("Hy3", 9.5), ("MiniMax M2.7", 7.5), ("MiMo-V2.5-Pro", 7.2),
    ("Qwen3.6 Plus", 7.2), ("MiniMax M3", 7.1), ("GPT 5.6 Luna", 4.5),
    ("Hy4 preview", 3.0), ("Kimi K2.7 Code", 3.0), ("Kimi K2.6", 2.5),
    ("DeepSeek V4 Pro", 2.3), ("GLM-5.2", 1.9), ("GLM-5.1", 1.9),
    ("GLM-5.3", 0.5), ("Grok 4.6", 0.4), ("Qwen3.7 Max", 0.4),
    ("Qwen3.8 Max", 0.4), ("Kimi K3", 0.2),
]
img = Image.open(f"{base}\\el-relativeChart.png"); W, H = img.size
r2 = probe(f"{base}\\el-relativeChart.png", rel_rows, "relative",
           (150, W - 70, 8, H - 30), xlog=False, lo=0, hi=100)
# family: linear 0..250000, grid 92,90,8,28
fam_rows = [
    ("Muse", 226600), ("MiMo", 150400), ("DeepSeek", 65000), ("LongCat", 57200),
    ("GLM", 31580), ("Qwen", 27000), ("Hy", 21500), ("MiniMax", 17000),
    ("GPT", 10250), ("Kimi", 6750), ("Grok", 845),
]
img = Image.open(f"{base}\\el-familyChart.png"); W, H = img.size
r3 = probe(f"{base}\\el-familyChart.png", fam_rows, "family",
           (92, W - 90, 8, H - 28), xlog=False, lo=0, hi=250000)
sys.exit(0 if (r1 and r2 and r3) else 1)
