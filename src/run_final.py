"""One entry point; resumable main runs have no scientific pre-main stop gate."""
import argparse
import fcntl
import os
import sys
import time
import traceback
from pathlib import Path

from common import ROOT, METHODS, read_json, write_json, json_digest, digest, now, environment, ledger, code_hashes
import torch


def protocol(cfg, config_hash, tests, profile):
    description = (Path(__file__).resolve().parents[1] / "docs/experiment_protocol.md").read_text()
    return description + f"\nRun configuration SHA256: {config_hash}\n"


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
