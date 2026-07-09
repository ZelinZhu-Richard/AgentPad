import time
import board
import digitalio
import usb_hid

from adafruit_hid.keyboard import Keyboard
from adafruit_hid.keycode import Keycode

kbd = Keyboard(usb_hid.devices)

switch = digitalio.DigitalInOut(board.D0)
switch.direction = digitalio.Direction.INPUT
switch.pull = digitalio.Pull.UP

was_pressed = False

while True:
    pressed = not switch.value

    if pressed and not was_pressed:
        kbd.send(Keycode.A)

    was_pressed = pressed
    time.sleep(0.02)