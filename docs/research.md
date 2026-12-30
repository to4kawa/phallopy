# Research notes — what is real and what is a toy

Date: 2026-12-30

## 1. The tweet

- Source joke: [@FlatinumSwallow — おちんちん物理 / PhalloPy](https://x.com/FlatinumSwallow/status/2138062289148469608)
  ("数理モデルの構築に先立ち、キービジュアルが完成しました … 論文なし、実装なし!!")
- Quoted prior art: [@ru__ru__ru__ru — NatuPy](https://x.com/ru__ru__ru__ru/status/2137861112007639503)
  → [github.com/mino-minomushi/NatuPy](https://github.com/mino-minomushi/NatuPy)
  (MIT, Python stdlib only, ~1 ms/frame reduced model from finite-deformation
  FEM, paper PDF, "compared with FEM, **not with measurements on people**",
  "not for medical decisions").

This repository takes the joke premise and makes an honest toy:
**a small literature-backed model + an interactive demo**, clearly marked as
unvalidated.

## 2. Real literature used for calibration

| Topic | Source | Numbers used / noted |
|---|---|---|
| Emission/erection hemodynamics model | *Hemodynamic mechanisms of penile erection* (IEEE Trans Biomed Eng, 2000) [doi:10.1109/10.827292](https://doi.org/10.1109/10.827292) | pressure build-up depends on arterial inflow vs venous drainage; flow continues during erection; rigidity can fail while volume increases |
| Analog model of veno-occlusion | *Assessment and modeling of the physical components of human corporovenous function* (Am J Physiol, 1995) [doi:10.1152/ajpheart.1995.269.6.H2109](https://doi.org/10.1152/ajpheart.1995.269.6.H2109) | two-phase pressure-flow; subtunical venular resistance; cavernosal/tunical compliance |
| Erection model-based analysis | *Erection Mechanism of the Penis: A Model Based Analysis* (J Urol, 2002) [doi:10.1016/s0022-5347(05)64249-8](https://doi.org/10.1016/s0022-5347(05)64249-8) | lumped corporeal pressure / venous flow limitation |
| Lumped-parameter model + imaging | *A novel method for hemodynamic analysis of penile erection* (Int J Impot Res, 2020) [doi:10.1038/s41443-020-00362-y](https://doi.org/10.1038/s41443-020-00362-y) | patient-specific LPM; ICP predicted with ~3 mmHg mean error; size change ~15% error |
| Biomechanics review | *Biomechanics of male erectile function* (2007) [PMC2396202](https://pmc.ncbi.nlm.nih.gov/articles/PMC2396202/) | buckling force formula (2.2); volume ratio `V/VF` vs ΔP and `X` (2.3); veno-occlusion via venule stretching (6.1–6.5); expandability `X = 0.04–0.17 mmHg⁻¹`, distensibility `VE/VF = 1.7–5.0` |
| Tissue properties | *Engineering analysis of penile hemodynamic and structural-dynamic relationships* (1998) [PubMed 9542686](https://pubmed.ncbi.nlm.nih.gov/9542686/) | `X = 0.04–0.17 mmHg⁻¹`, `VE/VF = 1.7–5.0` |
| Real-time MRI morphometry | Soh (2012) *Transl Androl Urol* [HTML](https://tau.amegroups.org/article/view/213/html); J Urol 2011 [doi:10.1016/j.juro.2011.02.2554](https://doi.org/10.1016/j.juro.2011.02.2554) | time to complete erection 110–120 s; volume change 28–35 mL; max rate 0.5–0.8 mL/s (5 complete responders) |
| Morphometry review (measurement methods) | *Penile Erection Morphometry: The Need for a Novel Approach* (World J Mens Health, 2024) [doi:10.5534/wjmh.230179](https://wjmh.org/search.php?code=2074WJMH&id=10.5534%2Fwjmh.230179&vmode=FT&where=aview) | continuous length/circumference/curvature/rigidity measurement; Rigiscan etc. |
| 2D finite-element model | Gefen et al. (2002) | tissue stress model, elastic modulus/Poisson ratio assumptions; 100 → 35% volume ratio assumption |

## 3. What is NOT measured / is toy

- **Elevation angle over time** (仰角 θ(t)): no directly comparable human
  angle time series was used. The literature measures pressure, volume,
  circumference, rigidity/buckling and curvature — not an erection-angle ODE.
  Our `θ` is a first-order lag toward a smooth step function of stretch.
- **Geometry of the root hinge**: no gravity/ligament moment balance is
  calibrated. The angle curve is meant for cartoon clarity, not prediction.
- **Volume scale**: we picked `VF = 25 mL`, `VE/VF = 2.3` so ΔV = 32.5 mL
  matches the MRI ΔV range 28–35 mL. The absolute flaccid volume is a toy
  choice.
- **Arterial inflow**: constant 0.33 mL/s gives a 90% fill time around
  100 s; real inflow is pulsatile and pressure-dependent.
- **No validation** against people, FEM, or clinical data. No medical claims.

## 4. Why the P–V curve looks like this

`V/VF = 1 + (D − 1)(1 − exp(−X·ΔP))` is the shape implied by the review's
volume-ratio relation (eq. 2.3) with distensibility `D = VE/VF` and
expandability `X`: volume approaches `VE` asymptotically as pressure rises.
Inverting gives `ΔP = −(1/X)·ln(1 − s)` with `s = (V − VF)/(VE − VF)`.

Veno-occlusion is represented as outflow resistance rising with stretch,
`R_out(s) = R0 · (1 + gain · s²)`, so outflow persists but shrinks as the
corpus expands — qualitatively in line with the 1995/2000/2007 analyses.

## 5. References (links)

- NatuPy: https://github.com/mino-minomushi/NatuPy
- Udelson review: https://pmc.ncbi.nlm.nih.gov/articles/PMC2396202/
- 2000 hemodynamics: https://doi.org/10.1109/10.827292
- 2002 model analysis: https://doi.org/10.1016/s0022-5347(05)64249-8
- 2020 lumped model: https://doi.org/10.1038/s41443-020-00362-y
- 2012 MRI: https://tau.amegroups.org/article/view/213/html
- 2024 morphometry review: https://wjmh.org/search.php?code=2074WJMH&id=10.5534%2Fwjmh.230179&vmode=FT&where=aview
- 1995 veno-occlusive function: https://doi.org/10.1152/ajpheart.1995.269.6.H2109
