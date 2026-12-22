#!/usr/bin/env bash
# Bare. CI only: DELETES preinstalled toolchains on a throwaway GitHub runner and
# mounts one big volume (plus swap) at /work. Never run this on your own machine.
set -euo pipefail
[ "${GITHUB_ACTIONS:-}" = true ] || { echo "refusing to run outside GitHub Actions" >&2; exit 1; }

sudo rm -rf /usr/share/dotnet /usr/local/lib/android /opt/ghc /usr/local/.ghcup \
  /opt/hostedtoolcache /usr/local/share/boost /usr/share/swift
sudo docker image prune -af >/dev/null || true
sudo swapoff -a
sudo rm -f /mnt/swapfile /swapfile

free_gb() { df -BG --output=avail "$1" | tail -1 | tr -dc 0-9; }
devs=()
add() { # <mount> <gb to leave free>
  local gb=$(( $(free_gb "$1") - $2 ))
  [ "$gb" -gt 1 ] || return 0
  local f="${1%/}/bare-lvm.img"
  sudo fallocate -l "${gb}G" "$f"
  devs+=("$(sudo losetup --find --show "$f")")
}
add / 6
if [ -d /mnt ] && [ "$(stat -c %d /mnt)" != "$(stat -c %d /)" ]; then add /mnt 1; fi
sudo pvcreate "${devs[@]}"
sudo vgcreate bare "${devs[@]}"
sudo lvcreate -L 20G -n swap bare
sudo lvcreate -l 100%FREE -n work bare
sudo mkswap /dev/bare/swap && sudo swapon /dev/bare/swap
sudo mkfs.ext4 -q -m 0 /dev/bare/work
sudo mkdir -p /work && sudo mount /dev/bare/work /work && sudo chown "$USER" /work
df -h /work; free -g
