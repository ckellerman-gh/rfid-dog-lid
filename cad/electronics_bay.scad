include <common.scad>

// Rear electronics enclosure + ventilated service cover.
// Houses the DS3218/MG996R servo (right), 85x60 mm KiCad carrier PCB (center),
// and WL-134 134.2 kHz RFID module (far left, isolated from servo EMI).
// Part selector: "BAY", "COVER", or "ALL"
part = "ALL";

module electronics_bay() {
  in_y0 = rear_flat_y + bay_wall;      // 119.2
  in_y1 = rear_flat_y + bay_d - bay_wall; // 208.8

  difference() {
    union() {
      // Main hollow enclosure shell (open top at z = bay_h)
      difference() {
        translate([bay_x_min, rear_flat_y, 0])
          cube([bay_w, bay_d, bay_h]);
        translate([bay_x_min + bay_wall, in_y0, bay_wall])
          cube([bay_w - 2 * bay_wall, bay_d - 2 * bay_wall, bay_h + 2]);
      }

      // Internal servo mounting cradle (spline shaft at x = 62, y = 138, z = 56 pointing +X)
      // Servo body sits in x = 20..58.5, y = 127.6..168.4, flanges at y = 123.2 & 172.8
      for (my = [servo_shaft_y - 14.8, servo_shaft_y + 34.7]) {
        translate([20, my - 4.5, bay_wall])
          cube([38, 9, 68]);
      }

      // 4 x M3 standoffs for 85x60 mm KiCad Carrier PCB (holes 77x52 mm)
      for (sx = [-1, 1], sy = [-1, 1]) {
        translate([pcb_cx + sx * (pcb_hole_dx / 2), pcb_cy + sy * (pcb_hole_dy / 2), bay_wall])
          standoff_m3(h = 10, od = 7.5);
      }

      // Snap-in cradle on far left for RDM6300 125 kHz RFID module (38.5 x 19 mm)
      // Raised 6 mm on side ledges so underside header pins clear the floor
      translate([wl134_cx - 12.0, wl134_cy - 21.5, bay_wall])
        difference() {
          cube([24.0, 43.0, 12.0]);
          translate([2.2, 2.0, 6.0]) cube([19.6, 39.0, 7.0]);   // 19.6 x 39.0 mm PCB pocket
          translate([5.0, 4.0, -0.5]) cube([14.0, 35.0, 7.5]); // Solder pin clearance
        }

      // 4 corner screw bosses at top rim for electronics_cover
      for (cx = [bay_x_min + 7, bay_x_max - 7], cy = [rear_flat_y + 7, rear_flat_y + bay_d - 7]) {
        translate([cx, cy, bay_h - 14])
          standoff_m3(h = 14, od = 8.5);
      }
    }

    // Servo mounting screw pilot holes (4 holes matching DS3218/MG996R ears)
    for (my = [servo_shaft_y - 14.8, servo_shaft_y + 34.7], sz = [51, 61]) {
      translate([55, my, sz])
        rotate([0, 90, 0])
          cylinder(d = 2.6, h = 14, center = true);
    }

    // Front wall bolts mating to base_tray at y = rear_flat_y (x = +/-84, z = 18 & 68)
    for (sx = [-1, 1], bz = [18, 68]) {
      translate([sx * 84, rear_flat_y, bz])
        rotate([90, 0, 0])
          cylinder(d = m3_hole_d, h = 12, center = true);
    }

    // Front wall clearance slot for lid crank arm & push-rod at x = +62
    translate([linkage_x - 9, rear_flat_y - 1, 72])
      cube([18, bay_wall + 2, bay_h - 70]);

    // Left-side small slot for WL-134 antenna twisted-pair wire exit
    translate([bay_x_min - 1, 130, 52])
      cube([bay_wall + 2, 12, 12]);

    // Rear panel cutouts (y = rear_flat_y + bay_d = 212):
    // 1) Arduino Nano USB programming slot (PCB rear edge is at y=202, top ~z=26)
    translate([pcb_cx - 8, in_y1 - 1, 22])
      cube([16, bay_wall + 4, 12]);

    // 2) DC 5.5x2.1 mm Barrel Jack cutout (right side of PCB rear)
    translate([pcb_cx + 28, in_y1 + 2, 19])
      rotate([90, 0, 0])
        cylinder(d = 12.2, h = 10, center = true);

    // 3) Panel Learn/Open pushbutton bore (7.2 mm)
    translate([pcb_cx - 28, in_y1 + 2, 34])
      rotate([90, 0, 0])
        cylinder(d = 7.2, h = 10, center = true);

    // 4) Panel 5 mm Status LED lens bore (5.4 mm)
    translate([pcb_cx - 28, in_y1 + 2, 50])
      rotate([90, 0, 0])
        cylinder(d = 5.4, h = 10, center = true);
  }
}

module electronics_cover() {
  difference() {
    union() {
      // Main lid plate
      translate([bay_x_min, rear_flat_y, 0])
        cube([bay_w, bay_d, 3.6]);

      // Alignment lip inside bay rim
      translate([bay_x_min + bay_wall + tol, rear_flat_y + bay_wall + tol, -3.0])
        cube([bay_w - 2 * (bay_wall + tol), bay_d - 2 * (bay_wall + tol), 3.0]);

      // Raised protective blister hood over the moving lid crank (x = +62, y = 116..144)
      translate([linkage_x - 12, rear_flat_y, 3.0])
        cube([24, 28, 31.0]);
    }

    // Hollow out interior of crank blister hood (open at front y = 116 for crank sweep)
    translate([linkage_x - 9, rear_flat_y - 1, -4])
      cube([18, 26, 35.0]);

    // Ventilation slots over PCB / regulator area
    for (vx = [-55 : 10 : 5]) {
      translate([vx, rear_flat_y + 25, -4])
        cube([4, 46, 10]);
    }

    // 4 corner M3 mounting holes
    for (cx = [bay_x_min + 7, bay_x_max - 7], cy = [rear_flat_y + 7, rear_flat_y + bay_d - 7]) {
      translate([cx, cy, 0])
        cylinder(d = m3_hole_d, h = 14, center = true);
    }
  }
}

if (part == "BAY") {
  electronics_bay();
} else if (part == "COVER") {
  electronics_cover();
} else {
  electronics_bay();
  translate([0, 0, bay_h + 0.5])
    electronics_cover();
}
