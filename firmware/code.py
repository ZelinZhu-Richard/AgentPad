"""
AgentPad-4 final firmware.

Board:
Seeed Studio XIAO RP2040

Runtime:
CircuitPython

Wiring:
D0 ---- MODE  ---- GND
D1 ---- LATER ---- GND
D2 ---- FOCUS ---- GND
D3 ---- GIT   ---- GND

Short press:
K1 MODE:
    Sends Shift+Tab.
    Useful for cycling Claude Code modes.

K2 LATER:
    Sends Ctrl+Option+Command+2.
    Bind this on macOS to agentpad_comeback.sh.

K3 FOCUS:
    Sends Ctrl+Option+Command+3.
    Bind this on macOS to agentpad_timer.sh.

K4 GIT:
    Sends Ctrl+Option+Command+4.
    Bind this on macOS to agentpad_git_checkpoint.sh.

Long press:
K1 types /permissions and Enter.
K2 types agentpad_comeback and Enter.
K3 types agentpad_timer and Enter.
K4 types agentpad_git_checkpoint and Enter.
"""

import time
import board
import digitalio
import usb_hid

from adafruit_hid.keyboard import Keyboard
from adafruit_hid.keycode import Keycode
from adafruit_hid.keyboard_layout_us import KeyboardLayoutUS

kbd = Keyboard(usb_hid.devices)
layout = KeyboardLayoutUS(kbd)

PINS = [
    board.D0,  # K1 MODE
    board.D1,  # K2 LATER
    board.D2,  # K3 FOCUS
    board.D3,  # K4 GIT
]

DEBOUNCE_SECONDS = 0.04
LONG_PRESS_SECONDS = 0.80

switches = []

for pin in PINS:
    switch = digitalio.DigitalInOut(pin)
    switch.direction = digitalio.Direction.INPUT
    switch.pull = digitalio.Pull.UP
    switches.append(switch)

state = [
    {
        "pressed": False,
        "press_time": 0.0,
        "handled_long": False,
        "last_change": 0.0,
    }
    for _ in switches
]


def send_hotkey(*keys):
    kbd.press(*keys)
    time.sleep(0.05)
    kbd.release_all()


def handle_short_press(index):
    if index == 0:
        # Claude Code mode cycle.
        send_hotkey(Keycode.SHIFT, Keycode.TAB)

    elif index == 1:
        # AgentPad Comeback.
        send_hotkey(
            Keycode.CONTROL,
            Keycode.OPTION,
            Keycode.COMMAND,
            Keycode.TWO,
        )

    elif index == 2:
        # AgentPad Focus Timer.
        send_hotkey(
            Keycode.CONTROL,
            Keycode.OPTION,
            Keycode.COMMAND,
            Keycode.THREE,
        )

    elif index == 3:
        # AgentPad Git Checkpoint.
        send_hotkey(
            Keycode.CONTROL,
            Keycode.OPTION,
            Keycode.COMMAND,
            Keycode.FOUR,
        )


def handle_long_press(index):
    if index == 0:
        # Codex permission command.
        layout.write("/permissions\n")

    elif index == 1:
        layout.write("agentpad_comeback\n")

    elif index == 2:
        layout.write("agentpad_timer\n")

    elif index == 3:
        layout.write("agentpad_git_checkpoint\n")


while True:
    now = time.monotonic()

    for i, switch in enumerate(switches):
        is_pressed = not switch.value
        s = state[i]

        if is_pressed != s["pressed"]:
            if now - s["last_change"] < DEBOUNCE_SECONDS:
                continue

            s["last_change"] = now
            s["pressed"] = is_pressed

            if is_pressed:
                s["press_time"] = now
                s["handled_long"] = False
            else:
                press_duration = now - s["press_time"]

                if not s["handled_long"] and press_duration < LONG_PRESS_SECONDS:
                    handle_short_press(i)

        if is_pressed and not s["handled_long"]:
            if now - s["press_time"] >= LONG_PRESS_SECONDS:
                s["handled_long"] = True
                handle_long_press(i)

    time.sleep(0.01)