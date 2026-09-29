# Reproducibility

Use the setup and commands in README.md. Requirements pin the independently
installed environment; no sibling virtual environment or local host paths are
required. CPU works for smoke/correctness checks; the completed scientific run
used MPS. No complete retraining was performed to validate this distribution.

## Three levels

1. Compact reproduction: summarize_results.py independently recomputes final
   paired summaries and prespecified criteria from final_metrics.csv and saved
   representation pair distances. generate_figures.py regenerates all eight
   figures from results/analysis_revision/v2. No model files are needed.
2. Stored-artifact reproduction: run_analysis.py expects a complete experiment
   root with config/, FINAL_RUN_MANIFEST.json, outputs/, and data/raw/cifar-100-python/.
   Required input filenames and SHA256 values are listed in input_manifest.json.
   It recomputes development behavior from saved logits, temporal CKA from saved
   Grams, prediction comparisons and exact-pixel duplicate relationships.
   It writes only to --output and checks input hashes before and after.
3. Full independent reproduction: download_data.py and run_experiment.py execute
   the preserved numerical protocol in runs/reproduction. --prepare includes
   synthetic checks and an optimizer hardware profile; --run-all trains models.
   --finalize evaluates completed models and builds numerical reports.
   These expensive commands are documented, not automatically executed.

The candidate configuration is copied to the chosen work directory if missing.
New runs create their own lock, manifest and code hashes. The scientific protocol describes the preserved numerical settings.
Do not point the launcher at an old scientific run: resume requires the matching
source/configuration hashes. Resume an independently created run with its same
--work-dir, backend and unchanged source. Checkpoints preserve the partial epoch,
batch cursor, data plan, model/normalization and optimizer states. Backend switches
are rejected rather than silently accepted.

## Measurement provenance

The final_metrics.csv rows are original final model measurements. The exploratory
CSV/JSON outputs are derived from saved evidence only. analysis_metadata.json
distinguishes primary, secondary and exploratory status. input_manifest.json
contains relative source names and hashes, not the large source arrays.
Within-arm and unmatched model-pair references share models; they are descriptive.

Development cue metrics have only entry/final snapshots. Clean learning histories
have actual epoch samples; figure lines do not create intermediate cue observations.
The duplicate audit uses original uint8 pixels before augmentation and retains
the original split memberships and recorded evaluations.

## Verification scope

Synthetic tests check metric definitions, identity insertion, stream matching,
growth scheduling and checkpoint continuation. They do not certify cross-device
numerical identity or reproduce the original 25-run scientific outcome.

## Control contrasts and compact labels

analyze_controls.py derives all ten temporal arm-pair contrasts and the final
O-DZ/P-DR/O-DR/P-DZ comparisons from saved scalar measurements. O-DZ is a
prespecified secondary comparison; new absolute contrasts and learning-window
summaries are exploratory. The seed, rather than each epoch or model pair, is
the replication unit.

If a compact label archive is available, independently derive final prediction
comparisons without loading any model:

    python tools/recompute_functional.py --predictions results/predictions_compact.npz --reference results/analysis_revision/v2/functional_pairs.csv --output runs/functional

The archive uses numeric arrays only: shared official sample_ids and targets,
plus <seed>_<arm>__<condition> predicted labels. It excludes logits, images and
model weights. Raw prediction archives are not part of the research repository.
