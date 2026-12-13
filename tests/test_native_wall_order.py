"""Regression tests for NT04 (native ICR2 wall reference edge)."""
import pytest

from icr2_core.three_d.three_d_tools import (
    ToolError,
    build_parser,
    fix_native_wall_order,
    process_file,
)


def _quad(x=0, textured=False):
    vertices = [(x, 0, 0), (x, 0, 20), (x, 100, 25), (x, 100, 5)]
    return ",\n".join(
        f"[< {a}, {b}, {c} >" + (f", t= < {i}, {i+10} >" if textured else "") + "]"
        for i, (a, b, c) in enumerate(vertices)
    )


def _poly(x=0, textured=False):
    return "POLY " + ("[T] " if textured else "") + "wall.c {\n" + _quad(x, textured) + "\n}"


def _segment(lod="HI", multi=False):
    auxiliary = _poly(20)
    left = "LIST { " + auxiliary + ", MATERIAL GROUP = 2, MIP = \"wall\", " + _poly(0, True) + " }"
    interior = (
        "% Output BSP for boundary 1\n"
        "BSPA ([< 0, 0, 0 >], [< 1, 0, 0 >], [< 0, 1, 0 >]), "
        "DYNO { 0, 100, 0, 10 }, " + _poly(30) + ", DYNO { 0, 100, 10, 20 }"
        if multi else "DYNO { 0, 100, 0, 20 }"
    )
    return (
        "% Outputing section from dlong = 0 to dlong = 100.\n"
        f"sec0_s0_{lod}: FACE ([< 0, 0, 0 >], [< 1, 0, 0 >], [< 0, 1, 0 >]), LIST {{\n"
        "BSPA ([< 0, 0, 0 >], [< 1, 0, 0 >], [< 0, 1, 0 >]),\n"
        "BSPA ([< 0, 0, 0 >], [< 1, 0, 0 >], [< 0, 1, 0 >]),\n"
        "LIST { nil, nil },\n"
        "% Output left side wall\n" + left + ",\n" + interior + ",\n"
        "% Output right side wall\n" + _poly(10) + ",\n"
        "% Output right side TSOs\nLIST { nil, nil },\n"
        "% Output road surface\n" + _poly(40) + "\n"
        "% Finish the segment\n};\n"
    )


def _reorder(quad):
    records = quad.split(",\n")
    return ",\n".join(records[i] for i in (0, 3, 2, 1))


def test_all_lods_preserve_uvs_auxiliary_polygons_bsp_and_dyno():
    source = "3D VERSION 3.0;\n" + "".join(
        _segment(lod, multi=(lod == "HI")) for lod in ("HI", "MED", "LO")
    )
    fixed, report = fix_native_wall_order(source)
    expected = source.replace(_quad(0, True), _reorder(_quad(0, True))).replace(
        _quad(10), _reorder(_quad(10))
    )
    assert fixed == expected
    assert (report.segments, report.changed, report.already_native) == (3, 6, 0)
    assert not report.warnings
    again, report = fix_native_wall_order(fixed)
    assert again == fixed
    assert (report.changed, report.already_native) == (0, 6)


def test_refuses_pavel_corrected_source():
    source = _segment().replace("DYNO { 0, 100, 0, 20 }", "NIL")
    source = source.replace("% Finish the segment", ", DYNO { 0, 100, 0, 20 }\n% Finish the segment")
    with pytest.raises(ValueError, match="Pavel correction"):
        fix_native_wall_order(source)


def test_process_file_dry_run_and_no_write_on_ambiguous_wall(tmp_path):
    path = tmp_path / "track.3D"
    out = tmp_path / "corrected.3D"
    source = _segment()
    path.write_text(source)
    report = process_file(path, out, fix_native_walls=True, dry_run=True)
    assert report.native_wall_polygons_fixed == 2
    assert not out.exists()
    process_file(path, out, fix_native_walls=True)
    assert out.exists()
    assert path.read_text() == source
    path.write_text(source.replace("% Output left side wall", "% Unknown wall"))
    before = out.read_bytes()
    with pytest.raises(ToolError, match="no file written"):
        process_file(path, out, fix_native_walls=True)
    assert out.read_bytes() == before


def test_modes_are_mutually_exclusive(tmp_path):
    path = tmp_path / "track.3D"
    path.write_text(_segment())
    with pytest.raises(ToolError, match="not both"):
        process_file(path, fix_native_walls=True, fix_elevation=True)
    with pytest.raises(SystemExit):
        build_parser().parse_args([str(path), "--fix-elevation", "--fix-native-walls"])
