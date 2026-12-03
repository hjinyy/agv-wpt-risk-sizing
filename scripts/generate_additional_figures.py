from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.analysis.supplementary_figures import generate_additional_figures


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate story-order Figs. 2, 4, 6, 7, and 9 from saved outputs only.")
    parser.add_argument("--profile", choices=("baseline", "agf_2a"), default="baseline")
    parser.add_argument("--input-root", default=None)
    args = parser.parse_args()
    expected = ROOT / ("results/final_50seed_agf_2a" if args.profile == "agf_2a" else "results/final_50seed")
    input_root = Path(args.input_root) if args.input_root else expected
    input_root = (ROOT / input_root).resolve() if not input_root.is_absolute() else input_root.resolve()
    if args.profile == "agf_2a" and input_root != expected.resolve():
        raise SystemExit(f"agf_2a figure input/output root is fixed to {expected}")
    created = generate_additional_figures(input_root)
    for path in created:
        print(path)
    print(f"Generated {len(created)} figure/data/note files from {args.profile} results; simulations were not run.")


if __name__ == "__main__":
    main()
