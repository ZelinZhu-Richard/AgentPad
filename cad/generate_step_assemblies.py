"""Generate and validate the simplified AgentPad-4 STEP assemblies."""

from __future__ import annotations

import argparse
import math
from pathlib import Path

import cadquery as cq
from cadquery import Assembly, Color


# Coordinate convention: x=0 is left, y=0 is front, z=0 is the case bottom.
CASE_SIZE = 80.0
WALL = 2.5
FLOOR = 2.0
SHELL_HEIGHT = 26.0
LID_THICKNESS = 1.6

SWITCH_HOLE = 14.2
SWITCH_SPACING = 19.05
LID_HOLE = 3.2
POST_SIZE = 7.0
POST_PILOT = 2.2
AS_BUILT_POST_HEIGHT = 22.5
REVISED_POST_HEIGHT = 24.0

SWITCH_BODY_XY = 14.0
SWITCH_BODY_HEIGHT = 5.0
SWITCH_BODY_CENTER_Z = 26.8
KEYCAP_XY = 16.0
KEYCAP_HEIGHT = 9.0
KEYCAP_BOTTOM_Z = 29.3

PERFBOARD_W = 56.0
PERFBOARD_D = 34.0
PERFBOARD_H = 3.0
PERFBOARD_CENTER = (30.5, 40.0, 3.5)

XIAO_W = 21.0
XIAO_D = 17.8
XIAO_H = 2.0
XIAO_CENTER = (13.0, 40.0, 13.0)
XIAO_USB_LENGTH = 3.0
XIAO_USB_W = 8.5
XIAO_USB_H = 4.5
USB_CENTER = (WALL / 2, 40.0, 13.0)

HEADER_LENGTH = 17.78
HEADER_WIDTH = 1.5
HEADER_HEIGHT = 7.0
HEADER_CENTER_X = 13.0
HEADER_CENTER_YS = (32.38, 47.62)
HEADER_CENTER_Z = 8.5

AS_BUILT_NOTCH_W = 22.0
REVISED_USB_W = 14.0
REVISED_USB_H = 8.0
CUT_OVERTRAVEL = 0.2

EXPECTED_NAMES = (
    "Bottom shell",
    "Top plate",
    "MX switch 1",
    "MX switch 2",
    "MX switch 3",
    "MX switch 4",
    "XDA keycap 1",
    "XDA keycap 2",
    "XDA keycap 3",
    "XDA keycap 4",
    "Internal perfboard reference",
    "Female header 1",
    "Female header 2",
    "Simplified XIAO RP2040 reference",
)

GEOMETRY_TOLERANCE = 1e-5
EXPORT_TOLERANCE = 1e-3


def centered_box(
    length: float,
    width: float,
    height: float,
    center: tuple[float, float, float],
) -> cq.Workplane:
    """Return an axis-aligned box positioned by its center."""
    return cq.Workplane("XY").box(length, width, height).translate(center)


def as_shape(item: cq.Workplane | cq.Shape) -> cq.Shape:
    """Return the underlying CadQuery shape for a workplane or shape."""
    return item.val() if isinstance(item, cq.Workplane) else item


def bounds(item: cq.Workplane | cq.Shape) -> tuple[float, float, float, float, float, float]:
    """Return xmin, xmax, ymin, ymax, zmin, and zmax."""
    box = as_shape(item).BoundingBox()
    return (box.xmin, box.xmax, box.ymin, box.ymax, box.zmin, box.zmax)


def assert_close(actual: float, expected: float, label: str, tolerance: float = GEOMETRY_TOLERANCE) -> None:
    if not math.isclose(actual, expected, abs_tol=tolerance):
        raise ValueError(f"{label}: expected {expected}, got {actual}")


def assert_bounds(
    item: cq.Workplane | cq.Shape,
    expected: tuple[float, float, float, float, float, float],
    label: str,
    tolerance: float = GEOMETRY_TOLERANCE,
) -> None:
    for axis, actual, wanted in zip(
        ("xmin", "xmax", "ymin", "ymax", "zmin", "zmax"),
        bounds(item),
        expected,
    ):
        assert_close(actual, wanted, f"{label} {axis}", tolerance)


