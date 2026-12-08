#!/usr/bin/env python3
"""Render one staged episode with explicit quality controls and bounded recovery."""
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


def run_render(clip: str, jobs: int, res: str, samples: int, quality: str) -> tuple[int, str]:
    clip_dir = Path("bounce") / "clips" / clip
    command = [
        sys.executable, "bounce/tools/story_render.py", str(clip_dir),
        "--res", res, "--samples", str(samples), "--quality", quality, "--jobs", str(jobs),
    ]
    print(f"\n[PILOT] Render settings: {res}, {samples} samples, {quality}, segment jobs={jobs}", flush=True)
    print("[PILOT] " + " ".join(command), flush=True)
    proc = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True, bufsize=1)
    captured = []
    assert proc.stdout is not None
    for line in proc.stdout:
        print(line, end="", flush=True)
        captured.append(line)
    return proc.wait(), "".join(captured)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--clip", required=True)
    parser.add_argument("--jobs", type=int, default=1)
    parser.add_argument("--fallback-jobs", type=int, default=0)
    parser.add_argument("--res", default="1080x1920")
    parser.add_argument("--samples", type=int, default=8)
    parser.add_argument("--quality", choices=("preview", "final"), default="preview")
    args = parser.parse_args()
    if args.jobs < 1 or args.fallback_jobs < 0 or (args.fallback_jobs and args.fallback_jobs >= args.jobs):
        parser.error("fallback-jobs must be zero or positive and lower than jobs")

    code, log = run_render(args.clip, args.jobs, args.res, args.samples, args.quality)
    if code == 0:
        print("[PILOT] Render completed.", flush=True)
        return 0

    resource_kill = code in (-9, 137) or bool(RESOURCE_FAILURE.search(log))
    if not resource_kill or not args.fallback_jobs:
        print(f"[PILOT] Stopping without speculative changes (exit {code}).", flush=True)
        return code if code > 0 else 1

    print(f"[PILOT] Resource failure detected; retrying once with {args.fallback_jobs} segment job(s).", flush=True)
    retry_code, _ = run_render(args.clip, args.fallback_jobs, args.res, args.samples, args.quality)
    return retry_code if retry_code > 0 else (0 if retry_code == 0 else 1)


if __name__ == "__main__":
    raise SystemExit(main())
