"""
Neptune 4 Plus -> light CNC conversion parts (CadQuery).
Run:  pip install cadquery && python cnc_parts.py
All dimensions in mm. Edit the PARAMETERS block, then re-run to regenerate STLs.
Coordinate convention for the spindle mount: X = printer X axis, Z = up,
Y = toward the front of the printer (away from the carriage).
"""
import cadquery as cq
import os

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "stl")
os.makedirs(OUT, exist_ok=True)

# ---------------- PARAMETERS ----------------
# 775 motor
MOTOR_D        = 42.0   # bare can diameter (band removed)
BORE_CLEAR     = 0.35   # added to diameter; clamp closes the gap
# Carriage plate
PLATE_W        = 86.0   # X width (fits both clamp versions)
PLATE_H        = 62.0   # Z height
PLATE_T        = 7.0    # thickness
# Carriage interface (measured by Dal, rough): the bare X carriage has three
# 7.5 mm tall unthreaded standoffs. A and B sit side by side at the top,
# 15 mm apart; C sits below, centred, 27.3 mm from both A and B.
# M3x16 screws go in from BEHIND the carriage, through each standoff and
# this plate, into M3 nuts recessed in the plate's front face.
STANDOFF_AB    = 15.0
STANDOFF_AC    = 27.3
STANDOFF_C_Z   = 17.0   # height of standoff C above the plate bottom
HOLE_SLOP      = 1.5    # each hole is a slot this long (each way) for measuring error
SLOT_W         = 3.5    # M3 clearance
# Clamp block
CLAMP_H        = 42.0   # Z height of clamp (keep below motor rear vent slots)
WALL           = 6.0    # wall around motor
SPLIT_GAP      = 2.0
PINCH_BOLT_D   = 4.4    # M4 clearance
PINCH_NUT_AF   = 7.2    # M4 nut across flats (+clearance)
BLOCK_BOLT_D   = 4.4    # M4 block-to-plate bolts
STANDOFF       = 4.0    # gap between plate front and motor body
# Bed C-clamp
BED_GRIP       = 24.0   # opening: bed plate + spoilboard thickness + margin
CCLAMP_W       = 20.0
# Toe clamp
TOE_LEN        = 70.0
# --------------------------------------------

def save(shape, name):
    path = os.path.join(OUT, name)
    cq.exporters.export(shape, path, tolerance=0.02, angularTolerance=0.1)
    print("wrote", path)

R = (MOTOR_D + BORE_CLEAR) / 2
OUT_R = R + WALL
AXIS_Y = STANDOFF + R  # motor axis distance from block back face
BLOCK_BOLT_X = 34.2  # wing bolt positions (+/-); fixed so one plate fits the 42 and 44 mm clamps
WING_W = 2 * (BLOCK_BOLT_X + 7)
WING_T = 10.0
BLOCK_BOLT_Z = (8.0, CLAMP_H - 8.0)
BLOCK_Z0 = 0.0  # clamp block bottom flush with plate bottom (short lever arm)


def carriage_plate(pair_on_top=True):
    p = (cq.Workplane("XZ").rect(PLATE_W, PLATE_H, centered=(True, False)).extrude(-PLATE_T)
         .edges("|Y").fillet(3))
    # plate occupies y in [0, PLATE_T]; front face y=PLATE_T faces the block
    # three standoff holes: A/B slots run sideways, C slot runs vertically,
    # so small errors in the measured triangle still line up
    h = (STANDOFF_AC ** 2 - (STANDOFF_AB / 2) ** 2) ** 0.5
    z_low, z_high = STANDOFF_C_Z, STANDOFF_C_Z + h
    z_pair, z_c = (z_high, z_low) if pair_on_top else (z_low, z_high)
    holes = [(-STANDOFF_AB / 2, z_pair, 0), (STANDOFF_AB / 2, z_pair, 0), (0, z_c, 90)]
    for x, z, ang in holes:
        slot = (cq.Workplane("XZ").center(x, z).slot2D(2 * HOLE_SLOP + SLOT_W, SLOT_W, ang)
                .extrude(-PLATE_T))
        nut_slot = (cq.Workplane("XZ", origin=(0, PLATE_T, 0)).center(x, z)
                    .slot2D(2 * HOLE_SLOP + 6.4, 5.8, ang).extrude(2.8))
        p = p.cut(slot).cut(nut_slot)
    # block bolt holes with hex nut pockets on the back face (y=0)
    for sx in (-1, 1):
        for bz in BLOCK_BOLT_Z:
            x, z = sx * BLOCK_BOLT_X, BLOCK_Z0 + bz
            hole = cq.Workplane("XZ").center(x, z).circle(BLOCK_BOLT_D / 2).extrude(-PLATE_T)
            nut = cq.Workplane("XZ").center(x, z).polygon(6, PINCH_NUT_AF / 0.866).extrude(-3.4)
            p = p.cut(hole).cut(nut)
    return p


