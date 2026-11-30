from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.analysis.supplementary_figures import generate_additional_figures


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate final 50-seed supplementary Figs. 5–8 from saved outputs only.")
    parser.add_argument("--input-root", default="results/final_50seed", help="Canonical completed final-results directory")
    args = parser.parse_args()
    created = generate_additional_figures(Path(args.input_root))
    for path in created:
        print(path)
    print(f"Generated {len(created)} figure/data/note files from existing final results; simulations were not run.")


if __name__ == "__main__":
    main()