def intersection_volume(
    first: cq.Workplane | cq.Shape,
    second: cq.Workplane | cq.Shape,
) -> float:
    """Return the positive-volume overlap between two shapes."""
    common = as_shape(first).intersect(as_shape(second))
    return common.Volume() if not common.isNull() else 0.0


def assert_no_overlap(
    first: cq.Workplane | cq.Shape,
    second: cq.Workplane | cq.Shape,
    label: str,
) -> None:
    volume = intersection_volume(first, second)
    if volume > GEOMETRY_TOLERANCE:
        raise ValueError(f"{label}: unexpected overlap volume {volume}")


def switch_positions() -> list[tuple[float, float]]:
    """Return the four switch centers, ordered top-left to bottom-right."""
    mid = CASE_SIZE / 2
    lower = mid - SWITCH_SPACING / 2
    upper = mid + SWITCH_SPACING / 2
    return [(lower, upper), (upper, upper), (lower, lower), (upper, lower)]


def build_bottom_shell(as_built: bool) -> cq.Workplane:
    outer = centered_box(
        CASE_SIZE,
        CASE_SIZE,
        SHELL_HEIGHT,
        (CASE_SIZE / 2, CASE_SIZE / 2, SHELL_HEIGHT / 2),
    )
    cavity_height = SHELL_HEIGHT - FLOOR + CUT_OVERTRAVEL
    inner = centered_box(
        CASE_SIZE - 2 * WALL,
        CASE_SIZE - 2 * WALL,
        cavity_height,
        (CASE_SIZE / 2, CASE_SIZE / 2, FLOOR + cavity_height / 2),
    )
    shell = outer.cut(inner)

    post_height = AS_BUILT_POST_HEIGHT if as_built else REVISED_POST_HEIGHT
    for x in (7.0, CASE_SIZE - 7.0):
        for y in (7.0, CASE_SIZE - 7.0):
            post = centered_box(
                POST_SIZE,
                POST_SIZE,
                post_height,
                (x, y, FLOOR + post_height / 2),
            )
            pilot = centered_box(
                POST_PILOT,
                POST_PILOT,
                post_height + CUT_OVERTRAVEL,
                (x, y, FLOOR + post_height / 2),
            )
            shell = shell.union(post).cut(pilot)

    if as_built:
        notch_height = SHELL_HEIGHT - FLOOR + CUT_OVERTRAVEL / 2
        opening = centered_box(
            WALL + CUT_OVERTRAVEL,
            AS_BUILT_NOTCH_W,
            notch_height,
            (WALL / 2, CASE_SIZE / 2, FLOOR + notch_height / 2),
        )
    else:
        opening = centered_box(
            WALL + CUT_OVERTRAVEL,
            REVISED_USB_W,
            REVISED_USB_H,
            USB_CENTER,
        )

    return shell.cut(opening)


def build_top_plate() -> cq.Workplane:
    plate_center_z = SHELL_HEIGHT + LID_THICKNESS / 2
    plate = centered_box(
        CASE_SIZE,
        CASE_SIZE,
        LID_THICKNESS,
        (CASE_SIZE / 2, CASE_SIZE / 2, plate_center_z),
    )

    cut_height = LID_THICKNESS + CUT_OVERTRAVEL
    for x, y in switch_positions():
        plate = plate.cut(
            centered_box(
                SWITCH_HOLE,
                SWITCH_HOLE,
                cut_height,
                (x, y, plate_center_z),
            )
        )

    for x in (7.0, CASE_SIZE - 7.0):
        for y in (7.0, CASE_SIZE - 7.0):
            plate = plate.cut(
                centered_box(
                    LID_HOLE,
                    LID_HOLE,
                    cut_height,
                    (x, y, plate_center_z),
                )
            )

    return plate


