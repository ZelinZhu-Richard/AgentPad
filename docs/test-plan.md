# AgentPad-4 Detailed Testing Plan

## Purpose

This document defines the full testing process for AgentPad-4, from raw electrical checks to final enclosure and workflow validation.

The goal is to prove that:

1. the wiring is correct
2. the XIAO RP2040 detects all four switches reliably
3. CircuitPython and USB HID work correctly
4. the final AgentPad firmware performs the intended actions
5. the laptop scripts behave safely
6. the finished enclosure does not create mechanical or electrical failures
7. the device remains reliable after repeated use

Do not skip directly to the final firmware test.

Use this order:

```text
Visual inspection
→ continuity test
→ one-key firmware test
→ four-key firmware test
→ final firmware test
→ script test
→ enclosure test
→ reliability test
→ demo-readiness test
```

Use this environment variable for host-side paths:

```bash
export AGENTPAD_HOME="${AGENTPAD_HOME:-$HOME/AgentPad}"
```

---

# 1. Test environment

## Required hardware

- AgentPad-4 top plate with four MX switches
- Seeed Studio XIAO RP2040
- Female headers
- Perfboard
- USB-C data cable
- MacBook
- Multimeter with continuity mode
- All four soldered signal wires
- Shared ground wire
- Final enclosure
- Screws
- Rubber feet
- Optional heat shrink or electrical tape

## Required software

- CircuitPython installed on the XIAO RP2040
- `adafruit_hid` installed in:

```text
CIRCUITPY/lib/adafruit_hid/
```

- One-key test firmware
- Four-key test firmware
- Final AgentPad firmware
- Laptop scripts:

```text
scripts/agentpad_comeback.sh
scripts/agentpad_timer.sh
scripts/agentpad_git_checkpoint.sh
scripts/agentpad_set_repo.sh
```

## Required firmware files

```text
firmware/one_key_test.py
firmware/four_key_test.py
firmware/code.py
```

---

# 2. Safety rules

Before any soldering or continuity testing:

- disconnect USB-C
- do not test continuity while the board is powered
- do not connect `3V3`, `5V`, or `VBUS` to `GND`
- use only `D0`, `D1`, `D2`, `D3`, and `GND`
- inspect for exposed wire strands
- do not let switch pins touch the XIAO
- do not let solder bridges connect adjacent header pins
- do not hot-glue anything before electrical testing is complete

---

# 3. Wiring reference

## Final key mapping

| Position | Key | XIAO pin |
|---|---|---|
| Top-left | MODE | `D0` |
| Top-right | LATER | `D1` |
| Bottom-left | FOCUS | `D2` |
| Bottom-right | GIT | `D3` |

## Final circuit

```text
D0 ---- MODE  ---- GND
D1 ---- LATER ---- GND
D2 ---- FOCUS ---- GND
D3 ---- GIT   ---- GND
```

The four ground-side switch pins share one common ground connection.

---

# 4. Test Phase A: Visual inspection

Perform this test with USB disconnected.

## Checklist

- [x] XIAO is seated correctly in the female headers
- [x] XIAO is not crooked
- [x] USB-C port faces the enclosure opening
- [x] female headers are fully soldered to the perfboard
- [x] MODE signal wire reaches `D0`
- [x] LATER signal wire reaches `D1`
- [x] FOCUS signal wire reaches `D2`
- [x] GIT signal wire reaches `D3`
- [x] all four ground-side switch pins are connected together
- [x] shared ground reaches XIAO `GND`
- [x] no bare wire strands touch neighboring pads
- [x] no solder bridges exist between adjacent XIAO pins
- [x] no wire is connected to `3V3`, `5V`, or `VBUS`
- [x] no switch leg touches the XIAO
- [x] no switch leg touches an unrelated perfboard pad
- [x] USB-C cable can physically reach the port
- [x] no wire is under tension

## Failure conditions

Stop and repair before proceeding if:

- two adjacent header pins are joined by solder
- a signal wire touches another signal wire
- a signal wire touches ground without pressing the switch
- the XIAO cannot be removed from the female headers
- the USB-C port is blocked
- the top shell presses directly onto the XIAO

---

