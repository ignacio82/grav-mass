"""Centralized parametric constants and conical helix equations for the
Grav-Mass Day 'Falling Apple Cascade' modular 3D-printable marble run tree.

Target Printer: Snapmaker U1 (Max build envelope per part: 260 x 260 x 280 mm).
All dimensions are in millimeters (mm) and angles in degrees unless noted.
"""

from __future__ import annotations

import math
import build123d as bd

# ---------------------------------------------------------------------------
# Global Manufacturing Constraints & Sizing (Snapmaker U1)
# ---------------------------------------------------------------------------
MAX_BUILD_X = 260.0
MAX_BUILD_Y = 260.0
MAX_BUILD_Z = 280.0

U1_BED_X = 270.0
U1_BED_Y = 270.0
U1_BED_Z = 270.0
SAFE_PLATE_ZONE = 240.0
MIN_PART_CLEARANCE = 8.0
ORCA_PLATE_STRIDE_X = 324.0
ORCA_PLATE_STRIDE_Y = 324.0

# ---------------------------------------------------------------------------
# Snapmaker U1 4-Toolhead Color & Filament Mapping
# ---------------------------------------------------------------------------
TOOLHEAD_PALETTE: dict[int, dict[str, str]] = {
    1: {
        "name": "Dark Wood Brown",
        "hex": "#4A2F1D",
        "filament_type": "PLA",
        "description": "PLA/PETG Matte Brown (Trunk & Cantilever Brackets)",
    },
    2: {
        "name": "Translucent Emerald Green",
        "hex": "#00A86B",
        "filament_type": "PETG",
        "description": "Translucent Green PETG (Helical Track Segments)",
    },
    3: {
        "name": "Silk Gold / Brass",
        "hex": "#D4AF37",
        "filament_type": "PLA",
        "description": "Silk Gold PLA (Apple Topper, Auger Halves, Jupiter, Saturn)",
    },
    4: {
        "name": "Glossy Crimson Red",
        "hex": "#C41E3A",
        "filament_type": "PLA",
        "description": "Silk Red PLA (Rolling Apple Marbles, Topper Stem/Leaf, Mars, Earth)",
    },
}


def assign_toolhead(part: bd.Solid, label: str, toolhead_id: int) -> bd.Solid:
    """Assign build123d Color, label, and toolhead metadata to a Solid part."""
    spec = TOOLHEAD_PALETTE[toolhead_id]
    part.color = bd.Color(spec["hex"])
    part.label = label
    part.toolhead_id = toolhead_id  # type: ignore[attr-defined]
    part.hex_color = spec["hex"]    # type: ignore[attr-defined]
    return part

# ---------------------------------------------------------------------------
# Core Specified Parametric Constants
# ---------------------------------------------------------------------------
BALL_DIAMETER = 25.0

TRACK_INNER_WIDTH = 34.0
TRACK_INNER_WALL_H = 12.0
TRACK_OUTER_WALL_H = 18.0

LED_CHANNEL_W = 8.4                         # 8.4 mm internal chamber width (fits Ø6.2×3.2 mm B0CCS11V7H WS2812B Pebble LEDs flat)
LED_CHANNEL_THROAT_W = 4.6                  # 4.6 mm snap-in throat opening (passes 3.2 mm pill edge-on; retains 6.2 mm flat)
LED_CHANNEL_D = 6.2                         # 6.2 mm total depth (v=-15.5..-9.3 mm: 0.7 throat + 1.9 45° flare + 3.6 mm bay)

AUGER_BORE_DIA = 41.0
AUGER_OD = 38.0
AUGER_SHAFT_DIA = 9.0
AUGER_PITCH = 46.0
AUGER_BALL_ORBIT_R = 17.5
AUGER_FLUTE_R = 13.3
AUGER_LIFT_ANGLE_DEG = -90.0

HELIX_TOP_R = 60.0
HELIX_BOT_R = 145.0
HELIX_PITCH = 79.0
HELIX_TURNS = 4.5

FIT_TOLERANCE = 0.20

# ---------------------------------------------------------------------------
# Official Bambu Lab CyberBrick Hardware Dimensions & Clearances
# (ZK004 Beginner Kit / ZK003 Ultimate Kit + LA002 N20 Motor)
# ---------------------------------------------------------------------------
SLIP_FIT_CLEARANCE = FIT_TOLERANCE          # 0.20 mm radial (0.40 mm diametrical)
DOVETAIL_CLEARANCE = 0.15                   # 0.15 mm radial clearance on 45-deg dovetails
HEX_COUPLE_CLEARANCE = 0.15                 # 0.15 mm clearance for auger hex joint

# 1. CyberBrick Magnet (CA001 — Nominal Ø 4.0 x 2.0 mm)
CA001_MAGNET_NOMINAL_DIA = 4.00
CA001_MAGNET_NOMINAL_H = 2.00
MAGNET_DIA = 4.25                           # Ø 4.25 mm captive cavity for CA001 4x2 mm magnet
MAGNET_DEPTH = 2.20                         # 2.20 mm height for CA001 4x2 mm magnet
MAGNET_SKIN_THICKNESS = 0.40                # 0.40 mm (2-layer @ 0.20 mm) child-safe enclosing skin

