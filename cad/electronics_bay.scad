include <common.scad>

// Rear electronics enclosure + flat recessed service cover (0% supports on Bambu P1S).
// Houses the DS3218/MG996R servo (right), 85x60 mm KiCad carrier PCB (center),
// and RDM6300 125 kHz RFID module (far left, isolated from servo EMI).
// Part selector: "BAY", "COVER", or "ALL"
part = "ALL";

module electronics_bay() {
  in_y0 = rear_flat_y + bay_wall;            // 119.2
  in_y1 = rear_flat_y + bay_d - bay_wall;    // 208.8
  lip_t = 1.4;
  cover_h = 3.6;

  difference() {
    union() {
      // Main hollow enclosure shell (open top at z = bay_h)
      difference() {
        translate([bay_x_min, rear_flat_y, 0])
          cube([bay_w, bay_d, bay_h]);
        translate([bay_x_min + bay_wall, in_y0, bay_wall])
          cube([bay_w - 2 * bay_wall, bay_d - 2 * bay_wall, bay_h + 2]);
      }

      // Upright U-shaped cat-proof perimeter rabbet lip (left, right, rear walls)
      // Seats the flat electronics_cover flush without needing an overhanging cover lip.
      translate([bay_x_min, rear_flat_y, bay_h])
        cube([lip_t, bay_d, cover_h]);
      translate([bay_x_max - lip_t, rear_flat_y, bay_h])
        cube([lip_t, bay_d, cover_h]);
      translate([bay_x_min, rear_flat_y + bay_d - lip_t, bay_h])
        cube([bay_w, lip_t, cover_h]);

      // Internal servo mounting cradle (spline shaft at x = 62, y = 138, z = 56 pointing +X)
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

      // 4 corner screw bosses at top rim with 45-deg tapered corbels (0% supports!)
      for (ix = [0, 1], iy = [0, 1]) {
        cx = ix == 0 ? bay_x_min + 7 : bay_x_max - 7;
        cy = iy == 0 ? rear_flat_y + 7 : rear_flat_y + bay_d - 7;
        corb_x = ix == 0 ? bay_x_min + bay_wall + 1.0 : bay_x_max - bay_wall - 1.0;
        corb_y = iy == 0 ? in_y0 + 1.0 : in_y1 - 1.0;
        union() {
          translate([cx, cy, bay_h - 14])
            cylinder(d = 8.5, h = 14);
          hull() {
            translate([cx, cy, bay_h - 14])
              cylinder(d = 8.5, h = 1);
            translate([corb_x, corb_y, bay_h - 24])
              cylinder(d = 4.0, h = 1);
          }
        }
      }
    }

    // Pilot holes drilled down from top rim into the 4 corner bosses
    for (cx = [bay_x_min + 7, bay_x_max - 7], cy = [rear_flat_y + 7, rear_flat_y + bay_d - 7]) {
      translate([cx, cy, bay_h - 14])
        cylinder(d = m3_tap_d, h = 15);
    }

    // Servo mounting screw teardrop pilot holes (4 holes matching DS3218/MG996R ears)
    for (my = [servo_shaft_y - 14.8, servo_shaft_y + 34.7], sz = [51, 61]) {
      translate([55, my, sz])
        teardrop_x(2.6, 14);
    }

    // Front wall teardrop bolts mating to base_tray at y = rear_flat_y (x = +/-84, z = 18 & 68)
    for (sx = [-1, 1], bz = [18, 68]) {
      translate([sx * 84, rear_flat_y, bz])
        teardrop_y(m3_hole_d, 12);
    }

    // Front wall clearance slot for lid crank arm & push-rod at x = +62
    translate([linkage_x - 9, rear_flat_y - 1, 72])
      cube([18, bay_wall + 2, bay_h - 70]);

    // Left-side top-open U-slot for antenna wire exit (zero bridging, drop-in connector)
    translate([bay_x_min - 1, 128, 78])
      cube([bay_wall + 2, 12, bay_h + 6 - 78]);

    // Rear panel cutouts (y = rear_flat_y + bay_d = 212):
    // 1) Arduino Nano USB programming slot with 45-deg peaked roof (zero bridging!)
    translate([pcb_cx, in_y1 + bay_wall + 2, 22])
      rotate([90, 0, 0])
        linear_extrude(height = bay_wall + 4)
          arch_socket_profile_2d(16.0, 13.0, 5.0);

    // 2) DC 5.5x2.1 mm Barrel Jack teardrop cutout (right side of PCB rear)
    translate([pcb_cx + 28, in_y1 + 2, 19])
      teardrop_y(12.2, 10);

    // 3) Panel Learn/Open pushbutton teardrop bore (7.2 mm)
    translate([pcb_cx - 28, in_y1 + 2, 34])
      teardrop_y(7.2, 10);

    // 4) Panel 5 mm Status LED teardrop lens bore (5.4 mm)
    translate([pcb_cx - 28, in_y1 + 2, 50])
      teardrop_y(5.4, 10);
  }
}

