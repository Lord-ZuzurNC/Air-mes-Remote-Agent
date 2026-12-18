# ARA rev 2.1 JLCPCB assembly

The fabrication data is in [gerbers/](gerbers/). Zip the contents of that directory for upload. Select a 79.95 × 29.30 mm four-layer, 1.0 mm board with the KiCad JLC7628 stack-up and 0.20 mm minimum via drills. The Excellon output includes separate plated and non-plated files. The FPC slot and two bezel post holes are drawn in the outline Gerber. The microphone acoustic hole is in the NPTH drill file.

Upload [BOM.csv](BOM.csv) and [CPL.csv](CPL.csv) for top-side assembly. The 67 CPL positions use absolute KiCad X and Y-up coordinates in millimetres, matching the fabrication origin. **Verify rotations in JLCPCB’s placement preview**, including pin 1 on ICs, the battery polarity, the display connector contacts, diode cathodes, the USB mouth and the four side actuators. Confirm J1 shell-tab soldering for its four plated slots. Verify live availability and manufacturers against the [purchasing table](../BOM_to_buy.md).

U1, MK1 and J2 are **DNP for JLCPCB, hand-fit** (J2 was out of stock at JLCPCB on 2026-12-18). Their BOM lines have blank order codes, and their references are absent from the CPL. Explicitly deselect them if the assembly portal suggests a match. Their copper, mask and paste apertures are available in the Gerbers for hand fitting. TP1–TP7 are bare pads.

Hot-air fit the chip-antenna Raytac module and the bottom-port TDK T5838 after PCBA; solder J2 with an iron. Orient the microphone to align the port with the Ø0.5 mm acoustic hole and keep paste and flux away from the aperture. Use the B.Cu test pads to flash the module before installing the display.

The electrical and geometry checks ran on the KiCad files. JLCPCB placement preview, order acceptance, assembled case fit and prototype electrical/RF measurements are pending.