# 2. CyberBrick Machine Screw (AA050 — M2.5 x 6 mm BHCS)
AA050_M25_TAP_DIA = 2.25                    # Ø 2.25 mm self-tapping M2.5 boss hole
AA050_M25_TAP_DEPTH = 6.50                  # 6.50 mm boss hole depth
AA050_M25_THROUGH_DIA = 2.75                # Ø 2.75 mm M2.5 clearance through-hole
AA050_M25_CBORE_DIA = 5.00                  # Ø 5.00 mm button-head counterbore
AA050_SCREW_LENGTH = 6.00

# 3. Receiver Stack (XA004 Receiver Shield + XA003 Core Board) in Trunk_Base
XA004_RECEIVER_BAY_X = 48.0
XA004_RECEIVER_BAY_Y = 36.0
XA004_RECEIVER_BAY_Z = 22.0

# 4. 14500 Li-ion Battery Pack (7.4V 800mAh) & Power Switch (XA007) in Trunk_Base
BATTERY_14500_BAY_X = 54.0
BATTERY_14500_BAY_Y = 31.0
BATTERY_14500_BAY_Z = 16.5

XA007_SWITCH_BAY_X = 22.0
XA007_SWITCH_BAY_Y = 14.0
XA007_SWITCH_BAY_Z = 12.0

# 5. Auger Lift Motor (LA002 N20 150rpm Gear Motor + PG002 9g Servo / LA024 030 Gearbox Adapter)
LA002_N20_POCKET_X = 12.4
LA002_N20_POCKET_Y = 10.4
LA002_N20_POCKET_Z = 26.0

PG002_SERVO_BAY_X = 23.2
PG002_SERVO_BAY_Y = 12.5
PG002_SERVO_BAY_Z = 24.0

# 6. WS2812 LED Hub (XA006) & RGB LED Beads (KB003 — IDC0.8 4PIN)
XA006_HUB_BAY_X = 26.0
XA006_HUB_BAY_Y = 18.0
XA006_HUB_BAY_Z = 8.0

KB003_LED_SOCKET_X = 10.5
KB003_LED_SOCKET_Y = 8.5
KB003_LED_SOCKET_Z = 5.0

# 7. Topper Release Gate Servo (PG001 — 180° 9g Servo with Clutch Protection)
PG001_SERVO_BAY_X = 23.2
PG001_SERVO_BAY_Y = 12.5
PG001_SERVO_BAY_Z = 24.0

# 8. Handheld "Newton's Apple" Wireless Remote (XA005 + XA003 + AAA Battery Case + Controls)
XA005_TX_BAY_X = 48.0
XA005_TX_BAY_Y = 36.0
XA005_TX_BAY_Z = 18.0

AAA_BATTERY_BOX_X = 54.0
AAA_BATTERY_BOX_Y = 38.0
AAA_BATTERY_BOX_Z = 14.0

XA009_JOYSTICK_CUTOUT_DIA = 20.0
XA010_ROCKER_CUTOUT_X = 19.5
XA010_ROCKER_CUTOUT_Y = 13.0
XA008_BUTTON_CUTOUT_DIA = 12.2

STEEL_BALL_DIA = 12.70                      # 1/2-inch (12.7 mm) steel ball bearing weight core
STEEL_BALL_CAVITY_DIA = 13.10               # Ø 13.1 mm internal clearance cavity for steel bearing / AA050 cluster
HEMISPHERE_SNAP_CLEARANCE = 0.15            # 0.15 mm radial snap clearance on split Apple hemispheres

CROWN_SOCKET_DIA = 60.0                     # Topper base centering collar socket over trunk_top crown_collar
CROWN_SOCKET_DEPTH = 4.6                    # 4.6 mm vertical socket engagement (0.6 mm axial margin over 4.0 mm collar)

# ---------------------------------------------------------------------------
# Trunk, Hollow Root Vault, Snap-In Cradles & Connector-Pass-Through Conduit
# ---------------------------------------------------------------------------
BASE_VAULT_RISER_Z = 36.0                   # Integrated +36 mm straight-walled Ø 135 mm electronics vault in trunk_base
TRUNK_NUM_SECTIONS = 3
TRUNK_SECTION_HEIGHT = 150.0                # Standard section height for trunk_mid & trunk_top (unchanged!)
TRUNK_BASE_HEIGHT = TRUNK_SECTION_HEIGHT + BASE_VAULT_RISER_Z  # 186.0 mm (+ 15 mm tenon = 201.0 mm)
TRUNK_MID_Z_BASE = TRUNK_BASE_HEIGHT                           # 186.0 mm
TRUNK_TOP_Z_BASE = TRUNK_BASE_HEIGHT + TRUNK_SECTION_HEIGHT    # 336.0 mm
TRUNK_TOTAL_HEIGHT = TRUNK_BASE_HEIGHT + 2.0 * TRUNK_SECTION_HEIGHT  # 486.0 mm total vertical trunk height
TRUNK_OUTER_DIA = 68.0
TRUNK_OUTER_R = TRUNK_OUTER_DIA / 2.0       # 34.0 mm outer radius (houses Ø41 bore + Ø26.6 ball lift flute)
TRUNK_BASE_FLANGE_DIA = 185.0               # Ø 185.0 mm diagonal root-tip footprint (150x150 mm cardinal AABB)
TRUNK_BASE_FLANGE_R = TRUNK_BASE_FLANGE_DIA / 2.0
TRUNK_FLARE_HEIGHT = 50.0 + BASE_VAULT_RISER_Z

