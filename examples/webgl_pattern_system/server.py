#!/usr/bin/env python3
"""
Production-oriented WebGL pattern dashboard server.

Run:
    python examples/webgl_pattern_system/server.py

Open:
    http://localhost:8765
"""

from __future__ import annotations

import argparse
import base64
import contextlib
import json
import os
import sys
from datetime import datetime, timezone
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO, StringIO
from pathlib import Path
from typing import Any, Optional
from urllib.parse import parse_qs, urlparse

from ancient_science_of_numbers import full_analysis
from ancient_science_of_numbers.harmonies import are_in_harmony


ROOT = Path(__file__).resolve().parent
PROJECT_ROOT = ROOT.parent.parent
BOOK_PDF_ENV_VAR = "ASON_BOOK_PDF_PATH"
BOOK_PDF_DEFAULT = ROOT / "assets" / "ancient-science-of-numbers-original.pdf"
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

DEFAULT_CASE_STUDIES: list[dict[str, Any]] = [
    {
        "id": "zz",
        "label": "ZZ",
        "name": "Zyga Zyga",
        "day": 2,
        "month": 1,
        "year": 2005,
    },
    {
        "id": "gw",
        "label": "GW",
        "name": "George Washington",
        "day": 22,
        "month": 2,
        "year": 1732,
    },
    {
        "id": "ja",
        "label": "JA",
        "name": "Andrew Jackson",
        "day": 15,
        "month": 3,
        "year": 1767,
    },
    {
        "id": "jm",
        "label": "JM",
        "name": "James Monroe",
        "day": 28,
        "month": 4,
        "year": 1758,
    },
]


def _safe_int(value: Optional[str], *, minimum: int, maximum: int, field_name: str) -> Optional[int]:
    if value is None or value == "":
        return None
    try:
        parsed = int(value)
    except ValueError as exc:
        raise ValueError(f"Invalid integer for '{field_name}': {value!r}") from exc
    if not (minimum <= parsed <= maximum):
        raise ValueError(f"'{field_name}' must be between {minimum} and {maximum}.")
    return parsed


def _parse_analysis_query(query: dict[str, list[str]]) -> tuple[str, int, Optional[int], Optional[int], bool]:
    name = (query.get("name", [""])[0] or "").strip()
    if not name:
        raise ValueError("Query parameter 'name' is required.")

    day = _safe_int(query.get("day", [None])[0], minimum=1, maximum=31, field_name="day")
    if day is None:
        raise ValueError("Query parameter 'day' is required.")

    month = _safe_int(query.get("month", [None])[0], minimum=1, maximum=12, field_name="month")
    year = _safe_int(query.get("year", [None])[0], minimum=1, maximum=9999, field_name="year")
    preserve_master_text = (query.get("preserve_master", ["true"])[0] or "true").lower()
    preserve_master = preserve_master_text not in {"0", "false", "no"}
    return name, day, month, year, preserve_master


def _reduce_single_digit(number: int) -> int:
    if number <= 0:
        return 1
    reduced = number
    while reduced > 9:
        reduced = sum(int(ch) for ch in str(reduced))
    return max(1, min(9, reduced))


def _build_pattern_label(name_number: int, birth_number: int, is_perfect: bool, in_harmony: bool) -> str:
    if in_harmony and is_perfect:
        return "Nine-Point Alignment"
    if name_number == birth_number:
        return "Mirror Node Pattern"
    if name_number > 9 or birth_number > 9:
        return "Master Node Compression"
    if in_harmony:
        return "Harmonic Circle Flow"
    return "Cross-Circle Drift"


def _resonance_index(
    *,
    in_harmony: bool,
    structure_score: float,
    living_ratio: float,
    is_perfect: bool,
) -> float:
    score = (
        (1.0 if in_harmony else 0.0) * 0.45
        + structure_score * 0.25
        + living_ratio * 0.20
        + (1.0 if is_perfect else 0.0) * 0.10
    )
    return round(score * 100.0, 1)


def _normalize(value: Optional[int], denominator: float) -> float:
    if value is None:
        return 0.0
    return max(0.0, min(1.0, float(value) / denominator))


