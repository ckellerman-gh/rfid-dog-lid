include <common.scad>

// Cat-resistant recessed lid (split front/rear for <= 210 mm print bed),
// angled side guards, 4-bar push-rod linkage arm, and servo horn coupler.
// Part selector: "LID_FRONT", "LID_REAR", "SIDE_L", "SIDE_R", "LINK", "HORN", or "ALL"
part = "ALL";
lid_open_deg = 0; // Set 0..85 in assembly.scad to inspect open travel

module lid_full_local() {
  // Defined with lid closed bottom at z = 0, hinge center at (y = hinge_y, z = hinge_z - lid_z0)
  hz = hinge_z - lid_z0; // 11.5 mm above lid bottom

  difference() {
    union() {
      // Main circular lid plate (209.6 mm OD)
      cylinder(r = lid_r, h = lid_thick);

      // Perimeter stiffening ring (stays below outer cat-proof rim!)
      difference() {
        cylinder(r = lid_r, h = lid_thick + lid_rib_h);
        translate([0, 0, -1])
          cylinder(r = lid_r - 5.0, h = lid_thick + lid_rib_h + 2);
      }

      // Cross stiffening ribs on top
      translate([-lid_r + 2, -2.5, lid_thick])
        cube([2 * lid_r - 4, 5.0, lid_rib_h]);
      translate([-2.5, -lid_r + 2, lid_thick])
        cube([5.0, 2 * lid_r - 4, lid_rib_h]);

      // Overlapping seam flange along y = 0 for bolted front/rear joint
      translate([-90, -8, lid_thick])
        cube([180, 16, 3.0]);

      // Two rear hinge arms extending to hinge_y (112) at x = +/-36
      for (sx = [-1, 1]) {
        hull() {
          translate([sx * hinge_x - 5.5, 94, 0])
            cube([11.0, 10, lid_thick + lid_rib_h]);
          translate([sx * hinge_x - 5.5, hinge_y, hz])
            rotate([0, 90, 0])
              cylinder(d = 12, h = 11.0);
        }
      }

      // Push-rod linkage crank arm at x = +62 (pin at dy = +8, dz = +22 from hinge)
      hull() {
        translate([linkage_x - 3.5, 94, 0])
          cube([7.0, 10, lid_thick + lid_rib_h]);
        translate([linkage_x - 3.5, hinge_y + lid_crank_dy, hz + lid_crank_dz])
          rotate([0, 90, 0])
            cylinder(d = 11, h = 7.0);
      }
    }

    // M3 hinge pin holes
    for (sx = [-1, 1]) {
      translate([sx * hinge_x, hinge_y, hz])
        rotate([0, 90, 0])
          cylinder(d = m3_hole_d, h = 20, center = true);
    }

    // M3 crank clevis pin hole
    translate([linkage_x, hinge_y + lid_crank_dy, hz + lid_crank_dz])
      rotate([0, 90, 0])
        cylinder(d = m3_hole_d, h = 16, center = true);

    // 4 x M3 seam bolts along y = 0
    for (bx = [-72, -32, 32, 72]) {
      translate([bx, 0, 3])
        cylinder(d = m3_hole_d, h = 14, center = true);
    }
  }
}

module lid_front_part() {
  difference() {
    lid_full_local();
    // Keep y <= +8 (overlapping seam flange is y = -8..+8); cut y > 8 on lid_front?
    // Clean split: lid_front owns plate y <= -0.15 plus seam tab y = -8..+8? No,
    // let lid_front own plate y <= 0 AND overlap strip above lid_rear (z > 3) from y = 0..8,
    // while lid_rear owns plate y >= 0 AND leaves z = 3..6 clear in y = 0..8!
    translate([-120, 0.15, -1])
      cube([240, 140, 4.15]);
    translate([-120, 8.15, 2.9])
      cube([240, 140, 50]);
  }
}

module lid_rear_part() {
  difference() {
    lid_full_local();
    translate([-120, -140, -1])
      cube([240, 140 - 0.15, 50]);
    // Pocket for lid_front's overlap tongue (y = 0..8.15, z > 3.0)
    translate([-95, -1, 3.0 - 0.1])
      cube([190, 9.3, 6.0]);
  }
}

// Angled side guard panel bolting to base_tray side bosses (x = +/-117.5)
module side_guard(sx = 1) {
  difference() {
    hull() {
      translate([0, -16, 52]) cube([5.5, 68, 36]);
      translate([0, 22, 165]) cube([5.5, 52, 12]);
    }
    for (sy_off = [-6, 42], sz = [62, 78]) {
      translate([0, sy_off, sz])
        rotate([0, 90, 0])
          cylinder(d = m3_hole_d, h = 20, center = true);
    }
  }
}

// Rigid 49.5 mm center-to-center push-rod linkage arm
module linkage_arm() {
  difference() {
    hull() {
      cylinder(d = 11, h = 6);
      translate([pushrod_len, 0, 0])
        cylinder(d = 11, h = 6);
    }
    translate([0, 0, -1]) cylinder(d = m3_hole_d, h = 8);
    translate([pushrod_len, 0, -1]) cylinder(d = m3_hole_d, h = 8);
  }
}

// 16 mm crank arm bolting onto standard 25T servo horn
module servo_horn_coupler() {
  difference() {
    hull() {
      cylinder(d = 13, h = 5.5);
      translate([servo_arm_r, 0, 0])
        cylinder(d = 11, h = 5.5);
    }
    // Center spline screw clearance + two M2.5 horn tie-down holes at r = 7 & 11 mm
    translate([0, 0, -1]) cylinder(d = 4.0, h = 8);
    translate([7.5, 0, -1]) cylinder(d = 2.6, h = 8);
    // M3 clevis pin hole at exact r = 16 mm
    translate([servo_arm_r, 0, -1]) cylinder(d = m3_hole_d, h = 8);
  }
}

if (part == "LID_FRONT") {
  lid_front_part();
} else if (part == "LID_REAR") {
  lid_rear_part();
} else if (part == "SIDE_L") {
  side_guard(-1);
} else if (part == "SIDE_R") {
  side_guard(1);
} else if (part == "LINK") {
  linkage_arm();
} else if (part == "HORN") {
  servo_horn_coupler();
} else {
  // Position lid with open angle around hinge (y = hinge_y, z = hinge_z)
  translate([0, hinge_y, hinge_z])
    rotate([-lid_open_deg, 0, 0])
      translate([0, -hinge_y, -(hinge_z - lid_z0)]) {
        lid_front_part();
        lid_rear_part();
      }
  translate([-123.0, 0, 0]) side_guard(-1);
  translate([117.5, 0, 0]) side_guard(1);
}