ROOT_VAULT_CLEAR_DIA = 135.0                # Ø 135.0 mm internal clear electronics vault diameter
ROOT_VAULT_CLEAR_R = ROOT_VAULT_CLEAR_DIA / 2.0
ROOT_VAULT_STRAIGHT_H = 12.0 + BASE_VAULT_RISER_Z  # 48.0 mm tall straight-walled Ø 135 mm lower vault
ROOT_VAULT_CLEAR_H = 50.0 + BASE_VAULT_RISER_Z     # 86.0 mm total vaulted height beneath bulkhead
ROOT_VAULT_MIN_SLACK_VOL_MM3 = 500_000.0    # >= 500,000 mm³ (500 cm³) unobstructed Cable & Fuse Vault Volume
MOTOR_SHROUD_OD = 28.0                      # Ø 28.0 mm protective cylindrical shroud around motor & clutch

ATOM_LITE_CRADLE_X = 24.5                   # 24.5 x 24.5 x 10.6 mm M5Stack ATOM Lite (C008) snap-in cradle
ATOM_LITE_CRADLE_Y = 24.5
ATOM_LITE_CRADLE_Z = 10.6
ATOM_LITE_FRONT_CLEARANCE_MM = 30.0         # >= 30.0 mm straight unobstructed cable clearance in front of Grove/pins
BOARD_BAY_MIN_SPACING_MM = 18.0             # >= 18.0 mm spacing between IA005 PDB, MOSFET driver & motor shroud

UCTRONICS_BUCK_BAY_X = 64.2                 # UCTRONICS B07XXWQ49N (U6223, 63.0 x 27.0 x 10.0 mm) 5V 5A buck bay
UCTRONICS_BUCK_BAY_Y = 28.2
UCTRONICS_BUCK_BAY_Z = 12.0

WAGO_221_BAY_X = 19.8                       # WAGO 221-415 (30.0 x 18.6 x 8.4 mm) dual-stack lever-nut bay
WAGO_221_BAY_Y = 31.2
WAGO_221_BAY_Z = 18.0

IA005_PDB_BAY_X = 10.6                      # Legacy Bambu IA005 4-Ch PDB bay (10.6 x 53.6 x 10.6 mm)
IA005_PDB_BAY_Y = 53.6
IA005_PDB_BAY_Z = 10.6

DUAL_MOSFET_BAY_X = 24.0                    # Legacy Dual-Channel MOSFET bay (24.0 x 18.0 x 12.0 mm)
DUAL_MOSFET_BAY_Y = 18.0
DUAL_MOSFET_BAY_Z = 12.0

DC_BARREL_JACK_BORE_DIA = 11.4              # Ø 11.40 mm clearance bore for M11x0.75 (DC-099 5.5x2.1mm 12V panel jack)
DC_BARREL_JACK_Z_CENTER = 11.5              # Z = 11.5 mm center height on rear (-X) root flange of trunk_base (clears Z = 2.8 mm tray)

TENON_HEIGHT = 15.0                         # 15 mm interlocking male/female joint height
TENON_NOMINAL_R = 27.5                      # Nominal coupling interface radius (between R_bore=20.5 and R_out=34.0)
TENON_KEY_FLAT_DEPTH = 2.0                  # 2 mm keyed flat to prevent axial twisting

WIRE_CONDUIT_ANGLE_DEG = 150.0              # Relocated to 150° (midway between 120° and 180° bracket columns)
WIRE_CONDUIT_W = 10.6                       # 10.6 mm wide x 8.5 mm deep connector-pass-through trunk conduit
WIRE_CONDUIT_D = 8.5                        # Fits JST-SM (SM2.54-3P) / SH1.0 / PH2.0 plugs without bracket collisions
CONDUIT_STRIP_LEN_BASE = 100.0              # Section-matched cover strip for trunk_base (Z = 50..150 mm)
CONDUIT_STRIP_LEN_MID = 144.0               # Section-matched cover strip for trunk_mid (Z = 3..147 mm)
CONDUIT_STRIP_LEN_TOP = 144.0               # Section-matched cover strip for trunk_top (Z = 3..147 mm)

# Upright Bottom_Electronics_Lid tray parameters (seated flush in Ø 135.0 x 3.0 mm vault rabbet)
BOTTOM_TRAY_OUTER_DIA = 134.6               # 0.20 mm radial clearance inside Ø 135.0 mm rabbet
BOTTOM_TRAY_RABBET_DIA = 135.0
BOTTOM_TRAY_THICK = 2.80
BOTTOM_TRAY_TAB_COORDS: tuple[tuple[float, float], ...] = tuple(
    (71.0 * math.cos(math.radians(a)), 71.0 * math.sin(math.radians(a)))
    for a in (45.0, 135.0, 225.0, 315.0)
)

