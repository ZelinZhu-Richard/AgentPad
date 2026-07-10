# AgentPad-4 3D Printable Files

All dimensions are in millimeters.

## Orientation

The enclosure CAD uses this coordinate convention:

- `x=0` is the left side, where the USB cable exits.
- `y=0` is the front, closest to the FOCUS and GIT keys.
- `z=0` is the bottom of the enclosure.

The bottom shell is 80 × 80 × 26 mm. The separate 1.6 mm top plate sits on
top of it, so the closed enclosure is 27.6 mm tall before switches and
keycaps are included.

## Files

- `agentpad4_mx_switch_fit_test_30x30.stl`  
  Print this first. It is a 30 × 30 × 1.6 mm test plate with one 14.2 mm MX
  switch cutout.

- `agentpad4_top_plate_80x80_4mx.stl`  
  Main 80 × 80 × 1.6 mm top plate. It holds four MX switches in a 2 × 2
  layout.

- `agentpad4_bottom_shell_80x80x26_usb_slot.stl`  
  As-built 80 × 80 × 26 mm bottom shell. Its 22 mm-wide, top-open cable notch
  is centered on the left wall.

- `agentpad4_optional_xiao_perfboard_tray_56x34.stl`  
  Optional 56 × 34 × 3 mm internal tray. Tape, hot glue, or zip ties can be
  used to secure the XIAO/perfboard assembly.

- `agentpad4_simple_case_parametric.scad`  
  Editable OpenSCAD source for the top plate and as-built bottom shell.

- `agentpad4_full_assembly_as_built.step`  
  Simplified reference assembly matching the photographed wide cable notch
  and preserving the original SCAD's 1.5 mm post-to-lid gap.

- `agentpad4_full_assembly_revised.step`  
  Simplified reference assembly with lid-supporting posts and a centered
  14 × 8 mm USB-C clearance opening.

The STEP electronics are placement references, not manufacturing-accurate
models.

## Suggested print settings

- Material: PLA for the first version.
- Layer height: 0.20 mm.
- Infill: 15–25%.
- Wall/perimeter count: 3.
- Supports: off for the fit test and top plate. Usually off for the bottom
  shell too.

## Critical print order

1. Print `agentpad4_mx_switch_fit_test_30x30.stl` first.
2. Test one switch in the hole.
3. If it is too tight, use a 14.3 or 14.4 mm hole for another fit test.
4. If it is too loose, use a 14.0 or 14.1 mm hole for another fit test.
5. Set `switch_hole` to the tested value before exporting the full top plate.

## Assembly dimensions

- Switch cutouts: 14.2 mm square.
- Switch spacing: 19.05 mm center-to-center.
- Top-plate mounting holes: 3.2 mm square.
- Bottom-shell post pilot holes: 2.2 mm square.
- As-built posts: `z=2..24.5`, leaving 1.5 mm below the lid.
- Revised posts: `z=2..26`, touching the lid underside.
- As-built opening: 22 mm wide, centered at `y=40`, open from `z=2..26`.
- Revised opening: 14 × 8 mm, centered at `y=40`, `z=13`.

Use M2 or M2.5 screws from the laptop screw kit. Do not force the case closed;
reroute wires if it resists.

## OpenSCAD export

The `part` selector accepts `bottom` or `top`:

```bash
openscad \
  -D 'part="bottom"' \
  -o cad/agentpad4_bottom_shell_80x80x26_usb_slot.stl \
  cad/agentpad4_simple_case_parametric.scad

openscad \
  -D 'part="top"' \
  -o cad/agentpad4_top_plate_80x80_4mx.stl \
  cad/agentpad4_simple_case_parametric.scad
```

## STEP assembly generation

Create the isolated CadQuery environment and run the validated generator:

```bash
conda env create -f cad/environment.yml
conda run -n agentpad4-cad \
  python cad/generate_step_assemblies.py --out-dir cad
```

The generator checks the enclosure dimensions, switch placement, post heights,
USB openings, internal reference placement, component count, and STEP
round-trip validation before reporting success.

### As-built and revised versions

- As-built preserves the 22 mm-wide left-wall cable notch and the original
  1.5 mm gap between the posts and lid.
- Revised extends the posts to the lid and replaces the notch with a 14 × 8 mm
  left-wall USB-C opening centered at `y=40`, `z=13`.
- Both use the same 80 × 80 × 26 mm shell, separate 1.6 mm lid, switch layout,
  and simplified internal reference positions.

### Simplified reference geometry

Both STEP files include named, colored references for four MX switches, four
XDA keycaps, perfboard, two female headers, and a 21 × 17.8 mm XIAO RP2040.
Their placement is estimated from the build photos.

The assemblies intentionally omit flexible wiring, the external USB cable,
paper labels, screws, and the optional tray.
