from __future__ import annotations
import argparse, json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
from src.analysis.plotting import generate_all_figures

AGF_ROOT=ROOT/"results/final_50seed_agf_2a"
BASELINE_DEFAULTS={
    "variability_csv":"results/pilot_exp1/summary.csv",
    "policy_csv":"results/pilot_exp2/summary.csv",
    "sizing_csv":"results/pilot_exp3/sizing_summary.csv",
    "swhw_csv":"results/pilot_exp3/swhw_summary.csv",
    "output_dir":"results/figures",
}
AGF_DEFAULTS={
    "variability_csv":str(AGF_ROOT/"exp1/summary.csv"),
    "policy_csv":str(AGF_ROOT/"exp2/summary.csv"),
    "sizing_csv":str(AGF_ROOT/"exp3/sizing_summary.csv"),
    "swhw_csv":str(AGF_ROOT/"exp3/swhw_summary.csv"),
    "output_dir":str(AGF_ROOT/"figures"),
}

def main():
    p=argparse.ArgumentParser(description="Render core story-order figures 1, 3, 5, and 8 from saved summary CSVs.")
    p.add_argument("--profile",choices=("baseline","agf_2a"),default="baseline")
    for name in BASELINE_DEFAULTS:
        p.add_argument("--"+name.replace("_","-"),dest=name,default=None)
    a=p.parse_args()
    defaults=AGF_DEFAULTS if a.profile=="agf_2a" else BASELINE_DEFAULTS
    values={name:(getattr(a,name) or value) for name,value in defaults.items()}
    if a.profile=="agf_2a":
        for name,value in values.items():
            if Path(value).resolve()!=Path(AGF_DEFAULTS[name]).resolve():
                raise SystemExit(f"agf_2a {name} is fixed to {AGF_DEFAULTS[name]}")
        manifest_path=AGF_ROOT/"manifest.json"
        if not manifest_path.is_file(): raise SystemExit(f"AGF result manifest not found: {manifest_path}")
        manifest=json.loads(manifest_path.read_text(encoding="utf-8"))
        if manifest.get("profile")!="agf_2a" or manifest.get("status")!="COMPLETED":
            raise SystemExit("refusing to generate AGF figures from incomplete or mismatched results")
    paths=generate_all_figures(values["variability_csv"],values["policy_csv"],values["sizing_csv"],values["swhw_csv"],values["output_dir"])
    for f in paths:
        if not f.is_file() or f.stat().st_size==0: raise RuntimeError(f"Figure missing/empty: {f}")
        print(f"{f} ({f.stat().st_size} bytes)")
if __name__=="__main__":main()
