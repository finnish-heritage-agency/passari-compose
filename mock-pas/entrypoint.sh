#!/bin/sh
set -e

ssh-keygen -A

# sshd requires the chroot directory to be root-owned and not writable
chown root:root /home/pas
chmod 755 /home/pas
for dir in transfer accepted rejected; do
    mkdir -p /home/pas/$dir
    chown pas:pas /home/pas/$dir
done

exec /usr/sbin/sshd -D -e
