// One leg of the robot cat, parametric.
//
// Renders with -D part="...":
//
//     thigh    thigh axis -> knee axis, and carries the calf servo
//     calf     knee axis -> paw, with a seat for the rubber pad
//     hip      roll servo horn -> thigh servo body, the 25 mm sideways offset
//     adapter  disc between a servo horn and any of the above
//     coupon   test piece: one cradle mouth + one adapter, prints in minutes
//
// Build everything with cad/build.sh.
//
// ---------------------------------------------------------------------------
// FRAME CONVENTION
//
// Every part is drawn in the frame of the joint it rotates about:
//
//     origin  the joint axis
//     Y       the joint axis direction (all three leg joints are revolute,
//             pitch about Y, except the hip roll which is about X - see below)
//     +X      toward the next joint down the leg
//     +Z      up, away from the ground
//
// So a segment is a flat plate lying in the XZ plane, which is also how it
// should be printed: layers perpendicular to Y, load along X and Z. Bending
// during stance is about Y, so the layers are never peeled apart by it.
//
// ---------------------------------------------------------------------------
// WHY THE ADAPTER IS A SEPARATE PART
//
// Two interfaces here are not publicly documented: the servo's mounting hole
// pattern and its horn's bolt circle. Waveshare publish the body size and the
// spline and nothing else. Rather than guess and bake the guess into a 110 mm
// beam that takes hours to print, every uncertain dimension lives in
// `adapter`, which is 30 mm across. Measure the real servo, change the
// MEASURE block, reprint the disc - the beams stay valid.
//
// `coupon` exists for the same reason: print it first, check the servo drops
// into the cradle and the disc lines up with the horn, and only then commit
// to the long prints. This is the cheap way to be wrong.
// ---------------------------------------------------------------------------

part = "thigh";      // thigh | calf | hip | adapter | coupon
$fn = 48;

// ===== from the robot model =================================================
// MUST match cat.urdf.xacro at scale 1.0 - these are what the gait and the
// torque figures were computed against. See docs/montaz.pdf chapter 3.
thigh_len  = 110;    // thigh axis -> knee axis
calf_len   = 110;    // knee axis -> centre of the paw
hip_offset = 25;     // roll axis -> pitch axis, sideways
foot_r     = 12;     // paw sphere radius

// ===== servo, from the manufacturer's specification =========================
servo_l = 45.2;      // along X when mounted
servo_w = 24.7;      // along Z
servo_h = 35.0;      // along Y, the shaft direction
shaft_screw = 3.0;   // M3x6 into the output shaft

// ===== MEASURE THESE ON THE REAL SERVO ======================================
// Plausible starting values, not published figures. `coupon` tests this block.
shaft_from_end = 10.0;   // shaft centre, from the near end of the body
horn_circle    = 16.0;   // bolt circle diameter on the servo horn
horn_holes     = 4;
horn_screw_d   = 2.2;    // tapping size for the horn's own screws
horn_boss_d    = 9.0;    // raised hub in the middle of the horn
horn_thick     = 2.5;

// ===== printing =============================================================
wall   = 3.0;        // 3 perimeters at 0.2 mm, per docs/montaz.pdf
fit    = 0.35;       // clearance so the servo drops in without forcing
plate_t = 8.0;       // segment thickness, along Y
plate_h_far = 15.0;  // segment height at the far end - tapered, the moment
                     // falls off with distance from the joint

// Our own interface, between adapter and segment. Unlike the servo's, we
// control this one, so the segments can be printed with confidence.
iface_circle = 20.0;
iface_holes  = 4;
iface_screw  = 3.4;      // clearance for M3
iface_nut_af = 6.2;      // M3 nut across flats
iface_nut_t  = 2.6;

// The hub has to be wide enough that the bolt circle is not sitting on the
// edge: bolt radius, plus half a screw, plus a wall. Deriving it rather than
// typing a number means changing iface_circle cannot silently put the holes
// through fresh air, which is exactly what a hand-picked 20 mm did.
plate_h = iface_circle + iface_screw + 2 * wall + 4;

