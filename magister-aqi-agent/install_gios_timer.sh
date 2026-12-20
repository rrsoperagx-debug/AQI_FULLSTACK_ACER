#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p "$HOME/.config/systemd/user"
cp deploy/systemd/magister-gios.service "$HOME/.config/systemd/user/"
cp deploy/systemd/magister-gios.timer "$HOME/.config/systemd/user/"
systemctl --user daemon-reload
systemctl --user enable --now magister-gios.timer
systemctl --user list-timers magister-gios.timer --no-pager
