#!/usr/bin/env python3
"""Two controlled fault-injection rounds; not a model A/B benchmark."""
import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from skillflow import Ledger, digest

CASES = ("normal", "missing-asset", "no-effect", "unrelated-documentation", "holdout-package-missing", "holdout-package-good")


def run_round(root, round_number):
    db = Ledger(root / "ledger.sqlite")
    template = json.loads((ROOT / "examples/task.json").read_text())
    observations = []
    for name in CASES:
        candidate = root / name
        candidate.mkdir()
        card = json.loads(json.dumps(template))
        card["task_id"] = f"round{round_number}-{name}"
        check = card["checks"][0]
        if name.startswith("holdout"):
            card["route"] = "release"
            check = {"id": "package", "adapter": "required-files", "params": {"paths": ["launch.txt", "assets/essential.txt"]}}
            card["checks"] = [check]
            (candidate / "launch.txt").write_text("entrypoint")
            if name.endswith("good"):
                (candidate / "assets").mkdir()
                (candidate / "assets/essential.txt").write_text("included")
            weak_pass = (candidate / "launch.txt").exists()
            expected = name.endswith("good")
        elif name == "unrelated-documentation":
            card["route"] = "documentation"
            check = {"id": "text", "adapter": "exact-text", "params": {"path": "README.txt", "expected": "Corrected wording\n"}}
            card["checks"] = [check]
            (candidate / "README.txt").write_text("Corrected wording\n")
            weak_pass = (candidate / "README.txt").exists()
            expected = True
        else:
            (candidate / "source.txt").write_text("before")
            if name != "missing-asset":
                (candidate / "asset.txt").write_text("accompanying asset")
            command = [sys.executable, "-B", str(ROOT / "examples/replace_text.py"), str(candidate)]
            if name == "no-effect":
                command.append("--simulate-no-effect")
            subprocess.run(command, check=True)
            weak_pass = (candidate / "result.txt").exists()
            expected = name == "normal"
        task_id = card["task_id"]
        db.open(card)
        db.start(task_id, card["producer"])
        db.ready(task_id, card["producer"], candidate)
        # These role labels are simulated in one process. Actual independent QA is separate.
        proof = db.record(task_id, "simulated-verifier", check["id"], candidate)
        repeat = db.record(task_id, "simulated-verifier", check["id"], candidate)
        final = db.verified_now(task_id, candidate)
        rerun = db.verified_now(task_id, candidate)
        observations.append({"case": name, "expected_pass": expected, "weak_pass": weak_pass,
                             "evidence_pass": final["state"] == "verified",
                             "rerunnable": proof == repeat and final == rerun,
                             "evidence_count": len(repeat["proofs"]), "artifact_sha": final["artifact_sha256"],
                             "evidence_sha": proof["proofs"][0]["evidence_sha"]})
    return observations


def metrics(rows, key):
    n_good = sum(r["expected_pass"] for r in rows)
    n_bad = len(rows) - n_good
    return {"samples": len(rows), "known_good": n_good, "known_bad": n_bad,
            "wrong_pass": sum(not r["expected_pass"] and r[key] for r in rows),
            "wrong_fail": sum(r["expected_pass"] and not r[key] for r in rows),
            "correct": sum(r["expected_pass"] == r[key] for r in rows)}


def main():
    arg = argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--output", type=Path)
    args = arg.parse_args()
    rounds = []
    for n in (1, 2):
        with tempfile.TemporaryDirectory(prefix="skillflow-pilot-") as temp:
            rounds.append(run_round(Path(temp), n))
    rows = [row for round_ in rounds for row in round_]
    report = {"experiment": "controlled local CLI fault injection, not a real browser or model A/B test",
              "rounds": rounds, "weak_existence_check": metrics(rows, "weak_pass"),
              "evidence_gate": metrics(rows, "evidence_pass"),
              "rerunnable": sum(r["rerunnable"] for r in rows), "rerunnable_denominator": len(rows),
              "independence": "simulated role labels in one process; independent execution is outside this pilot",
              "limitations": "fixture performance is not an estimate of production productivity; no real agent latency or cost measured"}
    print(json.dumps(report, indent=2, sort_keys=True))
    if args.output:
        args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    return 0 if report["evidence_gate"]["wrong_pass"] == 0 and report["evidence_gate"]["wrong_fail"] == 0 and report["rerunnable"] == len(rows) else 2

if __name__ == "__main__":
    sys.exit(main())
