# Reproducibility scope

The README commands distinguish four activities: synthetic technical validation,
aggregate-result regeneration, publication-figure generation, and a new complete
scientific reproduction. Only the first three were performed during publication
preparation. No new experimental evidence was generated.

## Environment

Use an independent Python 3.12 virtual environment and `requirements.txt`.
The pinned dependency set was installed in a standalone publication environment
and checked for external site-package references. The original environment's
historical dependency arrangement is not needed by this distribution.

The known original execution environment is Python 3.12.13, torch 2.14.0,
torchvision 0.29.0, NumPy 2.5.3, SciPy 1.18.1, Matplotlib 3.11.1, Pillow 12.3.0.
Training used Apple M4/MPS with float32; CPU is supported for tests and explicit
new runs. Source uses POSIX file locking and is intended for Unix-like systems.

## What can be verified without large private artifacts

`tools/verify_paper.py` recomputes five-seed summaries, paired intervals,
development endpoint differences, representation comparisons, resource exposure
and practical screen decisions from the distributed records. It checks displayed
rounding against unrounded observations. This does not independently verify
individual logits, image tensors, checkpoints or large probe Gram matrices.

The historical raw-artifact audit checked 100 condition/run prediction archives,
25 primary Gram pairs and 110 checkpoint/snapshot hashes. Its report is included
as evidence of that local check, clearly separated from the public aggregate audit.
Those arrays/checkpoints are not included. Exact split indices, cue plans,
configurations, source-at-lock files, amendments and per-seed results are included.

## Portable distribution changes

Original scientific files remain untouched in the source experiment. The public
copy makes these packaging-only changes, recorded in `audit/SOURCE_DISTRIBUTION.json`:

- `src/common.py`: an explicit run-root environment variable; source hashing
  rooted in `src/`; portable, minimal environment metadata without host identifiers.
- `src/validate.py`: subprocess test discovery uses the packaged tests directory.
- `tests/test_data.py`: the obsolete local-environment command in a docstring
  is replaced with the documented standalone test command.

Architecture, initialization, data transformation, growth state machine,
optimizer updates and scientific analysis code are otherwise copied unchanged.
New reproductions create their own configuration/source lock in an independent
run directory. They cannot resume the original trained states because those
states are not in the distribution. A resumed new run requires unchanged source,
configuration and backend.

## Data and timing

The official download is checksum-verified. Train/meta are prepared first;
test access remains blocked until all 25 arms finish. No custom data mirror is
distributed. Source-image duplicates and the absence of a train/test pixel
duplicate scan are disclosed in the paper.

Physical run time counts the shared prefix once. Logical histories include it
for P, O and S; wall-time comparisons cannot be read as unbiased speedup
estimates. Block-epochs are architecture exposure, not FLOPs.

## Figure and paper builds

Figure generation requires the pinned Python dependencies. LaTeX compilation
requires Tectonic (which may download its TeX bundle on first use), or TeX Live
with the supplied official TMLR styles. See `paper/source/BUILD.md` for commands.
The anonymous submission ZIP is separate from this named public source tree.