module electronics_cover() {
  lip_t = 1.4;
  cover_h = 3.6;
  x0 = bay_x_min + lip_t + tol_slide;                  // -106.4
  x1 = bay_x_max - (lip_t + tol_slide);                //   94.4 (width = 200.8)
  y0 = rear_flat_y;                                    //  116.0
  y1 = rear_flat_y + bay_d - (lip_t + tol_slide);      //  210.4 (depth = 94.4)

  // 45-deg gabled crank hood dimensions (centered at x = linkage_x = 62)
  hood_ext_w = 24.0;
  hood_ext_wall_h = 36.0;
  hood_ext_h = 46.0;     // 45-deg bevel: 24 -> 10 mm flat top (chamfer = 7 mm? h=46 -> bevel = 10 -> top = 4 mm! Use chamfer = 7 -> top = 10 mm, z=43 -> wait: let's match interior!)
  hood_d = 31.0;         // y = 116..147 (3 mm rear wall behind y=144 cavity)

  difference() {
    union() {
      // 100% flat bottom plate sitting flush on Z = 0 inside bay's U-rabbet rim
      translate([x0, y0, 0])
        cube([x1 - x0, y1 - y0, cover_h]);

      // Raised protective 45-deg gabled hood over moving lid crank (x = +62, y = 116..147)
      translate([linkage_x, y0 + hood_d, 0])
        rotate([90, 0, 0])
          linear_extrude(height = hood_d)
            arch_socket_profile_2d(hood_ext_w, hood_ext_h, 7.0);
    }

    // Hollow out interior of crank hood (open at front y=116, 45-deg gabled roof peaking at z=43)
    // At crank max_z_loc = 38.6 mm, interior half-width is 6.4 mm vs crank half-width 3.5 mm (CLEAR!)
    translate([linkage_x, y0 + 28.0, -1.0])
      rotate([90, 0, 0])
        linear_extrude(height = 29.0)
          arch_socket_profile_2d(18.0, 44.0, 7.0);

    // Front-edge hinge relief notches (15.0 x 4.5 mm) so hinge knuckles clear 0..85 deg arc
    for (sx = [-1, 1]) {
      translate([sx * hinge_x - 7.5, y0 - 0.5, -1])
        cube([15.0, 5.0, cover_h + 2]);
    }

    // Ventilation slots over PCB / regulator area
    for (vx = [-55 : 10 : 5]) {
      translate([vx, rear_flat_y + 25, -1])
        cube([4, 46, cover_h + 2]);
    }

    // 4 corner M3 mounting holes (matching bay corner standoffs)
    for (cx = [bay_x_min + 7, bay_x_max - 7], cy = [rear_flat_y + 7, rear_flat_y + bay_d - 7]) {
      translate([cx, cy, -1])
        cylinder(d = m3_hole_d, h = cover_h + 2);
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
