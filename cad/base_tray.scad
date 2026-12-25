include <common.scad>

// Monolithic 1-piece bowl surround for Bambu Lab P1S (245.0 x 234.0 x 104.5 mm).
// 0% supports: 45-deg underside gussets, peaked horizontal sockets, open slide-in
// M3 nut slots, and teardrop horizontal bores throughout.
// Part selector: "ALL" (monolithic base_tray)
part = "ALL";

module base_solid_full() {
  sb_x = side_boss_x;
  sb_t = side_boss_t;

  difference() {
    union() {
      // Main cylindrical surround
      cylinder(r = base_outer_r, h = lip_top_z);

      // Flat rear chord block mating to electronics_bay at y = rear_flat_y (116)
      translate([-96, 65, 0])
        cube([192, rear_flat_y - 65, base_rim_top_z]);

      // Two rear hinge clevis towers (each side has inner/outer cheeks around x = +/-36)
      // Inner gap = 2 * (5.5 + tol_clearance) = 11.8 mm for 11.0 mm hinge knuckle
      for (sx = [-1, 1]) {
        for (dx = [-(5.5 + tol_clearance + 3.0), (5.5 + tol_clearance + 3.0)]) {
          translate([sx * hinge_x + dx - 3.0, hinge_y - 8, base_rim_top_z - 1])
            cube([6.0, 12.0, hinge_z - base_rim_top_z + 7.5]);
        }
      }

      // Left & right side mounting bosses + front horizontal antenna socket bosses
      for (sx = [-1, 1]) {
        // Side guard bolted bosses (x = +/-(115.5..122.5), y = -18..54, z = 52..86)
        translate([sx > 0 ? sb_x : -(sb_x + sb_t), -18, 52])
          cube([sb_t, 72, 34]);
        // 45-deg underside buttress gusset anchoring boss into cylinder wall
        hull() {
          translate([sx > 0 ? sb_x : -(sb_x + sb_t), -18, 52])
            cube([sb_t, 72, 1]);
          translate([sx > 0 ? 100 : -115.5, -18, 32])
            cube([15.5, 72, 1]);
        }

        // Metal-free horizontal front antenna arch socket boss (x = +/-66, y = -118..-88, z = 70..92)
        translate([sx * 66 - 10, -118, 70])
          cube([20, 34, 22]);
        // 45-deg underside buttress gusset ramping smoothly from cylinder wall (z=36) to front face (z=70)
        hull() {
          translate([sx * 66 - 10, -118, 70])
            cube([20, 34, 1]);
          translate([sx * 66 - 10, -86, 36])
            cube([20, 4, 4]);
        }
      }
    }

    // Tapered bowl cavity + internal finger pockets (cleanly trims inner gusset overlap)
    bowl_cutout();

    // Central floor cutout to save filament and make wipe-downs easy
    translate([0, 0, -1])
      cylinder(r = 46, h = base_floor_h + 2);

    // Recessed lid pocket inside the 11 mm cat-proof perimeter lip
    translate([0, 0, base_rim_top_z])
      cylinder(r = lip_inner_r, h = lip_h + 2);

    // Rear lip notches for the two lid hinge arms (x = +/-36, cleared to y = 96)
    for (sx = [-1, 1]) {
      translate([sx * hinge_x - 7.5, 96, base_rim_top_z - 0.5])
        cube([15, 26, lip_h + 4]);
    }
    // Rear lip notch for linkage crank arm (x = +62, cleared to y = 82)
    translate([linkage_x - 8, 82, base_rim_top_z - 0.5])
      cube([16, 40, lip_h + 4]);

    // M3 hinge pin teardrop bores through clevis towers (45-deg peak pointing +Z)
    for (sx = [-1, 1]) {
      translate([sx * hinge_x, hinge_y, hinge_z])
        teardrop_x(m3_hole_d, 30);
    }

    // 4 x M3 horizontal mounting teardrop holes & open side-entry 45-deg nut slots for electronics_bay
    for (sx = [-1, 1], bz = [18, 68]) {
      translate([sx * 84, rear_flat_y - 6, bz])
        teardrop_y(m3_hole_d, 24);
      // Open side-entry nut slot along X (from x = +/-97.5 inward past +/-84 to +/-80.9)
      slot_x0 = sx > 0 ? 80.9 : -97.5;
      translate([slot_x0, rear_flat_y - 6.5, bz])
        rotate([90, 0, 90])
          linear_extrude(height = 16.6)
            nut_channel_profile_2d();
    }

    // Side guard M3 teardrop holes + open front/rear-entry 45-deg nut slots
    for (sx = [-1, 1], sz = [62, 78]) {
      for (sy_off = [-6, 42]) {
        translate([sx * (sb_x + sb_t / 2), sy_off, sz])
          teardrop_x(m3_hole_d, 20);
      }
      // Front nut slot entering from y = -19 inward to y = -2.9
      translate([sx * (sb_x + sb_t / 2), -2.9, sz])
        rotate([90, 0, 0])
          linear_extrude(height = 16.1)
            nut_channel_profile_2d();
      // Rear nut slot entering from y = +55 inward to y = +38.9
      translate([sx * (sb_x + sb_t / 2), 55.0, sz])
        rotate([90, 0, 0])
          linear_extrude(height = 16.1)
            nut_channel_profile_2d();
    }

    // Metal-free 45-deg peaked horizontal snap sockets for in-line front antenna deck
    // Profile width = 14.0 + 2*tol_slide (14.4), height = 10.0 + 2*tol_slide (10.4), 5.0 mm chamfers
    for (sx = [-1, 1]) {
      translate([sx * 66, -96, 77.8])
        rotate([90, 0, 0])
          linear_extrude(height = 23)
            arch_socket_profile_2d(14.0 + 2 * tol_slide, 10.0 + 2 * tol_slide, 5.0);
      // Vertical underside detent window through boss & gusset (zero ceiling overhang!)
      translate([sx * 66 - 4.0, -110, 35.0])
        cube([8.0, 7.0, 43.2]);
    }

    // Optional front IR break-beam sensor teardrop bores (5.2 mm)
    for (sx = [-1, 1]) {
      translate([sx * 96, -54, 89])
        teardrop_x(5.2, 30);
    }
  }
}

base_solid_full();
