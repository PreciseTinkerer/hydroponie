# 3D models missing from the KiCad 9 library (03-04/11/2026)

The KiCad footprints of these components point to models that neither the Debian package kicad-packages3d nor the
official repository (gitlab.com/kicad/libraries/kicad-packages3D, master branch) contains. Placed by
`../tools/modeles3d.py` (called by `../tools/carte.py`), path `${KIPRJMOD}/3d/`. View: https://precisetinkerer.com

```
  ESP32-C6-MINI-1.step            OFFICIAL Espressif model, github.com/espressif/kicad-libraries
                                  (3dmodels/espressif.3dshapes/ESP32-C6-MINI-1.STEP, version V1_20230711),
                                  CC-BY-SA 4.0 licence with the KiCad exception for boards that use it. File header edited.
                                  Offset (-6.55, -5.6, 0): the one of the Espressif footprint (-6.55, -8.3, 0.5),
                                  corrected for the 2.7 mm between its origin and the origin of the KiCad footprint, and z brought back to 0 (the module was floating).
  USB_C_HRO_TYPE-C-31-M-12.step   simplified, drawn by ../tools/modeles3d.py (coloured prisms, ../tools/step3d.py),
  JST_VH_S2P-VH_Horizontal.step   to the dimensions of the datasheets and of the KiCad footprints: correct envelope, no details.
  SW_XKB_TS-1187A.step            Used only for the 3D view (and a future enclosure): none of this goes to JLC.
  Fuse_2410_JFC2410.step
  PTC_1812.step, PTC_2920.step
```

No free model available for these parts without an account (SnapEDA, Ultra Librarian), and the EasyEDA API refuses
automated requests. A manufacturer model found later replaces one by changing `MODELES` in
`../tools/modeles3d.py` (file, offset, rotation).
