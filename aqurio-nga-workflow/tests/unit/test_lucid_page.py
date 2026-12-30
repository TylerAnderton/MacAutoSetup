"""Behavior of the Lucid Standard Import page builder.

Catches wrong color mapping, geometry, connector wiring, clearance, and
id uniqueness — the breaks that make an imported diagram invalid.
"""

from __future__ import annotations

import importlib.util
import json
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parents[2]
LUCID_PATH = (
    ROOT
    / ".cursor"
    / "skills"
    / "build-a-multipage-lucid"
    / "scripts"
    / "lucid_page.py"
)


def _load_lucid() -> ModuleType:
    assert LUCID_PATH.is_file(), f"missing lucid script at {LUCID_PATH}"
    spec = importlib.util.spec_from_file_location("lucid_page", LUCID_PATH)
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_style_maps_named_color_to_fill_and_stroke() -> None:
    lucid = _load_lucid()
    styled = lucid.style("blue")
    assert styled["fill"] == {"type": "color", "color": "#DCEBFF"}
    assert styled["stroke"]["color"] == "#2F6FDB"
    assert styled["stroke"]["width"] == 2
    assert styled["textColor"] == "#1F2937"


def test_style_rejects_unknown_color() -> None:
    lucid = _load_lucid()
    with pytest.raises(KeyError):
        lucid.style("orange")


def test_node_text_includes_title_sub_and_code() -> None:
    lucid = _load_lucid()
    html = lucid.node_text("Book", sub="pick a slot", code="book_appointment")
    assert "<b>Book</b>" in html
    assert "pick a slot" in html
    assert "book_appointment" in html
    assert "Courier New" in html


def test_page_builder_node_centers_bounding_box_on_kind_size() -> None:
    lucid = _load_lucid()
    page = lucid.PageBuilder()
    page.node("n1", "proc", 300, 200, "blue", "Talk")
    shape = page.shapes[0]
    assert shape["id"] == "n1"
    assert shape["type"] == "process"
    # proc is 400x140; center (300, 200) → top-left (100, 130)
    assert shape["boundingBox"] == {"x": 100.0, "y": 130.0, "w": 400, "h": 140}
    assert page.geom["n1"] == (100.0, 130.0, 400.0, 140.0)


def test_line_wires_elbow_endpoints_and_auto_labels() -> None:
    lucid = _load_lucid()
    page = lucid.PageBuilder()
    page.node("a", "proc", 300, 200, "blue", "A")
    page.node("b", "proc", 900, 200, "purple", "B")
    page.line("a", lucid.RIGHT, "b", lucid.LEFT, label="next")
    line = page.lines[0]
    assert line["id"] == "l1"
    assert line["lineType"] == "elbow"
    assert line["endpoint1"]["shapeId"] == "a"
    assert line["endpoint1"]["position"] == {"x": 1.0, "y": 0.5}
    assert line["endpoint2"]["shapeId"] == "b"
    assert line["endpoint2"]["style"] == "arrow"
    assert line["text"][0]["text"] == "<span style='font-size:16px'>next</span>"


def test_prefix_ids_rewrites_shapes_lines_and_geom() -> None:
    lucid = _load_lucid()
    page = lucid.PageBuilder()
    page.node("n1", "term", 300, 200, "green", "Start")
    page.node("n2", "proc", 900, 200, "blue", "Talk")
    page.line("n1", lucid.BOT, "n2", lucid.TOP)
    page.prefix_ids("p1_")
    assert {s["id"] for s in page.shapes} == {"p1_n1", "p1_n2"}
    assert page.lines[0]["id"] == "p1_l1"
    assert page.lines[0]["endpoint1"]["shapeId"] == "p1_n1"
    assert page.lines[0]["endpoint2"]["shapeId"] == "p1_n2"
    assert set(page.geom) == {"p1_n1", "p1_n2"}


def test_close_pairs_reports_shapes_nearer_than_clearance() -> None:
    lucid = _load_lucid()
    page = lucid.PageBuilder()
    page.node("a", "proc_sm", 300, 200, "blue", "A")
    page.node("b", "proc_sm", 320, 200, "blue", "B")
    bad = page.close_pairs(clearance=60)
    assert ("a", "b") in bad or ("b", "a") in bad


def test_close_pairs_empty_when_shapes_are_separated() -> None:
    lucid = _load_lucid()
    page = lucid.PageBuilder()
    page.node("a", "proc", 300, 200, "blue", "A")
    page.node("b", "proc", 900, 200, "blue", "B")
    assert page.close_pairs(clearance=60) == []


def test_duplicate_ids_lists_repeated_shape_or_line_ids() -> None:
    lucid = _load_lucid()
    page = lucid.PageBuilder()
    page.node("dup", "proc", 300, 200, "blue", "A")
    page.shapes.append(dict(page.shapes[0]))  # same id again
    assert "dup" in page.duplicate_ids()


def test_document_from_pages_and_dumps_are_compact_json(tmp_path: Path) -> None:
    lucid = _load_lucid()
    page = lucid.PageBuilder()
    page.node("n1", "term", 300, 200, "green", "Start")
    doc = lucid.document_from_pages([page.to_page("p1", "Overview")])
    assert doc == {"version": 1, "pages": [page.to_page("p1", "Overview")]}
    payload = lucid.dumps(doc)
    # Compact separators between tokens; spaces inside string values are fine.
    assert payload == json.dumps(json.loads(payload), separators=(",", ":"))
    assert json.loads(payload)["version"] == 1
    out = tmp_path / "doc.json"
    nbytes = lucid.write_json(str(out), doc)
    assert out.read_text(encoding="utf-8") == payload
    assert nbytes == len(payload.encode("utf-8"))


def test_document_duplicate_ids_spans_pages() -> None:
    lucid = _load_lucid()
    left = lucid.PageBuilder()
    left.node("shared", "proc", 300, 200, "blue", "A")
    right = lucid.PageBuilder()
    right.node("shared", "proc", 300, 200, "blue", "B")
    doc = lucid.document_from_pages(
        [left.to_page("p1", "One"), right.to_page("p2", "Two")]
    )
    assert "shared" in lucid.document_duplicate_ids(doc)


def test_add_legend_defaults_to_five_convention_swatches() -> None:
    lucid = _load_lucid()
    page = lucid.PageBuilder()
    page.add_legend()
    assert len(page.shapes) == 5
    assert {s["id"] for s in page.shapes} == {"lg1", "lg2", "lg3", "lg4", "lg5"}
    assert all(s["type"] == "rectangle" for s in page.shapes)
