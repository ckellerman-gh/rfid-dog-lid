#!/usr/bin/env bash
set -euo pipefail

KICAD_CLI="/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli"
PCB_DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT_DIR="$(cd "$PCB_DIR/.." && pwd)"
FAB_DIR="$PCB_DIR/fab"
RENDER_DIR="$ROOT_DIR/docs/renders"

mkdir -p "$FAB_DIR/gerbers" "$RENDER_DIR"
export HOME=/tmp
export XDG_CONFIG_HOME=/tmp/kicad_cfg

echo "Running Schematic ERC..."
"$KICAD_CLI" sch erc --severity-error --exit-code-violations \
  -o "$FAB_DIR/erc_report.txt" "$PCB_DIR/rfid_dog_lid.kicad_sch"

echo "Refilling copper zones in .kicad_pcb..."
KICAD_PY="/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3"
"$KICAD_PY" -c '
import pcbnew, sys
b = pcbnew.LoadBoard(sys.argv[1])
pcbnew.ZONE_FILLER(b).Fill(b.Zones())
pcbnew.SaveBoard(sys.argv[1], b)
' "$PCB_DIR/rfid_dog_lid.kicad_pcb"

echo "Running PCB DRC (with zone refill)..."
"$KICAD_CLI" pcb drc --refill-zones --severity-error --exit-code-violations \
  -o "$FAB_DIR/drc_report.txt" "$PCB_DIR/rfid_dog_lid.kicad_pcb"

echo "Exporting JLCPCB Gerbers & Excellon Drill files..."
"$KICAD_CLI" pcb export gerbers --check-zones \
  --layers "F.Cu,B.Cu,F.Mask,B.Mask,F.SilkS,B.SilkS,Edge.Cuts" \
  --no-protel-ext -o "$FAB_DIR/gerbers/" "$PCB_DIR/rfid_dog_lid.kicad_pcb"

"$KICAD_CLI" pcb export drill \
  --format excellon --drill-origin absolute --excellon-units mm \
  -o "$FAB_DIR/gerbers/" "$PCB_DIR/rfid_dog_lid.kicad_pcb"

(cd "$FAB_DIR/gerbers" && zip -q -r "$FAB_DIR/rfid_dog_lid_gerbers.zip" .)

echo "Exporting Schematic & PCB renders..."
"$KICAD_CLI" sch export svg -o "$RENDER_DIR" "$PCB_DIR/rfid_dog_lid.kicad_sch"
mv -f "$RENDER_DIR/rfid_dog_lid.svg" "$RENDER_DIR/annotated_circuit_diagram.svg"
"$KICAD_CLI" sch export pdf -o "$RENDER_DIR/annotated_circuit_diagram.pdf" "$PCB_DIR/rfid_dog_lid.kicad_sch"
if command -v sips >/dev/null 2>&1; then
  sips -s format png -Z 2400 "$RENDER_DIR/annotated_circuit_diagram.pdf" \
    --out "$RENDER_DIR/annotated_circuit_diagram.png" >/dev/null
fi
"$KICAD_CLI" pcb export svg -o "$RENDER_DIR/pcb_top.svg" \
  --layers "F.Cu,F.SilkS,Edge.Cuts" --page-size-mode 2 "$PCB_DIR/rfid_dog_lid.kicad_pcb"
"$KICAD_CLI" pcb export svg -o "$RENDER_DIR/pcb_bottom.svg" \
  --layers "B.Cu,B.SilkS,Edge.Cuts" --mirror --page-size-mode 2 "$PCB_DIR/rfid_dog_lid.kicad_pcb"

# Render 3D raytraced top/bottom previews
"$KICAD_CLI" pcb render --side top --width 1200 --height 900 \
  -o "$RENDER_DIR/pcb_top_3d.png" "$PCB_DIR/rfid_dog_lid.kicad_pcb"
"$KICAD_CLI" pcb render --side bottom --width 1200 --height 900 \
  -o "$RENDER_DIR/pcb_bottom_3d.png" "$PCB_DIR/rfid_dog_lid.kicad_pcb"

echo "PCB ERC/DRC & Gerber export complete:"
ls -lh "$FAB_DIR/rfid_dog_lid_gerbers.zip"
