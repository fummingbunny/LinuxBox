# LinuxBox

Run Linux command-line tools on Windows in a disposable Debian workspace. Bubblewrap isolates each session inside WSL 2. You can edit, build and test a copy of a Windows project. Unexported workspace changes disappear on exit. Automated runs save reports under `results/`.

Already set up? Double-click `LinuxBox.cmd` for an empty shell or drag a folder onto it. Type `exit` to leave.

## Quick start

Download the **entire** project as described in section 3. Open PowerShell in the LinuxBox directory. On a fresh PC, first complete section 1. Use the setup commands below or the manual package commands in section 2.

```powershell
.\Setup.cmd doctor
.\Setup.cmd install
.\Setup.cmd cpp
.\LinuxBox.cmd . check
.\LinuxBox.cmd examples\python run greeting.txt
.\LinuxBox.cmd examples\cpp test
```

Expect a list of installed tool paths, `LinuxBox checks passed`, `Hello from LinuxBox` and a passing CTest summary. Open the newest folder in `results` for the HTML report. The Python run also saves `artifacts\greeting.txt`. Each invocation gets its own folder.

Double-click `Menu.cmd` for shell, isolation check, build, run, test, prerequisite checks and recent report paths. Enter an absolute Windows project path when prompted. Press Enter to skip export. Use `0` to quit. The original `LinuxBox.cmd` shortcut still opens a shell.

| Setup command | Effect |
| --- | --- |
| `.\Setup.cmd doctor` | Checks Debian, WSL 2 kernel and required tools. Optional missing profiles are listed separately. |
| `.\Setup.cmd install` | Installs baseline Debian packages. If Debian is absent, run as administrator to request WSL and Debian installation, complete first launch, then repeat. |
| `.\Setup.cmd cpp` | Baseline plus CMake, compiler and Make. |
| `.\Setup.cmd keyguardian` | C++ plus SoftHSM2 and OpenSSL development packages. |
| `.\Setup.cmd rust` | Baseline plus Rust, Cargo and build tools. |

Only installation commands update apt and install packages as Debian root. Inspect `setup.sh` first and keep these scripts in a trusted folder. Normal runs use the Debian `nobody` account. Setup needs internet. Project commands run offline.

## 1. Prepare Windows

Use an x64 PC with Windows 11 or Windows 10 version 2004 (build 19041) or newer for the commands below. The tested Linux environment is Debian 13 on WSL 2 with Bubblewrap 0.12.0. You need internet for installation and administrator access for initial WSL setup.

1. Press **Win + R**, enter `winver` and check the build. Use Windows Update if needed.
2. Open **Task Manager > Performance > CPU**. Check that **Virtualization** is enabled. If disabled, go to **Settings > System > Recovery > Advanced startup > Restart now** on Windows 11. On Windows 10, look under **Update & Security > Recovery**. Choose **Troubleshoot > Advanced options > UEFI Firmware Settings > Restart**. Enable Intel VT-x or AMD SVM using your PC manufacturer's instructions, save and restart.
3. Open PowerShell and run `wsl.exe --list --verbose`. If Debian already shows version 2, skip to step 2 below. Otherwise open **PowerShell as Administrator** and install Debian if missing.

```powershell
wsl.exe --install -d Debian
```

Restart Windows if prompted. Open **Debian** from Start, finish initialization and create a Linux username and password if asked. Password entry is invisible. Type `exit` to return to Windows.

In PowerShell, update WSL and check the distribution.

```powershell
wsl.exe --update
wsl.exe --list --verbose
```

The launcher expects the distribution name `Debian` and version `2`. If Debian shows version 1, back up important Linux files, run `wsl.exe --set-version Debian 2` and check again. An existing Ubuntu installation can stay in place.

See Microsoft's [WSL installation guide](https://learn.microsoft.com/en-us/windows/wsl/install) and [WSL commands](https://learn.microsoft.com/en-us/windows/wsl/basic-commands).

## 2. Install Linux packages

Run the following in **Windows PowerShell**, outside LinuxBox. These commands install packages into your WSL Debian distribution. The shell uses Bash, coreutils, Bubblewrap and setpriv from util-linux. The isolation check also uses Python 3.

```powershell
wsl.exe -d Debian -u root -- apt-get update
wsl.exe -d Debian -u root -- apt-get install -y bash coreutils bubblewrap util-linux python3 grep diffutils
wsl.exe -d Debian -- cat /etc/debian_version
wsl.exe -d Debian -- bwrap --version
wsl.exe -d Debian -- setpriv --version
wsl.exe -d Debian -- python3 --version
```

For C/C++ builds and the automated CMake test mode, also install the compiler, Make and CMake (including CTest).

```powershell
wsl.exe -d Debian -u root -- apt-get install -y build-essential cmake
```

