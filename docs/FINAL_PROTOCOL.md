# FINAL PROTOCOL: CIFAR-100 Residual P5

Lock timestamp: 2026-09-13T14:52:03.753801+00:00
Config canonical SHA256: `75cf381d6cdd8717090aec348f6bc8eeed4838da95fe8423a75761019faf4f29`
Main H2 results seen at lock: NONE. Development accuracy tuning: NONE.
Historical synthetic, Stage2A and R1/R2 evidence remains in its original projects.

## Question and architecture
Primary: PROGRESSIVE_P5 minus ONE_SHOT_P5 paired over seeds [11, 22, 33, 44, 55].
Secondary explanatory contrast: ONE_SHOT_P5 minus DEEP_FROM_START_ZERORES.
Five conditions, 25 complete planned runs. SHALLOW_CONTINUE is not parameter matched.
From-scratch torchvision BasicBlock; no pretrained weights. CIFAR stem Conv3x3(3,64),
stride1 padding1 BN ReLU, no maxpool. Stages64/128/256/512, base[1,1,1,1],
target[2,2,2,2]. Fixed first blocks carry downsampling transitions (strides1,2,2,2).
Inserted shape-preserving second blocks follow order stage1,2,3,4.
Each insertion has bn2 gamma=beta=0; other weights standard Kaiming fan_out.
Input is post-ReLU nonnegative, so ReLU(x+0)=x. Existing parameters and momentum
remain unchanged, new parameters enter exactly once with fresh state. Identity
tested after EACH inserted block on a fixed16 development-image batch in eval
mode; abs tolerance1e-5 plus relative1e-5. BN state and train/eval modes are restored
after diagnostics. BN training/evaluation identity separately covered in smoke tests.
All inserted random branches have predetermined per-seed/per-stage initialization.
Common stem, transition/base blocks and classifier share initialization in all arms.

