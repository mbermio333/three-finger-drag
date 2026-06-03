#!/usr/bin/env python3
"""Three-finger drag daemon — macOS-like behavior on Linux/X11."""

import ctypes
import ctypes.util
import glob
import os
import select
import signal
import sys
import time

import evdev
from evdev import ecodes

SPEED = 0.15
ACCEL_THRESHOLD = 30
ACCEL_FACTOR = 1.8
DRAG_RELEASE_DELAY = 0.2


def find_touchpad():
    for path in sorted(glob.glob('/dev/input/event*')):
        try:
            dev = evdev.InputDevice(path)
            caps = dev.capabilities()
            if ecodes.EV_ABS in caps:
                abs_codes = [c[0] if isinstance(c, tuple) else c for c in caps[ecodes.EV_ABS]]
                if ecodes.ABS_MT_POSITION_X in abs_codes and ecodes.ABS_MT_POSITION_Y in abs_codes:
                    return dev
            dev.close()
        except (PermissionError, OSError):
            continue
    return None


def main():
    touchpad = find_touchpad()
    if not touchpad:
        print("No touchpad found", file=sys.stderr)
        sys.exit(1)

    print(f"Touchpad: {touchpad.name} ({touchpad.path})")

    x11_path = ctypes.util.find_library('X11')
    xtst_path = ctypes.util.find_library('Xtst')
    if not x11_path or not xtst_path:
        print("Xlib or XTest library not found", file=sys.stderr)
        sys.exit(1)

    xlib = ctypes.cdll.LoadLibrary(x11_path)
    xtst = ctypes.cdll.LoadLibrary(xtst_path)

    display_env = os.environ.get('DISPLAY', ':0').encode()
    display = xlib.XOpenDisplay(display_env)
    if not display:
        print(f"Cannot open display {display_env.decode()}", file=sys.stderr)
        sys.exit(1)

    slots = {}
    current_slot = 0
    dragging = False
    prev_centroid = None
    release_time = None

    def release_drag():
        nonlocal dragging, prev_centroid, release_time
        if dragging:
            xtst.XTestFakeButtonEvent(display, 1, False, ctypes.c_ulong(0))
            xlib.XFlush(display)
        dragging = False
        prev_centroid = None
        release_time = None

    def cleanup(*_args):
        release_drag()
        touchpad.close()
        xlib.XCloseDisplay(display)
        sys.exit(0)

    signal.signal(signal.SIGTERM, cleanup)
    signal.signal(signal.SIGINT, cleanup)

    print("Three-finger drag daemon started")

    while True:
        timeout = 0.05 if (dragging and release_time) else None
        r, _, _ = select.select([touchpad.fd], [], [], timeout)

        if r:
            try:
                events = list(touchpad.read())
            except OSError:
                break

            for event in events:
                if event.type == ecodes.EV_ABS:
                    if event.code == ecodes.ABS_MT_SLOT:
                        current_slot = event.value
                    elif event.code == ecodes.ABS_MT_TRACKING_ID:
                        if event.value == -1:
                            slots.pop(current_slot, None)
                        else:
                            slots[current_slot] = {'x': 0, 'y': 0}
                    elif event.code == ecodes.ABS_MT_POSITION_X:
                        if current_slot in slots:
                            slots[current_slot]['x'] = event.value
                    elif event.code == ecodes.ABS_MT_POSITION_Y:
                        if current_slot in slots:
                            slots[current_slot]['y'] = event.value

                elif event.type == ecodes.EV_SYN and event.code == ecodes.SYN_REPORT:
                    n = len(slots)

                    if n == 3:
                        release_time = None
                        cx = sum(v['x'] for v in slots.values()) / 3
                        cy = sum(v['y'] for v in slots.values()) / 3

                        if not dragging:
                            dragging = True
                            prev_centroid = (cx, cy)
                            xtst.XTestFakeButtonEvent(display, 1, True, ctypes.c_ulong(0))
                            xlib.XFlush(display)
                        elif prev_centroid:
                            raw_dx = cx - prev_centroid[0]
                            raw_dy = cy - prev_centroid[1]
                            mag = (raw_dx ** 2 + raw_dy ** 2) ** 0.5
                            spd = SPEED * (ACCEL_FACTOR if mag > ACCEL_THRESHOLD else 1.0)
                            dx = int(raw_dx * spd)
                            dy = int(raw_dy * spd)
                            if dx or dy:
                                xlib.XWarpPointer(display, 0, 0, 0, 0, 0, 0, dx, dy)
                                xlib.XFlush(display)
                            prev_centroid = (cx, cy)

                    elif dragging:
                        if release_time is None:
                            release_time = time.monotonic()

        if dragging and release_time and (time.monotonic() - release_time > DRAG_RELEASE_DELAY):
            release_drag()


if __name__ == '__main__':
    main()
