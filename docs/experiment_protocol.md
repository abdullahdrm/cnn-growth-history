# Experimental protocol

This is a scientific description of the completed protocol. The original protocol
was locked locally before the main paired results, not externally preregistered.
A text-only packaging revision removes internal decision codes; numerical settings,
model construction, growth triggers and recorded outcomes are unchanged.

## Data and intervention

CIFAR-100 fine classification uses 100 classes nested in 20 superclasses.
The official training images are stratified into train/development/probe subsets
of 42,500/5,000/2,500 images (425/50/25 per fine class); official test has 10,000.
Fixed indices, random namespaces and palette appear in config/.
Crop with zero padding 4 and random horizontal flip precede a top-left 4×4
color patch, then normalization. The training cue matches the true superclass
with probability 0.9, otherwise uniformly chooses one of the other 19.
CLEAN removes the patch; ALIGNED uses the true superclass; INDEPENDENT samples
uniformly among all 20; WRONG uses (true superclass + 1) modulo 20.
The official test is accessed only after all 25 training runs complete.

## Architecture and paired schedules

A CIFAR-stem BasicBlock ResNet has stage widths 64/128/256/512, no stem maxpool,
base blocks [1,1,1,1], target [2,2,2,2]. Insertions add shape-preserving second
blocks in stages 1,2,3,4, with final residual normalization scale and bias zero.
Existing parameters, normalization statistics and optimizer momentum are retained;
new parameters receive fresh optimizer state. Fixed inserted initializations match
within seed. Identity is checked at each insertion in evaluation mode.

Seeds are 11,22,33,44,55. PROGRESSIVE_P5 and ONE_SHOT_P5 share the exact trained
shallow checkpoint including optimizer and data state. Progressive adds one block
per plateau; one-shot adds all remaining blocks at the first event. SHALLOW_CONTINUE
shares the prefix; DEEP_FROM_START_RANDOM and DEEP_FROM_START_ZERORES train deep
architectures from initialization, respectively with random or zero-initialized
extra residual branches. All arms share data/augmentation/cue plans by global
epoch within seed. This is 25 runs, not 25 independent primary pairs.

SGD float32 uses batch 128, momentum 0.9, Nesterov, weight decay 0.0005 on all
active trainable parameters. Learning rate warms linearly from 0.01 to 0.1 in
epochs 1–5; the plateau monitor starts after epoch 5. Improvement means clean
development CE <= best − 0.0001; five consecutive nonimproving epochs trigger
insertion. A 50-epoch cap forces insertion if necessary. After insertion the
monitor resets using recomputed clean development CE. No recorded event hit the cap.

If progressive reaches full depth at epoch g, every arm trains to g+80.
The common tail is epochs g+1 through g+80, with cosine learning rate from 0.1
to 0.00001. There is no insertion learning-rate restart. Full-depth exposure and
block age differ before the tail; compute is not matched.

## Prespecified evaluation

Final test accuracy and natural-log CE are measured in all four cue conditions.
S_true is mean ABSOLUTE true-class probability change between ALIGNED and WRONG.
G_wrong = accuracy(ALIGNED) − accuracy(WRONG); G_clean = accuracy(CLEAN) −
accuracy(WRONG). Attraction is the fraction of WRONG predictions in the wrong
cue's superclass. Cue flip rate measures ALIGNED/WRONG prediction changes.

The primary representation endpoint is stage-2 spatial linear CKA on all 2,500
fixed CLEAN probe images. Features have image rows and flattened C×H×W columns.
Centered float64 Grams and normalized Frobenius inner products define CKA;
D=1−CKA. Undefined degenerate Grams are flagged. Other stages, pooled layouts,
representation drift and controls are secondary.

The primary comparison is progressive minus one-shot. Final behavioral separation
requires |mean signed difference| >=0.02 for S_true or G_wrong, or >=0.03 for
attraction, plus at least four of five seed differences sharing the mean sign.
Representation separation requires mean paired D >= symmetric within-P/O
across-seed mean D +0.02 and at least four paired D values above that reference.
A clean mean accuracy difference >=0.02 flags optimization/performance confounding.
These are practical prespecified criteria, not significance or equivalence tests.
Both primary separation criteria are unmet in the completed evidence.

Development cue measurements at common-tail entry and final tail were a
prespecified secondary persistence diagnostic. A directional attenuation claim was
not prespecified. Final test data are not used for the early diagnostic.

## Exploratory analysis

After final results were seen, stored evidence was used for signed/absolute
temporal contrasts, leave-one-seed-out sensitivity, aligned/wrong decomposition,
direct temporal paired CKA and same-phase seed contexts, prediction disagreement,
correctness partitions/error Jaccard, and the expanded pixel-duplicate audit.
Code and input hashes are in tools/run_analysis.py and results/analysis_revision/v2/.
No new model training or forward inference generated these analyses.

## Limitations

Five seeds, one split, architecture family and synthetic cue limit generalization.
Growth is development-adaptive. Tail entry is phase-aligned at different global
epochs, and substantial ordinary learning remains. Two cue endpoints cannot
establish a continuous trajectory or causal erasure by the tail. Shared-prefix
paired comparisons and independent-seed references have different initialization
histories; pairwise references share models and are not formal null samples.
Similar CKA/aggregate metrics do not establish identical functions.

Exact-pixel duplicate pairs occur within train (8), train/development (4),
train/probe (2), train/test (8), development/test (2), and within test (2).
Other split relations have zero matches. Some identical images have conflicting
fine labels. Splits and evaluations were retained unchanged; no semantic
near-duplicate audit or correction is claimed.

## Final comparison and control context

Final P-O mean differences in CLEAN accuracy, S_true, G_wrong and wrong-superclass
attraction are +0.00052, +0.000720, +0.000920 and -0.001560. The O-DZ explanatory
comparison was prespecified; further control contrasts are exploratory.
DR exceeds both grown arms in clean accuracy in all five seeds, while P-DZ clean
CE is also positive in all five; the controls do not isolate one mechanism.
Exploratory mean absolute development contrasts contract in P-O and DR-DZ.
The latter is a non-growth initialization comparison, not an SGD-noise null.

The two schedules as implemented differ jointly in insertion timing, block age,
exposure and optimizer/normalization history. Opposing component effects could
cancel. Growth is at LR 0.1 before an 80-epoch cosine tail toward 1e-5; other
continuation regimes were not manipulated. Earlier synthetic pilots and CIFAR-10
architecture-validity diagnostics preceded this locally locked protocol and are
not members of the final five-seed comparison.

Stage widths are 64/128/256/512, with 4,949,412 base and 11,220,132 target trainable
parameters. Stage-2 features are 128x16x16, flattened into 32,768 columns per image.
Tail entry is immediately after the fourth insertion at epoch g; the common tail
trains epochs g+1 through g+80. P5 refers to patience five on CLEAN development CE.
