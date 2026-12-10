# Rendition Multi-Car for ICR2RDX

Rendition Multi-Car lets cars in the same IndyCar Racing II field use different chassis models. Each driver's carset wrapper selects the chassis, and the patch updates the active chassis's wheel graphics, spin, and steering as each car is drawn. Chassis selection is visual.

## Install

1. Use **ICR2RDX 0.8.0 or later** with the Rendition DOS executable **INDYCAR.EXE 1.0.2-RN1 Build #61** (1,247,899 bytes). The Build #61 executable supplied for this port was byte-for-byte identical to the IncreasedHeapSize INDYCAR executable used by the original Multi-Car patch.
2. Copy `multicar.xml` into the launcher's `rdxpatches` folder, alongside its other patch XML files.
3. Restart ICR2RDX, open **Patches**, and enable **Rendition Multi-Car**.
4. Launch with a carset whose driver wrappers already reference different chassis. The default patch preloads `irl.3do` and `panoz.3do`. Your carset supplies the models, their resources, and the driver assignments.

ICR2RDX applies the patch in memory at launch. Use the original `INDYCAR.EXE` for this installation. To turn off Multi-Car, clear its checkbox and launch again.

## Add chassis to a carset

Make sure the chassis file and its required resources are present in the carset, and point the appropriate driver's `.3do` wrapper to that chassis. Add each extra chassis filename once to the `chassisNames` block in `multicar.xml`, even if several drivers share it.

Encode the DOS 8.3 filename, including `.3do`, as ASCII hex and pad it with `00` to **exactly 16 bytes**. For example, add this line after the existing entries to preload `lola.3do`:

```xml
      6C 6F 6C 61 2E 33 64 6F 00 00 00 00 00 00 00 00  <!-- lola.3do -->
```

Keep entries consecutive. The first empty slot ends the list. There are **33 slots for extra chassis**. The game loads `indycar.3do` and `roadcar.3do` separately. The two default entries leave **31 free slots**. The slot count is a patch limit. A carset that fills all 33 extra slots has yet to be tested.

## Compatibility

| Patch | Status |
| --- | --- |
| **Six Tire Groups** | Multi-Car ran in ICR2RDX with GPLaps's original Six Tire XML. Keep that version if it works with your carset. |
| **Fix 2D Helmets** | The XML patches target separate addresses and their edits match the expected bytes in Build #61. Helmet rendering with both patches enabled has yet to be verified in-game. |

If chassis loading fails when optional Six Tire wheel files are absent, a revised Six Tire XML is available. It preserves the game's error flag around optional wheel loads, so missing wheels can fall back to the stock models. If you use that revision, replace the original XML because both files define the same patch ID.

## Troubleshooting

- **The patch is missing from the Patches tab.** Restart ICR2RDX after copying the file. Check that it is in `rdxpatches` and that its extension is `.xml`.
- **The patch is disabled or the game still draws one chassis.** Open `icr2rdx.log` and look for `[Patch RendMultiCar] applied` or `SKIPPED`. If it was skipped, the log gives the reason. If it applied, check the active carset's driver wrapper references, the chassis filenames in `chassisNames`, and that the models and their resources are present.
- **A custom chassis appears but its wheels behave incorrectly.** The wheel updater expects a chassis with an F16 SUPEROBJ root whose first four children are F15 DYNAMIC wheel nodes, ordered as two fronts followed by two rears.

Based on [Rendition Multi-Car by skchow03](https://github.com/skchow03/icr2tools/tree/main/icr2multicar_rend).
