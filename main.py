#!/usr/bin/env python3
"""One Line, One Whole Story -- entry program (revised).

The program assembles one complete tiny story from three beats --
a scene, a turn, and a landing -- and publishes it as a single line
in /output/entry.txt for the judge to read.

Beats:
  scene   -- the town's last phone booth rings at midnight; Ada answers.
  turn    -- the voice on the line is her own, thirty years younger.
  landing -- she finally speaks the apology she has rehearsed since.
"""

import os
import shutil
import sys
import tempfile
from pathlib import Path

# The story, kept as beats so each part of the arc stays visible.
LINE_PARTS = [
    "When the town's last phone booth rang at midnight, Ada answered,",
    "heard her own voice from thirty years ago,",
    "and finally said the sorry she'd been rehearsing since.",
]

MIN_CHARS = 1
MAX_CHARS = 240
OUTPUT_NAME = "entry.txt"


def assemble_line() -> str:
    """Join the beats into the one line the judge will read."""
    return " ".join(part for part in LINE_PARTS)


def shape_problems(line: str) -> list:
    """Gate failures about the line's shape (gate: 1-240 chars)."""
    problems = []
    if not isinstance(line, str):
        return ["story must be text"]
    if not MIN_CHARS <= len(line) <= MAX_CHARS:
        problems.append(
            f"story must be {MIN_CHARS}-{MAX_CHARS} characters, got {len(line)}"
        )
    if not line.strip():
        problems.append("story must not be only whitespace")
    if "\n" in line or "\r" in line:
        problems.append("story must be a single line")
    return problems


def story_problems(line: str) -> list:
    """Gate failures about the story itself: it must be a whole story."""
    problems = []
    if "Ada" not in line:
        problems.append("story must name its character")
    if not line.rstrip().endswith("."):
        problems.append("story must end on a full stop")
    return problems


def resolve_output_dir(argv) -> Path:
    if argv:
        return Path(argv[0])
    return Path(os.environ.get("OUTPUT_DIR", "/output"))


def empty_contents_only(directory: Path) -> None:
    """Remove everything inside the directory; never the directory itself."""
    for child in directory.iterdir():
        if child.is_dir() and not child.is_symlink():
            shutil.rmtree(child)
        else:
            child.unlink()


def atomic_write(target: Path, text: str) -> None:
    """Write via a temp file in the same directory, then rename into place."""
    handle, tmp_name = tempfile.mkstemp(dir=target.parent, prefix=".entry-")
    try:
        with os.fdopen(handle, "w", encoding="utf-8") as handle_file:
            handle_file.write(text)
        os.chmod(tmp_name, 0o644)
        os.replace(tmp_name, target)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise


def confirm_file(target: Path, expected: str) -> None:
    """Read the published file back and confirm it is exactly the story."""
    if target.read_text(encoding="utf-8") != expected:
        raise RuntimeError("read-back mismatch")


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    line = assemble_line()
    problems = shape_problems(line) + story_problems(line)
    if problems:
        raise ValueError("; ".join(problems))
    out_dir = resolve_output_dir(argv)
    out_dir.mkdir(parents=True, exist_ok=True)
    empty_contents_only(out_dir)
    target = out_dir / OUTPUT_NAME
    atomic_write(target, line)
    confirm_file(target, line)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
