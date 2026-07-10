# AgentPad-4

<img src="images/final-product.jpg" alt="Final AgentPad-4 build" width="760" />

AgentPad-4 is a 2×2 macropad built with a Seeed Studio XIAO RP2040 and direct-wired perfboard logic.

I built it to make common coding workflows one key away, using short and long press actions and no custom PCB.

## What it does

- **MODE** → short press: `Shift+Tab`; long press: `/permissions`
- **LATER** → create timestamped comeback note in `AGENTPAD-COMEBACK.md`
- **FOCUS** → start a 25-minute focus timer, or 1-minute test timer on long press
- **GIT** → set active repository and run safe checkpoint flow

## Why I built it

- I wanted a physical workflow layer for coding sessions
- I wanted an excuse to finish a small hardware build from first concept to finished firmware
- I wanted to test keyboard-like HID behavior with actual CircuitPython hardware

## How it works

The project is **direct-wired**. Each of the four MX switches connects to a dedicated GPIO (`D0`–`D3`) and shares ground on the other side.

The XIAO RP2040 runs CircuitPython and sends raw keyboard keystrokes and shell command strings over USB HID.

There is no custom PCB. I used perfboard + direct soldering + headers so the controller stays removable and easy to debug.

### Short vs long press table

| Key | Short press | Long press |
|---|---|---|
| MODE | `Shift+Tab` | `/permissions` |
| LATER | Creates comeback note | Creates comeback note |
| FOCUS | Starts 25-minute timer | Starts 1-minute timer |
| GIT | Opens checkpoint flow | Sets active repo |

## What’s inside this repo

- [Build log](docs/build-log.md) — day-by-day journal and times
- [BOM (readable)](docs/bom.md) and [BOM.csv](BOM.csv)
- [CAD folder](cad/)
- [Wiring guide](docs/wiring.md)
- [Test plan](docs/test-plan.md)
- [Firmware](firmware/)
- [Scripts](scripts/)
- [Current test/build docs images](images/)

## Architecture notes

- Four MX key switches
- One XIAO RP2040 controller
- Direct GPIO wiring, no matrix and no custom PCB
- 2×2 layout on a printed 80×80 shell
- Host-side shell scripts handle note + timer + Git operations

## Hardware

- Seeed Studio XIAO RP2040 (pre-soldered)
- 4× blue MX switches
- 1× perfboard for wiring
- 80×80 PLA shell and top plate
- 4× blank XDA keycaps

## Firmware

Main firmware: `firmware/code.py`

The final firmware handles:

- stable GPIO input scanning
- short/long press timing logic
- command typing over USB HID

The repo includes:

- `firmware/one_key_test.py`
- `firmware/four_key_test.py`
- `firmware/code.py`

## Setup

1. Install prerequisites:

- Python firmware not required on host for runtime, except for optional automation checks.

2. Copy scripts to a stable location (default is `~/AgentPad/scripts`):

```bash
./scripts/install_agentpad_home.sh
```

3. Set optional override in current shell if testing:

```bash
export AGENTPAD_HOME="$HOME/AgentPad"
```

4. Use the firmware flow from the [wiring docs](docs/wiring.md) and [test plan](docs/test-plan.md) and drop `code.py` onto `CIRCUITPY`.

## Printing

- The CAD source is in `cad/`.
- STL models are in `cad/`.
- Notes and print order are in [cad/README_PRINTING.md](cad/README_PRINTING.md).

## Wiring

See [`docs/wiring.md`](docs/wiring.md) for the full wiring mapping and debugging flow.

## Testing

Testing was tracked in the build log and detailed plan:

- [docs/test-plan.md](docs/test-plan.md)

Key results recorded:

- One-key test passed (`a` on `D0`)
- Four-key keyboard test passed (`1/2/3/4`)
- Final firmware key mapping works (short + long press)
- USB reconnect works after re-plug

## Usage

1. Open a Terminal.
2. Make sure Terminal is focused for LATER / FOCUS / GIT commands.
3. Use the keys:
   - `MODE`: editor mode cycling / `/permissions`
   - `LATER`: add a comeback note
   - `FOCUS`: start a timer
   - `GIT`: checkpoint flow

## macOS / Terminal limitations

- Commands type as if a human is typing, so Terminal focus is required for LATER/FOCUS/GIT actions.
- This is macOS-first and uses `osascript` / `afplay` / `open -a Terminal` where available.
- Audio cues and dialogs may vary across macOS versions.

## Journey gallery

<img src="images/final-product-top.jpg" alt="Final product top view" width="600" />

<img src="images/final-product.jpg" alt="Final product front view" width="600" />

<img src="images/top-plate-switches.jpg" alt="Top plate with four switches installed" width="600" />
