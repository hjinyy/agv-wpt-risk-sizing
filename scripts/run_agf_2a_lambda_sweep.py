from __future__ import annotations

import copy
import hashlib
import json
import os
import sys
import uuid
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
import yaml

from scripts.run_pilot_policies import POLICY_FACTORIES
from scripts.run_pilot_variability import _generator
from scripts.run_sizing_swhw import _rho
from src.sim.engine import DESEngine

SEEDS = (10007, 10008, 10009)
ARRIVAL_RATES = (50.0, 55.0, 60.0)
RUN_CASES = ((1, "C1"), (1, "C3"), (1, "C4-Risk-0.05"), (2, "C3"))
PROFILE = "agf_2a"
OUTPUT_NAME = "smoke_sweep_lambda"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def atomic_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_name(f"{path.name}.{os.getpid()}.{uuid.uuid4().hex}.tmp")
    temp.write_text(json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    temp.replace(path)


def main() -> int:
    config_path = ROOT / "configs/agf_2a/base.yaml"
    base_template = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    result_root = ROOT / "results/final_50seed_agf_2a"
    output = result_root / OUTPUT_NAME
    if output.exists():
        raise SystemExit(f"refusing to overwrite existing lambda-sweep output: {output}")
    if not result_root.is_dir():
        raise SystemExit(f"AGF result root does not exist: {result_root}")

    output.mkdir(parents=True, exist_ok=False)
    attempts_dir = output / "attempts"
    parts_dir = output / "raw/parts"
    attempts_dir.mkdir()
    parts_dir.mkdir(parents=True)
    source_paths = [
        config_path,
        ROOT / "data/wpt_table_agf_2a.csv",
        ROOT / "scripts/run_agf_2a_lambda_sweep.py",
        ROOT / "scripts/run_pilot_policies.py",
        ROOT / "scripts/run_pilot_variability.py",
        ROOT / "scripts/run_sizing_swhw.py",
        ROOT / "src/models/entities.py",
        ROOT / "src/models/scenario.py",
        ROOT / "src/models/wpt.py",
        ROOT / "src/policies/c4_risk.py",
        ROOT / "src/sim/engine.py",
    ]
    manifest = {
        "profile": PROFILE,
        "status": "RUNNING",
        "seed_provenance": {
            "seeds": list(SEEDS),
            "explicitly_reused_for_user_requested_lambda_calibration": True,
            "previous_smoke_paths_preserved": [
                "results/final_50seed_agf_2a/smoke_test/",
                "results/final_50seed_agf_2a/smoke_test_lambda40/",
            ],
        },
        "arrival_rates_per_hour": list(ARRIVAL_RATES),
        "alignment_regime": "moderate",
        "wpt_mode": "variable_noisy",
        "nominal_power_kw": 3.0,
        "run_cases": [{"num_pads": pads, "policy": policy} for pads, policy in RUN_CASES],
        "expected_rows": len(SEEDS) * len(ARRIVAL_RATES) * len(RUN_CASES),
        "completed_rows": 0,
        "source_sha256": {str(path.relative_to(ROOT)): sha256(path) for path in source_paths},
    }
    atomic_json(output / "manifest.json", manifest)
    raw_rows = []
    try:
        for rate in ARRIVAL_RATES:
            base = copy.deepcopy(base_template)
            base["workload"]["arrival_rate_per_hour"] = rate
            for seed in SEEDS:
                scenario = _generator(base, seed, "moderate", True).generate(10000)
                for pads, policy_name in RUN_CASES:
                    case = copy.deepcopy(base)
                    case["wpt"]["num_pads"] = pads
                    rho_mean, rho_eff = _rho(case)
                    key = f"lambda_{int(rate)}_seed_{seed}_pads_{pads}_{policy_name.replace('-', '_')}"
                    attempt_path = attempts_dir / f"{key}.json"
                    part_path = parts_dir / f"{key}.json"
                    atomic_json(attempt_path, {
                        "profile": PROFILE, "arrival_rate_per_hour": rate, "seed": seed,
                        "num_pads": pads, "policy": policy_name, "status": "STARTED",
                    })
                    try:
                        policy = POLICY_FACTORIES[policy_name](case)
                        result = DESEngine(case).run(policy, scenario)
                        energy_error = float(result.energy_balance_error_kwh)
                        utilization = float(result.pad_utilization)
                        if not abs(energy_error) < 1e-6:
                            raise AssertionError(f"energy balance failure: {energy_error}")
                        if not 0.0 <= utilization <= 1.0:
                            raise AssertionError(f"pad utilization out of range: {utilization}")
                        row = {
                            "profile": PROFILE,
                            "arrival_rate_per_hour": rate,
                            "seed": seed,
                            "alignment_regime": "moderate",
                            "wpt_mode": "variable_noisy",
                            "nominal_power_kw": 3.0,
                            "num_pads": pads,
                            "policy": policy_name,
                            "rho_mean": rho_mean,
                            "rho_eff": rho_eff,
                            **{name: getattr(result, name) for name in result.__dataclass_fields__},
                        }
                        atomic_json(part_path, row)
                        raw_rows.append(row)
                        atomic_json(attempt_path, {
                            "profile": PROFILE, "arrival_rate_per_hour": rate, "seed": seed,
                            "num_pads": pads, "policy": policy_name, "status": "COMPLETED",
                            "energy_balance_error_kwh": energy_error,
                            "pad_utilization": utilization,
                        })
                        manifest["completed_rows"] = len(raw_rows)
                        atomic_json(output / "manifest.json", manifest)
                    except BaseException as exc:
                        atomic_json(attempt_path, {
                            "profile": PROFILE, "arrival_rate_per_hour": rate, "seed": seed,
                            "num_pads": pads, "policy": policy_name,
                            "status": "FAILED_CONSUMPTION_UNCERTAIN", "error": repr(exc),
                        })
                        manifest["status"] = "FAILED_CONSUMPTION_UNCERTAIN"
                        manifest["failure"] = {"run_key": key, "error": repr(exc)}
                        atomic_json(output / "manifest.json", manifest)
                        raise

        raw = pd.DataFrame(raw_rows)
        summary = (
            raw.groupby(["arrival_rate_per_hour", "num_pads", "policy"], sort=True)
            .agg(
                n=("seed", "nunique"),
                completion_rate_mean=("completion_rate", "mean"),
                completion_rate_sd=("completion_rate", "std"),
                rho_mean=("rho_mean", "first"),
                rho_eff=("rho_eff", "first"),
                terminal_soc_mean=("mean_terminal_soc", "mean"),
                min_soc_mean=("min_soc", "mean"),
            )
            .reset_index()
        )
        raw.to_csv(output / "raw.csv", index=False)
        summary.to_csv(output / "summary.csv", index=False)
        attempt_states = Counter(json.loads(path.read_text(encoding="utf-8"))["status"]
                                 for path in attempts_dir.glob("*.json"))
        manifest.update({
            "status": "COMPLETED",
            "completed_rows": len(raw),
            "attempt_status_counts": dict(attempt_states),
            "raw_sha256": sha256(output / "raw.csv"),
            "summary_sha256": sha256(output / "summary.csv"),
        })
        atomic_json(output / "manifest.json", manifest)
        print(json.dumps({
            "status": manifest["status"],
            "output_directory": str(output.relative_to(ROOT)),
            "completed_rows": len(raw),
            "summary": summary.to_dict(orient="records"),
        }, indent=2))
        return 0
    except BaseException:
        raise


if __name__ == "__main__":
    raise SystemExit(main())
