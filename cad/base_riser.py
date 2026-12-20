"""Drop-in 36 mm Base Electronics Riser Ring (`Base_Electronics_Riser`).

Bolts seamlessly between an already-printed `trunk_base` (seated on top at Z = 36 mm
via a chamfered Ø 134.4 mm centering lip + 4 diagonal anti-rotation key tabs) and
`Bottom_Electronics_Lid` (fastened flush into the bottom Z = 0..2.95 mm rabbet with
4x M2.5 x 6 mm screws at `BOTTOM_TRAY_TAB_COORDS`).

Adds ~515 cm³ of unobstructed straight-walled Ø 135 mm electronics volume underneath
`trunk_base` so 3x inline glass/blade fuse holders, 4x WAGO 221-415 blocks, 2-port
data WAGOs, and wire slack fit comfortably without reprinting `trunk_base`.
Includes an open-top rear `-X` (180°) drop-in DC cord slot (7.5 x 12 mm) so pre-wired
barrel pigtails (e.g. Centropower B07C7VSRBG) drop straight in without unclamping.
"""

from __future__ import annotations

import math
from pathlib import Path

import build123d as bd

from common_params import (
    AA050_M25_TAP_DEPTH,
    AA050_M25_TAP_DIA,
    BOTTOM_TRAY_OUTER_DIA,
    BOTTOM_TRAY_TAB_COORDS,
    BOTTOM_TRAY_THICK,
    ROOT_VAULT_CLEAR_DIA,
    ROOT_VAULT_CLEAR_R,
    TRUNK_BASE_FLANGE_R,
)
from trunk import _bark_furrow_depth, assign_toolhead

RISER_HEIGHT = 36.0
TOP_LIP_HEIGHT = 2.60
TOP_LIP_OD = BOTTOM_TRAY_OUTER_DIA - 0.20  # Ø 134.4 mm (0.30 mm radial clearance inside Ø 135.0 mm vault)
TOP_LIP_ID = 126.4  # R = 63.2 mm (> 61.5 mm wand_pillar outer radius -> +1.7 mm radial clearance)
DC_SLOT_W = 7.5  # Captures Ø 11.5 mm molded female DC barrel collar outside while passing twin 18 AWG cord
DC_SLOT_DEPTH = 12.0  # Z = 24.0..36.0 mm open-top drop-in U-slot at rear -X (180°)


def _make_riser_root_profile_solid(height: float) -> bd.Solid:
    """Extrude trunk_base's Z=0 4-diagonal-root flare + bark hub contour cleanly from Z=0..height."""
    # 1. Exact Z=0 4-diagonal-root flare polygon from trunk._make_five_root_flare_solid()
    n_roots = 4
    r_tip = TRUNK_BASE_FLANGE_R
    r_sh = 76.0
    r_bay = 71.5
    ridge_amp = 1.2

    def _root_wire(z: float) -> bd.Wire:
        pts: list[bd.Vector] = []
        for k in range(n_roots):
            base_deg = 45.0 + k * (360.0 / n_roots)
            sector = [
                (base_deg - 45.0, r_bay),
                (base_deg - 32.0, 0.5 * (r_bay + r_sh) - ridge_amp),
                (base_deg - 22.0, r_sh),
                (base_deg - 14.0, 0.5 * (r_sh + r_tip) - ridge_amp * 0.9),
                (base_deg - 7.0, r_tip - 1.5),
                (base_deg - 2.5, r_tip - ridge_amp * 0.6),
                (base_deg, r_tip),
                (base_deg + 2.5, r_tip - ridge_amp * 0.6),
                (base_deg + 7.0, r_tip - 1.5),
                (base_deg + 14.0, 0.5 * (r_sh + r_tip) - ridge_amp * 0.9),
                (base_deg + 22.0, r_sh),
                (base_deg + 32.0, 0.5 * (r_bay + r_sh) - ridge_amp),
            ]
            for deg, r in sector:
                rad = math.radians(deg)
                pts.append(bd.Vector(r * math.cos(rad), r * math.sin(rad), z))
        return bd.Wire.make_polygon(pts)

    flare_col = bd.Solid.make_loft([_root_wire(0.0), _root_wire(height)], ruled=True)

    # 2. Bark-textured R = 72.5 mm cardinal hub shell (matching trunk_base Z=0..14 mm contour)
    n_pts = 120
    hub_wires: list[bd.Wire] = []
    for z_val in (0.0, height):
        pts = []
        for ip in range(n_pts):
            deg = ip * (360.0 / n_pts)
            rad = math.radians(deg)
            d180 = abs(((deg - 180.0 + 180.0) % 360.0) - 180.0)
            hub_env = 0.0 if d180 <= 11.0 else min(1.0, (d180 - 11.0) / 5.0)
            r = 72.5 - hub_env * _bark_furrow_depth(deg, 0.0, max_depth=1.25)
            pts.append(bd.Vector(r * math.cos(rad), r * math.sin(rad), z_val))
        hub_wires.append(bd.Wire.make_polygon(pts))
    hub_col = bd.Solid.make_loft(hub_wires, ruled=True)

    return (flare_col + hub_col).solid()


def _make_gable_vent_cutter(angle_deg: float, z_bot: float = 9.0, straight_h: float = 8.0, width: float = 12.0) -> bd.Solid:
    """Create a 45° self-supporting diamond/gable-roofed ventilation slot through the riser wall."""
    hw = width / 2.0
    pts_2d = [
        (-hw, z_bot),
        (hw, z_bot),
        (hw, z_bot + straight_h),
        (0.0, z_bot + straight_h + hw),
        (-hw, z_bot + straight_h),
        (-hw, z_bot),
    ]

    def _slot_wire(r_pos: float) -> bd.Wire:
        return bd.Wire([
            bd.Edge.make_line((r_pos, pts_2d[i][0], pts_2d[i][1]), (r_pos, pts_2d[i + 1][0], pts_2d[i + 1][1]))
            for i in range(len(pts_2d) - 1)
        ])

    raw = bd.Solid.make_loft([_slot_wire(62.0), _slot_wire(80.0)], ruled=True)
    return bd.Location((0.0, 0.0, 0.0), (0.0, 0.0, angle_deg)) * raw


