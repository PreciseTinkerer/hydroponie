# Hydroponics — Precise Tinkerer

Sources of a home-made hydroponic installation run by Home Assistant: 3D-printed parts, a custom circuit board,
ESPHome firmware and Home Assistant packages.

**Overview, 3D views and diagrams: https://precisetinkerer.com** (also in French: https://precisetinkerer.com/fr/)

## Contents

| Folder | Project | Site page |
|---|---|---|
| `models/scales` | Nutrient jug scales | [scales](https://precisetinkerer.com/projets/balances/) |
| `models/scale-display` | Scale with an e-paper display | [scales](https://precisetinkerer.com/projets/balances/) |
| `models/measuring-box` | Atlas Scientific measuring box (pH, conductivity, temperature) | [measuring box](https://precisetinkerer.com/projets/boite-mesure/) |
| `models/probe-stand` | Winter storage stand for the probes | [probe stand](https://precisetinkerer.com/projets/support-sondes/) |
| `models/nutrient-doser` | Nutrient doser (5 peristaltic pumps) | [nutrient doser](https://precisetinkerer.com/projets/doseur/) |
| `models/towers` | Hydroponic towers (OpenSCAD and SolidCraft scripts) | [towers](https://precisetinkerer.com/projets/tours/) |
| `models/standalone-tower` | Standalone tower (tank, pump, aeration, pots) | [standalone tower](https://precisetinkerer.com/projets/tour-autonome/) |
| `models/tunnel-2026` | 2026 growing tunnel: timber frame, netting, ten Dutch buckets (OpenSCAD) | [tunnel 2026](https://precisetinkerer.com/projets/tunnel-2026/) |
| `models/valve-box` | Valve box, drum selector | [valve box](https://precisetinkerer.com/projets/boite-vannes/) |
| `models/reservoir-board-box` | Enclosure of the reservoir board (SolidCraft scripts) | [reservoir board](https://precisetinkerer.com/projets/carte-reservoir/) |
| `models/components` | Purchased parts (screws, pumps, modules), linked into the assemblies | — |
| `models/tools` | Python modules shared by the build scripts | — |
| `kicad/reservoir-board` | Reservoir board, KiCad 9: schematic, PCB, JLCPCB fabrication files, generator scripts | [reservoir board](https://precisetinkerer.com/projets/carte-reservoir/) |
| `firmware` | ESPHome firmware: scales, Atlas Scientific probes, doser | — |
| `home-assistant/packages/hydroponics` | Home Assistant packages: reservoirs, dosing, probes, consumption, towers, log | — |

Each project has its `README.md`: dated design notes, dimensions, checks, pitfalls met along the way.
Some identifiers inside the files (part and feature names, code comments, KiCad texts) are still in French.

## Formats

- **`.sc`**: SolidCraft designs (a zip; `document.json` is readable). Assemblies link their parts and components
  by relative path: keep the folder tree as is.
- **`stl/*.3mf`**: parts ready to slice. **`step/`**: exchange with other CAD software.
- **`.scad`**: the tunnel is in OpenSCAD (`tunnel.scad`); it imports the purchased parts from `ref/*.3mf`, taken
  from the original assembly `ref/*.STEP`. Towers v2 also have their OpenSCAD source (`tour.scad`).
- **Printables**: four of these parts are published there with photos and print settings —
  [all parts](https://www.printables.com/@PreciseTinkerer_4917/models).

## Firmware

1. Copy `firmware/secrets.yaml.example` to `firmware/secrets.yaml` (ignored by git).
2. Fill in the WiFi and one API key per board (the command is in the file).
3. Compile and upload: `esphome run firmware/scale-grow.yaml`.

Checked with ESPHome 2026.11.

## Home Assistant packages

Put them in `packages/` with `homeassistant: packages: !include_dir_named packages`. They target the entities of
the original installation (ESPHome boards above, Shelly plugs, Zigbee valves): rename the entities before use.

## Safety

Water, pumps and electricity together. These files describe one particular installation; reuse them at your own
risk, without warranty (see the licences). Before filling with water, check the wiring and the level safeties of
your own build.

## Licences

| What | Licence |
|---|---|
| 3D models and their sources: `models/` (SolidCraft, 3MF, STEP, OpenSCAD, build scripts) | [Open Community License v1.1 + GAtt v1](LICENSES/LicenseRef-OCL-1.1-GAtt-1.txt) |
| Circuit board: `kicad/` | [CERN-OHL-S-2.0](LICENSES/CERN-OHL-S-2.0.txt) |
| Code: `firmware/`, `home-assistant/`, `kicad/` scripts, shared modules `models/tools/` | [MIT](LICENSES/MIT.txt) |
| `kicad/reservoir-board/3d/ESP32-C6-MINI-1.step` (Espressif) | [CC-BY-SA-4.0](LICENSES/CC-BY-SA-4.0.txt) with the [KiCad libraries exception](LICENSES/KiCad-libraries-exception.txt) |
| `models/components/hydraulics/kamoer-nkp-da-s06b.sc` (Adafruit) | [Adafruit licence](LICENSES/LicenseRef-Adafruit.txt) |

3D models, in short: print, modify and use them for yourself, yes; credit the original design (GAtt) and share
remixes under the same licence; selling prints, kits or derivatives: ask first. Same licence as on Printables.
File-by-file detail is in [`REUSE.toml`](REUSE.toml).
