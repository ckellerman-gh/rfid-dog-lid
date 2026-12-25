include <common.scad>
use <base_tray.scad>
use <electronics_bay.scad>
use <lid_and_linkage.scad>
use <antenna_arch.scad>

// Bambu Lab P1S (256 x 256 x 256 mm) 4-plate layout generator & previewer.
// Set plate = 1..4 and show_bed = 0 for STL export, show_bed = 1 for phone-friendly PNGs.
plate = 1;
show_bed = 0;

module p1s_bed_overlay(title_str, subtitle_str) {
  // Slate build plate
  color([0.16, 0.19, 0.23])
    translate([0, 0, -1.2])
      cube([p1s_bed, p1s_bed, 1.0]);

  // Subtle 32 mm grid lines
  color([0.28, 0.32, 0.38]) {
    for (g = [32 : 32 : 224]) {
      translate([g - 0.3, 0, -0.18]) cube([0.6, p1s_bed, 0.1]);
      translate([0, g - 0.3, -0.18]) cube([p1s_bed, 0.6, 0.1]);
    }
  }

  // Bambu Lab P1S front-left filament cutter exclusion zone (18 x 28 mm)
  color([0.82, 0.20, 0.20])
    translate([0, 0, -0.12])
      cube([18, 28, 0.15]);
  color([1, 1, 1])
    translate([9, 14, 0.05])
      linear_extrude(height = 0.2)
        text("NO", size = 5.5, halign = "center", valign = "center", font = "Liberation Sans:style=Bold");

  // Plate title banner above build plate (high contrast for phone screens)
  color([0.10, 0.12, 0.16])
    translate([p1s_bed / 2, 274, 0.1])
      linear_extrude(height = 0.5)
        text(title_str, size = 12, halign = "center", valign = "center", font = "Liberation Sans:style=Bold");
  color([0.30, 0.34, 0.40])
    translate([p1s_bed / 2, 261, 0.1])
      linear_extrude(height = 0.5)
        text(subtitle_str, size = 7.2, halign = "center", valign = "center", font = "Liberation Sans:style=Bold");
}

// Helper to orient a side_guard_flat (90 x 125 x 5.5 mm) centered at origin and rotated by ang
module side_guard_placed(sx, tx, ty, ang) {
  translate([tx, ty, 0])
    rotate([0, 0, ang])
      translate([-45, -62.5, 0])
        side_guard_flat(sx);
}

module plate_1() {
  if (show_bed)
    p1s_bed_overlay("PLATE 1 / 4  (P1S 256x256)", "base_tray.stl  |  20% Gyroid  |  0% Supports");
  color("SteelBlue")
    translate([128, 129, 0])
      base_solid_full();
}

module plate_2() {
  if (show_bed)
    p1s_bed_overlay("PLATE 2 / 4  (P1S 256x256)", "lid + linkage_arm (40%) + horn_coupler (40%)  |  0% Supp");
  color("DarkOrange")
    translate([128, 118, 0])
      lid_full_local();
  color("Crimson")
    translate([192, 14, 0])
      linkage_arm();
  color("Gold")
    translate([32, 15, 0])
      servo_horn_coupler();
}

module plate_3() {
  if (show_bed)
    p1s_bed_overlay("PLATE 3 / 4  (P1S 256x256)", "electronics_bay + 2x side_guards + coil_cover & clips");
  // Electronics bay along rear (local x=-108..96, y=116..212 -> plate x=6..210, y=156..252)
  color("SlateGray")
    translate([114, 40, 0])
      electronics_bay();
  // Coil cover plate (100.7 x 100.7 mm -> plate x=5..105.7, y=44..144.7)
  color("MediumSeaGreen")
    translate([5, 44, 0])
      coil_cover();
  // 4 x side-oriented wire clips (76 x 10 mm -> plate x=24..100, y=12..22, clears x<18!)
  color("LightGreen")
    translate([24, 12, 0])
      wire_clips();
  // Two side guards nested head-to-toe at +10 deg & +190 deg (~10.1 mm gap between guards!)
  // Guard 1 bbox: X=[110.0,185.3] Y=[13.3,152.0] | Guard 2 bbox: X=[177.7,253.0] Y=[4.0,142.7]
  color("Teal") {
    side_guard_placed(-1, 145.5, 82.6, 10);
    side_guard_placed( 1, 217.5, 73.4, 190);
  }
}

module plate_4() {
  if (show_bed)
    p1s_bed_overlay("PLATE 4 / 4  (P1S 256x256)", "antenna_arch (flipped) + electronics_cover  |  0% Supp");
  // Antenna arch flipped upside-down on Z=0 (local x=-94..94, y=97..230 -> plate x=34..222, y=116..249)
  color("MediumSeaGreen")
    translate([128, 19, 88])
      rotate([180, 0, 0])
        antenna_arch();
  // Flat electronics cover (local x=-106.4..94.4, y=116..210.4 -> plate x=27.6..228.4, y=10..104.4)
  color("LightSlateGray")
    translate([134, -106, 0])
      electronics_cover();
}

if (plate == 1) {
  plate_1();
} else if (plate == 2) {
  plate_2();
} else if (plate == 3) {
  plate_3();
} else if (plate == 4) {
  plate_4();
}