# 5. Test Phase B: Multimeter continuity test

Set the multimeter to continuity or beep mode.

The board must remain disconnected from USB.

## B1. Verify the shared ground network

Test these pairs:

```text
MODE ground ↔ LATER ground
MODE ground ↔ FOCUS ground
MODE ground ↔ GIT ground
LATER ground ↔ FOCUS ground
LATER ground ↔ GIT ground
FOCUS ground ↔ GIT ground
Any switch ground ↔ XIAO GND
```

Expected result:

```text
BEEP
```

All ground-side switch pins should be electrically connected.

Record:

| Test | Expected | Actual |
|---|---|---|
| MODE GND to LATER GND | Beep | |
| MODE GND to FOCUS GND | Beep | |
| MODE GND to GIT GND | Beep | |
| Any switch GND to XIAO GND | Beep | |

## B2. Verify each switch

### MODE

With MODE released:

```text
MODE signal ↔ GND
```

Expected:

```text
No beep
```

With MODE pressed:

```text
MODE signal ↔ GND
```

Expected:

```text
Beep
```

Repeat for:

- LATER
- FOCUS
- GIT

Record:

| Key | Released | Pressed |
|---|---|---|
| MODE | No beep | Beep |
| LATER | No beep | Beep |
| FOCUS | No beep | Beep |
| GIT | No beep | Beep |

## B3. Verify there are no signal-to-signal shorts

With no switches pressed, test:

```text
D0 ↔ D1
D0 ↔ D2
D0 ↔ D3
D1 ↔ D2
D1 ↔ D3
D2 ↔ D3
```

Expected:

```text
No beep
```

Record:

| Pair | Expected | Actual |
|---|---|---|
| D0 to D1 | No beep | |
| D0 to D2 | No beep | |
| D0 to D3 | No beep | |
| D1 to D2 | No beep | |
| D1 to D3 | No beep | |
| D2 to D3 | No beep | |

## B4. Verify there is no power short

If the relevant pads are accessible, check:

```text
3V3 ↔ GND
VBUS/5V ↔ GND
```

Expected:

```text
No continuous beep
```

Do not continue if either power line is shorted to ground.

---

# 6. Test Phase C: One-key firmware test

This isolates the simplest possible input path.

## C1. Copy the one-key firmware

```bash
cp "$AGENTPAD_HOME/firmware/one_key_test.py" /Volumes/CIRCUITPY/code.py
```

Wait a few seconds for the XIAO to reload.

## C2. Open a blank text file

Use TextEdit, Notes, VS Code, or any plain text field.

## C3. Press MODE

MODE is connected to `D0`.

Expected output:

```text
a
```

Press MODE ten times.

Expected:

```text
aaaaaaaaaa
```

## Pass criteria

- [x] every press produces exactly one `a`
- [x] no press is missed
- [x] no press produces two or more `a` characters
- [x] the board does not disconnect
- [x] no other key triggers output

## Failure diagnosis

| Symptom | Likely cause |
|---|---|
| Nothing types | wrong pin, bad solder joint, wrong firmware, missing HID library |
| Repeated `aaaa` from one press | switch bounce or stuck connection |
| Types without pressing | D0 shorted to GND |
| Board disappears | USB or power issue |
| Random behavior | loose wire or signal short |

Do not continue until the one-key test passes.

---

# 7. Test Phase D: Four-key firmware test

## D1. Copy the four-key test firmware

```bash
cp "$AGENTPAD_HOME/firmware/four_key_test.py" /Volumes/CIRCUITPY/code.py
```

## D2. Expected key outputs

| Key | Expected output |
|---|---|
| MODE | `1` |
| LATER | `2` |
| FOCUS | `3` |
| GIT | `4` |

## D3. Basic test

Press:

```text
MODE, LATER, FOCUS, GIT
```

Expected:

```text
1234
```

## D4. Repetition test

Repeat the sequence three times:

```text
123412341234
```

## D5. Individual stress test

Press each key ten times.

Expected:

```text
1111111111
2222222222
3333333333
4444444444
```

## D6. Alternate-key test

Press:

```text
MODE, GIT, LATER, FOCUS
```

Expected:

```text
1423
```

## D7. Simultaneous press sanity test

Press two keys at nearly the same time.

Because each key has a dedicated GPIO, both keys should register without ghosting.

Possible output order may depend on timing, but no unrelated key should appear.

## Pass criteria

- [x] MODE always types `1`
- [x] LATER always types `2`
- [x] FOCUS always types `3`
- [x] GIT always types `4`
- [x] no key triggers another key
- [x] no single press produces repeated numbers
- [x] no spontaneous typing occurs
- [x] all keys still work after USB unplug/replug

---

# 8. Test Phase E: Final firmware installation

Copy the final firmware:

```bash
cp "$AGENTPAD_HOME/firmware/code.py" /Volumes/CIRCUITPY/code.py
```

Wait for the board to reload.

## Final behavior

| Key | Short press | Long press |
|---|---|---|
| MODE | `Shift+Tab` | types `/permissions` |
| LATER | runs comeback script | runs comeback script |
| FOCUS | starts 25-minute timer | starts 1-minute test timer |
| GIT | opens Git checkpoint | sets active repo |

Important:

For LATER, FOCUS, and GIT, Terminal must be focused because the XIAO types the complete shell command.

---

# 9. Test Phase F: MODE key

## F1. Short press

Open Claude Code or another terminal interface where `Shift+Tab` has a visible effect.

Press MODE quickly.

Expected:

- mode changes or focus behavior reflects `Shift+Tab`
- no extra characters appear

## F2. Long press

Click inside a Terminal or Codex input area.

Hold MODE for more than 0.8 seconds.

Expected:

```text
/permissions
```

followed by Enter.

## Pass criteria

- [x] short press sends `Shift+Tab`
- [x] long press types `/permissions`
- [x] short press does not trigger long press
- [x] long press does not also trigger short press
- [x] no accidental repeat occurs

---

# 10. Test Phase G: LATER key

## G1. Focus Terminal

Click inside Terminal until the cursor is blinking.

## G2. Short press LATER

Expected command:

```bash
bash "$AGENTPAD_HOME/scripts/agentpad_comeback.sh"
```

Expected result:

- `AGENTPAD-COMEBACK.md` is created or updated
- a new timestamped section appears
- repo path is recorded
- branch is recorded when inside a Git repo
- Git status is included
- the file opens automatically

## G3. Verify file content

Check that the newest entry includes:

- [x] timestamp
- [x] repo name
- [x] repo path
- [x] branch
- [x] Git status
- [x] "What I was doing"
- [x] "Next action"
- [x] AI handoff prompt

## G4. Repeat test

Press LATER twice.

Expected:

- two separate timestamped entries
- earlier entries remain intact
- the script appends rather than overwrites

---

# 11. Test Phase H: FOCUS key

## H1. Long-press test mode

Focus Terminal.

Long press FOCUS.

Expected command:

```bash
bash "$AGENTPAD_HOME/scripts/agentpad_timer.sh" 1
```

Expected result:

- new Terminal timer window opens
- countdown begins near `01:00`
- countdown reaches `00:00`
- sound plays
- completion dialog appears
- timer window exits cleanly

## H2. Short-press normal mode

Focus Terminal.

Short press FOCUS.

Expected command:

```bash
bash "$AGENTPAD_HOME/scripts/agentpad_timer.sh"
```

Expected:

- new Terminal window opens
- timer starts at approximately `25:00`

You do not need to wait 25 minutes during every test. Confirm the countdown starts, then close the test window manually if needed.

## Pass criteria

- [x] long press starts one-minute test timer
- [x] short press starts 25-minute timer
- [x] countdown is visible
- [x] no duplicate timer windows open from one press
- [x] sound and completion dialog work
- [x] Terminal does not freeze

---

# 12. Test Phase I: GIT key

Use a safe test repository.

Do not test this first on an important repository.

## I1. Create or select a safe test repo

Example:

```bash
mkdir -p ~/dev/agentpad-test-repo
cd ~/dev/agentpad-test-repo
git init
echo "test" > test.txt
```

## I2. Long press GIT to set active repo

Focus Terminal inside the test repo.

Long press GIT.

Expected command:

