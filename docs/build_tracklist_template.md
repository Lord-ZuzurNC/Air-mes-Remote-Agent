# ARA — build tracklist template

This tracklist follows the [ARA rev 2 schematic](../models/pcb/SCHEMATIC.md), [purchasing reference](../models/pcb/BOM_to_buy.md) and [case files](../models/case/README.md).

## PCB and assembly

- [ ] Review the [JLCPCB files](../models/pcb/jlcpcb/README.md) for a four-layer, 1.0 mm board with top-side PCBA. Confirm part availability, quantity, orientation and J1 plated-slot handling in JLCPCB’s order preview.
- [ ] Order one Raytac MDBT50Q-1MV2 chip-antenna module and one TDK InvenSense MMICT5838-00-012 bottom-port mic for hot-air fitting, and one JST `S2B-PH-SM4-TB(LF)(SN)` battery header (LCSC `C295747`).
- [ ] Fit U1 and MK1 with hot air, and J2 with an iron. Align MK1’s acoustic port with the board drill and case chimney. Keep the port clear of flux and paste.
- [ ] Flash and verify through TP3–TP7 with a 2.54 mm-pitch SWD probe before installing the display. Verify regulated rails, USB enumeration, charging, speaker output and PDM input.
- [ ] Verify antenna performance with the display, battery, speaker and case fitted.

## Fabrication and mechanical

- [ ] Bare 2.13-inch 250 × 122 SSD1680 e-paper panel · Good Display `GDEY0213B74` · qty 1 · Good Display shop / AliExpress Good Display Official Store, code not checked.
- [ ] Protected 3.7 V 350 mAh Li-Po battery · EEMB `LP702030` · qty 1 · Amazon.fr `B095W1XHVY`.
- [ ] 20 × 14 mm, 4 Ω, 1 W speaker · Same Sky `CDS-20144` (solder pads) or `CDS-20144-L100` (wire leads) · qty 1 · DigiKey `102-3542-ND` (pad version) or Farnell `4814237` (wired version).
- [ ] Speaker leads to TP1/TP2, 28–30 AWG, about 15 mm each after trimming · Generic hookup wire or factory leads on `CDS-20144-L100` · qty 2 · Electronics supplier, code not checked, or supplied with Farnell `4814237`.
- [ ] M2 × 0.4 × 8 mm machine screws, pan or cheese head, head Ø ≤ 3.9 mm, Phillips or Pozidriv · B&F `MPMS 002 0008 PH` (DigiKey `H739-ND`) or Multicomp Pro `MP007336` (Farnell `3755262`) · qty 2.
- [ ] M2 × 0.4 brass heat-set threaded inserts for PETG · Insert model/outer dimensions to be selected · qty 2 · 3D-print hardware supplier, code not checked.
- [ ] Display backing foam pad, about 59 × 29 mm for a 0.32 mm compressed gap · Material and free thickness to be selected · qty 1 · Foam supplier, code not checked.
- [ ] Microphone acoustic gasket · Geometry and material to be selected · qty 1 · Gasket supplier or cut from sheet, code not checked.
- [ ] Speaker gasket · Geometry and material to be selected · qty 1 · Gasket supplier or cut from sheet, code not checked.
- [ ] PETG filament for bottom shell and bezel · Generic PETG, `ara_bottom_shell.stl` and `ara_bezel.stl` · qty 1 print set, about 17 g before waste · Filament supplier, code not checked.

The case bosses still have a Ø1.7 mm tapping pilot and must be resized for the selected heat-set inserts. The boss resize is pending. Check battery plug fit and polarity against J2 (pad 1 positive, pad 2 ground), and verify the panel's controller, FPC contact side and folded pin order before assembly.

## Tools & consumables

### Soldering

- [ ] Temperature-controlled soldering iron · Bakon `BK605D` · qty 1 · Electronics supplier.
- [ ] Hot-air rework station · Bakon `BK858S` · qty 1 · Electronics supplier.
- [ ] No-clean liquid rosin flux · BEEYUIHF `#923`, 30 mL · qty 1 bottle · Amazon.fr, code not checked.
- [ ] Lead-free solder paste, Sn42Bi58, 138 °C · BEEYUIHF, 20 g, MPN not shown · qty 1 container · Amazon.fr, code not checked.
- [ ] Lead-free 0.6 mm flux-core solder wire · Sn99.3Cu0.7, MPN not shown · qty 1 spool · Amazon.fr, code not checked.
- [ ] Desoldering braid · 1.0–3.5 mm widths, MPN not shown · qty 1 set · Amazon.fr, code not checked.
- [ ] Tip-cleaning kit · Brass wool, holder and sponge, MPN not shown · qty 1 kit · Amazon.fr, code not checked.
- [ ] SMD soldering practice board and components (optional) · Generic SMT/SMD practice kit · qty 1 kit · Electronics supplier or AliExpress, code not checked.
- [ ] Solder-fume extractor · Model to be selected · qty 1 · Bench-tool supplier, code not checked.

### Measuring

- [ ] Digital multimeter · ANENG `681` · qty 1 · Amazon.fr, code not checked.
- [ ] 150 mm digital caliper · Kynup 150 mm, MPN not shown · qty 1 · Amazon.fr, code not checked.

### Ease of life

- [ ] PCB holder · Goobay `51220` · qty 1 · Amazon.fr, code not checked.
- [ ] Benchtop 10× magnifier lamp on stand · ARTDOT 10×, MPN not shown · qty 1 · Amazon.fr, code not checked.
- [ ] Round-tip ESD tweezers · TOPLIA `PT04-008` · qty 1 · LCSC, code not checked.
- [ ] Straight ultra-fine ESD tweezers · TOPLIA `PT04-007` · qty 1 · LCSC, code not checked.
- [ ] 99.9% isopropyl alcohol · EQM `ECO-301` · qty 1 bottle · Amazon.fr, code not checked.
- [ ] High-temperature polyimide tape (Kapton-type) · Gebildet assorted widths, MPN not shown · qty 1 roll or set · Amazon.fr, code not checked.
- [ ] Cutting pliers · HOUSERAN 3-piece set, MPN not shown · qty 1 set · Amazon.fr, code not checked.
- [ ] ESD work mat and wrist strap · Groundable kit, model to be selected · qty 1 kit · Bench-tool supplier, code not checked.
- [ ] Heat-resistant silicone work mat · Model to be selected · qty 1 · Bench-tool supplier, code not checked.

### Programming

- [ ] SWD debug probe and target leads for first flash of the module · Raspberry Pi Pico running debugprobe firmware or SEGGER J-Link EDU Mini · qty 1 setup · Raspberry Pi reseller or SEGGER distributor, code not checked.
- [ ] USB-C data cable for the pendant · USB-C data-capable cable, model to be selected · qty 1 · Cable supplier, code not checked.

### Printing/assembly

- [ ] M2 heat-set insert tip for soldering iron · Model to match selected inserts and iron · qty 1 · 3D-print hardware supplier, code not checked.
- [ ] Screwdriver matching the case screws · PH0 for Phillips, PZ0 for Pozidriv · qty 1 · Hand-tool supplier, code not checked.
- [ ] PETG-capable 3D printer access · Printer or print service to be selected · qty 1 print job · Makerspace or print service, code not checked.
