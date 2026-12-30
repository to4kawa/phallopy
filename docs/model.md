# Toy model equations

State variables:
- `V` — corpus volume (mL)
- `θ` — elevation angle from horizontal (degrees)
- `t` — time (s)

Parameters:
- `VF` — flaccid volume (default 25 mL)
- `D = VE/VF` — distensibility (default 2.3; `VE = D·VF`)
- `X` — expandability (default 0.08 mmHg⁻¹)
- `Qin` — arterial inflow (default 0.33 mL/s)
- `R0` — flaccid venous outflow resistance (default 18 mmHg·s/mL)
- `G` — occlusion gain (default 45)
- `Pv` — venous pressure (default 10 mmHg)
- `P0` — flaccid pressure (default 10 mmHg)

## Stretch

```
s = clamp((V - VF) / (VE - VF), 0, 0.995)
```

## Pressure–volume

```
P(V) = P0 - ln(1 - s) / X
```

## Flows

```
Qout(V) = max(0, P(V) - Pv) / (R0 * (1 + G * s²))
dV/dt   = Qin - Qout(V)
```

## Elevation angle

```
θ_target(s) = θ_flaccid + (θ_erect - θ_flaccid) * normalized_sigmoid(s)
dθ/dt       = (θ_target(s) - θ) / τ
```

with `θ_flaccid = -55°`, `θ_erect = +20°`, midpoint 0.35, width 0.12,
`τ = 8 s`. This angle law is **not** derived from a moment balance; it is a
toy curve whose only job is to rise smoothly as the tissue fills and stiffens.

## Numerics

Explicit Euler with `dt = 0.05 s` in the Python reference; the HTML demo uses
the same equations and integrates per animation frame at the chosen speed
multiplier. The default run is deterministic.
