from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.analysis.plotting import generate_all_figures
from src.analysis.supplementary_figures import FIGURE_STORY_ORDER, generate_additional_figures

RESULTS = ROOT / "results/final_50seed_agf_2a"


def main() -> None:
    manifest_path = RESULTS / "manifest.json"
    if not manifest_path.is_file():
        raise SystemExit(f"AGF 2-A manifest not found: {manifest_path}")
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    if manifest.get("profile") != "agf_2a" or manifest.get("status") != "COMPLETED":
        raise SystemExit("refusing figure generation: AGF 2-A results are not marked COMPLETED")

    figures = RESULTS / "figures"
    generate_all_figures(
        str(RESULTS / "exp1/summary.csv"), str(RESULTS / "exp2/summary.csv"),
        str(RESULTS / "exp3/sizing_summary.csv"), str(RESULTS / "exp3/swhw_summary.csv"),
        str(figures))
    generate_additional_figures(RESULTS)

    expected = {f"{stem}.{ext}" for stem in FIGURE_STORY_ORDER for ext in ("png", "pdf")}
    actual = {p.name for p in figures.iterdir() if p.is_file()}
    if actual != expected:
        raise RuntimeError(f"unexpected AGF 2-A figure set: missing={sorted(expected-actual)}, extra={sorted(actual-expected)}")
    print(json.dumps({"profile": "agf_2a", "figures_directory": str(figures),
                      "figure_files": sorted(actual), "count": len(actual),
                      "plot_data_directory": str(RESULTS / "figure_data")}, indent=2))


if __name__ == "__main__":
    main()
