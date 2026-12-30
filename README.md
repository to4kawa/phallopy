# PhalloPy

**おちんちん物理 — 「立ち上がる力を、科学する。」**

A parody-physics toy model of volume expansion and elevation angle over time.
Inspired by the satirical `PhalloPy` post
([@FlatinumSwallow](https://x.com/FlatinumSwallow/status/2138062289148469608):
"論文なし、実装なし!!") and the real `NatuPy` project
([mino-minomushi/NatuPy](https://github.com/mino-minomushi/NatuPy), MIT).

> **Disclaimer**: Adult-oriented parody / educational toy. **Not medical
> advice, not a medical device, not a claim about any individual.** The
> literature sources are real, but the elevation-angle part is an unvalidated
> toy. See [docs/research.md](docs/research.md) for what is measured and what
> is made up.

## What's inside

- `phallopy/` — pure Python 3.9+ standard library, zero dependencies
  - arterial inflow + pressure-driven venous outflow
  - veno-occlusive outflow resistance that rises with stretch
  - Udelson-style pressure–volume curve using **distensibility** `VE/VF` and
    **expandability** `X` (mmHg^-1)
  - first-order elevation-angle lag from flaccid to erect
- `demo/index.html` — interactive canvas toy (sliders for `X`, `VE/VF`,
  inflow, occlusion gain; live volume / pressure / angle charts). Open it
  directly in a browser, no build needed.
- `docs/research.md` — the real literature this toy stands on (MRI volume/time
  numbers, hemodynamic lumped models, biomechanics review, DOIs)
- `docs/model.md` — equations and parameter ranges
- `tests/` — unittest checks (monotonicity, determinism, plausible ranges)

## Quick start

```powershell
python -m unittest discover -s tests -v
python -m phallopy --duration 160 --csv out/samples.csv --json out/summary.json
# interactive toy:
start demo/index.html
```

Python usage:

```python
from phallopy import Params, simulate, summary

rows = simulate(Params(), duration_s=160, dt_s=0.05)
print(summary(rows))
```

## Default parameters (toy, order-of-magnitude only)

| Parameter | Default | Literature hint |
|---|---|---|
| Flaccid volume `VF` | 25 mL | scale choice (so ΔV ≈ 32 mL) |
| Distensibility `VE/VF` | 2.3 | 1.7–5.0 (Udelson) |
| Expandability `X` | 0.08 mmHg⁻¹ | 0.04–0.17 mmHg⁻¹ (Udelson) |
| Arterial inflow | 0.33 mL/s | MRI max net rate 0.5–0.8 mL/s; time to full 110–120 s |
| Angle flaccid → erect | −55° → +20° | **toy** (no direct human time series used) |

## License

MIT — see [LICENSE](LICENSE). Credits and attribution in [NOTICE.md](NOTICE.md).
