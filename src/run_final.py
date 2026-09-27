"""One entry point; resumable main runs have no scientific pre-main stop gate."""
import argparse
import fcntl
import os
import sys
import time
import traceback

from common import ROOT, METHODS, read_json, write_json, json_digest, digest, now, environment, ledger, code_hashes
import torch


def protocol(cfg, config_hash, tests, profile):
    return f"""# FINAL PROTOCOL: CIFAR-100 Residual P5

Lock timestamp: {cfg['locked_at']}
Config canonical SHA256: `{config_hash}`
Main H2 results seen at lock: NONE. Development accuracy tuning: NONE.
Historical synthetic, Stage2A and R1/R2 evidence remains in its original projects.

## Question and architecture
Primary: PROGRESSIVE_P5 minus ONE_SHOT_P5 paired over seeds {cfg['seeds']}.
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
Separate split/probe RNG seeds {cfg['rng']['split']}/{cfg['rng']['probe']}; exact indices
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
Profile range (hours, projected not observed): {profile['conservative_all25_wall_hours_range']}.
Tests pass={tests['passed']}. Actual backend={cfg['backend']}. No paid compute.
Bounded prior work in LITERATURE_NOTES_TR.md; no novelty or mechanism claim.

## Amendments
None at initial lock. Any later amendment must preserve original lock, record
timestamp, exact results already seen, and distinguish analysis from training changes.
"""


