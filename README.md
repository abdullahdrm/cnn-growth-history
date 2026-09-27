# Do Sequentially Grown Residual Networks Learn Different Solutions?

**A Controlled Study of Growth History on CIFAR-100**  
Abdullah Durum · Independent Researcher

[Read the manuscript](paper/growth_history_preprint.pdf) ·
[Experimental protocol](docs/FINAL_PROTOCOL.md) ·
[Reproducibility](docs/reproducibility.md) ·
[Numerical audit](audit/MANUSCRIPT_NUMERIC_AUDIT.md)

Does adding residual blocks sequentially change the final use of a predictive
input cue compared with adding them all at once from the same shallow checkpoint?

In a paired five-seed CIFAR-100 experiment, progressive and one-shot residual
network growth from the same shallow checkpoint reached highly similar final
shortcut behavior and representation geometry after a common 80-epoch
full-depth training tail, despite transient differences during training.
The locked practical screens did not pass: **STOP_H2**. This is a controlled
empirical characterization and negative result, not a superiority or equivalence claim.

![Transient-to-final development differences](figures/fig6_transient.png)

The figure contains two measured development endpoints per seed. Connecting
lines do not assert a continuous or monotonic trajectory.

## Design and findings

The 100-way fine-label task uses CIFAR-100's 20 superclasses. A top-left 4×4
color patch agrees with the training superclass with probability 0.9. Evaluation
uses no patch (CLEAN), the correct cue (ALIGNED), an independent cue (INDEPENDENT),
or a fixed wrong-superclass cue (WRONG).

- A CIFAR-stem residual network grows from `[1,1,1,1]` to `[2,2,2,2]` blocks.
- PROGRESSIVE_P5 adds one identity block after five nonimproving clean-development
  epochs; ONE_SHOT_P5 inserts all four at the first event from the identical checkpoint.
- Five paired seeds and three contextual arms give 25 completed runs. Sample,
  augmentation and cue plans match by global epoch within each seed.
- Both primary arms receive 80 common full-depth tail epochs. Earlier total
  full-depth exposure differs, and compute is not matched.

| Final endpoint | Progressive | One-shot | P − O |
|---|---:|---:|---:|
| Clean accuracy | 71.494% | 71.442% | +0.052 percentage points |
| True-class cue sensitivity | 0.16264 | 0.16192 | +0.00072 |
| Aligned-to-wrong accuracy gap | 0.14582 | 0.14490 | +0.00092 |
| Wrong-superclass attraction | 0.09632 | 0.09788 | −0.00156 |

Mean paired stage-2 spatial `D = 1 − CKA` is 0.01929, below the symmetric
across-seed reference 0.02725. Neither behavioral size/consistency screens nor
the representation screen passes. Larger development cue-response differences
at common-tail entry become much smaller at its end. Small final cross-entropy
and clean-to-wrong-gap differences remain and are reported in the paper.

## Repository layout

```text
src/        experiment implementation and original analysis
tests/      synthetic CPU correctness and checkpoint tests
tools/      portable launch, smoke, audit and figure commands
config/     exact candidate/locked configs, split indices and cue plans
results/    sanitized stored final/development/representation records
figures/    vector PDFs and PNG previews
paper/      named preprint and self-contained LaTeX source
docs/       protocol, historical reports and reproduction details
audit/      numeric provenance, requirements and privacy summaries
```

This repository remains **private during TMLR review**. Its named materials are prepared
for a possible public release after acceptance; no such release is performed here.

This compact repository excludes images, trained checkpoints, prediction arrays,
large Gram caches and local environments. It reproduces aggregate analyses and
figures from recorded results. Re-evaluating trained models requires artifacts
outside this repository. Original local evidence is preserved separately.

## Installation

