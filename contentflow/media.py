"""Plan and run local OCR on one selected PDF page."""
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

from .domain import MAX_BYTES, _unique

_MAX_PDF = 16 * 1024 * 1024
_MAX_PAGES = 1000
_RASTER_SIDE = 1800
_OCR_ROLES = {"ocr", "mixed"}
_ROLES = _OCR_ROLES | {"text", "blank", "undetermined"}


def _local_file(value):
    path = Path(value).absolute()
    if str(path).replace("\\", "/").startswith("//"):
        raise ValueError("expected a local file")
    for part in (*reversed(path.parents), path):
        if part.is_symlink() or part.is_junction():
            raise ValueError("linked input paths are unsupported")
    if not path.is_file():
        raise ValueError("expected a regular file")
    return path


def _read(path, limit):
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError("file exceeds byte limit")
    return data


def _pinned(value, limit):
    filename, expected = value
    if not re.fullmatch(r"[a-f0-9]{64}", expected):
        raise ValueError("expected a lowercase SHA-256 hash")
    path = _local_file(filename)
    data = _read(path, limit)
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"file hash mismatch for {path.name}")
    return path, data


def load_ocr_plan(source, inspection, expected):
    """Tie page-level inspection to the source bytes chosen by the operator."""
    path, pdf = _pinned((source, expected), _MAX_PDF)
    if path.suffix.lower() != ".pdf" or not pdf.startswith(b"%PDF-"):
        raise ValueError("expected a PDF source")
    raw = _read(_local_file(inspection), MAX_BYTES)
    try:
        report = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique)
    except RecursionError as exc:
        raise ValueError("inspection exceeds depth limit") from exc
    if not isinstance(report, dict):
        raise ValueError("invalid PDF inspection")
    total, pages = report.get("total_pages"), report.get("pages")
    if (type(report.get("schema_version")) is not int or report["schema_version"] != 1
            or report.get("complete") is not True or type(total) is not int
            or not 1 <= total <= _MAX_PAGES or type(report.get("inspected_pages")) is not int
            or report["inspected_pages"] != total or not isinstance(pages, list) or len(pages) != total):
        raise ValueError("expected a complete v1 PDF inspection")
    candidates = []
    for number, row in enumerate(pages, start=1):
        if (not isinstance(row, dict) or type(row.get("number")) is not int or row["number"] != number
                or not isinstance(row.get("role"), str) or row["role"] not in _ROLES):
            raise ValueError("invalid page in PDF inspection")
        if row["role"] in _OCR_ROLES:
            candidates.append({"page": number, "role": row["role"]})
    return pdf, {"schema_version": 1, "status": "PLANNED", "source_sha256": expected,
                 "inspection_sha256": sha256(raw).hexdigest(), "candidates": candidates}


def _run(stage, argv, cwd):
    try:
        subprocess.run(argv, cwd=cwd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                       stderr=subprocess.DEVNULL, check=True, timeout=30,
                       env=os.environ | {"OMP_THREAD_LIMIT": "1"})
    except subprocess.TimeoutExpired as exc:
        raise ValueError(f"{stage} timed out") from exc
    except subprocess.CalledProcessError as exc:
        raise ValueError(f"{stage} failed with exit {exc.returncode}") from exc


def recognize_page(pdf, plan, page, renderer, engine, language_data):
    """Return an OCR evidence row for human review without modifying the source."""
    candidate = next((row for row in plan["candidates"] if row["page"] == page), None)
    if candidate is None:
        raise ValueError("select a page listed as an OCR candidate")
    renderer_path, _ = _pinned(renderer, 32 * 1024 * 1024)
    engine_path, _ = _pinned(engine, 32 * 1024 * 1024)
    if os.name == "nt" and any(path.suffix.lower() != ".exe" for path in (renderer_path, engine_path)):
        raise ValueError("expected native Windows executables")
    model_path, model = _pinned(language_data, 16 * 1024 * 1024)
    if not re.fullmatch(r"[a-z][a-z0-9_]{1,31}\.traineddata", model_path.name):
        raise ValueError("expected one Tesseract language data file")
    language = model_path.stem
    with TemporaryDirectory(prefix="contentflow-ocr-") as scratch:
        root = Path(scratch)
        (root / "source.pdf").write_bytes(pdf)
        tessdata = root / "tessdata"
        tessdata.mkdir()
        (tessdata / model_path.name).write_bytes(model)
        _run("PDF rendering", [str(renderer_path), "-f", str(page), "-l", str(page),
                              "-scale-to", str(_RASTER_SIDE), "-png", "-singlefile", "source.pdf", "page"], root)
        image = _read(root / "page.png", 32 * 1024 * 1024)
        _run("OCR", [str(engine_path), "page.png", "ocr", "--tessdata-dir", str(tessdata),
                     "--oem", "1", "--psm", "6", "-l", language], root)
        text = _read(root / "ocr.txt", MAX_BYTES).decode("utf-8")
    return candidate | {"schema_version": 1, "status": "PENDING_REVIEW" if text.strip() else "NO_TEXT_DETECTED",
                        "source_sha256": plan["source_sha256"], "inspection_sha256": plan["inspection_sha256"],
                        "image_sha256": sha256(image).hexdigest(), "renderer_sha256": renderer[1],
                        "engine_sha256": engine[1], "language_data_sha256": language_data[1],
                        "raster_max_side": _RASTER_SIDE, "language": language, "text": text}


def register(parser):
    actions = parser.add_subparsers(dest="media_action", required=True)
    for action in ("ocr-plan", "ocr-page"):
        command = actions.add_parser(action)
        command.add_argument("source", type=Path)
        command.add_argument("--inspection", type=Path, required=True)
        command.add_argument("--sha256", required=True)
        if action == "ocr-page":
            command.add_argument("--page", type=int, required=True)
            for option in ("renderer", "engine", "language-data"):
                command.add_argument(f"--{option}", nargs=2, metavar=("FILE", "SHA256"), required=True)


def run(args):
    pdf, plan = load_ocr_plan(args.source, args.inspection, args.sha256)
    if args.media_action == "ocr-plan":
        return plan
    return recognize_page(pdf, plan, args.page, args.renderer, args.engine, args.language_data)
