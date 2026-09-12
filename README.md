# OpenCode Go — Model Usage Limits

Interactive single-page visualization of the OpenCode Go model usage-limit table — estimated requests by model across 5-hour, weekly, and monthly limits.

**Live:** https://fakhruddin90.github.io/opencode-go-usage-viz/

## Features

- **Main chart** — horizontal bars with a Linear/Log scale toggle (logarithmic is the default so small models stay visible)
- **Period switching** — 5 HOURS / WEEKLY / MONTHLY with animated transitions
- **5-Hour vs Weekly vs Monthly** — grouped comparison chart, sortable by any capacity or name, scrollable
- **Relative capacity** — each model as a % of the top monthly capacity (Muse Spark 1.3 Contributor)
- **Distribution** — log-scale strip plot with min / P25 / median / mean / P75 / max for the selected period
- **Model families** — highest-capacity model per family (DeepSeek, Qwen, GLM, Kimi, MiniMax, MiMo, LongCat, Muse, Grok, GPT, Hy)
- **Compare models** — pick two models and any period to see proportional bars and the × ratio (e.g. Muse Spark 1.3 Contributor provides 462.4× more than Kimi K3 monthly)
- **Rankings** — top-capacity lists for 5-hour, weekly, and monthly
- **Search, filter chips, click-to-focus, reset, and a sortable table view** (GRAPH/TABLE toggle)

## Stack

A single `index.html` — HTML5 + CSS3 + vanilla JavaScript + [Apache ECharts](https://echarts.apache.org/) from CDN. No build system, no backend, no dependencies to install.

## Data

All model data lives in the `MODELS` array at the top of the `DATA` section in `index.html` — add or update models there and the whole page adapts.

Values are **estimated request capacities** published for comparison (OpenCode Go usage limits are based on usage value, and request counts vary with token usage). The current 27-model snapshot was verified against the [OpenCode Go documentation](https://opencode.ai/docs/go/) on 2026-09-12. Allowances: $12 / 5 hours, $30 / week, $60 / month.

## Development

Validation and QA scripts are in `_dev/`:

- `validate.py` — cross-checks every model value in `index.html` against the spec table and validates calculations
- `qa.js` — Playwright-driven browser QA suite (35 interaction checks, zero console errors)
- `probe3.py` — pixel-level verification that every bar renders at its correct position and length

Run the page by opening `index.html` directly in a browser.