// ---------------------------------------------------------------------------

module bolt_circle(d, n, hole, h, z = 0) {
    for (i = [0 : n - 1])
        rotate([0, 0, i * 360 / n])
            translate([d / 2, 0, z])
                cylinder(h = h, d = hole);
}

// Nut pocket with a side entry, so the nut can be pushed in after printing.
module nut_pocket(af, t) {
    union() {
        cylinder(h = t, d = af / cos(30), $fn = 6);
        translate([-af, -af / 2, 0]) cube([af, af, t]);
    }
}

// Slot down the web. It stops well short of `x_end`, because that is where
// the segment meets whatever it carries and the bending moment is highest -
// an earlier version ran the slot right into the cradle joint, removing
// material from exactly the most loaded corner.
module lighten(x_end) {
    x0 = plate_h / 2 + 8;
    x1 = x_end - 12;
    if (x1 > x0 + 10)
        translate([(x0 + x1) / 2, 0, 0])
            cube([x1 - x0, plate_t + 2, plate_h_far - 2 * wall], center = true);
}

// A segment: flat plate in XZ, from the joint at the origin out to `len`,
// tapering because the bending moment is largest at the joint.
module segment_plate(len, h0 = plate_h, h1 = plate_h_far) {
    translate([0, -plate_t / 2, 0])
        rotate([90, 0, 0])
            linear_extrude(height = plate_t, center = false)
                hull() {
                    circle(d = h0);
                    translate([len, 0]) circle(d = h1);
                }
}

// Mating face for the adapter disc, normal to Y, centred on the joint axis.
// The nuts sit on the far side so the screws go in from the servo side.
module iface_holes_cut() {
    rotate([-90, 0, 0]) {
        // right through the plate, with margin at both faces
        bolt_circle(iface_circle, iface_holes, iface_screw,
                    plate_t + 4, -(plate_t / 2 + 2));
        // nuts captive on the far face, screws entering from the servo side
        for (i = [0 : iface_holes - 1])
            rotate([0, 0, i * 360 / iface_holes])
                translate([iface_circle / 2, 0, plate_t / 2 - iface_nut_t])
                    nut_pocket(iface_nut_af, iface_nut_t + 0.2);
    }
}

// Cradle holding a servo body, shaft on the Y axis at the origin of the
// cradle. Clamping the body rather than bolting through the servo's own holes
// is deliberate: the hole pattern is the one thing nobody publishes, the body
// size is well documented.
module servo_cradle() {
    // Body is placed so it extends back toward the hip: keeping the mass
    // proximal lowers the leg's swing inertia, which is what the gait has to
    // accelerate twice per cycle.
    x0 = -(servo_l - shaft_from_end);
    difference() {
        translate([x0 - wall, -(servo_h / 2 + wall), -(servo_w / 2 + wall)])
            cube([servo_l + 2 * wall, servo_h + 2 * wall, servo_w + 2 * wall]);
        // the servo
        translate([x0, -(servo_h / 2 + fit), -(servo_w / 2 + fit)])
            cube([servo_l + 2 * fit, servo_h + 2 * fit, servo_w + 2 * fit]);
        // open the shaft face completely - the horn and the next segment live
        // there, and a closed wall would trap them
        translate([x0 - 1, servo_h / 2 - fit, -(servo_w / 2 + wall + 1)])
            cube([servo_l + 2, wall + 2, servo_w + 2 * wall + 2]);
        // cable exit at the far end
        translate([x0 - wall - 1, 0, 0])
            rotate([0, 90, 0]) cylinder(h = wall + 2, d = 8);
        // cable-tie slots: the servo is strapped in, so no screws into it
        for (x = [x0 + 10, x0 + servo_l - 10])
            translate([x - 2, -(servo_h / 2 + wall + 1), -(servo_w / 2 + wall + 1)])
                cube([4, servo_h + 2 * wall + 2, wall + 1]);
    }
}

