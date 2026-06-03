# Three-Finger Drag for Linux

macOS-like three-finger drag gesture on Linux/X11. Place three fingers on your trackpad to click-and-drag — move windows, select text, drag files, just like on macOS.

Built for Apple trackpads (bcm5974) on Linux but should work with any multitouch trackpad supported by libinput.

## What it does

- **Three-finger touch** = hold left click
- **Three-finger movement** = drag (move windows, select text, resize, etc.)
- **Lift fingers** = release click
- Includes a short release delay so you can reposition fingers mid-drag without dropping

## Requirements

- Linux with X11 (Xorg)
- Python 3
- A multitouch trackpad
- User must be in the `input` group

### Dependencies

```bash
sudo apt install python3-venv xdotool wmctrl libinput-gestures
sudo usermod -aG input $USER
# Log out and back in after adding the group
```

## Install

```bash
git clone https://github.com/YOUR_USER/three-finger-drag.git
cd three-finger-drag
chmod +x install.sh
./install.sh
```

## Uninstall

```bash
chmod +x uninstall.sh
./uninstall.sh
```

## Configuration

Edit `~/.local/share/three-finger-drag/three-finger-drag.py` and adjust the constants at the top:

| Variable | Default | Description |
|----------|---------|-------------|
| `SPEED` | `0.15` | Base cursor speed multiplier |
| `ACCEL_THRESHOLD` | `30` | Touchpad delta threshold for acceleration |
| `ACCEL_FACTOR` | `1.8` | Speed multiplier for fast movements |
| `DRAG_RELEASE_DELAY` | `0.2` | Seconds to wait before releasing drag |

Then restart:

```bash
systemctl --user restart three-finger-drag.service
```

## Pair with libinput-gestures

This tool handles three-finger drag. For workspace switching and other gestures, use [libinput-gestures](https://github.com/bulletmark/libinput-gestures). Example `~/.config/libinput-gestures.conf`:

```
# Four-finger swipe: switch workspaces
gesture swipe left   4 _internal ws_up
gesture swipe right  4 _internal ws_down

# Four-finger pinch: show desktop (XFCE)
gesture pinch in     4 xdotool key ctrl+alt+d
gesture pinch out    4 xdotool key ctrl+alt+d
```

## Service management

```bash
systemctl --user status three-finger-drag    # Check status
systemctl --user restart three-finger-drag   # Restart
systemctl --user stop three-finger-drag      # Stop
journalctl --user -u three-finger-drag       # View logs
```

## Tested on

- MacBook Pro 2014 (bcm5974 trackpad) running XFCE/X11

## License

MIT
