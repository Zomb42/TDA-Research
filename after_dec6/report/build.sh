#!/bin/bash
# Build after_dec6.pdf from after_dec6.md.   ./build.sh            (text only)
#                                            ./build.sh --figures  (also redraw the figures from ../results)
set -euo pipefail
cd "$(dirname "$0")"
BIN=/Users/derickshi/anaconda3/envs/tda/bin
export PATH="$BIN:$PATH"
if [ "${1:-}" = "--figures" ]; then python make_figures.py; fi
mkdir -p build
ln -sfn ../figures build/figures          # tectonic looks for pictures next to the .tex file
pandoc after_dec6.md -f markdown+lists_without_preceding_blankline --number-sections -s -H preamble.tex -o build/after_dec6.tex
tectonic --keep-logs --outdir build build/after_dec6.tex > build/tectonic.out 2>&1 || { cat build/tectonic.out; exit 1; }
cp build/after_dec6.pdf after_dec6.pdf
grep -E "undefined|Missing character|Overfull \\\\hbox \([0-9]{2,}" build/after_dec6.log | sort | uniq -c | head -40 || true