# Dovetail keyhole socket parameters (45-deg overhang, downward tapered + drop-in entry window)
DOVETAIL_RADIAL_DEPTH = 4.5                 # Radial depth into trunk wall (R=34.0 down to R=29.5)
DOVETAIL_NECK_W_TOP = 7.0                   # Entry neck width at top of active dovetail seat
DOVETAIL_BASE_W_TOP = DOVETAIL_NECK_W_TOP + 2.0 * DOVETAIL_RADIAL_DEPTH  # 16.0 mm (45-deg walls)
DOVETAIL_TAPER_W = 0.8                      # Downward width taper over slot height for wedge lock
DOVETAIL_SLOT_H = 18.0                      # Active vertical engagement height of dovetail seat
DOVETAIL_ENTRY_W = 16.20                    # Upper keyhole entry window width (tenon base 15.40 + 0.80 mm)
DOVETAIL_ENTRY_DEPTH = 4.85                 # Entry window radial depth (tenon depth 4.35 + 0.50 mm; leaves 1.65 mm wall at seams)
DOVETAIL_ENTRY_H = 18.60                    # Straight vertical entry window height above dovetail (17.75 tenon + 0.85 mm)
DOVETAIL_ENTRY_PEAK_W = 1.60                # 45-deg gable roof apex width above entry window (no bridge > 8 mm)
DOVETAIL_DETENT_Y_HALF = 3.44               # 45-deg anti-lift neck friction bump half-width (< 3.50 mm socket neck)
DOVETAIL_ANGULAR_STEP_DEG = 60.0            # 60-deg increments along helical slope (6 per turn)
BRACKET_STATION_COUNT = 26                  # 26 stations (60°..1560°) supporting every turn including upper feeder

# ---------------------------------------------------------------------------
# Auger Parameters
# ---------------------------------------------------------------------------
AUGER_FLIGHT_THICKNESS = 2.4
AUGER_HALF_HEIGHT = 198.0                   # Upper half height (unchanged! Z = 271.32..469.32 mm)
AUGER_LOWER_EXTRA_BOTTOM = 10.0             # Lowered 10.0 mm into integrated vault tower so full-OD blade starts below intake
AUGER_LOWER_HEIGHT = AUGER_HALF_HEIGHT + AUGER_LOWER_EXTRA_BOTTOM  # 208.0 mm (phase-matched to unchanged auger_upper!)
MOTOR_CLUTCH_Z_BASE = BASE_VAULT_RISER_Z + 26.20 - AUGER_LOWER_EXTRA_BOTTOM  # 52.20 mm (N20 pocket Z = 27.20..52.20 mm)
AUGER_THRUST_SHELF_Z = BASE_VAULT_RISER_Z + 37.20 - AUGER_LOWER_EXTRA_BOTTOM  # 63.20 mm
AUGER_LOWER_Z_BASE = AUGER_THRUST_SHELF_Z + 0.02                               # 63.22 mm (top lands at Z = 271.22 mm)
AUGER_UPPER_Z_BASE = AUGER_LOWER_Z_BASE + AUGER_LOWER_HEIGHT + 0.10            # 271.32 mm
AUGER_HEX_ACROSS_FLATS = 5.0
AUGER_HEX_HEIGHT = 10.0
N20_DSHAFT_DIA = 3.0
N20_DSHAFT_FLAT = 0.5

# ---------------------------------------------------------------------------
# Track Cross-Section & Segmentation Parameters
# ---------------------------------------------------------------------------
TRACK_TROUGH_R = 16.0
TRACK_SHOULDER_INNER_X = 13.0               # Flat shoulders from |u|=13.0 to |u|=17.0 mm
TRACK_HALF_INNER_W = TRACK_INNER_WIDTH / 2.0  # 17.0 mm
TRACK_INNER_WALL_THICK = 3.0                # Inner wall u in [-20.0, -17.0]
TRACK_OUTER_WALL_THICK = 3.6                # Outer wall u in [+17.0, +20.6] (houses 2.2 mm magnet pocket)
TRACK_OUTER_LIP_INSET = 1.0                 # 1.0 mm inward-angled retention lip
TRACK_BASE_Y = -15.5                        # Bottom datum face of track profile (clears deepened 6.2 mm LED channel)
DOVETAIL_SLOT_Z_OFFSET = TRACK_BASE_Y - DOVETAIL_SLOT_H  # -33.5 mm exact slot base relative to helix_z(theta)

TRACK_SEGMENT_ARC_DEG = 120.0               # 120-deg arc segments (3 per full rotation)
TRACK_SEAM_MODE = "BRACKET_STEPPED_LAP"     # Bracket-aligned -Z stepped shoulder lap seams at 60° stations
TRACK_LAP_ARC_DEG = 8.0                     # 8.0° circumferential overlap arc across |u| >= 5.5 mm shoulders
TRACK_LAP_WALL_MIN = 3.2                    # Minimum 3.2 mm vertical stepped half-lap flange thickness
CLICK_RIB_PROTRUSION_MM = 0.50              # Printable 0.50 mm inward timing-gate ridge (> 0.42 mm line width)

BRACKET_PEG_DIA = 4.0                       # Nominal twin alignment peg diameter on bracket top
BRACKET_PEG_SPACING_U = 10.6                # Pegs at u = -10.6 and +10.6 mm (straddling 8.4 mm LED bay)
BRACKET_PEG_HEIGHT = 4.5
BRACKET_EYELET_DIA = 2.5                    # 2.5 mm acoustic bell/chime hanging hole