def _build_nine_point_distribution(core_numbers: dict[str, Any], cycle_numbers: list[int]) -> dict[str, Any]:
    counts = {i: 0 for i in range(1, 10)}

    core_sources = [
        core_numbers["name_number"],
        core_numbers["birth_number"],
        core_numbers["cornerstone"] or 0,
        core_numbers["keystone"] or 0,
        core_numbers["capstone"] or 0,
    ]
    for number in core_sources:
        counts[_reduce_single_digit(number)] += 3

    for number in cycle_numbers:
        counts[_reduce_single_digit(number)] += 1

    total = sum(counts.values()) or 1
    weights = [round(counts[i] / total, 4) for i in range(1, 10)]
    dominant_nodes = sorted(range(1, 10), key=lambda item: counts[item], reverse=True)[:3]

    return {
        "node_counts": counts,
        "node_weights": weights,
        "dominant_nodes": dominant_nodes,
    }


def analyze_case(
    name: str,
    day: int,
    month: Optional[int],
    year: Optional[int],
    preserve_master: bool = True,
) -> dict[str, Any]:
    result = full_analysis(name, day, month, year, preserve_master=preserve_master)
    name_analysis = result.name_analysis
    birth_analysis = result.birth_analysis

    cycles = name_analysis.cycles
    cycle_numbers = [int(item["number"]) for item in cycles]
    living_count = sum(1 for item in cycles if item.get("is_living"))
    living_ratio = (living_count / len(cycles)) if cycles else 0.0

    cornerstone_number = name_analysis.cornerstone_number
    keystone_number = name_analysis.keystone_number
    capstone_number = name_analysis.capstone_number

    structure_pairs = [
        (cornerstone_number, keystone_number),
        (keystone_number, capstone_number),
        (cornerstone_number, capstone_number),
    ]
    structure_hits = sum(
        1
        for first, second in structure_pairs
        if first is not None and second is not None and are_in_harmony(first, second)
    )
    structure_score = structure_hits / 3.0

    resonance = _resonance_index(
        in_harmony=result.are_in_harmony,
        structure_score=structure_score,
        living_ratio=living_ratio,
        is_perfect=name_analysis.is_perfect,
    )

    core_numbers = {
        "name_number": name_analysis.name_number,
        "birth_number": birth_analysis.birth_number,
        "cornerstone": cornerstone_number,
        "keystone": keystone_number,
        "capstone": capstone_number,
        "name_harmony_group": name_analysis.harmony_group,
        "birth_harmony_group": birth_analysis.harmony_group,
    }

    nine_point = _build_nine_point_distribution(core_numbers, cycle_numbers)
    dominant_nodes = nine_point["dominant_nodes"]

    shader_seed = [
        _normalize(name_analysis.name_number, 33.0),
        _normalize(birth_analysis.birth_number, 33.0),
        _normalize(cornerstone_number, 9.0),
        _normalize(keystone_number, 9.0),
        _normalize(capstone_number, 9.0),
        max(0.0, min(1.0, living_ratio)),
        _normalize(dominant_nodes[0], 9.0),
        max(0.0, min(1.0, resonance / 100.0)),
    ]

    pattern_label = _build_pattern_label(
        name_analysis.name_number,
        birth_analysis.birth_number,
        name_analysis.is_perfect,
        result.are_in_harmony,
    )

    return {
        "subject": {
            "name": name,
            "day": day,
            "month": month,
            "year": year,
        },
        "core_numbers": core_numbers,
        "pattern": {
            "label": pattern_label,
            "in_harmony": result.are_in_harmony,
            "is_perfect_structure": name_analysis.is_perfect,
            "living_ratio": round(living_ratio, 3),
            "living_count": living_count,
            "letters_count": len(name_analysis.letters),
            "structure_score": round(structure_score, 3),
            "resonance_index": resonance,
            "cycle_signature": cycle_numbers[:16],
            "shader_seed": shader_seed,
            "nine_point_nodes": nine_point["node_counts"],
            "nine_point_weights": nine_point["node_weights"],
            "dominant_nodes": dominant_nodes,
        },
        "recommendations": result.recommendations,
        "color": {
            "name_color": name_analysis.color,
            "birth_color": birth_analysis.color,
        },
        "keynote": {
            "name_keynote": name_analysis.keynote,
            "birth_keynote": birth_analysis.keynote,
        },
        "generated_at": datetime.now(timezone.utc).isoformat(),
    }


def _resolve_book_pdf_path() -> Optional[Path]:
    configured = os.environ.get(BOOK_PDF_ENV_VAR, "").strip()
    candidates: list[Path] = []
    if configured:
        configured_path = Path(configured)
        if not configured_path.is_absolute():
            configured_path = PROJECT_ROOT / configured_path
        candidates.append(configured_path)
    candidates.append(BOOK_PDF_DEFAULT)

    for candidate in candidates:
        with contextlib.suppress(Exception):
            resolved = candidate.expanduser().resolve()
            if resolved.is_file():
                return resolved
    return None


