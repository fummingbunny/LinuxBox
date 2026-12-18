#!/bin/bash
set -eu
source_dir=${LINUXBOX_SOURCE:-}
mounts=()
if [[ -n $source_dir ]]; then
  [[ -d $source_dir ]] || { echo "Select a project directory." >&2; exit 2; }
  mounts+=(--ro-bind "$source_dir" /source)
fi
case ${1:-shell} in
  shell) set -- bash --norc -i ;;
  test) set -- bash -ec 'cmake -S . -B build-linuxbox && cmake --build build-linuxbox -j2 && ctest --test-dir build-linuxbox --output-on-failure --no-tests=error' ;;
  check) set -- bash -ec 'id; test "$(id -u)" != 0; test ! -e /mnt/c; test ! -e /root; test ! -e /etc/shadow; test ! -w /usr; test ! -w /source; python3 -c "import socket; assert {n for _,n in socket.if_nameindex()} <= {\"lo\"}"; echo "LinuxBox checks passed"' ;;
  *) exit 2 ;;
esac
exec setpriv --reuid=nobody --regid=nogroup --clear-groups --no-new-privs \
  bwrap --unshare-all --unshare-user --die-with-parent --new-session --disable-userns \
  --clearenv --setenv PATH /usr/bin:/bin --setenv HOME /home/box \
  --setenv TERM xterm-256color --setenv LANG C.UTF-8 --setenv PS1 'LinuxBox \w $ ' \
  --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib \
  --symlink usr/lib64 /lib64 --symlink usr/sbin /sbin \
  --ro-bind /etc/ld.so.cache /etc/ld.so.cache --symlink ../usr/lib/os-release /etc/os-release \
  --proc /proc --dev /dev --tmpfs /tmp --dir /home/box --dir /work \
  "${mounts[@]}" --chdir /work -- bash -ec '
    if [[ -d /source ]]; then cp -R --no-preserve=ownership,mode /source/. .; fi
    echo "Temporary LinuxBox session. Changes disappear on exit."
    exec "$@"
  ' bash "$@"
