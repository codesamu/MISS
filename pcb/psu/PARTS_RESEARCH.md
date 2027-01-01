# PSU board — part sourcing research (EU / Austria, cheapest)

Date: 2026-12-29. Board: `pcb/psu`, BOM: `psu_bom.csv` (25 lines, 44 parts).

**You already have:** `R1, R3` (10 kΩ 0805) and `U1` (ESP32 DevKitC 38-pin).
They are not in the order lists below.

**Changed on the board today:** `F1` is now the small SMD fuse
`SMFS1206P400` (1206, 4 A time-lag, 32 V DC) on footprint
`Fuse:Fuse_1206_3216Metric`. The 5 × 20 mm fuse holder is removed.

> **Rev 5 (30 Dec 2026) switch-channel parts — used instead of the 4 big switches:** `SW1`–`SW4` = `EG1218` (E-Switch SPDT slide switch, 0.2 A 30 V DC; Mouser no. `612-EG1218`, MPN `EG1218`; the earlier `EG1218A` was dropped, see note below); `Q2`, `Q3` = `IPD50P04P4L11ATMA2` (TO-252 P-MOSFET, 2 more for Q1/Q2/Q3 total 3); `Q4`, `Q5` = `MMFTP3334K` (Diotec Semiconductor, SOT-23 P-MOSFET; pinout 1 = G, 2 = S, 3 = D; Mouser no. `637-MMFTP3334K`) ; `R11`–`R14` = 100 kΩ 1 % 0603 (`RC0603FR-07100KL`). Status LEDs D2–D6 are direct (not switched); `SW3` switches only the WS2812 strip via `Q5`. Estimated channel cost ≈ €7.4, saving ≈ €5.4 against the four 5 A switches (estimate; Mouser live check blocked). **Why this design: see `DESIGN_NOTES_SWITCHES.md`.** The old 500-series switch notes below are kept for reference only.
>
> **Mouser BOM line for the switch (30 Dec 2026):** The Mouser BOM tool did **not** match the switch with `612-EG1218A` (first test: "No Match Found For 612-EG1218A") nor with only the MPN `EG1218A` + Mfr `E-Switch` (second test: "No Match Found For N/A N/A"). So the switch was changed to the standard `EG1218` (same footprint, same 0.2 A 30 V DC rating; `EG1218A` differs only in a longer actuator). `psu_bom_mouser.csv` now has **Mouser no. `612-EG1218`**, MPN `EG1218`, Mfr `E-Switch`. Mouser data from E-Switch's distributor stock feed via oemsecrets (30 Dec 2026; Mouser blocks this machine): `612-EG1218` = MPN `EG1218`, 8,730 in stock, MOQ 1, US$0.72 at 1 pc (the old `612-EG1218A`: 1,985 in stock, US$0.81). If the Mouser BOM tool still does not match `EG1218`, Mouser EU likely does not carry the E-Switch EG series; in that case the switch must be bought elsewhere (DigiKey `EG1218` had 42,065 in stock; Heilind Europe 5,245; Farnell UK 54,783) or replaced by another small SPDT slide switch.

## How this was checked

- **Live checked:** `reichelt.com/de/en` (German shop, ships to Austria;
  product number, price and stock text below are from the shop pages on
  29 Dec 2026) and `roboter-bausatz.de` (ESP32 board, not needed now).
- **Minimum order quantity (MOQ) at Reichelt:** every product checked has a
  quantity field that accepts **1 piece** (`min=0`, no step, placeholder
  "One item"). So there is **no minimum quantity** for these items — you can
  order 1 piece or 10 pieces of each. Reichelt has price breaks for larger
  quantities ("Larger quantities" page); the unit price can go down at
  checkout — not checked here.
- **Could not check live from this machine:** Mouser, DigiKey, TME, Conrad,
  Botland, Farnell, e-tec.at (automated access blocked). Their MOQ, price
  and stock are **not verified**. Typical rule: Mouser/DigiKey sell cut tape
  from 1 pc, but some parts have an MOQ (10 / 100 / full reel) — check the
  basket before you pay. Search links with the exact MPN are below.
- Prices are the shop prices in EUR. Reichelt shows prices incl. VAT for the
  selected country at checkout; Austrian VAT and shipping are added at
  checkout. Stock and prices change — confirm before you pay.