# Explicit Planet Pedestal Balcony Anchor Azimuths (segments 14, 12, 10, 8, 6, 5, 3, 1 -> Planets 1..8)
# Pinned clear of all 6 timing gates (1605°, 1350°, 990°, 630°, 270°, 15°) and segment seam stations.
PLANET_ANCHOR_DEGS: tuple[float, ...] = (1590.0, 1320.0, 1080.0, 840.0, 600.0, 480.0, 240.0, -15.0)

# ---------------------------------------------------------------------------
# Conical Helix Equations
# ---------------------------------------------------------------------------
HELIX_TOTAL_DEG = HELIX_TURNS * 360.0       # 1620.0 degrees
HELIX_TOTAL_HEIGHT = HELIX_TURNS * HELIX_PITCH  # 355.5 mm
HELIX_Z_START = 62.5 + BASE_VAULT_RISER_Z   # 98.5 mm bottom track height at theta=0° (Z_rel = 62.5 mm)
HELIX_Z_END = HELIX_Z_START + HELIX_TOTAL_HEIGHT  # 454.0 mm at theta=1620° (below Z=486 topper rim)

# Closed-loop spiral extensions:
#   - Bottom Return Collector & Tangential +X Intake Chute:
#       theta = 14.0° (X=140.0, Y=34.9, Z_rel=65.57) -> C1 cubic Hermite curve -> straight phi=20.0°
#       tangential +X entry at RETURN_CHUTE_END_DEG (-50.0°, trunk mouth (22.38, -25.65)) into
#       (0.0, -17.5, Z_ball=90.50 mm / Z_floor=78.00 mm), leaving the -Y & -X flute walls 100% solid!
#   - Topper-to-Track Enclosed Catch Basin:
#       theta = 1710.0° (-Y, R=47.0, Z_rel=425.0) -> 1620.0° (-X, R=60, Z_rel=418.0)
RETURN_CHUTE_END_DEG = -50.0
RETURN_CHUTE_APPROACH_PHI_DEG = 20.0
RETURN_CHUTE_STRAIGHT_JOIN_S = 39.82        # 23.82 mm to R=34 trunk wall + 16.0 mm straight lead-in
RETURN_CHUTE_TRUNK_MOUTH_S = 23.82          # Exact intersection distance from (0, -17.5) to R=34.0 mm trunk wall
RETURN_CHUTE_FLUTE_BALL_Z = BASE_VAULT_RISER_Z + 54.50  # 90.50 mm ball center at (0, -17.5) -> floor Z=78.00 mm
RETURN_CHUTE_FLUTE_TRACK_Z = RETURN_CHUTE_FLUTE_BALL_Z - 5.8274  # 84.6726 mm track datum at flute center
RETURN_CHUTE_CHUTE_SLOPE_DEG = 6.5          # 6.5° steep downhill straight feed kick into auger flute
RETURN_CHUTE_END_R = 34.0                   # Trunk exit radius at tangential mouth (22.38, -25.65)
RETURN_CHUTE_DROP_Z = 14.0

TOP_FEEDER_START_DEG = 1710.0
TOP_FEEDER_START_R = 47.0
TOP_FEEDER_RISE_Z = 7.0


def helix_fraction(theta_deg: float) -> float:
    """Return normalized parameter u in [0, 1] along the 4.5-turn helix."""
    return float(theta_deg) / HELIX_TOTAL_DEG


def helix_radius(theta_deg: float) -> float:
    """Conical helix centerline radius R(theta) tapering from HELIX_BOT_R to HELIX_TOP_R."""
    u = helix_fraction(theta_deg)
    return HELIX_BOT_R + (HELIX_TOP_R - HELIX_BOT_R) * u


def helix_z(theta_deg: float) -> float:
    """Conical helix elevation Z(theta) rising at HELIX_PITCH per 360 degrees."""
    return HELIX_Z_START + HELIX_PITCH * (float(theta_deg) / 360.0)


def helix_point(theta_deg: float) -> bd.Vector:
    """3D centerline point on the conical helix at angle theta_deg."""
    r = helix_radius(theta_deg)
    rad = math.radians(theta_deg)
    return bd.Vector(r * math.cos(rad), r * math.sin(rad), helix_z(theta_deg))


def helix_tangent(theta_deg: float) -> bd.Vector:
    """Unit tangent vector along increasing theta_deg of the conical helix."""
    rad = math.radians(theta_deg)
    r = helix_radius(theta_deg)
    dr_dtheta = (HELIX_TOP_R - HELIX_BOT_R) / math.radians(HELIX_TOTAL_DEG)
    dz_dtheta = HELIX_PITCH / (2.0 * math.pi)
    dx = dr_dtheta * math.cos(rad) - r * math.sin(rad)
    dy = dr_dtheta * math.sin(rad) + r * math.cos(rad)
    dz = dz_dtheta
    return bd.Vector(dx, dy, dz).normalized()


def helix_section_plane(theta_deg: float, scarf_tilt_deg: float = 0.0) -> bd.Plane:
    """Return a local coordinate plane at theta_deg on the conical helix.

    Local X (u): radially outward from the trunk axis.
    Local Y (v): vertical (+Z), optionally tilted forward along the tangent by
                 scarf_tilt_deg to form the 15-degree angled scarf/lap joint.
    Local Z (w): orthogonal to X and Y along the helix progression direction.
    """
    pt = helix_point(theta_deg)
    rad = math.radians(theta_deg)
    r_dir = bd.Vector(math.cos(rad), math.sin(rad), 0.0)
    t_dir = bd.Vector(-math.sin(rad), math.cos(rad), 0.0)
    z_dir = bd.Vector(0.0, 0.0, 1.0)
    tilt_rad = math.radians(scarf_tilt_deg)
    y_dir = (z_dir * math.cos(tilt_rad) + t_dir * math.sin(tilt_rad)).normalized()
    z_norm = r_dir.cross(y_dir).normalized()
    return bd.Plane(origin=pt, x_dir=r_dir, z_dir=z_norm)