For **KeyGuardian-hsm-bridge**, install both groups above plus SoftHSM2, OpenSSL 3 and their development headers.

```powershell
wsl.exe -d Debian -u root -- apt-get install -y softhsm2 libsofthsm2-dev openssl libssl-dev
```

## 3. Get LinuxBox

If you already have the folder, skip the download. Otherwise extract the project ZIP, or copy the entire project folder to Windows. Keep the full directory structure, including `linuxbox.py`, `launch.sh`, `setup.sh` and the CMD files. Preserve LF line endings in shell scripts. Python 3.10 or newer is required. For ZIP access, open [the public repository](https://github.com/fummingbunny/LinuxBox) and select **Code > Download ZIP**. Rename the extracted LinuxBox-main folder to LinuxBox. The examples use `D:\Agentic_Projects\LinuxBox`. Substitute your actual directory if different.

Alternatively, install [Git for Windows](https://git-scm.com/download/win) with the default options, reopen PowerShell and run the following once. Choose an empty destination.

```powershell
git --version
git clone https://github.com/fummingbunny/LinuxBox.git D:\Agentic_Projects\LinuxBox
```

## 4. Verify the installation

Open regular PowerShell and run the check using the small LinuxBox directory itself as the sample project.

```powershell
Set-Location D:\Agentic_Projects\LinuxBox
.\LinuxBox.cmd . check
```

Expect a nonzero Linux user ID and **LinuxBox checks passed**. The check verifies that selected host paths are absent, /usr and /source are read-only and only loopback networking is visible.

Start an empty session with `.\LinuxBox.cmd`. At the **Linux prompt**, try the following.

```bash
pwd
cat /etc/os-release
python3 -c 'print("Hello from LinuxBox")'
touch /work/session-only
exit
```

Open a new empty session and run `ls -A /work`. The test file should be gone.

## 5. Work on a project

Drag a single folder onto `LinuxBox.cmd` or pass its path in PowerShell. Quote paths containing spaces. For KeyGuardian-hsm-bridge, put the separate project alongside LinuxBox as shown below to use the shortcut.

```text
D:\Agentic_Projects\
    LinuxBox\
        LinuxBox.cmd
        launch.sh
        KeyGuardian-hsm-bridge.cmd
    KeyGuardian-hsm-bridge\
        CMakeLists.txt
        src\
        tests\
```

From the LinuxBox folder, choose one command per session.

| PowerShell command | Result |
| --- | --- |
| `.\LinuxBox.cmd` | Empty Bash shell |
| `.\LinuxBox.cmd "D:\My Projects\Demo"` | Bash in a writable project copy |
| `.\KeyGuardian-hsm-bridge.cmd` | Open the sibling KeyGuardian-hsm-bridge project |
| `.\LinuxBox.cmd ..\KeyGuardian-hsm-bridge check` | Check isolation with that project mounted |
| `.\LinuxBox.cmd ..\KeyGuardian-hsm-bridge test` | Configure, build with two jobs and run CTest |

Test mode expects a CMake project with registered tests. It fails if no tests are found. To inspect the build before it disappears, open the project shell and run these Linux commands individually.

```bash
cmake -S . -B build-linuxbox
cmake --build build-linuxbox -j2
ctest --test-dir build-linuxbox --output-on-failure
```

## 6. Configure a project

Syntax in PowerShell is `.\LinuxBox.cmd "PROJECT" MODE "EXPORT"`. Omit the last argument for no export. Omit the mode for an interactive shell. Automated commands have no interactive input. Review the project and its configuration before running any build.

| Project | Build | Run | Test |
| --- | --- | --- | --- |
| CMake | Configure in `build-linuxbox` and build with two jobs | Specify a binary in `linuxbox.json` | CTest with failure output |
| Python | Compile bytecode | `python3 main.py` | unittest discovery, fails on zero tests |
| Rust | Compile `main.rs` or run Cargo offline | Run the binary or Cargo offline | rustc test harness or Cargo offline |

Detection checks CMake, Cargo, standalone Rust and Python in that order. Run and test start with a build in the same disposable workspace. Each stage gets its own isolated process environment and shares `/work` with later stages. Network downloads and a user's existing dependency caches are unavailable. Keep required dependencies available offline.

```powershell
.\LinuxBox.cmd examples\python test
.\LinuxBox.cmd examples\cpp run build-linuxbox/greeting
.\LinuxBox.cmd examples\rust test
.\LinuxBox.cmd ..\KeyGuardian-hsm-bridge test
```

For another language or different commands, add an optional `linuxbox.json` in the selected project's root. The following complete example fits the Python sample.

```json
{
  "build": ["python3", "-m", "compileall", "-q", "."],
  "run": ["python3", "main.py"],
  "test": ["python3", "-m", "unittest", "discover"],
  "exclude": ["scratch", "local-data"],
  "timeout_seconds": 120,
  "memory_mb": 1024,
  "cpu_seconds": 60
}
```

All fields are optional. Each command is an executable followed by separate arguments, without implicit shell expansion. A custom command replaces its corresponding default and controls its own exit status. Use `["bash", "script.sh"]` for a multi-step task. A custom build also runs before a custom run or test. See the [C++ sample](examples/cpp/linuxbox.json).

## 7. Reports and controlled export

Every check, build, run or test that reaches execution writes a new UTC-stamped folder in `LinuxBox\results`. Early validation errors appear in the terminal. The printed Linux path `/mnt/d/...` corresponds to `D:\...` in Explorer.

- `test-report.html` displays the outcome, total elapsed time, exit code and escaped log. Open it locally in a browser.
- `test-results.json` contains the project, mode, UTC start time, status, exit code, duration, per-step tool names, exit codes and timing. This is a run summary. Individual test output is in the log.
- `execution.log` contains up to 1 MiB of combined stdout and stderr. The terminal still receives the full stream. Logs can contain sensitive output. Review before sharing and remove old runs when no longer needed.
- `artifacts/` contains the requested file only after successful execution. Paths must be relative to `/work` with forward slashes and simple filenames. Export accepts one regular file up to 64 MiB and rejects traversal, links and Windows device names. Only open trusted artifacts.

For a shell export, start `.\LinuxBox.cmd examples\python shell greeting.txt`, run `python3 main.py` and type `exit`. Interactive input and output are never recorded by LinuxBox. Shells without export produce no report. The project configuration cannot opt into exporting files.

Exit 0 means success. A failing tool normally returns its own exit code. Exit 2 may indicate invalid settings or export failure. Exit 124 usually means the time limit was reached. Inspect the log to distinguish a tool returning 124 itself. A killed process may also return 137.

## How isolation works

```mermaid
flowchart LR
  A[Windows launcher] --> B[Debian Python runner]
  B --> C[Filtered snapshot]
  C --> D[Read-only /source]
  C --> E[Disposable /work]
  subgraph Bubblewrap
    D --> F[Offline command]
    E <--> F
  end
  F -->|Output and status| B
  B --> G[Windows reports and selected artifact]
```

The runner copies regular files into Debian temporary storage. It skips symlinks, special files, `.git`, `.env`, `.env.*`, `.venv`, `__pycache__`, `node_modules`, `target`, `build`, `build-linuxbox` and `results`. Extra exclusions match exact names at any depth. The input limit is 512 MiB. Allow room for two copies and build products. Avoid secrets and nested mounts. Filtering helps reduce accidental inclusion and cannot identify every sensitive file.

Bubblewrap creates separate namespaces, including an isolated network, and exposes Debian's `/usr` read-only. Commands can write to temporary locations and the disposable project copy. The runner cleans up its temporary directories on normal exit. Interrupted host processes may leave temporary data. The host's Debian kernel and installed tools are shared. Use trusted development projects only.

| Limit for automated jobs | Default | Maximum |
| --- | ---: | ---: |
| Wall time across execution stages | 300 s | 3,600 s |
| Virtual address space per process | 2,048 MiB | 8,192 MiB |
| CPU time per process | 120 s | 3,600 s |

Limits are positive integers. They exclude interactive shells, staging and reporting. The memory and CPU settings apply individually to child processes. There is no aggregate RAM, CPU percentage or disk quota. A large project can still exhaust host resources.

## Troubleshooting

| Symptom | What to try |
| --- | --- |
| Missing Debian or WSL 1 | Follow section 1 and confirm `wsl.exe -l -v` lists Debian version 2. |
| Missing command | Run `.\Setup.cmd doctor`, install the relevant profile and retry. |
| Bubblewrap option unavailable | Update Debian's bubblewrap package and check that user namespaces are permitted. |
| Cannot configure a CMake project | Select the folder with `CMakeLists.txt` and run `.\Setup.cmd cpp`. |
| Missing source file | Check excluded names, symlinks and access for the Debian nobody user. |
| Time or memory failure | Inspect the last command in the report. Reduce parallelism or adjust the relevant limit. |
| Missing artifact | Confirm the program exited successfully and created the requested file inside `/work`. |
| Missing network or display | The default environment supports offline command-line tools. Install trusted packages in Debian outside the sandbox. |

## Maintainer checks

Read [RULES.md](RULES.md) before preparing changes. Run `.\tests\run.cmd` from PowerShell for the regression suite. Negative tests deliberately print failure and timeout messages. Read the final unittest summary for the suite outcome. The suite uses isolated temporary projects and reports, and skips optional samples when their tools are unavailable. Use the [pull request template](.github/pull_request_template.md) when submitting changes.