Use Python 3.12. The recorded run used Python 3.12.13, PyTorch 2.14.0,
torchvision 0.29.0, NumPy 2.5.3, SciPy 1.18.1, Matplotlib 3.11.1 and Pillow 12.3.0.
No sibling project or pre-existing virtual environment is needed.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

The original scientific run used Apple M4/MPS float32 with 24 GB memory.
CPU supports the technical checks and reference implementation but will be
slow for the full experiment; cross-hardware bitwise equality is not claimed.
The launcher currently supports Unix-like systems (it uses POSIX file locking).

## Reproduction

Run a small synthetic validation (forward pass, four identity insertions and CKA),
then the existing correctness suite. These commands do not download CIFAR or
start a scientific training run. Some unit tests take synthetic optimizer steps
to test checkpoint continuation.

```bash
python tools/smoke.py
PYTHONPATH=src python -m unittest discover -s tests -v
```

Reproduce the published aggregate decision, numeric audit and paper figures:

```bash
python tools/regenerate_analysis.py --output runs/regenerated_analysis
python tools/verify_paper.py --data-root . --paper-root paper/source --audit-dir runs/paper_audit
python tools/generate_paper_artifacts.py --data-root . --paper-root runs/paper_figures
```

The first command runs the original analysis on isolated copies of stored
records. The final two commands do not load models. Published `results/` remain
read-only inputs. See [the evidence ledger](paper/source/EVIDENCE_LEDGER.md) for
the distinction between aggregate verification and the historical raw-array audit.

For a **new independent full reproduction**, explicitly download the official
archive and initialize a separate run directory:

```bash
python tools/download_data.py --work-dir runs/reproduction
python tools/run_experiment.py --work-dir runs/reproduction --prepare --device mps
python tools/run_experiment.py --work-dir runs/reproduction --run-all --device mps
```

The download command checks the official checksum and extracts only train/meta.
The test loader stays locked until all 25 runs complete. `--prepare` performs
technical checks and a short hardware profile; `--run-all` is the expensive
scientific experiment. These are reproduction instructions, not actions taken
as part of the publication handoff. The original physical training/development
time was approximately 84.4 hours on the recorded host.

Resume using the same `--run-all` command and unchanged source/config/backend.
Check status without training using:

```bash
python tools/run_experiment.py --work-dir runs/reproduction --status
```

Checkpoints preserve minibatch position, data plans, model/BN and optimizer state.
The new-run launcher does not reuse the released result records as resumable state.

## Paper source

[Source and bibliography](paper/source/) include the official TMLR style files.
Install [Tectonic](https://tectonic-typesetting.github.io/) or a complete TeX Live
distribution. Then:

```bash
python tools/build_paper.py --paper-root paper/source
```

The build produces anonymous and named PDF variants in `paper/source/build/`.
The named source also contains the named author; **do not submit this repository
as an anonymous supplement**. A separate anonymous ZIP was prepared for review.
Both PDF variants disclose ChatGPT/Codex assistance in a first-page footnote.
No submission to TMLR or arXiv and no acceptance is claimed.

## Limitations

Five seeds, one split, one dataset and one synthetic cue bound the evidence.
Global-epoch matching does not match compute, block ages, BN/optimizer histories
or full-depth exposure. Shared initialization can increase paired CKA similarity.
Two development endpoints cannot identify a decay mechanism. Four exact-pixel
train/development duplicate pairs and two train/probe pairs are present in the
source data. The failed practical screens do not demonstrate mathematical or
statistical equivalence. See the paper for all secondary differences.

## Citation and license status

Use [CITATION.cff](CITATION.cff) or cite Abdullah Durum's manuscript,
*Do Sequentially Grown Residual Networks Learn Different Solutions? A Controlled
Study of Growth History on CIFAR-100*. No DOI or arXiv identifier is assigned here.

**No software license has yet been selected.** Repository access does not grant
an open-source license. Third-party TMLR style files retain their own upstream
license in `paper/source/TMLR_STYLE_LICENSE`; this does not license the project.
