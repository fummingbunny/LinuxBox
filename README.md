# LinuxBox

Double-click LinuxBox.cmd for a fresh Debian shell. Drag a project folder onto it to start with a temporary copy, or double-click Quantum_Bit_Boss.cmd for the sibling project. Type exit to close the session.

From PowerShell in this directory, run these separately to check isolation or build and test a CMake project.

    .\LinuxBox.cmd ..\Quantum_Bit_Boss check
    .\LinuxBox.cmd ..\Quantum_Bit_Boss test

Inside the project shell, try these commands.

    cat /etc/os-release
    python3 --version
    cmake -S . -B build-linuxbox
    cmake --build build-linuxbox -j2
    ctest --test-dir build-linuxbox --output-on-failure

The entire selected directory including hidden files is readable at /source and copied into /work. Choose small folders without secrets or nested mounts. The copy uses memory and may use swap. All session changes disappear on exit. Keep permanent edits in Windows and restart to refresh the copy.

LinuxBox uses Debian on WSL 2 with bubblewrap and util-linux. Install additional trusted command-line tools in Debian outside LinuxBox. They become available through the read-only /usr tree. Applications needing other configuration files, network access, system services or a graphical display may fail.

The launcher starts as Debian root and drops privileges before starting Bubblewrap. Keep the launcher files trusted. The sandbox shares the WSL kernel and has no dedicated CPU or memory quota. Use it for development with trusted software. Use a separate isolated VM for hostile code.
