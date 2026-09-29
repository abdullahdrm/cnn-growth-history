# Progressive and one-shot residual growth on CIFAR-100

Do two growth schedules from the same trained shallow checkpoint produce different
final cue response and representation geometry? This study pairs progressive
block insertion with one-shot insertion across five seeds, growing a residual
network from [1,1,1,1] to [2,2,2,2]. Three contextual arms give 25 completed runs.
A controlled superclass-color patch supports CLEAN, ALIGNED, INDEPENDENT and
WRONG evaluations after a common 80-epoch full-depth training tail.

Final clean accuracy is 71.494% versus 71.442%. Mean differences in the three
principal cue measures are small and the prespecified final separation criteria
are not met. Early cue contrasts become descriptively smaller, but a similar
pattern occurs in a non-growth initialization comparison. Final paired predictions
disagree on 23.126% of clean images. These observations concern the implemented
schedules under the tested optimization regime; they do not establish equivalence.

![Paired schedules](figures/fig1_design.png)

## Structure

- src/: scientific model, data, training, checkpoint and analysis code
- tests/: metric, schedule and continuation correctness checks
- tools/: reproduction, recorded-data analysis and figure commands
- config/: numerical settings, fixed split indices and cue plans
- results/: original final measurements and derived analysis_revision/v2 outputs
- figures/: vector PDF figures and PNG previews
- docs/: experiment_protocol.md and reproducibility.md

Datasets, checkpoints, raw probabilities and Gram caches are excluded.
No software license has yet been selected.

## Setup

Known working versions: Python 3.12.13, torch 2.14.0, torchvision 0.29.0,
NumPy 2.5.3, SciPy 1.18.1, Matplotlib 3.11.1 and Pillow 12.3.0.

    python3.12 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt

Metric and recorded-data analysis checks, without model execution:

    PYTHONPATH=src:tools python -m unittest discover -s tests -p 'test_revision_analysis.py' -v
    PYTHONPATH=src:tools python -m unittest discover -s tests -p 'test_analysis.py' -v

For an independent reproduction, the synthetic smoke command verifies identity
insertion and CKA without training. The full correctness suite also takes
synthetic optimizer steps to check continuation; these are separate from the
recorded-data commands above.

    python tools/smoke.py
    PYTHONPATH=src python -m unittest discover -s tests -v

## Reproduce results and figures

These commands use recorded measurements and execute no models:

    python tools/summarize_results.py --results results --output runs/summary.json
    python tools/analyze_controls.py --results results/analysis_revision/v2 --final-metrics results/final_metrics.csv --output runs/controls
    python tools/generate_figures.py --results results/analysis_revision/v2 --final-metrics results/final_metrics.csv --output runs/figures

## Independent experiment reproduction

The following commands create a separate reproduction; they are not required
for regenerating the recorded figures or tables.

    python tools/download_data.py --work-dir runs/reproduction
    python tools/run_experiment.py --work-dir runs/reproduction --prepare --device mps
    python tools/run_experiment.py --work-dir runs/reproduction --run-all --device mps

Preparation includes synthetic checks and a hardware profile. The full experiment
trains models. Repeat the unchanged --run-all command to resume. Check status or
finalize completed runs with:

    python tools/run_experiment.py --work-dir runs/reproduction --status
    python tools/run_experiment.py --work-dir runs/reproduction --finalize --device mps

The original backend was MPS float32; cross-device bitwise agreement is not
guaranteed. The launcher uses POSIX locking. See docs/reproducibility.md for
artifact requirements and checkpoint-resume behavior.

## Limitations

The experiment uses high-LR growth followed by an 80-epoch cosine tail, one
dataset/split, one residual architecture family, five paired seeds and one
artificial cue. The schedules bundle insertion timing, block ages, full-depth
exposure and optimizer/normalization history. Development data also select growth
times; only two cue endpoints are stored. Different-seed pair references share
models and are descriptive. Exact pixel duplicates cross some data splits.
The protocol separates prespecified evidence from exploratory analyses.
