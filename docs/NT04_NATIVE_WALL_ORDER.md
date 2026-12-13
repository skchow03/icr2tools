# NT04 — Native ICR2 wall ordering

## Usage

In SG CREATE, go to Files > Export > Standard Workflow and select Native ICR2 wall ordering (experimental) under Elevation correction. Use Apply elevation correction (in place), or the normal workflow. The Advanced tab supports saving a corrected copy. The selected mode is saved with the project. Existing projects default to Pavel's fix; None disables the elevation correction.

Start from fresh, uncorrected TRK23D output. Do not apply Pavel's correction as well. Native correction refuses a source with detectable relocated DYNO or boundary BSPs. It requires the original TRK23D segment and wall comment markers. If a wall cannot be safely recognized, the file operation aborts without writing.

CLI from repository root:

```
python -m icr2_core.three_d.three_d_tools track.3D --fix-native-walls -o track_native.3D
```

Use --dry-run for a report without writing, or --in-place to overwrite the source. Compile the result using the usual ICR2 3DO conversion workflow.

## Evidence

The native renderer reads the first two wall polygon vertices as a longitudinal elevation reference edge. N3 TRK23D outputs a different order. NT01 (rotated wall vertices in stock Elkhart) did not reproduce the bug; NT02A (uncorrected N3 conversion) exhibited cars visible through hills; NT02B (Pavel correction) did not; NT03A (native wall order alone, retaining the original DYNO and BSP hierarchy) eliminated the observed defect. User confirmed walls remained visible in NT03A.

NT04 reorders the final principal quad in each outer wall operand from 0,1,2,3 to 0,3,2,1, keeping full vertex records including UVs. It does not modify BSP planes, interior wall polygons, DYNO values, road polygons or layout/hash. It recognizes the corrected ordering for repeated application. This reverses winding, as in the tested NT03A binary. It is not a general wall-mesh optimizer.

Source-level validation: original Elkhart and NT02A source each yielded 950 rendering segments, 1,900 corrected wall occurrences and no warnings. Reapplication made no changes. Parsed AST comparison showed exactly 1,900 changed wall quads; the compiled wall vertex/UV sequences matched all 1,900 occurrences in the tested NT03A binary. The comparison used the independent NT02 compiler, not upstream nooRok's installed tool. This is an experimental result from one circuit, not proof of universal compatibility; test other tracks and LODs, particularly subdivided walls and steep terrain. Keep Pavel's method available as a fallback.

Regression tests: `python -m pytest tests/test_native_wall_order.py`. The GUI still requires local testing.
