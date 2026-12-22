#!/bin/sh
set -eu

case "${1:-}" in
    curve25519-sha256|sntrup761x25519-sha512|mlkem768x25519-sha256)
        ;;
    *)
        printf '%s\n' 'The laboratory requires exactly one supported profile algorithm.' >&2
        exit 1
        ;;
esac
test "$#" -eq 1
ssh -Q kex | grep -Fxq -- "$1"
test -s /keys/authorized_keys
/usr/sbin/sshd -t -f /opt/lab/sshd_config -o "KexAlgorithms=$1"
exec /usr/sbin/sshd -D -e -f /opt/lab/sshd_config -o "KexAlgorithms=$1"