def build_switches() -> list[tuple[str, cq.Workplane, Color]]:
    switches = []
    for index, (x, y) in enumerate(switch_positions(), start=1):
        switch = centered_box(
            SWITCH_BODY_XY,
            SWITCH_BODY_XY,
            SWITCH_BODY_HEIGHT,
            (x, y, SWITCH_BODY_CENTER_Z),
        )
        switches.append((f"MX switch {index}", switch, Color(0.9, 0.9, 0.88)))
    return switches


def build_keycaps() -> list[tuple[str, cq.Workplane, Color]]:
    keycaps = []
    keycap_center_z = KEYCAP_BOTTOM_Z + KEYCAP_HEIGHT / 2
    for index, (x, y) in enumerate(switch_positions(), start=1):
        keycap = centered_box(
            KEYCAP_XY,
            KEYCAP_XY,
            KEYCAP_HEIGHT,
            (x, y, keycap_center_z),
        )
        keycaps.append((f"XDA keycap {index}", keycap, Color(0.58, 0.03, 0.03)))
    return keycaps


def build_perfboard() -> cq.Workplane:
    return centered_box(PERFBOARD_W, PERFBOARD_D, PERFBOARD_H, PERFBOARD_CENTER)


def build_headers() -> list[tuple[str, cq.Workplane, Color]]:
    headers = []
    for index, center_y in enumerate(HEADER_CENTER_YS, start=1):
        header = centered_box(
            HEADER_LENGTH,
            HEADER_WIDTH,
            HEADER_HEIGHT,
            (HEADER_CENTER_X, center_y, HEADER_CENTER_Z),
        )
        headers.append((f"Female header {index}", header, Color(0.72, 0.55, 0.12)))
    return headers


def build_xiao() -> cq.Workplane:
    board = centered_box(XIAO_W, XIAO_D, XIAO_H, XIAO_CENTER)
    port = centered_box(
        XIAO_USB_LENGTH,
        XIAO_USB_W,
        XIAO_USB_H,
        USB_CENTER,
    )
    return board.union(port)


def build_components(as_built: bool) -> dict[str, cq.Workplane]:
    components: dict[str, cq.Workplane] = {
        "Bottom shell": build_bottom_shell(as_built),
        "Top plate": build_top_plate(),
    }
    components.update({name: shape for name, shape, _ in build_switches()})
    components.update({name: shape for name, shape, _ in build_keycaps()})
    components["Internal perfboard reference"] = build_perfboard()
    components.update({name: shape for name, shape, _ in build_headers()})
    components["Simplified XIAO RP2040 reference"] = build_xiao()
    return components


def build_assembly(as_built: bool) -> tuple[Assembly, dict[str, cq.Workplane]]:
    components = build_components(as_built)
    colors = {
        "Bottom shell": Color(0.78, 0.04, 0.03),
        "Top plate": Color(0.86, 0.06, 0.04),
        "Internal perfboard reference": Color(0.12, 0.25, 0.55),
        "Simplified XIAO RP2040 reference": Color(0.06, 0.38, 0.16),
    }
    colors.update({name: color for name, _, color in build_switches()})
    colors.update({name: color for name, _, color in build_keycaps()})
    colors.update({name: color for name, _, color in build_headers()})

    assembly = Assembly()
    for name in EXPECTED_NAMES:
        assembly.add(components[name], name=name, color=colors[name])
    return assembly, components


