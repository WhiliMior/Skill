"""Synthetic restore and failure cases; none use a real account."""
import hashlib
import importlib.util
import shutil
import tempfile
import unittest
from pathlib import Path

MODULE = Path(__file__).resolve().parents[1] / "tools" / "check-checkpoint.py"
spec = importlib.util.spec_from_file_location("checkpoint", MODULE)
mod = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mod)


class CheckpointDurabilityTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.src = root / "temporary"
        self.restore = root / "destination" / "received"
        self.restore.parent.mkdir()
        self.content = b"synthetic bytes, no private source"
        self.src.write_bytes(self.content)
        self.sha = hashlib.sha256(self.content).hexdigest()
        self.size = len(self.content)

    def check(self):
        return mod.check_checkpoint(self.restore, self.sha, self.size)

    def test_actual_copy_restored_after_source_loss(self):
        shutil.copyfile(self.src, self.restore)
        self.src.unlink()
        self.assertIsNone(self.check())

    def test_receipt_and_old_sha_without_file(self):
        self.src.unlink()
        self.assertIsNotNone(self.check())

    def test_truncation(self):
        self.restore.write_bytes(self.content[:-1])
        self.assertIn("length", self.check())

    def test_same_size_corruption(self):
        self.restore.write_bytes(b"X" + self.content[1:])
        self.assertIn("SHA-256", self.check())

    def test_symlink_not_a_frozen_file(self):
        try:
            self.restore.symlink_to(self.src)
        except (NotImplementedError, OSError):
            self.skipTest("symlinks unavailable")
        self.assertIn("regular file", self.check())

    def test_malformed_expected_receipt(self):
        shutil.copyfile(self.src, self.restore)
        self.assertIsNotNone(mod.check_checkpoint(self.restore, "wrong", self.size))
        self.assertIsNotNone(mod.check_checkpoint(self.restore, self.sha, -1))
