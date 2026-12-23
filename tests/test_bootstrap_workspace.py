import hashlib, io, tarfile, tempfile, unittest
from importlib.util import spec_from_file_location, module_from_spec
from pathlib import Path
from unittest.mock import patch
spec = spec_from_file_location("bootstrap_workspace", Path(__file__).resolve().parents[1] / "tools/bootstrap-workspace.py")
module = module_from_spec(spec)
spec.loader.exec_module(module)
install = module.install

class BootstrapTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        self.archive = self.root / "candidate.tar.gz"
        self.names = ["README.md", "tools/skillflow.py", "skills/route-task/SKILL.md",
                      "skills/verify-delivery/SKILL.md", "skills/left-shift/SKILL.md"]
        self.dest = self.root / "runtime"
    def tearDown(self):
        self.temp.cleanup()
    def make_archive(self, *extra):
        with tarfile.open(self.archive, "w:gz") as tar:
            for name in self.names + list(extra):
                item = tarfile.TarInfo(name)
                data = b"synthetic fixture\n"
                item.size = len(data)
                tar.addfile(item, io.BytesIO(data))
        return hashlib.sha256(self.archive.read_bytes()).hexdigest()
    def test_install_and_repeat(self):
        digest = self.make_archive()
        self.assertEqual(install(self.archive, digest, self.dest, self.root), "installed")
        self.assertEqual(install(self.archive, digest, self.dest, self.root), "already-installed")
    def test_no_overwrite(self):
        digest = self.make_archive()
        install(self.archive, digest, self.dest, self.root)
        (self.dest / "README.md").write_text("changed")
        with self.assertRaises(ValueError):
            install(self.archive, digest, self.dest, self.root)
        self.assertEqual((self.dest / "README.md").read_text(), "changed")
    def test_wrong_hash(self):
        self.make_archive()
        with self.assertRaises(ValueError):
            install(self.archive, "0" * 64, self.dest, self.root)
        self.assertFalse(self.dest.exists())
    def test_traversal(self):
        digest = self.make_archive("../outside")
        with self.assertRaises(ValueError):
            install(self.archive, digest, self.dest, self.root)
        self.assertFalse((self.root / "outside").exists())
    def test_duplicate_member(self):
        digest = self.make_archive("README.md")
        with self.assertRaises(ValueError):
            install(self.archive, digest, self.dest, self.root)
    def test_scope_and_escape(self):
        digest = self.make_archive()
        approved = self.root / "approved"; approved.mkdir()
        outside = self.root / "outside"; outside.mkdir()
        for target in (outside / "runtime", approved / ".." / "outside" / "runtime", approved):
            with self.assertRaises(ValueError):
                install(self.archive, digest, target, approved)
        self.assertEqual(list(outside.iterdir()), [])
    def test_symlink_workspace_or_ancestor(self):
        digest = self.make_archive()
        approved = self.root / "approved"; approved.mkdir()
        outside = self.root / "outside"; outside.mkdir()
        (approved / "escape").symlink_to(outside, target_is_directory=True)
        (self.root / "alias").symlink_to(approved, target_is_directory=True)
        with self.assertRaises(ValueError):
            install(self.archive, digest, approved / "escape" / "runtime", approved)
        with self.assertRaises(ValueError):
            install(self.archive, digest, self.root / "alias" / "runtime", self.root / "alias")
        self.assertEqual(list(outside.iterdir()), [])
    def test_global_locations_even_when_codex_home_rebound(self):
        digest = self.make_archive()
        fake_home = self.root / "fake-home"; fake_home.mkdir()
        fake_codex = fake_home / ".codex"; (fake_codex / "skills").mkdir(parents=True)
        fake_agents = fake_home / ".agents" / "skills"; fake_agents.mkdir(parents=True)
        other_codex = self.root / "other-codex"; (other_codex / "skills").mkdir(parents=True)
        with patch.dict("os.environ", {"HOME": str(fake_home), "CODEX_HOME": str(other_codex)}):
            for target in (fake_codex / "skills" / "skillflow", fake_agents / "skillflow", other_codex / "skills" / "skillflow"):
                with self.subTest(target=target):
                    with self.assertRaises(ValueError):
                        install(self.archive, digest, target, self.root)
                    self.assertFalse(target.exists())
            self.assertEqual(install(self.archive, digest, self.dest, self.root), "installed")
    def test_alternate_home_paths_rejected(self):
        digest = self.make_archive()
        alternate = self.root / "alternate-home"
        for target in (alternate / ".codex" / "skills" / "runtime", alternate / ".agents" / "skills" / "runtime"):
            target.parent.mkdir(parents=True, exist_ok=True)
            with self.assertRaises(ValueError):
                install(self.archive, digest, target, self.root)
            self.assertFalse(target.exists())
if __name__ == "__main__":
    unittest.main()

