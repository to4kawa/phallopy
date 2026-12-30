"""Toy lumped model: arterial inflow, veno-occlusive leak, pressure-volume
curve after Udelson's distensibility / expandability form, and a first-order
lag for the elevation angle.

Everything here is a toy calibrated only to order-of-magnitude literature
values. See docs/research.md for sources and limits.
"""
from dataclasses import asdict, dataclass
import math
from typing import Dict, List


@dataclass
class Params:
    # Volume scale: flaccid 25 mL x distensibility 2.3 -> erect 57.5 mL
    # (delta V = 32.5 mL sits inside the MRI range 28-35 mL).
    volume_flaccid_ml: float = 25.0
    distensibility: float = 2.3          # VE / VF (lit. 1.7-5.0)
    expandability_per_mmhg: float = 0.08  # X (lit. 0.04-0.17 mmHg^-1)

    pressure_flaccid_mmhg: float = 10.0
    pressure_venous_mmhg: float = 10.0
    arterial_inflow_ml_s: float = 0.33
    leak_resistance_flaccid: float = 18.0  # mmHg * s / mL
    occlusion_gain: float = 45.0

    # Elevation angle from horizontal (degrees): flaccid hangs, erect points up.
    angle_flaccid_deg: float = -55.0
    angle_erect_deg: float = 20.0
    angle_tau_s: float = 8.0
    angle_midpoint: float = 0.35
    angle_width: float = 0.12

    def __post_init__(self) -> None:
        if self.volume_flaccid_ml <= 0:
            raise ValueError("volume_flaccid_ml must be > 0")
        if self.distensibility <= 1.0:
            raise ValueError("distensibility must be > 1")
        if self.expandability_per_mmhg <= 0:
            raise ValueError("expandability_per_mmhg must be > 0")
        if self.arterial_inflow_ml_s < 0:
            raise ValueError("arterial_inflow_ml_s must be >= 0")
        if self.leak_resistance_flaccid <= 0:
            raise ValueError("leak_resistance_flaccid must be > 0")
        if self.occlusion_gain < 0:
            raise ValueError("occlusion_gain must be >= 0")
        if self.angle_tau_s <= 0:
            raise ValueError("angle_tau_s must be > 0")
        if self.angle_width <= 0:
            raise ValueError("angle_width must be > 0")

    @property
    def volume_erect_ml(self) -> float:
        return self.volume_flaccid_ml * self.distensibility

    def stretch(self, volume_ml: float) -> float:
        ve = self.volume_erect_ml
        s = (volume_ml - self.volume_flaccid_ml) / (ve - self.volume_flaccid_ml)
        return max(0.0, min(0.995, s))

    def pressure_mmhg(self, volume_ml: float) -> float:
        s = self.stretch(volume_ml)
        # Inverted Udelson-style curve: s = 1 - exp(-X * dP)
        return self.pressure_flaccid_mmhg - math.log(1.0 - s) / self.expandability_per_mmhg

    def outflow_resistance(self, volume_ml: float) -> float:
        s = self.stretch(volume_ml)
        return self.leak_resistance_flaccid * (1.0 + self.occlusion_gain * s * s)

    def outflow_ml_s(self, volume_ml: float) -> float:
        p = self.pressure_mmhg(volume_ml)
        return max(0.0, p - self.pressure_venous_mmhg) / self.outflow_resistance(volume_ml)

    def angle_target_deg(self, stretch: float) -> float:
        def sig(x: float) -> float:
            return 1.0 / (1.0 + math.exp(-(x - self.angle_midpoint) / self.angle_width))

        lo, hi = sig(0.0), sig(0.995)
        frac = (sig(max(0.0, min(0.995, stretch))) - lo) / (hi - lo)
        frac = max(0.0, min(1.0, frac))
        return self.angle_flaccid_deg + (self.angle_erect_deg - self.angle_flaccid_deg) * frac


def simulate(params: Params | None = None, duration_s: float = 160.0,
             dt_s: float = 0.05, initial_angle_deg: float | None = None) -> List[Dict[str, float]]:
    """Integrate the toy system and return one sample dict per dt."""
    p = params or Params()
    if dt_s <= 0 or duration_s <= 0:
        raise ValueError("duration_s and dt_s must be > 0")
    v = p.volume_flaccid_ml
    theta = p.angle_flaccid_deg if initial_angle_deg is None else initial_angle_deg
    steps = int(round(duration_s / dt_s))
    rows: List[Dict[str, float]] = []
    for i in range(steps + 1):
        t = i * dt_s
        s = p.stretch(v)
        pres = p.pressure_mmhg(v)
        qout = p.outflow_ml_s(v)
        theta_target = p.angle_target_deg(s)
        # record, then advance
        rows.append({
            "t_s": round(t, 4),
            "volume_ml": v,
            "stretch": s,
            "pressure_mmhg": pres,
            "outflow_ml_s": qout,
            "inflow_ml_s": p.arterial_inflow_ml_s,
            "rigidity": s,
            "angle_deg": theta,
            "angle_target_deg": theta_target,
        })
        dv = (p.arterial_inflow_ml_s - qout) * dt_s
        v = max(p.volume_flaccid_ml, min(p.volume_erect_ml * 0.9999, v + dv))
        theta += (theta_target - theta) * dt_s / p.angle_tau_s
    return rows


def _crossing_time(rows: List[Dict[str, float]], key: str, level: float):
    for row in rows:
        if row[key] >= level:
            return row["t_s"]
    return None


def summary(rows: List[Dict[str, float]]) -> Dict[str, object]:
    if not rows:
        raise ValueError("rows must not be empty")
    first, last = rows[0], rows[-1]
    peak_volume = max(r["volume_ml"] for r in rows)
    return {
        "duration_s": last["t_s"],
        "volume_start_ml": first["volume_ml"],
        "volume_end_ml": last["volume_ml"],
        "volume_peak_ml": peak_volume,
        "delta_volume_peak_ml": peak_volume - first["volume_ml"],
        "pressure_end_mmhg": last["pressure_mmhg"],
        "angle_start_deg": first["angle_deg"],
        "angle_end_deg": last["angle_deg"],
        "t_volume_50_s": _crossing_time(rows, "stretch", 0.5),
        "t_volume_90_s": _crossing_time(rows, "stretch", 0.9),
        "t_angle_0_s": _crossing_time(rows, "angle_deg", 0.0),
    }


def params_dict(p: Params | None = None) -> Dict[str, float]:
    return asdict(p or Params())
