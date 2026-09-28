# Persistence of growth-schedule differences in residual networks

When residual networks reach the same final architecture through different growth
schedules, how persistent are their behavioral and representational differences?

This paired CIFAR-100 experiment compares progressive block insertion and one-shot
insertion from the exact same trained shallow checkpoint. Five seeds grow a
[1,1,1,1] residual network to [2,2,2,2], followed by an 80-epoch common full-depth
tail. A controlled superclass-color cue permits CLEAN, ALIGNED, INDEPENDENT and
WRONG evaluations. Three contextual arms bring the total to 25 completed runs.

Final clean accuracy is 71.494% versus 71.442%. The prespecified final behavioral
and stage-2 spatial CKA separation criteria are unmet. Larger early development
cue differences attenuate descriptively during the observed tail interval.
The smaller early aligned-to-wrong gap mainly reflects lower aligned accuracy,
rather than improved wrong-cue accuracy. Final paired predictions still disagree
on 23.126% of clean test images, below within-arm across-seed reference means.
These results do not establish equivalence or a causal removal of history.

![Paired schedules](figures/fig1_design.png)

## Structure

- src/: model, data, schedules, checkpointing, evaluation and numerical analysis
- tests/: scientific correctness and synthetic continuation checks
- tools/: isolated reproduction launcher, stored-array analysis and figure tools
- config/: numerical settings, fixed splits and cue plans
- results/: compact final and exploratory outputs, including raw-input hashes
- figures/: vector PDFs and PNG previews
- docs/: [protocol](docs/experiment_protocol.md) and [reproduction details](docs/reproducibility.md)

Large datasets, checkpoints, prediction archives and Gram caches are excluded.
No software license has yet been selected.

## Setup

The known working environment is Python 3.12.13, torch 2.14.0, torchvision 0.29.0,
NumPy 2.5.3, SciPy 1.18.1, Matplotlib 3.11.1 and Pillow 12.3.0.

    python3.12 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python tools/smoke.py
    PYTHONPATH=src python -m unittest discover -s tests -v

The smoke command uses synthetic images, verifies four identity insertions and
CKA, and performs no training. Some correctness tests take synthetic optimizer
steps to verify checkpoint continuation. The original experiment used MPS
float32; cross-hardware bitwise equality is not guaranteed. The launcher uses
POSIX locking and supports Unix-like systems.

## Reproduce numerical summaries and figures

These commands use compact recorded results, without models or data downloads:

    python tools/summarize_results.py --results results --output runs/summary.json
    python tools/generate_figures.py --results results/analysis_revision/v1 --output runs/figures

To recompute the exploratory analyses from a complete original artifact directory:

    python tools/run_analysis.py --project-root /path/to/complete-experiment --output runs/analysis_revision

That directory must contain original predictions, Grams, histories, split indices
and original CIFAR files; these large inputs are not included here. The command
records input hashes and performs neither training nor model forward inference.

## Independent experiment reproduction

The following commands start a new reproduction in a separate directory. They
do not resume or overwrite the compact released results.

    python tools/download_data.py --work-dir runs/reproduction
    python tools/run_experiment.py --work-dir runs/reproduction --prepare --device mps
    python tools/run_experiment.py --work-dir runs/reproduction --run-all --device mps

The download verifies the official checksum and initially extracts train/meta
only. Preparation performs synthetic correctness checks and a short hardware
profile; the full run is expensive. Repeat the same --run-all command to resume
using unchanged source/configuration/backend. Check progress without training:

    python tools/run_experiment.py --work-dir runs/reproduction --status

For final evaluation and numerical analysis after every run has completed:

    python tools/run_experiment.py --work-dir runs/reproduction --finalize --device mps

## Limitations

This is one dataset, split, architecture family and artificial cue, with five
paired seeds. Exposure, block ages and optimizer histories differ. Development
data determine growth timing and are reused for the persistence diagnostic.
Only two cue endpoints are available; across-seed pair references are dependent.
Exact-pixel duplicates cross several data splits, including train/test.
The [protocol](docs/experiment_protocol.md) distinguishes prespecified evidence
from exploratory contrasts and details these limits.
