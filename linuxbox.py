"""Windows launches this runner in Debian as nobody, outside Bubblewrap."""
import html
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from uuid import uuid4

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "results"
MIB = 1024 * 1024
SKIP = {".git", ".env", ".venv", "__pycache__", "node_modules", "target",
        "build", "build-linuxbox", "results"}
LIMITS = {"timeout_seconds": (300, 3600), "memory_mb": (2048, 8192),
          "cpu_seconds": (120, 3600)}
MODES = ("shell", "check", "build", "run", "test")
CHECK = """set -eu
id
test "$(id -u)" != 0
test ! -e /mnt/c
test ! -e /mnt/d
test ! -e /root
test ! -e /etc/shadow
test ! -w /usr
test ! -w /source
test -w /work
python3 -c 'import socket,sys; sys.exit(bool({n for _,n in socket.if_nameindex()} - {"lo"}))'
echo "LinuxBox checks passed"
"""


def settings(project):
    path = project / "linuxbox.json" if project else None
    config = {}
    if path and path.exists():
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 16384:
            raise ValueError("Expected a regular linuxbox.json under 16 KiB")
        config = json.loads(path.read_text(encoding="utf-8-sig"))
    allowed = set(LIMITS) | {"exclude", "build", "run", "test"}
    if not isinstance(config, dict) or set(config) - allowed:
        raise ValueError("Unknown option or invalid object in linuxbox.json")
    for key, (default, maximum) in LIMITS.items():
        value = config.setdefault(key, default)
        if type(value) is not int or not 1 <= value <= maximum:
            raise ValueError(f"{key} must be an integer from 1 to {maximum}")
    for key in ("exclude", "build", "run", "test"):
        if key in config:
            items = config[key]
            if (not isinstance(items, list) or (not items and key != "exclude")
                    or not all(isinstance(x, str) and x and "\0" not in x for x in items)):
                raise ValueError(f"{key} must be an array of nonempty strings")
    return config


def snapshot(project, source, config):
    excluded = SKIP.union(config.get("exclude", []))
    size = 0
    for folder, dirs, files in os.walk(project, onerror=raise_error):
        base = Path(folder)
        dirs[:] = [d for d in dirs if d not in excluded and not (base / d).is_symlink()]
        dest = source / base.relative_to(project)
        dest.mkdir(exist_ok=True)
        for name in files:
            item = base / name
            if (name in excluded or name.startswith(".env.")
                    or item.is_symlink() or not item.is_file()):
                continue
            size += item.stat().st_size
            if size > 512 * MIB:
                raise ValueError("Project exceeds 512 MiB. Add large folders to exclude.")
            shutil.copy(item, dest / name)
            (dest / name).chmod(0o700 if os.access(item, os.X_OK) else 0o600)


def raise_error(error):
    raise error


def commands(work, mode, config):
    if mode == "shell":
        return [["bash", "--norc", "-i"]]
    if mode == "check":
        return [["bash", "-ec", CHECK]]
    build, run, test = [], [], []
    if (work / "CMakeLists.txt").exists():
        build = [["cmake", "-S", ".", "-B", "build-linuxbox"],
                 ["cmake", "--build", "build-linuxbox", "-j2"]]
        test = [["ctest", "--test-dir", "build-linuxbox", "--output-on-failure",
                 "--no-tests=error"]]
    elif (work / "Cargo.toml").exists():
        build = [["cargo", "build", "--offline"]]
        run = [["cargo", "run", "--offline"]]
        test = [["cargo", "test", "--offline"]]
    elif (work / "main.rs").exists():
        build = [["rustc", "main.rs", "-o", "app"]]
        run = [["./app"]]
        test = [["rustc", "--test", "main.rs", "-o", "rust-tests"], ["./rust-tests"]]
    elif any(work.glob("*.py")):
        build = [["python3", "-m", "compileall", "-q", "."]]
        run = [["python3", "main.py"]]
        test = [["python3", "-c", "import unittest,sys; "
                 "s=unittest.defaultTestLoader.discover('.'); "
                 "sys.exit('No Python tests found') if not s.countTestCases() else "
                 "sys.exit(int(not unittest.TextTestRunner(verbosity=2).run(s).wasSuccessful()))"]]
    if "build" in config:
        build = [config["build"]]
    steps = {"build": build, "run": run, "test": test}[mode]
    if mode in config:
        steps = [config[mode]]
    if not steps:
        raise ValueError(f"Define {mode} as an argument array in linuxbox.json")
    return (build if mode != "build" else []) + steps