def validate_component_geometry(
    as_built: bool,
    components: dict[str, cq.Workplane],
) -> None:
    variant = "as-built" if as_built else "revised"
    if tuple(components) != EXPECTED_NAMES:
        raise ValueError(f"{variant}: assembly names or order changed")

    for name, component in components.items():
        shape = as_shape(component)
        if not shape.isValid() or shape.Volume() <= 0:
            raise ValueError(f"{variant}: {name} is not a valid positive-volume shape")

    shell = components["Bottom shell"]
    lid = components["Top plate"]
    assert_bounds(shell, (0.0, 80.0, 0.0, 80.0, 0.0, 26.0), f"{variant} shell")
    assert_bounds(lid, (0.0, 80.0, 0.0, 80.0, 26.0, 27.6), f"{variant} lid")
    assert_no_overlap(shell, lid, f"{variant} shell/lid")

    expected_positions = (30.475, 49.525)
    actual_axes = sorted({coordinate for point in switch_positions() for coordinate in point})
    for actual, expected in zip(actual_axes, expected_positions):
        assert_close(actual, expected, f"{variant} switch center")

    plate_center_z = SHELL_HEIGHT + LID_THICKNESS / 2
    for index, (x, y) in enumerate(switch_positions(), start=1):
        opening_probe = centered_box(
            SWITCH_HOLE,
            SWITCH_HOLE,
            LID_THICKNESS,
            (x, y, plate_center_z),
        )
        assert_no_overlap(lid, opening_probe, f"{variant} switch hole {index}")

        switch = components[f"MX switch {index}"]
        keycap = components[f"XDA keycap {index}"]
        assert_bounds(
            switch,
            (
                x - SWITCH_BODY_XY / 2,
                x + SWITCH_BODY_XY / 2,
                y - SWITCH_BODY_XY / 2,
                y + SWITCH_BODY_XY / 2,
                24.3,
                29.3,
            ),
            f"{variant} switch {index}",
        )
        assert_bounds(
            keycap,
            (
                x - KEYCAP_XY / 2,
                x + KEYCAP_XY / 2,
                y - KEYCAP_XY / 2,
                y + KEYCAP_XY / 2,
                29.3,
                38.3,
            ),
            f"{variant} keycap {index}",
        )
        assert_no_overlap(lid, switch, f"{variant} lid/switch {index}")
        assert_no_overlap(switch, keycap, f"{variant} switch/keycap {index}")

    post_height = AS_BUILT_POST_HEIGHT if as_built else REVISED_POST_HEIGHT
    post_top = FLOOR + post_height
    assert_close(
        SHELL_HEIGHT - post_top,
        1.5 if as_built else 0.0,
        f"{variant} post-to-lid gap",
    )
    post_material_probe = centered_box(1.0, 1.0, 0.1, (4.5, 4.5, post_top - 0.05))
    if intersection_volume(shell, post_material_probe) <= GEOMETRY_TOLERANCE:
        raise ValueError(f"{variant}: post does not reach its expected top")
    above_post_probe = centered_box(1.0, 1.0, 0.1, (4.5, 4.5, post_top + 0.05))
    assert_no_overlap(shell, above_post_probe, f"{variant} space above post")

    if as_built:
        opening_probe = centered_box(WALL, 22.0, 24.0, (WALL / 2, 40.0, 14.0))
    else:
        opening_probe = centered_box(WALL, 14.0, 8.0, USB_CENTER)
    assert_no_overlap(shell, opening_probe, f"{variant} USB opening")

    assert_bounds(
        components["Internal perfboard reference"],
        (2.5, 58.5, 23.0, 57.0, 2.0, 5.0),
        f"{variant} perfboard",
    )
    xiao = components["Simplified XIAO RP2040 reference"]
    assert_bounds(xiao, (-0.25, 23.5, 31.1, 48.9, 10.75, 15.25), f"{variant} XIAO reference")
    if len(as_shape(xiao).Solids()) != 1:
        raise ValueError(f"{variant}: XIAO board and USB reference are disconnected")

    for index, expected_y in enumerate(HEADER_CENTER_YS, start=1):
        header = components[f"Female header {index}"]
        assert_bounds(
            header,
            (
                HEADER_CENTER_X - HEADER_LENGTH / 2,
                HEADER_CENTER_X + HEADER_LENGTH / 2,
                expected_y - HEADER_WIDTH / 2,
                expected_y + HEADER_WIDTH / 2,
                5.0,
                12.0,
            ),
            f"{variant} header {index}",
        )

    internal_names = (
        "Internal perfboard reference",
        "Female header 1",
        "Female header 2",
        "Simplified XIAO RP2040 reference",
    )
    for name in internal_names:
        assert_no_overlap(shell, components[name], f"{variant} shell/{name}")