def clamp_block(motor_d=MOTOR_D):
    R = (motor_d + BORE_CLEAR) / 2
    OUT_R = R + WALL
    AXIS_Y = STANDOFF + R
    # built with bore axis along Z, base at z=0 -> prints upright, no supports
    blk = (cq.Workplane("XY").center(0, AXIS_Y).circle(OUT_R).extrude(CLAMP_H))
    wing = cq.Workplane("XY").center(0, WING_T / 2).rect(WING_W, WING_T).extrude(CLAMP_H)
    web = cq.Workplane("XY").center(0, AXIS_Y / 2).rect(2 * OUT_R, AXIS_Y).extrude(CLAMP_H)
    # pinch ears at the front
    ear_len = 16.0
    ear = (cq.Workplane("XY").center(0, AXIS_Y + R + ear_len / 2 - 2)
           .rect(2 * 9 + SPLIT_GAP, ear_len).extrude(CLAMP_H))
    body = blk.union(wing).union(web).union(ear)
    # bore
    body = body.cut(cq.Workplane("XY").center(0, AXIS_Y).circle(R).extrude(CLAMP_H))
    # bottom retaining tabs (motor face sits on them, keeps vents mostly open)
    for ang in (90, 210, 330):
        tab = (cq.Workplane("XY").center(0, AXIS_Y).rect(10, R * 2).extrude(2.4)
               .intersect(cq.Workplane("XY").center(0, AXIS_Y).circle(R).extrude(2.4))
               .cut(cq.Workplane("XY").center(0, AXIS_Y).circle(R - 4.5).extrude(2.4))
               .rotate((0, AXIS_Y, 0), (0, AXIS_Y, 1), ang))
        body = body.union(tab)
    # split slot through the front
    body = body.cut(cq.Workplane("XY").center(0, AXIS_Y + R + 10)
                    .rect(SPLIT_GAP, 2 * (WALL + ear_len)).extrude(CLAMP_H))
    # pinch bolts along X through the ears, nut pocket on one side
    ear_y = AXIS_Y + R + ear_len / 2
    for z in (9.0, CLAMP_H / 2, CLAMP_H - 9.0):
        bolt = (cq.Workplane("YZ").workplane(offset=-15).center(ear_y, z)
                .circle(PINCH_BOLT_D / 2).extrude(30))
        nut = (cq.Workplane("YZ").workplane(offset=6.5).center(ear_y, z)
               .polygon(6, PINCH_NUT_AF / 0.866).extrude(5))
        head = (cq.Workplane("YZ").workplane(offset=-11.5).center(ear_y, z)
                .circle(4.2).extrude(-5))
        body = body.cut(bolt).cut(nut).cut(head)
    # wing bolts (Y direction) to carriage plate
    for sx in (-1, 1):
        for bz in BLOCK_BOLT_Z:
            h = (cq.Workplane("XZ").center(sx * BLOCK_BOLT_X, bz)
                 .circle(BLOCK_BOLT_D / 2).extrude(-WING_T))
            body = body.cut(h)
    # trim anything behind the flat back face
    body = body.intersect(cq.Workplane("XY").center(0, 50).rect(200, 100).extrude(CLAMP_H))
    return body


