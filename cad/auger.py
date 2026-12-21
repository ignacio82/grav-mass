"""Central Archimedes Screw Lift & Direct Hex Coupling (cad/auger.py).

Generates the two-piece 3D-printable Archimedes screw and direct mechanical drive
coupler designed to run inside the Ø 41.0 mm trunk bore:
  1. auger_lower         : Ø 9.0 mm central shaft, 2.4 mm thick spiral blade extending
                           to Ø 38.0 mm (pitch 46.0 mm), base Ø 20.0 mm thrust flange with
                           female 5.0 mm hex drive socket, and top 5.0 mm male hex peg.
  2. auger_upper         : Ø 9.0 mm central shaft, 2.4 mm thick spiral blade extending
                           to Ø 38.0 mm (pitch 46.0 mm), and bottom 5.0 mm female hex
                           coupling socket with self-supporting conical roof.
  3. Motor_Clutch_Driver : Direct mechanical N20 D-shaft to 5.0 mm male hex drive coupler
                           with radial M2.5 × 6 mm D-flat clamping screw.
"""

from __future__ import annotations

import math
import build123d as bd

from common_params import (
    AUGER_FLIGHT_THICKNESS,
    AUGER_HALF_HEIGHT,
    AUGER_HEX_ACROSS_FLATS,
    AUGER_HEX_HEIGHT,
    AUGER_LOWER_EXTRA_BOTTOM,
    AUGER_LOWER_HEIGHT,
    AUGER_OD,
    AUGER_PITCH,
    AUGER_SHAFT_DIA,
    FIT_TOLERANCE,
    HEX_COUPLE_CLEARANCE,
    N20_DSHAFT_DIA,
    N20_DSHAFT_FLAT,
    assign_toolhead,
    make_engraved_label_solid,
)

CLUTCH_FLANGE_OD = 22.0
CLUTCH_AIR_GAP = 1.00


