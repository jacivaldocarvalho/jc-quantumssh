#!/bin/sh
set -eu
umask 077

client=/keys/client
if [ -f "$client/.initialized" ]; then
    exit 0
fi

rm -f "$client/id_ed25519" "$client/id_ed25519.pub" "$client/known_hosts"
ssh-keygen -q -t ed25519 -N '' -C 'disposable lab client' -f "$client/id_ed25519"
for profile in classical hybrid-ntru hybrid-mlkem; do
    server="/keys/$profile"
    rm -f "$server/ssh_host_ed25519_key" "$server/ssh_host_ed25519_key.pub"
    ssh-keygen -q -t ed25519 -N '' -C "disposable lab $profile" -f "$server/ssh_host_ed25519_key"
    cp "$client/id_ed25519.pub" "$server/authorized_keys"
    chmod 644 "$server/authorized_keys"
    read -r key_type key_blob _ < "$server/ssh_host_ed25519_key.pub"
    printf '[%s]:2222 %s %s\n' "$profile" "$key_type" "$key_blob" >> "$client/known_hosts"
done

chown 10001:10001 "$client/id_ed25519" "$client/known_hosts"
touch "$client/.initialized"