def bed_c_clamp():
    t = 7.0       # jaw thickness
    reach = 22.0  # how far jaws reach over the edge
    spine = 8.0
    prof = (cq.Workplane("XY")
            .moveTo(0, 0).lineTo(reach + spine, 0).lineTo(reach + spine, BED_GRIP + 2 * t)
            .lineTo(0, BED_GRIP + 2 * t).lineTo(0, BED_GRIP + t).lineTo(reach, BED_GRIP + t)
            .lineTo(reach, t).lineTo(0, t).close())
    c = prof.extrude(CCLAMP_W)
    c = c.edges("|Z").fillet(1.0)
    # M5 clamping screw through the top jaw. The nut pocket is on the jaw's
    # UNDERSIDE (inside the C): when the bolt presses down on the spoilboard
    # the reaction pulls the nut up into the jaw, so it cannot pop out.
    hole = (cq.Workplane("XZ", origin=(0, BED_GRIP + 2 * t, 0)).center(reach / 2, CCLAMP_W / 2)
            .circle(2.75).extrude(t + 0.1))
    nut = (cq.Workplane("XZ", origin=(0, BED_GRIP + t, 0)).center(reach / 2, CCLAMP_W / 2)
           .polygon(6, 8.3 / 0.866).extrude(-4.2))
    return c.cut(hole).cut(nut)


def toe_clamp():
    w, t = 16.0, 8.0
    bar = cq.Workplane("XY").box(TOE_LEN, w, t, centered=(False, True, False))
    # slot for M4/M5 screw into spoilboard
    bar = bar.cut(cq.Workplane("XY").center(TOE_LEN * 0.45, 0).slot2D(26, 5.6).extrude(t))
    # adjustable heel: M5 bolt from the top, nut pocket on the UNDERSIDE so the
    # foot's upward push seats the nut instead of popping it out
    bar = bar.cut(cq.Workplane("XY").center(TOE_LEN - 8, 0).circle(2.75).extrude(t))
    bar = bar.cut(cq.Workplane("XY", origin=(0, 0, 0)).center(TOE_LEN - 8, 0)
                  .polygon(6, 8.3 / 0.866).extrude(4.2))
    # toe lip that presses the workpiece
    lip = cq.Workplane("XY").box(6, w, 2.0, centered=(False, True, False)).translate((0, 0, -2.0))
    # flipped so the toe lip points up on the print bed (no supports)
    return bar.union(lip).edges("|Z").fillet(1.5).rotate((0, 0, 0), (1, 0, 0), 180)


# ---------------- Bit holder / shaft coupler ----------------
# 775 5 mm shaft -> 1/8" (3.175 mm) bit. Print UPRIGHT, motor end down.
CPL_OD          = 20.0
CPL_LEN         = 32.0
SHAFT_BORE      = 5.0    # print true size, then ream with a 5 mm drill by hand
SHAFT_DEPTH     = 14.0
BIT_BORE        = 3.2    # ream with a 1/8" drill (or the bit's own shank) for a snug fit
GRUB_D          = 3.2    # M3 clearance for the grub screws
NUT_AF, NUT_T   = 5.7, 2.6   # M3 nut slot (across flats, thickness)
NUT_R           = 5.3    # radial distance from axis to nut centre
SHAFT_SCREW_Z   = 7.0
BIT_SCREW_Z     = 24.0