def build_theme_metadata() -> dict[str, Any]:
    book_path = _resolve_book_pdf_path()
    return {
        "application_by": "Zyga Zyga",
        "project_name": "Event Horizon - Pattern Observatory",
        "serial_label": "157 // PATTERN OBSERVATORY",
        "tagline": "Analyze the pattern. Capture the signature. Export the artifact.",
        "title": "Pattern Observatory Console",
        "focus": "Name and birth-number structural analysis",
        "circle_model": "Nine-Point Circle",
        "circle_points": [9, 1, 2, 3, 4, 5, 6, 7, 8],
        "book_pdf_available": bool(book_path),
        "book_pdf_url": "/api/original-book-pdf" if book_path else None,
    }


def _split_fixed_width(text: str, width: int = 106) -> list[str]:
    if len(text) <= width:
        return [text]
    chunks: list[str] = []
    current = text
    while len(current) > width:
        chunks.append(current[:width])
        current = current[width:]
    chunks.append(current)
    return chunks


def _build_case_style_text(
    name: str,
    day: int,
    month: Optional[int],
    year: Optional[int],
    preserve_master: bool = True,
) -> str:
    from examples.cli_example import print_full_analysis

    buffer = StringIO()
    with contextlib.redirect_stdout(buffer):
        print_full_analysis(name, day, month, year, preserve_master)
    return buffer.getvalue().rstrip()


def generate_pdf_report(analysis: dict[str, Any], preserve_master: bool = True) -> bytes:
    try:
        from reportlab.lib.pagesizes import A4
        from reportlab.pdfgen import canvas
    except Exception as exc:  # pragma: no cover - dependency fallback
        raise RuntimeError("PDF support is unavailable. Install reportlab.") from exc

    subject = analysis["subject"]
    report_text = _build_case_style_text(
        subject["name"],
        subject["day"],
        subject["month"],
        subject["year"],
        preserve_master=preserve_master,
    )

    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    margin_left = 32
    y = height - 34

    c.setTitle(f"Case Study Report - {subject['name']}")
    c.setFont("Courier", 8.9)

    for raw_line in report_text.splitlines():
        lines = _split_fixed_width(raw_line, width=112)
        for line in lines:
            if y < 28:
                c.showPage()
                c.setFont("Courier", 8.9)
                y = height - 34
            c.drawString(margin_left, y, line)
            y -= 11

    c.save()
    return buffer.getvalue()


def generate_visualization_gif(analysis: dict[str, Any]) -> bytes:
    try:
        import numpy as np
        from PIL import Image, ImageDraw
    except Exception as exc:  # pragma: no cover - dependency fallback
        raise RuntimeError("GIF support is unavailable. Install pillow and numpy.") from exc

    subject = analysis["subject"]
    pattern = analysis["pattern"]
    seed = [float(x) for x in pattern["shader_seed"]]

    width = 480
    height = 480
    frame_count = 26
    duration_ms = 90

    x = np.linspace(-1.0, 1.0, width, dtype=np.float32)
    y = np.linspace(-1.0, 1.0, height, dtype=np.float32)
    xx, yy = np.meshgrid(x, y)
    xx = xx * (width / height)
    rr = np.sqrt(xx * xx + yy * yy) + 1e-6

    frames: list[Any] = []
    for index in range(frame_count):
        t = (index / frame_count) * (2.0 * np.pi)

        wave = np.sin(
            (xx * (2.4 + seed[3] * 3.1))
            + t * (1.35 + seed[0] * 0.72)
            + np.cos(yy * (1.7 + seed[4] * 2.3) - t * 1.1)
        )
        swirl = np.cos(
            (yy * (2.2 + seed[1] * 2.7))
            - t * (1.1 + seed[2] * 0.68)
            + np.sin(xx * (1.5 + seed[5] * 3.0) + t)
        )
        rings = np.sin(rr * (8.2 + seed[7] * 14.5) - t * 2.15)
        lattice = np.cos((xx - yy) * (7.1 + seed[6] * 7.8) + t * 1.65)
        signal = wave * 0.43 + swirl * 0.27 + rings * 0.20 + lattice * 0.10

        band = (np.tanh(signal * 1.08) + 1.0) * 0.5
        pulse = 0.5 + 0.5 * np.sin(t * 5.2 + rr * 10.7 + seed[6] * 4.2)

        red = 30 + 156 * band + 60 * pulse * seed[5]
        green = 22 + 124 * (1.0 - band) + 80 * band * pulse
        blue = 16 + 121 * band + 70 * (1.0 - pulse) * seed[4]

        vignette = np.clip(1.24 - rr, 0.0, 1.0)
        red = np.clip(red * vignette + 20 * (1.0 - vignette), 0, 255)
        green = np.clip(green * vignette + 14 * (1.0 - vignette), 0, 255)
        blue = np.clip(blue * vignette + 10 * (1.0 - vignette), 0, 255)

        rgb = np.stack([red, green, blue], axis=-1).astype(np.uint8)
        frame = Image.fromarray(rgb, mode="RGB")
        draw = ImageDraw.Draw(frame)
        draw.rectangle((14, 12, 456, 68), fill=(12, 9, 7, 145))
        draw.text((22, 18), "WebGL Float Visualization", fill=(236, 214, 180))
        draw.text((22, 38), f"Name: {subject['name']} | Pattern: {pattern['label']}", fill=(224, 200, 168))
        frames.append(frame)

    output = BytesIO()
    frames[0].save(
        output,
        format="GIF",
        save_all=True,
        append_images=frames[1:],
        duration=duration_ms,
        loop=0,
        optimize=False,
        disposal=2,
    )
    return output.getvalue()