def build_base_electronics_riser(height: float = RISER_HEIGHT) -> bd.Solid:
    """Build the support-free `Base_Electronics_Riser` pedestal ring (`T1` Dark Brown PLA)."""
    body = _make_riser_root_profile_solid(height)

    # 1. Hollow straight-walled Ø 135.0 mm interior cavity (Z = -0.1..height + 0.1 mm)
    inner_bore = bd.Pos(0.0, 0.0, -0.1) * bd.Cylinder(
        radius=ROOT_VAULT_CLEAR_R,
        height=height + 0.2,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    body = body - inner_bore

    # 2. Bottom rabbet pockets + M2.5 self-tapping holes (identical to trunk_base -> mates with Bottom_Electronics_Lid)
    for tx, ty in BOTTOM_TRAY_TAB_COORDS:
        tdeg = math.degrees(math.atan2(ty, tx))
        tab_pocket = bd.Location((0.0, 0.0, 0.0), (0.0, 0.0, tdeg)) * (
            bd.Pos(71.5, 0.0, -0.1)
            * bd.Box(
                10.6,
                10.6,
                BOTTOM_TRAY_THICK + 0.25,  # Z = 0..2.95 mm
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        tap_hole = bd.Pos(tx, ty, BOTTOM_TRAY_THICK + 0.1) * bd.Cylinder(
            radius=AA050_M25_TAP_DIA / 2.0,
            height=AA050_M25_TAP_DEPTH,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        body = body - tab_pocket - tap_hole

    # 3. Top self-centering alignment ring (Z = height..height + 2.60 mm) with 45° lead-in bevel
    lip_outer_cyl = bd.Pos(0.0, 0.0, height) * bd.Cylinder(
        radius=TOP_LIP_OD / 2.0,
        height=TOP_LIP_HEIGHT - 0.8,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    lip_outer_bevel = bd.Pos(0.0, 0.0, height + TOP_LIP_HEIGHT - 0.8) * bd.Cone(
        bottom_radius=TOP_LIP_OD / 2.0,
        top_radius=TOP_LIP_OD / 2.0 - 0.8,
        height=0.8,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    lip_inner_cut = bd.Pos(0.0, 0.0, height - 0.1) * bd.Cylinder(
        radius=TOP_LIP_ID / 2.0,
        height=TOP_LIP_HEIGHT + 0.3,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    top_lip = (lip_outer_cyl + lip_outer_bevel) - lip_inner_cut
    body = body + top_lip

    # 4. 4x Top diagonal anti-rotation key tabs (nest into trunk_base's 10.6 x 10.6 x 2.95 mm rabbet pockets)
    for tx, ty in BOTTOM_TRAY_TAB_COORDS:
        tdeg = math.degrees(math.atan2(ty, tx))
        key_tab = bd.Location((0.0, 0.0, 0.0), (0.0, 0.0, tdeg)) * (
            bd.Pos(71.0, 0.0, height)
            * bd.Box(
                9.6,  # 0.5 mm clearance per side inside 10.6 mm pocket
                9.6,
                TOP_LIP_HEIGHT,  # 2.60 mm (< 2.95 mm pocket ceiling)
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        body = body + key_tab

    # 5. Open-top rear -X (180°) drop-in DC cord pass-through U-slot (zero unclamping required!)
    #    Centered at Y = 0, Z = height - 12.0 .. height + TOP_LIP_HEIGHT + 1.0
    dc_u_slot = bd.Pos(-70.0, 0.0, height - DC_SLOT_DEPTH) * bd.Box(
        22.0,
        DC_SLOT_W,
        DC_SLOT_DEPTH + TOP_LIP_HEIGHT + 1.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    body = body - dc_u_slot

    # 6. Support-free 45° gable cooling vents on rear/side faces (avoiding front -Y=270° and diagonal roots)
    for vent_deg in (0.0, 90.0, 162.0, 198.0):
        body = body - _make_gable_vent_cutter(vent_deg)

    return assign_toolhead(body.solid(), "Base_Electronics_Riser", 1)


def main() -> None:
    out_dir = Path(__file__).resolve().parent.parent / "output"
    out_dir.mkdir(parents=True, exist_ok=True)
    riser = build_base_electronics_riser()

    stl_path = out_dir / "Base_Electronics_Riser.stl"
    step_path = out_dir / "Base_Electronics_Riser.step"
    bd.export_stl(riser, str(stl_path), tolerance=0.05, angular_tolerance=0.15)
    bd.export_step(riser, str(step_path))

    bb = riser.bounding_box()
    vol_cm3 = riser.volume / 1000.0
    print(f"Exported: {stl_path} ({stl_path.stat().st_size:,} bytes)")
    print(f"Exported: {step_path} ({step_path.stat().st_size:,} bytes)")
    print(f"BBox: X=[{bb.min.X:.2f}, {bb.max.X:.2f}], Y=[{bb.min.Y:.2f}, {bb.max.Y:.2f}], Z=[{bb.min.Z:.2f}, {bb.max.Z:.2f}]")
    print(f"Material volume: {vol_cm3:.2f} cm³ (~{vol_cm3 * 1.24:.1f} g PLA solid, ~{vol_cm3 * 0.45:.1f} g @ 15% infill)")


if __name__ == "__main__":
    main()
