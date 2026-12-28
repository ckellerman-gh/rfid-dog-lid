// Central parametric dimensions for the 134.2 kHz / 125 kHz RFID Dog Food Lid (units: mm)
// Redesigned for Bambu Lab P1S (256x256x256 mm build volume, 0% supports).
// Monolithic base_tray (245x234 mm) and lid (209.6x230.3 mm) eliminate split seams.

$fn = 72;

// --- User Bowl Dimensions (203 mm opening, 165 mm base, 80 mm tall) ---
bowl_top_od       = 203.0;
bowl_base_od      = 165.0;
bowl_h            = 80.0;
bowl_top_clear    = 3.4;   // Drop-in clearance at top rim (206.4 mm ID)
bowl_base_clear   = 3.0;   // Drop-in clearance at base (168.0 mm ID)
bowl_cavity_top_r = (bowl_top_od + bowl_top_clear) / 2;   // 103.2 mm
bowl_cavity_bot_r = (bowl_base_od + bowl_base_clear) / 2; //  84.0 mm

// --- Base Surround & Cat-Proof Recessed Lip ---
base_floor_h      = 4.0;
base_rim_top_z    = base_floor_h + bowl_h + 1.0;  // 85.0 mm (1 mm above bowl rim)
lip_h             = 11.0;                         // Outer cat-proof wall rises to z = 96 mm
lip_top_z         = base_rim_top_z + lip_h;       // 96.0 mm
base_outer_r      = 116.0;                        // 232.0 mm OD surround
lip_inner_r       = 105.6;                        // 211.2 mm ID recess for lid
rear_flat_y       = 116.0;                        // Flat rear mounting face for electronics bay

// --- Lid & Hinge Geometry ---
lid_r             = 104.8; // 209.6 mm OD (< 210 mm, 0.8 mm radial gap inside lip)
lid_z0            = base_rim_top_z + 0.5;         // 85.5 mm closed bottom
lid_thick         = 3.0;
lid_rib_h         = 5.5;   // Ribs reach z = 94.0 mm (below z = 96 mm outer lip!)
hinge_x           = 36.0;  // Left/right hinge pair at x = +/- 36 mm
hinge_y           = 112.0;
hinge_z           = 97.0;

// --- 4-Bar Servo Linkage Geometry (x = +62 mm plane) ---
linkage_x          = 62.0;
lid_crank_dy       = 8.0;   // Relative to hinge (y_h + 8 = 120 mm closed)
lid_crank_dz       = 22.0;  // Relative to hinge (z_h + 22 = 119 mm closed)
servo_shaft_y      = 138.0;
servo_shaft_z      = 56.0;
servo_arm_r        = 16.0;
pushrod_len        = 49.5;
servo_alpha_closed = 106.0; // Near dead-center lock against upward cat prying
servo_alpha_open   = -54.0; // 160 deg sweep -> ~85 deg lid opening

// --- Electronics Bay & Standard Off-the-Shelf Hardware ---
bay_x_min         = -108.0;
bay_x_max         = 96.0;
bay_w             = bay_x_max - bay_x_min;        // 204.0 mm (<= 210 mm)
bay_d             = 96.0;                         // y = 116 .. 212
bay_h             = 92.0;                         // z = 0 .. 92
bay_wall          = 3.2;

// Standard DS3218 / MG996R servo
servo_body_x      = 20.4;
servo_body_y      = 40.8;
servo_body_z      = 38.5;
servo_mount_span  = 49.5;   // Center-to-center mounting ears along Y

// Custom KiCad Carrier PCB (85 x 60 mm, M3 holes 77 x 52 mm)
pcb_w             = 85.0;
pcb_d             = 60.0;
pcb_hole_dx       = 77.0;
pcb_hole_dy       = 52.0;
pcb_cx            = -24.0;  // Centered at x = -24, y = 172 (rear edge at y = 202)
pcb_cy            = 172.0;

// WL-134 RFID module (far left away from servo EMI)
wl134_w           = 35.0;
wl134_d           = 35.0;
wl134_hole_dx     = 29.0;
wl134_hole_dy     = 29.0;
wl134_cx          = -86.0;
wl134_cy          = 152.0;

// --- Side Guard Bosses & Bambu Lab P1S Bed ---
side_boss_x       = 115.5;  // Inner face tucked inside r=116 cylinder
side_boss_t       = 7.0;    // Outer face at x = +/-122.5 (total base width = 245.0 mm)
p1s_bed           = 256.0;

// --- Fasteners & Bambu Lab P1S Print Clearances (per side) ---
tol_press         = 0.15;   // Press/friction fit (coil cover plate, M3 nut flats)
tol_slide         = 0.20;   // Snug sliding structural fit (antenna tenons, electronics cover)
tol_clearance     = 0.40;   // Free-moving hinge/clevis fit
tol               = tol_slide; // Backward-compatible alias
m3_hole_d         = 3.4;
m3_tap_d          = 2.9;
m3_nut_af         = 5.8;    // Across flats (5.5 mm nominal + 0.15 mm/side)
m3_nut_h          = 2.6;
m3_nut_slot_h     = 3.0;    // Slide-in M3 hex nut channel thickness
