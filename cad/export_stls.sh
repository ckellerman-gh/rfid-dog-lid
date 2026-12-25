#!/usr/bin/env bash
set -euo pipefail

OPENSCAD="/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD"
CAD_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT_DIR="$(cd "$CAD_DIR/.." && pwd)"
STL_DIR="$CAD_DIR/stl"
PLATE_DIR="$CAD_DIR/stl_plates"
RENDER_DIR="$ROOT_DIR/docs/renders"

mkdir -p "$STL_DIR" "$PLATE_DIR" "$RENDER_DIR"

# Remove obsolete split-part STLs from the old 220x220 mm layout
rm -f "$STL_DIR"/base_front_left.stl \
      "$STL_DIR"/base_front_right.stl \
      "$STL_DIR"/base_rear_left.stl \
      "$STL_DIR"/base_rear_right.stl \
      "$STL_DIR"/lid_front.stl \
      "$STL_DIR"/lid_rear.stl

export_part() {
  local scad_file="$1"
  local part_name="$2"
  local out_name="$3"
  echo "Exporting $out_name.stl ($scad_file part=$part_name)..."
  "$OPENSCAD" -q --export-format binstl -D "part=\"$part_name\"" -o "$STL_DIR/$out_name.stl" "$CAD_DIR/$scad_file"
}

export_plate() {
  local plate_num="$1"
  local out_name="$2"
  echo "Exporting $out_name.stl (plates.scad plate=$plate_num)..."
  "$OPENSCAD" -q --export-format binstl -D "plate=$plate_num" -D "show_bed=0" -o "$PLATE_DIR/$out_name.stl" "$CAD_DIR/plates.scad"
}

# 10 individual Bambu Lab P1S STLs (0% supports)
export_part "base_tray.scad"       "ALL"    "base_tray"
export_part "electronics_bay.scad" "BAY"    "electronics_bay"
export_part "electronics_bay.scad" "COVER"  "electronics_cover"
export_part "lid_and_linkage.scad" "LID"    "lid"
export_part "lid_and_linkage.scad" "SIDE_L" "side_guard_left"
export_part "lid_and_linkage.scad" "SIDE_R" "side_guard_right"
export_part "lid_and_linkage.scad" "LINK"   "linkage_arm"
export_part "lid_and_linkage.scad" "HORN"   "servo_horn_coupler"
export_part "antenna_arch.scad"    "ARCH"   "antenna_arch"
export_part "antenna_arch.scad"    "CLIPS"  "antenna_clips"

# 4 combined Bambu Lab P1S build plate STLs
export_plate 1 "plate_1_base"
export_plate 2 "plate_2_lid_and_linkage"
export_plate 3 "plate_3_bay_guards_clips"
export_plate 4 "plate_4_arch_and_cover"

echo "Rendering phone-friendly square (1000x1000) preview images..."
# Assembly views
"$OPENSCAD" -q --colorscheme=Tomorrow --imgsize=1000,1000 --autocenter --viewall \
  -D "lid_open=0.0" -D "exploded=0" -o "$RENDER_DIR/assembly_closed.png" "$CAD_DIR/assembly.scad"
"$OPENSCAD" -q --colorscheme=Tomorrow --imgsize=1000,1000 --autocenter --viewall \
  -D "lid_open=1.0" -D "exploded=0" -o "$RENDER_DIR/assembly_open.png" "$CAD_DIR/assembly.scad"
"$OPENSCAD" -q --colorscheme=Tomorrow --imgsize=1000,1000 --autocenter --viewall \
  -D "lid_open=0.0" -D "exploded=1" -o "$RENDER_DIR/assembly_exploded.png" "$CAD_DIR/assembly.scad"
"$OPENSCAD" -q --colorscheme=Tomorrow --imgsize=1000,1000 --camera=0,540,260,0,80,105 \
  -D "lid_open=0.35" -D "exploded=0" -o "$RENDER_DIR/assembly_rear.png" "$CAD_DIR/assembly.scad"