## Mouser basket list (copy the Part No. / keyword into mouser.at search)

Quantities include spares. 23 lines, 124 pieces. R1/R3 (10 kΩ) and U1 (ESP32)
are left out — you have them. No Mouser prices here: Mouser blocks this machine.

`psu_bom_mouser.csv` uses the column names that Mouser's BOM tool maps by itself:
`Mouser Part Number`, `Mfr Part Number`, `Mfr Name`, `Quantity 1`. A column named
`Quantity` is not recognised and every line stays at 1. Mouser has no field for
reference designators; the refs are written in the description.

| Ref | Qty | Part No. / keyword for Mouser search | Note |
|---|---|---|---|
| C1, C2 | 4 | `CL31B106KBHNNNE` | 10 µF 50 V 1206 X7R. If out of stock: `CL31A106KBHNNNE` (X5R). |
| C3, C13 | 10 | `C0603C104K5RACTU` | 100 nF 50 V 0603 X7R |
| C4 | 5 | `885012206065` (Mouser no. 710-885012206065) | 10 nF 0603, Wurth (old soft-start cap; now replaced by the 200 kΩ RT resistor `RC0603FR-10200KL`) |
| C5 | 5 | `GRM1885C1H222JA01D` | 2.2 nF 50 V 0603 C0G (V3 fix; was 2.7 nF `GRM1885C1H272JA01D`) |
| C6, C7, C8 | 4 | `CL32B226KAJNNNE` | 22 µF 25 V 1210 X7R |
| C9 | 2 | `EEU-FR1C102` | 1000 µF 16 V |
| C12 | 5 | `GRM21BR61E106KA73L` | 10 µF 25 V 0805. The BOM part `CL21B106KAFNNNE` has no listing on Octopart; use this Murata part. |
| D1 | 5 | `BZT52C12-7-F` (Mouser no. 621-BZT52C12-F) | 12 V zener SOD-123 |
| D2–D6 | 10 | `150080GS75000` (Mouser no. 710-150080GS75000) | green LED 0805, Wurth. Mouser does not list `KP-2012SGC`; this is the BOM alternative. |
| F1 | 10 | `SF-1206SP400-2` (Mouser no. 652-SF-1206SP400-2) | Bourns 1206 time-lag 4 A, 32 V DC (confirmed in the Bourns datasheet). The exact board part `SMFS1206P400` is not listed at Mouser. Do **not** take a fast-acting fuse. |
| J1 | 2 | `PJ-002AH` (Mouser no. 490-PJ-002AH) | barrel jack 5.5×2.1 |
| J2–J5 | 6 | `61300311121` (Mouser no. 710-61300311121) | Wurth 1×3 pin header 2.54 mm |
| J6 | 2 | `61301221121` (Mouser no. 710-61301221121) | Wurth 2×6 pin header 2.54 mm |
| L1 | 2 | `SRP1038A-3R3M` | Bourns 3.3 µH |
| Q1 | 2 | `IPD50P04P4L11ATMA2` (or `IPD50P04P4L11ATMA1`) | Infineon P-FET TO-252 |
| R2 | 10 | `RC0805FR-0752K3L` | 52.3 kΩ 1 % 0805 |
| R4 | 10 | `RC0805FR-0747KL` | 47 kΩ 1 % 0805 |
| R5 | 5 | `RC0805FR-07330RL` | 330 Ω 0805 |
| R6 | 5 | `RC0805FR-074K7L` | 4.7 kΩ 0805 |
| R7–R10 | 10 | `RC0805FR-071K5L` | 1.5 kΩ 0805 |
| SW1–SW4 | 4 | `500SSP1S1M2QEA` | E-Switch slide switch. Must end in `QEA` (silver). |
| U2 | 2 | `AP64501SP-13` | Diodes 5 A buck |
| H1, H2 | 4 | keyword `1x20 female header 2.54mm` (cut 1 pin off each) or `1x19 female header 2.54mm` | socket strip for U1 |

## In-stock Mouser alternatives for the backordered lines (checked 29 Dec 2026)

Mouser's own site blocks this machine. Stock, MOQ and Mouser part numbers below
come from Octopart's Mouser offers on 29 Dec 2026. Check them again in the cart.
`psu_bom_mouser.csv` now contains these five lines instead of the backordered parts.

