// AgentPad-4 simple case generator
// Units: mm
// These files are for a handwired/perfboard macropad, not a custom PCB.
// Default design: 2x2 MX-switch macropad, XIAO RP2040, 80x80mm case.

// Coordinate convention: x=0 is left, y=0 is front, z=0 is the case bottom.
// Select "bottom" or "top" from the command line with -D 'part="..."'.
part = "bottom";

case_w = 80;
case_d = 80;
wall = 2.5;
floor_h = 2;
bottom_h = 26;
plate_h = 1.6;
switch_hole = 14.2; // print test first; adjust to 14.0-14.4 if needed
spacing = 19.05;
screw_hole = 3.2;
post_pilot = 2.2;

module top_plate() {
    difference() {
        cube([case_w, case_d, plate_h]);
        for (x=[case_w/2-spacing/2, case_w/2+spacing/2])
        for (y=[case_d/2-spacing/2, case_d/2+spacing/2])
            translate([x-switch_hole/2, y-switch_hole/2, -0.1]) cube([switch_hole, switch_hole, plate_h+0.2]);
        for (x=[7, case_w-7])
        for (y=[7, case_d-7])
            translate([x-screw_hole/2, y-screw_hole/2, -0.1]) cube([screw_hole, screw_hole, plate_h+0.2]);
    }
}

module bottom_shell() {
    difference() {
        union() {
            cube([case_w, case_d, floor_h]);
            // Left wall split around the photographed, top-open USB cable notch.
            cube([wall, 29, bottom_h]);
            translate([0, 51, 0]) cube([wall, case_d-51, bottom_h]);
            translate([case_w-wall,0,0]) cube([wall, case_d, bottom_h]);
            cube([case_w, wall, bottom_h]);
            translate([0, case_d-wall, 0]) cube([case_w, wall, bottom_h]);
            // posts
            for (x=[7, case_w-7])
            for (y=[7, case_d-7])
                translate([x-3.5, y-3.5, floor_h]) cube([7,7,bottom_h-3.5]);
        }
        for (x=[7, case_w-7])
        for (y=[7, case_d-7])
            translate([x-post_pilot/2, y-post_pilot/2, floor_h-0.1]) cube([post_pilot, post_pilot, bottom_h]);
    }
}

if (part == "top") {
    top_plate();
} else if (part == "bottom") {
    bottom_shell();
} else {
    assert(false, str("Unknown part: ", part));
}