def _bottom_return_curve_xy_and_z(theta_deg: float) -> tuple[float, float, float]:
    """Evaluate C1-smooth cubic Hermite bottom return curve + straight tangential +X entry
    for `theta_deg < 14.0°` down to `RETURN_CHUTE_END_DEG = -50.0°` (and linear extrapolation
    past `-50.0°` directly into the vertical flute center `(0.0, -17.5)` along `phi = 20.0°`).

    Parametric mapping:
      - `theta in [14.0°, -40.0°]` (`u in [0.0, 1.0]`): C1 cubic Hermite from `helix_point(14.0°)`
        with downhill tangent `m0 = 150.0` to `P1` (at `s = 39.82 mm` from `(0, -17.5)` along `phi=20°`)
        with tangent `m1 = 170.0` (`arc_len = 148.1 mm`, `min_Rcurv = 45.7 mm`, continuous `>= 5.0°` drop).
      - `theta in [-40.0°, -50.0°]` (and `< -50.0°`): Straight tangential `+X` approach along `phi = 20.0°`
        from `s = 39.82 mm` through trunk mouth `s = 23.82 mm` (`theta = -50.0°`) into `(0, -17.5)`
        at `6.5°` downhill slope (`Z_ball_center = 90.50 mm` / `Z_floor = 78.00 mm`).
    """
    t_bot_start = 14.0
    t_join_deg = -40.0
    phi = math.radians(RETURN_CHUTE_APPROACH_PHI_DEG)
    c_phi, s_phi = math.cos(phi), math.sin(phi)
    tan_chute = math.tan(math.radians(RETURN_CHUTE_CHUTE_SLOPE_DEG))

    # Straight section endpoints in XY and Z (track datum Z = ball_center_Z - 5.8274)
    s_join = RETURN_CHUTE_STRAIGHT_JOIN_S  # 39.82 mm
    s_mouth = RETURN_CHUTE_TRUNK_MOUTH_S   # 23.82 mm
    p1_x = s_join * c_phi
    p1_y = -AUGER_BALL_ORBIT_R - s_join * s_phi
    z_flute = RETURN_CHUTE_FLUTE_TRACK_Z   # 84.6726 mm (Z_rel = 48.6726 mm)
    z_p1 = z_flute + s_join * tan_chute    # 89.208 mm (Z_rel = 53.208 mm)

    if theta_deg <= t_join_deg:
        # Linear straight tangential +X entry along phi = 20°:
        # theta = -40° -> s = 39.82 mm; theta = -50° -> s = 23.82 mm (1.60 mm/deg); theta = -64.89° -> s = 0
        s = s_join - (t_join_deg - theta_deg) * ((s_join - s_mouth) / (t_join_deg - RETURN_CHUTE_END_DEG))
        x = s * c_phi
        y = -AUGER_BALL_ORBIT_R - s * s_phi
        z = z_flute + s * tan_chute
        return x, y, z

    # Cubic Hermite on u in [0, 1] for theta in [14.0°, -40.0°]
    u = max(0.0, min(1.0, (t_bot_start - theta_deg) / (t_bot_start - t_join_deg)))
    p0 = helix_point(t_bot_start)
    t0_up = helix_tangent(t_bot_start)
    t0_xy_len = math.hypot(t0_up.X, t0_up.Y)
    t0x = -t0_up.X / t0_xy_len
    t0y = -t0_up.Y / t0_xy_len
    t1x = -c_phi
    t1y = s_phi

    m0 = 150.0
    m1 = 170.0
    u2 = u * u
    u3 = u2 * u
    h00 = 2.0 * u3 - 3.0 * u2 + 1.0
    h10 = u3 - 2.0 * u2 + u
    h01 = -2.0 * u3 + 3.0 * u2
    h11 = u3 - u2
    x = h00 * p0.X + h10 * (m0 * t0x) + h01 * p1_x + h11 * (m1 * t1x)
    y = h00 * p0.Y + h10 * (m0 * t0y) + h01 * p1_y + h11 * (m1 * t1y)

    # Arc-length-matched smooth Z drop from p0.Z (101.57) down to z_p1 (89.21) -> >= 4.59° everywhere!
    z_start = p0.Z
    w_z = u - 0.09 * u * (1.0 - u) + 0.07 * u * (1.0 - u) * (1.0 - 2.0 * u)
    z = z_start - (z_start - z_p1) * w_z
    return x, y, z


