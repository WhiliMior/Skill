#!/usr/bin/env python3
"""Install SHA-pinned SkillFlow source into an explicit approved workspace only."""
import argparse
import hashlib
import io
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import sys
import tarfile
import tempfile

MAX_ARCHIVE = 64 * 1024 * 1024
MAX_UNPACKED = 128 * 1024 * 1024
def sha(data):
    return hashlib.sha256(data).hexdigest()

def safe_path(name):
    if (not name or "\\" in name or ":" in name or "\x00" in name
            or PurePosixPath(name).is_absolute()
            or any(p in ("", ".", "..") for p in name.split("/"))):
        raise ValueError(f"unsafe archive member: {name!r}")
    return name

def explicit_path(value, label):
    path = Path(value)
    if ".." in path.parts:
        raise ValueError(f"{label} must not contain parent traversal")
    path = path.absolute()
    if any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError(f"{label} must not traverse symlinks")
    return path.resolve(strict=False)

def inside(path, root):
    return path == root or root in path.parents

def protected_location(path):
    homes = {Path.home().resolve()}
    if os.environ.get("HOME"):
        homes.add(Path(os.environ["HOME"]).resolve())
    try:
        import pwd
        homes.add(Path(pwd.getpwuid(os.getuid()).pw_dir).resolve())
    except (ImportError, KeyError, AttributeError):
        pass
    roots = {home / ".codex" for home in homes}
    roots.update(home / ".agents" / "skills" for home in homes)
    if os.environ.get("CODEX_HOME"):
        roots.add(Path(os.environ["CODEX_HOME"]).resolve())
    if any(inside(path, root.resolve()) for root in roots):
        return True
    # Conventional paths remain protected under alternative or synthetic homes.
    parts = path.parts
    return ".codex" in parts or any(parts[i:i+2] == (".agents", "skills") for i in range(len(parts)-1))

def existing_contents(root):
    entries = {}
    for path in root.rglob("*"):
        if path.is_symlink():
            raise ValueError("existing destination contains a symlink")
        if path.is_file():
            entries[path.relative_to(root).as_posix()] = sha(path.read_bytes())
        elif not path.is_dir():
            raise ValueError("existing destination contains a special file")
    return entries

def install(archive, expected_sha, dest, workspace):
    archive = Path(archive)
    workspace = explicit_path(workspace, "workspace")
    dest = explicit_path(dest, "destination")
    if not workspace.is_dir() or dest == workspace or workspace not in dest.parents:
        raise ValueError("destination must be strictly inside the explicit existing workspace")
    if protected_location(workspace) or protected_location(dest):
        raise ValueError("this helper cannot install into global configuration or skill paths")
    if not dest.parent.is_dir():
        raise ValueError("destination parent must already exist")
    if not re.fullmatch(r"[0-9a-fA-F]{64}", expected_sha):
        raise ValueError("expected SHA must be a 64-character hex digest")
    if archive.is_symlink() or not archive.is_file() or archive.stat().st_size > MAX_ARCHIVE:
        raise ValueError("archive must be an ordinary file within size limit")
    blob = archive.read_bytes()
    if len(blob) > MAX_ARCHIVE or sha(blob) != expected_sha.lower():
        raise ValueError("archive SHA mismatch")
    expected = {}
    staged = Path(tempfile.mkdtemp(prefix=".skill-bootstrap-", dir=dest.parent))
    total = 0
    try:
        with tarfile.open(fileobj=io.BytesIO(blob), mode="r:*") as tf:
            for member in tf:
                name = safe_path(member.name)
                if not member.isfile() or name in expected:
                    raise ValueError("only unique ordinary files allowed")
                total += member.size
                if member.size < 0 or total > MAX_UNPACKED:
                    raise ValueError("archive exceeds unpacked size limit")
                data = tf.extractfile(member).read(member.size + 1)
                if len(data) != member.size:
                    raise ValueError("archive member size mismatch")
                path = staged / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
                expected[name] = sha(data)
        required = {"README.md", "tools/skillflow.py", "skills/route-task/SKILL.md",
                    "skills/verify-delivery/SKILL.md", "skills/left-shift/SKILL.md"}
        if not required <= set(expected):
            raise ValueError("archive missing the SkillFlow entry points")
        if dest.exists():
            if not dest.is_dir() or dest.is_symlink() or existing_contents(dest) != expected:
                raise ValueError("destination differs; choose a new versioned directory")
            return "already-installed"
        # Reserve exclusively. An interrupted copy leaves an incomplete version and
        # cannot falsely report success. The workspace is caller-controlled.
        dest.mkdir(mode=0o700, exist_ok=False)
        for name in expected:
            path = dest / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as out:
                out.write((staged / name).read_bytes())
        if existing_contents(dest) != expected:
            raise ValueError("installed files did not match the reviewed archive")
        return "installed"
    finally:
        if staged.exists():
            shutil.rmtree(staged)

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--archive", required=True)
    p.add_argument("--sha256", required=True)
    p.add_argument("--workspace", required=True, help="existing authorized workspace root")
    p.add_argument("--dest", required=True)
    a = p.parse_args(argv)
    try:
        print(install(a.archive, a.sha256, a.dest, a.workspace))
        return 0
    except (ValueError, OSError, tarfile.TarError) as error:
        print(str(error), file=sys.stderr)
        return 2
if __name__ == "__main__":
    sys.exit(main())

