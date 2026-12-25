# 134.2 kHz RFID Dog Food Lid

A cat-proof, RFID-gated dog food bowl cover sized for a medium-to-large dog bowl (**203 mm top OD × 165 mm base OD × 80 mm tall**). When your dog approaches, a **WL-134 (134.2 kHz FDX-B)** reader detects your dog's implanted microchip (or an optional 134.2 kHz collar disc tag) and smoothly opens a recessed lid via an **Arduino Nano** and high-torque metal-gear servo.

---

## Key Design Highlights

1. **Cat-Proof Mechanics (`cad/`)**
   - **Recessed lip (`11 mm` tall):** The closed lid sits flush *inside* the base collar rim so cat paws cannot pry underneath the edge.
   - **Near-over-center 4-bar linkage:** At the closed position, the servo horn and push-rod align nearly straight through the servo shaft, transferring upward prying loads into the servo shaft bearing instead of back-driving the gears.
   - **Bambu Lab P1S (`256 × 256 × 256 mm`) full-plate ready — 0% supports:** Monolithic 1-piece `base_tray.stl` and `lid.stl` eliminate split seams. All **10 individual `.stl` files** pack onto **4 pre-arranged P1S plates** (`cad/stl_plates/`), redesigned with 45° gussets, peaked sockets, open slide-in M3 nut slots, teardrop bores, and a gabled crank hood.
   - **Metal-free in-line RFID antenna deck:** Horizontal front deck sits in line with the bowl rim right beneath your dog's neck/collar, supported by floor legs and printed snap-barbs (no overhead bar, no steel screws near the 134.2 kHz coil).
2. **Low-Noise Carrier PCB (`pcb/`)**
   - `85 × 60 mm` 2-layer **100% through-hole** KiCad board with a solid bottom ground plane and a ready-to-order JLCPCB/PCBWay Gerber zip (`pcb/fab/rfid_dog_lid_gerbers.zip`).
   - Includes a `100 µH + 470 µF + 100 nF` **LC pi-filter** for the WL-134, a `1000 µF` servo bulk capacitor, and a **3-pin `J_PWR` jumper** supporting both simple **5V direct** and ultra-quiet **9V linear-regulated** (`LM1084IT-5.0`) operation.
3. **Zero-Dependency Arduino Firmware (`firmware/`)**
   - **Hardware Timer1 PWM (`D9`):** Drives the servo purely in silicon at exact 50 Hz (`0.5 µs` resolution) so `SoftwareSerial` RFID interrupts never cause servo jitter.
   - **Smoothstep easing & anti-pinch safety:** Gently opens/closes, holds a 5-second grace timer after your dog steps away, and immediately reverses if your dog returns (or an optional IR break-beam trips).
   - **4-tag EEPROM store + Serial CLI:** Pair tags with a 3-second button hold and calibrate exact closed/open angles in Arduino IDE Serial Monitor (`115200 baud`).

---

## Repository Layout

| Path | Contents |
| :--- | :--- |
| [`cad/`](cad/) | Parametric OpenSCAD sources (`params.scad` for bowl sizing) + [`export_stls.sh`](cad/export_stls.sh) |
| [`cad/stl/`](cad/stl/) | 10 ready-to-print binary `.stl` files (0% supports, monolithic `base_tray` & `lid`) |
| [`cad/stl_plates/`](cad/stl_plates/) | 4 pre-arranged Bambu Lab P1S (`256 × 256 mm`) combined build plates |
| [`pcb/`](pcb/) | Reproducible KiCad 10 project generator (`generate_pcb.py`), schematic, PCB, and [`export_gerbers.sh`](pcb/export_gerbers.sh) |
| [`pcb/fab/rfid_dog_lid_gerbers.zip`](pcb/fab/rfid_dog_lid_gerbers.zip) | Ready-to-upload JLCPCB / PCBWay Gerber + Excellon drill archive |
| [`firmware/rfid_dog_lid/`](firmware/rfid_dog_lid/) | Arduino Nano sketch (`.ino` + modular C++ headers, no external libraries needed) |
| [`firmware/tests/`](firmware/tests/) | Host C++ unit tests for FDX-B parser, EEPROM store, and feeder state machine |
| [`docs/BOM.md`](docs/BOM.md) | Complete Bill of Materials with component specs and approximate prices |
| [`docs/WIRING_AND_ASSEMBLY.md`](docs/WIRING_AND_ASSEMBLY.md) | 3D printing, PCB soldering, smoke tests, mechanical assembly, and calibration guide |

---

## Quick Start Checklist

1. **Order Parts & PCBs:** Follow [`docs/BOM.md`](docs/BOM.md) and upload `pcb/fab/rfid_dog_lid_gerbers.zip` to JLCPCB/PCBWay (default 2-layer FR4, 1.6 mm).
2. **3D Print Parts (4 P1S Plates, 0% Supports):** Import the 4 files in `cad/stl_plates/` into Bambu Studio (`0.20 mm` layers, 3 walls, 20% Gyroid infill, **0% supports**; set **40%** per-object infill on `linkage_arm` & `servo_horn_coupler` on Plate 2).
3. **Solder & Smoke-Test PCB:** Solder through-hole parts, set `J_PWR` jumper, and verify `5.0 V` with a multimeter *before* plugging in the Arduino Nano or WL-134.
4. **Flash & Calibrate:** Open `firmware/rfid_dog_lid/rfid_dog_lid.ino` in Arduino IDE, upload to **Arduino Nano (ATmega328P)**, calibrate `cal closed` / `cal open` at `115200 baud`, and hold the Learn button for 3 seconds to scan your dog's microchip or collar tag.
