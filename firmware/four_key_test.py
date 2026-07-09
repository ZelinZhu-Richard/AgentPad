"""
AgentPad-4 four-key test.

Board:
Seeed Studio XIAO RP2040

Purpose:
Test all four switch inputs before using the final AgentPad firmware.

Wiring:
D0 ---- K1 ---- GND
D1 ---- K2 ---- GND
D2 ---- K3 ---- GND
D3 ---- K4 ---- GND

Expected result:
K1 types 1
K2 types 2
K3 types 3
K4 types 4
"""

import time
import board
import digitalio
import usb_hid

from adafruit_hid.keyboard import Keyboard
from adafruit_hid.keycode import Keycode

kbd = Keyboard(usb_hid.devices)

PINS = [
    board.D0,
    board.D1,
    board.D2,
    board.D3,
]

OUTPUTS = [
    Keycode.ONE,
    Keycode.TWO,
    Keycode.THREE,
    Keycode.FOUR,
]

switches = []
was_pressed = [False, False, False, False]

for pin in PINS:
    switch = digitalio.DigitalInOut(pin)
    switch.direction = digitalio.Direction.INPUT
    switch.pull = digitalio.Pull.UP
    switches.append(switch)

while True:
    for i, switch in enumerate(switches):
        pressed = not switch.value

        if pressed and not was_pressed[i]:
            kbd.send(OUTPUTS[i])

        was_pressed[i] = pressed

    time.sleep(0.02)