def validate_variants(
    as_built_components: dict[str, cq.Workplane],
    revised_components: dict[str, cq.Workplane],
) -> None:
    as_built_shell = as_shape(as_built_components["Bottom shell"])
    revised_shell = as_shape(revised_components["Bottom shell"])
    if math.isclose(
        as_built_shell.Volume(),
        revised_shell.Volume(),
        abs_tol=GEOMETRY_TOLERANCE,
    ):
        raise ValueError("as-built and revised shell volumes unexpectedly match")

    for name in EXPECTED_NAMES[1:]:
        first = as_shape(as_built_components[name])
        second = as_shape(revised_components[name])
        assert_close(first.Volume(), second.Volume(), f"variant volume for {name}")
        for axis, first_bound, second_bound in zip(
            ("xmin", "xmax", "ymin", "ymax", "zmin", "zmax"),
            bounds(first),
            bounds(second),
        ):
            assert_close(first_bound, second_bound, f"variant {name} {axis}")


def validate_export(path: Path) -> None:
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError(f"missing or empty STEP export: {path}")

    imported_assembly = cq.Assembly.importStep(str(path), unit="MM")
    imported_names = tuple(child.name for child in imported_assembly.children)
    if imported_names != EXPECTED_NAMES:
        raise ValueError(
            f"{path.name}: expected assembly names {EXPECTED_NAMES}, got {imported_names}"
        )
    if any(child.color is None for child in imported_assembly.children):
        raise ValueError(f"{path.name}: one or more assembly colors were lost")

    for name, node in imported_assembly.traverse():
        for shape in node.shapes:
            if not shape.isValid() or shape.Volume() <= 0:
                raise ValueError(f"{path.name}: invalid imported component {name!r}")

    imported_shape = imported_assembly.toCompound()
    if not imported_shape.isValid() or imported_shape.Volume() <= 0:
        raise ValueError(f"invalid STEP round trip: {path}")

    solids = imported_shape.Solids()
    if len(solids) != len(EXPECTED_NAMES):
        raise ValueError(
            f"{path.name}: expected {len(EXPECTED_NAMES)} solids, got {len(solids)}"
        )
    if any(not solid.isValid() or solid.Volume() <= 0 for solid in solids):
        raise ValueError(f"{path.name}: invalid solid after STEP import")

    assert_bounds(
        imported_shape,
        (-0.25, 80.0, 0.0, 80.0, 0.0, 38.3),
        path.name,
        EXPORT_TOLERANCE,
    )

    step_text = path.read_text(encoding="utf-8", errors="ignore")
    for name in EXPECTED_NAMES:
        if name not in step_text:
            raise ValueError(f"{path.name}: missing assembly name {name!r}")
    if "OPEN_SHELL" in step_text:
        raise ValueError(f"{path.name}: export contains an open shell")
    if not step_text.rstrip().endswith("END-ISO-10303-21;"):
        raise ValueError(f"{path.name}: incomplete STEP footer")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Generate validated AgentPad-4 simplified STEP assemblies."
    )
    parser.add_argument(
        "--out-dir",
        default=".",
        help="Directory where STEP files are written.",
    )
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    as_built, as_built_components = build_assembly(as_built=True)
    revised, revised_components = build_assembly(as_built=False)
    validate_component_geometry(True, as_built_components)
    validate_component_geometry(False, revised_components)
    validate_variants(as_built_components, revised_components)

    as_built_path = out_dir / "agentpad4_full_assembly_as_built.step"
    revised_path = out_dir / "agentpad4_full_assembly_revised.step"
    as_built.export(str(as_built_path))
    revised.export(str(revised_path))
    validate_export(as_built_path)
    validate_export(revised_path)

    print(f"Validated and wrote: {as_built_path}")
    print(f"Validated and wrote: {revised_path}")


if __name__ == "__main__":
    main()