def export_file(work, requested, result):
    devices = {"CON", "PRN", "AUX", "NUL"}
    devices.update(f"{p}{i}" for p in ("COM", "LPT") for i in range(10))
    parts = requested.split("/")
    for part in parts:
        if (not re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.-]{0,119}", part)
                or part.endswith(".") or part.split(".")[0].upper() in devices):
            raise ValueError("Use a relative artifact path with simple names and forward slashes")
    item = work
    for part in parts:
        item = item / part
        if item.is_symlink():
            raise ValueError("Export refuses symlinks")
    info = item.stat()
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1 or info.st_size > 64 * MIB:
        raise ValueError("Export requires a single regular file up to 64 MiB")
    dest = result / "artifacts"
    dest.mkdir()
    shutil.copyfile(item, dest / item.name)
    return f"artifacts/{item.name}"


def report(folder, data, output):
    text = json.dumps(data, indent=2)
    (folder / "test-results.json").write_text(text + "\n", encoding="utf-8")
    (folder / "execution.log").write_text(output, encoding="utf-8")
    color = "#156244" if data["exit_code"] == 0 else "#a32a29"
    page = f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">
<title>LinuxBox | {data['status']}</title>
<style>body{{font:16px system-ui;margin:5% auto;width:90%;max-width:960px;color:#19334b}}
h1{{color:{color}}}pre{{padding:1rem;background:#f0f5fa;white-space:pre-wrap;overflow-wrap:anywhere}}</style>
<h1>LinuxBox &middot; {data['status']}</h1><p>{html.escape(data['project'])} &middot; {data['mode']}
 &middot; {data['duration_seconds']} seconds &middot; exit {data['exit_code']}</p>
<h2>Execution log</h2><pre>{html.escape(output)}</pre>
<details><summary>Run details</summary><pre>{html.escape(text)}</pre></details></html>"""
    (folder / "test-report.html").write_text(page, encoding="utf-8")


def execute(source, work, mode, config, output, stages):
    steps = commands(work, mode, config)
    deadline = time.monotonic() + config["timeout_seconds"]
    for step in steps:
        args = ["bash", str(ROOT / "launch.sh"), str(source), str(work), *step]
        if mode == "shell":
            print("Temporary LinuxBox session. Unexported changes disappear on exit.", flush=True)
            return subprocess.call(args)
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            return 124
        memory = config["memory_mb"] * MIB
        cpu = config["cpu_seconds"]
        args = ["timeout", "-k", "2", f"{max(0.001, remaining):.3f}s", "prlimit",
                f"--as={memory}:{memory}", f"--cpu={cpu}:{cpu}", "--", *args]
        tool = Path(step[0]).name
        if "/" not in step[0] and not shutil.which(step[0], path="/usr/bin:/bin"):
            raise ValueError(f"Missing {tool}. Check Setup.cmd doctor and the project command.")
        started = time.monotonic()
        with subprocess.Popen(args, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              stdin=subprocess.DEVNULL) as process:
            while chunk := process.stdout.read1(65536):
                sys.stdout.buffer.write(chunk)
                sys.stdout.buffer.flush()
                output.extend(chunk[:max(0, MIB + 1 - len(output))])
            code = process.wait()
        code = code if code >= 0 else 128 - code
        stages.append({"tool": tool, "exit_code": code,
                       "seconds": round(time.monotonic() - started, 3)})
        if code:
            return code
    return 0


def run(project, mode, artifact=""):
    if mode not in MODES:
        raise ValueError("Choose shell, check, build, run or test")
    if os.geteuid() == 0:
        raise ValueError("Use LinuxBox.cmd to run as an unprivileged user")
    for tool in ("bwrap", "prlimit", "timeout"):
        if not shutil.which(tool):
            raise ValueError(f"Missing {tool}. Run Setup.cmd install")
    if project and not project.is_dir():
        raise ValueError(f"Select a project directory. Cannot open {project}")
    if project and (project == RESULTS or RESULTS in project.parents):
        raise ValueError("Select a source folder outside LinuxBox/results")
    config = settings(project)
    start = time.monotonic()
    stamp = datetime.now(timezone.utc)
    output = bytearray()
    result = None
    data = {"project": project.name if project else "empty", "mode": mode,
            "started_utc": stamp.isoformat(), "steps": []}
    if mode != "shell" or artifact:
        if RESULTS.is_symlink():
            raise ValueError("Results directory must not be a symlink")
        result = RESULTS / (stamp.strftime("%Y%m%dT%H%M%SZ-") + uuid4().hex[:8])
        result.mkdir(parents=True)
    try:
        with tempfile.TemporaryDirectory(prefix="linuxbox-", dir="/tmp") as tmp:
            source, work = Path(tmp) / "source", Path(tmp) / "work"
            source.mkdir()
            if project:
                snapshot(project, source, config)
            shutil.copytree(source, work)
            code = execute(source, work, mode, config, output, data["steps"])
            if not code and artifact:
                data["artifact"] = export_file(work, artifact, result)
    except (ValueError, OSError) as error:
        print(f"LinuxBox: {error}", file=sys.stderr)
        output.extend(f"\n{error}\n".encode())
        code = 2
    if result:
        status = "passed" if not code else "timeout" if code == 124 else "failed"
        elapsed = round(time.monotonic() - start, 3)
        data.update(exit_code=code, status=status, duration_seconds=elapsed)
        log = output[:MIB].decode(errors="replace")
        report(result, data, log + ("\n[log truncated]" if len(output) > MIB else ""))
        if code == 124:
            print("Timeout or tool returned 124. Check timeout_seconds.", file=sys.stderr)
        print(f"{status} | {result / 'test-report.html'}", flush=True)
    return code


def menu():
    while True:
        print("\nLinuxBox   1 Shell   2 Check   3 Build   4 Run   5 Test"
              "   6 Doctor   7 Reports   0 Exit")
        choice = input("Choose an action: ").strip()
        if choice == "7":
            for item in sorted(RESULTS.glob("*/test-report.html"), reverse=True)[:10]:
                print(item)
            continue
        if choice == "0":
            return 0
        if choice == "6":
            subprocess.run(["bash", "setup.sh"], env={**os.environ, "profile": "doctor"})
            continue
        if choice not in ("1", "2", "3", "4", "5"):
            continue
        mode = MODES[int(choice) - 1]
        path = input("Windows project path (Enter for empty): ").strip().strip('"')
        try:
            project = None
            if path:
                project = Path(subprocess.check_output(["wslpath", "-u", path], text=True).strip())
            artifact = input("File to export relative to /work (Enter for none): ").strip()
            run(project, mode, artifact)
        except (OSError, ValueError, subprocess.CalledProcessError) as error:
            print(error)


if __name__ == "__main__":
    try:
        action = os.getenv("LINUXBOX_MODE") or "shell"
        path = os.getenv("LINUXBOX_SOURCE")
        sys.exit(menu() if action == "menu" else
                 run(Path(path) if path else None, action, os.getenv("LINUXBOX_EXPORT", "")))
    except (OSError, ValueError) as error:
        sys.exit(f"LinuxBox: {error}")
    except (EOFError, KeyboardInterrupt):
        sys.exit(130)
