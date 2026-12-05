#!/usr/bin/env bash
set -euo pipefail

OPENSCAD="/Applications/OpenSCAD.app/Contents/MacOS/OpenSCAD"
CAD_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT_DIR="$(cd "$CAD_DIR/.." && pwd)"
STL_DIR="$CAD_DIR/stl"
RENDER_DIR="$ROOT_DIR/docs/renders"

mkdir -p "$STL_DIR" "$RENDER_DIR"

export_part() {
  local scad_file="$1"
  local part_name="$2"
  local out_name="$3"
  echo "Exporting $out_name.stl ($scad_file part=$part_name)..."
  "$OPENSCAD" -q --export-format binstl -D "part=\"$part_name\"" -o "$STL_DIR/$out_name.stl" "$CAD_DIR/$scad_file"
}

# Base tray quadrants (4x)
export_part "base_tray.scad" "FL" "base_front_left"
export_part "base_tray.scad" "FR" "base_front_right"
export_part "base_tray.scad" "RL" "base_rear_left"
export_part "base_tray.scad" "RR" "base_rear_right"

# Electronics enclosure
export_part "electronics_bay.scad" "BAY"   "electronics_bay"
export_part "electronics_bay.scad" "COVER" "electronics_cover"

# Lid, side guards, and linkage
export_part "lid_and_linkage.scad" "LID_FRONT" "lid_front"
export_part "lid_and_linkage.scad" "LID_REAR"  "lid_rear"
export_part "lid_and_linkage.scad" "SIDE_L"    "side_guard_left"
export_part "lid_and_linkage.scad" "SIDE_R"    "side_guard_right"
export_part "lid_and_linkage.scad" "LINK"      "linkage_arm"
export_part "lid_and_linkage.scad" "HORN"      "servo_horn_coupler"

# Metal-free antenna arch + retainer clips
export_part "antenna_arch.scad" "ARCH"  "antenna_arch"
export_part "antenna_arch.scad" "CLIPS" "antenna_clips"

echo "Rendering assembly previews..."
"$OPENSCAD" -q --imgsize=1200,900 --autocenter --viewall -D "lid_open=0.0" -D "exploded=0" \
  -o "$RENDER_DIR/assembly_closed.png" "$CAD_DIR/assembly.scad"
"$OPENSCAD" -q --imgsize=1200,900 --autocenter --viewall -D "lid_open=1.0" -D "exploded=0" \
  -o "$RENDER_DIR/assembly_open.png" "$CAD_DIR/assembly.scad"
"$OPENSCAD" -q --imgsize=1200,900 --autocenter --viewall -D "lid_open=0.0" -D "exploded=1" \
  -o "$RENDER_DIR/assembly_exploded.png" "$CAD_DIR/assembly.scad"
"$OPENSCAD" -q --imgsize=1200,900 --camera=0,550,240,0,60,90 --autocenter -D "lid_open=0.3" -D "exploded=0" \
  -o "$RENDER_DIR/assembly_rear.png" "$CAD_DIR/assembly.scad"

echo "Verifying STL bounding boxes (<= 210x210x210 mm) and triangle counts..."
python3 - "$STL_DIR" <<'PY'
import glob, os, struct, sys

stl_dir = sys.argv[1]
files = sorted(glob.glob(os.path.join(stl_dir, "*.stl")))
assert len(files) == 14, f"Expected 14 STLs, got {len(files)}"

all_ok = True
for path in files:
    with open(path, "rb") as f:
        data = f.read()
    # Handle binary STL (80-byte header + uint32 count + 50 bytes/tri) or ASCII STL
    if len(data) >= 84 and not data[:5].lower().startswith(b"solid"):
        tri_count = struct.unpack("<I", data[80:84])[0]
        xs, ys, zs = [], [], []
        off = 84
        for _ in range(tri_count):
            floats = struct.unpack("<12f", data[off:off+48])
            for k in (3, 6, 9):
                xs.append(floats[k])
                ys.append(floats[k+1])
                zs.append(floats[k+2])
            off += 50
    else:
        xs, ys, zs = [], [], []
        tri_count = 0
        for line in data.decode("utf-8", errors="ignore").splitlines():
            s = line.strip().split()
            if len(s) == 4 and s[0] == "vertex":
                xs.append(float(s[1])); ys.append(float(s[2])); zs.append(float(s[3]))
            elif len(s) >= 1 and s[0] == "endfacet":
                tri_count += 1
    dx, dy, dz = max(xs)-min(xs), max(ys)-min(ys), max(zs)-min(zs)
    ok = (tri_count > 0) and dx <= 210.0 and dy <= 210.0 and dz <= 210.0
    status = "OK" if ok else "FAIL"
    print(f"  [{status}] {os.path.basename(path):24s} tris={tri_count:6d}  size=({dx:6.1f} x {dy:6.1f} x {dz:6.1f}) mm")
    if not ok:
        all_ok = False

sys.exit(0 if all_ok else 1)
PY
