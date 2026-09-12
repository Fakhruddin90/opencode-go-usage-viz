#!/usr/bin/env python3
"""Validate index.html data + calculations against the OpenCode Go spec table."""
import json, re, subprocess, sys, tempfile, os, statistics

HTML = r"D:\hermes-workspace\opencode-go-usage-viz\index.html"
src = open(HTML, encoding="utf-8").read()

# ---- 1. Extract MODELS array (written as JSON-compatible literals) ----
m = re.search(r"var MODELS = (\[.*?\]);", src, re.S)
assert m, "MODELS array not found"
models = json.loads(m.group(1))
print(f"Parsed {len(models)} models from index.html")

# ---- 2. Compare against spec table ----
expected = [
    ("GLM-5.3-Flash", 6320, 15790, 31580), ("GLM-5.3", 220, 540, 1080),
    ("GLM-5.2", 880, 2150, 4300), ("GLM-5.1", 880, 2150, 4300),
    ("Kimi K3", 110, 250, 490), ("Kimi K2.7 Code", 1350, 3380, 6750),
    ("Kimi K2.6", 1150, 2880, 5750), ("LongCat-2.0", 11400, 28600, 57200),
    ("MiMo-V2.5", 30100, 75200, 150400), ("MiMo-V2.5-Pro", 3250, 8150, 16300),
    ("MiniMax M3", 3200, 8000, 16000), ("MiniMax M2.7", 3400, 8500, 17000),
    ("Muse Spark 1.3 Contributor", 45300, 113300, 226600),
    ("Muse Spark 1.2 Contributor", 45300, 113300, 226600),
    ("Qwen3.8 Max", 160, 400, 810), ("Qwen3.8 Flash", 5400, 13500, 27000),
    ("Qwen3.7 Max", 170, 420, 840), ("Qwen3.7 Plus", 4300, 10800, 21600),
    ("Qwen3.6 Plus", 3300, 8200, 16300), ("DeepSeek V4.1 Flash", 6500, 16250, 32500),
    ("DeepSeek V4 Pro", 1050, 2600, 5200), ("DeepSeek V4 Flash", 13000, 32500, 65000),
    ("DeepSeek V4 Flash Vision Exp", 6500, 16250, 32500), ("Hy4 preview", 1350, 3380, 6770),
    ("Hy3", 4300, 10750, 21500), ("Grok 4.6", 169, 423, 845),
    ("GPT 5.6 Luna", 2050, 5100, 10250),
]
errs = []
if len(models) != len(expected):
    errs.append(f"count mismatch: {len(models)} vs {len(expected)}")
for exp in expected:
    got = next((x for x in models if x["name"] == exp[0]), None)
    if not got:
        errs.append(f"missing model {exp[0]}"); continue
    for key, val in zip(["fiveHour", "weekly", "monthly"], exp[1:]):
        if got[key] != val:
            errs.append(f"{exp[0]} {key}: {got[key]} != {val}")
for md in models:
    if md["name"] not in [e[0] for e in expected]:
        errs.append(f"extra model {md['name']}")

print("--- per-model check ---")
for md in sorted(models, key=lambda x: x["monthly"]):
    print(f"  {md['name']:<18} 5h={md['fiveHour']:>6} wk={md['weekly']:>6} mo={md['monthly']:>7}")

# ---- 3. Calculation spot checks ----
monthly = sorted(m["monthly"] for m in models)
mx, mn = max(monthly), min(monthly)
med = statistics.median(monthly)
mean = statistics.mean(monthly)
print("\n--- stats (monthly, all 27 models) ---")
print(f"  min={mn}  median={med}  max={mx}  mean={round(mean)}")
assert mn == 490 and mx == 226600 and med == 16300, "stats mismatch"

top = next(x for x in models if x["name"] == "Muse Spark 1.3 Contributor")
bottom = next(x for x in models if x["name"] == "Kimi K3")
ratio = top["monthly"] / bottom["monthly"]
print(f"  Muse/Kimi monthly ratio = {ratio:.1f}x (spec: 462.4x)")
assert abs(ratio - 462.449) < 0.01

for name, exp in [("MiMo-V2.5", 66.4), ("DeepSeek V4 Flash", 28.7), ("Kimi K3", 0.2)]:
    md = next(x for x in models if x["name"] == name)
    r = md["monthly"] / mx * 100
    print(f"  relative {name}: {r:.1f}% (spec ~{exp}%)")
    assert abs(r - exp) < 0.6

# 5-hour & weekly ranges per spec
fives = sorted(m["fiveHour"] for m in models)
weeks = sorted(m["weekly"] for m in models)
print(f"  5h range: {fives[0]}..{fives[-1]}  (Kimi K3 110 .. Muse 45300 per table)")
print(f"  wk range: {weeks[0]}..{weeks[-1]}  (spec 250..113300)")
assert fives[0] == 110 and fives[-1] == 45300 and weeks[0] == 250 and weeks[-1] == 113300

# family grouping: 11 families, with Muse highest monthly
families = {}
for md in models:
    families.setdefault(md["family"], []).append(md["name"])
print(f"\n--- families ({len(families)}) ---")
for f in sorted(families):
    print(f"  {f}: {', '.join(families[f])}")
assert len(families) == 11
assert max(models, key=lambda x: x["monthly"])["name"] == "Muse Spark 1.3 Contributor"

# ---- 4. node --check on the inline script ----
scripts = re.findall(r"<script>(.*?)</script>", src, re.S)
main = scripts[-1]  # the IIFE
with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False, encoding="utf-8") as f:
    f.write(main); tmp = f.name
r = subprocess.run(["node", "--check", tmp], capture_output=True, text=True)
os.unlink(tmp)
if r.returncode != 0:
    errs.append("node --check failed:\n" + r.stderr)
else:
    print("\nnode --check: inline script syntax OK")

if errs:
    print("\nFAILURES:\n" + "\n".join(errs)); sys.exit(1)
print("\nALL CHECKS PASSED")
