# LinuxBox

Run Linux command-line tools on Windows in a disposable Debian workspace. Bubblewrap isolates each session inside WSL 2. You can edit, build and test a copy of a Windows project. **Everything you change inside the session disappears when it ends.**

Already set up? Double-click `LinuxBox.cmd` for an empty shell or drag a folder onto it. Type `exit` to leave.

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
wsl.exe -d Debian -u root -- apt-get install -y bash coreutils bubblewrap util-linux python3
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

If you already have the folder, skip the download. Otherwise extract the project ZIP, or copy the entire project folder to Windows. Keep the two CMD files and `launch.sh` together. Preserve LF line endings in `launch.sh`. For ZIP access, sign in to [the private repository](https://github.com/fummingbunny/LinuxBox) with an authorized GitHub account and select **Code > Download ZIP**. Rename the extracted LinuxBox-main folder to LinuxBox. The examples use `D:\Agentic_Projects\LinuxBox`. Substitute your actual directory if different.

Alternatively, install [Git for Windows](https://git-scm.com/download/win) with the default options, reopen PowerShell and run the following once. Sign in with an authorized GitHub account when prompted. Choose an empty destination.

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

## Limits and troubleshooting

- **Saving work.** The original folder is mounted read-only at `/source`. The session copies its contents, including hidden files, into `/work` at startup. Save permanent edits in Windows and reopen LinuxBox to pick them up. Copy out any text you need before exiting.
- **Missing applications.** Install trusted tools in Debian from PowerShell, for example `wsl.exe -d Debian -u root -- apt-get install -y jq`. Reopen LinuxBox and run `jq --version`. Programs needing external networking, a desktop, services or extra files under /etc may fail.
- **Debian unavailable.** Check the name and version with `wsl.exe -l -v`. If installation stalls, try `wsl.exe --install --web-download -d Debian`. For virtualization errors, enable **Virtual Machine Platform** under **Turn Windows features on or off**, restart and recheck firmware virtualization.
- **Bubblewrap errors.** Verify the package versions in step 2. For an unsupported option, update the package with `wsl.exe -d Debian -u root -- apt-get install --only-upgrade bubblewrap`. If namespaces are blocked by organization policy, consult your administrator.
- **Copy or build failures.** Select a readable project folder with a top-level CMakeLists.txt for test mode. Exclude old build directories and large files from the folder you supply. The copy and build use memory and may use swap.
- **Trust boundary.** The launcher starts as Debian root and drops privileges before running Bubblewrap. Keep the launcher files trusted. Avoid folders containing secrets or nested mounts. Sessions share the WSL kernel and have no individual CPU or memory quota. Use a separate isolated VM for hostile code.
