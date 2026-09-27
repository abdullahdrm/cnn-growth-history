# Build the manuscript

The source is self-contained: text, bibliography, nine vector figures, generated
tables, and unmodified official TMLR style files are included. No experiment data,
training or Python environment is needed to compile the existing figures/tables.

With Tectonic installed, run from this directory:

```bash
mkdir -p build
tectonic -X compile --keep-logs --outdir build main.tex
```

This produces the anonymous TMLR manuscript `build/main.pdf`. Where the named
entry point is included in the distribution, compile it with:

```bash
tectonic -X compile --keep-logs --outdir build preprint.tex
```

The anonymous supplementary ZIP contains only the anonymous entry point. Named
source distributions include both variants. Do not submit a named source bundle
as anonymous material. The first Tectonic invocation may download its TeX bundle.

Alternatively, with a complete TeX Live installation:

```bash
pdflatex main.tex
bibtex main
pdflatex main.tex
pdflatex main.tex
```

Use the same sequence with `preprint` where that entry point is included. The
official style-file license is preserved in `TMLR_STYLE_LICENSE`. This is
third-party attribution and does not select a software license for the study.

`EVIDENCE_LEDGER.md` maps empirical claims to stored records;
`research_evidence.md` describes literature verification. Both PDF variants
include the required first-page ChatGPT/Codex disclosure. No submission or
acceptance is implied by successful compilation.
