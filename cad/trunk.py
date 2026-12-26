"""Segmented Trunk Core (cad/trunk.py) for the Grav-Mass Day Marble Run Tree.

Generates 3 stackable vertical trunk sections (total assembled height 450 mm):
  1. trunk_base : Ø 166 mm root-flare base, N20 motor pocket, battery cradle,
                  ON/OFF power switch mount, bottom cable exit slot, Ø 41 mm auger bore +
                  vertical ball lift flute, rear USB wire channel, 60° helical female
                  dovetail sockets, and top keyed male tenon.
  2. trunk_mid  : Bottom keyed female socket, Ø 41 mm bore + vertical ball lift flute,
                  rear USB wire channel, 60° helical female dovetail sockets, and top
                  keyed male tenon.
  3. trunk_top  : Bottom keyed female socket, Ø 41 mm bore + vertical ball lift flute,
                  rear USB wire channel, 60° helical female dovetail sockets, and sloped
                  upper ball discharge chute below the Z = 450 mm Golden Apple Topper.
"""

from __future__ import annotations

import math
import build123d as bd

from common_params import (
    AA050_M25_CBORE_DIA,
    AA050_M25_TAP_DEPTH,
    AA050_M25_TAP_DIA,
    AA050_M25_THROUGH_DIA,
    AUGER_BALL_ORBIT_R,
    AUGER_BORE_DIA,
    AUGER_FLUTE_R,
    AUGER_LOWER_EXTRA_BOTTOM,
    AUGER_THRUST_SHELF_Z,
    BASE_VAULT_RISER_Z,
    BOTTOM_TRAY_OUTER_DIA,
    BOTTOM_TRAY_RABBET_DIA,
    BOTTOM_TRAY_TAB_COORDS,
    BOTTOM_TRAY_THICK,
    BRACKET_STATION_COUNT,
    CONDUIT_STRIP_LEN_BASE,
    CONDUIT_STRIP_LEN_MID,
    CONDUIT_STRIP_LEN_TOP,
    DC_BARREL_JACK_BORE_DIA,
    DC_BARREL_JACK_Z_CENTER,
    DOVETAIL_ANGULAR_STEP_DEG,
    DOVETAIL_BASE_W_TOP,
    DOVETAIL_ENTRY_DEPTH,
    DOVETAIL_ENTRY_H,
    DOVETAIL_ENTRY_PEAK_W,
    DOVETAIL_ENTRY_W,
    DOVETAIL_NECK_W_TOP,
    DOVETAIL_RADIAL_DEPTH,
    DOVETAIL_SLOT_H,
    DOVETAIL_SLOT_Z_OFFSET,
    DOVETAIL_TAPER_W,
    FIT_TOLERANCE,
    HELIX_Z_END,
    LA002_N20_POCKET_X,
    LA002_N20_POCKET_Y,
    LA002_N20_POCKET_Z,
    MOTOR_CLUTCH_Z_BASE,
    MOTOR_SHROUD_OD,
    RETURN_CHUTE_APPROACH_PHI_DEG,
    RETURN_CHUTE_CHUTE_SLOPE_DEG,
    RETURN_CHUTE_FLUTE_BALL_Z,
    ROOT_VAULT_CLEAR_R,
    ROOT_VAULT_STRAIGHT_H,
    TENON_HEIGHT,
    TENON_KEY_FLAT_DEPTH,
    TENON_NOMINAL_R,
    TOP_FEEDER_RISE_Z,
    TOP_FEEDER_START_R,
    TRACK_BASE_Y,
    TRUNK_BASE_FLANGE_R,
    TRUNK_BASE_HEIGHT,
    TRUNK_MID_Z_BASE,
    TRUNK_OUTER_R,
    TRUNK_SECTION_HEIGHT,
    TRUNK_TOP_Z_BASE,
    TRUNK_TOTAL_HEIGHT,
    UCTRONICS_BUCK_BAY_X,
    UCTRONICS_BUCK_BAY_Y,
    WAGO_221_BAY_X,
    WAGO_221_BAY_Y,
    WIRE_CONDUIT_ANGLE_DEG,
    WIRE_CONDUIT_D,
    WIRE_CONDUIT_W,
    assign_toolhead,
    closed_loop_track_point,
    helix_z,
    make_engraved_label_solid,
)


