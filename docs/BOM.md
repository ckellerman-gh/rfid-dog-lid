# Bill of Materials (BOM) & Ordering Guide

Estimated total electronics + hardware cost: **\$40–\$65** depending on whether you buy an official Arduino Nano (DigiKey) or a clone pack (Amazon) and whether you populate optional Mode B (`9V-REG`).

---

## Fast 3-Stop Ordering Workflow

No single store carries custom PCBs, specialized 134.2 kHz RFID readers, hobby RC servos, and board-level passives cheaply in one cart. The fastest way to order everything is **3 checkouts**:

1. **Custom Carrier PCB (JLCPCB / PCBWay):** Upload [`pcb/fab/rfid_dog_lid_gerbers.zip`](../pcb/fab/rfid_dog_lid_gerbers.zip) to [JLCPCB](https://jlcpcb.com/) (default settings: 2 layers, FR4, `1.6 mm`, qty 5).
2. **All PCB Components + 5V Adapter (+ Optional Official Nano) in ONE Upload (DigiKey):**
   - Download/use [`docs/digikey_bom.csv`](digikey_bom.csv).
   - Sign into [DigiKey](https://www.digikey.com/), open **My Lists** → **Upload a List**, upload `docs/digikey_bom.csv`, map `Qty`, `Manufacturer Part Number`, and `Designator`, and click **Add to Cart**. *(Remove the `A000005` row if ordering a cheaper Nano clone on Amazon, and optionally remove `U2`/`C5`/`C6` if sticking with Mode A `5V-DIRECT`.)*
3. **Hobby Modules + Fasteners (Amazon / AliExpress / eBay):** Grab the `WL-134` RFID module, `DS3218` servo, optional `30 mm` 134.2 kHz collar tag, and `M3` hardware kit using the direct search links below.

---

## 1. Core Electronics Modules & PCB Fabrication

| Qty | Item | Spec / Notes | Where to Order / Link |
| :---: | :--- | :--- | :--- |
| 5 | **Custom Carrier PCB** | Upload `pcb/fab/rfid_dog_lid_gerbers.zip` (2-layer, `85 × 60 mm`) | [JLCPCB](https://jlcpcb.com/) or [PCBWay](https://www.pcbway.com/) |
| 1 | **Arduino Nano V3** | 5V / 16 MHz ATmega328P (with headers). *Check CH340 driver if buying a clone.* | [DigiKey (`A000005`, official)](https://www.digikey.com/en/products/detail/arduino/A000005/2638580) or [Amazon Search (`Arduino Nano V3`)](https://www.amazon.com/s?k=Arduino+Nano+V3+ATmega328P) |
| 1 | **RDM6300 125 kHz RFID Module + Collar Tags** | `RDM6300` UART reader (`38.5 × 19 mm`, 5V) + included `125 kHz` wire coil + `125 kHz EM4100` collar keyfob/disc tags | [Amazon Search (`RDM6300 125kHz RFID`)](https://www.amazon.com/s?k=RDM6300+125kHz+RFID+module) & [Amazon Search (`125kHz EM4100 RFID tag`)](https://www.amazon.com/s?k=125kHz+EM4100+RFID+keyfob+tag) |
| 1 | **DS3218 20kg 180° Servo** | Metal-gear standard size (`MG996R` also fits). **Must be 180°** (not 270°/360°), include **25T horn**. | [Amazon Search (`DS3218 20kg 180 servo`)](https://www.amazon.com/s?k=DS3218+20kg+180+servo) |
| 1 | **5V 3A DC Wall Adapter** | `5.5 × 2.1 mm` center-positive (Mode A `5V-DIRECT`, included in `digikey_bom.csv`) | [DigiKey (`WSU050-3000`)](https://www.digikey.com/en/products/detail/triad-magnetics/WSU050-3000/4877772) or [Amazon Search (`5V 3A 5.5x2.1mm`)](https://www.amazon.com/s?k=5V+3A+5.5x2.1mm+power+adapter) |

---

## 2. Carrier PCB Through-Hole Components (Included in [`digikey_bom.csv`](digikey_bom.csv))

Every part below matches the exact lead pitch and KiCad footprint on `rfid_dog_lid.kicad_pcb`:

| RefDes | Qty | Value / Spec | Exact MPN | DigiKey Link |
| :--- | :---: | :--- | :--- | :--- |
| `J_PWR_IN` | 1 | `5.5 × 2.1 mm` DC Barrel Jack (`PJ-102AH`) | `PJ-102AH` | [Search `PJ-102AH`](https://www.digikey.com/en/products/result?keywords=PJ-102AH) |
| `D1` | 1 | `1N5822` 40V 3A Schottky (`DO-201AD`) | `1N5822G` | [Search `1N5822G`](https://www.digikey.com/en/products/result?keywords=1N5822G) |
| `L1` | 1 | `100 µH` 1.1A Radial Choke (`5.0 mm` pitch) | `RLB0914-101KL` | [Search `RLB0914-101KL`](https://www.digikey.com/en/products/result?keywords=RLB0914-101KL) |
| `C1` | 1 | `470 µF 16V` Electrolytic (`5.0 mm` pitch) | `UPW1C471MPD` | [Search `UPW1C471MPD`](https://www.digikey.com/en/products/result?keywords=UPW1C471MPD) |
| `C3` | 1 | `1000 µF 16V` Low-ESR Cap (`5.0 mm` pitch) | `EEU-FR1C102` | [Search `EEU-FR1C102`](https://www.digikey.com/en/products/result?keywords=EEU-FR1C102) |
| `C2`, `C4` | 2 | `100 nF (0.1 µF)` 50V Ceramic (`5.08 mm` pitch) | `C320C104K5R5TA` | [Search `C320C104K5R5TA`](https://www.digikey.com/en/products/result?keywords=C320C104K5R5TA) |
| `R1` | 1 | `1 kΩ` ¼W 1% Axial Resistor | `MFR-25FBF52-1K` | [Search `MFR-25FBF52-1K`](https://www.digikey.com/en/products/result?keywords=MFR-25FBF52-1K) |
| `R2` | 1 | `10 kΩ` ¼W 1% Axial Resistor | `MFR-25FBF52-10K` | [Search `MFR-25FBF52-10K`](https://www.digikey.com/en/products/result?keywords=MFR-25FBF52-10K) |
| `R3`, `R4` | 2 | `330 Ω` ¼W 1% Axial Resistor | `MFR-25FBF52-330R` | [Search `MFR-25FBF52-330R`](https://www.digikey.com/en/products/result?keywords=MFR-25FBF52-330R) |
| `SW1` | 1 | `6 × 6 mm` Tactile Switch (`6.5 × 4.5 mm`) | `B3F-1000` | [Search `B3F-1000`](https://www.digikey.com/en/products/result?keywords=B3F-1000) |
| `D2` | 1 | `5 mm` Red Status LED | `WP7113ID` | [Search `WP7113ID`](https://www.digikey.com/en/products/result?keywords=WP7113ID) |
| `U1` sockets | 2 | `1×15` Female Header (`2.54 mm`) | `PPPC151LFBN-RC` | [Search `PPPC151LFBN-RC`](https://www.digikey.com/en/products/result?keywords=PPPC151LFBN-RC) |
| Headers | 1 | `1×40` Male Breakaway Header (`2.54 mm`) | `PREC040SAAN-RC` | [Search `PREC040SAAN-RC`](https://www.digikey.com/en/products/result?keywords=PREC040SAAN-RC) |
| Shunt | 1 | `2.54 mm` Jumper Shunt (for `J_PWR`) | `QPC02SXGN-RC` | [Search `QPC02SXGN-RC`](https://www.digikey.com/en/products/result?keywords=QPC02SXGN-RC) |
| *(Mode B)* `U2` | 1 | `LM1084IT-5.0` Linear Regulator (`TO-220-3`) | `LM1084IT-5.0/NOPB` | [Search `LM1084IT-5.0/NOPB`](https://www.digikey.com/en/products/result?keywords=LM1084IT-5.0/NOPB) |
| *(Mode B)* `C5` | 1 | `10 µF 25V` Electrolytic (`2.5 mm` pitch) | `EEA-FC1E100` | [Search `EEA-FC1E100`](https://www.digikey.com/en/products/result?keywords=EEA-FC1E100) |
| *(Mode B)* `C6` | 1 | `22 µF 16V` Electrolytic (`2.5 mm` pitch) | `UVR1C220MDD1TD` | [Search `UVR1C220MDD1TD`](https://www.digikey.com/en/products/result?keywords=UVR1C220MDD1TD) |

*(Plus grab a short strip of **female-to-female 2.54 mm Dupont jumper wires** on Amazon when ordering your servo/Arduino/hardware so you can wire `J_RFID` to the `WL-134` board and extend the 2-wire coil cable.)*

---

## 3. Optional Safety, Range & Hardware Items

| Qty | Item | Notes | Link |
| :---: | :--- | :--- | :--- |
| 1 | **30 mm 134.2 kHz FDX-B Collar Disc Tag** | Recommended backup if implanted microchip range is short from the front deck | [Amazon Search (`134.2 kHz FDX-B 30mm tag`)](https://www.amazon.com/s?k=134.2+kHz+FDX-B+RFID+30mm+tag) or [AliExpress Search](https://www.aliexpress.com/w/wholesale-134.2khz-fdx-b-30mm-tag.html) |
| 1 | **5V IR Break-Beam Sensor (`5 mm`)** | Optional snout anti-pinch safety on `J_IR` (`ENABLE_IR_SAFETY = true`) | [Adafruit Product 2168](https://www.adafruit.com/product/2168) or [DigiKey Search `2168`](https://www.digikey.com/en/products/result?keywords=1528-1479-ND) |
| 1 | **4-Pin Female-to-Female Dupont Wires** | Connects `J_RFID` on PCB to `WL-134` (+ 2 wires to extend coil to front deck) | [Amazon Search (`female to female dupont jumper wire`)](https://www.amazon.com/s?k=female+to+female+dupont+jumper+wire) |
| 1 | **M3 Screw + Hex/Nyloc Nut Kit** | Needs `8× M3×10`, `14× M3×16`, `2× M3×25`, `16× M3` nuts (`12` hex + `4` nyloc; 8 fewer bolts & 8 fewer nuts than the old split design!) | [Amazon Search (`M3 screw and nyloc nut assortment`)](https://www.amazon.com/s?k=M3+screw+and+nyloc+nut+assortment+kit) |
| 1 | **9V 2A–3A Linear Wall Adapter** *(Mode B)* | Only needed if using Mode B (`J_PWR` 2–3 + `LM1084IT-5.0`) for maximum range | [DigiKey Search (`9V 2A 2.1mm adapter`)](https://www.digikey.com/en/products/result?keywords=9V+2A+2.1mm+power+adapter) |

---

## 4. Bowl & 3D Printing Notes
- **Food Bowl:** Sized for your **203 mm top OD × 165 mm base OD × 80 mm tall** ceramic or melamine/plastic bowl. *(Do not use a stainless-steel bowl—metal near the antenna detunes the 134.2 kHz field.)*
- **3D Printing Filament:** ~350–450 g of **PLA** or **PETG** printed in **4 plates** with **0% supports** on a **Bambu Lab P1S** (`256 × 256 mm`) using `cad/stl_plates/*.stl` (individual parts in `cad/stl/`).
