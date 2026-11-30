from __future__ import annotations
import argparse,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
from src.analysis.plotting import generate_all_figures

def main():
    p=argparse.ArgumentParser(description="Render core story-order figures 1, 3, 5, and 8 from saved summary CSVs.")
    p.add_argument("--variability-csv",default="results/pilot_exp1/summary.csv")
    p.add_argument("--policy-csv",default="results/pilot_exp2/summary.csv")
    p.add_argument("--sizing-csv",default="results/pilot_exp3/sizing_summary.csv")
    p.add_argument("--swhw-csv",default="results/pilot_exp3/swhw_summary.csv")
    p.add_argument("--output-dir",default="results/figures")
    a=p.parse_args()
    paths=generate_all_figures(a.variability_csv,a.policy_csv,a.sizing_csv,a.swhw_csv,a.output_dir)
    for f in paths:
        if not f.is_file() or f.stat().st_size==0: raise RuntimeError(f"Figure missing/empty: {f}")
        print(f"{f} ({f.stat().st_size} bytes)")
if __name__=="__main__":main()
