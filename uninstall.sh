#!/bin/bash
set -e

INSTALL_DIR="$HOME/.local/share/three-finger-drag"

echo "=== Three-Finger Drag — Uninstall ==="

systemctl --user disable --now three-finger-drag.service 2>/dev/null || true
rm -f "$HOME/.config/systemd/user/three-finger-drag.service"
systemctl --user daemon-reload
rm -rf "$INSTALL_DIR"

echo "Done. Three-finger drag has been removed."