def shaft_coupler(d_flat=False):
    c = cq.Workplane("XY").circle(CPL_OD / 2).extrude(CPL_LEN)
    c = c.faces(">Z").edges().chamfer(0.8).faces("<Z").edges().chamfer(0.6)
    c = c.cut(cq.Workplane("XY").circle(BIT_BORE / 2).extrude(CPL_LEN))
    shaft = cq.Workplane("XY").circle(SHAFT_BORE / 2).extrude(SHAFT_DEPTH)
    if d_flat:  # flat 0.5 mm deep (4.5 mm across), facing grub screw #1 at +X
        shaft = shaft.cut(cq.Workplane("XY").center(SHAFT_BORE / 2, 0)
                          .rect(1.0, SHAFT_BORE).extrude(SHAFT_DEPTH))
    c = c.cut(shaft)
    # lead-in chamfer on the shaft bore
    c = c.cut(cq.Solid.makeCone(SHAFT_BORE / 2 + 0.6, SHAFT_BORE / 2, 0.6))

    def screw_set(z, top_end, phase):
        nonlocal c
        for i in range(3):  # 3 screws at 120 deg: balanced
            ang = phase + i * 120
            screw = (cq.Workplane("YZ").circle(GRUB_D / 2).extrude(CPL_OD / 2 + 1)
                     .translate((0, 0, z)))
            # nut slot runs axially out of the nearest end face so nuts drop in
            z0, z1 = (z - NUT_AF / 2 - 0.3, CPL_LEN) if top_end else (0, z + NUT_AF / 2 + 0.3)
            slot = (cq.Workplane("XY").box(NUT_T, NUT_AF, z1 - z0, centered=(True, True, False))
                    .translate((NUT_R, 0, z0)))
            c = c.cut(screw.union(slot).rotate((0, 0, 0), (0, 0, 1), ang))

    screw_set(SHAFT_SCREW_Z, False, 0)
    screw_set(BIT_SCREW_Z, True, 60)
    return c



def standoff_test_template():
    """2 mm plate with just the three standoff slots: print in ~10 min and
    drop it onto the standoffs before printing the full plate."""
    h = (STANDOFF_AC ** 2 - (STANDOFF_AB / 2) ** 2) ** 0.5
    t = (cq.Workplane("XY").rect(40, h + 16).extrude(2).translate((0, h / 2, 0))
         .edges("|Z").fillet(3))
    for x, y, ang in [(-STANDOFF_AB / 2, h, 0), (STANDOFF_AB / 2, h, 0), (0, 0, 90)]:
        t = t.cut(cq.Workplane("XY").center(x, y).slot2D(2 * HOLE_SLOP + SLOT_W, SLOT_W, ang).extrude(2))
    return t



# ---------------- Low-profile wheel-bolt key ----------------
# Slides into the ~4 mm gap between the carriage plate and the wheel bolt
# heads (standoffs 7.5 mm - heads 3.5 mm). 3 mm hex tip at one end
# (M5 button head), 2.5 mm at the other (M4). Holding torque only.
KEY_GAP   = 4.0
KEY_BAR_T = 2.0
KEY_PIN_H = 1.7          # bar + pin = 3.7 mm < gap
KEY_LEN, KEY_W = 90.0, 10.0


def wheel_bolt_key():
    bar = (cq.Workplane("XY").slot2D(KEY_LEN, KEY_W).extrude(KEY_BAR_T))
    for x, af in ((-(KEY_LEN / 2 - KEY_W / 2), 2.92), (KEY_LEN / 2 - KEY_W / 2, 2.42)):
        pin = (cq.Workplane("XY", origin=(x, 0, KEY_BAR_T)).polygon(6, af / 0.866)
               .extrude(KEY_PIN_H).faces(">Z").edges().chamfer(0.25))
        bar = bar.union(pin)
    # size labels engraved on the top face
    for x, t in ((-(KEY_LEN / 2 - KEY_W / 2) + 9, "3"), ((KEY_LEN / 2 - KEY_W / 2) - 11, "2.5")):
        bar = bar.cut(cq.Workplane("XY", origin=(x, 0, KEY_BAR_T - 0.4)).text(t, 5, 0.4, halign="left", valign="center"))
    return bar


if __name__ == "__main__":
    save(standoff_test_template(), "0_standoff_fit_test.stl")
    save(carriage_plate(True), "1_carriage_plate.stl")
    save(carriage_plate(False), "1b_carriage_plate_single_standoff_on_top.stl")
    save(clamp_block(42.0), "2_spindle_clamp_775_42mm_no_band.stl")
    save(clamp_block(44.0), "2b_spindle_clamp_775_44mm_with_band.stl")
    save(bed_c_clamp(), "3_bed_edge_clamp_x4.stl")
    save(toe_clamp(), "4_workpiece_toe_clamp_x4.stl")
    save(shaft_coupler(False), "5_bit_holder_5mm_to_3.175mm.stl")
    save(shaft_coupler(True), "5b_bit_holder_D_flat_shaft.stl")
    save(wheel_bolt_key(), "6_wheel_bolt_key_3mm_2.5mm.stl")
