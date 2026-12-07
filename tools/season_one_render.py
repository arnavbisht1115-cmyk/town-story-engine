#!/usr/bin/env python3
"""Run a season-one render with one narrowly-scoped resource fallback.

Only retries at lower worker concurrency when the first render shows a known
memory/resource exhaustion signature or is killed with SIGKILL. Unknown errors
are returned unchanged for diagnosis; this script never edits story/assets.
"""
import argparse
import re
import subprocess
import sys
from pathlib import Path


RESOURCE_FAILURE = re.compile(
    r"out of memory|cannot allocate memory|memoryerror|oom[- ]?kill|"
    r"killed process|std::bad_alloc|failed to allocate.*memory",
    re.IGNORECASE,
)


def run_render(clip: str, jobs: int) -> tuple[int, str]:
    command = [sys.executable, "make_video.py", "final", clip, "--jobs", str(jobs)]
    print(f"\n[AUTO-REPAIR] Running render with --jobs {jobs}: {' '.join(command)}", flush=True)
    proc = subprocess.Popen(
        command,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    captured = []
    assert proc.stdout is not None
    for line in proc.stdout:
        print(line, end="", flush=True)
        captured.append(line)
    return_code = proc.wait()
    return return_code, "".join(captured)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--clip", required=True)
    parser.add_argument("--jobs", type=int, default=2)
    parser.add_argument("--fallback-jobs", type=int, default=1)
    args = parser.parse_args()

    if args.jobs < 1 or args.fallback_jobs < 1 or args.fallback_jobs >= args.jobs:
        parser.error("fallback-jobs must be positive and lower than jobs")

    code, log = run_render(args.clip, args.jobs)
    if code == 0:
        print("[AUTO-REPAIR] Render completed on the first attempt.", flush=True)
        return 0

    # SIGKILL (-9) / shell exit 137 are common runner-level OOM signatures.
    resource_kill = code in (-9, 137)
    if not resource_kill and not RESOURCE_FAILURE.search(log):
        print(
            f"[AUTO-REPAIR] No safe known fix matches this failure (exit {code}); "
            "stopping for diagnosis instead of guessing.",
            flush=True,
        )
        return code if code > 0 else 1

    print(
        "[AUTO-REPAIR] Recognised a resource-exhaustion failure. "
        f"Retrying this episode once with --jobs {args.fallback_jobs}.",
        flush=True,
    )
    retry_code, _ = run_render(args.clip, args.fallback_jobs)
    if retry_code == 0:
        print("[AUTO-REPAIR] Lower-concurrency render succeeded.", flush=True)
        return 0

    print(
        f"[AUTO-REPAIR] Safe fallback also failed (exit {retry_code}); "
        "stopping for manual diagnosis.",
        flush=True,
    )
    return retry_code if retry_code > 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
