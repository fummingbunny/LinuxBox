#!/bin/bash
set -euo pipefail
if [[ ${profile,,} == doctor ]]; then
    failed=0
    if [[ ${OSTYPE} != linux* || $(uname -r) != *WSL2* ]]; then
        echo 'Expected WSL 2. Check wsl.exe --list --verbose.'
        failed=1
    fi
    for tool in bash bwrap python3 timeout prlimit; do
        command -v "$tool" || { echo "Missing $tool. Run Setup.cmd install"; failed=1; }
    done
    if ! bwrap --help | grep -q -- '--disable-userns'; then
        echo 'Update bubblewrap for --disable-userns support.'
        failed=1
    fi
    if ! python3 -c 'import sys; sys.exit(sys.version_info < (3, 10))'; then
        echo 'Python 3.10 or newer is required.'
        failed=1
    fi
    for tool in g++ make cmake ctest rustc cargo softhsm2-util openssl; do
        command -v "$tool" || echo "Optional tool missing: $tool"
    done
    for header in /usr/include/{softhsm/pkcs11,openssl/ssl}.h; do
        [[ -r $header ]] || echo "Optional header missing: $header"
    done
    exit "$failed"
fi

packages=(bash coreutils bubblewrap util-linux python3 grep diffutils)
case ${profile,,} in
    install) ;;
    cpp|keyguardian) packages+=(build-essential cmake) ;;
    rust) packages+=(rustc cargo build-essential) ;;
    *) echo 'Usage: Setup.cmd [doctor|install|cpp|keyguardian|rust]' >&2; exit 2 ;;
esac
if [[ ${profile,,} == keyguardian ]]; then
    packages+=(softhsm2 libsofthsm2-dev openssl libssl-dev)
fi
apt-get update
apt-get install -y --no-install-recommends "${packages[@]}"
