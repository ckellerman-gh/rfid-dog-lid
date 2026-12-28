include <common.scad>

// Monolithic cat-resistant recessed lid for Bambu Lab P1S (209.6 x 230.3 x 39.0 mm),
// angled side guards (exported flat at Z=0), 4-bar push-rod linkage arm, and servo horn coupler.
// 0% supports: <= 45-deg polygonal hinge & crank arms with teardrop pin bores.
// Part selector: "LID", "SIDE_L", "SIDE_R", "LINK", "HORN", or "ALL"
part = "ALL";
lid_open_deg = 0; // Set 0..85 in assembly.scad to inspect open travel

// Extrude a 2D (Y, Z) polygon centered along X with thickness w
module extrude_yz_centered(pts, w) {
  rotate([90, 0, 90])
    linear_extrude(height = w, center = true)
      polygon(pts);
}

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

      // Continuous cross stiffening ribs on top (no split seam needed on P1S!)
      translate([-lid_r + 2, -2.5, lid_thick])
        cube([2 * lid_r - 4, 5.0, lid_rib_h]);
      translate([-2.5, -lid_r + 2, lid_thick])
        cube([5.0, 2 * lid_r - 4, lid_rib_h]);

      // Two support-free rear hinge arms at x = +/-36 (underside slope = 42.4 deg from vertical)
      for (sx = [-1, 1]) {
        translate([sx * hinge_x, 0, 0])
          extrude_yz_centered([
            [ 92.0,  0.0],
            [107.5,  0.0],
            [118.0, 11.5],
            [118.0, 14.0],
            [114.5, 17.5],
            [109.5, 17.5],
            [ 92.0,  8.5]
          ], 11.0);
      }

      // Support-free push-rod linkage crank arm at x = +62 (underside slope = 41.4 deg from vertical)
      // Anchored inside the lid rim at y = 78 (< 84.5)
      translate([linkage_x, 0, 0])
        extrude_yz_centered([
          [ 78.0,  0.0],
          [ 98.0,  0.0],
          [125.5, 31.2],
          [125.5, 35.8],
          [122.3, 39.0],
          [117.7, 39.0],
          [ 78.0,  8.5]
        ], 7.0);
    }

    // M3 hinge pin teardrop bores (45-deg peak pointing +Z)
    for (sx = [-1, 1]) {
      translate([sx * hinge_x, hinge_y, hz])
        teardrop_x(m3_hole_d, 20);
    }

    // M3 crank clevis pin teardrop bore
    translate([linkage_x, hinge_y + lid_crank_dy, hz + lid_crank_dz])
      teardrop_x(m3_hole_d, 16);
  }
}

// Angled side guard panel bolting to base_tray side bosses (x = +/-122.5)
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

// Side guard pre-oriented flat on Z=0 for 0%-support printing (90 x 125 x 5.5 mm)
module side_guard_flat(sx = 1) {
  translate([90, 0, 0])
    rotate([0, 0, 90])
      translate([177, 16, 0])
        rotate([0, -90, 0])
          side_guard(sx);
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
    // Center spline screw clearance + M2.5 horn tie-down hole
    translate([0, 0, -1]) cylinder(d = 4.0, h = 8);
    translate([7.5, 0, -1]) cylinder(d = 2.6, h = 8);
    // M3 clevis pin hole at exact r = 16 mm
    translate([servo_arm_r, 0, -1]) cylinder(d = m3_hole_d, h = 8);
  }
}

if (part == "LID") {
  lid_full_local();
} else if (part == "SIDE_L") {
  side_guard_flat(-1);
} else if (part == "SIDE_R") {
  side_guard_flat(1);
} else if (part == "LINK") {
  linkage_arm();
} else if (part == "HORN") {
  servo_horn_coupler();
} else {
  // Position lid with open angle around hinge (y = hinge_y, z = hinge_z)
  translate([0, hinge_y, hinge_z])
    rotate([-lid_open_deg, 0, 0])
      translate([0, -hinge_y, -(hinge_z - lid_z0)])
        lid_full_local();
  translate([-(side_boss_x + side_boss_t + 5.5), 0, 0]) side_guard(-1);
  translate([ (side_boss_x + side_boss_t), 0, 0])       side_guard(1);
}
