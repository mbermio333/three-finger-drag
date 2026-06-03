#!/bin/bash
set -e

INSTALL_DIR="$HOME/.local/share/three-finger-drag"

echo "=== Three-Finger Drag — Install ==="

# Check dependencies
for cmd in python3 xdotool wmctrl libinput-gestures; do
    if ! command -v "$cmd" &>/dev/null; then
        echo "Missing: $cmd"
        echo "Install with: sudo apt install $cmd"
        exit 1
    fi
done

# Check input group
if ! groups | grep -q '\binput\b'; then
    echo "Your user is not in the 'input' group."
    echo "Run: sudo usermod -aG input \$USER"
    echo "Then log out and back in."
    exit 1
fi

# Check X11
if [ -z "$DISPLAY" ]; then
    echo "No DISPLAY set. This tool requires X11."
    exit 1
fi

# Install daemon
echo "Installing daemon to $INSTALL_DIR..."
mkdir -p "$INSTALL_DIR"
cp three-finger-drag.py "$INSTALL_DIR/"
chmod +x "$INSTALL_DIR/three-finger-drag.py"

# Create venv and install evdev
echo "Setting up Python venv..."
python3 -m venv "$INSTALL_DIR/venv"
"$INSTALL_DIR/venv/bin/pip" install --quiet evdev

# Install systemd user service
echo "Installing systemd user service..."
mkdir -p "$HOME/.config/systemd/user"
cp three-finger-drag.service "$HOME/.config/systemd/user/"
systemctl --user daemon-reload
systemctl --user enable --now three-finger-drag.service

echo ""
echo "Done! Three-finger drag is running."
echo "Check status: systemctl --user status three-finger-drag.service"
