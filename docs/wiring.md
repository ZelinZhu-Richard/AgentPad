# AgentPad-4 Wiring Guide

## Overview

AgentPad-4 uses **direct GPIO wiring**.

Each of the four MX switches has:

- one pin connected to a dedicated XIAO RP2040 GPIO pin
- one pin connected to a shared `GND` line

No keyboard matrix is used, so no diodes are required for this four-key version.

---

## Physical key layout

Viewed from the front, with the keycaps facing you:

```text
┌─────────────┬─────────────┐
│ MODE        │ LATER       │
│ Top-left    │ Top-right   │
├─────────────┼─────────────┤
│ FOCUS       │ GIT         │
│ Bottom-left │ Bottom-right│
└─────────────┴─────────────┘
```

---

## XIAO RP2040 pin mapping

| Physical key | Function | XIAO pin | Other switch pin |
|---|---|---|---|
| Top-left | MODE | `D0` | `GND` |
| Top-right | LATER | `D1` | `GND` |
| Bottom-left | FOCUS | `D2` | `GND` |
| Bottom-right | GIT | `D3` | `GND` |

---

## Complete wiring diagram

```text
XIAO RP2040

D0  ───────────── MODE switch ─────┐
                                   │
D1  ───────────── LATER switch ────┤
                                   │
D2  ───────────── FOCUS switch ────┤─── GND
                                   │
D3  ───────────── GIT switch ──────┘
```

Equivalent line-by-line form:

```text
D0 ---- MODE  ---- GND
D1 ---- LATER ---- GND
D2 ---- FOCUS ---- GND
D3 ---- GIT   ---- GND
```

---

## Which switch pins connect together?

Each MX switch has two metal electrical pins.

For this build:

- the four **inner-facing switch pins** are connected together as the shared ground line
- the four **outer-facing switch pins** connect separately to `D0`, `D1`, `D2`, and `D3`

```text
Back view of the four switches

[ MODE  ]    [ LATER ]
 signal        signal
   │              │
  D0              D1

   GND ───────── GND
    │
    │  shared ground connection
    │
   GND ───────── GND

  D2              D3
   │              │
 signal        signal
[ FOCUS ]    [ GIT ]
```

Important:

> Only one pin from each switch joins the shared ground line.

Do **not** connect all eight switch pins together.

---

## Shared ground wiring

The four ground-side switch pins can be wired as a chain:

```text
MODE GND
   │
   └──── LATER GND
             │
             └──── GIT GND
                       │
                       └──── FOCUS GND
                                  │
                                  └──── XIAO GND
```

The exact physical route does not matter, as long as:

1. all four ground-side switch pins are electrically connected
2. the shared ground line connects to one `GND` pin on the XIAO
3. none of the signal pins are accidentally connected together

---

## Perfboard and female header connection

The XIAO is mounted using two female header strips.

```text
XIAO RP2040 pins
        ↓
Female header sockets
        ↓
Female header metal legs
        ↓
Perfboard holes
        ↓
Solder joints on the back of the perfboard
        ↓
Wires to switches
```

The wires should be soldered to the perfboard pads connected to the female-header legs corresponding to:

```text
D0
D1
D2
D3
GND
```

The XIAO itself remains removable from the female headers.

---

## Important note about the perfboard

The perfboard is **not** like a solderless breadboard.

Most neighboring holes are electrically separate.

```text
Hole A   Hole B   Hole C

  ○        ○        ○

These holes are normally NOT connected.
```

Connections are created only by:

- soldering a wire between pads
- adding a solder bridge
- using a board whose copper pattern is confirmed with a multimeter

Never assume adjacent holes are connected. Verify with continuity mode.

---

## Suggested wire organization

Use one color for ground and different colors for signals when possible.

| Connection | Suggested color |
|---|---|
| Shared `GND` | Black |
| MODE to `D0` | White |
| LATER to `D1` | Yellow |
| FOCUS to `D2` | Blue |
| GIT to `D3` | Green |

Color is optional. Clear labeling matters more.

---

## Soldering order

1. Disconnect USB power.
2. Insert the XIAO into the two female headers.
3. Insert the female-header legs through the perfboard.
4. Confirm the USB-C port faces the enclosure opening.
5. Solder two opposite corner pins first.
6. Confirm the XIAO is straight and removable.
7. Solder the remaining female-header legs.
8. Connect the four switch ground pins together.
9. Connect the shared ground line to XIAO `GND`.
10. Connect MODE signal to `D0`.
11. Connect LATER signal to `D1`.
12. Connect FOCUS signal to `D2`.
13. Connect GIT signal to `D3`.
14. Inspect for loose strands and solder bridges.
15. Test with a multimeter before plugging in USB.

---

## Continuity testing

Set the multimeter to continuity or beep mode.

### Test the shared ground

These should beep:

```text
MODE ground pin  ↔ LATER ground pin
MODE ground pin  ↔ FOCUS ground pin
MODE ground pin  ↔ GIT ground pin
Any ground pin   ↔ XIAO GND
```

### Test each switch

With the switch released:

```text
signal pin ↔ GND
```

should **not** beep.

With the switch pressed:

```text
signal pin ↔ GND
```

should beep.

### Test for signal shorts

With no switches pressed, these should not beep:

```text
D0 ↔ D1
D0 ↔ D2
D0 ↔ D3
D1 ↔ D2
D1 ↔ D3
D2 ↔ D3
```

---

## Four-key firmware test

Before installing the final AgentPad firmware, use the four-key test firmware.

Expected output:

| Key | Expected text |
|---|---|
| MODE | `1` |
| LATER | `2` |
| FOCUS | `3` |
| GIT | `4` |

Press the four keys repeatedly and verify:

```text
123412341234
```

There should be:

- no missing presses
- no repeated presses from one tap
- no wrong numbers
- no automatic typing

---

## Final safety checks

Before closing the enclosure:

- [x] USB-C cable is disconnected while soldering
- [x] no wire is connected to `3V3`, `5V`, or `VBUS`
- [x] only `D0`, `D1`, `D2`, `D3`, and `GND` are used
- [x] switch legs do not touch the XIAO
- [x] exposed solder joints do not touch other metal
- [x] the perfboard is secured inside the enclosure
- [x] the USB-C port lines up with the case opening
- [x] all four keys work after unplugging and reconnecting the device

---

## Final circuit summary

```text
MODE  → D0
LATER → D1
FOCUS → D2
GIT   → D3

All four remaining switch pins → shared GND → XIAO GND
```