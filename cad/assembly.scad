include <common.scad>
use <base_tray.scad>
use <electronics_bay.scad>
use <lid_and_linkage.scad>
use <antenna_arch.scad>

// Full assembly preview for visual collision & linkage inspection.
// Set lid_open = 0..1 (0 = closed, 1 = 85 deg open) or exploded = 0/1.
lid_open = 0.0;
exploded = 0;

open_deg   = lid_open * 85.0;
servo_deg  = servo_alpha_closed + lid_open * (servo_alpha_open - servo_alpha_closed);
exp_z      = exploded * 35;
exp_y      = exploded * 40;

// 1. User's Bowl Ghost (203 mm top OD, 165 mm base OD, 80 mm tall)
%translate([0, 0, base_floor_h])
  difference() {
    cylinder(d1 = bowl_base_od, d2 = bowl_top_od, h = bowl_h);
    translate([0, 0, 4])
      cylinder(d1 = bowl_base_od - 10, d2 = bowl_top_od - 10, h = bowl_h);
  }

// 2. Base Tray (4 quadrants)
color("SteelBlue")
  base_solid_full();

// 3. Rear Electronics Bay + Cover
translate([0, exp_y, 0]) {
  color("SlateGray")
    electronics_bay();
  translate([0, 0, bay_h + 0.5 + exp_z])
    color("LightSlateGray", 0.75)
      electronics_cover();
}

// 4. Side Guards
color("Teal") {
  translate([-123.0 - exploded * 25, 0, 0]) side_guard(-1);
  translate([117.5 + exploded * 25, 0, 0]) side_guard(1);
}

// 5. Hinged Lid (front + rear)
translate([0, hinge_y, hinge_z + exp_z * 0.5])
  rotate([-open_deg, 0, 0])
    translate([0, -hinge_y, -(hinge_z - lid_z0)]) {
      color("DarkOrange") lid_front_part();
      color("Orange") lid_rear_part();
    }

// 6. Servo Horn & Push-Rod Linkage at x = +62
translate([linkage_x - 3, servo_shaft_y, servo_shaft_z])
  rotate([0, 90, 0])
    rotate([0, 0, -servo_deg])
      color("Gold") servo_horn_coupler();

// Approximate push-rod position from servo horn tip toward lid crank
px = linkage_x + 3;
py = servo_shaft_y + servo_arm_r * cos(servo_deg);
pz = servo_shaft_z + servo_arm_r * sin(servo_deg);
ly = hinge_y + lid_crank_dy * cos(open_deg) + lid_crank_dz * sin(open_deg);
lz = hinge_z - lid_crank_dy * sin(open_deg) + lid_crank_dz * cos(open_deg);
rod_ang = atan2(lz - pz, ly - py);
translate([px, py, pz])
  rotate([0, 90, 0])
    rotate([0, 0, -rod_ang])
      color("Crimson") linkage_arm();

// 7. Metal-Free In-Line Front RFID Antenna Deck
translate([0, -exploded * 35, 0])
  color("MediumSeaGreen")
    antenna_arch();
