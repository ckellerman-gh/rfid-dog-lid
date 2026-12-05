include <common.scad>

// 100% metal-free snap-fit RFID antenna arch and wire retainer clips.
// Snaps into base_tray side sockets (x = +/-95, y = -65) with printed lock barbs.
// Total flat print dimensions: 202 x 203 x 28 mm (fits <= 210 mm bed!).
// Part selector: "ARCH", "CLIPS", or "ALL"
part = "ALL";

module arch_leg(sx = 1) {
  union() {
    cube([9.8, 13.8, 26]);
    // Printed snap-lock barb engaging the socket window
    translate([sx > 0 ? 8.5 : -2.2, 4.0, 4.5])
      cube([3.2, 5.8, 5.5]);
  }
}

module antenna_arch() {
  crown_z = 78;
  difference() {
    union() {
      // U-arch side pillars: outer span 202 mm (x = -101..+101)
      for (sx = [-1, 1]) {
        translate([sx * 95 - 6, 0, 0])
          cube([12, 16, crown_z]);
      }
      // Top arched crown connecting x = -95 to +95 (top reaches z = 179 mm)
      translate([0, 0, crown_z])
        rotate([-90, 0, 0])
          difference() {
            cylinder(r = 101, h = 16);
            translate([0, 0, -1]) cylinder(r = 87, h = 18);
            translate([-110, 0, -1]) cube([220, 120, 18]);
          }

      // Integrated top cradle pad (104 x 28 mm) to zip-tie/clip the stock 97x97 mm WL-134 coil
      translate([-52, -6, crown_z + 94])
        cube([104, 28, 8]);

      // Bottom tenons matching base_tray sockets at x = +/-95 (total Z = -24..180 = 204 mm)
      for (sx = [-1, 1]) {
        translate([sx * 95 - 4.9, 1.1, -24])
          arch_leg(sx);
      }
    }

    // Continuous 4x4 mm perimeter wire groove for custom-wound ~580 uH loop
    for (sx = [-1, 1]) {
      translate([sx * 95 - 2, -1, 0])
        cube([4, 5, crown_z + 1]);
    }
    translate([0, -1, crown_z])
      rotate([-90, 0, 0])
        difference() {
          cylinder(r = 96, h = 5);
          translate([0, 0, -1]) cylinder(r = 92, h = 7);
          translate([-110, 0, -1]) cube([220, 120, 9]);
        }
  }
}

module antenna_clip() {
  // Snap-in U-clip retaining coil wire in the 4 mm arch channel (print 4x)
  difference() {
    cube([16, 10, 8]);
    translate([2, -1, 2])
      cube([12, 12, 4.2]);
  }
}

if (part == "ARCH") {
  // Lay flat on XY bed for crisp support-free printing (202 x 204 x 28 mm)
  rotate([90, 0, 0])
    antenna_arch();
} else if (part == "CLIPS") {
  for (i = [0 : 3]) {
    translate([i * 22, 0, 0])
      antenna_clip();
  }
} else {
  antenna_arch();
}
