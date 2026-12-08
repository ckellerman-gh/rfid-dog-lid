# 3D Printing, PCB Assembly & Calibration Guide

## 1. 3D Printing Instructions (220 × 220 mm Bed)

Every `.stl` in `cad/stl/` is pre-oriented and verified `≤ 209.6 × 204.0 × 125.0 mm`, so a library or home `220 × 220 mm` printer (Ender 3, Prusa MK4, Bambu A1/P1/X1) can print every piece flat without scaling.

| Setting | Recommendation |
| :--- | :--- |
| **Material** | **PETG** (preferred for toughness & wipe-downs) or **PLA** |
| **Layer Height** | `0.20 mm` |
| **Walls / Perimeters** | `3` walls (gives strong M3 screw bosses and hinge knuckles) |
| **Infill** | `20%` Gyroid or Grid (`40%` for `linkage_arm.stl` and `servo_horn_coupler.stl`) |
| **Supports** | **None** for `lid_front`, `antenna_arch`, `antenna_clips`, `linkage_arm`, `servo_horn_coupler`, `side_guards`, `electronics_cover`. Use **touching buildplate only** on `base_*` (for side nut traps) and `lid_rear` (for hinge knuckles). |

**Print Checklist (14 files):**
- `base_front_left.stl`, `base_front_right.stl`, `base_rear_left.stl`, `base_rear_right.stl`
- `electronics_bay.stl`, `electronics_cover.stl`
- `lid_front.stl`, `lid_rear.stl`
- `side_guard_left.stl`, `side_guard_right.stl`
- `linkage_arm.stl`, `servo_horn_coupler.stl`
- `antenna_arch.stl`, `antenna_clips.stl`

---

## 2. Soldering & Power Mode Setup (Carrier PCB)

1. **Choose Power Mode (`J_PWR`):**
   - **Mode A (`5V-DIRECT`, simplest):** Leave `U2` (`LM1084IT-5.0`), `C5`, and `C6` **unpopulated**. Place the jumper shunt across **`J_PWR` pins 1–2**. Use a **5V 3A** DC adapter.
   - **Mode B (`9V-REG`, maximum RFID range):** Solder `U2` (`LM1084IT-5.0` + heatsink), `C5` (`10 µF`), and `C6` (`22 µF`). Place the jumper shunt across **`J_PWR` pins 2–3**. Use a clean **9V 2A–3A** DC adapter. *(Feeds 9V to WL-134 and quiet linear 5V to Nano + Servo.)*
2. **Solder shortest-to-tallest:**
   - Resistors (`R1` 1k, `R2` 10k, `R3` 330Ω, `R4` 330Ω) → Diode `D1` (`1N5822`, match cathode band to `K` silkscreen!) → `SW1` & `D2` (long leg `+` toward `J_LED` / away from flat side) → Ceramic caps (`C2`, `C4`) → Pin headers (`J_RFID`, `J_PWR`, `J_SERVO`, `J_IR`, `J_BTN`, `J_LED`, and two `1×15` female sockets for `U1`) → Inductor `L1` → Electrolytic caps (`C1`, `C3`, `C5`, `C6`, verify `+` markings!) → Barrel jack `J_PWR_IN`.
3. **Mandatory Multimeter Smoke Test (Before Inserting Nano or WL-134!):**
   - Plug in your DC wall adapter with **nothing plugged into `U1`, `J_RFID`, or `J_SERVO`**.
   - Measure **GND to +5V (`U1` pin 27)** → must read **`5.0 V ± 0.2 V`**.
   - Measure **GND to `J_RFID` pin 1 (`V_RFID`)** → must read **`~4.7 V`** (Mode A) or **`~8.7 V`** (Mode B).
   - Unplug power before inserting the Arduino Nano (`USB` end facing the rear edge `J_PWR_IN` side!) and plugging in the `WL-134` cable.

---

## 3. Wiring Connections

| PCB Header | Connects To |
| :--- | :--- |
| **`J_RFID` (1..4)** | **RDM6300 (125 kHz, 5V Mode A):** `1: +V_RFID (5V)` → `P1.5 (+5V)` • `2: D5` → *NC* • `3: RFID_TX` → `P1.1 (TX)` • `4: GND` → `P1.4 (GND)` *(If using WL-134, connect `D5` to `RST`.)* |
| **`J_SERVO` (1..3)** | Standard 3-pin servo plug: `1: GND` (Brown/Black) • `2: +5V` (Red) • `3: PWM` (Orange/Yellow) |
| **`J_BTN` (1..2)** | Optional rear-panel Learn/Manual-Open button (wired in parallel with onboard `SW1`) |
| **`J_LED` (1..2)** | Optional rear-panel 5 mm Status LED (wired in parallel with onboard `D2`) |
| **`J_IR` (1..3)** | *(Optional)* 5V IR break-beam receiver: `1: +5V`, `2: GND`, `3: Signal → D7` (transmitter connects across `+5V`/`GND`) |