def closed_loop_track_point(theta_deg: float) -> bd.Vector:
    """Return 3D centerline point along the complete closed-loop track path:
      - theta in [RETURN_CHUTE_END_DEG, 14.0): C1-smooth cubic Hermite return & tangential +X entry
        entering trunk_base at phi = 20.0° (leaving the front -Y & left -X flute walls 100% solid!).
      - theta in [14.0, HELIX_TOTAL_DEG]: Continuous analytical conical helix.
      - theta in (HELIX_TOTAL_DEG, TOP_FEEDER_START_DEG]: Top inward spiral catch basin from the
        trunk_top -Y discharge spout at 1710° (R = 47.0 mm) down to 1620° (R = 60.0 mm).
    """
    t_bot_start = 14.0
    if theta_deg < t_bot_start:
        x, y, z = _bottom_return_curve_xy_and_z(theta_deg)
        return bd.Vector(x, y, z)
    if theta_deg > HELIX_TOTAL_DEG:
        span = TOP_FEEDER_START_DEG - HELIX_TOTAL_DEG
        w = max(0.0, min(1.0, (theta_deg - HELIX_TOTAL_DEG) / span))
        s = w * w * (3.0 - 2.0 * w)
        r = (
            HELIX_TOP_R
            + (HELIX_TOP_R - HELIX_BOT_R)
            * ((theta_deg - HELIX_TOTAL_DEG) / HELIX_TOTAL_DEG)
            * (1.0 - s)
            - (HELIX_TOP_R - TOP_FEEDER_START_R) * s
        )
        z = HELIX_Z_END + TOP_FEEDER_RISE_Z * w
        rad = math.radians(theta_deg)
        return bd.Vector(r * math.cos(rad), r * math.sin(rad), z)
    return helix_point(theta_deg)


def closed_loop_section_plane(theta_deg: float, scarf_tilt_deg: float = 0.0) -> bd.Plane:
    """Return a local cross-section plane along the closed-loop track path."""
    pt = closed_loop_track_point(theta_deg)
    rad = math.radians(theta_deg)
    r_dir = bd.Vector(math.cos(rad), math.sin(rad), 0.0)
    t_dir = bd.Vector(-math.sin(rad), math.cos(rad), 0.0)
    t_bot_start = 14.0
    if theta_deg < t_bot_start or theta_deg > HELIX_TOTAL_DEG:
        eps = 0.20
        p_prev = closed_loop_track_point(theta_deg - eps)
        p_next = closed_loop_track_point(theta_deg + eps)
        tan_xy = bd.Vector(p_next.X - p_prev.X, p_next.Y - p_prev.Y, 0.0)
        if tan_xy.length > 1e-6:
            t_curve = tan_xy.normalized()
            if theta_deg < t_bot_start:
                # Smoothly ramp blend from 0 at 14.0° to 1.0 over 4° so trough stays strictly perpendicular
                # to the tangential +X curve all the way into the trunk mouth!
                blend = min(1.0, max(0.0, (t_bot_start - theta_deg) / 4.0))
            else:
                w = max(0.0, min(1.0, (theta_deg - HELIX_TOTAL_DEG) / (TOP_FEEDER_START_DEG - HELIX_TOTAL_DEG)))
                blend = math.sin(math.pi * w)
            t_dir = (t_dir * (1.0 - blend) + t_curve * blend).normalized()
            r_dir = bd.Vector(t_dir.Y, -t_dir.X, 0.0).normalized()
    z_dir = bd.Vector(0.0, 0.0, 1.0)
    tilt_rad = math.radians(scarf_tilt_deg)
    y_dir = (z_dir * math.cos(tilt_rad) + t_dir * math.sin(tilt_rad)).normalized()
    z_norm = r_dir.cross(y_dir).normalized()
    return bd.Plane(origin=pt, x_dir=r_dir, z_dir=z_norm)


