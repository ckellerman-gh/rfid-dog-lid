include <params.scad>

// Rounded 2D rectangle centered in X, starting at Y=0 or centered
module rounded_rect_2d(w, d, r = 4, center = true) {
  offset(r = r) offset(delta = -r)
    square([w, d], center = center);
}

// Through-hole for M3 screw (vertical along Z)
module m3_hole(h = 20) {
  cylinder(d = m3_hole_d, h = h, center = true);
}

// Captive M3 hex nut pocket (wrench size across flats = 5.8 mm)
module m3_nut_trap(h = m3_nut_h + 0.4) {
  cylinder(d = m3_nut_af / cos(30), h = h, $fn = 6, center = true);
}

// --- Bambu Lab P1S 45-degree Support-Free Cutout Primitives ---
// 2D teardrop profile centered at origin with 45-deg tangent roof pointing +Y
module teardrop_2d(d) {
  r = d / 2;
  c = r / sqrt(2);
  union() {
    circle(r = r);
    polygon([
      [-c, c],
      [ 0, r * sqrt(2)],
      [ c, c]
    ]);
  }
}

// Horizontal teardrop bore along X axis (45-deg peak pointing strictly +Z)
module teardrop_x(d, h) {
  rotate([90, 0, 90])
    linear_extrude(height = h, center = true)
      teardrop_2d(d);
}

// Horizontal teardrop bore along Y axis (45-deg peak pointing strictly +Z)
module teardrop_y(d, h) {
  rotate([90, 0, 0])
    linear_extrude(height = h, center = true)
      teardrop_2d(d);
}

// 2D cross-section of a horizontal slide-in M3 hex nut slot (flats vertical, anti-spin)
// Bottom cradles the hex point cleanly; top has a 45-deg peaked roof for 0% supports.
module nut_slot_2d(af = m3_nut_af) {
  hw = af / 2;                     // 2.9 mm
  vy = hw / sqrt(3);               // 1.67 mm (vertical flat end)
  by = hw / cos(30) + 0.1;         // 3.45 mm (bottom hex corner + 0.1 mm clearance)
  polygon([
    [ 0,  -by],
    [ hw, -vy],
    [ hw,  vy],
    [ 0,   vy + hw],               // 45-deg roof apex (4.57 mm > 3.35 mm hex point)
    [-hw,  vy],
    [-hw, -vy]
  ]);
}

// 2D cross-section of a horizontal slide-in M3 hex nut channel (slot_w = thickness,
// flat bottom prevents nut spin, 45-deg peaked roof prints with 0% supports).
module nut_channel_profile_2d(slot_w = m3_nut_slot_h, af = m3_nut_af) {
  hw = slot_w / 2;       // 1.5 mm half-thickness
  hf = af / 2 + 0.05;    // 2.95 mm half across-flats (bottom & top of flat nut edge)
  polygon([
    [-hw, -hf],
    [ hw, -hf],
    [ hw,  hf],
    [ 0,   hf + hw],     // 45-deg roof apex (4.45 mm)
    [-hw,  hf]
  ]);
}

// 2D "house-shaped" profile centered in X with flat bottom at Y=0 and 45-deg top chamfers
module arch_socket_profile_2d(w = 14.0, h = 10.0, chamfer = 5.0) {
  hw = w / 2;
  ch = min(chamfer, hw - 1.0, h - 1.0);
  polygon([
    [-hw,      0],
    [ hw,      0],
    [ hw,      h - ch],
    [ hw - ch, h],
    [-hw + ch, h],
    [-hw,      h - ch]
  ]);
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
