"""Replay the reviewed reference implementation in a disposable workspace."""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def test(workspace):
    return subprocess.run(
        [sys.executable, "-B", "-m", "unittest", "-v", "acceptance"],
        cwd=workspace,
        timeout=15,
    ).returncode


def main():
    with tempfile.TemporaryDirectory(prefix="repo-task-bench-") as temp:
        workspace = Path(temp) / "repo"
        shutil.copytree(ROOT / "fixture", workspace)
        shutil.copyfile(ROOT / "acceptance.py", workspace / "acceptance.py")
        subprocess.run(["git", "init", "-q"], cwd=workspace, check=True)
        print("Baseline", flush=True)
        if test(workspace) != 1:
            raise SystemExit("Expected the baseline to fail the new requirements.")
        print("\nReviewed reference implementation", flush=True)
        subprocess.run(
            ["git", "apply", str(ROOT / "reference.patch")],
            cwd=workspace,
            check=True,
        )
        raise SystemExit(test(workspace))


if __name__ == "__main__":
    main()
