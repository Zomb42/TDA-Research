"""List every decimal number and percentage in report.md that does not appear in the sources, for a check by hand.

Sources: NUMBERS.md and RESULTS.md (as text), and the numbers in the slides' data.json and in studies 31 and 62's
report files (rounded to 0, 1 and 2 decimals, and as percentages). A number listed here is not necessarily wrong:
it may be computed in the text (e.g. 0.84 x 0.40) or come from a study's own file. Each one should be looked at.

    /Users/derickshi/anaconda3/envs/tda/bin/python report/check_numbers.py
"""
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
NUM = re.compile(r"(?<![\w.])(\d+(?:,\d{3})*(?:\.\d+)?)(%?)")


def normal(s):
    return s.replace(",", "")


def flatten(x):
    if isinstance(x, dict):
        for v in x.values():
            yield from flatten(v)
    elif isinstance(x, list):
        for v in x:
            yield from flatten(v)
    elif isinstance(x, (int, float)) and not isinstance(x, bool):
        yield float(x)


def known():
    """(main, results): numbers in NUMBERS.md and the result files, and numbers that appear only in RESULTS.md."""
    def from_text(f):
        return {normal(m.group(1)) for m in NUM.finditer((ROOT / f).read_text().replace("−", "-"))}
    main = from_text("equity/results/s61_final_numbers/NUMBERS.md")
    for f in ("presentation/figures/master/data.json", "equity/results/s62_night_day_costs/report.json",
              "equity/results/s31_best_book/report.json", "equity/results/s61_final_numbers/numbers_200.json"):
        for v in flatten(json.loads((ROOT / f).read_text())):
            for x in (v, 100 * v):
                for d in (0, 1, 2):
                    main.add(f"{abs(x):.{d}f}")
    return main, from_text("equity/RESULTS.md") - main


def main():
    main_set, results_only = known()
    text = (HERE / "report.md").read_text().replace("−", "-")
    tiers = {"only in RESULTS.md (check the study named next to it)": {}, "not found anywhere": {}}
    for line_no, line in enumerate(text.splitlines(), 1):
        for m in NUM.finditer(line):
            n = normal(m.group(1))
            if "." not in n and not m.group(2):
                continue                                   # integers (252, 200, years) are structure, not results
            if n in main_set:
                continue
            key = "only in RESULTS.md (check the study named next to it)" if n in results_only else "not found anywhere"
            tiers[key].setdefault(n + m.group(2), []).append(line_no)
    for name, found in tiers.items():
        print(f"-- {name}: {len(found)}")
        for n, lines in sorted(found.items(), key=lambda kv: kv[1][0]):
            print(f"{n:>10}  line {', '.join(map(str, lines[:6]))}")


if __name__ == "__main__":
    main()
