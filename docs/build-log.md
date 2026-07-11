# AgentPad-4 Build Log

I started by brainstorming my project. This is my first-ever hardware project. I have some robotics experience, but no electrical engineering experience, so it was a little rough. But we finished it anyway.

Total recorded active time:

- Day 1: 3 hours
- Day 2-ish: 3 hours 
- Day 3: 3 hours
- Day 4: 35 minutes
- Day 5: 6 hours
- **Total recorded project time: 15 hours 35 minutes**

I kept the writing style casual on purpose because this is how I actually documented myself while building.

## Day 1 — July 5, 2026

I started by looking at the OUTPOST event details, including how to participate and how to reach each tier: B, A, and X.

This project felt like a B/A tier attempt because it uses a common macropad idea but with my own workflow twist.

I asked ChatGPT what tools I needed and put together a detailed list of parts. Then I checked each thing on Amazon for size compatibility and ordered the full list. I attached the list in [bom.md](bom.md).

Because there was a time crunch (only five days left when I found out), I purchased an Amazon Prime membership for faster shipping. It did.

Then I slept. (That took about 3 hours.)

## Day 2-ish — July 6–7, 2026

Mostly waiting around for parts to arrive.

No active building was done here. But I Cad the box and the design(3h)

## Day 3 — July 8, 2026

The first batch arrived. I went to the makerspace and printed the case files from CAD.

<img src="../images/case-top-3d-printing.jpg" alt="3D printer producing the red case top" width="600" />

*3D-printing the red case top at the makerspace.*

I tested one MX switch in the printed hole first, then installed all four switches into the top plate in a 2×2 layout.

<img src="../images/switch-fit-check.jpg" alt="Printed test pieces used to check whether the switch and button fit the hole" width="600" />

*Checking whether the switch and button fit the printed hole before assembling the full top plate.*

<img src="../images/top-plate-switches.jpg" alt="Red case top with four blue MX switches installed" width="600" />

*The case top with all four buttons installed.*

| Position | Label | Function |
| --- | --- | --- |
| Top-left | MODE | Switch Claude Code/Codex interaction modes |
| Top-right | LATER | Create a timestamped comeback note |
| Bottom-left | FOCUS | Start a 25-minute focus timer |
| Bottom-right | GIT | Open a safe Git checkpoint workflow |

The switch stems faced up and their electrical pins faced inward. The first print session plus wiring prep took around 3 hours total.

The additional top-plate photos below were taken the following day (so they are actually on July 9), which is why the dates look a little shifted.

- `images/top-plate-underside.jpg` — Underside and pin orientation check before wiring.
- `images/labeled-key-layout.jpg` — Labeled prototype layout and keycap positions.

## Day 4 — July 9, 2026

### Installed CircuitPython on the XIAO RP2040

I connected the XIAO RP2040 using a USB-C data cable, entered bootloader mode, and installed CircuitPython. After this, the board showed as `CIRCUITPY`.

I then installed `adafruit_hid` so the board can act as a USB keyboard.

I also added a quick one-switch firmware test:

```text
D0 ---- switch ---- GND
```

This test typed `a` on press and confirmed that at least one signal path, firmware load, and HID behavior were working.

The main issue in this session was an early bootloader hiccup — at first the Mac saw power but not the `RPI-RP2` drive. I fixed it by holding BOOT and reconnecting correctly.

<img src="../images/one-switch-test.jpg" alt="Button test using the labeled top plate and XIAO RP2040" width="600" />

*Testing a button with the labeled top plate connected to the XIAO RP2040.*

Day 4 cost 35 minutes total.

## Day 5 — July 10, 2026

This was a six-hour session that crossed midnight into July 10.

### Goal

I finished assembly and testing: mounted everything on perfboard, wrote final firmware, and validated the four workflows from the macropad.

### What I completed

#### Built the permanent circuit

I wired the XIAO through female headers and routed the perfboard network:

```text
D0 ---- MODE  ---- GND
D1 ---- LATER ---- GND
D2 ---- FOCUS ---- GND
D3 ---- GIT   ---- GND
```

Only one pin from each switch goes to GND. Each signal pin goes separately to D0–D3. A diode matrix was unnecessary because every key has its own GPIO.

One early soldering attempt failed, so I documented it before reworking the connection.

<img src="../images/xiao-soldering-closeup.jpg" alt="Failed soldering attempt on the XIAO RP2040" width="600" />

*The failed soldering attempt on the XIAO RP2040 before I reworked the connection.*

#### Created the four scripts

- [`scripts/agentpad_comeback.sh`](../scripts/agentpad_comeback.sh)
- [`scripts/agentpad_timer.sh`](../scripts/agentpad_timer.sh)
- [`scripts/agentpad_git_checkpoint.sh`](../scripts/agentpad_git_checkpoint.sh)
- [`scripts/agentpad_set_repo.sh`](../scripts/agentpad_set_repo.sh)

#### Installed final firmware

Short press and long press behaviors were validated for all four keys:

| Key | Short press | Long press |
| --- | --- | --- |
| MODE | Sends Shift+Tab | Types `/permissions` |
| LATER | Runs comeback script | Runs comeback script |
| FOCUS | Starts 25-minute timer | Starts one-minute test timer |
| GIT | Opens Git checkpoint | Sets the active repository |

For LATER, FOCUS, and GIT the host must have Terminal focused because full shell commands are typed in.

#### Final testing

- MODE changed modes and typed `/permissions` on long press.
- LATER created and appended to `AGENTPAD-COMEBACK.md`.
- FOCUS started 25-minute and 1-minute test timers.
- GIT saved repo context and created safe checkpoints.
- The device survived reconnects.

#### Visual proof from this phase

- `images/soldering-workbench.jpg` — Workspace and wiring build stage.
- `images/final-product.jpg` — Final assembled product.
- `images/final-product-top.jpg` — Final product top view with labels.

### What I learned

- How an MX mechanical switch behaves electrically
- How GPIO and pull-ups work for input keys
- How shared GND wiring works for direct, one-GPIO-per-key designs
- How CircuitPython HID is wired up on RP2040
- How to test before and after permanent soldering
- Why this direct-wired build does not need diodes
- How to connect firmware behavior to physical workflow helpers
- Why physical polish still matters when the core build already works

### Current project status

AgentPad-4 is electrically and functionally working.

All four buttons are doing their assigned functions. The remaining work is documentation polish + physical finishing details.