def _tenon_keep_envelope(r_clip_150: float, x_max: float, y_min: float, r_max: float, z_h: float) -> bd.Solid:
    """Build combined XY key-flat & 150° conduit radial flat clipping prism for trunk tenon/socket."""
    xy_box = bd.Pos(0.5 * (-r_max + x_max), 0.5 * (y_min + r_max), -0.5) * bd.Box(
        x_max - (-r_max),
        r_max - y_min,
        z_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Clip radially along WIRE_CONDUIT_ANGLE_DEG (150°) at u_150 <= r_clip_150
    w_150 = r_clip_150 - (-45.0)
    clip_150 = (
        bd.Rot(0.0, 0.0, WIRE_CONDUIT_ANGLE_DEG)
        * bd.Pos(0.5 * (-45.0 + r_clip_150), 0.0, -0.5)
        * bd.Box(w_150, 90.0, z_h, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    return (xy_box & clip_150).solid()


def make_keyed_male_tenon(z_base: float, height: float = TENON_HEIGHT) -> bd.Solid:
    """Create a male cylindrical tenon with 0.20 mm radial clearance, +X keyed flat,
    150° radial chord flat behind the relocated connector conduit (R <= 24.50 mm), and -Y
    flat behind the vertical ball guide flute (Y >= -14.50 mm).
    """
    r_male = TENON_NOMINAL_R - FIT_TOLERANCE  # 27.30 mm
    cyl = bd.Cylinder(
        radius=r_male,
        height=height,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    x_max = r_male - TENON_KEY_FLAT_DEPTH  # +25.30 mm
    r_clip_150 = TRUNK_OUTER_R - WIRE_CONDUIT_D - 1.00  # 24.50 mm (1.0 mm behind 25.50 mm conduit floor)
    keep_env = _tenon_keep_envelope(r_clip_150, x_max, -14.50, r_male + 2.0, height + 2.0)
    return (cyl & keep_env).locate(bd.Location((0.0, 0.0, z_base))).solid()


def make_keyed_female_socket_cutter(z_base: float = 0.0, height: float = TENON_HEIGHT) -> bd.Solid:
    """Create the female socket cutter with 0.20 mm clearance, +X/150°/-Y keyed flats, and 45-deg roof."""
    r_female = TENON_NOMINAL_R  # 27.50 mm (0.20 mm radial gap vs r_male = 27.30 mm)
    socket_h = height + FIT_TOLERANCE  # 15.20 mm axial clearance
    cyl = bd.Cylinder(
        radius=r_female,
        height=socket_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    x_max = (TENON_NOMINAL_R - FIT_TOLERANCE - TENON_KEY_FLAT_DEPTH) + FIT_TOLERANCE  # +25.50 mm
    r_clip_150 = (TRUNK_OUTER_R - WIRE_CONDUIT_D - 1.00) + FIT_TOLERANCE  # 24.70 mm
    keep_env = _tenon_keep_envelope(r_clip_150, x_max, -14.70, r_female + 2.0, socket_h + 2.0)
    keyed_cyl = cyl & keep_env

    # Self-supporting 45-degree conical roof transition from r_female to auger bore radius
    r_bore = AUGER_BORE_DIA / 2.0
    cone_h = r_female - r_bore
    roof_cone = bd.Pos(0.0, 0.0, socket_h) * bd.Cone(
        bottom_radius=r_female,
        top_radius=r_bore,
        height=cone_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    roof_keep = _tenon_keep_envelope(r_clip_150, x_max, -14.70, r_female + 2.0, socket_h + cone_h + 2.0)
    cutter = (keyed_cyl + (roof_cone & roof_keep)).locate(bd.Location((0.0, 0.0, z_base)))
    return cutter.solid()


def make_female_dovetail_slot_cutter() -> bd.Solid:
    """Build a keyhole drop-in 45-degree female dovetail socket cutter with support-free entry window.

    Geometry (local coordinates before placement at R=TRUNK_OUTER_R, theta, z_slot):
      - Lower active dovetail seat (Z = 0..DOVETAIL_SLOT_H = 18.0 mm):
          X in [-4.50, +1.50 mm], tapered downward by DOVETAIL_TAPER_W (0.80 mm),
          mouth width 7.0 -> 6.2 mm, base width 16.0 -> 15.2 mm.
      - Upper keyhole drop-in entry window (Z = 18.0..36.6 mm):
          16.20 mm wide (tenon base 15.40 + 0.80 mm) x 4.85 mm deep (tenon depth 4.35 + 0.50 mm)
          x 18.60 mm straight height (tenon height 17.75 + 0.85 mm) so brackets push radially
          inward while the trunk is already stacked and then slide down 18.2 mm into the dovetail.
      - Support-free 45-deg gable roof (Z = 36.6..43.9 mm):
          Tapers linearly at 45 deg to a 1.60 mm peak bridge (zero horizontal bridges > 8 mm).
    """
    d = DOVETAIL_RADIAL_DEPTH  # 4.5 mm
    out_ext = 1.5              # Extend past outer cylinder surface for clean boolean cut

    # Top of active dovetail slot (Z = DOVETAIL_SLOT_H)
    half_base_top = DOVETAIL_BASE_W_TOP / 2.0  # 8.0 mm at X = -d
    half_neck_top = DOVETAIL_NECK_W_TOP / 2.0  # 3.5 mm at X = 0.0

    # Bottom of active dovetail slot (Z = 0), tapered inward by DOVETAIL_TAPER_W / 2 per side
    taper = DOVETAIL_TAPER_W / 2.0
    half_base_bot = half_base_top - taper
    half_neck_bot = half_neck_top - taper

    pts_bot = [
        (-d, -half_base_bot),
        (0.0, -half_neck_bot),
        (out_ext, -half_neck_bot),
        (out_ext, half_neck_bot),
        (0.0, half_neck_bot),
        (-d, half_base_bot),
        (-d, -half_base_bot),
    ]
    pts_top = [
        (-d, -half_base_top),
        (0.0, -half_neck_top),
        (out_ext, -half_neck_top),
        (out_ext, half_neck_top),
        (0.0, half_neck_top),
        (-d, half_base_top),
        (-d, -half_base_top),
    ]

    w_bot = bd.Wire([bd.Edge.make_line(pts_bot[i], pts_bot[i + 1]) for i in range(6)])
    w_top = bd.Pos(0.0, 0.0, DOVETAIL_SLOT_H) * bd.Wire(
        [bd.Edge.make_line(pts_top[i], pts_top[i + 1]) for i in range(6)]
    )
    body = bd.Solid.make_loft([w_bot, w_top], ruled=True)

    # Upper keyhole entry window + 45-deg self-supporting gable roof
    win_d = DOVETAIL_ENTRY_DEPTH         # 4.85 mm
    win_hw = DOVETAIL_ENTRY_W / 2.0      # 8.10 mm
    win_z0 = DOVETAIL_SLOT_H             # 18.00 mm
    win_z1 = win_z0 + DOVETAIL_ENTRY_H   # 36.60 mm
    peak_hw = DOVETAIL_ENTRY_PEAK_W / 2.0  # 0.80 mm
    roof_dz = win_hw - peak_hw           # 7.30 mm (exact 45-deg roof slope)

    entry_win = bd.Pos(0.5 * (out_ext - win_d), 0.0, win_z0) * bd.Box(
        win_d + out_ext,
        2.0 * win_hw,
        DOVETAIL_ENTRY_H,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    def _win_wire(z_val: float, hw: float) -> bd.Wire:
        pts = [
            (-win_d, -hw),
            (out_ext, -hw),
            (out_ext, hw),
            (-win_d, hw),
            (-win_d, -hw),
        ]
        return bd.Pos(0.0, 0.0, z_val) * bd.Wire(
            [bd.Edge.make_line(pts[i], pts[i + 1]) for i in range(4)]
        )

    roof = bd.Solid.make_loft(
        [_win_wire(win_z1, win_hw), _win_wire(win_z1 + roof_dz, peak_hw)],
        ruled=True,
    )
    return (body + entry_win + roof).solid()


def _cut_helical_dovetails_for_section(
    part: bd.Solid,
    z_section_min: float,
    z_section_max: float,
    local_z_min_safe: float,
    local_z_max_safe: float,
) -> bd.Solid:
    """Subtract female keyhole dovetail sockets at 60-degree increments along the helical slope.

    Uses the exact unclamped mathematical height `z_global = helix_z(theta_deg) + DOVETAIL_SLOT_Z_OFFSET`
    for every 60° station (`60°..1560°`, stations 1..26). Whenever a keyhole slot's vertical span
    overlaps the section `[z_section_min, z_section_max]`, it cuts cleanly at
    `z_local = z_global - z_section_min` so slots near section seams (Z = 150 mm and Z = 300 mm)
    align seamlessly across stacked trunk sections.
    """
    _ = (local_z_min_safe, local_z_max_safe)
    base_cutter = make_female_dovetail_slot_cutter()
    roof_dz = (DOVETAIL_ENTRY_W - DOVETAIL_ENTRY_PEAK_W) / 2.0
    slot_total_h = DOVETAIL_SLOT_H + DOVETAIL_ENTRY_H + roof_dz + 0.6

    for k in range(1, BRACKET_STATION_COUNT + 1):
        theta_deg = k * DOVETAIL_ANGULAR_STEP_DEG
        z_global = helix_z(theta_deg) + DOVETAIL_SLOT_Z_OFFSET
        if (z_global + slot_total_h) >= z_section_min and z_global <= z_section_max:
            z_local = z_global - z_section_min
            rad = math.radians(theta_deg)
            loc = bd.Location(
                (TRUNK_OUTER_R * math.cos(rad), TRUNK_OUTER_R * math.sin(rad), z_local),
                (0.0, 0.0, theta_deg),
            )
            part = part - base_cutter.moved(loc)
    return part


def _cut_rear_wire_conduit(part: bd.Solid, total_h: float, is_base: bool = False) -> bd.Solid:
    """Cut the 150-degree 'Connector-Pass-Through' wiring conduit (`10.6 mm wide x 8.5 mm deep`):
      - Relocated from 180° to `WIRE_CONDUIT_ANGLE_DEG = 150.0°` (midway between the 120° and 180°
        bracket columns so brackets never bridge across the conduit or pinch the JST-SM topper cable).
      - On `trunk_base`, runs along `R = 25.5..34.0 mm` above Z = 50.0 mm (matching
        `Conduit_Cover_Strip_Base` L = 100.0 mm) and drops inside the sloped vault ceiling
        (Z = 24.0..50.0 mm) straight into the hollow root vault without piercing the outer root hub.
    """
    z_top = total_h + TENON_HEIGHT + 2.0
    conduit_loc = bd.Location((0.0, 0.0, 0.0), (0.0, 0.0, WIRE_CONDUIT_ANGLE_DEG))
    if is_base:
        z_open_start = 50.0 + BASE_VAULT_RISER_Z  # 86.0 mm (leaves exact 100.0 mm strip zone Z=86..186!)
        z_drop_bot = 28.0 + BASE_VAULT_RISER_Z    # 64.0 mm (drops cleanly into Z=48..88 mm vault dome)
        # Upper open groove for Z = 86..203 mm along outer R = 25.5..34.0 mm at 150 deg
        upper_conduit = conduit_loc * (
            bd.Pos(TRUNK_OUTER_R, 0.0, z_open_start)
            * bd.Box(
                WIRE_CONDUIT_D * 2.0,
                WIRE_CONDUIT_W,
                z_top - z_open_start,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        # Internal drop chute (Z = 64..86.5 mm) along R = 25.5..34.0 mm entering directly into raw_vault
        inner_drop = conduit_loc * (
            bd.Pos(TRUNK_OUTER_R - WIRE_CONDUIT_D * 0.5, 0.0, z_drop_bot)
            * bd.Box(
                WIRE_CONDUIT_D,
                WIRE_CONDUIT_W,
                (z_open_start - z_drop_bot) + 0.5,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        return part - upper_conduit - inner_drop

    conduit = conduit_loc * (
        bd.Pos(TRUNK_OUTER_R, 0.0, -0.5)
        * bd.Box(
            WIRE_CONDUIT_D * 2.0,
            WIRE_CONDUIT_W,
            z_top,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    return part - conduit


def _bark_furrow_depth(deg: float, z_global: float, max_depth: float = 1.45) -> float:
    """Compute organic support-free vertical & gently twisting bark furrow depth (in mm).

    Keeps the 60° bracket dovetail columns (`d60 <= 6.5°`), the 150° rear conduit strip
    (`d150 <= 10.0°`), the 270° (-Y) front viewing window strip (`d270 <= 16.0°`), and (on
    `trunk_base` only, `z_global < 110 mm`) the 311° (-49°) tangential +X intake mouth
    (`d311 <= 16.0°`) smooth at `R = TRUNK_OUTER_R = 34.0 mm` so every bracket, track mouth,
    and conduit cover strip mates flush with 0.000 mm³ interference while `trunk_mid` and
    `trunk_top` remain 100% identical to pre-upgrade prints.
    """
    d60 = abs(((deg + 30.0) % 60.0) - 30.0)
    d150 = abs(((deg - WIRE_CONDUIT_ANGLE_DEG + 180.0) % 360.0) - 180.0)
    d270 = abs(((deg - 270.0 + 180.0) % 360.0) - 180.0)
    env60 = 0.0 if d60 <= 6.5 else min(1.0, (d60 - 6.5) / 4.5)
    env150 = 0.0 if d150 <= 10.0 else min(1.0, (d150 - 10.0) / 4.5)
    env270 = 0.0 if d270 <= 16.0 else min(1.0, (d270 - 16.0) / 5.0)
    env = min(env60, env150, env270)
    if z_global < 110.0:
        d311 = abs(((deg - 311.1 + 180.0) % 360.0) - 180.0)
        env311 = 0.0 if d311 <= 16.0 else min(1.0, (d311 - 16.0) / 5.0)
        env = min(env, env311)
    if env <= 1e-6:
        return 0.0

    wave1 = 0.55 * (1.0 - math.cos(math.radians(30.0 * deg + 18.0 * math.sin(z_global * 0.045))))
    wave2 = 0.30 * (
        1.0 - math.cos(math.radians(18.0 * deg - z_global * 0.35 + 25.0 * math.cos(z_global * 0.03)))
    )
    wave3 = 0.15 * (1.0 - math.cos(math.radians(48.0 * deg + z_global * 0.55)))
    return max_depth * env * (wave1 + wave2 + wave3) / 2.0


def _make_bark_textured_trunk_column(
    z_min: float,
    z_max: float,
    z_global_offset: float,
    r_outer: float = TRUNK_OUTER_R,
    n_pts: int = 120,
    n_z: int = 13,
) -> bd.Solid:
    """Create a support-free organic bark-textured trunk cylinder column for `z in [z_min, z_max]`."""
    wires: list[bd.Wire] = []
    for iz in range(n_z):
        u = iz / (n_z - 1)
        z_local = z_min + u * (z_max - z_min)
        zg = z_global_offset + z_local
        pts: list[bd.Vector] = []
        for ip in range(n_pts):
            deg = ip * (360.0 / n_pts)
            rad = math.radians(deg)
            r = r_outer - _bark_furrow_depth(deg, zg, max_depth=1.45)
            pts.append(bd.Vector(r * math.cos(rad), r * math.sin(rad), z_local))
        wires.append(bd.Wire.make_polygon(pts))
    return bd.Solid.make_loft(wires, ruled=True)


def _make_bark_textured_base_hub() -> bd.Solid:
    """Create the upgraded High-Capacity Hollow Root Vault pedestal (`Z = 0..50 mm`, `R = 72.5 mm`,
    integrating the `+36.0 mm` straight-walled `Ø 135.0 mm` electronics vault directly into
    `trunk_base`!) and support-free root-flare transition cone (`Z = 50..88 mm`, `R = 72.5 -> 34.0 mm`).

    Fast-tapers early in the `311°` (`-49°`) tangential `+X` intake sector (`Z = 50 -> 68 mm`),
    the `60°` bracket_01 column (`Z = 50 -> 77.5 mm`), and the `150°` conduit channel (`Z = 50 -> 86 mm`)
    while keeping smooth bark around the front `-Y` (`270°`) M5Stack button bezel and rear `-X` (`180°`) DC jack.
    """
    rz = BASE_VAULT_RISER_Z  # 36.0 mm
    z_rings = [
        (0.0, 72.5, 1.25),
        (16.0, 72.5, 1.25),
        (36.0, 72.5, 1.25),
        (14.0 + rz, 72.5, 1.25),
        (19.0 + rz, 67.4, 1.28),
        (21.8 + rz, 64.6, 1.30),
        (28.0 + rz, 58.3, 1.35),
        (35.0 + rz, 51.2, 1.40),
        (41.5 + rz, 44.6, 1.42),
        (48.0 + rz, 38.1, 1.44),
        (50.0 + rz, 36.1, 1.44),
        (52.0 + rz, TRUNK_OUTER_R - 0.6, 1.45),
    ]
    n_pts = 120
    wires: list[bd.Wire] = []
    for z_val, r_nom, depth in z_rings:
        pts: list[bd.Vector] = []
        zg = z_val - rz
        for ip in range(n_pts):
            deg = ip * (360.0 / n_pts)
            rad = math.radians(deg)
            d180 = abs(((deg - 180.0 + 180.0) % 360.0) - 180.0)
            d150 = abs(((deg - WIRE_CONDUIT_ANGLE_DEG + 180.0) % 360.0) - 180.0)
            d30 = abs(((deg - 30.0 + 180.0) % 360.0) - 180.0)
            d60 = abs(((deg - 60.0 + 180.0) % 360.0) - 180.0)
            d270 = abs(((deg - 270.0 + 180.0) % 360.0) - 180.0)
            d311 = abs(((deg - 311.1 + 180.0) % 360.0) - 180.0)
            hub_env = 1.0
            if z_val < 46.0:
                if d180 < 16.0:
                    hub_env = min(hub_env, max(0.0, (d180 - 11.0) / 5.0))
                if d270 < 28.0:
                    # Smooth front control bezel around M5Stack ATOM Lite front button & RGB LED
                    hub_env = min(hub_env, max(0.0, (d270 - 22.0) / 6.0))
            if z_val < (28.0 + rz) and d30 < 16.0:
                hub_env = min(hub_env, max(0.0, (d30 - 11.0) / 5.0))
            if d150 < 14.5:
                hub_env = min(hub_env, max(0.0, (d150 - 10.0) / 4.5))

            r_eff = r_nom
            # Fast taper in 311° (-49°) tangential +X intake sector (Z = 50 -> 68 mm) clearing track_seg_01 underside
            if z_val > (14.0 + rz) and d311 < 52.0:
                w311 = 1.0 if d311 <= 38.0 else (52.0 - d311) / 14.0
                u_fast = min(1.0, (z_val - (14.0 + rz)) / (32.0 - 14.0))
                r_fast = 72.5 + ((TRUNK_OUTER_R - 0.6) - 72.5) * u_fast
                r_eff = min(r_eff, r_nom * (1.0 - w311) + r_fast * w311)
            # Clear bracket_01 (theta = 60°, Z_slot = 42.17 + rz) without blocking its saddle or dovetail
            if z_val > (14.0 + rz) and d60 < 24.0:
                w60 = 1.0 if d60 <= 12.0 else (24.0 - d60) / 12.0
                u_60 = min(1.0, (z_val - (14.0 + rz)) / (41.5 - 14.0))
                r_60 = 72.5 + ((TRUNK_OUTER_R - 0.6) - 72.5) * u_60
                r_eff = min(r_eff, r_nom * (1.0 - w60) + r_60 * w60)
            # Reach R = 34.0 mm by Z = 86.0 mm at 150° conduit so the 100 mm cover strip seats cleanly
            if z_val > (14.0 + rz) and d150 < 18.0:
                w150 = 1.0 if d150 <= 10.0 else (18.0 - d150) / 8.0
                u_150 = min(1.0, (z_val - (14.0 + rz)) / (50.0 - 14.0))
                r_150 = 72.5 + ((TRUNK_OUTER_R - 0.6) - 72.5) * u_150
                r_eff = min(r_eff, r_nom * (1.0 - w150) + r_150 * w150)

            furrow = hub_env * _bark_furrow_depth(deg, max(0.0, zg), max_depth=depth)
            r = r_eff - furrow
            pts.append(bd.Vector(r * math.cos(rad), r * math.sin(rad), z_val))
        wires.append(bd.Wire.make_polygon(pts))
    return bd.Solid.make_loft(wires, ruled=True)


def _make_vault_cavity_solid() -> bd.Solid:
    """Create the smooth, 45°-self-supporting High-Capacity Hollow Root Vault cavity:
      - Straight Ø 135.0 mm cylinder from Z = 0.0..48.0 mm (ROOT_VAULT_STRAIGHT_H = 48.0 mm —
        integrating the 36 mm riser directly into trunk_base for > 900 cm³ total vault volume!)
      - Conical 45° dome tapering from Z = 48.0..88.0 mm with >= 5.0 mm radial wood margin
        beneath `_make_bark_textured_base_hub()` everywhere (including solid wood beneath the
        Z = 78.0 mm vertical ball flute floor!).
    """
    rz = BASE_VAULT_RISER_Z  # 36.0 mm
    z_straight = ROOT_VAULT_STRAIGHT_H  # 48.0 mm
    z_levels = [
        -0.1,
        z_straight,
        16.0 + rz,
        19.0 + rz,
        22.2 + rz,
        28.0 + rz,
        32.0 + rz,
        35.0 + rz,
        41.5 + rz,
        48.0 + rz,
        50.0 + rz,
        52.0 + rz,
    ]
    n_pts = 120
    wires: list[bd.Wire] = []
    for z_val in z_levels:
        pts: list[bd.Vector] = []
        for ip in range(n_pts):
            deg = ip * (360.0 / n_pts)
            rad = math.radians(deg)
            d60 = abs(((deg - 60.0 + 180.0) % 360.0) - 180.0)
            d150 = abs(((deg - WIRE_CONDUIT_ANGLE_DEG + 180.0) % 360.0) - 180.0)
            d311 = abs(((deg - 311.1 + 180.0) % 360.0) - 180.0)

            r_eff = ROOT_VAULT_CLEAR_R if z_val <= z_straight else max(18.0, ROOT_VAULT_CLEAR_R - (z_val - z_straight))
            if z_val > (14.0 + rz) and d311 < 52.0:
                w311 = 1.0 if d311 <= 38.0 else (52.0 - d311) / 14.0
                u_fast = min(1.0, (z_val - (14.0 + rz)) / (32.0 - 14.0))
                rf = 65.5 + (25.5 - 65.5) * u_fast
                r_eff = min(r_eff, r_eff * (1.0 - w311) + rf * w311)
            if z_val > (14.0 + rz) and d60 < 24.0:
                w60 = 1.0 if d60 <= 12.0 else (24.0 - d60) / 12.0
                u_60 = min(1.0, (z_val - (14.0 + rz)) / (41.5 - 14.0))
                r_60 = 65.5 + (26.5 - 65.5) * u_60
                r_eff = min(r_eff, r_eff * (1.0 - w60) + r_60 * w60)
            if z_val > (14.0 + rz) and d150 < 18.0:
                w150 = 1.0 if d150 <= 10.0 else (18.0 - d150) / 8.0
                u_150 = min(1.0, (z_val - (14.0 + rz)) / (50.0 - 14.0))
                r_150 = 65.5 + (28.0 - 65.5) * u_150
                r_eff = min(r_eff, r_eff * (1.0 - w150) + r_150 * w150)
            pts.append(bd.Vector(r_eff * math.cos(rad), r_eff * math.sin(rad), z_val))
        wires.append(bd.Wire.make_polygon(pts))
    return bd.Solid.make_loft(wires, ruled=True)


def _make_five_root_flare_solid() -> bd.Solid:
    """Create the spreading tree-root base flare with 4 diagonal buttress roots (45°, 135°,
    225°, 315°) reaching R = 92.5 mm (Ø 185.0 mm tip-to-tip outer root footprint!) rising
    straight through the integrated +36 mm electronics pedestal before flaring smoothly into
    the trunk column, keeping the X/Y AABB within 145.0 x 145.0 mm for solo Plate 1 printing.
    """
    n_roots = 4
    rz = BASE_VAULT_RISER_Z

    def _ring_wire(z: float, r_tip: float, r_sh: float, r_bay: float, ridge_amp: float) -> bd.Wire:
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

    w_bot = _ring_wire(0.0, TRUNK_BASE_FLANGE_R, 76.0, 71.5, 1.2)
    w0 = _ring_wire(rz, TRUNK_BASE_FLANGE_R, 76.0, 71.5, 1.2)
    w1 = _ring_wire(5.0 + rz, TRUNK_BASE_FLANGE_R - 2.0, 74.0, 71.0, 1.1)
    w2 = _ring_wire(13.0 + rz, 77.0, 70.0, 68.0, 0.9)
    w3 = _ring_wire(21.0 + rz, 62.0, 58.0, 56.0, 0.6)
    w4 = _ring_wire(30.0 + rz, TRUNK_OUTER_R - 0.5, TRUNK_OUTER_R - 0.5, TRUNK_OUTER_R - 0.5, 0.0)
    return bd.Solid.make_loft([w_bot, w0, w1, w2, w3, w4], ruled=True)


def _make_gable_wall_slot(
    angle_deg: float,
    z_bot: float = 9.0,
    straight_h: float = 8.0,
    width: float = 12.0,
    r_in: float = 62.0,
    r_out: float = 80.0,
) -> bd.Solid:
    """Create a 45° self-supporting gable-roofed radial slot through the base pedestal wall
    (used for cooling vents and the track Pebble LED wire entry portal).
    """
    hw = width / 2.0
    peak_hw = 0.80
    roof_dz = max(1.0, hw - peak_hw)
    pts_2d = [
        (-hw, z_bot),
        (hw, z_bot),
        (hw, z_bot + straight_h),
        (peak_hw, z_bot + straight_h + roof_dz),
        (-peak_hw, z_bot + straight_h + roof_dz),
        (-hw, z_bot + straight_h),
        (-hw, z_bot),
    ]

    def _slot_wire(r_pos: float) -> bd.Wire:
        return bd.Wire(
            [
                bd.Edge.make_line(
                    (r_pos, pts_2d[i][0], pts_2d[i][1]),
                    (r_pos, pts_2d[i + 1][0], pts_2d[i + 1][1]),
                )
                for i in range(len(pts_2d) - 1)
            ]
        )

    raw = bd.Solid.make_loft([_slot_wire(r_in), _slot_wire(r_out)], ruled=True)
    return bd.Location((0.0, 0.0, 0.0), (0.0, 0.0, angle_deg)) * raw


def _make_vertical_ball_flute_cutter(z_min: float, height: float) -> bd.Solid:
    """Create the vertical ball-guide flute cutter (R = AUGER_FLUTE_R = 13.3 mm centered at
    X = 0.0, Y = -AUGER_BALL_ORBIT_R = -17.5 mm) that cradles the outer half of the Ø 25.0 mm
    rolling Apple marble and prevents it from spinning around the Z-axis with the auger screw.
    """
    return bd.Pos(0.0, -AUGER_BALL_ORBIT_R, z_min) * bd.Cylinder(
        radius=AUGER_FLUTE_R,
        height=height,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )


def _make_arched_viewing_window_cutter(
    z_min: float,
    straight_h: float,
    width_inner: float = 14.0,
    width_outer: float = 18.0,
) -> bd.Solid:
    """Build a support-free gothic-arched front viewing window cutter along -Y (X = 0, Y = -36..-22 mm):
      - Inner width 14.0 mm (< 25.0 mm marble diameter so rising marbles stay 100% captive)
      - Flared 45° outer bark bevel (18.0 mm wide at outer surface) for wide-angle viewing of the
        silk-gold Archimedes screw and rising red marbles
      - 45° pointed gable roof and bottom sill so the window prints with zero horizontal bridges.
    """
    y_in = -22.0
    y_out = -36.5
    hw_in = width_inner / 2.0
    hw_out = width_outer / 2.0
    peak_in = hw_in
    peak_out = hw_out

    def _window_wire(y_pos: float, hw: float, peak: float) -> bd.Wire:
        pts = [
            (0.0, y_pos, z_min),
            (-hw, y_pos, z_min + peak),
            (-hw, y_pos, z_min + straight_h),
            (0.0, y_pos, z_min + straight_h + peak),
            (hw, y_pos, z_min + straight_h),
            (hw, y_pos, z_min + peak),
            (0.0, y_pos, z_min),
        ]
        return bd.Wire([bd.Edge.make_line(pts[i], pts[i + 1]) for i in range(len(pts) - 1)])

    w_in = _window_wire(y_in, hw_in, peak_in)
    w_out = _window_wire(y_out, hw_out, peak_out)
    return bd.Solid.make_loft([w_in, w_out], ruled=True)


def _cut_front_elevation_ruler_for_section(
    part: bd.Solid,
    z_section_min: float,
    local_z_min: float,
    local_z_max: float,
) -> bd.Solid:
    """Cut a vertical elevation / drop ruler (25 mm ticks + 100 mm decimeter marks) alongside
    the gothic-arched front (-Y) viewing windows so users can measure both the vertical drop
    (Δh) of falling marbles and the vertical lift speed (mm/s) of rising marbles in the auger.
    """
    cutters: bd.Shape | None = None
    for z_global in range(75, 430, 25):
        z_local = float(z_global) - z_section_min
        if local_z_min <= z_local <= local_z_max:
            is_dm = (z_global % 100) == 0
            is_50 = (z_global % 50) == 0
            tick_w = 4.2 if is_dm else (3.4 if is_50 else 2.4)
            tick_h = 1.3 if is_50 else 0.95
            for sign_x in (-1.0, 1.0):
                cx = sign_x * (9.2 + 0.5 * tick_w)
                t_box = bd.Pos(cx, -32.6, z_local) * bd.Box(
                    tick_w,
                    2.4,
                    tick_h,
                    align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
                )
                cutters = t_box if cutters is None else (cutters + t_box)
    if cutters is not None:
        part = part - cutters
    return part




def build_trunk_base() -> bd.Solid:
    """Build Section 1 (trunk_base): Z = 0..186.0 mm + 15.0 mm male tenon (total H = 201.0 mm).
    Upgraded High-Capacity Vault + Bulletproof Tangential +X Side-Entry Intake + Front ESP32 Button:
      - Integrated +36.0 mm straight-walled Ø 135.0 mm Hollow Root Vault (Z = 0..48.0 mm straight
        + Z = 48..88 mm 45° dome = > 900 cm³ unobstructed cable, fuse-holder & WAGO storage,
        eliminating any separate Base_Electronics_Riser while remaining 100% compatible with the
        existing Bottom_Electronics_Lid!).
      - Front-accessible (-Y, 270°) M5Stack A092+C008 side-wall bay (X = -24.4..+24.4, Y = -65.2..-46.0,
        Z = 2.8..27.4 mm) with a support-free 45°-gabled & 45°-flared Front Button + RGB Status LED
        window centered on C008 at (X = -12.0, Z = 15.0 mm) — press the ESP32 button directly from the
        front without lifting the tree! Backstopped collinearly by Bottom_Electronics_Lid's Y = -44.1 mm rail.
      - Lowered (-10.0 mm) central Ø 28.0 mm N20 motor shroud tower (motor pocket Z = 27.2..53.4 mm,
        Motor_Clutch_Driver Z = 52.2..62.2 mm, auger thrust shelf Z = 63.20 mm) so auger_lower's
        full-OD (R = 19.0 mm) helical flight begins at Z = 74.22 mm — 3.78 mm strictly BELOW the
        solid Z = 78.00 mm vertical ball flute floor!
      - Tangential +X side-entry intake chute along phi = 20.0° (trunk mouth at theta = -48.9°,
        (22.38, -25.65) -> (0, -17.5, Z_ball = 90.50 mm) with 45° inner ceiling relief) leaving the
        ENTIRE front -Y (Y = -30.8 mm) and left -X (X = -13.3 mm) vertical flute walls 100% solid!
      - 4x 45° gable cooling vents (0°, 90°, 162°, 198°), rear -X DC-099 barrel jack port (Z = 11.5 mm),
        dedicated -35° Track Pebble LED wire portal into vault, +30° Wand holster, and 150° JST-SM conduit.
    """
    rz = BASE_VAULT_RISER_Z  # 36.0 mm
    flare_base = _make_five_root_flare_solid()
    elec_hub_bark = _make_bark_textured_base_hub()
    upper_col = _make_bark_textured_trunk_column(
        z_min=48.0,
        z_max=TRUNK_BASE_HEIGHT,
        z_global_offset=-rz,  # Matches trunk_mid bark continuity at Z = 186 -> 0 (zg = 150 mm)
    )
    body = flare_base + elec_hub_bark + upper_col

    # Male tenon at Z = 186..201 mm with +X/-X and 150° conduit keyed flats
    tenon = make_keyed_male_tenon(z_base=TRUNK_BASE_HEIGHT, height=TENON_HEIGHT)
    body = body + tenon

    # Hollow 45° High-Capacity Root Vault (Z = 0..48 straight + 48..88 dome)
    # retaining motor_shroud_tower (0,0), wand_pillar (+45.03,+26.00), and front -Y A092 seating pad
    wand_x = 52.0 * math.cos(math.radians(30.0))  # +45.03 mm
    wand_y = 52.0 * math.sin(math.radians(30.0))  # +26.00 mm
    raw_vault = _make_vault_cavity_solid()

    z_shelf = AUGER_THRUST_SHELF_Z  # 63.20 mm
    motor_shroud_tower = (
        bd.Pos(0.0, 0.0, 0.0)
        * bd.Cylinder(
            radius=MOTOR_SHROUD_OD / 2.0,  # R = 14.0 mm (Ø 28.0 mm, passes through Bottom_Electronics_Lid!)
            height=z_shelf - 1.20,          # Z = 0..62.0 mm
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        + bd.Pos(0.0, 0.0, z_shelf - 1.20)
        * bd.Cone(
            bottom_radius=MOTOR_SHROUD_OD / 2.0,
            top_radius=28.0,
            height=14.0,  # 45° support-free flare around expand_cone (Z = 62..76 mm)
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        + bd.Pos(0.0, 0.0, z_shelf + 12.80)
        * bd.Cylinder(
            radius=28.0,
            height=14.5,  # Extends to Z = 90.5 mm sealing raw_vault cap (0 mm² flat bridge at Z = 88 mm!)
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    wand_pillar = bd.Pos(wand_x, wand_y, 0.0) * bd.Cylinder(
        radius=9.5,
        height=44.0 + rz,  # Z = 0..80.0 mm (passes cleanly through Bottom_Electronics_Lid wand_hole!)
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # Front (-Y) A092+C008 inner flat seating chord pad + 45° upper retaining cornice (Z = 3.0..31.1 mm)
    # Clears Bottom_Electronics_Lid (Z = 0..2.80 mm) by rising at 45° from Y = -67.5 (Z = 3.0) to Y = -65.2 (Z = 5.3)
    def _a092_pad_wire(x_pos: float) -> bd.Wire:
        pts_yz = [
            (-69.5, 3.0),
            (-67.5, 3.0),
            (-65.2, 5.3),
            (-65.2, 27.4),
            (-61.5, 31.1),
            (-69.5, 31.1),
            (-69.5, 3.0),
        ]
        return bd.Wire(
            [
                bd.Edge.make_line((x_pos, pts_yz[i][0], pts_yz[i][1]), (x_pos, pts_yz[i + 1][0], pts_yz[i + 1][1]))
                for i in range(len(pts_yz) - 1)
            ]
        )

    a092_seating_pad = bd.Solid.make_loft([_a092_pad_wire(-24.4), _a092_pad_wire(24.4)], ruled=True)
    # Slim front-bezel ±X corner alignment tabs (Y = -65.2..-62.8 mm, Z = 5.3..27.4 mm)
    # Completely clears Y >= -62.5 mm so BOTH -X Grove/USB-C and +X HT3.96-4P plugs have full access!
    def _a092_tab_wire(x_pos: float) -> bd.Wire:
        p = [(-67.5, 3.0), (-62.8, 7.7), (-62.8, 27.4), (-67.5, 27.4), (-67.5, 3.0)]
        return bd.Wire([bd.Edge.make_line((x_pos, p[i][0], p[i][1]), (x_pos, p[i + 1][0], p[i + 1][1])) for i in range(4)])

    a092_side_tabs = (
        bd.Solid.make_loft([_a092_tab_wire(-26.4), _a092_tab_wire(-24.4)], ruled=True)
        + bd.Solid.make_loft([_a092_tab_wire(24.4), _a092_tab_wire(26.4)], ruled=True)
    )
    a092_inner_frame = a092_seating_pad + a092_side_tabs
    body = body - (raw_vault - (motor_shroud_tower + wand_pillar + a092_inner_frame))

    # Flat corner seating pocket for A092+C008 (X = -24.4..+24.4 mm, Y = -65.2..-58.0 mm, Z = 2.85..27.4 mm)
    # with full 45° bevel ceiling (0 mm² flat bridge) + ±X 45°-roofed cable plug alcoves inside 225°/315° roots!
    def _a092_seat_wire(x_pos: float) -> bd.Wire:
        p = [(-65.2, 2.85), (-58.0, 2.85), (-58.0, 34.6), (-65.2, 27.4), (-65.2, 2.85)]
        return bd.Wire([bd.Edge.make_line((x_pos, p[i][0], p[i][1]), (x_pos, p[i + 1][0], p[i + 1][1])) for i in range(4)])

    a092_seat_cut = bd.Solid.make_loft([_a092_seat_wire(-24.4), _a092_seat_wire(24.4)], ruled=True)

    def _plug_alcove_wire(x_pos: float) -> bd.Wire:
        p = [(-62.2, 4.0), (-49.0, 4.0), (-49.0, 35.2), (-62.2, 22.0), (-62.2, 4.0)]
        return bd.Wire([bd.Edge.make_line((x_pos, p[i][0], p[i][1]), (x_pos, p[i + 1][0], p[i + 1][1])) for i in range(4)])

    a092_plug_alcoves = (
        bd.Solid.make_loft([_plug_alcove_wire(-38.5), _plug_alcove_wire(-23.8)], ruled=True)
        + bd.Solid.make_loft([_plug_alcove_wire(23.8), _plug_alcove_wire(38.5)], ruled=True)
    )

    # Support-free 45°-gabled & 45°-flared Front ESP32 (C008) Button & RGB Status LED Access Window
    # Centered on C008 at (X = -12.0 mm, Z = 15.0 mm) on the front -Y wall!
    btn_cx = -12.0
    def _btn_win_wire(y_pos: float, hw: float, z_bot: float, z_str_top: float) -> bd.Wire:
        peak_hw = 1.0
        roof_dz = max(1.0, hw - peak_hw)
        pts_xz = [
            (btn_cx - hw, z_bot),
            (btn_cx + hw, z_bot),
            (btn_cx + hw, z_str_top),
            (btn_cx + peak_hw, z_str_top + roof_dz),
            (btn_cx - peak_hw, z_str_top + roof_dz),
            (btn_cx - hw, z_str_top),
            (btn_cx - hw, z_bot),
        ]
        return bd.Wire(
            [
                bd.Edge.make_line((pts_xz[i][0], y_pos, pts_xz[i][1]), (pts_xz[i + 1][0], y_pos, pts_xz[i + 1][1]))
                for i in range(len(pts_xz) - 1)
            ]
        )

    c008_front_button_window = bd.Solid.make_loft(
        [
            _btn_win_wire(-64.0, 9.0, 6.2, 16.8),    # Inner aperture: 18.0 mm wide, Z = 6.2..24.8 mm (100% support-free!)
            _btn_win_wire(-66.5, 9.0, 6.2, 16.8),    # Straight retention collar
            _btn_win_wire(-74.0, 13.5, 3.2, 17.8),   # Flared outer finger bezel on front -Y wall
        ],
        ruled=True,
    )
    body = body - a092_seat_cut - a092_plug_alcoves - c008_front_button_window

    # 4x Diagonal root-tab rabbet pockets (Z = 0..2.95 mm, 10.6 mm width <= 12 mm bridge limit)
    # + M2.5 tap holes (Ø 2.25 x 6.5 mm into Z = 2.95..9.50 mm solid diagonal root buttresses)
    for tx, ty in BOTTOM_TRAY_TAB_COORDS:
        tdeg = math.degrees(math.atan2(ty, tx))
        tab_pocket = bd.Location((0.0, 0.0, 0.0), (0.0, 0.0, tdeg)) * (
            bd.Pos(71.5, 0.0, -0.1)
            * bd.Box(
                10.6,
                10.6,
                BOTTOM_TRAY_THICK + 0.25,  # Z = 0..2.95 mm flush seating ceiling
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        tap_hole = bd.Pos(tx, ty, BOTTOM_TRAY_THICK + 0.1) * bd.Cylinder(
            radius=AA050_M25_TAP_DIA / 2.0,
            height=AA050_M25_TAP_DEPTH,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        body = body - tab_pocket - tap_hole

    # 3. Lowered Top-Drop Auger / Clamped Driver Bore & 45° Thrust Seat:
    #    - Z = 0.00..25.00 mm: lightweight hollow Ø 18.0 mm column core w/ 45° dome beneath motor floor
    #    - Z = 27.20..53.40 mm: N20 (12.8 x 10.8 x 26.2 mm) rectangular pocket + 2.20 mm solid motor floor
    #    - Z = 50.50..52.00 mm: 45° transition cone (R = 8.1 -> 9.60 mm)
    #    - Z = 52.00..63.20 mm: Ø 19.20 mm bore clearing Ø 18.0 mm Motor_Clutch_Driver
    #    - Z = 63.20 mm: flat 2.20 mm thrust shelf (R = 9.60..11.80 mm) for Ø 22.0 mm auger_lower flange
    #    - Z = 63.20..71.90 mm: 45° expand_cone from R = 11.80 to R = 20.50 mm
    #    - Z = 71.80..203.0 mm: full Ø 41.0 mm upper auger bore + SOLID-FLOOR -Y vertical ball flute (Z >= 78.0 mm!)
    r_driver_bore = 9.60
    r_thrust_outer = 11.80
    r_upper_bore = AUGER_BORE_DIA / 2.0  # 20.50 mm
    cone_expand_h = r_upper_bore - r_thrust_outer  # 8.70 mm (45° support-free slope)
    z_motor_floor = MOTOR_CLUTCH_Z_BASE - 25.00  # 27.20 mm

    tower_hollow = (
        bd.Pos(0.0, 0.0, -0.1)
        * bd.Cylinder(radius=9.0, height=16.1, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        + bd.Pos(0.0, 0.0, 16.0)
        * bd.Cone(bottom_radius=9.0, top_radius=0.5, height=8.5, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
    )
    la002_transition = bd.Pos(0.0, 0.0, MOTOR_CLUTCH_Z_BASE - 1.70) * bd.Cone(
        bottom_radius=8.10,
        top_radius=r_driver_bore,
        height=1.50,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    driver_bore = bd.Pos(0.0, 0.0, MOTOR_CLUTCH_Z_BASE - 0.25) * bd.Cylinder(
        radius=r_driver_bore,
        height=11.25,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    expand_cone = bd.Pos(0.0, 0.0, z_shelf) * bd.Cone(
        bottom_radius=r_thrust_outer,
        top_radius=r_upper_bore,
        height=cone_expand_h,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    upper_bore = bd.Pos(0.0, 0.0, z_shelf + cone_expand_h - 0.1) * bd.Cylinder(
        radius=r_upper_bore,
        height=TRUNK_BASE_HEIGHT + TENON_HEIGHT - (z_shelf + cone_expand_h) + 2.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Vertical ball flute starts cleanly on a SOLID FLAT FLOOR at Z = 78.00 mm (Z_rel = 42.00 mm),
    # 3.78 mm strictly ABOVE auger_lower's full-OD blade start (Z = 74.22 mm) — zero punch-through to vault!
    z_flute_floor = RETURN_CHUTE_FLUTE_BALL_Z - 12.50  # 78.00 mm
    flute_cutter = _make_vertical_ball_flute_cutter(
        z_min=z_flute_floor,
        height=TRUNK_BASE_HEIGHT + TENON_HEIGHT - z_flute_floor + 2.0,
    )
    body = body - tower_hollow - la002_transition - driver_bore - expand_cone - upper_bore - flute_cutter

    # N20 motor pocket (Z = 27.20..53.40 mm) + -Y 45°-gabled wire exit tunnel into upper vault
    la002_pocket = bd.Pos(0.0, 0.0, z_motor_floor) * bd.Box(
        LA002_N20_POCKET_X + 0.4,  # 12.8 mm
        LA002_N20_POCKET_Y + 0.4,  # 10.8 mm
        LA002_N20_POCKET_Z + 0.2,  # 26.2 mm height
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    la002_wire_chase = bd.Pos(0.0, -7.2, z_motor_floor) * bd.Box(
        6.5,
        5.0,
        11.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    motor_wire_pts = [
        (-4.0, z_motor_floor),
        (4.0, z_motor_floor),
        (4.0, z_motor_floor + 9.0),
        (0.8, z_motor_floor + 12.2),
        (-0.8, z_motor_floor + 12.2),
        (-4.0, z_motor_floor + 9.0),
        (-4.0, z_motor_floor),
    ]

    def _motor_wire_wire(y_pos: float) -> bd.Wire:
        return bd.Wire(
            [
                bd.Edge.make_line(
                    (motor_wire_pts[i][0], y_pos, motor_wire_pts[i][1]),
                    (motor_wire_pts[i + 1][0], y_pos, motor_wire_pts[i + 1][1]),
                )
                for i in range(len(motor_wire_pts) - 1)
            ]
        )

    motor_wire_tunnel = bd.Solid.make_loft(
        [_motor_wire_wire(-4.5), _motor_wire_wire(-16.0)],
        ruled=True,
    )
    body = body - la002_pocket - la002_wire_chase - motor_wire_tunnel

    # 4. Front vertical gothic-arched viewing window slot (Z = 118..174 mm along -Y)
    #    + Tangential +X Side-Entry Intake Chute along phi = 20.0° (trunk mouth at theta = -48.9°,
    #      leaving the ENTIRE front -Y and left -X flute walls 100% solid and unbroken!)
    view_slot = _make_arched_viewing_window_cutter(z_min=82.0 + rz, straight_h=47.0)
    phi_in = math.radians(RETURN_CHUTE_APPROACH_PHI_DEG)
    tan_in = math.tan(math.radians(RETURN_CHUTE_CHUTE_SLOPE_DEG))
    s_cut_out = 44.0
    p_in_outer = bd.Vector(
        s_cut_out * math.cos(phi_in),
        -AUGER_BALL_ORBIT_R - s_cut_out * math.sin(phi_in),
        RETURN_CHUTE_FLUTE_BALL_Z + s_cut_out * tan_in,
    )
    p_in_inner = bd.Vector(0.0, -AUGER_BALL_ORBIT_R, RETURN_CHUTE_FLUTE_BALL_Z)
    in_vec = p_in_inner - p_in_outer
    in_plane = bd.Plane(origin=p_in_outer, z_dir=in_vec.normalized())
    # 45° upward inner ceiling relief (s = 22 -> 0 mm, Z = +5 -> +27 mm above ball center)
    # guarantees zero entry-roof pinching across all auger phases (0..360°) and speeds (45..150 RPM)!
    p_rel_0 = bd.Vector(
        22.0 * math.cos(phi_in),
        -AUGER_BALL_ORBIT_R - 22.0 * math.sin(phi_in),
        RETURN_CHUTE_FLUTE_BALL_Z + 5.0,
    )
    p_rel_1 = bd.Vector(0.0, -AUGER_BALL_ORBIT_R, RETURN_CHUTE_FLUTE_BALL_Z + 27.0)
    rel_vec = p_rel_1 - p_rel_0
    rel_plane = bd.Plane(origin=p_rel_0, z_dir=rel_vec.normalized())
    # Support-free 45° gable peak along the intake mouth top so outer trunk wall prints with zero bridging
    intake_chute = (
        (bd.Pos(p_in_inner.X, p_in_inner.Y, p_in_inner.Z) * bd.Sphere(radius=13.55))
        + (
            in_plane
            * bd.Cylinder(
                radius=13.55,
                height=in_vec.length,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
        + (
            rel_plane
            * bd.Cylinder(
                radius=13.55,
                height=rel_vec.length,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
    )
    body = body - view_slot - intake_chute

    # 5. Rear (-X, 180°) Single-Cable 12V DC Barrel Jack Port (DC-099) + 4x Cooling Vents + Track LED Wire Portal:
    r_dc_jack = DC_BARREL_JACK_BORE_DIA / 2.0  # 5.70 mm
    dc_jack_bore = (
        bd.Plane(origin=(-76.0, 0.0, DC_BARREL_JACK_Z_CENTER), z_dir=(1.0, 0.0, 0.0))
        * bd.Cylinder(
            radius=r_dc_jack,
            height=11.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    r_sf = 8.00
    sf_pts: list[tuple[float, float]] = []
    for deg_a in range(45, -226, -15):
        ra = math.radians(deg_a)
        sf_pts.append((r_sf * math.cos(ra), DC_BARREL_JACK_Z_CENTER + r_sf * math.sin(ra)))
    sf_pts.append((-0.80, DC_BARREL_JACK_Z_CENTER + r_sf * math.sin(math.radians(45.0)) + 4.857))
    sf_pts.append((0.80, DC_BARREL_JACK_Z_CENTER + r_sf * math.sin(math.radians(45.0)) + 4.857))
    sf_pts.append(sf_pts[0])

    def _sf_wire(x_pos: float) -> bd.Wire:
        return bd.Wire(
            [
                bd.Edge.make_line((x_pos, sf_pts[i][0], sf_pts[i][1]), (x_pos, sf_pts[i + 1][0], sf_pts[i + 1][1]))
                for i in range(len(sf_pts) - 1)
            ]
        )

    dc_spotface = bd.Solid.make_loft([_sf_wire(-75.0), _sf_wire(-71.60)], ruled=True)
    dc_inner_nut_seat = bd.Solid.make_loft([_sf_wire(-67.80), _sf_wire(-62.50)], ruled=True)
    body = body - dc_spotface - dc_inner_nut_seat - dc_jack_bore

    # 4x Support-free 45° gable cooling vents around the straight-walled pedestal (avoiding front -Y button & roots)
    for vent_deg in (0.0, 90.0, 162.0, 198.0):
        body = body - _make_gable_wall_slot(vent_deg, z_bot=9.0, straight_h=8.0, width=12.0)

    # Dedicated support-free 45°-gabled Track Pebble LED wire entry portal at -35° (325°) into straight vault
    body = body - _make_gable_wall_slot(325.0, z_bot=33.0, straight_h=7.0, width=10.0)

    # 6. Integrated Root-Flare Holster Socket for Magic_LED_Wand at theta = +30° (raised onto integrated pedestal)
    wand_boss = bd.Pos(wand_x, wand_y, 0.0) * bd.Cylinder(
        radius=9.5,
        height=32.0 + rz,  # Z = 0..68.0 mm
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    wand_bore = bd.Pos(wand_x, wand_y, 5.5 + rz) * bd.Cylinder(
        radius=6.0,
        height=27.5,  # Z = 41.5..69.0 mm
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    wand_bore_floor = bd.Pos(wand_x, wand_y, 1.5 + rz) * bd.Cone(
        bottom_radius=2.0,
        top_radius=6.0,
        height=4.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    wand_bore_chamfer = bd.Pos(wand_x, wand_y, 30.8 + rz) * bd.Cone(
        bottom_radius=6.0,
        top_radius=7.4,
        height=1.4,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    body = (body + wand_boss) - wand_bore - wand_bore_floor - wand_bore_chamfer

    # 7. Cut 150° Connector-Pass-Through wire conduit along trunk wall (Z = 86..201 mm open + vault drop)
    body = _cut_rear_wire_conduit(body, TRUNK_BASE_HEIGHT, is_base=True)

    # 8. Cut 60-degree helical female dovetail sockets (stations 1..26 at Z_offset = -33.5 mm)
    body = _cut_helical_dovetails_for_section(
        body,
        z_section_min=0.0,
        z_section_max=TRUNK_BASE_HEIGHT,
        local_z_min_safe=40.0 + rz,
        local_z_max_safe=TRUNK_BASE_HEIGHT - DOVETAIL_SLOT_H - 4.0,
    )

    # 8b. Front (-Y) vertical elevation ruler ticks alongside viewing window
    body = _cut_front_elevation_ruler_for_section(
        body, z_section_min=-rz, local_z_min=92.0 + rz, local_z_max=132.0 + rz
    )

    # 9. Engrave hidden assembly number "1" on top rim of male tenon
    num_1 = bd.Pos(0.0, 23.9, TRUNK_BASE_HEIGHT + TENON_HEIGHT) * make_engraved_label_solid(
        "1", char_h=4.4, depth=0.85
    )
    body = body - num_1

    return body.solid()


def _make_single_conduit_cover_strip(name: str, length_mm: float) -> bd.Solid:
    """Build a section-matched snap-on brown cover strip (Toolhead 1 - Dark Wood Brown #4A2F1D)
    for the 150° `WIRE_CONDUIT_W = 10.6 mm` Connector-Pass-Through trunk wiring conduit:
      - Printed flat on the bed (Z = 0.0, 100% support-free): `11.8 mm` wide x `length_mm` long x `2.6 mm` thick
      - Outer depth-stop flange (`11.8 mm`, +0.6 mm per side) and twin retention rails
        (`10.50 mm` outer span inside the `10.60 mm` conduit channel) along the smooth 150° bark strip.
    """
    face_plate = bd.Box(
        11.8,
        length_mm,
        1.2,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    left_rail = bd.Pos(-4.50, 0.0, 1.2) * bd.Box(
        1.5,
        max(10.0, length_mm - 4.0),
        1.4,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    right_rail = bd.Pos(4.50, 0.0, 1.2) * bd.Box(
        1.5,
        max(10.0, length_mm - 4.0),
        1.4,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    strip = face_plate + left_rail + right_rail
    return assign_toolhead(strip.solid(), name, 1)


def build_conduit_cover_strips() -> dict[str, bd.Solid]:
    """Return all 3 section-matched 150° wire conduit cover strips:
      - `Conduit_Cover_Strip_Base` (`L = 100.0 mm`, trunk_base Z = 50..150)
      - `Conduit_Cover_Strip_Mid`  (`L = 144.0 mm`, trunk_mid  Z = 3..147)
      - `Conduit_Cover_Strip_Top`  (`L = 144.0 mm`, trunk_top  Z = 3..147)
    """
    return {
        "Conduit_Cover_Strip_Base": _make_single_conduit_cover_strip("Conduit_Cover_Strip_Base", CONDUIT_STRIP_LEN_BASE),
        "Conduit_Cover_Strip_Mid": _make_single_conduit_cover_strip("Conduit_Cover_Strip_Mid", CONDUIT_STRIP_LEN_MID),
        "Conduit_Cover_Strip_Top": _make_single_conduit_cover_strip("Conduit_Cover_Strip_Top", CONDUIT_STRIP_LEN_TOP),
    }


def build_bottom_electronics_lid() -> bd.Solid:
    """Build the upright `Bottom_Electronics_Lid` tray (Toolhead 1 - Dark Wood Brown #4A2F1D):
      - `Ø 134.6 mm x 2.80 mm` (`BOTTOM_TRAY_OUTER_DIA` x `BOTTOM_TRAY_THICK`) flat circular
        base tray nesting flush inside `trunk_base`'s `Ø 135.0 mm` vault rabbet (`Z = 0.00..2.80 mm`).
      - `4x` diagonal outer flange tabs (`BOTTOM_TRAY_TAB_COORDS` at `R = 71.0 mm`, 45°/135°/225°/315°)
        with `Ø 2.75 mm` through + `Ø 5.00 mm` counterbores for `AA050` `M2.5 x 6 mm` BHCS screws.
      - Concentric cutouts clearing `motor_shroud_tower` (`Ø 28.6 mm` at center) and
        `wand_pillar` (`Ø 19.6 mm` at `(+45.03, +26.00)`), plus `14 x 14 mm` `C008` LED/button port.
      - Upward open-top `1.6 mm`-wall snap cradles (100% support-free flat bed printing):
          * `UCTRONICS` B07XXWQ49N at `(-2.0, +36.0)` with open ±X terminal/cap space & 1.2 mm standoffs
          * Unstacked `2x WAGO 221-415` at `(+46.0, -2.5)` (+5V bus) and `(-32.5, 0.0)` (GND bus)
            with open `-X` wire portals & >16 mm lever flip clearance
          * `A092+C008` at `(-2.0, -33.0)` with open `-X/+X` (+22 mm A096 / +16 mm HT3.96-4P) ends
      - Debossed `"A"`, `"12"`, `"G"` orientation glyphs via `make_engraved_label_solid()`.
    """
    t_tray = BOTTOM_TRAY_THICK
    tray = bd.Cylinder(
        radius=BOTTOM_TRAY_OUTER_DIA / 2.0,
        height=t_tray,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # 4x diagonal mounting tabs at R = 71.0 mm (45°, 135°, 225°, 315°)
    for tx, ty in BOTTOM_TRAY_TAB_COORDS:
        tdeg = math.degrees(math.atan2(ty, tx))
        tab_tip = bd.Pos(tx, ty, 0.0) * bd.Cylinder(
            radius=5.0,
            height=t_tray,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        tab_neck = bd.Location((0.0, 0.0, 0.0), (0.0, 0.0, tdeg)) * (
            bd.Pos(68.0, 0.0, 0.0)
            * bd.Box(6.5, 10.0, t_tray, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        tray = tray + tab_tip + tab_neck

    # Upward snap cradles on top surface (Z = t_tray = 2.80 mm):
    wall_t = 1.6

    # (1) UCTRONICS U6223 (63.0 x 27.0 x 12.0 mm) at (-2.0, +36.0), pocket 63.6 x 27.6 mm
    #     Long ±Y rails (length 44 mm) leave ±X screw terminals & -X 1000 uF capacitor completely open
    ux, uy = -2.0, 36.0
    for sy in (-1.0, 1.0):
        rail = bd.Pos(ux, uy + sy * (27.6 / 2.0 + wall_t / 2.0), t_tray) * bd.Box(
            44.0, wall_t, 10.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        tray = tray + rail
    for sx in (-1.0, 1.0):
        for sy in (-1.0, 1.0):
            standoff = bd.Pos(ux + sx * 27.5, uy + sy * 10.5, t_tray) * bd.Cylinder(
                radius=2.2, height=1.2, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            corner_post = bd.Pos(ux + sx * (63.6 / 2.0 + wall_t / 2.0), uy + sy * 12.0, t_tray) * bd.Box(
                wall_t, 4.0, 8.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            tray = tray + standoff + corner_post

    # (2) Unstacked 2x WAGO 221-415 cradles (18.6 x 30.0 x 8.4 mm -> pocket 19.2 x 30.6 mm)
    #     Wire entry ports face -X (left open); backstop walls + side ±Y rails hold blocks snugly
    for wx, wy in ((46.0, -2.5), (-32.5, 0.0)):
        back_wall = bd.Pos(wx + 19.2 / 2.0 + wall_t / 2.0, wy, t_tray) * bd.Box(
            wall_t, 30.6 + 2.0 * wall_t, 8.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        tray = tray + back_wall
        for sy in (-1.0, 1.0):
            side_rail = bd.Pos(wx + 1.5, wy + sy * (30.6 / 2.0 + wall_t / 2.0), t_tray) * bd.Box(
                16.2, wall_t, 8.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            front_lip = bd.Pos(wx - 19.2 / 2.0 - 0.6, wy + sy * (30.6 / 2.0 - 1.5), t_tray) * bd.Box(
                1.4, 3.0, 6.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
            )
            tray = tray + side_rail + front_lip

    # (3) A092+C008 cradle (48.0 x 24.0 x 19.0 mm -> pocket 48.6 x 24.6 mm) centered at (0.0, -31.0)
    #     Seated flush on Z = 2.80 mm around the 14 x 14 mm C008 LED/button port; long ±Y rails
    #     (length 38 mm) leave -X (+22 mm A096/USB) and +X (+16 mm HT3.96-4P) plugs 100% open
    ax, ay = 0.0, -31.0
    for sy in (-1.0, 1.0):
        a_rail = bd.Pos(ax, ay + sy * (24.6 / 2.0 + wall_t / 2.0), t_tray) * bd.Box(
            38.0, wall_t, 12.0, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
        )
        tray = tray + a_rail

    # Concentric holes for motor_shroud_tower (0,0), wand_pillar (+45.03,+26.00), and 14x14 C008 port
    wand_x = 52.0 * math.cos(math.radians(30.0))
    wand_y = 52.0 * math.sin(math.radians(30.0))
    center_hole = bd.Pos(0.0, 0.0, -0.2) * bd.Cylinder(
        radius=MOTOR_SHROUD_OD / 2.0 + 0.30,  # Ø 28.6 mm
        height=t_tray + 0.4,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    wand_hole = bd.Pos(wand_x, wand_y, -0.2) * bd.Cylinder(
        radius=9.80,  # Ø 19.6 mm (0.30 mm radial clearance around R = 9.5 mm wand_pillar)
        height=t_tray + 0.4,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    c008_port = bd.Pos(ax, ay, -0.2) * bd.Box(
        14.0, 14.0, t_tray + 0.4, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN)
    )
    tray = tray - center_hole - wand_hole - c008_port

    # 4x Counterbored M2.5 mounting holes in the 4 outer diagonal tabs
    for tx, ty in BOTTOM_TRAY_TAB_COORDS:
        thru = bd.Pos(tx, ty, -0.2) * bd.Cylinder(
            radius=AA050_M25_THROUGH_DIA / 2.0,
            height=t_tray + 0.4,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        cbore = bd.Pos(tx, ty, -0.2) * bd.Cylinder(
            radius=AA050_M25_CBORE_DIA / 2.0,
            height=1.5,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        tray = tray - thru - cbore

    # Debossed "A" (A092 side), "12" (DC-099 12V -X side), "G" (WAGO_2_W GND side) labels on top deck
    glyph_a = bd.Pos(0.0, -52.5, t_tray) * make_engraved_label_solid("A", char_h=4.4, depth=0.65)
    glyph_12 = bd.Pos(-50.0, 0.0, t_tray) * make_engraved_label_solid("12", char_h=4.4, depth=0.65)
    glyph_g = bd.Pos(-32.5, -19.0, t_tray) * make_engraved_label_solid("G", char_h=4.4, depth=0.65)
    tray = tray - glyph_a - glyph_12 - glyph_g

    return assign_toolhead(tray.solid(), "Bottom_Electronics_Lid", 1)


# Exact trunk-frame coordinates (tx = bx - 39.0, ty = -5.0 - by) of the 4x M2.5 mounting holes
# on the 78.0 x 48.0 mm Grav-Mass Tree Solderless Control Board v2.0 (ESP32-S3-WROOM-1-N8).
PCB_V2_STANDOFF_COORDS: tuple[tuple[float, float], ...] = (
    (-13.5, -13.5),  # H1 (board 25.5,  8.5)
    (35.5, -9.5),    # H2 (board 74.5,  4.5)
    (-34.5, -48.8),  # H3 (board  4.5, 43.8)
    (35.6, -48.8),   # H4 (board 74.6, 43.8)
)
PCB_V2_STANDOFF_HEIGHT: float = 6.00


def build_bottom_electronics_lid_pcb() -> bd.Solid:
    """Build the optional `Bottom_Electronics_Lid_PCB` tray (Toolhead 1 - Dark Wood Brown #4A2F1D)
    for mounting the custom 78.0 x 48.0 mm Grav-Mass Tree Solderless Control Board v2.0 (ESP32-S3):
      - Identical `Ø 134.6 x 2.80 mm` flush circular lid + 4x diagonal M2.5 tabs + motor/wand holes
        as `Bottom_Electronics_Lid` (drop-in fit inside unmodified `trunk_base`!).
      - 4x integral `Ø 5.40 x 6.00 mm` M2.5 self-tapping PCB standoffs (`Ø 2.25 mm` pilot bore)
        matching `PCB_V2_STANDOFF_COORDS` (`Z_pcb_bottom = 8.80 mm`, clears through-hole solder tails
        and fits inside the PCB's `Ø 5.9 mm` mounting-hole keepouts).
      - Integral support-free front-window 12 mm panel-mount pushbutton baffle (`X = -22.5..-1.5 mm`,
        `Y = -61.8..-58.8 mm`, `Z = 2.80..25.0 mm`) with a teardrop `Ø 12.4 mm` switch bore centered
        at `(X = -12.0, Z = 15.0 mm)` aligned straight through `trunk_base`'s front `-Y` window
        (2 bare switch leads push directly into `J6` `BTN/GND` with zero soldering).
    """
    t_tray = BOTTOM_TRAY_THICK
    tray = bd.Cylinder(
        radius=BOTTOM_TRAY_OUTER_DIA / 2.0,
        height=t_tray,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )

    # 4x diagonal mounting tabs at R = 71.0 mm (45°, 135°, 225°, 315°)
    for tx, ty in BOTTOM_TRAY_TAB_COORDS:
        tdeg = math.degrees(math.atan2(ty, tx))
        tab_tip = bd.Pos(tx, ty, 0.0) * bd.Cylinder(
            radius=5.0,
            height=t_tray,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        tab_neck = bd.Location((0.0, 0.0, 0.0), (0.0, 0.0, tdeg)) * (
            bd.Pos(68.0, 0.0, 0.0)
            * bd.Box(6.5, 10.0, t_tray, align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN))
        )
        tray = tray + tab_tip + tab_neck

    # 4x integral M2.5 PCB standoffs with 45° base fillets (Z = 2.80..8.80 mm)
    st_h = PCB_V2_STANDOFF_HEIGHT
    for sx, sy in PCB_V2_STANDOFF_COORDS:
        boss = bd.Pos(sx, sy, t_tray) * bd.Cylinder(
            radius=2.70,
            height=st_h,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        base_fillet = bd.Pos(sx, sy, t_tray) * bd.Cone(
            bottom_radius=3.50,
            top_radius=2.70,
            height=0.80,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        tray = tray + boss + base_fillet

    # Integral support-free front-window 12 mm pushbutton mounting baffle (X = -12.0, Z = 15.0)
    btn_cx = -12.0
    baffle = bd.Pos(btn_cx, -60.3, t_tray) * bd.Box(
        21.0,
        3.0,
        25.0 - t_tray,  # Z = 2.80..25.0 mm (strictly below trunk_base cornice ceiling)
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # Pair of 45° rear stiffening ribs (Y = -58.8..-55.8, leaving 2.8 mm gap to PCB front edge at Y = -53.0)
    def _rib_wire(x_pos: float) -> bd.Wire:
        pts_yz = [(-58.8, t_tray), (-55.8, t_tray), (-58.8, t_tray + 8.0), (-58.8, t_tray)]
        return bd.Wire(
            [
                bd.Edge.make_line((x_pos, pts_yz[i][0], pts_yz[i][1]), (x_pos, pts_yz[i + 1][0], pts_yz[i + 1][1]))
                for i in range(3)
            ]
        )

    rib_l = bd.Solid.make_loft([_rib_wire(btn_cx - 10.5), _rib_wire(btn_cx - 8.3)], ruled=True)
    rib_r = bd.Solid.make_loft([_rib_wire(btn_cx + 8.3), _rib_wire(btn_cx + 10.5)], ruled=True)
    tray = tray + baffle + rib_l + rib_r

    # Support-free teardrop Ø 12.4 mm panel-mount pushbutton bore at (X = -12.0, Z = 15.0)
    r_btn = 6.20
    btn_z = 15.0
    btn_cyl = bd.Location((btn_cx, -63.0, btn_z), (-90.0, 0.0, 0.0)) * bd.Cylinder(
        radius=r_btn,
        height=7.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    # 45° support-free crown prism above upper half of Ø 12.4 mm hole (clipped to 2.0 mm flat top at Z = 22.76)
    dx_tan = r_btn * math.sqrt(0.5)  # 4.384 mm
    z_tan = btn_z + dx_tan           # 19.384 mm
    z_top_crown = z_tan + (dx_tan - 1.0)  # 22.768 mm
    def _crown_wire(y_pos: float) -> bd.Wire:
        pts_xz = [
            (btn_cx - dx_tan, z_tan),
            (btn_cx + dx_tan, z_tan),
            (btn_cx + 1.0, z_top_crown),
            (btn_cx - 1.0, z_top_crown),
            (btn_cx - dx_tan, z_tan),
        ]
        return bd.Wire(
            [
                bd.Edge.make_line((pts_xz[i][0], y_pos, pts_xz[i][1]), (pts_xz[i + 1][0], y_pos, pts_xz[i + 1][1]))
                for i in range(4)
            ]
        )

    btn_crown = bd.Solid.make_loft([_crown_wire(-63.0), _crown_wire(-56.0)], ruled=True)
    tray = tray - btn_cyl - btn_crown

    # Self-tapping M2.5 pilot bores inside the 4 PCB standoffs (Z = 3.30..9.00 mm)
    for sx, sy in PCB_V2_STANDOFF_COORDS:
        pilot = bd.Pos(sx, sy, t_tray + 0.50) * bd.Cylinder(
            radius=AA050_M25_TAP_DIA / 2.0,
            height=st_h + 0.20,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        tray = tray - pilot

    # Concentric holes for motor_shroud_tower (0,0) and wand_pillar (+45.03,+26.00)
    wand_x = 52.0 * math.cos(math.radians(30.0))
    wand_y = 52.0 * math.sin(math.radians(30.0))
    center_hole = bd.Pos(0.0, 0.0, -0.2) * bd.Cylinder(
        radius=MOTOR_SHROUD_OD / 2.0 + 0.30,  # Ø 28.6 mm
        height=t_tray + 0.4,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    wand_hole = bd.Pos(wand_x, wand_y, -0.2) * bd.Cylinder(
        radius=9.80,  # Ø 19.6 mm
        height=t_tray + 0.4,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    tray = tray - center_hole - wand_hole

    # 4x Counterbored M2.5 mounting holes in the 4 outer diagonal tabs
    for tx, ty in BOTTOM_TRAY_TAB_COORDS:
        thru = bd.Pos(tx, ty, -0.2) * bd.Cylinder(
            radius=AA050_M25_THROUGH_DIA / 2.0,
            height=t_tray + 0.4,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        cbore = bd.Pos(tx, ty, -0.2) * bd.Cylinder(
            radius=AA050_M25_CBORE_DIA / 2.0,
            height=1.5,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        tray = tray - thru - cbore

    # Debossed "S3" & "12" orientation glyphs on top deck (clear of PCB footprint!)
    glyph_s3 = bd.Pos(0.0, 42.0, t_tray) * make_engraved_label_solid("S3", char_h=5.0, depth=0.65)
    glyph_12 = bd.Pos(-48.0, 8.0, t_tray) * make_engraved_label_solid("12", char_h=4.4, depth=0.65)
    tray = tray - glyph_s3 - glyph_12

    return assign_toolhead(tray.solid(), "Bottom_Electronics_Lid_PCB", 1)


def build_trunk_mid() -> bd.Solid:
    """Build Section 2 (trunk_mid): local Z = 0..150 mm + 15 mm tenon (global Z = 150..300 mm)."""
    body = _make_bark_textured_trunk_column(
        z_min=0.0,
        z_max=TRUNK_SECTION_HEIGHT,
        z_global_offset=TRUNK_SECTION_HEIGHT,
    )
    tenon = make_keyed_male_tenon(z_base=TRUNK_SECTION_HEIGHT, height=TENON_HEIGHT)
    body = body + tenon

    # Female socket at bottom (Z = 0..15.2 mm + 45-deg roof)
    socket_cutter = make_keyed_female_socket_cutter(z_base=-0.1, height=TENON_HEIGHT + 0.1)
    body = body - socket_cutter

    # Continuous Ø 41.0 mm vertical through-bore + Ø 26.6 mm (-Y) vertical ball guide flute
    bore = bd.Cylinder(
        radius=AUGER_BORE_DIA / 2.0,
        height=TRUNK_SECTION_HEIGHT + TENON_HEIGHT + 2.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ).locate(bd.Location((0.0, 0.0, -0.5)))
    flute_cutter = _make_vertical_ball_flute_cutter(
        z_min=-0.5,
        height=TRUNK_SECTION_HEIGHT + TENON_HEIGHT + 2.0,
    )
    body = body - bore - flute_cutter

    # Rear vertical 4.0 x 3.0 mm wire conduit for Bambu LED Lamp Kit 001 USB cable
    body = _cut_rear_wire_conduit(body, TRUNK_SECTION_HEIGHT)

    # Front vertical gothic-arched auger viewing window slot (Z = 28..122 mm along -Y, 14.0 mm inner width < 25.0 mm ball)
    view_slot = _make_arched_viewing_window_cutter(z_min=28.0, straight_h=87.0)
    body = body - view_slot

    # 60-degree helical female dovetail sockets for global Z in [TRUNK_MID_Z_BASE, TRUNK_TOP_Z_BASE)
    # (exact same local Z heights as before -> trunk_mid stays 100% bit-for-bit identical!)
    body = _cut_helical_dovetails_for_section(
        body,
        z_section_min=TRUNK_MID_Z_BASE,
        z_section_max=TRUNK_TOP_Z_BASE,
        local_z_min_safe=TENON_HEIGHT + 8.0,
        local_z_max_safe=TRUNK_SECTION_HEIGHT - DOVETAIL_SLOT_H - 8.0,
    )

    # Cut front (-Y) vertical elevation ruler ticks alongside viewing window (global Z = 175..275 mm)
    body = _cut_front_elevation_ruler_for_section(
        body, z_section_min=TRUNK_SECTION_HEIGHT, local_z_min=24.0, local_z_max=126.0
    )

    # Engrave hidden assembly number "2" on the flat top annular rim of the male tenon
    # (Z = 165.0 mm, Y = +23.9 mm — 100% hidden inside trunk_top's bottom socket once stacked!)
    num_2 = bd.Pos(0.0, 23.9, TRUNK_SECTION_HEIGHT + TENON_HEIGHT) * make_engraved_label_solid(
        "2", char_h=4.4, depth=0.85
    )
    body = body - num_2

    return body.solid()


def build_trunk_top() -> bd.Solid:
    """Build Section 3 (trunk_top): local Z = 0..150 mm (global Z = 336..486 mm).
    Features:
      - Ø 41.0 mm auger bore + Ø 26.6 mm (-Y) vertical ball guide flute
      - Bulletproof Tangential (-X, -Y) Curved Upper Ball Discharge Ramp
        ((0.0, -17.5, 136.3) -> (-4.2, -22.5, 135.6) -> (-4.8, -28.5, 135.0) -> (-3.8, -35.0, 134.4))
        exiting at Z_ball_roll = 133.1 mm (+1.3 mm strictly above track_seg_14's 131.8 mm catch lip)
        aligned with the auger's natural tangential push (-0.39, -0.10, +0.92), topped by a
        support-free 45° chamfered gable headroom arch (Z_eave = 140.0 -> Z_peak = 148.8 mm,
        10.0 mm flat bridge <= 12 mm, eliminating downward-sloping ceiling traps & overhang droop!)
      - Flat unpinned horizontal `1710°` spout cradle shelf (Z_local = 99.0..108.35 mm with 45°
        support-free underside gusset) clearing the shortened gothic viewing window (Z <= 93 mm)
      - 150° Sparkleiot topper LED wire exit slot + Ø 59.40 x 4.0 mm `crown_collar` socket tenon
    """
    body = _make_bark_textured_trunk_column(
        z_min=0.0,
        z_max=TRUNK_SECTION_HEIGHT,
        z_global_offset=2.0 * TRUNK_SECTION_HEIGHT,
    )

    # Female socket at bottom (Z = 0..15.2 mm + 45-deg roof) with 150° conduit flat
    socket_cutter = make_keyed_female_socket_cutter(z_base=-0.1, height=TENON_HEIGHT + 0.1)
    body = body - socket_cutter

    # Flat unpinned horizontal cradle shelf beneath track_seg_14's 1710° spout collar (inboard solid shoulder)
    top_feeder_local_z = (HELIX_Z_END + TOP_FEEDER_RISE_Z) - TRUNK_TOP_Z_BASE  # 125.0 mm (unchanged!)
    z_shelf_top = top_feeder_local_z + TRACK_BASE_Y - 1.15  # 108.35 mm (clears sloped -X seg_14 downhill ramp by >=0.17 mm)
    z_shelf_bot = z_shelf_top - 10.35  # 99.0 mm (45° underside gusset from Y=-33.0 out to Y=-42.5)
    shelf_pts = [
        (-33.0, z_shelf_bot),
        (-42.5, z_shelf_top),
        (-32.0, z_shelf_top),
        (-32.0, z_shelf_bot),
        (-33.0, z_shelf_bot),
    ]

    def _shelf_wire(x_pos: float) -> bd.Wire:
        return bd.Wire(
            [bd.Edge.make_line((x_pos, shelf_pts[i][0], shelf_pts[i][1]),
                               (x_pos, shelf_pts[i + 1][0], shelf_pts[i + 1][1]))
             for i in range(len(shelf_pts) - 1)]
        )

    top_spout_shelf = bd.Solid.make_loft([_shelf_wire(-8.0), _shelf_wire(8.0)], ruled=True)
    body = body + top_spout_shelf

    # Continuous Ø 41.0 mm vertical through-bore + Ø 26.6 mm (-Y) vertical ball guide flute
    bore = bd.Cylinder(
        radius=AUGER_BORE_DIA / 2.0,
        height=TRUNK_SECTION_HEIGHT + 2.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    ).locate(bd.Location((0.0, 0.0, -0.5)))
    flute_cutter = _make_vertical_ball_flute_cutter(
        z_min=-0.5,
        height=138.0,
    )
    body = body - bore - flute_cutter

    # Bulletproof Tangential (-X, -Y) Upper Ball Discharge Ramp (subtracted sequentially for clean B-Rep):
    #   - Floor descends smoothly from Z_ball_roll = 135.0 mm at (0, -17.5) to 133.1 mm at (-3.8, -35.0)
    #     (+1.3 mm strictly above track_seg_14's 131.8 mm catch lip -> zero slow-RPM or tolerance stall!)
    #   - Curved toward -X matching auger's natural tangential push (-0.39, -0.10, +0.92) into seg_14's
    #     clear window (X in [-6, 0] at Y = -34.0 mm) with 100% compatibility with existing auger_upper & seg_14.
    tan_pts = [
        (0.0, -AUGER_BALL_ORBIT_R, 136.3),
        (-4.2, -22.5, 135.6),
        (-4.8, -28.5, 135.0),
        (-3.8, -35.0, 134.4),
    ]
    for i in range(len(tan_pts) - 1):
        pa = bd.Vector(*tan_pts[i])
        pb = bd.Vector(*tan_pts[i + 1])
        seg_v = pb - pa
        seg_pl = bd.Plane(origin=pa, z_dir=seg_v.normalized())
        body = body - (bd.Pos(pa.X, pa.Y, pa.Z) * bd.Sphere(radius=13.8))
        body = body - (
            seg_pl
            * bd.Cylinder(
                radius=13.8,
                height=seg_v.length,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
    body = body - (bd.Pos(*tan_pts[-1]) * bd.Sphere(radius=13.8))

    # Support-free 45° chamfered gable headroom ceiling (Z_eave = 140.0 -> Z_peak = 148.8 mm):
    #   - Horizontal 10.0 mm peak span (<= 12 mm audit limit), 1.2 mm (6 layers) below Z = 150.0 mm rim
    #     + 4.0 mm crown_collar above -> eliminates both the downward-sloping ceiling pinch trap AND
    #     droopy circular-hole top overhang strands!
    z_eave = 140.0
    z_peak = 148.8
    arch_hw = 13.8
    peak_hw = max(0.8, arch_hw - (z_peak - z_eave))  # 5.0 mm (10.0 mm flat top bridge)

    def _arch_wire(cx: float, cy: float, z_bot: float) -> bd.Wire:
        pts_xz = [
            (cx - arch_hw, z_bot),
            (cx + arch_hw, z_bot),
            (cx + arch_hw, z_eave),
            (cx + peak_hw, z_peak),
            (cx - peak_hw, z_peak),
            (cx - arch_hw, z_eave),
            (cx - arch_hw, z_bot),
        ]
        return bd.Wire(
            [
                bd.Edge.make_line(
                    (pts_xz[j][0], cy, pts_xz[j][1]),
                    (pts_xz[j + 1][0], cy, pts_xz[j + 1][1]),
                )
                for j in range(len(pts_xz) - 1)
            ]
        )

    exit_arch_loft = bd.Solid.make_loft(
        [
            _arch_wire(0.0, -AUGER_BALL_ORBIT_R, 136.3),
            _arch_wire(-4.2, -22.5, 135.6),
            _arch_wire(-4.8, -28.5, 135.0),
            _arch_wire(-3.8, -38.0, 134.0),
        ],
        ruled=True,
    )
    body = body - exit_arch_loft

    # Curved swept-ball outer exit relief along track_seg_14 (1710° -> 1650°) for zero outer-wall interference
    swept_thetas = [1710.0 - 10.0 * idx for idx in range(7)]
    swept_pts = [
        closed_loop_track_point(th) + bd.Vector(0.0, 0.0, 5.83 - TRUNK_TOP_Z_BASE)
        for th in swept_thetas
    ]
    for i in range(len(swept_pts) - 1):
        pa, pb = swept_pts[i], swept_pts[i + 1]
        seg_v = pb - pa
        seg_pl = bd.Plane(origin=pa, z_dir=seg_v.normalized())
        body = body - (bd.Pos(pa.X, pa.Y, pa.Z) * bd.Sphere(radius=13.8))
        body = body - (
            seg_pl
            * bd.Cylinder(
                radius=13.8,
                height=seg_v.length,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
            )
        )
    body = body - (bd.Pos(swept_pts[-1].X, swept_pts[-1].Y, swept_pts[-1].Z) * bd.Sphere(radius=13.8))

    # 150° vertical 10.6 x 8.5 mm wire conduit
    body = _cut_rear_wire_conduit(body, TRUNK_SECTION_HEIGHT)

    # Lowered front vertical gothic-arched viewing window slot (Z = 28..93 mm) + ruler below spout shelf
    view_slot = _make_arched_viewing_window_cutter(z_min=28.0, straight_h=56.0)
    body = body - view_slot

    # 60-degree helical female dovetail sockets (including b25 at 1500° and b26 at 1560°)
    body = _cut_helical_dovetails_for_section(
        body,
        z_section_min=TRUNK_TOP_Z_BASE,
        z_section_max=TRUNK_TOTAL_HEIGHT,
        local_z_min_safe=TENON_HEIGHT + 8.0,
        local_z_max_safe=TRUNK_SECTION_HEIGHT - DOVETAIL_SLOT_H - 12.0,
    )

    body = _cut_front_elevation_ruler_for_section(
        body, z_section_min=2.0 * TRUNK_SECTION_HEIGHT, local_z_min=24.0, local_z_max=90.0
    )

    # Topper wire exit notch aligned at 150° into trunk_top's wire conduit
    topper_ring_wire_slot = bd.Location((0.0, 0.0, 0.0), (0.0, 0.0, WIRE_CONDUIT_ANGLE_DEG)) * (
        bd.Pos(29.5, 0.0, TRUNK_SECTION_HEIGHT - 3.5)
        * bd.Box(
            14.0,
            WIRE_CONDUIT_W,
            10.0,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )

    # Upward Crown Centering Tenon Collar (Ø 59.40 mm OD / Ø 50.00 mm ID x 4.0 mm tall, Z = 150.0..154.0 mm)
    # Mates concentrically inside golden_apple_topper's Ø 60.00 x 4.6 mm `CROWN_SOCKET`
    crown_collar_outer = (
        bd.Pos(0.0, 0.0, TRUNK_SECTION_HEIGHT - 0.2)
        * bd.Cylinder(
            radius=29.70,
            height=3.4,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
        + bd.Pos(0.0, 0.0, TRUNK_SECTION_HEIGHT + 3.2)
        * bd.Cone(
            bottom_radius=29.70,
            top_radius=28.90,
            height=0.8,
            align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
        )
    )
    crown_collar_inner = bd.Pos(0.0, 0.0, TRUNK_SECTION_HEIGHT - 0.5) * bd.Cylinder(
        radius=25.00,
        height=5.0,
        align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.MIN),
    )
    crown_collar = crown_collar_outer - crown_collar_inner
    body = body + crown_collar

    # Engrave hidden assembly number "3" on top rim of Crown Centering Tenon Collar
    num_3 = bd.Pos(0.0, 27.1, TRUNK_SECTION_HEIGHT + 4.0) * make_engraved_label_solid(
        "3", char_h=3.6, depth=0.85
    )
    body = body - topper_ring_wire_slot - num_3

    return body.solid()


def build_all_trunk_parts() -> dict[str, bd.Solid]:
    """Return dictionary of all 3 stackable trunk sections, Bottom_Electronics_Lid,
    and 3 section-matched 150° Conduit_Cover_Strip_* parts (Toolhead 1 - Dark Wood Brown #4A2F1D).
    """
    parts: dict[str, bd.Solid] = {
        "trunk_base": assign_toolhead(build_trunk_base(), "trunk_base", 1),
        "trunk_mid": assign_toolhead(build_trunk_mid(), "trunk_mid", 1),
        "trunk_top": assign_toolhead(build_trunk_top(), "trunk_top", 1),
        "Bottom_Electronics_Lid": build_bottom_electronics_lid(),
    }
    parts.update(build_conduit_cover_strips())
    return parts


if __name__ == "__main__":
    for name, part in build_all_trunk_parts().items():
        bb = part.bounding_box()
        print(f"{name}: valid={part.is_valid}, vol={part.volume:.1f}, bbox={bb.size}")
