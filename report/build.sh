#!/bin/bash
# Build report.pdf from report.md.   ./build.sh            (text only)
#                                    ./build.sh --figures  (also regenerate the figures first)
set -euo pipefail
cd "$(dirname "$0")"
BIN=/Users/derickshi/anaconda3/envs/tda/bin
export PATH="$BIN:$PATH"
if [ "${1:-}" = "--figures" ]; then python make_report_figures.py; fi
mkdir -p build
ln -sfn ../figures build/figures          # tectonic looks for pictures next to the .tex file
pandoc report.md -f markdown+lists_without_preceding_blankline --citeproc --number-sections -s -H preamble.tex -o build/report.tex
tectonic --keep-logs --outdir build build/report.tex > build/tectonic.out 2>&1 || { cat build/tectonic.out; exit 1; }
cp build/report.pdf report.pdf
grep -E "undefined|Missing character|Overfull \\\\hbox \([0-9]{2,}" build/report.log | sort | uniq -c | head -40 || true
python check_numbers.py