| Ref | Qty | Old part (0 stock) | New part (Mouser no.) | Mouser stock / MOQ | Difference |
|---|---|---|---|---|---|
| C1, C2 | 4 | `CL31B106KBHNNNE` | `MLASU31LBB5106MTNA01` (963-MLASU31LBB5106MT) | 11,918 / 1 | Taiyo Yuden 10 µF 50 V 1206, **X5R** ±20 % (old was X7R). Same size and value; fine on the 12 V input, but capacitance drops a bit more with DC bias. |
| C6, C7, C8 | 4 | `CL32B226KAJNNNE` | `C1210C226K3RACTU` (80-C1210C226K3R) | 16,264 / 1 | Kemet/Yageo 22 µF 25 V 1210 **X7R** ±10 %. Same dielectric and size. |
| SW1–SW4 | 4 | `500SSP1S1M2QEA` | `500SSP1S2M2QEA` (612-500SSP1S2M2QEA) | 8,017 / 1 | Same E-Switch 500 series, SPDT on-on, 5 A 120 V AC / 28 V DC, silver, PC mount. Only the knob is taller: 7.24 mm instead of 5.08 mm. |
| U2 | 2 | `AP64501SP-13` | `AP64500SP-13` (621-AP64500SP-13) | 792 / 1 | Same 5 A, 3.8–40 V buck in SO-8EP. Runs at 500 kHz (with RT = 200 kΩ) instead of 570 kHz. Pin 4 is RT/CLK, not SS: **fit a 200 kΩ resistor in the C4 pads instead of the 10 nF cap**. Soft start is internal (4 ms). R4 47 kΩ + C5 2.2 nF are the AP64500 compensation for COUT ≈ 1 mF (datasheet eq. 17/18, 5 A); the V3 fixes change them from 15.8 kΩ / 2.7 nF. |
| C4 | 5 | `885012206065` (10 nF) | `RC0603FR-10200KL` (603-RC0603FR-10200KL) | 423,885 / 1 | Yageo 200 kΩ 1 % 0603 resistor. It takes the place of the 10 nF soft-start cap when U2 is the AP64500. |

**Board updated 30 Dec 2026 to match this order list:** `psu.kicad_sch`, `psu.kicad_pcb`
and `psu_bom.csv` now have `U2` = `AP64500SP-13` (symbol pin 4 = `RT/CLK`; net label
`/RT`; ERC clean) and `C4` = 200 kΩ 1 % 0603 resistor `RC0603FR-10200KL` (symbol
`Device:R`, footprint `Resistor_SMD:R_0603_1608Metric`; designator `C4` kept).
`Q4`/`Q5` = Diotec `MMFTP3334K` (Mouser matched `637-MMFTP3334K`, Diotec
Semiconductor; datasheet pinout 1 = G, 2 = S, 3 = D → fits the `Q_PMOS_GSD` symbol).

## Cheaper Mouser basket (exact quantities, no headers)

Edited 29 Dec 2026 after the €55.97 basket. Changes:

- **Headers removed:** J2–J5 (1×3), J6 (2×6), H1/H2 (1×19 female socket).
  You have them at home. Check you also have **2× 1×19 female sockets** for
  H1/H2 (the ESP32 rows), not only male pin headers.
- **Spares removed:** every line is now the exact build quantity (34 pcs,
  20 lines instead of 124 pcs, 23 lines).
- **C6–C8 cheaper:** `885012109014` (Wurth 22 µF 25 V 1210 X5R ±20 %,
  Mouser 710-885012109014, stock 240) instead of `C1210C226K3RACTU`
  (Kemet X7R). Saves about €3.50. X5R has a bit less capacitance at 5 V
  bias, but 3 × 22 µF is still ample for the 5 V rail.

Estimated total with Mouser 1-piece prices from Octopart (no VAT, no
shipping): **about €28.8**, down from €55.97.