> **Tip:** Route the 2-wire `L1`/`L2` antenna coil cable cleanly out the left side slot of `electronics_bay`, away from the servo motor wires on the right.

---

## 4. Mechanical Assembly

1. **Base Tray:** Join the 4 `base_*` quadrants using `M3 × 16` screws and nuts through the bottom seam lugs.
2. **Lid & Hinges:** Join `lid_front` and `lid_rear` along the lap seam using `4 × M3 × 10` screws/nuts. Mount the lid to the rear hinge towers with `2 × M3 × 25` bolts and nyloc nuts (snug, not tight—lid must swing effortlessly by hand).
3. **Electronics Bay & Servo:**
   - Mount the `WL-134` on the far-left standoffs (`M3 × 10`), the carrier PCB on the center `77 × 52 mm` standoffs (`M3 × 10`), and the `DS3218`/`MG996R` servo on the right cradle with its output shaft facing `+X` (right).
   - Bolt `servo_horn_coupler.stl` onto your servo horn, **leave the horn off the servo spline for now**, and bolt `electronics_bay` to the rear of `base_tray` (`4 × M3 × 16`).
4. **Side Guards & In-Line Antenna Deck:**
   - Bolt `side_guard_left` and `side_guard_right` to the base bosses (`M3 × 16`).
   - Drop the stock `97 × 97 mm` `WL-134` coil into the underside recessed pocket of `antenna_arch` (or wind ~55–65 turns of `26 AWG` magnet wire around the underside perimeter groove to match `~580 µH`), snap the protective underside cover plate from `antenna_clips.stl` over the coil, route the twisted lead along the left side slot back to `electronics_bay`, and slide the deck tenons horizontally into the front sockets of `base_tray` until the printed lock barbs click.

---

## 5. Flashing Firmware & Servo Calibration

1. Open `firmware/rfid_dog_lid/rfid_dog_lid.ino` in **Arduino IDE**.
2. Select **Tools → Board → Arduino Nano** and **Processor → ATmega328P** (try *Old Bootloader* if upload fails on a clone Nano).
3. **Upload** with the servo horn **disconnected** from the spline.
4. Open **Serial Monitor** at **`115200 baud`** (`Newline` line ending) and send `close`:
   - The servo moves to its default closed angle (`850 µs`).
   - Hold the food lid fully closed and slide the `servo_horn_coupler` onto the spline pointing **straight up toward the lid crank pin** (`~106°`), then link the crank pin and horn pin with `linkage_arm.stl` (`M3 × 16` + nyloc nuts).
5. Fine-tune endpoints over Serial Monitor so the servo never buzzes or stalls against hard stops:
   - `cal closed 880` (adjust until lid sits flush inside the rim without straining)
   - `cal open 2100` (adjust until lid opens ~85° cleanly)
6. **Pair Your Dog's Microchip or Collar Tag:**
   - Hold the Learn button (`SW1` / panel button) for **3 seconds** until the Status LED blinks rapidly (`LEARN_WAIT`).
   - Hold your dog's collar/neck (or a 134.2 kHz collar disc) directly above the front antenna deck. As soon as a valid tag decodes, the LED turns solid, the tag saves to EEPROM, and the lid opens!
   - *(Hold button 10 seconds at any time to wipe all saved tags, or use `list` / `clear` in Serial Monitor.)*

---

## 6. Testing Implanted Microchip Range vs. Collar Tag

- **Test implanted microchip first:** Hold the `WL-134` coil directly near your dog's shoulder blades while watching Serial Monitor (`115200 baud`). You should see `RFID: <country>-<id> [UNKNOWN]` (or `[AUTH]`).
- **If shoulder distance is >10 cm when your dog eats:** No soldering or code changes are needed—just clip a **30 mm 134.2 kHz FDX-B collar disc tag** onto your dog's collar and learn it as a second tag (firmware supports up to 4 tags).
- **Power supply tip:** If read distance suddenly drops to 1–2 cm, swap out noisy cheap USB/switching bricks for a linear 9V supply in Mode B (`9V-REG`).