// --- the three structural parts --------------------------------------------

// Thigh: bolts to the thigh servo's horn at the origin, carries the calf
// servo so that its shaft lands exactly on the knee axis at x = thigh_len.
module thigh() {
    difference() {
        union() {
            segment_plate(thigh_len);
            translate([thigh_len, 0, 0]) servo_cradle();
        }
        iface_holes_cut();
        lighten(thigh_len - (servo_l - shaft_from_end) - wall);
    }
}

// Calf: bolts to the calf servo's horn, runs to the paw. The pad is a
// separate soft part - see docs/montaz.pdf chapter 3 for why the paw is not
// cosmetic - so this ends in a spigot for the cap to push onto.
module calf() {
    difference() {
        union() {
            segment_plate(calf_len);
            translate([calf_len, 0, 0]) {
                // spigot, undersized so a silicone or TPU cap grips it
                translate([0, 0, -foot_r * 1.4])
                    cylinder(h = foot_r * 1.4, d = foot_r * 1.1);
                // lip the cap snaps behind, so the pad is replaceable
                translate([0, 0, -foot_r * 1.4])
                    cylinder(h = 3, d1 = foot_r * 1.35, d2 = foot_r * 1.1);
            }
        }
        iface_holes_cut();
        lighten(calf_len);
    }
}

// Hip: roll servo horn -> thigh servo body. The roll axis is along X, so this
// part is the one place the frame convention above does not apply: it turns
// the axis through 90 degrees, which is exactly what the 25 mm offset in the
// model is for.
module hip() {
    difference() {
        union() {
            segment_plate(hip_offset + 20, plate_h, plate_h);
            translate([hip_offset + 20, 0, 0])
                rotate([0, 0, 90]) servo_cradle();
        }
        iface_holes_cut();
    }
}

// --- print this one first --------------------------------------------------

// Both uncertain interfaces on one small part: the mouth of the cradle, so
// the servo body can be offered up, and a full adapter disc. If the servo
// does not fit, or the disc does not line up with the horn, you have lost
// fifteen minutes instead of two hours.
module coupon() {
    union() {
        intersection() {
            servo_cradle();
            translate([-14, 0, 0])
                cube([28, servo_h + 2 * wall + 2, servo_w + 2 * wall + 2],
                     center = true);
        }
        // Beside the cradle slice, not above it: both parts have to sit flat
        // on the bed or the slicer prints the disc in mid-air.
        translate([0, servo_h / 2 + 26, -(servo_w / 2 + wall)]) adapter();
    }
}

// Disc that bolts to the servo horn on one face and to a segment on the
// other. Every uncertain dimension in this file ends up here.
module adapter() {
    d = max(horn_circle, iface_circle) + 2 * wall + 4;
    difference() {
        union() {
            cylinder(h = wall * 2, d = d);
            cylinder(h = wall * 2 + horn_thick, d = horn_boss_d + 2 * wall);
        }
        // horn side: recess for the raised hub
        translate([0, 0, -1]) cylinder(h = horn_thick + 1, d = horn_boss_d + fit);
        bolt_circle(horn_circle, horn_holes, horn_screw_d, wall * 4 + 6, -1);
        // clearance for the M3 holding the horn to the shaft
        translate([0, 0, -1]) cylinder(h = wall * 4 + 6, d = shaft_screw + 1.2);
        // segment side
        bolt_circle(iface_circle, iface_holes, iface_screw, wall * 4 + 6, -1);
    }
}

// ---------------------------------------------------------------------------

if      (part == "thigh")   thigh();
else if (part == "calf")    calf();
else if (part == "hip")     hip();
else if (part == "adapter") adapter();
else if (part == "coupon")  coupon();
else                        thigh();