| Ref | Qty | Mouser no. | Price 1 pc | Line |
|---|---|---|---|---|
| C1, C2 | 2 | 963-MLASU31LBB5106MT | €0.678 | €1.36 |
| C3, C13 | 2 | (MPN only) | €0.142 | €0.28 |
| C4 | 1 | 603-RC0603FR-10200KL | €0.094 | €0.09 |
| C5 | 1 | (MPN only) | €0.107 | €0.11 |
| C6–C8 | 3 | 710-885012109014 | €1.703 | €5.11 |
| C9 | 1 | (MPN only) | €1.02 | €1.02 |
| C12 | 1 | (MPN only) | €0.151 | €0.15 |
| D1 | 1 | 621-BZT52C12-F | €0.207 | €0.21 |
| D2–D6 | 5 | 710-150080GS75000 | €0.179 | €0.90 |
| F1 | 1 | 652-SF-1206SP400-2 | €0.480 | €0.48 |
| J1 | 1 | 490-PJ-002AH | €0.762 | €0.76 |
| L1 | 1 | (MPN only) | €0.95 | €0.95 |
| Q1 | 1 | (MPN only) | €1.61 | €1.61 |
| R2 | 1 | (MPN only) | €0.089 | €0.09 |
| R4 | 1 | (MPN only) | €0.089 | €0.09 |
| R5 | 1 | (MPN only) | €0.089 | €0.09 |
| R6 | 1 | (MPN only) | €0.089 | €0.09 |
| R7–R10 | 4 | (MPN only) | €0.089 | €0.36 |
| SW1–SW4 | 4 | 612-500SSP1S2M2QEA | €3.19 | €12.76 |
| U2 | 1 | 621-AP64500SP-13 | €2.296 | €2.30 |

The switches are 44 % of the price. No cheaper 5 A slide switch in the same
E-Switch 500 footprint with Mouser stock was found. Checked cheaper options:
`EG2208` is only 200 mA (too small); C&K `L202011MS02Q` costs more and has a
different footprint; a 5 A switch with an M2 vertical PC pin from the 500 series
costs €4 and more at Mouser. Keep the 500SSP1S2M2QEA.

## One-seller options (EU, no LCSC, no customs)

Checked 29 Dec 2026. Mouser, DigiKey, TME, Farnell, RS and Botland block automated
requests here. Prices/stock below come from the Octopart price comparison site
(aggregated distributor data) and from live Botland search. A seller's own page
was not read, so confirm stock and shipping in the basket.

| Seller | Ships from | All exact parts? | Notes |
|---|---|---|---|
| **Mouser** (mouser.at) | EU warehouse (Germany) | Yes for all brands in the BOM (E-Switch, Diodes, Bourns, Infineon, Same Sky, Yageo, Samsung, Kemet, Wurth, Murata, Panasonic, Kingbright) | Best single-order choice: no customs, cut tape from 1 pc. Free standard shipping above about €50 (check in cart). F1: Mouser does not list Polytronics `SMFS1206P400`; take any other 1206 slow-blow 4 A (32 V DC or more) there. Cannot give a basket total: Mouser price page was not accessible. |
| **TME** (tme.eu) | Poland (EU) | Most, but **not** `SRP1038A-3R3M` and `IPD50P04P4L11ATMA2` (no TME offer in Octopart); F1 = 1206 slow-blow alternative | Cheapest unit prices seen (table below). Min 1 pc where shown. Stock shows 0 for `500SSP1S1M2QEA` and `AP64501SP-13`. To use TME only, swap Q1 to the Reichelt alternative or a TME P-FET, and L1 to a TME 3.3 µH 10×10 shielded part. |
| DigiKey (digikey.at) | US (VAT/import handled, possible customs) | Yes | Not preferred because of the customs risk. |
| Farnell (at.farnell.com) | UK (customs possible) | Most | Not preferred because of the customs risk. |
| RS (at.rs-online.com) | EU/UK mixed | Many, not the switch/buck | Not a full basket. |
| Botland (botland.store) | Poland (EU) | No — search for `AP64501SP-13` gives 0 products | Not usable for all parts. |
| Reichelt (reichelt.com) | Germany (EU) | No — see Part 2 | Use for the parts in Part 1. |

TME prices and stock seen on Octopart (price for 1 pc, EUR):

| Part | TME stock | TME price 1 pc |
|---|---|---|
| `500SSP1S1M2QEA` switch | 0 | €1.80 |
| `AP64501SP-13` buck | 0 | €2.00 |
| `PJ-002AH` barrel jack | 1,323 | €0.55 |
| `CL32B226KAJNNNE` 22 µF 1210 | 3,448 | €1.94 |
| `EEU-FR1C102` 1000 µF | 4,091 | €0.79 |
| `GRM1885C1H222JA01D` 2.2 nF | (check) | €0.09 |
| `BZT52C12-7-F` zener | 0 | €0.15 |
| `CL31B106KBHNNNE` 10 µF 1206 X7R | 0 | €1.07 |
| `KP-2012SGC` green LED | no TME offer (Octopart) | — |

