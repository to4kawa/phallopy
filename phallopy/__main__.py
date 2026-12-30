"""CLI: python -m phallopy [--duration 160] [--dt 0.05] [--csv out.csv]"""
import argparse
import csv
import json
from pathlib import Path

from .model import Params, params_dict, simulate, summary


def main() -> None:
    ap = argparse.ArgumentParser(description="PhalloPy toy simulation")
    ap.add_argument("--duration", type=float, default=160.0)
    ap.add_argument("--dt", type=float, default=0.05)
    ap.add_argument("--csv", default=None, help="write samples to CSV")
    ap.add_argument("--json", default=None, help="write summary JSON")
    args = ap.parse_args()
    p = Params()
    rows = simulate(p, args.duration, args.dt)
    sm = summary(rows)
    print(json.dumps({"params": params_dict(p), "summary": sm}, indent=2, ensure_ascii=False))
    if args.csv:
        path = Path(args.csv)
        path.parent.mkdir(parents=True, exist_ok=True)
        with path.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
    if args.json:
        path = Path(args.json)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({"params": params_dict(p), "summary": sm}, indent=2),
                        encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
