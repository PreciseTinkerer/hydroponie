# Smart scale with e-paper display for 5 L jugs – TAL220 + NAU7802 + XIAO ESP32-C6 (ESPHome)

WiFi scale that sits under a 5 L jug and shows the litres left on a 2.13" e-paper display, while sending mass and volume to Home Assistant. Five of them run under the nutrient jugs of my hydroponic setup. Version without a display: [smart scale for 5 L jugs](https://www.printables.com/model/1870719).

**Build guide, wiring, firmware and calibration: [precisetinkerer.com/projets/balances](https://precisetinkerer.com/projets/balances/)**
Sources (3D models and ESPHome firmware): [github.com/PreciseTinkerer/hydroponie](https://github.com/PreciseTinkerer/hydroponie)

## Print

| File | Notes |
|---|---|
| `base_ASA.3mf` | bottom on the bed |
| `lid_ASA.3mf` | already flipped |
| `tray_ASA.3mf` | rim up |
| `spacer_8mm_ASA.3mf` | **100 % infill**: it carries the load |
| `xiao_retainer_ASA.3mf` | on its side, as exported |

No supports. ASA (PETG indoors), 0.2 mm layers, 4 perimeters, 40 % gyroid. No PLA: it creeps under the load and the zero drifts.

**Print the test pieces first** (`test_*.3mf`, a few minutes each): they check the fits on your printer.

`balance_ecran_assemblage.step`: printed parts and magnets assembled, one named body each.

## Hardware

TAL220 10 kg load cell, Adafruit NAU7802 (4538), Seeed XIAO ESP32-C6, WeAct Studio 2.13" black/white e-paper with its 8-wire ribbon, Qwiic cable, 2 × M5×20, 2 × M4×20, 4 magnets 19 × 9 × 4.6 mm (optional), USB-C cable and 5 V supply.

## License

3D model: Open Community License v1.1 + GAtt. Firmware (on GitHub): MIT.