def lock(cfg, data_audit, tests, profile, device):
    cfg = {**cfg, "locked_at": now(), "backend": str(device), "data_artifacts": data_audit["splits"]}
    cfg_hash = json_digest(cfg)
    write_json(ROOT / "config/final_locked_config.json", cfg)
    (ROOT / "FINAL_PROTOCOL.md").write_text(protocol(cfg, cfg_hash, tests, profile))
    manifest = {"experiment": cfg["experiment"], "status": "LOCKED", "locked_at": cfg["locked_at"],
                "config_hash": cfg_hash, "protocol_sha256": digest(ROOT / "FINAL_PROTOCOL.md"),
                "code_hashes_at_lock": code_hashes(), "environment": environment(device),
                "data_audit": "outputs/data_audit.json", "technical_tests": "outputs/technical_tests.json",
                "profile": profile, "amendments": [], "failures": [],
                "runs": {f"{seed}_{method}": {"seed": seed, "method": method, "status": "NOT_RUN",
                         "epoch": 0, "history": [], "growth_events": [], "tail_start": None}
                         for seed in cfg["seeds"] for method in METHODS}}
    write_json(ROOT / "FINAL_RUN_MANIFEST.json", manifest)
    write_json(ROOT / "outputs/evaluations.json", {})
    write_json(ROOT / "outputs/representations.json", {"pairs": [], "drift": [], "top_pc": []})
    return cfg, manifest


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prepare", action="store_true", help="Audit train-only data, correctness smoke tests, runtime profile")
    parser.add_argument("--run-all", action="store_true", help="Prepare/lock if necessary; resume all25; finalize only after all training")
    parser.add_argument("--finalize", action="store_true")
    parser.add_argument("--status", action="store_true")
    parser.add_argument("--device", choices=["mps", "cpu"], default="mps")
    args = parser.parse_args()
    for name in ("outputs", "figures", "checkpoints", "config"):
        (ROOT / name).mkdir(exist_ok=True)
    os.environ.setdefault("MPLCONFIGDIR", str(ROOT / "outputs/mplconfig"))
    if args.status:
        path = ROOT / "FINAL_RUN_MANIFEST.json"
        if not path.exists():
            print("PREPARING: protocol not locked; main NOT_RUN")
            return
        manifest = read_json(path)
        print(manifest["status"])
        for key, row in manifest["runs"].items():
            print(key, row["status"], "epoch", row.get("epoch"), "next_batch", (row.get("epoch_state") or {}).get("next_batch"), "growth", [e["epoch"] for e in row.get("growth_events", [])])
        return
    if not any((args.prepare, args.run_all, args.finalize)):
        parser.error("Use --prepare, --run-all, --finalize or --status")
    lockfile = (ROOT / "outputs/process.lock").open("a+")
    try:
        fcntl.flock(lockfile, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        raise RuntimeError("An experiment process is already running; use --status")
    lockfile.seek(0)
    lockfile.truncate()
    lockfile.write(str(os.getpid()))
    lockfile.flush()
    cfg_path = ROOT / "config/final_locked_config.json"
    cfg = read_json(cfg_path if cfg_path.exists() else ROOT / "config/final_candidate_config.json")
    torch.set_num_threads(cfg["training"]["threads"])
    device = torch.device(args.device)
    if args.device == "mps" and not torch.backends.mps.is_available():
        raise RuntimeError("MPS unavailable in this process. Run with host GPU permission; no silent CPU fallback.")
    if os.environ.get("PYTORCH_ENABLE_MPS_FALLBACK") == "1":
        raise RuntimeError("Disable silent MPS CPU fallback for the locked comparison")
    from validate import prepare, contact_sheet, smoke, profile
    from train import run_experiment, install_signal_handlers, TrainingInterrupted
    install_signal_handlers()
    began, cpu_began = time.perf_counter(), time.process_time()
    manifest = None
    try:
        data, audit = prepare(cfg)
        if not cfg_path.exists():
            if audit["test_payload_present"]:
                raise RuntimeError("Unexpected test extraction before initial lock")
            contact_sheet(data, cfg)
            tests = smoke(cfg, data, device)
            timing = profile(cfg, data, device)
            write_json(ROOT / "outputs/preparation.json", {"status": "CORRECTNESS_PASSED", "backend": str(device),
                        "tests": tests, "profile": timing, "at": now()})
            if args.prepare:
                print("Preparation COMPLETE. Main NOT_RUN; protocol not yet locked.")
                return
            cfg, manifest = lock(cfg, audit, tests, timing, device)
        else:
            manifest = read_json(ROOT / "FINAL_RUN_MANIFEST.json")
            assert json_digest(cfg) == manifest["config_hash"]
            assert str(device) == cfg["backend"]
            if code_hashes() != manifest.get("approved_code_hashes", manifest["code_hashes_at_lock"]):
                raise RuntimeError("Source changed since lock; an explicit audited amendment is required")
        if args.run_all and manifest["status"] != "COMPLETE":
            manifest["status"] = "RUNNING"
            write_json(ROOT / "FINAL_RUN_MANIFEST.json", manifest)
            from analysis import build_report
            build_report(ROOT)
            run_experiment(cfg, manifest, data, device)
        if args.run_all or args.finalize:
            from finalize import finalize
            finalize(cfg, manifest, data, device)
    except TrainingInterrupted as exc:
        if manifest is not None:
            manifest = read_json(ROOT / "FINAL_RUN_MANIFEST.json")
            manifest["status"] = "INTERRUPTED"
            manifest["interruption"] = {"at": now(), "reason": str(exc)}
            write_json(ROOT / "FINAL_RUN_MANIFEST.json", manifest)
            from analysis import build_report
            build_report(ROOT)
        print(str(exc), flush=True)
    except Exception as exc:
        if manifest is not None:
            manifest = read_json(ROOT / "FINAL_RUN_MANIFEST.json")
            manifest["status"] = "TECHNICAL_FAILURE"
            manifest["failures"].append({"at": now(), "reason": repr(exc), "traceback": traceback.format_exc()})
            write_json(ROOT / "FINAL_RUN_MANIFEST.json", manifest)
        raise
    finally:
        ledger("invocation", time.perf_counter() - began, time.process_time() - cpu_began,
               note="Inclusive invocation elapsed; do not add to nested training/profile ledger entries", pid=os.getpid())
        if manifest is not None:
            import json
            records = [json.loads(line) for line in (ROOT / "outputs/budget_ledger.jsonl").read_text().splitlines()]
            invocations = [r for r in records if r["event"] == "invocation"]
            manifest = read_json(ROOT / "FINAL_RUN_MANIFEST.json")
            manifest["runtime"] = {"completed_invocation_wall_seconds": sum(r["wall_seconds"] for r in invocations),
                                   "completed_invocation_cpu_seconds": sum(r["cpu_process_seconds"] for r in invocations),
                                   "note": "Inclusive completed script invocations; setup/download external commands and final report export excluded"}
            write_json(ROOT / "FINAL_RUN_MANIFEST.json", manifest)
            from analysis import build_report
            build_report(ROOT)


if __name__ == "__main__":
    main()
