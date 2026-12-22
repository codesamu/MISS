# SolidCraft conversion of bin-base-multipart

Source: `3D/bin-base-multipart.FCStd` (unchanged).

## Files

- `bin-base-multipart.sc` — SolidCraft design (open this one in SolidCraft).
- `bin-base-multipart.step` — assembly STEP export of the converted design.
- `parts_from_freecad.json` — reference data from FreeCAD: part names, volume and bounding box for each body.

## What is in `bin-base-multipart.sc`

- **27 separate bodies/components**, each named after its FreeCAD Body label (for example `base`, `ring`, `pcb-box`, `ESP32-base`, `cable-canal-esp`).
- All bodies keep their original assembly position and size.
- **126 sketches** from the FreeCAD file. They are hidden by default. Show them in the Browser or timeline when you need them.
- **347 parameters** from the imported FreeCAD sketches (names `d1` to `d347`).

## Checks done

Every body was measured in SolidCraft and compared with FreeCAD:

- Body count: 27 in FreeCAD and 27 in SolidCraft.
- Volume: all 27 bodies match FreeCAD to 0.01% or better.
- Total volume: 857646.29 mm³ in both.
- The design opens with 0 feature errors.
- Sketch count: 126.

Three bodies (`display-mnt-case`, `pcb-box`, `pcb-box-lid`) have a bounding-box difference of about 0.2 mm from FreeCAD. Their volume matches exactly.

## Important limitation

The FreeCAD feature history (Pads, Pockets, Fillets, Chamfers) did **not** convert to native SolidCraft features. SolidCraft imports the finished bodies as base features (B-rep solids), with the sketches alongside.

This means:

- You can directly edit any body in SolidCraft (direct modeling, new features, boolean operations).
- The old Pad/Pocket/Fillet steps are not editable as a history tree.
- The imported sketches are available as profiles for new features.

The original FreeCAD file still has the full parametric history.