def generate_visualization_gif_from_canvas_capture(
    frame_data_urls: list[str],
    *,
    duration_ms: int = 90,
) -> bytes:
    try:
        from PIL import Image
    except Exception as exc:  # pragma: no cover - dependency fallback
        raise RuntimeError("GIF capture support is unavailable. Install pillow.") from exc

    if not frame_data_urls:
        raise ValueError("No captured frames were provided.")

    max_frames = 36
    parsed_frames: list[Any] = []
    for data_url in frame_data_urls[:max_frames]:
        if not isinstance(data_url, str) or "," not in data_url:
            continue
        _, encoded = data_url.split(",", 1)
        raw = base64.b64decode(encoded)
        image = Image.open(BytesIO(raw)).convert("RGB")
        parsed_frames.append(image)

    if not parsed_frames:
        raise ValueError("Unable to decode captured frames.")

    base_size = parsed_frames[0].size
    normalized_frames = [parsed_frames[0]]
    for frame in parsed_frames[1:]:
        if frame.size != base_size:
            normalized_frames.append(frame.resize(base_size))
        else:
            normalized_frames.append(frame)

    output = BytesIO()
    normalized_frames[0].save(
        output,
        format="GIF",
        save_all=True,
        append_images=normalized_frames[1:],
        duration=max(30, min(250, int(duration_ms))),
        loop=0,
        optimize=False,
        disposal=2,
    )
    return output.getvalue()


def _filename_safe(value: str) -> str:
    keep = []
    for char in value:
        if char.isalnum() or char in {"-", "_"}:
            keep.append(char)
        elif char.isspace():
            keep.append("-")
    collapsed = "".join(keep).strip("-")
    return collapsed or "report"


