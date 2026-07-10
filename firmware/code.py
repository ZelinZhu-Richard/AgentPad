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
    Types and runs the comeback-note script.
    Terminal must be focused.

K3 FOCUS:
    Types and runs the 25-minute timer script.
    Terminal must be focused.

K4 GIT:
    Types and runs the safe Git checkpoint script.
    Terminal must be focused.

Long press:
K1 types /permissions and presses Enter.
K2 runs the comeback-note script.
K3 runs a 1-minute test timer.
K4 sets the current Terminal directory as the active AgentPad repo.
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
    """Press a keyboard shortcut, then release every key."""
    kbd.press(*keys)
    time.sleep(0.05)
    kbd.release_all()


def script_command(script_name, args=""):
    """Build a host command that uses AGENTPAD_HOME when available."""
    if args:
        return (
            "bash -lc '"
            "AGENTPAD_HOME=\"${AGENTPAD_HOME:-$HOME/AgentPad}\"; "
            "bash \"$AGENTPAD_HOME/scripts/"
            f"{script_name}\" {args}'"
        )
    return (
        "bash -lc '"
        "AGENTPAD_HOME=\"${AGENTPAD_HOME:-$HOME/AgentPad}\"; "
        f"bash \"$AGENTPAD_HOME/scripts/{script_name}\"'"
    )


def type_command(command):
    """Type a Terminal command and press Enter."""
    layout.write(command)
    kbd.send(Keycode.ENTER)


def handle_short_press(index):
    if index == 0:
        # Claude Code mode cycle.
        send_hotkey(Keycode.SHIFT, Keycode.TAB)

    elif index == 1:
        # Create a timestamped comeback note.
        type_command(script_command("agentpad_comeback.sh"))

    elif index == 2:
        # Start the normal 25-minute focus timer.
        type_command(script_command("agentpad_timer.sh"))

    elif index == 3:
        # Open the safe Git checkpoint flow.
        type_command(script_command("agentpad_git_checkpoint.sh"))


def handle_long_press(index):
    if index == 0:
        # Open Codex permissions command.
        type_command("/permissions")

    elif index == 1:
        # Same comeback action as short press.
        type_command(script_command("agentpad_comeback.sh"))

    elif index == 2:
        # Start a 1-minute timer for testing.
        type_command(script_command("agentpad_timer.sh", "1"))

    elif index == 3:
        # Save the current Terminal directory as the active repo.
        type_command(script_command("agentpad_set_repo.sh"))


while True:
    now = time.monotonic()

    for i, switch in enumerate(switches):
        is_pressed = not switch.value
        switch_state = state[i]

        if is_pressed != switch_state["pressed"]:
            if (
                now - switch_state["last_change"]
                < DEBOUNCE_SECONDS
            ):
                continue

            switch_state["last_change"] = now
            switch_state["pressed"] = is_pressed

            if is_pressed:
                switch_state["press_time"] = now
                switch_state["handled_long"] = False

            else:
                press_duration = (
                    now - switch_state["press_time"]
                )

                if (
                    not switch_state["handled_long"]
                    and press_duration < LONG_PRESS_SECONDS
                ):
                    handle_short_press(i)

        if is_pressed and not switch_state["handled_long"]:
            if (
                now - switch_state["press_time"]
                >= LONG_PRESS_SECONDS
            ):
                switch_state["handled_long"] = True
                handle_long_press(i)

    time.sleep(0.01)