## Data and stochastic streams
Official CIFAR-100 Python archive MD5 eb9058c3a382ffc7106e4002c42a8d85.
Fine100-way classification; each of20 coarse superclasses has5 fine classes.
Train42500/dev5000/probe2500, stratified425/50/25 per fine class from official train.
Separate split/probe RNG seeds 41001/41002; exact indices
and hashes are in config/*_indices.json and outputs/data_audit.json. Test10000
membership is declared by official index without reading images. Only train/meta
are extracted before ALL25 training runs COMPLETE; test loader requires complete
seed/method evidence. Corrupt files fail checksums before pickle decoding.
Standard RandomCrop32 zero padding4, horizontal flip p=.5. Then fixed top-left
4x4 patch BEFORE normalization (mean/std and fixed20-color RGB palette in config).
Training correct coarse cue p=.9, otherwise uniform over19 incorrect IDs, sampled
per image per epoch. CLEAN no patch; ALIGNED correct; INDEPENDENT uniform20;
WRONG=(true_coarse+1)%20. All non-patch pixels unchanged under paired intervention.
Independent PCG64 SeedSequence streams by namespace, seed, global epoch, split.
Trainer order/augmentation/cue seeds are respective configured base plus run seed;
growth consumes no stream. Epoch plans store exact indices/crops/flips/cue IDs and
hashes in checkpoints, with completed batch cursor. Same global epoch plans across
arms, different main seeds independently seeded. Probe fixed CLEAN without augmentation.
All2500 probe images; spatial feature layout N x(C H W), not spatial positions as rows.

## Growth state machine and recipe
SGD float32, batch128 (no drop_last; last batch4), momentum.9, Nesterov,
weight decay.0005 on all active trainable parameters including BN/bias.
Epoch1..5 linear LR .01 to .1 inclusive. Epoch5 initializes clean-dev best value;
monitor epochs6 onward. Improvement means loss<=best-1e-4. FIVE consecutive
nonimproving completed epochs trigger growth. A50-epoch cap since origin0/last
growth forces the next insertion if natural patience did not already trigger.
At first trigger save ONE shared full base checkpoint including optimizer, BN,
training and data state. Progressive adds stage1 second block; one-shot later
loads identical checkpoint and adds all4. Shallow loads the same prefix.
After growth reset best to recomputed full clean-dev loss and bad_epochs=0.
Natural and forced events are recorded separately. P5 never stops training.
Progressive full-depth epoch g determines common tail for EVERY arm of that seed.
Tail is g+1..g+80 inclusive, cosine .1 to1e-5 inclusive. No insertion LR restart.
All arms train to exactly g+80; epoch schedules within each seed identical.
No per-seed repair, no best-test checkpoint, no accuracy gate. Technical failure
resumes same seed/configuration; no silent backend fallback.
Execution order each seed: progressive, one-shot, deep random, deep zerores, shallow.
Prefix compute physically executed once; borrowed history labeled separately in timing.

## Measurements and analysis
Final official-test fine accuracy and natural-log cross-entropy under four conditions.
G_wrong=acc(ALIGNED)-acc(WRONG); G_clean=acc(CLEAN)-acc(WRONG).
S_true=mean|p_true(ALIGNED)-p_true(WRONG)|; paired prediction flip fraction;
wrong-superclass attraction=mean(coarse(pred_WRONG)==wrong_cue).
Primary stage2 spatial centered linear CKA; secondary stem/stage1/3/4/GAP and
all-endpoint GAP sensitivity. CPU float64 centered feature Gram (subtract column
means), biased estimator, normalized Frobenius inner product. Zero centered Gram
is flagged undefined. Epsilon1e-12 is roundoff tolerance, not similarity imputation.
Top-PC fraction uses fixed50-step seeded power iteration, approximate with residual.
Save model snapshots at shared plateau, every growth, common tail start, final tail.
Compute CLEAN probe geometry after training; no post-hoc probe transformation selection.
Development cue behavior at common-tail-start and final is a secondary persistence
diagnostic; official test is evaluated only at final. Growth snapshots preserve
optimization/representation trajectories without caching every activation.
Every epoch: train loss/accuracy, clean dev CE/accuracy, LR, active architecture,
step counts, cue counts, plan hashes, synchronized durations. Epoch1 and every5:
first-batch gradient/parameter/update L2 by block/stem/head; activation mean/std,
zero fraction and residual branch norms on a fixed clean16 batch in eval mode.
Per-parameter birth updates recorded; old momentum contents retained in checkpoints.
Stem filters use Hungarian maximum SIGNED cosine, kernel norms and zero flags.

Pre-result descriptive resource screens, not significance: behavioral absolute
paired mean S_true>=.02 OR G_wrong>=.02 OR wrong-attraction>=.03, same sign>=4/5.
Primary representation mean paired D=1-CKA must exceed symmetric within-P/O seed
mean by.02 and>=4/5 paired D above that reference. All10 within pairs per method;
these20 distances are dependent observations, not20 independent training replicates.
These margins reflect two probability/accuracy points and three attraction points,
selected for scientific scale before any main results, without development tuning.
Clean paired mean gap>=.02 flags performance/optimization confounding.
Raw five-seed values, paired differences, mean, sample SD, range, descriptive
t95 df4 under iid approximately-normal seed differences. No equivalence claim.
CONTINUE_H2 for reproducible behavior OR representation signal worth replication;
joint evidence stronger. STOP_H2 for valid adequately trained runs without compelling
signal. INCONCLUSIVE_TECHNICAL reserved for unresolved genuine technical failures.
In-progress work has recommendation=null; negative accuracy is never a stop gate.
Optimization trajectory differences alone do not establish changed cue reliance.

## Compute and limitations
Sample/global-epoch matched within seed, NOT compute matched. Layer age, residual
BN running statistics, full-depth exposure, optimizer histories and timing differ.
Same80-epoch tail does not equalize total full-depth training. Dynamic schedules
are seed-specific and validation-adaptive. Colored patches measure controlled
shortcuts, not general OOD robustness or natural background invariance.
Wall time and CPU process time are different quantities; GPU wall is not CPU time.
Profile range (hours, projected not observed): [56.526375274817845, 150.7370007328476].
Tests pass=True. Actual backend=mps. No paid compute.
Bounded prior work in LITERATURE_NOTES_TR.md; no novelty or mechanism claim.

## Amendments
None at initial lock. Any later amendment must preserve original lock, record
timestamp, exact results already seen, and distinguish analysis from training changes.

## Operational Continuation 2026-09-13T15:00:42Z

Training was checkpointed at seed11, completed epoch9, global update3020,
epoch10 completed minibatch23, to transfer execution to a detached local host
process suitable for the measured multi-day horizon. This changes only process
lifetime/logging and adds a temporary idle-sleep assertion; no training, RNG,
schedule, model, endpoint or screening rule changes. Source/config hashes remain
identical. Nine shared-base epoch curves were observed; no growth event or paired
H2 result, official test result, or final probe comparison had been observed.
The original locked protocol is preserved in config/FINAL_PROTOCOL_LOCK_V1.md,
SHA256 57a49ce8b1d6d0b70e98e97370611b036b3524e4d5b0f4e46ca54b3bf6f94168.
Resume checkpoint SHA256:
a6025436bcedcb50f76e61f64a35a581397d11182fe903da00fb94dd9d565435.
Host command: `zsh run_background.command`; actual trainer command is unchanged:
`.venv/bin/python -u run_final.py --run-all --device mps`.

The initial nohup child did not survive the API process lifetime and did not
advance training. The launcher was therefore changed to a one-off macOS user
launchd job (execution.plist, KeepAlive=false, no login installation). This is
operational only; the identical update3020 checkpoint and locked Python sources
remain authoritative. Host job: gui/501/local.cnn-growth-resnet-final.

## Technical Amendment 2026-09-13T15:17:13Z

The one-off launchd job returned EX_CONFIG78 and was removed. A Terminal-owned
host process successfully invoked the trainer, which then exposed a checkpoint
metadata bug: actual tensor device `mps:0` was compared textually to CLI `mps`.
Both identify the same single MPS backend. Resume now compares canonical devices
and still rejects CPU/MPS changes. No model, optimizer, RNG, schedule, data or
endpoint changes; resume remains from unchanged update3020 checkpoint.

Original train.py/run_final.py are preserved under config/source_at_lock.
Manifest code_hashes_at_lock remains original; approved_code_hashes records this
explicit technical revision. Forty-three CPU unittest checks passed including
alias handling and exact partial-epoch checkpoint continuation. Initial MPS
insertion tests remain preserved separately. Results seen: only shared-base
seed11 epochs1..9; no growth/H2/test/probe results. run_background.command now
opens the same trainer command in Terminal; no login/launchd job remains installed.
