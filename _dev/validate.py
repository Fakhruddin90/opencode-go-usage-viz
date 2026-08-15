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
    ("Grok 4.5", 120, 300, 600), ("GLM-5.3", 220, 540, 1080),
    ("GLM-5.2", 880, 2150, 4300), ("GLM-5.1", 880, 2150, 4300),
    ("GPT 5.6 Luna", 2050, 5100, 10250), ("Kimi K3", 110, 250, 490),
    ("Kimi K2.7 Code", 1350, 3380, 6750), ("Kimi K2.6", 1150, 2880, 5750),
    ("MiMo-V2.5", 30100, 75200, 150400), ("MiMo-V2.5-Pro", 3250, 8150, 16300),
    ("MiniMax M3", 3200, 8000, 16000), ("MiniMax M2.7", 3400, 8500, 17000),
    ("Qwen3.8 Max", 160, 400, 810), ("Qwen3.7 Max", 340, 840, 1690),
    ("Qwen3.7 Plus", 4300, 10800, 21600), ("Qwen3.6 Plus", 3300, 8200, 16300),
    ("DeepSeek V4 Pro", 3450, 8550, 17150), ("DeepSeek V4 Flash", 31650, 79050, 158150),
    ("Hy3", 4300, 10750, 21500),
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
print("\n--- stats (monthly, all 19 models) ---")
print(f"  min={mn}  median={med}  max={mx}  mean={round(mean)}")
assert mn == 490 and mx == 158150 and med == 10250, "stats mismatch"

flash = next(x for x in models if x["name"] == "DeepSeek V4 Flash")
grok = next(x for x in models if x["name"] == "Grok 4.5")
ratio = flash["monthly"] / grok["monthly"]
print(f"  Flash/Grok monthly ratio = {ratio:.1f}x (spec: 263.6x)")
assert abs(ratio - 263.583) < 0.01

for name, exp in [("MiMo-V2.5", 95.1), ("MiniMax M2.7", 10.7), ("Kimi K3", 0.3)]:
    md = next(x for x in models if x["name"] == name)
    r = md["monthly"] / mx * 100
    print(f"  relative {name}: {r:.1f}% (spec ~{exp}%)")
    assert abs(r - exp) < 0.6

# 5-hour & weekly ranges per spec
fives = sorted(m["fiveHour"] for m in models)
weeks = sorted(m["weekly"] for m in models)
print(f"  5h range: {fives[0]}..{fives[-1]}  (Kimi K3 110 .. Flash 31650 per table)")
print(f"  wk range: {weeks[0]}..{weeks[-1]}  (spec 250..79050)")
assert fives[0] == 110 and fives[-1] == 31650 and weeks[0] == 250 and weeks[-1] == 79050

# family grouping: 9 families, DeepSeek best = Flash
families = {}
for md in models:
    families.setdefault(md["family"], []).append(md["name"])
print(f"\n--- families ({len(families)}) ---")
for f in sorted(families):
    print(f"  {f}: {', '.join(families[f])}")
assert len(families) == 9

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
