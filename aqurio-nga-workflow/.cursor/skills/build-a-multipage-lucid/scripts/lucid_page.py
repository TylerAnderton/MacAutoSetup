"""Helpers for Lucid Standard Import JSON pages.

Builds flowchart pages with pinned elbow connectors, a fixed color table,
and preflight checks for clearance and duplicate ids. Import-only stdlib.
"""

from __future__ import annotations

import collections
import json
from typing import Any

COLORS: dict[str, tuple[str, str]] = {
    "blue": ("#DCEBFF", "#2F6FDB"),
    "purple": ("#EADCFB", "#7A3FC9"),
    "yellow": ("#FFF3C4", "#C99700"),
    "green": ("#D8F3DC", "#2E8B57"),
    "red": ("#FFD9D6", "#D64545"),
}

BOT = (0.5, 1.0)
TOP = (0.5, 0.0)
LEFT = (0.0, 0.5)
RIGHT = (1.0, 0.5)
RED = "#D64545"
LINE = "#4B5563"
TEXT_COLOR = "#1F2937"
CODE_STYLE = "font-size:13px;font-family:Courier New;color:#4B5563"
CLEARANCE = 60
LEGEND_X = 3400
# Column centers at 600 px pitch.
COLS = (300, 900, 1500, 2100, 2700, 3300)

# kind -> (Lucid shape type, width, height)
KINDS: dict[str, tuple[str, int, int]] = {
    "proc": ("process", 400, 140),
    "tall": ("process", 400, 1200),
    "term": ("terminator", 420, 160),
    "dec": ("decision", 420, 220),
    "proc_sm": ("process", 340, 110),
    "term_sm": ("terminator", 340, 110),
    "dec_sm": ("decision", 360, 190),
}


def style(color: str) -> dict[str, Any]:
    fill, stroke = COLORS[color]
    return {
        "fill": {"type": "color", "color": fill},
        "stroke": {"color": stroke, "width": 2, "style": "solid"},
        "textColor": TEXT_COLOR,
    }


def node_text(title: str, sub: str | None = None, code: str | None = None) -> str:
    inner = f"<b>{title}</b>"
    if sub:
        inner += f"<br><span style='font-size:15px'>{sub}</span>"
    if code:
        inner += f"<br><span style='{CODE_STYLE}'>{code}</span>"
    return f"<p style='font-size:18px;text-align:center'>{inner}</p>"