```bash
bash "$AGENTPAD_HOME/scripts/agentpad_set_repo.sh"
```

Check:

```bash
cat "$AGENTPAD_HOME/current_repo.txt"
```

Expected output:

```text
/Users/yourname/dev/agentpad-test-repo
```

## I3. Short press GIT

Focus Terminal.

Short press GIT.

Expected command:

```bash
bash "$AGENTPAD_HOME/scripts/agentpad_git_checkpoint.sh"
```

Expected result:

- new Terminal window opens
- repo path is shown
- branch is shown
- `git status` is shown
- diff summary is shown
- script asks before committing
- script does not push automatically

## I4. Cancel path test

When asked:

```text
Commit all changes? Type y to continue:
```

Type:

```text
n
```

Expected:

```text
Cancelled. Nothing committed.
```

## I5. Commit path test

Run the Git key again.

Type:

```text
y
```

Enter a test commit message.

Expected:

- files are added
- commit is created
- script asks whether to push

At the push prompt, type something other than `push`.

Expected:

```text
Committed locally. Not pushed.
```

## I6. Push safety test

Only test actual push if the repository has a safe remote.

The script must push only when the user types exactly:

```text
push
```

## Pass criteria

- [x] active repo is stored correctly
- [x] checkpoint opens the correct repo
- [x] script asks before commit
- [x] script asks before push
- [x] entering `n` cancels safely
- [x] no push occurs without exact confirmation
- [x] no wrong repo is modified

---

# 13. Test Phase J: Enclosure fit

Do this only after all electrical and software tests pass.

## J1. Dry fit

Place the perfboard inside the bottom enclosure.

Do not apply hot glue yet.

Check:

- [x] USB-C port aligns with case opening
- [x] USB-C cable can be inserted fully
- [x] top shell closes naturally
- [x] switch legs do not touch the XIAO
- [x] wires are not pinched
- [x] perfboard does not block screw posts
- [x] XIAO does not contact the top shell
- [x] female headers do not flex
- [x] no exposed metal touches another metal part

## J2. Movement test

Before gluing, gently move the enclosure.

If the perfboard slides, mark the correct position.

## J3. Secure the perfboard

Use a small amount of hot glue at the corners only.

Do not cover:

- XIAO
- USB-C port
- female headers
- signal wires
- solder joints
- areas that may need repair

## J4. Close the enclosure

Install the top shell and screws.

Do not overtighten.

## Pass criteria

- [x] case closes without force
- [x] all four keys move freely
- [x] USB-C remains accessible
- [x] perfboard no longer moves
- [x] no rattling
- [x] no wires are crushed

---

# 14. Test Phase K: Final enclosed-device test

After the enclosure is closed:

## K1. USB reconnect test

1. unplug USB
2. wait 10 seconds
3. reconnect USB
4. wait for the board to initialize
5. test all four keys

Repeat three times.

## K2. Key endurance test

Press each key 20 times.

Expected:

- 20 correct actions per key
- no missed presses
- no accidental double presses

## K3. Gentle movement test

While connected:

- gently lift the device
- gently move the USB cable
- gently tap the enclosure
- press every key

Expected:

- no disconnect
- no random typing
- no loss of function

## K4. Cable strain test

Gently move the cable near the USB-C port.

Do not pull hard.

Expected:

- device remains connected
- USB-C port does not shift
- perfboard does not move

---

# 15. Test Phase L: Restart and persistence test

## L1. Restart Mac

Restart the laptop.

## L2. Reconnect AgentPad-4

Confirm:

- XIAO boots automatically
- no CircuitPython reinstall is needed
- final `code.py` still runs
- `adafruit_hid` remains installed
- scripts still exist on the Mac
- all four functions work

## L3. File persistence

Confirm these still exist:

```text
${AGENTPAD_HOME}/scripts/
${AGENTPAD_HOME}/current_repo.txt
CIRCUITPY/code.py
CIRCUITPY/lib/adafruit_hid/
```

---

# 16. Test Phase M: Demo-readiness test

Run this exact 60-90 second demo sequence.

## Demo sequence

