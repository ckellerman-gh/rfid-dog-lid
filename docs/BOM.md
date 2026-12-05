# Bill of Materials (BOM)

Estimated total electronics + hardware cost: **\$35–\$50** (including 5 custom PCBs, fasteners, and filament).

---

## 1. Core Electronics Modules

| Qty | Item | Recommended Spec / Notes | Est. Cost |
| :---: | :--- | :--- | :---: |
| 1 | **Arduino Nano V3** | 5V / 16 MHz ATmega328P (USB-C or Mini-B, with 2×15 pin headers). *Check CH340 driver if using a clone.* | \$4–\$6 |
| 1 | **WL-134 / WL-134A RFID Module** | 134.2 kHz ISO 11784/11785 **FDX-B** animal reader + included wire coil (`97 × 97 mm` or `~580 µH`). | \$15–\$22 |
| 1 | **High-Torque Metal-Gear Servo** | **DS3218 20kg (180° version)** recommended (`MG996R` also fits exact footprint). *Do NOT buy a 360° continuous-rotation or 270° servo without recalibrating.* Include a **25T servo horn**. | \$9–\$12 |
| 5 | **Custom Carrier PCB** | Upload `pcb/fab/rfid_dog_lid_gerbers.zip` to JLCPCB / PCBWay (2-layer, FR4, `1.6 mm`, standard `85 × 60 mm`). Minimum order is 5 boards. | \$2–\$5 + ship |
| 1 | **Power Supply (Pick Mode A or B)** | **Mode A (5V-DIRECT):** `5V 3A` DC wall adapter (`5.5 × 2.1 mm`, center-positive).<br>**Mode B (9V-REG, max RFID range):** Low-noise/linear `9V 2A–3A` wall adapter (`5.5 × 2.1 mm`, center-positive). | \$8–\$12 |

---

## 2. Carrier PCB Through-Hole Components

| RefDes | Qty | Value / Part | Footprint / Notes |
| :--- | :---: | :--- | :--- |
| `J_PWR_IN` | 1 | `5.5 × 2.1 mm` DC Barrel Jack | CUI `PJ-102AH` / `PJ-002A` (3-pin THT horizontal) |
| `D1` | 1 | `1N5822` (3A 40V Schottky Diode) | `DO-201AD` axial |
| `L1` | 1 | `100 µH` Radial/Axial Inductor | ≥ 500 mA rated (`5 mm` lead pitch, e.g. Fastron 07M) |
| `C1` | 1 | `470 µF 16V` Electrolytic Cap | Radial `D10 mm`, `5 mm` pitch |
| `C3` | 1 | `1000 µF 10V` (or `16V`) Low-ESR Electrolytic Cap | Radial `D10 mm`, `5 mm` pitch (absorbs servo startup current) |
| `C2`, `C4` | 2 | `100 nF` (0.1 µF) Ceramic Disc Cap | `5 mm` lead pitch |
| `R1` | 1 | `1 kΩ` ¼W Resistor | Axial (`10.16 mm` pitch) |
| `R2` | 1 | `10 kΩ` ¼W Resistor | Axial (`10.16 mm` pitch) |
| `R3`, `R4` | 2 | `330 Ω` ¼W Resistor | Axial (`10.16 mm` pitch) |
| `SW1` | 1 | `6 × 6 mm` 4-pin Tactile Pushbutton | Through-hole (`6.5 × 4.5 mm` pitch) |
| `D2` | 1 | `5 mm` LED (any color) | Standard THT `5 mm` LED |
| `U1` sockets | 2 | `1×15` Female Pin Headers (`2.54 mm`) | Lets you unplug the Arduino Nano cleanly |
| Headers | 1 strip | `2.54 mm` Male Pin Headers + 1× Jumper Shunt | Cut into `1×4` (`J_RFID`), `1×3` (`J_PWR`, `J_SERVO`, `J_IR`), `1×2` (`J_BTN`, `J_LED`) |
| *(Optional)* `J_BTN`, `J_LED` | 1 ea | Panel-mount tactile button + 5 mm LED bezel w/ 2-pin Dupont leads | Mounts in the rear enclosure holes if you want external button/LED access |
| *(Mode B only)* `U2`, `C5`, `C6` | 1 ea | `LM1084IT-5.0` (TO-220) + small clip-on heatsink + `10 µF 25V` (`C5`) + `22 µF 16V` (`C6`) | Leave **unpopulated** if using a 5V wall adapter (`Mode A`) |

---

## 3. Optional Safety & Range Upgrades

| Qty | Item | Notes |
| :---: | :--- | :--- |
| 1 | **30 mm 134.2 kHz FDX-B Collar Disc Tag** (~\$2) | **Recommended backup:** If your dog's shoulder microchip sits too far behind the bowl rim (>12 cm), clip this waterproof disc to the collar—works with the exact same WL-134 and firmware at ~15–22 cm range. |
| 1 | **5V IR Break-Beam Sensor Pair (`5 mm` LEDs)** (~\$3) | Slides into the `5.2 mm` front rim holes and plugs into `J_IR` (`+5V`, `GND`, `D7`). Set `ENABLE_IR_SAFETY = true` in `config.h` to enable snout anti-pinch sensing. |
| 1 | **Custom Coil Wire** (~15m of `26 AWG` / `0.4 mm` enameled magnet wire) | Only needed if you wind your own arch loop (`~580 µH`) instead of zip-tying the WL-134's included `97 × 97 mm` square coil onto the arch crown. |

---

## 4. Fasteners, Bowl & Filament

- **M3 Screws & Hex Nuts:**
  - `8 × M3 × 10 mm` (carrier PCB + WL-134 standoffs + servo horn coupler)
  - `12 × M3 × 16 mm` (base quadrant seam lugs, rear electronics bay, cover, side guards, linkage pins)
  - `2 × M3 × 25 mm` (lid hinge pins — lock with nyloc nuts or double-nutted standard M3 nuts so hinges spin freely)
  - `16 × M3` Hex Nuts (`M3` nyloc nuts recommended for the 2 linkage pins + 2 hinge pins)
  - `4 ×` Servo mounting screws (usually included with `DS3218`/`MG996R`, or `M3 × 12 mm` self-tapping)
- **Food Bowl:** Use your **203 mm top OD × 165 mm base OD × 80 mm tall** ceramic or melamine/plastic bowl. *(Never use a stainless-steel bowl near the RFID antenna—large metal bowls detune the 134.2 kHz field.)*
- **3D Printing Filament:** ~350–450 g of **PLA** (indoor dry kibble) or **PETG** (tougher, easier to wipe clean).
