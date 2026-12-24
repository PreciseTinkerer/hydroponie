# Atlas Scientific i4 InterLink enclosure – pH / EC / RTD + XIAO ESP32-C6 (ESPHome)

Slim enclosure for an **Atlas Scientific i4 InterLink** with EZO-pH, EZO-EC and EZO-RTD circuits, plus a **XIAO ESP32-C6** that sends the readings to Home Assistant. 23 × 81 × 134 mm, no screws inside, four SMA sockets on the front with the probe names engraved above them. Running in my hydroponic setup.

**Wiring, firmware and calibration: [precisetinkerer.com/projets/boite-mesure](https://precisetinkerer.com/projets/boite-mesure/)**
Sources (3D models and ESPHome firmware): [github.com/PreciseTinkerer/hydroponie](https://github.com/PreciseTinkerer/hydroponie)

## Print

| File | Notes |
|---|---|
| `body_with_names_ASA.3mf` | two parts, body and names: one colour, or a second filament for the names |
| `lid_ASA.3mf` | as exported |
| `xiao_retainer_ASA.3mf` | as exported |

No supports. ASA (PETG indoors), 0.2 mm layers, 4 perimeters, 40 % gyroid.

`boite_mesure_assemblage.step`: printed parts and magnets assembled, one named body each.

## Hardware

Atlas i4 InterLink with EZO-pH, EZO-EC and EZO-RTD (switched to I²C first), Seeed XIAO ESP32-C6, 3 magnets 19 × 9 × 4.6 mm or 2 countersunk screws Ø 4 (optional), USB-C cable and 5 V supply.

## License

3D model: Open Community License v1.1 + GAtt. Firmware (on GitHub): MIT.
