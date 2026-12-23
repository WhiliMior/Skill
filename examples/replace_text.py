"""A real, deliberately small CLI application for reproducible verification examples."""
import argparse
from pathlib import Path
p = argparse.ArgumentParser()
p.add_argument("directory", type=Path)
p.add_argument("--needle", default="before")
p.add_argument("--replacement", default="after")
p.add_argument("--simulate-no-effect", action="store_true")
a = p.parse_args()
original = (a.directory / "source.txt").read_text()
output = original if a.simulate_no_effect else original.replace(a.needle, a.replacement)
(a.directory / "result.txt").write_text(output)
