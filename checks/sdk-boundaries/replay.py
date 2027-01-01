"""Replay regression tests against pinned vendor commits in temporary directories.

Verify the expected baseline failures, apply the local fix, and require all
replayed tests to pass without modifying the vendor checkout or test files.
"""

import argparse
import ntpath
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import zipfile
from io import BytesIO
from pathlib import Path, PureWindowsPath

if hasattr(ntpath, "isreserved"):
    is_reserved = ntpath.isreserved
else:
    def is_reserved(p):
        return PureWindowsPath(p).is_reserved()


ROOT = Path(__file__).resolve().parent
CASES = {
    "nvidia": (
        "2d427deaf1c4edb832fc853f61556d0ab761d2e3",
        "test_lfu_cancellation.py", 5,
        {"test_cancel_waiter", "test_cancel_owner", "test_cancel_owner_without_followers"},
    ),
    "palantir": (
        "00689d4ef4b067438694b2f273ed33927012b357",
        "test_page_iterator.py", 7,
        {"test_async_parity", "test_empty_terminal_page", "test_initial_token",
         "test_multiple_pages", "test_retry_after_fetch_error", "test_single_page"},
    ),
}

RUNNER = r"""
import os, re, sys, unittest
sys.path.insert(0, os.getcwd())
filename, count, phase, *expected = sys.argv[1:]
loader = unittest.TestLoader()
suite = loader.loadTestsFromName(filename.removesuffix(".py"))
if loader.errors:
    raise SystemExit("\n".join(loader.errors))

class Result(unittest.TestResult):
    def _exc_info_to_string(self, err, test):
        if issubclass(err[0], ImportError):
            raise SystemExit(str(err[1]))
        kind, exc, _ = err
        name = kind.__name__
        message = str(exc).strip()
        if not message or (issubclass(kind, AssertionError) and len(message.splitlines()) > 1):
            return name
        message = message.splitlines()[-1].strip()
        if re.search(r'[/\\]|\bFile\s+["\']|\bline\s+\d+|\bcalled from\b|\bcaller\b|Traceback \(', message, re.I):
            return name
        if len(message) > 160:
            message = message[:157] + "..."
        return f"{name}: {message}"

result = Result()
suite.run(result)
broken = {getattr(test, "test_case", test)._testMethodName
          for test, _ in result.errors + result.failures}
print(f"{phase}: {result.testsRun} tests, broken: {', '.join(sorted(broken)) or 'none'}")
for test, message in result.errors + result.failures:
    name = getattr(test, "test_case", test)._testMethodName
    print(f"  {name}: {message}")
if (result.testsRun != int(count) or result.skipped or result.expectedFailures
        or result.unexpectedSuccesses or broken != set(expected)):
    raise SystemExit("Unexpected unittest results")
"""


def git(cwd, *args, check=True):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    env.update(GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0", GIT_ALLOW_PROTOCOL="")
    return subprocess.run(["git", *args], cwd=cwd, env=env, check=check,
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=120)


def extract(repo, pin, work):
    data = git(repo, "archive", "--format=zip", pin, "foundry_sdk").stdout
    with zipfile.ZipFile(BytesIO(data)) as archive:
        for item in archive.infolist():
            parts = item.filename.removesuffix("/").split("/")
            mode = stat.S_IFMT(item.external_attr >> 16)
            if (parts[0] != "foundry_sdk" or item.orig_filename != item.filename
                    or any(p in ("", ".", "..") or "\\" in p or ":" in p
                           or p.endswith((" ", ".")) or is_reserved(p)
                           for p in parts)):
                raise ValueError("Unsafe archive path")
            if item.is_dir() and mode in (0, stat.S_IFDIR):
                continue
            if mode not in (0, stat.S_IFREG) or item.is_dir() or len(parts) < 2:
                raise ValueError("Non-regular archive entry")
            target = work.joinpath(*parts)
            target.parent.mkdir(parents=True, exist_ok=True)
            with archive.open(item) as source, target.open("xb") as dest:
                shutil.copyfileobj(source, dest)


def replay(vendor, repo):
    pin, test, count, broken = CASES[vendor]
    if git(repo, "rev-parse", "--verify", "HEAD").stdout.strip() != pin.encode():
        raise ValueError(f"{vendor}: expected HEAD {pin}")
    with tempfile.TemporaryDirectory() as directory:
        work = Path(directory).resolve()
        if git(work, "rev-parse", "--git-dir", check=False).returncode == 0:
            raise ValueError("Temporary directory is inside a Git repository")
        python = [sys.executable, "-I", "-B"]
        if vendor == "nvidia":
            python.append("-S")
            for name in ("interface.py", "lfu.py"):
                path = f"nemoguardrails/llm/cache/{name}"
                (work / path).parent.mkdir(parents=True, exist_ok=True)
                (work / path).write_bytes(git(repo, "show", f"{pin}:{path}").stdout)
        else:
            extract(repo, pin, work)
        shutil.copyfile(ROOT / vendor / test, work / test)
        for phase, expected in (("baseline", broken), ("patched", set())):
            if phase == "patched":
                git(work, "apply", "--", str(ROOT / vendor / "fix.patch"))
            subprocess.run([*python, "-c", RUNNER, test, str(count),
                            f"{vendor} {phase}", *sorted(expected)],
                           cwd=work, check=True, timeout=120)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("vendor", choices=CASES)
    parser.add_argument("checkout", type=Path)
    args = parser.parse_args()
    try:
        replay(args.vendor, args.checkout.resolve(strict=True))
    except (OSError, ValueError, zipfile.BadZipFile, subprocess.SubprocessError) as error:
        if isinstance(error, subprocess.CalledProcessError) and error.stderr:
            sys.exit(error.stderr.decode(errors="replace").strip())
        if isinstance(error, subprocess.TimeoutExpired):
            sys.exit(f"{args.vendor}: timed out")
        if isinstance(error, subprocess.CalledProcessError):
            sys.exit(f"{args.vendor}: subprocess failed ({error.returncode})")
        sys.exit(str(error))