class PatternHandler(SimpleHTTPRequestHandler):
    extensions_map = {
        **SimpleHTTPRequestHandler.extensions_map,
        ".webmanifest": "application/manifest+json",
    }

    def __init__(self, *args: Any, **kwargs: Any):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def _send_json(self, payload: dict[str, Any], status: int = 200) -> None:
        body = json.dumps(payload, ensure_ascii=True).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def _send_binary(
        self,
        payload: bytes,
        *,
        content_type: str,
        filename: str,
        status: int = 200,
    ) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(payload)

    def do_POST(self) -> None:  # noqa: N802 (http handler naming)
        parsed = urlparse(self.path)

        if parsed.path == "/api/visualization-gif-capture":
            try:
                content_length = int(self.headers.get("Content-Length", "0"))
                raw = self.rfile.read(content_length) if content_length > 0 else b"{}"
                payload = json.loads(raw.decode("utf-8"))

                name = str(payload.get("name", "")).strip()
                day = payload.get("day")
                if not name or day in (None, ""):
                    raise ValueError("Fields 'name' and 'day' are required for captured GIF export.")

                frames = payload.get("frames")
                if not isinstance(frames, list) or not frames:
                    raise ValueError("Field 'frames' must be a non-empty list of data URLs.")

                duration_ms = int(payload.get("duration_ms", 90))
                gif_payload = generate_visualization_gif_from_canvas_capture(
                    frames,
                    duration_ms=duration_ms,
                )
                filename = f"{_filename_safe(name)}-webgl-float-visualization.gif"
                self._send_binary(gif_payload, content_type="image/gif", filename=filename)
            except ValueError as exc:
                self._send_json({"error": str(exc)}, status=400)
            except Exception as exc:
                self._send_json({"error": f"Could not export captured WebGL GIF: {exc}"}, status=500)
            return

        self._send_json({"error": "Not found"}, status=404)

    def do_GET(self) -> None:  # noqa: N802 (http handler naming)
        parsed = urlparse(self.path)

        if parsed.path == "/api/health":
            self._send_json({"status": "ok", "service": "webgl-pattern-system"})
            return

        if parsed.path == "/api/original-book-pdf":
            book_path = _resolve_book_pdf_path()
            if not book_path:
                self._send_json(
                    {
                        "error": (
                            "Original book PDF is not configured. "
                            f"Set {BOOK_PDF_ENV_VAR} or place a file at {BOOK_PDF_DEFAULT}."
                        )
                    },
                    status=404,
                )
                return
            try:
                payload = book_path.read_bytes()
                self._send_binary(
                    payload,
                    content_type="application/pdf",
                    filename="ancient-science-of-numbers-original.pdf",
                )
            except Exception as exc:
                self._send_json({"error": f"Could not serve original book PDF: {exc}"}, status=500)
            return

        if parsed.path == "/api/case-studies":
            cases: list[dict[str, Any]] = []
            for case in DEFAULT_CASE_STUDIES:
                analysis = analyze_case(case["name"], case["day"], case["month"], case["year"])
                cases.append(
                    {
                        "id": case["id"],
                        "label": case["label"],
                        "input": {
                            "name": case["name"],
                            "day": case["day"],
                            "month": case["month"],
                            "year": case["year"],
                        },
                        "analysis": analysis,
                    }
                )

            self._send_json(
                {
                    "count": len(cases),
                    "cases": cases,
                    "theme": build_theme_metadata(),
                    "generated_at": datetime.now(timezone.utc).isoformat(),
                }
            )
            return

        if parsed.path == "/api/analyze":
            query = parse_qs(parsed.query)
            try:
                name, day, month, year, preserve_master = _parse_analysis_query(query)
                payload = analyze_case(name, day, month, year, preserve_master=preserve_master)
                self._send_json(payload)
            except ValueError as exc:
                self._send_json({"error": str(exc)}, status=400)
            except Exception as exc:  # pragma: no cover - defensive response surface
                self._send_json({"error": f"Unexpected server error: {exc}"}, status=500)
            return

        if parsed.path == "/api/report":
            query = parse_qs(parsed.query)
            try:
                name, day, month, year, preserve_master = _parse_analysis_query(query)
                analysis = analyze_case(name, day, month, year, preserve_master=preserve_master)
                pdf_payload = generate_pdf_report(analysis, preserve_master=preserve_master)
                filename = f"{_filename_safe(name)}-nine-point-report.pdf"
                self._send_binary(pdf_payload, content_type="application/pdf", filename=filename)
            except ValueError as exc:
                self._send_json({"error": str(exc)}, status=400)
            except Exception as exc:
                self._send_json({"error": f"Could not generate PDF report: {exc}"}, status=500)
            return

        if parsed.path == "/api/visualization-gif":
            query = parse_qs(parsed.query)
            try:
                name, day, month, year, preserve_master = _parse_analysis_query(query)
                analysis = analyze_case(name, day, month, year, preserve_master=preserve_master)
                gif_payload = generate_visualization_gif(analysis)
                filename = f"{_filename_safe(name)}-webgl-float-visualization.gif"
                self._send_binary(gif_payload, content_type="image/gif", filename=filename)
            except ValueError as exc:
                self._send_json({"error": str(exc)}, status=400)
            except Exception as exc:
                self._send_json({"error": f"Could not generate visualization GIF: {exc}"}, status=500)
            return

        if parsed.path == "/":
            self.path = "/index.html"
        return super().do_GET()


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the production WebGL pattern dashboard.")
    parser.add_argument("--host", default="0.0.0.0", help="Bind host (default: 0.0.0.0)")
    parser.add_argument("--port", default=8765, type=int, help="Bind port (default: 8765)")
    args = parser.parse_args()

    server = ThreadingHTTPServer((args.host, args.port), PatternHandler)
    print(f"Pattern Observatory running on http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