**Stock warning (Octopart data, 29 Dec 2026):** `AP64501SP-13` shows 0 stock at
TME, Farnell, Avnet and Future; the automotive version `AP64501QSP-13` also shows
0. `500SSP1S1M2QEA` shows 0 at TME and Farnell; only Onlinecomponents (US, 95 pcs)
shows stock. `CL31B106KBHNNNE` shows 0 at TME, Farnell and Avnet. Check Mouser
stock for these three before you order; if Mouser is also at 0, wait or use a
substitute.

**Suggestion:**
- Simplest: one **Mouser** order for all parts (all brands, EU warehouse,
  no customs) + accept 1206 slow-blow fuse from another brand.
- Cheapest per part: **TME** basket, but swap L1 and Q1 to parts TME stocks,
  take a TME 1206 slow-blow fuse, and check the switch/buck stock.
- Reichelt (Part 1, €18.36 with spares) is still the cheapest for passives,
  LEDs, headers and the fuse; add one Mouser/TME order for the rest.

## Part 1 — Reichelt order (most parts, with spares)

Order quantities below include spares (your "leftover just in case").
Prices: unit price from the shop; line = unit × order quantity.

| BOM ref | Reichelt product (link) | Unit | Need | Order | Line |
|---|---|---|---|---|---|
| C1, C2 | [CL31A106KBHNNNE](https://www.reichelt.com/de/en/shop/search/CL31A106KBHNNNE) — 10 µF 50 V 1206, X5R ±10 % (in stock; the X7R part CL31B106KBHNNNE €0.46 is **out of stock until 3/1/2027**) | €0.45 | 2 | **4** | €1.80 |
| C3, C13 | [CL10B104KB8SFNC](https://www.reichelt.com/de/en/shop/search/CL10B104KB8SFNC) — 100 nF 50 V 0603 X7R | €0.06 | 2 | **10** | €0.60 |
| C4 | [CL10B103KB8NNNC](https://www.reichelt.com/de/en/shop/search/CL10B103KB8NNNC) — 10 nF 50 V 0603 X7R (BOM says 25 V; 50 V is fine) | €0.03 | 1 | **5** | €0.15 |
| C5 | [GRM1885C1H222J](https://www.reichelt.com/de/en/shop/search/GRM1885C1H222J) — 2.2 nF 50 V 0603 C0G, ±5 % | €0.02 | 1 | **5** | €0.10 |
| C6, C7, C8 | [CL32B226KAJNNNE](https://www.reichelt.com/de/en/shop/search/CL32B226KAJNNNE) — 22 µF 25 V 1210 X7R (exact MPN) | €1.40 | 3 | **4** | €5.60 |
| C9 | [RAD LXZ 16/1K0](https://www.reichelt.com/de/en/shop/search/RAD%20LXZ%2016/1K0) — 1000 µF 16 V low-ESR radial, 10 × 20 mm, RM 5 | €0.29 | 1 | **2** | €0.58 |
| C12 | [GRM21BZ71E106K](https://www.reichelt.com/de/en/shop/search/GRM21BZ71E106K) — 10 µF 25 V 0805 X7R | €0.11 | 1 | **5** | €0.55 |
| D1 | [MMSZ 12T1G ONS](https://www.reichelt.com/de/en/shop/search/MMSZ%2012T1G%20ONS) — 12 V zener SOD-123, 0.5 W | €0.04 | 1 | **5** | €0.20 |
| D2–D6 | [KBT KP-2012SGC](https://www.reichelt.com/de/en/shop/search/KBT%20KP-2012SGC) — green LED 0805 (exact MPN) | €0.09 | 5 | **10** | €0.90 |
| F1 | [SMFS1206P400](https://www.reichelt.com/de/en/shop/search/SMFS1206P400) — 4 A time-lag SMD fuse 1206, 32 V DC (Polytronics; **exact part on the board now**) | €0.22 | 1 | **10** | €2.20 |
| J2–J5 | [ECON SL3G1](https://www.reichelt.com/de/en/shop/search/ECON%20SL3G1) — 1×3 pin header 2.54 mm | €0.10 | 4 | **6** | €0.60 |
| J6 | [ECON SL12G2](https://www.reichelt.com/de/en/shop/search/ECON%20SL12G2) — 2×6 pin header 2.54 mm | €0.26 | 1 | **2** | €0.52 |
| R5 | [WAL WR08X3300FTL](https://www.reichelt.com/de/en/shop/search/WAL%20WR08X3300FTL) — 330 Ω 0805, 1 % | €0.02 | 1 | **5** | €0.10 |
| R6 | [SMD-0805 4,70K](https://www.reichelt.com/de/en/shop/search/SMD-0805%204,70K) — 4.7 kΩ 0805 | €0.04 | 1 | **5** | €0.20 |
| R7–R10 | [SMD-0805 1,50K](https://www.reichelt.com/de/en/shop/search/SMD-0805%201,50K) — 1.5 kΩ 0805 | €0.03 | 4 | **10** | €0.30 |
| H1, H2 | [MPE 006-1-020](https://www.reichelt.com/de/en/shop/search/MPE%20006-1-020) — 20-pin precision socket strip 2.54 mm (cut 1 pin off → 1×19) | €0.99 | 2 | **4** | €3.96 |
| **Total** | | | | | **€18.36** |

(If Reichelt price breaks apply at 5/10 pieces, the cart total may be a bit
lower.)

Optional, only if you do not buy the exact Q1 at Mouser/DigiKey:
`TSM480P06CP` (P-FET −60 V, −20 A, TO-252) **€0.67** — order 2 = €1.34.
Alternative `FDD4141 ONS` €1.40 (−40 V, −50 A, 12.3 mΩ). Check gate
threshold and Rds(on) before you use a substitute.

### Notes on the Reichelt list

- **C1, C2:** the in-stock part is X5R, not X7R (Samsung `CL31A106KBHNNNE`
  instead of `CL31B106KBHNNNE`). At 12 V and 50 V rating it works fine. If
  you want the exact X7R part, buy `CL31B106KBHNNNE` at Mouser/DigiKey
  (order 4).
- **C6–C8:** only 4 ordered (3 needed + 1 spare) because they cost €1.40
  each. Order 5–6 if you want more spares.
- **F1:** order 10 (€2.20) — 1206 fuses are small and easy to lose.
- **H1, H2:** the 20-pin strip is the cheapest way to get two 1×19 sockets;
  each strip makes one socket after cutting one pin. Order 4 strips → 2
  spares.

## Part 2 — exact BOM parts not sold at Reichelt

Check MOQ and price in the basket (not verified here). Suggested order
quantities include 1 spare where cheap:

| BOM ref | Exact part | Need | Suggested order | Search links |
|---|---|---|---|---|
| J1 | Same Sky `PJ-002AH` barrel jack 5.5×2.1, right-angle PCB | 1 | 2 | [Mouser](https://www.mouser.at/c/?q=PJ-002AH), [DigiKey](https://www.digikey.at/en/products/result?keywords=PJ-002AH), [TME](https://www.tme.eu/at/en/katalog/?search=PJ-002AH) |
| L1 | Bourns `SRP1038A-3R3M` 3.3 µH shielded inductor | 1 | 2 | [Mouser](https://www.mouser.at/c/?q=SRP1038A-3R3M), [DigiKey](https://www.digikey.at/en/products/result?keywords=SRP1038A-3R3M), [TME](https://www.tme.eu/at/en/katalog/?search=SRP1038A-3R3M) |
| Q1 | Infineon `IPD50P04P4L11ATMA2` P-FET TO-252 | 1 | 2 (or the Reichelt alt above ×2) | [Mouser](https://www.mouser.at/c/?q=IPD50P04P4L11ATMA2), [DigiKey](https://www.digikey.at/en/products/result?keywords=IPD50P04P4L11ATMA2) |
| R2 | Yageo `RC0805FR-0752K3L` 52.3 kΩ 1 % 0805 (E96) | 1 | 10 | [Mouser](https://www.mouser.at/c/?q=RC0805FR-0752K3L), [DigiKey](https://www.digikey.at/en/products/result?keywords=RC0805FR-0752K3L) |
| R4 | Yageo `RC0805FR-0747KL` 47 kΩ 1 % 0805 (E96) | 1 | 10 | [Mouser](https://www.mouser.at/c/?q=RC0805FR-0747KL), [DigiKey](https://www.digikey.at/en/products/result?keywords=RC0805FR-0747KL) |
| SW1–SW4 | E-Switch `500SSP1S1M2QEA` slide switch SPDT, silver, 5 A 28 V DC (**must end in `QEA`**; `...REA` gold = 0.4 VA is wrong) | 4 | 4 (a 5th costs about €3–4 — your choice) | [Mouser](https://www.mouser.at/c/?q=500SSP1S1M2QEA), [DigiKey](https://www.digikey.at/en/products/result?keywords=500SSP1S1M2QEA), [TME](https://www.tme.eu/at/en/katalog/?search=500SSP1S1M2QEA), [Botland](https://botland.store/search?s=500SSP1S1M2QEA) |
| U2 | Diodes `AP64501SP-13` 5 A buck SO-8EP | 1 | 2 | [Mouser](https://www.mouser.at/c/?q=AP64501SP-13), [DigiKey](https://www.digikey.at/en/products/result?keywords=AP64501SP-13), [TME](https://www.tme.eu/at/en/katalog/?search=AP64501SP-13) |
| C1, C2 (optional) | Samsung `CL31B106KBHNNNE` X7R 10 µF 50 V 1206 — only if you want X7R instead of the Reichelt X5R | 2 | 4 | [Mouser](https://www.mouser.at/c/?q=CL31B106KBHNNNE), [DigiKey](https://www.digikey.at/en/products/result?keywords=CL31B106KBHNNNE) |

## The fuse change (done on the board)

The old F1 was a 5 × 20 mm glass fuse in a vertical holder (Schurter FPG4):
13 × 13 mm footprint and a tall body. It is replaced by:

- **Part:** `SMFS1206P400` — SMD 1206, 4 A time-lag (T), 32 V DC, 3.1 × 1.6 mm,
  Polytronics (Reichelt €0.22, in stock).
- **Footprint:** `Fuse:Fuse_1206_3216Metric` (stock KiCad footprint).
- **On the board:** F1 is now at the top left, next to J1 (small 1206 part,
  pads at x 23.1 and 25.9 mm, y 4.5 mm). `RAW_12V` goes J1 → F1 pad 1.
  `VIN_F` goes F1 pad 2 → a via (27.0, 4.5) → B.Cu track under the `VIN`
  track → a via (34.12, 10.08) → Q1. The old holder pads/tracks are removed.
  The silkscreen "T4A" label is moved next to the new fuse.
- **Why 1206 slow-blow, not fast:** at power-on C1/C2 and C6–C8 pull a short
  current pulse; a time-lag fuse does not trip on it. Do not use fast-acting
  fuses (`SMFF2410P400`, `ESKA 220.038L`) here. 32 V DC rating has margin
  over the 12 V input.
- **Bigger SMD alternative** (if you want a known-brand fuse with a full
  data sheet): `LITT 0452004.MRL` (Littelfuse 452, 2410, 4 A slow-blow) €1.65
  — needs a 2410 footprint (`Fuse:Fuse_2410_6125Metric` is not in the stock
  KiCad 10 library we have; footprint would need a new file).

## Order plan

1. **Reichelt** — everything in Part 1 with spares: **€18.36** + shipping to
   Austria (price breaks may reduce this).
2. **Mouser or DigiKey (or TME)** — Part 2: 4 switches, U2, L1, Q1, J1, R2,
   R4 (+ optional Q1 alt from Reichelt). This is the more expensive order;
   compare TME vs Mouser for the switches and U2.
3. You already have R1/R3 (10 kΩ) and the ESP32 board.

## Limits

- Reichelt MOQ = 1 piece was checked for every product in Part 1 (quantity
  field accepts 1). Price breaks for larger quantities were not read.
- Mouser, DigiKey, TME, Conrad, Botland, Farnell and e-tec.at blocked
  automated access from this machine — their MOQ, prices and stock are not
  verified here.
- R2/R4 must stay 1 % E96 values (52.3 kΩ, 47 kΩ); do not use 51 kΩ/43 kΩ.
- SW1–SW4: order the **QEA** (silver) version only.
- SMD parts are generic except where an exact MPN is named; keep the case
  size (0805/0603/1206/1210) and voltage rating.
