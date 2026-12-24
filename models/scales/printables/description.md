# Smart scale for 5 L nutrient jugs – TAL220 + NAU7802 + XIAO ESP32-C6 (ESPHome / Home Assistant)

WiFi scale that sits under a 5 L jug and tells Home Assistant how much liquid is left, in grams **and** in litres. Load cell, 24-bit ADC and XIAO ESP32-C6 all live inside the base: one USB-C cable, nothing else. A version with an e-paper display also exists: [smart scale with display](https://www.printables.com/model/1883493).

**Build guide, wiring, firmware and calibration: [precisetinkerer.com/projets/balances](https://precisetinkerer.com/projets/balances/#version-without-a-display-v11)**
Sources (3D models and ESPHome firmware): [github.com/PreciseTinkerer/hydroponie](https://github.com/PreciseTinkerer/hydroponie)

## Print

| File | Material | Notes |
|---|---|---|
| `base_ASA.stl` | ASA / PETG | bottom on the bed |
| `xiao_retainer_ASA.stl` | ASA / PETG | **on its side, as exported** |
| `lid_ASA.stl` | ASA / PETG | roof on the bed (already flipped) |
| `tray_ASA.stl` | ASA / PETG | rim up |
| `spacer_8mm_ASA.stl` | ASA / PETG | **100 % infill**: it carries the load |
| `mat_TPU.stl` | TPU 95A | skin on the bed; goes into the tray ribs down |

No supports. ASA: 0.2 mm layers, 4 perimeters, 40 % gyroid. TPU: 3 perimeters, 3 top/bottom layers, 20 % gyroid, slow. No PLA: it creeps under the load and the zero drifts.

**Print the test pieces first** (`test_*.stl`, a few minutes each): they check the fits on your printer.

## Hardware

TAL220 10 kg load cell, Adafruit NAU7802 (4538), Seeed XIAO ESP32-C6, Qwiic cable, 2 × M5×20, 2 × M4×20, 4 magnets 19 × 9 × 4.6 mm (optional), USB-C cable and 5 V supply.

## License

3D model: Open Community License v1.1 + GAtt. Firmware (on GitHub): MIT.
