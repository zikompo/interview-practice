"""Create a new problem set from a spec written in the PROBLEM_SET_PROMPT.md format.

    python3 tools/new_set.py stripe path/to/STRIPE_SPEC.md

Creates sets/<name>/ with SPEC.md and, for each "## Problem N: Title [Tag]" section,
problems/NN-slug/{README.md, solution.py (stub), tests/partK/NN.in|.out}.
Visible tests come from the Input/Output fenced blocks under each "### Part K".
Reference solutions and hidden tests are added afterwards (see CLAUDE.md, "add set").
An existing solution.py is never overwritten.
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

STUB = '''# Common imports, ready to use. Delete the ones you don't need before you call it done.
import bisect
import heapq
import itertools
import math
import re
import sys
from collections import Counter, OrderedDict, defaultdict, deque
from dataclasses import dataclass, field
from decimal import ROUND_HALF_UP, Decimal
from functools import cache, lru_cache, reduce


def main():
    lines = sys.stdin.read().splitlines()
    # TODO


if __name__ == "__main__":
    main()
'''

PROBLEM_HEADING = re.compile(r"^## Problem (\d+):\s*(.+?)\s*$", re.M)
PART_HEADING = re.compile(r"\n### Part (\d)[^\n]*\n")
FENCE = re.compile(r"```[^\n]*\n(.*?)```", re.S)
STOP_SECTIONS = ("\n### Constraints", "\n### Note", "\n### Notes")
STOPWORDS = {"a", "an", "the", "on", "of", "for", "and", "to", "in", "with"}


def slugify(number, title):
    title = re.sub(r"\[.*?\]", "", title).lower()
    words = [w for w in re.findall(r"[a-z0-9]+", title) if w not in STOPWORDS][:4]
    return f"{int(number):02d}-{'-'.join(words)}"


def split_problems(spec):
    """Yield (number, title, section_text) for each problem section."""
    matches = list(PROBLEM_HEADING.finditer(spec))
    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(spec)
        section = spec[m.start():end]
        section = re.split(r"\n---+\s*\n|\n## (?!Problem )", section)[0]
        yield m.group(1), m.group(2), section.strip()


def example_pairs(part_body, previous_inputs):
    for stop in STOP_SECTIONS:
        part_body = part_body.split(stop)[0]
    blocks = FENCE.findall(part_body)
    if "same input as above" in part_body.lower() and previous_inputs:
        return [(previous_inputs[0], blocks[0])] if blocks else []
    if len(blocks) % 2:
        raise ValueError("odd number of fenced blocks; every Input needs an Output")
    return list(zip(blocks[0::2], blocks[1::2]))


def build(set_name, spec_path):
    spec = Path(spec_path).read_text()
    set_dir = ROOT / "sets" / set_name
    (set_dir / "problems").mkdir(parents=True, exist_ok=True)
    (set_dir / "SPEC.md").write_text(spec)

    problems = list(split_problems(spec))
    if not problems:
        raise SystemExit("No '## Problem N: Title' sections found. Check the spec format.")

    for number, title, section in problems:
        pdir = set_dir / "problems" / slugify(number, title)
        pdir.mkdir(parents=True, exist_ok=True)
        readme = re.sub(r"^## ", "# ", section, count=1)
        readme = re.sub(r"\n### ", "\n## ", readme)
        (pdir / "README.md").write_text(readme + "\n")
        if not (pdir / "solution.py").exists():
            (pdir / "solution.py").write_text(STUB)

        pieces = PART_HEADING.split(section)  # [preamble, "1", body1, "2", body2, ...]
        part1_inputs = []
        summary = []
        for i in range(1, len(pieces), 2):
            part_no, body = pieces[i], pieces[i + 1]
            pairs = example_pairs(body, part1_inputs)
            if part_no == "1":
                part1_inputs = [inp for inp, _ in pairs]
            tdir = pdir / "tests" / f"part{part_no}"
            tdir.mkdir(parents=True, exist_ok=True)
            for n, (inp, out) in enumerate(pairs, 1):
                (tdir / f"{n:02d}.in").write_text(inp)
                (tdir / f"{n:02d}.out").write_text(out)
            summary.append(f"part{part_no}: {len(pairs)} example(s)")
        print(f"{pdir.relative_to(ROOT)}  " + ", ".join(summary))


def main():
    if len(sys.argv) != 3 or not re.fullmatch(r"[a-z0-9-]+", sys.argv[1]):
        raise SystemExit("usage: python3 tools/new_set.py <set-name, lowercase> <spec.md>")
    build(sys.argv[1], sys.argv[2])


if __name__ == "__main__":
    main()
