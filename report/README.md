# The report (arXiv-style PDF)

`report.pdf` is the paper version of the master talk (`presentation/TDA_master.pptx`). It follows the same story, in the same order, with the math in full. It is written for professors and an advisor: comfortable with math and statistics, not with trading.

| File | What it is |
|---|---|
| `report.md` | **The source: edit this.** Pandoc Markdown. Equations, propositions and the algorithm box are raw LaTeX inside it. |
| `references.bib` | References. Each one was checked by web search on December 15, 2026; add new ones only after checking them. |
| `preamble.tex` | Theorem and algorithm environments, small captions, link colour. |
| `make_report_figures.py` | The 13 figures in `figures/` (vector PDF, Computer Modern). |
| `check_numbers.py` | Lists numbers in `report.md` that are not in NUMBERS.md, the result files, or only in RESULTS.md, for a check by hand. |
| `build.sh` | Builds `report.pdf`: `./build.sh` (text), `./build.sh --figures` (figures too). Intermediate files go to `build/`. |

**Toolchain:** pandoc 3.14 and Tectonic 0.15, installed in the `tda` env from conda-forge on December 15, 2026. On its first run, Tectonic downloads the LaTeX packages it needs.

**Numbers:**
- **Quote only** `equity/results/s61_final_numbers/NUMBERS.md`: study 61, plus study 62 for night + day after costs, plus the study named in the text.
- `build.sh` runs `check_numbers.py` at the end. The 7 numbers it lists as "only in RESULTS.md" are study results cited by study number, and were checked.

**Writing notes:**
- Keep a blank line or a line ending in ":" before lists; the build enables lists without a blank line before them.
- Refer to sections, equations and figures with `Section \ref{sec:...}`, `\eqref{eq:...}` and `Figure \ref{fig:...}`.
- Citations inside raw LaTeX blocks (propositions, proofs) are not processed: write those in plain text.
