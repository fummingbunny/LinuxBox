#!/bin/bash
# Internal entry point. Only the runner supplies these mount locations.
set -euo pipefail
source_dir=$1
work=$2
shift 2
exec bwrap --unshare-all --unshare-user --die-with-parent --new-session --disable-userns \
  --clearenv --setenv PATH /usr/bin:/bin --setenv HOME /home/box \
  --setenv TERM xterm-256color --setenv LANG C.UTF-8 \
  --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib \
  --symlink usr/lib64 /lib64 --symlink usr/sbin /sbin \
  --ro-bind /etc/ld.so.cache /etc/ld.so.cache --symlink ../usr/lib/os-release /etc/os-release \
  --proc /proc --dev /dev --tmpfs /tmp --dir /home/box \
  --ro-bind "$source_dir" /source --bind "$work" /work --chdir /work -- "$@"
