"""Run a submission against a problem's tests inside a throwaway Vercel Sandbox VM.

Used by the hosted site (server.py) so submitted code never runs inside the Vercel
function. Each run boots a 1-vCPU microVM with no network access, uploads the code, the
test inputs, sandbox_harness.py and prelude.py, runs the harness, and destroys the VM. Expected
outputs stay here: the VM reports a hash of each output, and this module compares it.

Auth comes from the deployment's OIDC token on Vercel, or VERCEL_OIDC_TOKEN locally
(`vercel env pull` writes it to .env.local).
"""
import hashlib
import json
from pathlib import Path

from run import Result, collect_tests, diff_detail, resolve_problem, shown

HERE = Path(__file__).resolve().parent
HARNESS = HERE / "sandbox_harness.py"
PRELUDE = HERE / "prelude.py"
WORKDIR = "/vercel/sandbox"
IMAGE = "vercel/sandbox/python:3.14"
VM_TIME_LIMIT_SECONDS = 90


def _digest(lines):
    """Must match sandbox_harness.digest()."""
    return hashlib.sha256("\n".join(lines).encode()).hexdigest()


def run_tests_in_sandbox(set_name, problem, code, part=None, hidden=False, timeout=6.0, budget=40.0,
                         extra_tests=()):
    """Same contract as run.run_tests(), but executes `code` in a Vercel Sandbox."""
    from vercel.sandbox import NetworkPolicy, SandboxResources
    from vercel.sandbox.sync import create_sandbox

    name = resolve_problem(set_name, problem)
    tests = collect_tests(set_name, name, part, hidden) + list(extra_tests)
    manifest = {
        "solution": f"{WORKDIR}/solution.py",
        "prelude": f"{WORKDIR}/prelude.py",
        "workdir": WORKDIR,
        "timeout": timeout,
        "budget": budget,
        "tests": [
            {"input": f"{WORKDIR}/tests/{i:03d}.in", "part": t.part, "hidden": t.hidden,
             "keep_stdout": t.hidden and t.showable()}
            for i, t in enumerate(tests)
        ],
    }

    with create_sandbox(
        image=IMAGE,
        resources=SandboxResources(vcpus=1),
        network_policy=NetworkPolicy.deny_all(),
        persistent=False,
        execution_time_limit=VM_TIME_LIMIT_SECONDS,
    ) as sandbox:
        with sandbox.fs.batch() as batch:
            batch.write_bytes(f"{WORKDIR}/solution.py", code.encode())
            batch.write_bytes(f"{WORKDIR}/harness.py", HARNESS.read_bytes())
            batch.write_bytes(f"{WORKDIR}/prelude.py", PRELUDE.read_bytes())
            batch.write_bytes(f"{WORKDIR}/manifest.json", json.dumps(manifest).encode())
            for i, test in enumerate(tests):
                batch.write_bytes(f"{WORKDIR}/tests/{i:03d}.in", test.in_path.read_bytes())
        proc = sandbox.run_process(
            "python3", [f"{WORKDIR}/harness.py", f"{WORKDIR}/manifest.json"],
            cwd=WORKDIR, capture_output=True,
        )
    if proc.returncode != 0:
        raise RuntimeError(f"sandbox harness failed: {(proc.stderr or '')[-500:]}")
    reports = json.loads(proc.stdout)

    results = []
    for test, report in zip(tests, reports):
        status, seconds = report["status"], report["seconds"]
        expected = test.expected_lines()
        actual = report["stdout"].split("\n") if report.get("stdout") else []
        detail = ""
        if status == "DONE":
            # Pass/fail goes by hash, so truncated stdout can't cause a false FAIL.
            if expected is None:
                status = "RAN"
            else:
                status = "PASS" if report["sha256"] == _digest(expected) else "FAIL"
            if status == "FAIL" and not test.hidden:
                detail = diff_detail(expected, actual)
        elif not test.hidden:
            detail = report.get("stderr", "")
        extra = {} if status == "SKIPPED" else shown(test, expected, actual)
        results.append(Result(test.in_path.stem, test.part, test.hidden, status, seconds, detail,
                              **({"custom": test.custom} | extra)))
    return results
