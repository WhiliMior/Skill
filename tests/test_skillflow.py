import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from skillflow import Ledger, FlowError, artifact_snapshot, validate_card, digest


class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.db = Ledger(self.root / "ledger.sqlite")
        self.card = json.loads((ROOT / "examples/task.json").read_text())
        self.artifact = self.root / "artifact"
        self.artifact.mkdir()
        (self.artifact / "source.txt").write_text("before")
        (self.artifact / "asset.txt").write_text("required")
        self.run_app()

    def tearDown(self):
        self.db.db.close()
        self.tmp.cleanup()

    def run_app(self, *args):
        subprocess.run([sys.executable, "-B", str(ROOT / "examples/replace_text.py"), str(self.artifact), *args], check=True)

    def prepare(self, card=None, artifact=None):
        card = card or self.card
        artifact = artifact or self.artifact
        task_id = card["task_id"]
        self.db.open(card)
        self.db.start(task_id, card["producer"])
        return self.db.ready(task_id, card["producer"], artifact)

    def record(self, task_id="replace-demo", artifact=None):
        return self.db.record(task_id, "verifier-1", "replace", artifact or self.artifact)

    def test_happy_path_real_cli(self):
        self.prepare()
        one = self.record()
        two = self.record()
        self.assertEqual(one, two)
        self.assertEqual(len(two["proofs"]), 1)
        self.assertEqual(self.db.verified_now("replace-demo", self.artifact)["state"], "verified")
        self.assertEqual(self.db.ready("replace-demo", self.card["producer"], self.artifact)["state"], "verified")

    def test_missing_evidence(self):
        self.prepare()
        self.assertEqual(self.db.verified_now("replace-demo", self.artifact)["state"], "failed")

    def test_missing_asset(self):
        (self.artifact / "asset.txt").unlink()
        self.prepare()
        self.assertEqual(self.record()["state"], "failed")
        self.assertEqual(self.db.verified_now("replace-demo", self.artifact)["state"], "failed")

    def test_no_effect(self):
        self.run_app("--simulate-no-effect")
        self.prepare()
        self.assertFalse(self.record()["proofs"][0]["result"]["passed"])

    def test_same_actor_rejected(self):
        self.prepare()
        with self.assertRaises(FlowError):
            self.db.record("replace-demo", self.card["producer"], "replace", self.artifact)

    def test_stale_evidence(self):
        self.prepare()
        self.record()
        self.db.verified_now("replace-demo", self.artifact)
        (self.artifact / "result.txt").write_text("wrong")
        with self.assertRaises(FlowError):
            self.db.verified_now("replace-demo", self.artifact)
        self.assertEqual(self.db.status("replace-demo")["state"], "stale")
        ready = self.db.ready("replace-demo", self.card["producer"], self.artifact)
        self.assertEqual(ready["proofs"], [])
        self.assertEqual(self.db.verified_now("replace-demo", self.artifact)["state"], "failed")

    def test_same_task_different_card_rejected(self):
        self.db.open(self.card)
        self.assertEqual(self.db.open(self.card)["state"], "planned")
        self.card["objective"] = "changed"
        with self.assertRaises(FlowError):
            self.db.open(self.card)

    def test_path_and_untrusted_commands(self):
        self.card["checks"][0]["params"]["source"] = "../other"
        with self.assertRaises(FlowError):
            validate_card(self.card)
        self.card["checks"][0]["params"]["source"] = "source.txt"
        self.card["checks"][0]["adapter"] = "shell"
        with self.assertRaises(FlowError):
            validate_card(self.card)

    def test_symlink_rejected(self):
        (self.artifact / "link").symlink_to(self.root / "ledger.sqlite")
        with self.assertRaises(FlowError):
            artifact_snapshot(self.artifact)

    def test_event_dedupe_and_version(self):
        ready = self.prepare()
        args = ("replace-demo", ready["artifact_sha256"], ready["check_version"], "ci.completed", "evt-1", "synthetic")
        self.assertTrue(self.db.event(*args)["accepted"])
        self.assertFalse(self.db.event(*args)["accepted"])
        invalid = list(args); invalid[2] = "old"
        with self.assertRaises(FlowError):
            self.db.event(*invalid)
        self.assertEqual(self.db.status("replace-demo")["state"], "ready")

    def test_evidence_alteration(self):
        self.prepare()
        self.record()
        with self.db.db:
            self.db.db.execute("UPDATE proof SET evidence_sha='altered'")
        self.assertEqual(self.db.verified_now("replace-demo", self.artifact)["state"], "failed")

    def test_feedback_threshold_and_explicit(self):
        self.assertEqual(self.db.learn("lesson", "evt-1", "first")["lesson_state"], "collecting")
        self.assertEqual(self.db.learn("lesson", "evt-1", "duplicate")["distinct_events"], 1)
        self.assertEqual(self.db.learn("lesson", "evt-2", "second")["lesson_state"], "collecting")
        self.assertEqual(self.db.learn("lesson", "evt-3", "third")["lesson_state"], "candidate")
        self.assertEqual(self.db.learn("explicit", "evt-1", "remember", True)["lesson_state"], "candidate")

    def test_promote_requires_regression(self):
        self.db.learn("lesson", "evt-1", "remember", True)
        self.prepare()
        self.record()
        neg = self.root / "negative"; neg.mkdir()
        for name in ("source.txt", "asset.txt"):
            (neg / name).write_bytes((self.artifact / name).read_bytes())
        subprocess.run([sys.executable, "-B", str(ROOT / "examples/replace_text.py"), str(neg), "--simulate-no-effect"], check=True)
        other = dict(self.card, task_id="negative")
        self.prepare(other, neg)
        with self.assertRaises(FlowError):
            self.db.promote("lesson", "replace-demo", self.artifact, "negative", neg, "replace")
        self.record("negative", neg)
        result = self.db.promote("lesson", "replace-demo", self.artifact, "negative", neg, "replace")
        self.assertEqual(result["state"], "promoted-local")
        self.assertFalse(result["published"])

    def test_dependency_gate(self):
        self.db.open(self.card)
        other = dict(self.card, task_id="depends", dependencies=["replace-demo"])
        self.db.open(other)
        with self.assertRaises(FlowError):
            self.db.start("depends", other["producer"])
        self.prepare()
        self.record()
        self.db.verified_now("replace-demo", self.artifact)
        self.assertEqual(self.db.start("depends", other["producer"])["state"], "producing")

    def test_missing_required_path(self):
        card = dict(self.card, checks=[{"id":"package","adapter":"required-files","params":{"paths":["asset.txt","launch.txt"]}}])
        self.prepare(card)
        result = self.db.record("replace-demo", "verifier-1", "package", self.artifact)
        self.assertEqual(result["proofs"][0]["result"]["observed"]["missing"], ["launch.txt"])

    def test_ledger_inside_candidate_rejected(self):
        local = Ledger(self.artifact / "data.sqlite")
        try:
            local.open(self.card)
            local.start("replace-demo", self.card["producer"])
            with self.assertRaises(FlowError):
                local.ready("replace-demo", self.card["producer"], self.artifact)
        finally:
            local.db.close()


if __name__ == "__main__":
    unittest.main()
