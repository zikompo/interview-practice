"""Runs inside the Vercel Sandbox VM (stdlib only). Not imported by the app.

    python3 sandbox_harness.py manifest.json

The manifest lists the solution and prelude.py paths, per-test input files, timeout and budget. Expected
outputs never enter the VM: for each test this prints back its status, runtime and a
sha256 of the normalized stdout. Visible tests also return stdout/stderr so the server can
show them; hidden tests return stdout only when marked keep_stdout (small ones, so the
server can reveal a first failure). Output is one JSON list on stdout.
"""
import hashlib
import json
import subprocess
import sys
import time

MAX_VISIBLE_CHARS = 100_000
MAX_STDERR_LINES = 8


def normalize(text):
    """Must match run.normalize()."""
    lines = [line.rstrip() for line in text.splitlines()]
    while lines and not lines[-1]:
        lines.pop()
    return lines


def digest(lines):
    return hashlib.sha256("\n".join(lines).encode()).hexdigest()


def run_test(manifest, test):
    env = {"PRACTICE_PART": str(test["part"]), "PATH": "/usr/local/bin:/usr/bin:/bin"}
    start = time.perf_counter()
    try:
        with open(test["input"], "rb") as stdin:
            proc = subprocess.run(
                [sys.executable, manifest["prelude"], manifest["solution"]],
                stdin=stdin,
                capture_output=True,
                timeout=manifest["timeout"],
                env=env,
                cwd=manifest["workdir"],
            )
    except subprocess.TimeoutExpired:
        return {"status": "TIMEOUT", "seconds": time.perf_counter() - start}
    seconds = time.perf_counter() - start
    lines = normalize(proc.stdout.decode(errors="replace"))
    result = {"seconds": seconds}
    if not test["hidden"] or test.get("keep_stdout"):
        result["stdout"] = "\n".join(lines)[:MAX_VISIBLE_CHARS]

    if proc.returncode != 0:
        result["status"] = "CRASH"
        if not test["hidden"]:
            stderr = proc.stderr.decode(errors="replace").strip().splitlines()
            result["stderr"] = "\n".join(stderr[-MAX_STDERR_LINES:])
        return result

    result["status"] = "DONE"
    result["sha256"] = digest(lines)
    return result


def main():
    with open(sys.argv[1]) as f:
        manifest = json.load(f)
    results = []
    start = time.perf_counter()
    for test in manifest["tests"]:
        if time.perf_counter() - start > manifest["budget"]:
            results.append({"status": "SKIPPED", "seconds": 0.0})
        else:
            results.append(run_test(manifest, test))
    print(json.dumps(results))


if __name__ == "__main__":
    main()