def make_engraved_label_solid(
    text: str,
    char_h: float = 4.0,
    depth: float = 0.75,
    stroke_w: float | None = None,
) -> bd.Shape:
    """Build a manifold 3D rectilinear 7-segment / block-stroke cutter for hidden assembly
    numbers and letters ('0'-'9', 'A', 'B').

    Centered at (X=0, Y=0, Z=0) with total Z thickness `2.0 * depth` (`Z in [-depth, +depth]`)
    so placing the cutter on a planar surface (`Z_local = 0`) cleanly debosses `depth` into the
    solid while extending `depth` into air (eliminating coplanar boolean faces).
    """
    t = stroke_w if stroke_w is not None else max(0.65, 0.22 * char_h)
    w = 0.64 * char_h
    h = char_h
    hz = 2.0 * depth
    pitch_x = w + 0.30 * char_h

    # Segment map in local character coordinates (dx, dy, bw, bh)
    qh = 0.25 * (h - t)
    vh = 0.50 * (h - t) + t
    seg_defs = {
        "TOP": (0.0, 0.5 * (h - t), w, t),
        "MID": (0.0, 0.0, w, t),
        "BOT": (0.0, -0.5 * (h - t), w, t),
        "TL": (-0.5 * (w - t), qh, t, vh),
        "TR": (0.5 * (w - t), qh, t, vh),
        "BL": (-0.5 * (w - t), -qh, t, vh),
        "BR": (0.5 * (w - t), -qh, t, vh),
        "CV": (0.0, 0.0, t, h),
        "C1_TOP": (-0.18 * w, 0.5 * (h - t), 0.36 * w + t, t),
        "B_TOP": (-0.08 * w, 0.5 * (h - t), 0.84 * w, t),
        "B_TR": (0.34 * (w - t), qh, t, vh),
        "G_IN": (0.22 * w, 0.0, 0.56 * w, t),
    }
    char_map = {
        "0": ("TOP", "BOT", "TL", "TR", "BL", "BR"),
        "1": ("CV", "BOT", "C1_TOP"),
        "2": ("TOP", "TR", "MID", "BL", "BOT"),
        "3": ("TOP", "TR", "MID", "BR", "BOT"),
        "4": ("TL", "MID", "TR", "BR"),
        "5": ("TOP", "TL", "MID", "BR", "BOT"),
        "6": ("TOP", "TL", "MID", "BL", "BR", "BOT"),
        "7": ("TOP", "TR", "BR"),
        "8": ("TOP", "MID", "BOT", "TL", "TR", "BL", "BR"),
        "9": ("TOP", "TL", "TR", "MID", "BR", "BOT"),
        "A": ("TOP", "TL", "TR", "MID", "BL", "BR"),
        "B": ("B_TOP", "MID", "BOT", "TL", "BL", "B_TR", "BR"),
        "G": ("TOP", "TL", "BL", "BOT", "BR", "G_IN"),
        "S": ("TOP", "TL", "MID", "BR", "BOT"),
    }

    chars = [c for c in text.upper() if c in char_map]
    if not chars:
        chars = ["1"]

    n_c = len(chars)
    x_start = -0.5 * (n_c - 1) * pitch_x
    shape_accum: bd.Shape | None = None

    for idx, ch in enumerate(chars):
        cx = x_start + idx * pitch_x
        ch_solid: bd.Shape | None = None
        for s_key in char_map[ch]:
            dx, dy, bw, bh = seg_defs[s_key]
            box = bd.Pos(cx + dx, dy, 0.0) * bd.Box(
                bw,
                bh,
                hz,
                align=(bd.Align.CENTER, bd.Align.CENTER, bd.Align.CENTER),
            )
            ch_solid = box if ch_solid is None else (ch_solid + box)
        if ch_solid is not None:
            shape_accum = ch_solid if shape_accum is None else (shape_accum + ch_solid)

    assert shape_accum is not None
    return shape_accum


# ---------------------------------------------------------------------------
# Galileo-Newton Gravity Chronometer Constants & Exact Arc-Length Equations
# ---------------------------------------------------------------------------
GRAVITY_STANDARD_MPS2 = 9.80665

# 6 Timing Gates (G0..G5) along the conical helix:
#   - G0 (1605°): Top Start Gate right below the top feeder curve
#   - G1 (1350°), G2 (990°), G3 (630°), G4 (270°): Front -Y Spine Gates (1.00 turn / 79.0 mm apart)
#   - G5 (15°)  : Bottom Finish Gate right above the 0° bottom return ramp
TIMING_GATE_ANGLES_DEG: tuple[float, ...] = (1605.0, 1350.0, 990.0, 630.0, 270.0, 15.0)


def _helix_arc_antideriv(r_val: float) -> float:
    """Closed-form antiderivative F(R) = 0.5 * (R*sqrt(R^2 + c^2) + c^2*ln(R + sqrt(R^2 + c^2)))."""
    dr_dtheta = (HELIX_TOP_R - HELIX_BOT_R) / math.radians(HELIX_TOTAL_DEG)
    dz_dtheta = HELIX_PITCH / (2.0 * math.pi)
    c2 = dr_dtheta * dr_dtheta + dz_dtheta * dz_dtheta
    sq = math.sqrt(r_val * r_val + c2)
    return 0.5 * (r_val * sq + c2 * math.log(r_val + sq))


def helix_arc_length_from_top(theta_deg: float) -> float:
    """Return exact 3D spiral arc length s (in mm) along the conical helix from
    theta = 1620.0° (top of main helix) down to `theta_deg` in [0.0, 1620.0].
    """
    theta_clamped = max(0.0, min(HELIX_TOTAL_DEG, float(theta_deg)))
    r_cur = helix_radius(theta_clamped)
    dr_dtheta_abs = abs((HELIX_TOP_R - HELIX_BOT_R) / math.radians(HELIX_TOTAL_DEG))
    return (_helix_arc_antideriv(r_cur) - _helix_arc_antideriv(HELIX_TOP_R)) / dr_dtheta_abs


def theta_for_helix_arc_length(s_from_top_mm: float) -> float:
    """Invert `helix_arc_length_from_top` via Newton-Raphson to find exact `theta_deg`
    at rolled distance `s_from_top_mm` (in mm) from theta = 1620.0°.
    """
    s_max = helix_arc_length_from_top(0.0)
    target = max(0.0, min(s_max, float(s_from_top_mm)))
    # Linear initial guess
    theta = HELIX_TOTAL_DEG * (1.0 - target / s_max)
    dr_dtheta = (HELIX_TOP_R - HELIX_BOT_R) / math.radians(HELIX_TOTAL_DEG)
    dz_dtheta = HELIX_PITCH / (2.0 * math.pi)
    c2 = dr_dtheta * dr_dtheta + dz_dtheta * dz_dtheta
    for _ in range(8):
        err = helix_arc_length_from_top(theta) - target
        r_cur = helix_radius(theta)
        ds_ddeg = -math.sqrt(r_cur * r_cur + c2) * (math.pi / 180.0)
        theta -= err / ds_ddeg
        theta = max(0.0, min(HELIX_TOTAL_DEG, theta))
    return theta