# Top-down orthographic P1S plate layouts (--render avoids OpenCSG hollow-box glitches)
for pair in "1:plate_1_base" "2:plate_2_lid_and_linkage" "3:plate_3_bay_guards_clips" "4:plate_4_arch_and_cover"; do
  pnum="${pair%%:*}"
  pname="${pair##*:}"
  "$OPENSCAD" -q --render --colorscheme=Tomorrow --imgsize=1000,1000 --projection=o \
    --camera=128,136,500,128,136,0 --viewall \
    -D "plate=$pnum" -D "show_bed=1" -o "$RENDER_DIR/$pname.png" "$CAD_DIR/plates.scad"
done

# Overhang-fix close-ups
"$OPENSCAD" -q --render --colorscheme=Tomorrow --imgsize=1000,1000 \
  --camera=240,-290,50,20,-60,65 \
  -D 'view_mode="base_closeup"' -o "$RENDER_DIR/overhang_fixes_base.png" "$CAD_DIR/assembly.scad"
"$OPENSCAD" -q --render --colorscheme=Tomorrow --imgsize=1000,1000 \
  --camera=235,175,130,30,115,24 \
  -D 'view_mode="lid_cover_closeup"' -o "$RENDER_DIR/overhang_fixes_lid_cover.png" "$CAD_DIR/assembly.scad"

echo "Verifying STLs (10 individual + 4 Bambu Lab P1S plates)..."
python3 - "$STL_DIR" "$PLATE_DIR" <<'PY'
import glob, os, struct, sys

stl_dir, plate_dir = sys.argv[1], sys.argv[2]

def read_stl_verts(path):
    with open(path, "rb") as f:
        data = f.read()
    verts = []
    if len(data) >= 84 and not data[:5].lower().startswith(b"solid"):
        tri_count = struct.unpack("<I", data[80:84])[0]
        off = 84
        for _ in range(tri_count):
            fl = struct.unpack("<12f", data[off:off+48])
            verts.append((fl[3], fl[4], fl[5]))
            verts.append((fl[6], fl[7], fl[8]))
            verts.append((fl[9], fl[10], fl[11]))
            off += 50
    else:
        tri_count = 0
        for line in data.decode("utf-8", errors="ignore").splitlines():
            s = line.strip().split()
            if len(s) == 4 and s[0] == "vertex":
                verts.append((float(s[1]), float(s[2]), float(s[3])))
            elif s and s[0] == "endfacet":
                tri_count += 1
    return tri_count, verts

def bbox(verts):
    xs = [v[0] for v in verts]
    ys = [v[1] for v in verts]
    zs = [v[2] for v in verts]
    return min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)

all_ok = True
indiv = sorted(glob.glob(os.path.join(stl_dir, "*.stl")))
print(f"\nIndividual STLs ({len(indiv)}):")
assert len(indiv) == 10, f"Expected 10 individual STLs, got {len(indiv)}"
for path in indiv:
    tris, verts = read_stl_verts(path)
    x0, x1, y0, y1, z0, z1 = bbox(verts)
    dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
    ok = tris > 0 and abs(z0) <= 0.1 and dx <= 250.0 and dy <= 250.0 and dz <= 250.0
    print(f"  [{'OK' if ok else 'FAIL'}] {os.path.basename(path):24s} tris={tris:6d}  size=({dx:5.1f} x {dy:5.1f} x {dz:5.1f})  z0={z0:5.2f}")
    if not ok:
        all_ok = False

plates = sorted(glob.glob(os.path.join(plate_dir, "*.stl")))
print(f"\nBambu Lab P1S Plate STLs ({len(plates)}):")
assert len(plates) == 4, f"Expected 4 plate STLs, got {len(plates)}"
for path in plates:
    tris, verts = read_stl_verts(path)
    x0, x1, y0, y1, z0, z1 = bbox(verts)
    in_excl = [v for v in verts if v[0] <= 18.0 and v[1] <= 28.0]
    ok = (tris > 0 and x0 >= 2.0 and x1 <= 254.0 and y0 >= 2.0 and y1 <= 254.0
          and abs(z0) <= 0.1 and z1 <= 250.0 and len(in_excl) == 0)
    print(f"  [{'OK' if ok else 'FAIL'}] {os.path.basename(path):28s} tris={tris:6d}  X=[{x0:5.1f},{x1:5.1f}]  Y=[{y0:5.1f},{y1:5.1f}]  Z=[{z0:4.1f},{z1:5.1f}]  excl={len(in_excl)}")
    if not ok:
        all_ok = False

sys.exit(0 if all_ok else 1)
PY