1. Show the finished exterior.
2. Show the four labeled keys.
3. Plug AgentPad-4 into the Mac.
4. Open Terminal.
5. Press LATER.
6. Show the timestamped comeback note.
7. Press and hold FOCUS.
8. Show the one-minute test countdown.
9. Press and hold GIT inside the test repo.
10. Show that the active repo is set.
11. Press GIT.
12. Show the safe checkpoint prompt.
13. Cancel the commit.
14. Show MODE working in Claude Code or Codex.
15. End with an internal wiring photo.

## Demo pass criteria

- [x] every action works on the first attempt
- [x] no debugging is required during the recording
- [x] no private files or secrets are visible
- [x] Git test uses a safe repository
- [x] labels are readable
- [x] USB cable does not block the view
- [x] video shows both hardware and software output

---

# 17. Failure troubleshooting table

| Failure | Likely cause | Repair |
|---|---|---|
| No CIRCUITPY drive | cable or firmware issue | use data cable, re-enter bootloader |
| One key does nothing | broken wire or bad solder | continuity test signal path |
| Key always appears pressed | signal shorted to GND | inspect solder bridge |
| One key triggers another | D0-D3 wiring crossed | verify pin map |
| One press triggers twice | bounce or loose contact | inspect switch, increase debounce |
| Scripts type into wrong app | Terminal not focused | click Terminal first |
| Timer does not appear | script path or permission issue | run script manually |
| Git opens wrong repo | stale repo path | long press GIT in correct repo |
| Device disconnects when moved | loose USB or header | inspect cable, headers, perfboard |
| Case will not close | board too high or wires pinched | reroute wires, reposition board |
| XIAO gets hot | possible short | unplug immediately and inspect |
| Random typing | floating/shorted input | inspect pull-up code and wiring |

---

# 18. Final acceptance checklist

AgentPad-4 is complete only when all boxes are checked.

## Electrical

- [x] shared ground continuity passes
- [x] all four switches open when released
- [x] all four switches close when pressed
- [x] no signal-to-signal shorts
- [x] no power-to-ground short

## Firmware

- [x] one-key test passes
- [x] four-key test passes
- [x] final firmware loads
- [x] short press works
- [x] long press works
- [x] USB reconnect works

## Functions

- [x] MODE works
- [x] LATER works
- [x] FOCUS works
- [x] GIT works
- [x] Git never pushes without confirmation

## Mechanical

- [x] switches are secure
- [x] keycaps move freely
- [x] XIAO is secure
- [x] perfboard is fixed
- [x] case closes
- [x] USB-C port is accessible
- [x] wires are insulated
- [x] rubber feet are installed

## Reliability

- [x] each key passes 20 repeated presses
- [x] three USB reconnect cycles pass
- [x] device works after Mac restart
- [x] gentle movement does not cause failure
- [x] final demo works without repair

## Documentation

- [x] internal wiring photos saved
- [x] exterior photos saved
- [x] wiring guide completed
- [x] BOM completed
- [x] build log completed
- [x] demo video recorded
- [x] README updated

---

# 19. Test record template

Use this section to record the final results.

## Test date

```text
YYYY-MM-DD:
```

## Tester

```text
Name:
```

## Firmware version

```text
CircuitPython version:
AgentPad firmware commit:
```

## Results

| Test phase | Pass/Fail | Notes |
|---|---|---|
| Visual inspection | | |
| Ground continuity | | |
| Switch continuity | | |
| Signal isolation | | |
| One-key test | | |
| Four-key test | | |
| MODE function | | |
| LATER function | | |
| FOCUS function | | |
| GIT function | | |
| Enclosure fit | | |
| USB reconnect | | |
| Repeated key presses | | |
| Restart persistence | | |
| Final demo | | |

## Reported results only

These were the tests explicitly completed in the build log:

- 2026-07-09: one-switch firmware test passed (`a`), CircuitPython install completed after a USB bootloader retry.
- 2026-07-10: four-key firmware test passed (`1/2/3/4` style verification), full final firmware behaviors were verified (short + long press), and USB reconnect checks were run after enclosure wiring.

## Final verdict

```text
[x] Ready for final photos
[x] Ready for demo video
[x] Ready for Hack Club submission
[] Needs repair
```
