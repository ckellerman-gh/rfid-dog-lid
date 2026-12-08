include <common.scad>

// 100% metal-free horizontal in-line RFID antenna arch/deck positioned directly
// in front of the bowl rim (z = 78..88 mm), right beneath the dog's neck/collar.
// Snaps horizontally into base_tray front sockets (x = +/-66, y = -118..-97) with
// printed underside lock barbs and rests on two floor feet (z = 0).
// Flat print dimensions (flipped upside-down): 188 x 133 x 88 mm (<= 210 mm).
// Part selector: "ARCH", "CLIPS", or "ALL"
part = "ALL";

module arch_tenon() {
  // 13.8 x 9.8 x 21 mm horizontal tenon sliding into base_tray front socket
  union() {
    cube([13.8, 21.0, 9.8]);
    // Printed snap-lock barb engaging the underside detent window
    translate([3.4, 9.0, -2.5])
      cube([7.0, 5.5, 3.0]);
  }
}

module antenna_arch() {
  // Coordinates in assembled position: deck top at z = 88 mm, feet down to z = 0
  difference() {
    union() {
      // Rounded-front horizontal deck (y = -230..-118, x = -94..+94, z = 78..88)
      translate([0, 0, 78])
        linear_extrude(height = 10)
          hull() {
            translate([-94, -124]) square([188, 6]);
            for (sx = [-1, 1]) {
              translate([sx * 66, -202]) circle(r = 28);
            }
          }

      // Two sturdy front support feet extending down to table (z = 0)
      for (sx = [-1, 1]) {
        // Tapered leg column
        hull() {
          translate([sx * 66 - 10, -206, 70]) cube([20, 22, 9]);
          translate([sx * 66 - 13, -210, 0])  cube([26, 28, 4]);
        }
        // Fore-aft stiffening rib under deck
        translate([sx * 66 - 3, -196, 62])
          cube([6, 74, 17]);
      }

      // Rear horizontal snap tenons mating into base_tray at x = +/-66, z = 78..87.8
      for (sx = [-1, 1]) {
        translate([sx * 66 - 6.9, -118, 78.0])
          arch_tenon();
      }
    }

    // Underside recessed pocket (101 x 101 x 6 mm) for stock 97x97 mm WL-134 coil
    // Located underneath the smooth wipe-clean top deck (z = 77..84, leaving 4 mm solid top)
    translate([-50.5, -224.0, 77.0])
      cube([101.0, 101.0, 7.0]);

    // Continuous 4x4 mm underside perimeter groove for custom-wound ~580 uH loop
    translate([0, 0, 77.0])
      linear_extrude(height = 5.5)
        difference() {
          hull() {
            translate([-84, -125]) square([168, 4]);
            for (sx = [-1, 1]) translate([sx * 62, -200]) circle(r = 22);
          }
          hull() {
            translate([-80, -129]) square([160, 4]);
            for (sx = [-1, 1]) translate([sx * 58, -196]) circle(r = 18);
          }
        }

    // Lead wire exit channel on left side (-X) heading back toward WL-134
    translate([-86, -126, 77.0])
      cube([10, 10, 5.5]);
  }
}

module antenna_clip() {
  // Protective underside coil cover (100.2 x 100.2 x 2 mm) + 4 wire retainer clips
  union() {
    difference() {
      cube([100.2, 100.2, 2.0]);
      translate([50.1, 50.1, -1]) cylinder(d = 18, h = 4); // Finger pull / ventilation hole
    }
    for (i = [0 : 3]) {
      translate([i * 22, 106, 0])
        difference() {
          cube([16, 10, 6]);
          translate([2, -1, 2]) cube([12, 12, 3]);
        }
    }
  }
}

if (part == "ARCH") {
  // Flip 180 deg around X so flat deck top + tenons print face-down on bed (0 supports!)
  rotate([180, 0, 0])
    antenna_arch();
} else if (part == "CLIPS") {
  antenna_clip();
} else {
  antenna_arch();
}
