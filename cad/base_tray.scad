include <common.scad>

// Modular 4-quadrant bowl surround with cat-proof recessed lip, rear hinge towers,
// side guard mounts, metal-free antenna arch sockets, and optional IR sensor bores.
// Part selector: "FL", "FR", "RL", "RR", or "ALL"
part = "ALL";

module base_solid_full() {
  difference() {
    union() {
      // Main cylindrical surround
      cylinder(r = base_outer_r, h = lip_top_z);

      // Flat rear chord block mating to electronics_bay at y = rear_flat_y (116)
      translate([-96, 65, 0])
        cube([192, rear_flat_y - 65, base_rim_top_z]);

      // Two rear hinge clevis towers (each side has inner/outer cheeks around x = +/-36)
      for (sx = [-1, 1]) {
        for (dx = [-9.5, 9.5]) {
          translate([sx * hinge_x + dx - 3.0, hinge_y - 8, base_rim_top_z - 1])
            cube([6.0, 12.0, hinge_z - base_rim_top_z + 7.5]);
        }
      }

      // Left & right side mounting bosses for side guards & front horizontal arch sockets
      for (sx = [-1, 1]) {
        // Side guard bolted bosses
        translate([sx * 114 - (sx > 0 ? 0 : 7), -18, 52])
          cube([7, 72, 34]);
        // Metal-free horizontal front antenna arch socket boss at x = +/-66, y = -118..-88
        translate([sx * 66 - 10, -118, 70])
          cube([20, 30, 22]);
      }

      // Bottom seam bolting lugs along x = 0 and y = 0 for rigid 4-quadrant assembly
      for (sy = [-1, 1]) {
        translate([-18, sy * 94 - 9, 0])
          cube([36, 18, 12]);
      }
      for (sx = [-1, 1]) {
        translate([sx * 94 - 9, -18, 0])
          cube([18, 36, 12]);
      }
    }

    // Tapered bowl cavity + internal finger pockets
    bowl_cutout();

    // Central floor cutout to save filament and make wipe-downs easy
    translate([0, 0, -1])
      cylinder(r = 46, h = base_floor_h + 2);

    // Recessed lid pocket inside the 11 mm cat-proof perimeter lip
    translate([0, 0, base_rim_top_z])
      cylinder(r = lip_inner_r, h = lip_h + 2);

    // Rear lip notches for the two lid hinge arms (x = +/-36) and linkage crank (x = +62)
    for (sx = [-1, 1]) {
      translate([sx * hinge_x - 7.5, 100, base_rim_top_z - 0.5])
        cube([15, 22, lip_h + 4]);
    }
    translate([linkage_x - 8, 98, base_rim_top_z - 0.5])
      cube([16, 24, lip_h + 4]);

    // M3 hinge pin bores through clevis towers
    for (sx = [-1, 1]) {
      translate([sx * hinge_x, hinge_y, hinge_z])
        rotate([0, 90, 0])
          cylinder(d = m3_hole_d, h = 30, center = true);
    }

    // 4 x M3 horizontal mounting holes & captive nut traps for electronics_bay (y = 116)
    for (sx = [-1, 1], bz = [18, 68]) {
      translate([sx * 84, rear_flat_y - 6, bz])
        rotate([90, 0, 0])
          cylinder(d = m3_hole_d, h = 24, center = true);
      translate([sx * 84, rear_flat_y - 9, bz])
        rotate([90, 0, 0])
          m3_nut_trap(h = 4);
    }

    // Side guard M3 holes + captive nut traps
    for (sx = [-1, 1], sy_off = [-6, 42], sz = [62, 78]) {
      translate([sx * 117.5, sy_off, sz])
        rotate([0, 90, 0])
          cylinder(d = m3_hole_d, h = 16, center = true);
      translate([sx * 113.5, sy_off, sz])
        rotate([0, 90, 0])
          m3_nut_trap(h = 3.5);
    }

    // Metal-free horizontal rectangular snap sockets for in-line front antenna deck (14.4 x 10.4 mm)
    for (sx = [-1, 1]) {
      translate([sx * 66 - 7.2, -119, 77.7])
        cube([14.4, 23, 10.4]);
      // Underside detent window for printed snap-barb lock
      translate([sx * 66 - 4.0, -110, 69])
        cube([8.0, 7.0, 10.0]);
    }

    // Optional front IR break-beam sensor bores (5.2 mm) + underside wire slot
    for (sx = [-1, 1]) {
      translate([sx * 96, -54, 89])
        rotate([0, 90, 0])
          cylinder(d = 5.2, h = 30, center = true);
    }

    // M3 seam clamping bolts across the 4 quadrant lugs
    for (sy = [-1, 1]) {
      translate([0, sy * 94, 6])
        rotate([0, 90, 0])
          cylinder(d = m3_hole_d, h = 40, center = true);
      translate([8, sy * 94, 6])
        rotate([0, 90, 0])
          m3_nut_trap(h = 3.5);
    }
    for (sx = [-1, 1]) {
      translate([sx * 94, 0, 6])
        rotate([90, 0, 0])
          cylinder(d = m3_hole_d, h = 40, center = true);
      translate([sx * 94, 8, 6])
        rotate([90, 0, 0])
          m3_nut_trap(h = 3.5);
    }
  }
}

module base_quadrant(qx, qy) {
  gap = 0.15;
  intersection() {
    base_solid_full();
    translate([
      qx > 0 ? gap : -150,
      qy > 0 ? gap : -150,
      -1
    ])
      cube([150 - gap, 150 - gap, 130]);
  }
}

if (part == "FL") {
  base_quadrant(-1, -1);
} else if (part == "FR") {
  base_quadrant(1, -1);
} else if (part == "RL") {
  base_quadrant(-1, 1);
} else if (part == "RR") {
  base_quadrant(1, 1);
} else {
  base_quadrant(-1, -1);
  base_quadrant(1, -1);
  base_quadrant(-1, 1);
  base_quadrant(1, 1);
}
