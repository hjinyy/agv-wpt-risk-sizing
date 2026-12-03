from __future__ import annotations

import copy
import hashlib
import json
import os
import sys
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
import yaml

from scripts.run_pilot_variability import _generator
from scripts.run_pilot_policies import POLICY_FACTORIES
from scripts.run_sizing_swhw import _rho
from src.sim.engine import DESEngine

SEEDS = (10007, 10008, 10009)
PADS = (1, 2)
POLICIES = ("C1", "C3", "C4-Risk-0.05")
RUN_CASES = tuple((1, policy) for policy in POLICIES) + ((2, "C3"),)
PROFILE = "agf_2a"
SMOKE_ROOT_NAME = "smoke_test_lambda60"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def atomic_json(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f"{path.name}.{os.getpid()}.{uuid.uuid4().hex}.tmp")
    tmp.write_text(json.dumps(payload, indent=2, sort_keys=True, allow_nan=False) + "\n", encoding="utf-8")
    tmp.replace(path)


def main() -> int:
    base_path = ROOT / "configs/agf_2a/base.yaml"
    base = yaml.safe_load(base_path.read_text(encoding="utf-8"))
    result_root = ROOT / "results/final_50seed_agf_2a"
    smoke_root = result_root / SMOKE_ROOT_NAME
    if smoke_root.exists():
        raise SystemExit(f"refusing to overwrite existing smoke output: {smoke_root}")
    if result_root.exists():
        extra = sorted(item.name for item in result_root.iterdir() if item.name not in {"pilots", "smoke_test"})
        if extra:
            raise SystemExit(f"refusing to write into AGF output root with existing non-pilot entries: {extra}")
    smoke_root.mkdir(parents=True, exist_ok=False)
    attempts = smoke_root / "attempts"
    parts = smoke_root / "raw/parts"
    attempts.mkdir()
    parts.mkdir(parents=True)

    raw_rows = []
    rho_by_pad = {}
    for seed in SEEDS:
        scenario = _generator(base, seed, "moderate", True).generate(10000)
        for pads, policy_name in RUN_CASES:
            case = copy.deepcopy(base)
            case["wpt"]["num_pads"] = pads
            rho_mean, rho_eff = _rho(case)
            rho_by_pad[pads] = {"rho_mean": rho_mean, "rho_eff": rho_eff}
            key = f"seed_{seed}_pads_{pads}_{policy_name.replace('-', '_')}"
            attempt_path = attempts / f"{key}.json"
            part_path = parts / f"{key}.json"
            atomic_json(attempt_path, {"seed": seed, "pads": pads, "policy": policy_name,
                                       "status": "STARTED", "profile": PROFILE})
            try:
                policy = POLICY_FACTORIES[policy_name](case)
                result = DESEngine(case).run(policy, scenario)
                energy_error = float(result.energy_balance_error_kwh)
                utilization = float(result.pad_utilization)
                if not abs(energy_error) < 1e-6:
                    raise AssertionError(f"energy balance failure: {energy_error}")
                if not 0.0 <= utilization <= 1.0:
                    raise AssertionError(f"pad utilization out of range: {utilization}")
                row = {"profile": PROFILE, "seed": seed, "alignment_regime": "moderate",
                       "num_pads": pads, "nominal_power_kw": 3.0, "policy": policy_name,
                       "rho_mean": rho_mean, "rho_eff": rho_eff,
                       **{name: getattr(result, name) for name in result.__dataclass_fields__}}
                atomic_json(part_path, row)
                raw_rows.append(row)
                atomic_json(attempt_path, {"seed": seed, "pads": pads, "policy": policy_name,
                                           "status": "COMPLETED", "profile": PROFILE,
                                           "energy_balance_error_kwh": energy_error,
                                           "pad_utilization": utilization})
            except BaseException as exc:
                atomic_json(attempt_path, {"seed": seed, "pads": pads, "policy": policy_name,
                                           "status": "FAILED_CONSUMPTION_UNCERTAIN", "profile": PROFILE,
                                           "error": repr(exc)})
                raise

    raw = pd.DataFrame(raw_rows)
    summary = (raw.groupby(["num_pads", "policy"], sort=True)
               .agg(n=("seed", "nunique"), completion_rate_mean=("completion_rate", "mean"),
                    completion_rate_sd=("completion_rate", "std"), pad_utilization_mean=("pad_utilization", "mean"),
                    min_soc_mean=("min_soc", "mean"), terminal_soc_mean=("mean_terminal_soc", "mean"),
                    rho_mean=("rho_mean", "first"), rho_eff=("rho_eff", "first"))
               .reset_index())
    raw.to_csv(smoke_root / "raw.csv", index=False)
    summary.to_csv(smoke_root / "summary.csv", index=False)

    one_pad = summary[summary.num_pads == 1]
    two_pad_c3 = summary[(summary.num_pads == 2) & (summary.policy == "C3")]
    gate_one = bool(len(one_pad) == len(POLICIES) and (one_pad.n == len(SEEDS)).all()
                    and one_pad.completion_rate_mean.between(0.55, 0.85).all())
    gate_two = bool(len(two_pad_c3) == 1 and two_pad_c3.n.iloc[0] == len(SEEDS)
                    and two_pad_c3.completion_rate_mean.iloc[0] >= 0.90)
    gate_two_target95 = bool(len(two_pad_c3) == 1 and two_pad_c3.completion_rate_mean.iloc[0] >= 0.95)
    passed = len(raw) == len(SEEDS) * len(RUN_CASES) and gate_one and gate_two
    source_paths = [base_path, ROOT / "configs/agf_2a/exp1_variability.yaml",
                    ROOT / "configs/agf_2a/exp2_risk_policies.yaml",
                    ROOT / "configs/agf_2a/exp3_sizing_swhw.yaml",
                    ROOT / "data/wpt_table_agf_2a.csv", ROOT / "src/models/entities.py",
                    ROOT / "src/models/scenario.py", ROOT / "src/models/wpt.py",
                    ROOT / "src/policies/c4_risk.py", ROOT / "src/sim/engine.py",
                    ROOT / "scripts/profile_paths.py", ROOT / "scripts/run_pilot_policies.py",
                    ROOT / "scripts/run_sizing_swhw.py", ROOT / "scripts/run_agf_2a_smoke.py"]
    manifest = {
        "profile": PROFILE, "status": "SANITY_PASS" if passed else "SANITY_FAILED",
        "seeds": list(SEEDS), "pad_counts": list(PADS), "policies": list(POLICIES),
        "run_cases": [{"num_pads": pads, "policy": policy} for pads, policy in RUN_CASES],
        "alignment_regime": "moderate", "nominal_power_kw": 3.0,
        "arrival_rate_per_hour": float(base["workload"]["arrival_rate_per_hour"]),
        "smoke_output_directory": str(smoke_root.relative_to(ROOT)),
        "expected_rows": len(SEEDS) * len(RUN_CASES), "actual_rows": len(raw),
        "same_seed_scenario_reused_across_pads_and_policies": True,
        "seed_block_reused_from_prior_domain_run": True,
        "sanity_gate": {"one_pad_completion_55_to_85_percent_all_three_policies": gate_one,
                        "two_pad_C3_completion_at_least_90_percent": gate_two,
                        "two_pad_C3_target_95_percent": gate_two_target95,
                        "rho_by_pad": rho_by_pad},
        "source_sha256": {str(p.relative_to(ROOT)): sha256(p) for p in source_paths},
        "raw_sha256": sha256(smoke_root / "raw.csv"),
        "summary_sha256": sha256(smoke_root / "summary.csv"),
        "expected_per_run_checks": {"abs_energy_balance_error_kwh_lt": 1e-6,
                                    "pad_utilization_range": [0.0, 1.0]},
    }
    atomic_json(smoke_root / "manifest.json", manifest)
    print(json.dumps({"status": manifest["status"], "rows": len(raw),
                      "summary": summary.to_dict(orient="records"),
                      "rho_by_pad": rho_by_pad}, indent=2))
    return 0 if passed else 2


if __name__ == "__main__":
    raise SystemExit(main())
