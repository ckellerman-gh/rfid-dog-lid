include <params.scad>

// Rounded 2D rectangle centered in X, starting at Y=0 or centered
module rounded_rect_2d(w, d, r = 4, center = true) {
  offset(r = r) offset(delta = -r)
    square([w, d], center = center);
}

// Through-hole for M3 screw
module m3_hole(h = 20) {
  cylinder(d = m3_hole_d, h = h, center = true);
}

// Captive M3 hex nut pocket (wrench size across flats = 5.8 mm)
module m3_nut_trap(h = m3_nut_h + 0.4) {
  cylinder(d = m3_nut_af / cos(30), h = h, $fn = 6, center = true);
}

// Cylindrical M3 PCB standoff with pilot hole
module standoff_m3(h = 8, od = 7.5) {
  difference() {
    cylinder(d = od, h = h);
    translate([0, 0, -0.5])
      cylinder(d = m3_tap_d, h = h + 1);
  }
}

// Interlocking dovetail key profile in XY (extruded along Z)
module dovetail_profile(w = 12, depth = 8, flare = 2.5, clear = 0) {
  polygon([
    [-(w/2 - flare - clear), 0],
    [ (w/2 - flare - clear), 0],
    [ (w/2 - clear),         depth - clear],
    [-(w/2 - clear),         depth - clear]
  ]);
}

// Tapered bowl cavity frustum + interior side finger notches for daily bowl removal
module bowl_cutout() {
  translate([0, 0, base_floor_h])
    cylinder(r1 = bowl_cavity_bot_r, r2 = bowl_cavity_top_r, h = bowl_h + 2);

  // Subtle internal finger pockets inside the rim shelf (protected below the closed lid)
  for (sx = [-1, 1]) {
    translate([sx * (bowl_cavity_top_r + 1.5), 0, base_rim_top_z - 6])
      cylinder(d = 26, h = 14);
  }
}
