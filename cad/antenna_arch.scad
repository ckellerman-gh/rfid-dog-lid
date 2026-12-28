include <common.scad>

// 100% metal-free horizontal in-line RFID antenna arch/deck positioned directly
// in front of the bowl rim (z = 78..88 mm), right beneath the dog's neck/collar.
// 0% supports: 45-deg chamfered tenons mate with peaked base_tray sockets
// (tol_slide = 0.20 mm/side), snap barbs include 45-deg lead-in ramps, and
// wire clips print on their side with zero bridging.
// Flat print dimensions (flipped upside-down on Z=0): 188 x 133 x 88 mm.
// Part selector: "ARCH", "CLIPS", or "ALL"
part = "ALL";

module arch_tenon() {
  // 14.0 x 10.0 x 21.0 mm "house-shaped" tenon sliding into 14.4 x 10.4 mm socket.
  // When flipped 180 deg around X for printing, the narrow 4 mm top face sits flat on Z=0
  // and flares outward at 45 deg with zero overhang.
  union() {
    translate([0, 21.0, 0])
      rotate([90, 0, 0])
        linear_extrude(height = 21.0)
          arch_socket_profile_2d(14.0, 10.0, 5.0);
    // Snap-lock barb on underside (z_asm = 75.5..78.0 -> prints on top at z_print = 10..12.5)
    // Flat locking face toward -Y (y = 9.0), 45-deg lead-in ramp toward +Y (insertion end)
    translate([0, 0, 0])
      rotate([90, 0, 90])
        linear_extrude(height = 7.0, center = true)
          polygon([
            [ 9.0,  0.0],
            [15.0,  0.0],
            [12.5, -2.5],
            [ 9.0, -2.5]
          ]);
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
        hull() {
          translate([sx * 66 - 10, -206, 70]) cube([20, 22, 9]);
          translate([sx * 66 - 13, -210, 0])  cube([26, 28, 4]);
        }
        // Fore-aft stiffening rib under deck
        translate([sx * 66 - 3, -196, 62])
          cube([6, 74, 17]);
      }

      // Rear horizontal chamfered snap tenons mating into base_tray at x = +/-66, z = 78..88
      for (sx = [-1, 1]) {
        translate([sx * 66, -118, 78.0])
          arch_tenon();
      }
    }

    // Underside recessed pocket (101 x 101 x 6 mm) for stock 97x97 mm WL-134 or RDM6300 coil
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

    // Lead wire exit channel on left side (-X) heading back toward electronics bay
    translate([-86, -126, 77.0])
      cube([10, 10, 5.5]);
  }
}

// Protective underside coil cover plate (press-fit with tol_press = 0.15 mm/side -> 100.7 x 100.7 mm)
module coil_cover() {
  cw = 101.0 - 2 * tol_press; // 100.7 mm
  difference() {
    cube([cw, cw, 2.0]);
    translate([cw / 2, cw / 2, -1])
      cylinder(d = 18, h = 4); // Finger pull / ventilation hole
  }
}

// 4 x U-shaped wire retainer clips rotated on their side so channel runs vertically along Z (0 bridging!)
module wire_clips() {
  for (i = [0 : 3]) {
    translate([i * 20, 0, 0])
      linear_extrude(height = 10.0)
        difference() {
          square([16.0, 6.0]);
          translate([2.0, 2.0])
            square([12.0, 5.0]); // 12 x 3 mm wire slot opening upward (open top in 2D = vertical slot!)
        }
  }
}

module antenna_clip() {
  coil_cover();
  translate([12, 107, 0])
    wire_clips();
}

if (part == "ARCH") {
  // Flip 180 deg around X and shift so flat deck top rests flush on Z = 0 (0% supports!)
  translate([0, 0, 88])
    rotate([180, 0, 0])
      antenna_arch();
} else if (part == "CLIPS") {
  antenna_clip();
} else {
  antenna_arch();
}