def build_motor_clutch_driver() -> bd.Solid:
    """Build the direct mechanical Motor_Clutch_Driver coupler (Toolhead 1 - Dark Wood Brown PLA #4A2F1D):
      - Lower hub collar: Ø 18.0 mm (Z = 0.00..6.50 mm) enclosing the N20 D-shaft bore
        with a +X Ø 2.20 mm radial M2.5 clamp pilot bore at Z = 3.25 mm (7.925 mm thread wall).
      - 45° transition taper (Z = 6.50..7.50 mm) into Ø 16.0 mm upper coupling flange (Z = 7.50..10.00 mm).
      - Bottom N20 D-shaft bore: Ø 3.15 mm with 2.65 mm D-flat, 8.50 mm deep (Z = 0.00..8.50 mm)
        with a 45° self-supporting conical roof to Z = 9.90 mm (clears 9.0 mm N20 D-shafts).
      - Upper male hex drive peg: 4.85 mm across-flats x 4.50 mm tall (Z = 10.00..14.50 mm)
        that engages the female hex socket in the base of auger_lower without magnets.
    """
    lower_collar = bd.Cylinder(
        radius=9.0,
        height=6.5,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    taper = bd.Pos(0.0, 0.0, 6.5) * bd.Cone(
        bottom_radius=9.0,
        top_radius=8.0,
        height=1.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    collar = bd.Pos(0.0, 0.0, 7.5) * bd.Cylinder(
        radius=8.0,
        height=2.5,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    apothem_peg = (AUGER_HEX_ACROSS_FLATS / 2.0) - (HEX_COUPLE_CLEARANCE / 2.0)  # 2.425 mm
    hex_poly = bd.RegularPolygon(radius=apothem_peg, side_count=6, major_radius=False)
    hex_peg = bd.Pos(0.0, 0.0, 10.0) * bd.extrude(hex_poly, 4.5)

    # Vertical N20 D-shaft bore (Ø 3.15 mm with 2.65 mm D-flat, Z = 0.00..8.50 mm + 45° conical roof to 9.90 mm)
    r_d = 3.15 / 2.0  # 1.575 mm
    d_cyl = bd.Pos(0.0, 0.0, -0.1) * bd.Cylinder(
        radius=r_d,
        height=8.60,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    flat_x = 2.65 - r_d  # 1.075 mm
    keep_box = bd.Pos(flat_x - r_d, 0.0, -0.2) * bd.Box(
        2.0 * r_d,
        4.0 * r_d,
        9.00,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    d_bore = d_cyl & keep_box
    d_roof = bd.Pos(0.0, 0.0, 8.50) * bd.Cone(
        bottom_radius=r_d,
        top_radius=0.2,
        height=1.40,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # Radial +X M2.5 set-screw pilot bore at Z = 3.25 mm perpendicular to the D-flat (x = +1.075 mm)
    m25_clamp_pilot = (
        bd.Plane(origin=(0.5, 0.0, 3.25), z_dir=(1.0, 0.0, 0.0))
        * bd.Cylinder(
            radius=1.10,
            height=9.2,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )

    driver = (lower_collar + taper + collar + hex_peg - d_bore - d_roof - m25_clamp_pilot).solid()
    return assign_toolhead(driver, "Motor_Clutch_Driver", 1)


def _build_auger_core(
    height: float,
    start_angle_deg: float = 0.0,
    is_upper: bool = False,
) -> bd.Solid:
    """Build one half of the Archimedes screw (central Ø 9.0 mm rod + Ø 38.0 mm helical blade
    with 45° self-supporting bottom entry taper on the lower half so it prints upright without
    supports and clears the Trunk_Base bevel-crank collar, while the upper half starts flush at
    z = 0.0 mm so the helical flight is 100% continuous across the Z = 235.2 mm hex joint).
    """
    r_shaft = AUGER_SHAFT_DIA / 2.0   # 4.5 mm
    r_outer = AUGER_OD / 2.0          # 19.0 mm (1.5 mm radial clearance inside Ø 41.0 mm bore)

    shaft = bd.Cylinder(
        radius=r_shaft,
        height=height,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # Embed inner edge of blade 0.8 mm inside the central shaft for a manifold boolean union.
    # For auger_lower, extend profile smoothly out to r_outer + 1.0 mm with ZERO vertex at r = r_outer
    # (prevents OpenCascade tangent-seam boolean degeneracy on >4.3-turn helical sweeps!).
    r_inner_embed = r_shaft - 0.8  # 3.7 mm
    if is_upper:
        r_outer_margin = r_outer + 0.6  # 19.6 mm (trimmed cleanly to r_outer = 19.0 mm below)
        blade_radial_w = r_outer_margin - r_inner_embed
        r_mid = r_inner_embed + blade_radial_w / 2.0
        z_margin = 0.0
        z_top_margin = 3.0
        helix_h = height - z_margin - z_top_margin

        z_top = z_margin + AUGER_FLIGHT_THICKNESS / 2.0
        z_under_outer = z_top - AUGER_FLIGHT_THICKNESS
        z_under_inner = z_under_outer - (r_outer - r_inner_embed)
        trap_pts = [
            (r_inner_embed, z_top),
            (r_outer_margin, z_top),
            (r_outer_margin, z_under_outer),
            (r_outer, z_under_outer),
            (r_inner_embed, z_under_inner),
            (r_inner_embed, z_top),
        ]
        trap_wire = bd.Wire([bd.Edge.make_line(trap_pts[i], trap_pts[i + 1]) for i in range(len(trap_pts) - 1)])
        blade_profile = bd.Plane.XZ * bd.Face(trap_wire)

        helix_path = bd.Wire(
            [
                bd.Helix(
                    pitch=AUGER_PITCH,
                    height=helix_h,
                    radius=r_mid,
                    center=(0.0, 0.0, z_margin),
                )
            ]
        )
        blade = bd.sweep(
            blade_profile,
            path=helix_path,
            is_frenet=True,
        )
        if abs(start_angle_deg) > 1e-6:
            blade = bd.Rot(0.0, 0.0, start_angle_deg) * blade

        bound_cyl = bd.Cylinder(
            radius=r_outer,
            height=height,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        blade_trimmed = blade & bound_cyl
    else:
        # Lower half (AUGER_LOWER_HEIGHT = 208.0 mm, seated 10.0 mm lower at Z_rel = 27.22 mm):
        #   - 4-vertex blade profile continuing 45° underside cleanly past r_outer = 19.0 mm (no tangent seam!)
        #   - Sweep extends from z0 = -1.0 mm to height + 8.0 mm so top/bottom caps are never coplanar
        #   - Trimmed to Ø 38.0 mm cylinder + 45° self-supporting bottom entry cone at Z_local = 3.0..11.0 mm
        #     (full-OD R = 19.0 mm blade already begins at Z_rel = 38.22 mm, 3.78 mm BELOW the ball bottom!)
        #   - Phase-matched via start_angle_deg so top seam matches unchanged auger_upper to 0.00°!
        r_outer_margin = r_outer + 1.0  # 20.0 mm
        r_mid = 0.5 * (r_inner_embed + r_outer_margin)
        z_sweep_start = -1.0
        helix_h = height + 9.0
        z_top = z_sweep_start + AUGER_FLIGHT_THICKNESS / 2.0
        z_under_19 = z_top - AUGER_FLIGHT_THICKNESS
        z_under_inner = z_under_19 - (r_outer - r_inner_embed)
        z_under_margin = z_under_19 + (r_outer_margin - r_outer)
        trap_pts = [
            (r_inner_embed, z_top),
            (r_outer_margin, z_top),
            (r_outer_margin, z_under_margin),
            (r_inner_embed, z_under_inner),
            (r_inner_embed, z_top),
        ]
        trap_wire = bd.Wire([bd.Edge.make_line(trap_pts[i], trap_pts[i + 1]) for i in range(len(trap_pts) - 1)])
        blade_profile = bd.Plane.XZ * bd.Face(trap_wire)

        helix_path = bd.Wire(
            [
                bd.Helix(
                    pitch=AUGER_PITCH,
                    height=helix_h,
                    radius=r_mid,
                    center=(0.0, 0.0, z_sweep_start),
                )
            ]
        )
        blade = bd.sweep(
            blade_profile,
            path=helix_path,
            is_frenet=True,
        )
        bound_cyl = bd.Cylinder(
            radius=r_outer,
            height=height,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        blade_cyl = blade & bound_cyl
        r_flange = CLUTCH_FLANGE_OD / 2.0  # 11.0 mm
        taper_h = r_outer - r_flange       # 8.0 mm (45° support-free from Z_local = 3.0..11.0 mm)
        chamfer_ring = (
            bd.Pos(0.0, 0.0, -25.0)
            * bd.Cylinder(
                radius=r_outer + 5.0,
                height=36.0,  # Z = -25..11.0 mm
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
            - bd.Pos(0.0, 0.0, 3.0)
            * bd.Cone(
                bottom_radius=r_flange,
                top_radius=r_outer,
                height=taper_h,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        blade_trimmed = blade_cyl - chamfer_ring
        if abs(start_angle_deg) > 1e-6:
            blade_trimmed = bd.Rot(0.0, 0.0, start_angle_deg) * blade_trimmed

    core = (shaft + blade_trimmed).solid()
    return core


def build_auger_lower() -> bd.Solid:
    """Build lower half of the Archimedes screw (auger_lower, H = 208.0 mm):
      - Seated 10.0 mm lower (`Z_rel = 27.22 mm`, `Z_world = 63.22 mm`) inside the integrated
        root-vault motor shroud so its full-OD (`R = 19.0 mm`) helical flight begins at `Z_rel = 38.22 mm`
        (`3.78 mm` strictly BELOW the bottom of resting marbles at `Z_rel = 42.0 mm`)!
      - Phase-matched to `auger_upper` at the `Z_rel = 235.22 mm` hex coupling so already-printed
        `auger_upper` halves drop straight on with 0.00° flight step.
      - Compact Ø 22.0 mm x 3.0 mm base thrust flange + 45° transition cone + bottom 5.0 mm female hex socket.
    """
    # Old helix started at Z_rel = 37.22 + 5.5 = 42.72 mm at theta=0°;
    # New sweep starts at Z_rel = (37.22 - AUGER_LOWER_EXTRA_BOTTOM) + (-1.0) = 26.22 mm -> phase shift!
    z_rel_sweep_start = (37.22 - AUGER_LOWER_EXTRA_BOTTOM) - 1.0
    phase_match_deg = (((z_rel_sweep_start - 42.72) / AUGER_PITCH) * 360.0) % 360.0
    part = _build_auger_core(AUGER_LOWER_HEIGHT, start_angle_deg=phase_match_deg, is_upper=False)

    # 1. Top 5.0 mm male hex peg with 0.15 mm radial clearance
    apothem_peg = (AUGER_HEX_ACROSS_FLATS / 2.0) - (HEX_COUPLE_CLEARANCE / 2.0)
    hex_poly = bd.RegularPolygon(radius=apothem_peg, side_count=6, major_radius=False)
    hex_peg = bd.Pos(0.0, 0.0, AUGER_LOWER_HEIGHT) * bd.extrude(hex_poly, AUGER_HEX_HEIGHT)
    part = part + hex_peg

    # 2. Compact base Ø 22.0 mm x 3.0 mm thrust flange + 45° transition cone to shaft (Z_local = 0..9.5 mm)
    r_flange = CLUTCH_FLANGE_OD / 2.0  # 11.0 mm
    r_shaft = AUGER_SHAFT_DIA / 2.0    # 4.5 mm
    flange = bd.Cylinder(
        radius=r_flange,
        height=3.00,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    flange_taper = bd.Pos(0.0, 0.0, 3.00) * bd.Cone(
        bottom_radius=r_flange,
        top_radius=r_shaft,
        height=r_flange - r_shaft,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    part = part + flange + flange_taper

    # 3. Bottom 5.0 mm female hex socket (5.15 mm across-flats, 4.50 mm deep + 45° conical roof)
    apothem_sock = (AUGER_HEX_ACROSS_FLATS / 2.0) + (HEX_COUPLE_CLEARANCE / 2.0)
    sock_depth = 4.50
    hex_sock_poly = bd.RegularPolygon(radius=apothem_sock, side_count=6, major_radius=False)
    hex_sock_prism = bd.Pos(0.0, 0.0, -0.1) * bd.extrude(hex_sock_poly, sock_depth + 0.1)
    circum_r = apothem_sock / math.cos(math.radians(30.0))
    roof_cone = bd.Pos(0.0, 0.0, sock_depth) * bd.Cone(
        bottom_radius=circum_r,
        top_radius=0.2,
        height=circum_r,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    part = part - (hex_sock_prism + roof_cone)

    # 4. Engrave hidden assembly number "1" on the flat top of the male hex peg
    #    (Z_local = 218.0 mm — 100% hidden inside auger_upper's bottom socket once coupled!)
    num_1 = bd.Pos(0.0, 0.0, AUGER_LOWER_HEIGHT + AUGER_HEX_HEIGHT) * make_engraved_label_solid(
        "1", char_h=3.2, depth=0.80
    )
    part = part - num_1

    return part.solid()


def build_auger_upper() -> bd.Solid:
    """Build upper half of the Archimedes screw with bottom 5.0 mm female hex socket,
    phase-matched to auger_lower so the helical flight is continuous across the joint.
    """
    phase_deg = (((AUGER_HALF_HEIGHT + 0.1 - 5.5) / AUGER_PITCH) * 360.0) % 360.0
    part = _build_auger_core(AUGER_HALF_HEIGHT, start_angle_deg=phase_deg, is_upper=True)

    # Bottom 5.0 mm female hex socket with 0.15 mm radial clearance vs male hex peg
    apothem_sock = (AUGER_HEX_ACROSS_FLATS / 2.0) + (HEX_COUPLE_CLEARANCE / 2.0)
    sock_depth = AUGER_HEX_HEIGHT + 0.5
    hex_poly = bd.RegularPolygon(radius=apothem_sock, side_count=6, major_radius=False)
    hex_prism = bd.Pos(0.0, 0.0, -0.1) * bd.extrude(hex_poly, sock_depth + 0.1)

    # Self-supporting 45-degree conical roof above hex socket
    circum_r = apothem_sock / math.cos(math.radians(30.0))
    roof_cone = bd.Pos(0.0, 0.0, sock_depth) * bd.Cone(
        bottom_radius=circum_r,
        top_radius=0.2,
        height=circum_r,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    part = part - (hex_prism + roof_cone)

    # Engrave hidden assembly number "2" on the flat top of the central shaft
    # (Z = 198.0 mm — 100% hidden inside the top of trunk_top below the Apple Topper!)
    num_2 = bd.Pos(0.0, 0.0, AUGER_HALF_HEIGHT) * make_engraved_label_solid(
        "2", char_h=4.6, depth=0.80
    )
    part = part - num_2

    return part.solid()


def build_all_auger_parts() -> dict[str, bd.Solid]:
    """Return dictionary of both printable Archimedes screw halves and the direct mechanical
    Motor_Clutch_Driver coupler.
    """
    return {
        "auger_lower": assign_toolhead(build_auger_lower(), "auger_lower", 3),
        "auger_upper": assign_toolhead(build_auger_upper(), "auger_upper", 3),
        "Motor_Clutch_Driver": build_motor_clutch_driver(),
    }


if __name__ == "__main__":
    for name, part in build_all_auger_parts().items():
        bb = part.bounding_box()
        print(f"{name}: valid={part.is_valid}, vol={part.volume:.1f}, bbox={bb.size}")
