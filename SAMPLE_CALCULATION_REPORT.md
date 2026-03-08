# Civil Agent — Product Output Specification

> This document defines exactly what Civil Agent produces, what every screen looks like, what every output contains, and what the structural engineer does with each one. It covers the load takeoff MVP end to end — from IFC file upload through to the three final deliverables.

---

## Table of Contents

1. [The Overall Flow](#1-the-overall-flow)
2. [Stage 1 — The Upload Screen](#2-stage-1--the-upload-screen)
3. [Stage 2 — The Room Review Screen](#3-stage-2--the-room-review-screen)
4. [Stage 3 — The Configuration Screen](#4-stage-3--the-configuration-screen)
5. [Stage 4 — The Results Screen](#5-stage-4--the-results-screen)
6. [Stage 5 — The Export Screen](#6-stage-5--the-export-screen)
7. [Output 1 — PDF Calculation Report](#7-output-1--pdf-calculation-report)
8. [Output 2 — Excel Load Schedule](#8-output-2--excel-load-schedule)
9. [Output 3 — SAP2000 Import File](#9-output-3--sap2000-import-file)
10. [Account and Project Management Layer](#10-account-and-project-management-layer)
11. [What the Product Does Not Do](#11-what-the-product-does-not-do)
12. [The Single Most Important Design Requirement](#12-the-single-most-important-design-requirement)

---

## 1. The Overall Flow

The structural engineer arrives at the product and goes through five distinct stages:

```
Upload → Review Rooms → Configure Inputs → Calculate → Export
```

Each stage is a separate screen. The engineer cannot skip a stage. Each one builds on the previous one. The system enforces this — the Calculate button does not appear until Room Review is complete, the Export screen does not unlock until the engineer has pressed Approve on the Results screen.

---

## 2. Stage 1 — The Upload Screen

### What the engineer sees

A clean screen with a large drag-and-drop area in the centre. A heading that says "Upload your architectural model." Below it a subheading that says "IFC file from Revit or ArchiCAD."

There is a secondary option below the drag-and-drop area — a smaller link that says "Don't have an IFC file? Enter manually." This opens a form-based input flow. This is the fallback and should be designed but is not the primary path.

### What the engineer does

They drag their IFC file onto the screen or click to browse for it. The file starts uploading. A progress bar shows the upload and then the processing:

```
Reading file...
Extracting floors...
Identifying rooms...
Complete.
```

### What happens in the background

The system runs the IFC parser. It extracts:
- Every floor level with its elevation
- Every room with its name and floor area
- The building footprint and overall dimensions
- The total height and facade dimensions

This takes a few seconds on a typical building file.

### Error handling

The file might be corrupt or exported incorrectly. The system should show a clear, actionable error — not a generic one:

> "We could not read this file. Try re-exporting from Revit using IFC 2x3 Coordination View."

If rooms have no geometry:

> "We found your floor levels but no room boundaries are defined in this model. You can continue by entering room data manually or ask your architect to re-export with spaces defined."

---

## 3. Stage 2 — The Room Review Screen

This is the most important screen in the entire product. Everything downstream depends on getting this right.

### What the engineer sees

The screen is split into two halves.

**Left half — Floor plan viewer**

Shows the architectural floor plan for the currently selected floor level. Each room is drawn as a polygon and colour-coded by the occupancy category the system has automatically assigned. A floor selector at the top lets the engineer click through each floor level.

Colour coding:

| Occupancy | Colour |
|---|---|
| Office | Light blue |
| Residential | Light green |
| Retail | Soft pink |
| Plant room | Orange |
| Car park | Grey |
| Circulation | Near white |
| Roof terrace | Light yellow |
| Unknown / unclassified | Red — requires attention |

**Right half — Room table**

Each row is one room. Columns are:

| Column | Content |
|---|---|
| Floor | Level name |
| Room Name | Exactly as it came from the IFC |
| Area | Square metres |
| Assigned Occupancy | Auto-classified category |
| Action | Edit button |

At the top of the table a summary banner reads:

> "47 rooms found across 8 floors. 3 rooms need your attention."

Rooms flagged as needing attention — ones where the system could not confidently classify the occupancy — are shown at the top of the list with a red indicator.

### What the engineer does

They scan the list. For any room where the assigned category looks wrong, they click the edit button. A dropdown appears with all occupancy categories. They select the correct one. The floor plan on the left updates immediately.

They work through the red-flagged rooms first, then scan the rest.

When satisfied they click **Confirm Room Classifications**. This button is disabled until every room has a confirmed classification. The system will not let the engineer proceed with any unclassified rooms.

### Why this step is mandatory

If the room classifications are wrong, every load value downstream is wrong. An office misclassified as a plant room gets three times the live load it should. That wrong value flows into the load schedule, into the FEM model, and potentially into an oversized and overpriced structure. The engineer must own this step.

---

## 4. Stage 3 — The Configuration Screen

### Section 1 — Project Details

Simple fields that populate the PDF calculation report:

- Project name
- Project number
- Client name
- Engineer name

### Section 2 — Floor Buildups

The screen shows a list of the distinct floor zone types identified from the confirmed room classifications. For each zone type the engineer selects a floor buildup from a dropdown library.

Example library entries:

| Buildup Name | Layers | Dead Load |
|---|---|---|
| Standard office | 250mm RC slab + 75mm screed + raised floor + ceiling + services | 9.90 kN/m² |
| Residential | 200mm RC slab + 65mm screed + timber finish + partitions + ceiling | 8.09 kN/m² |
| Heavy plant room | 300mm RC slab + 100mm screed + services heavy | 12.75 kN/m² |
| Car park | 200mm RC slab + waterproofing only | 5.80 kN/m² |
| Roof terrace | 250mm RC slab + waterproofing + paving + planters | 9.00 kN/m² |

Each option in the dropdown shows the dead load per square metre it will produce, calculated in real time, so the engineer can see immediately whether it looks right.

There is also a **Custom buildup** option for every zone. Clicking this opens a layer-by-layer builder where the engineer specifies each layer — material and thickness — and the system calculates the dead load from material density.

Default material densities:

| Material | Density |
|---|---|
| Reinforced concrete | 25.0 kN/m³ |
| Cement screed | 22.0 kN/m³ |
| Timber | 8.0 kN/m³ |
| Steel deck | Fixed value per unit area |

### Section 3 — Location and Wind

A location search field. The engineer types the project address or city. The system geocodes it and automatically looks up:

- Basic wind speed from the design code wind map
- Seismic zone if applicable

The system shows what it found:

> "Location: Manchester, UK. Basic wind speed: 23 m/s. Terrain category: Town (Category III)."

The engineer can override any value. There is also a building exposure category selector — open field, suburban terrain, or dense city centre — with a brief description of each. This requires the engineer's judgment.

### Section 4 — Design Code

A selector: **Eurocode** or **ASCE 7**.

If Eurocode is selected, a second dropdown appears for the national annex: UK, Germany, Netherlands, Ireland, and so on. Different countries have different partial factors and wind load procedures within Eurocode.

At the bottom of this screen is the **Calculate** button.

---

## 5. Stage 4 — The Results Screen

Organised into tabs. The engineer reviews each tab systematically.

### Tab 1 — Load Schedule

A table where every row is one zone on one floor:

| Column | Content |
|---|---|
| Floor level | Level name |
| Zone name | Occupancy category |
| Floor area | m² |
| Dead load (gk) | kN/m² |
| Live load (qk) | kN/m² |
| Total unfactored | kN/m² |
| Code reference | EN 1991-1-1 clause |

At the bottom: total floor area, total dead load resultant, total live load resultant.

The engineer can hover over any live load value and see exactly where it came from:

> "EN 1991-1-1 Table 6.2 Category B1: Office areas — 3.0 kN/m²"

If any zone has an unusually high or low load value, a yellow warning flag appears:

> ⚠ "This value is higher than typical for this occupancy type — please confirm."

The engineer can dismiss the warning once reviewed.

### Tab 2 — Wind Loads

| Column | Content |
|---|---|
| Floor level | Level name |
| Height above ground | metres |
| Wind pressure | kN/m² |
| Tributary width | metres |
| Wind force at this level | kN |

Below the table is a collapsible calculation working — the full step-by-step wind load calculation showing every intermediate value and the code clause it comes from. This section is what the engineer pastes into their calculation report submission.

### Tab 3 — Seismic Loads

Only shown if the location has a seismic requirement.

Similar format to wind loads. Total base shear from the equivalent static method, distributed up the building by floor, shown as a force in kilonewtons at each level. Full calculation working shown below the table.

### Tab 4 — Load Combinations

| Column | Content |
|---|---|
| Combination reference | ULS1, ULS2, etc. |
| Expression | 1.35Gk + 1.50Qk, etc. |
| Description | Gravity dominant, wind dominant, etc. |
| Limit state | ULS or SLS |
| Code clause | EN 1990 reference |

For Eurocode this shows all six fundamental ULS combinations and three SLS combinations. For ASCE 7 it shows all seven combinations.

### Engineer action on results screen

Review each tab. If anything looks wrong, click Back to return to the configuration screen, adjust inputs, and recalculate. This loop might happen two or three times.

When satisfied, click **Approve**. This locks the calculation — records a timestamp and the engineer's name. After approval the export options become active.

---

## 6. Stage 5 — The Export Screen

Three downloads become available after the engineer approves.

| Download | Format | Primary audience |
|---|---|---|
| PDF Calculation Report | .pdf | Building authority, checking engineer, project record |
| Excel Load Schedule | .xlsx | Internal working document, design team |
| SAP2000 / ETABS Import File | .s2k | FEM software — eliminates manual load entry |

---

## 7. Output 1 — PDF Calculation Report

This document gets submitted to the building authority and reviewed by a checking engineer. It must look like something a senior structural engineer produced — not like a software printout.

---

### Page 1 — Cover Page

```
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

                    STRUCTURAL CALCULATIONS

                    Preliminary Load Assessment

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

Project:            Kings Cross Mixed Use Development
Project Number:     2024-KX-047
Client:             Meridian Developments Ltd
Address:            Plot 4, Kings Cross, London N1C

Prepared by:        James Okafor BEng CEng MIStructE
Checked by:         [blank — for manual completion]
Date:               07 March 2026
Revision:           P01 — Preliminary Issue

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

DISCLAIMER

These calculations have been prepared for preliminary
structural design purposes only. All values have been
reviewed and approved by the engineer named above.
This document does not constitute a final structural
design. Full detailed design calculations will follow
at a later stage.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
```

Every page after the cover has:

```
Header:  Kings Cross Mixed Use Development | 2024-KX-047 | Preliminary Load Assessment
Footer:  Page X of Y  |  Rev P01  |  Prepared: 07/03/2026  |  Civil Agent v1.0
```

---

### Page 2 — Contents

```
CONTENTS

1.0   Design Standards and References .............. 3
2.0   Building Description ......................... 4
3.0   Dead Loads ................................... 5
4.0   Live Loads ................................... 8
5.0   Wind Loads ................................... 10
6.0   Seismic Loads ................................ 14  [if applicable]
7.0   Load Combinations ............................ 15
8.0   Load Schedule Summary ........................ 17

APPENDICES

A     Floor Buildup Calculations
B     Wind Load Calculation Working
C     Room Classification Schedule
```

---

### Page 3 — Design Standards and References

```
1.0   DESIGN STANDARDS AND REFERENCES

The following design standards have been used in the
preparation of these calculations:

Loading
  EN 1990:2002+A1:2005    Basis of structural design
  EN 1991-1-1:2002        Actions on structures —
                          General actions — Densities,
                          self-weight, imposed loads
  EN 1991-1-4:2005        Actions on structures —
                          General actions — Wind actions
  UK National Annex to EN 1991-1-1:2002
  UK National Annex to EN 1991-1-4:2005

Material Properties
  EN 1992-1-1:2004        Design of concrete structures
  Concrete grade:         C35/45
  Reinforcement:          B500B

Partial Safety Factors (EN 1990 Table NA.A1.2(B))
  Permanent actions γG:   1.35 (unfavourable)
                          1.00 (favourable)
  Variable actions γQ:    1.50

Combination factors (EN 1990 Table NA.A1.1)
  ψ0 (wind):              0.5
  ψ0 (imposed):           0.7
  ψ1 (imposed):           0.5
  ψ2 (imposed):           0.3
```

---

### Page 4 — Building Description

```
2.0   BUILDING DESCRIPTION

2.1   General Arrangement

The building comprises a 12-storey mixed-use development
with basement car parking, ground floor retail, and
residential accommodation above.

  Total storeys:          12 above ground + 1 basement
  Total height:           39.5m above ground level
  Plan dimensions:        40.0m × 30.0m
  Total gross floor area: 14,400 m²

2.2   Floor Schedule

  ┌─────────────────┬────────────┬────────────────────┐
  │ Level           │ Elevation  │ Primary Use        │
  ├─────────────────┼────────────┼────────────────────┤
  │ Basement B1     │  -3.500m   │ Car Park           │
  │ Ground Floor    │   0.000m   │ Retail / Lobby     │
  │ Level 01        │  +3.500m   │ Residential        │
  │ Level 02        │  +6.800m   │ Residential        │
  │ Level 03        │  +10.100m  │ Residential        │
  │ Level 04        │  +13.400m  │ Residential        │
  │ Level 05        │  +16.700m  │ Residential        │
  │ Level 06        │  +20.000m  │ Residential        │
  │ Level 07        │  +23.300m  │ Residential        │
  │ Level 08        │  +26.600m  │ Residential        │
  │ Level 09        │  +29.900m  │ Residential        │
  │ Level 10        │  +33.200m  │ Amenity / Gym      │
  │ Level 11        │  +36.500m  │ Plant Room         │
  │ Roof            │  +39.500m  │ Non-accessible     │
  └─────────────────┴────────────┴────────────────────┘

2.3   Source Information

  Architectural model:    Kings_Cross_Arch_Rev04.ifc
  IFC version:            IFC 2x3
  Exported by:            Architect — Foster + Partners
  Export date:            04 March 2026
  Room classifications confirmed by engineer: 07/03/2026
```

---

### Pages 5–7 — Dead Loads

```
3.0   DEAD LOADS

3.1   Calculation Method

Dead loads have been calculated from the floor buildup
specified by the engineer for each zone type. Material
densities are taken from EN 1991-1-1 Table A.1.

3.2   Floor Buildup — Office Floors

  Layer                   Thickness   Density    Load
  ──────────────────────────────────────────────────────
  RC Slab                 250mm       25.0 kN/m³  6.25 kN/m²
  Cement screed           75mm        22.0 kN/m³  1.65 kN/m²
  Raised floor system     —           —           1.00 kN/m²
  Suspended ceiling       —           —           0.50 kN/m²
  Building services       —           —           0.50 kN/m²
  ──────────────────────────────────────────────────────
  TOTAL DEAD LOAD (gk)                            9.90 kN/m²

  Ref: EN 1991-1-1 Table A.1 — Concrete (reinforced)
       density 24–25 kN/m³ adopted as 25.0 kN/m³

3.3   Floor Buildup — Residential Floors

  Layer                   Thickness   Density    Load
  ──────────────────────────────────────────────────────
  RC Slab                 200mm       25.0 kN/m³  5.00 kN/m²
  Cement screed           65mm        22.0 kN/m³  1.43 kN/m²
  Timber floor finish     20mm        8.0 kN/m³   0.16 kN/m²
  Partitions allowance    —           —           1.00 kN/m²
  Suspended ceiling       —           —           0.25 kN/m²
  Building services       —           —           0.25 kN/m²
  ──────────────────────────────────────────────────────
  TOTAL DEAD LOAD (gk)                            8.09 kN/m²

  Note: Partition allowance of 1.0 kN/m² applied per
  EN 1991-1-1 cl. 6.3.1.2(8) for moveable partitions
  with self-weight ≤ 3.0 kN/m run.

3.4   [Additional floor buildups continue in same format]

3.5   Dead Load Summary

  ┌─────────────────────┬──────────────────────────────┐
  │ Zone Type           │ Total Dead Load gk (kN/m²)   │
  ├─────────────────────┼──────────────────────────────┤
  │ Office              │ 9.90                         │
  │ Residential         │ 8.09                         │
  │ Plant Room          │ 12.75                        │
  │ Car Park            │ 5.80                         │
  │ Retail              │ 9.50                         │
  │ Amenity / Gym       │ 9.90                         │
  │ Roof (non-access)   │ 4.50                         │
  └─────────────────────┴──────────────────────────────┘
```

---

### Pages 8–9 — Live Loads

```
4.0   LIVE LOADS

4.1   Derivation of Imposed Loads

Imposed loads have been taken from EN 1991-1-1:2002
Table 6.1 and Table 6.2 for the relevant occupancy
category on each floor.

  ┌──────────────┬────────────────────┬──────┬──────────────────────────┐
  │ Level        │ Occupancy          │ Cat. │ Imposed Load qk (kN/m²)  │
  ├──────────────┼────────────────────┼──────┼──────────────────────────┤
  │ Basement B1  │ Car Park           │  F   │ 2.50                     │
  │              │                    │      │ Ref: EN1991-1-1 T6.2     │
  ├──────────────┼────────────────────┼──────┼──────────────────────────┤
  │ Ground Floor │ Retail             │  D1  │ 5.00                     │
  │              │                    │      │ Ref: EN1991-1-1 T6.2     │
  ├──────────────┼────────────────────┼──────┼──────────────────────────┤
  │ Levels 01-09 │ Residential        │  A   │ 1.50                     │
  │              │                    │      │ Ref: EN1991-1-1 T6.2     │
  ├──────────────┼────────────────────┼──────┼──────────────────────────┤
  │ Level 10     │ Amenity / Gym      │  C3  │ 5.00                     │
  │              │                    │      │ Ref: EN1991-1-1 T6.2     │
  ├──────────────┼────────────────────┼──────┼──────────────────────────┤
  │ Level 11     │ Plant Room         │  —   │ 7.50                     │
  │              │                    │      │ Ref: EN1991-1-1 cl.6.3.2 │
  ├──────────────┼────────────────────┼──────┼──────────────────────────┤
  │ Roof         │ Non-accessible     │  H   │ 0.40                     │
  │              │                    │      │ Ref: EN1991-1-1 T6.10    │
  └──────────────┴────────────────────┴──────┴──────────────────────────┘

4.2   Notes on Live Load Selection

  Residential (Category A): Value of 1.5 kN/m² applies
  to floors in apartments. Stairs and balconies governed
  by EN 1991-1-1 Table 6.2 Category A — 3.0 kN/m²
  and 2.5 kN/m² respectively.

  Plant Room: No specific category defined in Table 6.2.
  Value of 7.5 kN/m² applied as a conservative allowance
  consistent with UK engineering practice. Engineer to
  confirm actual equipment loads when plant specification
  is available.

  ⚠ NOTE: Plant room imposed load is an allowance only.
  Actual loads must be confirmed from plant schedule
  when available and this calculation updated accordingly.
```

---

### Pages 10–13 — Wind Loads

```
5.0   WIND LOADS

5.1   Design Wind Speed

  Location:               London, United Kingdom
  Basic wind speed vb,0:  23.0 m/s
                          Ref: UK NA Figure NA.1

  Altitude above sea level: 15m (from site address)
  Altitude factor calt:   1 + 0.001 × A = 1.015
                          Ref: UK NA cl. NA.2.5

  Fundamental basic wind velocity:
  vb = calt × vb,0 = 1.015 × 23.0 = 23.35 m/s
                          Ref: EN 1991-1-4 cl. 4.2(2)P

5.2   Terrain and Orography

  Terrain category:       Category III (Town)
  Roughness length z0:    0.3m
  Minimum height zmin:    5.0m
                          Ref: EN 1991-1-4 Table 4.1

  Orography factor c0:    1.0
  (flat terrain, no significant orography within 1km)
                          Ref: EN 1991-1-4 cl. 4.3.3

5.3   Mean Wind Velocity Profile

  Reference height ze = h = 39.5m

  Roughness factor:
  cr(z) = kr × ln(z/z0)
        = 0.215 × ln(39.5/0.3)
        = 0.215 × 4.884
        = 1.050
                          Ref: EN 1991-1-4 cl. 4.3.2(1)

  where kr = 0.19 × (z0/z0,II)^0.07
           = 0.19 × (0.3/0.05)^0.07
           = 0.215
                          Ref: EN 1991-1-4 eq. 4.5

  Mean wind velocity:
  vm(z) = cr(z) × c0(z) × vb
        = 1.050 × 1.0 × 23.35
        = 24.52 m/s
                          Ref: EN 1991-1-4 eq. 4.3

5.4   Wind Turbulence

  Turbulence intensity:
  Iv(z) = kI / (c0 × ln(z/z0))
        = 1.0 / (1.0 × ln(39.5/0.3))
        = 1.0 / 4.884
        = 0.205
                          Ref: EN 1991-1-4 eq. 4.7

5.5   Peak Velocity Pressure

  Basic velocity pressure:
  qb = 0.5 × ρ × vb²
     = 0.5 × 1.25 × 23.35²
     = 340 N/m² = 0.340 kN/m²
                          Ref: EN 1991-1-4 eq. 4.10
                          Air density ρ = 1.25 kg/m³

  Exposure factor ce(z):
  ce(z) = [1 + 7 × Iv(z)] × cr²(z) × c0²(z)
        = [1 + 7 × 0.205] × 1.050² × 1.0²
        = 2.435 × 1.103
        = 2.686
                          Ref: EN 1991-1-4 eq. 4.8

  Peak velocity pressure at roof (z = 39.5m):
  qp(39.5m) = 0.340 × 2.686 = 0.913 kN/m²

5.6   Wind Force at Each Floor Level

  Wind force: Fw = qp(ze) × Cf × Aref
  Force coefficient Cf = 1.3 (rectangular plan)
                          Ref: EN 1991-1-4 cl. 7.6
  Building width (perpendicular to wind): 40.0m

  ┌──────────┬──────────┬──────────┬──────────┬──────────┐
  │ Level    │ Height   │ Trib.    │ qp       │ Wind     │
  │          │ z (m)    │ Ht (m)   │ (kN/m²)  │ Force    │
  │          │          │          │          │ Fw (kN)  │
  ├──────────┼──────────┼──────────┼──────────┼──────────┤
  │ Roof     │  39.50   │  1.50    │  0.913   │   71.2   │
  │ Level 11 │  36.50   │  3.00    │  0.905   │  141.2   │
  │ Level 10 │  33.20   │  3.30    │  0.894   │  153.3   │
  │ Level 09 │  29.90   │  3.30    │  0.880   │  150.9   │
  │ Level 08 │  26.60   │  3.30    │  0.863   │  147.9   │
  │ Level 07 │  23.30   │  3.30    │  0.843   │  144.5   │
  │ Level 06 │  20.00   │  3.30    │  0.820   │  140.5   │
  │ Level 05 │  16.70   │  3.30    │  0.793   │  135.9   │
  │ Level 04 │  13.40   │  3.30    │  0.760   │  130.3   │
  │ Level 03 │  10.10   │  3.30    │  0.719   │  123.3   │
  │ Level 02 │   6.80   │  3.30    │  0.665   │  114.0   │
  │ Level 01 │   3.50   │  3.50    │  0.592   │  108.0   │
  │ Ground   │   0.00   │  1.75    │  0.592   │   54.0   │
  ├──────────┼──────────┼──────────┼──────────┼──────────┤
  │ TOTAL    │          │          │          │ 1,515 kN │
  └──────────┴──────────┴──────────┴──────────┴──────────┘

  Note: Wind forces shown are for wind acting on the
  40m face. Wind on 30m face = 1,515 × 0.75 = 1,136 kN
```

---

### Pages 15–16 — Load Combinations

```
7.0   LOAD COMBINATIONS

7.1   Ultimate Limit State Combinations

  Per EN 1990 cl. 6.4.3.2 and UK NA Table NA.A1.2(B):

  ┌──────┬────────────────────────────────────────────┬───────┐
  │ Comb │ Expression                                 │ Use   │
  ├──────┼────────────────────────────────────────────┼───────┤
  │ ULS1 │ 1.35Gk + 1.50Qk                            │ Grav. │
  │ ULS2 │ 1.35Gk + 1.50Qk + 1.50(0.5)Wk             │ Grav. │
  │ ULS3 │ 1.35Gk + 1.50(0.7)Qk + 1.50Wk (+X)        │ Wind  │
  │ ULS4 │ 1.35Gk + 1.50(0.7)Qk + 1.50Wk (-X)        │ Wind  │
  │ ULS5 │ 1.35Gk + 1.50(0.7)Qk + 1.50Wk (+Y)        │ Wind  │
  │ ULS6 │ 1.35Gk + 1.50(0.7)Qk + 1.50Wk (-Y)        │ Wind  │
  └──────┴────────────────────────────────────────────┴───────┘

  where:
    Gk = characteristic permanent action (dead load)
    Qk = characteristic variable action (imposed load)
    Wk = characteristic wind action

7.2   Serviceability Limit State Combinations

  ┌──────┬────────────────────────────────────────────┬───────┐
  │ Comb │ Expression                                 │ Use   │
  ├──────┼────────────────────────────────────────────┼───────┤
  │ SLS1 │ 1.0Gk + 1.0Qk                              │ Defl. │
  │ SLS2 │ 1.0Gk + 0.7Qk + 0.5Wk                     │ Defl. │
  │ SLS3 │ 1.0Gk + 0.5Qk + 1.0Wk                     │ Drift │
  └──────┴────────────────────────────────────────────┴───────┘
```

---

### Pages 17–18 — Load Schedule Summary

```
8.0   LOAD SCHEDULE SUMMARY

  ┌──────────┬──────────┬────────┬────────┬────────┬──────────────────┐
  │ Level    │ Use      │ Area   │ Gk     │ Qk     │ ULS Total        │
  │          │          │ (m²)   │(kN/m²) │(kN/m²) │ 1.35Gk + 1.50Qk │
  ├──────────┼──────────┼────────┼────────┼────────┼──────────────────┤
  │ B1       │ Car Park │ 1,200  │  5.80  │  2.50  │  11.58 kN/m²    │
  │ GF       │ Retail   │ 1,200  │  9.50  │  5.00  │  20.33 kN/m²    │
  │ L01-L09  │ Resident.│ 1,200  │  8.09  │  1.50  │  13.17 kN/m²    │
  │ L10      │ Amenity  │ 1,200  │  9.90  │  5.00  │  20.87 kN/m²    │
  │ L11      │ Plant    │ 1,200  │ 12.75  │  7.50  │  28.46 kN/m²    │
  │ Roof     │ Non-acc. │ 1,200  │  4.50  │  0.40  │   6.68 kN/m²    │
  └──────────┴──────────┴────────┴────────┴────────┴──────────────────┘
```

---

## 8. Output 2 — The Excel Load Schedule

This is the working document the engineer uses day to day during the project. Six tabs.

### Tab 1 — Summary

An overview table identical to the load schedule summary above. What the engineer looks at in a meeting to answer questions quickly.

### Tab 2 — Dead Loads

Every floor, every zone, every layer of the buildup, with the calculated load for each layer and the total. Colour-coded so the engineer can see immediately which zones are heavy.

### Tab 3 — Live Loads

Every floor and zone with the live load value and the exact code clause reference. A column for the engineer to add project-specific notes.

### Tab 4 — Wind Loads

Wind force at every floor level in both directions. Used to enter lateral loads into the FEM model.

### Tab 5 — Load Combinations

All combinations listed with their factors. A column where the engineer can tick each one as they apply it in their FEM model.

### Tab 6 — Input Record

A complete record of every input the engineer made:

- Floor buildups selected for each zone
- Project location and wind speed used
- Design code and national annex selected
- Terrain category selected
- Engineer name
- Date approved

This tab is the audit trail. If someone asks six months later why a particular load value was used, everything is recorded here.

---

## 9. Output 3 — SAP2000 Import File

This is the highest-value output. It eliminates manual data entry into the FEM software entirely. The engineer opens SAP2000, goes to File → Import → SAP2000 .s2k Text File, and the entire load setup appears in their model automatically. No typing. No risk of transcription error.

### What it defines

**Load cases:**

```
$ LOAD CASES
$   Case Name     Type
$   ---------     ----
CASE  "DEAD"       LinStatic
CASE  "IMPOSED"    LinStatic
CASE  "WIND+X"     LinStatic
CASE  "WIND-X"     LinStatic
CASE  "WIND+Y"     LinStatic
CASE  "WIND-Y"     LinStatic
```

**Load combinations:**

```
$ LOAD COMBINATIONS
COMBO  "ULS1"  ADD  "DEAD" 1.35  "IMPOSED" 1.50
COMBO  "ULS2"  ADD  "DEAD" 1.35  "IMPOSED" 1.50  "WIND+X" 0.75
COMBO  "ULS3"  ADD  "DEAD" 1.35  "IMPOSED" 1.05  "WIND+X" 1.50
COMBO  "ULS4"  ADD  "DEAD" 1.35  "IMPOSED" 1.05  "WIND-X" 1.50
COMBO  "ULS5"  ADD  "DEAD" 1.35  "IMPOSED" 1.05  "WIND+Y" 1.50
COMBO  "ULS6"  ADD  "DEAD" 1.35  "IMPOSED" 1.05  "WIND-Y" 1.50
COMBO  "SLS1"  ADD  "DEAD" 1.00  "IMPOSED" 1.00
COMBO  "SLS2"  ADD  "DEAD" 1.00  "IMPOSED" 0.70  "WIND+X" 0.50
COMBO  "SLS3"  ADD  "DEAD" 1.00  "IMPOSED" 0.50  "WIND+X" 1.00
```

**Floor loads — applied to slab elements by floor:**

```
$ FLOOR LOADS — DEAD
$ Floor L01 — Residential (gk = 8.09 kN/m²)
SHELLLOAD  "Floor_L01"  "DEAD"  UNIF  GRAV  8.09

$ Floor L01 — Residential (qk = 1.50 kN/m²)
SHELLLOAD  "Floor_L01"  "IMPOSED"  UNIF  GRAV  1.50

$ [continues for every floor and zone]
```

**Wind loads — lateral forces at each floor node:**

```
$ WIND LOADS — LATERAL FORCES AT EACH FLOOR LEVEL
$ Wind in +X direction
JOINTLOAD  "Node_Roof"  "WIND+X"  FX   71.2
JOINTLOAD  "Node_L11"   "WIND+X"  FX  141.2
JOINTLOAD  "Node_L10"   "WIND+X"  FX  153.3
JOINTLOAD  "Node_L09"   "WIND+X"  FX  150.9
JOINTLOAD  "Node_L08"   "WIND+X"  FX  147.9
JOINTLOAD  "Node_L07"   "WIND+X"  FX  144.5
JOINTLOAD  "Node_L06"   "WIND+X"  FX  140.5
JOINTLOAD  "Node_L05"   "WIND+X"  FX  135.9
JOINTLOAD  "Node_L04"   "WIND+X"  FX  130.3
JOINTLOAD  "Node_L03"   "WIND+X"  FX  123.3
JOINTLOAD  "Node_L02"   "WIND+X"  FX  114.0
JOINTLOAD  "Node_L01"   "WIND+X"  FX  108.0
JOINTLOAD  "Node_GF"    "WIND+X"  FX   54.0
$ [Wind -X, +Y, -Y follow in same format]
```

### Technical note on the SAP2000 file

The import file applies loads to elements by name — `Floor_L01`, `Node_L11`, and so on. These names must match the element names in the engineer's SAP2000 model. Civil Agent needs to either read the structural model file to extract element names, or document clearly what naming convention the engineer's model must follow for the import to work. This is a technical challenge that requires input from an engineer who knows SAP2000 deeply. For MVP, document the naming convention requirement clearly and let the engineer adapt their model accordingly.

---

## 10. Account and Project Management Layer

### Dashboard

When the engineer logs in they see a project dashboard — a list of all their projects:

| Column | Content |
|---|---|
| Project name | Kings Cross Mixed Use Development |
| Client | Meridian Developments Ltd |
| Last updated | 07 March 2026 |
| Status | In Progress / Approved / Exported |
| Actions | Open / Duplicate / Archive |

### Revision history

Every time the engineer recalculates, the previous version is saved. They can go back to any previous version and see exactly what the loads were. This is important for tracking how the design has evolved as the architectural drawings change. Each version records: who calculated it, when, which IFC file was used, and what inputs were selected.

### Team collaboration

The engineer can invite a colleague to review a project. The colleague logs in, reviews the load schedule and calculation report, and can leave comments or approve the calculation. This supports the standard practice in larger firms where a senior engineer reviews junior work before it is issued.

---

## 11. What the Product Does Not Do

Civil Agent should be explicit about its scope on every screen where it matters. This is not about underselling — it is about professional trust.

> **Civil Agent calculates preliminary loads for input into structural analysis. It does not perform structural analysis. It does not check member capacities. It does not produce a final structural design. The engineer's professional judgment and their stamp on the final drawings remains their responsibility entirely.**

This statement should appear visibly on the results screen and on every exported document — not buried in terms and conditions.

This is not a weakness of the product. It is an accurate description of where it sits in the workflow and it is what makes it trustworthy to professional engineers.

---

## 12. The Single Most Important Design Requirement

The PDF calculation report must look indistinguishable from something a senior engineer produced manually. Not similar to it. Indistinguishable from it.

The reason is that the checking engineer who reviews this document has reviewed thousands of structural calculations in their career. They have a precise mental model of what a good calculation looks like. If the Civil Agent report looks different — different layout, different level of detail, missing the working they expect to see — they will flag it and ask for clarification. That creates friction for your customer and damages trust in the product.

**How to get this right:**

Collect five to ten real structural load assessment calculation reports from practicing engineers before designing the PDF output. Study their format. Copy their structure exactly. Use the same conventions they use — the same way they label sections, the same way they present calculation working, the same way they reference code clauses.

The goal is not to be creative with the format. The goal is to be invisible — to produce a document that looks exactly like what engineers already know and trust. If a checking engineer cannot tell the difference between a Civil Agent report and a manually produced report, that is the highest possible quality signal.

---

*Document version: 1.0 — March 2026*
*Civil Agent — civilagent.io*