class PageBuilder:
    """Accumulates shapes and lines for one Lucid page."""

    def __init__(self) -> None:
        self.shapes: list[dict[str, Any]] = []
        self.lines: list[dict[str, Any]] = []
        self.geom: dict[str, tuple[float, float, float, float]] = {}
        self._line_n = 0

    def node(
        self,
        id: str,
        kind: str,
        cx: float,
        cy: float,
        color: str,
        title: str,
        sub: str | None = None,
        code: str | None = None,
    ) -> None:
        shape_type, w, h = KINDS[kind]
        x, y = cx - w / 2, cy - h / 2
        self.geom[id] = (x, y, float(w), float(h))
        self.shapes.append(
            {
                "id": id,
                "type": shape_type,
                "boundingBox": {"x": x, "y": y, "w": w, "h": h},
                "text": node_text(title, sub, code),
                "style": style(color),
            }
        )

    def text(self, id: str, x: float, y: float, w: float, h: float, html: str) -> None:
        self.shapes.append(
            {
                "id": id,
                "type": "text",
                "boundingBox": {"x": x, "y": y, "w": w, "h": h},
                "text": html,
            }
        )

    def rectangle(
        self,
        id: str,
        x: float,
        y: float,
        w: float,
        h: float,
        color: str,
        html: str,
    ) -> None:
        self.shapes.append(
            {
                "id": id,
                "type": "rectangle",
                "boundingBox": {"x": x, "y": y, "w": w, "h": h},
                "text": html,
                "style": style(color),
            }
        )

    def _pt(self, shape_id: str, position: tuple[float, float]) -> tuple[float, float]:
        x, y, w, h = self.geom[shape_id]
        return (x + position[0] * w, y + position[1] * h)

    def line(
        self,
        a: str,
        ap: tuple[float, float],
        b: str,
        bp: tuple[float, float],
        label: str | None = None,
        color: str = LINE,
        dash: str = "solid",
        pos: float | None = None,
    ) -> None:
        self._line_n += 1
        entry: dict[str, Any] = {
            "id": f"l{self._line_n}",
            "lineType": "elbow",
            "endpoint1": {
                "type": "shapeEndpoint",
                "style": "none",
                "shapeId": a,
                "position": {"x": ap[0], "y": ap[1]},
            },
            "endpoint2": {
                "type": "shapeEndpoint",
                "style": "arrow",
                "shapeId": b,
                "position": {"x": bp[0], "y": bp[1]},
            },
            "stroke": {"color": color, "width": 2, "style": dash},
        }
        if label:
            if pos is None:
                (x1, y1), (x2, y2) = self._pt(a, ap), self._pt(b, bp)
                dx, dy = abs(x2 - x1), abs(y2 - y1)
                if ap in (LEFT, RIGHT) and dx and dy:
                    pos = (dx / 2) / (dx + dy)
                else:
                    pos = 0.5
            entry["text"] = [
                {
                    "text": f"<span style='font-size:16px'>{label}</span>",
                    "position": round(pos, 3),
                    "side": "top",
                }
            ]
        self.lines.append(entry)

    def add_legend(
        self,
        x: float = LEGEND_X,
        y0: float = 0,
        spacing: float = 116,
        entries: list[tuple[str, str]] | None = None,
    ) -> None:
        """Five color swatches. Default labels match the conventions skill."""
        if entries is None:
            entries = [
                ("blue", "Agent talks with the caller"),
                ("purple", "System step: checks or books"),
                ("yellow", "Decision point"),
                ("green", "Start, or continue on another page"),
                ("red", "Hand off to a person"),
            ]
        for i, (color, label) in enumerate(entries):
            self.rectangle(
                f"lg{i + 1}",
                x,
                y0 + i * spacing,
                400,
                56,
                color,
                f"<p style='font-size:16px;text-align:center'>{label}</p>",
            )

    def add_side_note(self, html_body: str, x: float = LEGEND_X, y: float = 640, w: float = 400, h: float = 640) -> None:
        """Side note. First line must introduce the gray code-name convention."""
        self.text("note", x, y, w, h, f"<p style='font-size:16px'>{html_body}</p>")

    def prefix_ids(self, prefix: str) -> None:
        """Make every id unique across a multi-page document."""
        for shape in self.shapes:
            shape["id"] = prefix + shape["id"]
        for line in self.lines:
            line["id"] = prefix + line["id"]
            for key in ("endpoint1", "endpoint2"):
                line[key]["shapeId"] = prefix + line[key]["shapeId"]
        self.geom = {prefix + k: v for k, v in self.geom.items()}

    def to_page(self, page_id: str, title: str) -> dict[str, Any]:
        return {
            "id": page_id,
            "title": title,
            "shapes": self.shapes,
            "lines": self.lines,
        }

    def close_pairs(self, clearance: int = CLEARANCE) -> list[tuple[str, str]]:
        """Shape pairs closer than clearance (text and legend swatches ignored)."""
        items = list(self.geom.items())
        bad: list[tuple[str, str]] = []
        for i in range(len(items)):
            for j in range(i + 1, len(items)):
                a, (x1, y1, w1, h1) = items[i]
                b, (x2, y2, w2, h2) = items[j]
                separated = (
                    x1 + w1 + clearance <= x2
                    or x2 + w2 + clearance <= x1
                    or y1 + h1 + clearance <= y2
                    or y2 + h2 + clearance <= y1
                )
                if not separated:
                    bad.append((a, b))
        return bad

    def duplicate_ids(self) -> list[str]:
        counts = collections.Counter(
            item["id"] for item in (*self.shapes, *self.lines)
        )
        return [k for k, v in counts.items() if v > 1]


def document_from_pages(pages: list[dict[str, Any]]) -> dict[str, Any]:
    return {"version": 1, "pages": pages}


def dumps(doc: dict[str, Any]) -> str:
    return json.dumps(doc, separators=(",", ":"))


def document_duplicate_ids(doc: dict[str, Any]) -> list[str]:
    counts = collections.Counter(
        item["id"]
        for page in doc["pages"]
        for item in (*page.get("shapes", []), *page.get("lines", []))
    )
    return [k for k, v in counts.items() if v > 1]


def write_json(path: str, doc: dict[str, Any]) -> int:
    """Write compact JSON; return byte length of the payload."""
    payload = dumps(doc)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(payload)
    return len(payload.encode("utf-8"))
