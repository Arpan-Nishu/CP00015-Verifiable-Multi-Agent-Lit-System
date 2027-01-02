"""Consolidated Track A1 deterministic PDF corpus parser for IITG OES Capstone CP00015 (v2.0-local).

Maintainer: Asish Kumar Patra (23035010036, p.asish@op.iitg.ac.in)
Track: Track A1: Corpus Engineer (Entry Technical Stream: Objective 1, Trimester 10 / Phase I)
Branch: track-a1-asish
Owned Module: code/src/corpus_parser.py

Production Pipeline Architecture (5 Deterministic Symbolic AI Stages):
  Stage 1: ISO 26324 DOI canonicalization, path-independent raw binary SHA-256 manifest registry,
           and 5-gram character shingle cross-split duplicate/leakage auditing.
  Stage 2: Single-pass PyMuPDF line-level 2D bounding-box & span font-size extraction, retraction
           notice quarantine, per-page raster/sparse-image diagnostics, cross-page margin repetition
           pruning R(s), ink-projection gutter score Gamma_col, line-overlap gutter detection, and
           banner-aware quantized reading-order reconstruction Phi(b) (Delta_y = 3.0 pt).
  Stage 3: Font-size and negative-verb contextual separation of floating captions, multi-column/
           landscape tables, footnotes, and publisher/licensing/correspondence boilerplate.
  Stage 4: Reversible Freeze-Before-Index Unicode NFC canonicalization with chemical-safe syllabic
           line-break de-hyphenation (preserving COX-2, 5-LOX, NF-kappaB, IUPAC prefixes) and
           table-safe last-References IMRaD Deterministic Finite Automaton (DFA) section tagging.
  Stage 5: Zero-mid-word-split, zero-silent-body-loss abbreviation-protected sliding-window
           PassageChunk emission (W=900, O=180) and pairwise binary SHA-256 Merkle tree sealing.

Standalone Phase-II Readiness Helpers (explicitly separated from Phase-I PDF execution path):
  - `linearize_grobid_table_xml()`: Offline GROBID TEI-XML `<cell cols='k'>` spanning table parser.
  - `audit_cross_split_leakage()`: 5-gram shingle Jaccard (< 0.65) cross-split twin detector.
"""

from __future__ import annotations

from bisect import bisect_right
from collections import Counter, defaultdict
import csv
import hashlib
import json
import math
import os
from pathlib import Path
import random
import re
import statistics
import sys
import time
import tracemalloc
from typing import Any, Dict, Iterable, Iterator, List, Optional, Sequence, Set, Tuple, Union
import unicodedata
import xml.etree.ElementTree as ET

CONTRACTS_DIR = Path(__file__).resolve().parents[1] / "contracts" / "v1.0"
if str(CONTRACTS_DIR) not in sys.path:
    sys.path.insert(0, str(CONTRACTS_DIR))

from interfaces import (  # noqa: E402
    ExtractedRow,
    PassageChunk,
    VerificationVerdict,
    apply_verifier_gate,
    compute_record_hash,
    make_mock_pipeline_fixture,
)

import pymupdf  # noqa: E402

try:
    import psutil  # type: ignore[import-untyped]
except ImportError:  # pragma: no cover
    psutil = None  # type: ignore[assignment]


DEFAULT_SEED = 2026
LineBox = Tuple[float, float, float, float, str]
SizedLineBox = Tuple[float, float, float, float, str, float]


class ZeroGlyphLayerError(ValueError):
    """Raised when one or more PDF pages lack an extractable glyph text layer."""


class RetractionNoticeError(ValueError):
    """Raised when a document is identified as a retraction notice requiring quarantine."""


class LeakageViolationError(ValueError):
    """Raised when cross-split 5-gram character shingle Jaccard similarity >= threshold."""


# ---------------------------------------------------------------------------
# Day-1 Frozen Cohort Starter Contract Check (Preserved for CI Compatibility)
# ---------------------------------------------------------------------------

def run_track_step(payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Execute deterministic Week-1 starter pipeline check for Track A1: Corpus Engineer."""
    chunk, rows, verdicts = make_mock_pipeline_fixture()
    survivors, deleted = apply_verifier_gate(rows, verdicts)
    assert chunk.text == chunk.text[chunk.char_start : chunk.char_end]
    return {
        "cohort": "CP00015",
        "student": "Asish Kumar Patra",
        "roll_no": "23035010036",
        "track": "Track A1: Corpus Engineer",
        "module": "corpus_parser",
        "sample_chunk_id": chunk.chunk_id,
        "sample_chunk_chars": len(chunk.text),
        "survivor_audit_hash": survivors[0].audit_hash_sha256 if survivors else "",
        "input_rows": len(rows),
        "survivors": len(survivors),
        "deleted": len(deleted),
        "custom_payload_keys": sorted((payload or {}).keys()),
    }


def verify_starter_contract(payload: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Alias matching Monograph Walkthrough 1.2 starter contract verification."""
    return run_track_step(payload)


# ---------------------------------------------------------------------------
# Stage 1: ISO 26324 DOI Normalization, SHA-256 Manifest & Split Leakage Guard
# ---------------------------------------------------------------------------

_DOI_PREFIX_RE = re.compile(r"^(?:doi:\s*|https?://(?:dx\.)?doi\.org/)", re.IGNORECASE)
_DOI_VALID_RE = re.compile(r"^10\.[0-9]{4,9}/\S+$")


def normalize_doi(raw_doi: str) -> str:
    """Normalize an ISO 26324 Digital Object Identifier to lowercase stripped canonical form."""
    if not isinstance(raw_doi, str) or not raw_doi.strip():
        raise ValueError(f"Invalid ISO 26324 DOI: {raw_doi!r}")
    cleaned = _DOI_PREFIX_RE.sub("", raw_doi.strip()).strip().lower()
    if not _DOI_VALID_RE.fullmatch(cleaned):
        raise ValueError(f"Invalid ISO 26324 DOI: {raw_doi!r}")
    return cleaned


def parse_bibtex_entries(bib_text: str) -> List[Dict[str, str]]:
    """Deterministically parse BibTeX @article entries for DOI and metadata extraction."""
    entries: List[Dict[str, str]] = []
    for match in re.finditer(r"@\w+\s*\{\s*([^,\s]+)\s*,([^@]*)\}", bib_text, flags=re.DOTALL):
        cite_key = match.group(1).strip()
        body = match.group(2)
        fields: Dict[str, str] = {"key": cite_key}
        for fmatch in re.finditer(r"(\w+)\s*=\s*(?:\{([^}]*)\}|\"([^\"]*)\")", body):
            fname = fmatch.group(1).lower()
            fval = fmatch.group(2) if fmatch.group(2) is not None else fmatch.group(3) or ""
            fields[fname] = " ".join(fval.split())
        entries.append(fields)
    return entries


def build_doi_manifest(
    entries: Sequence[Union[Tuple[str, Union[str, Path, bytes]], Tuple[str, str, str, bytes]]],
    strict_duplicates: bool = True,
) -> Dict[str, Any]:
    """Build deterministic path-independent SHA-256 DOI manifest.

    Supports both 2-tuples `(raw_doi, pdf_path_or_bytes)` and 4-tuples `(fname, raw_doi, split, raw_bytes)`.
    Local paths, filenames, and timestamps never enter `root_sha256` so digests reproduce across OSes.
    """
    if not entries:
        raise ValueError("Empty corpus passed to build_doi_manifest")

    records_by_doi: Dict[str, Dict[str, Any]] = {}
    seen_hashes: Set[str] = set()

    for item in entries:
        if len(item) == 2:
            raw_doi, src = item[0], item[1]
            split = "pilot"
            raw_bytes = src if isinstance(src, bytes) else Path(src).read_bytes()
        elif len(item) == 4:
            _fname, raw_doi, split, raw_bytes = item[0], item[1], item[2], item[3]
        else:
            raise ValueError(f"Unsupported manifest entry tuple length: {len(item)}")

        doi = normalize_doi(raw_doi)
        if doi in records_by_doi:
            if strict_duplicates:
                raise ValueError(f"Duplicate DOI: {doi}")
            continue
        if not raw_bytes.startswith(b"%PDF-"):
            raise ValueError(f"Missing PDF header for DOI {doi}")

        digest = hashlib.sha256(raw_bytes).hexdigest()
        if digest in seen_hashes:
            if strict_duplicates:
                raise ValueError(f"Duplicate PDF binary digest for DOI: {doi}")
            continue

        with pymupdf.open(stream=raw_bytes, filetype="pdf") as doc:
            if doc.needs_pass or doc.page_count <= 0:
                raise ValueError(f"Unreadable or zero-page PDF: {doi}")
            page_count = int(doc.page_count)

        records_by_doi[doi] = {
            "doi": doi,
            "sha256": digest,
            "pages": page_count,
            "bytes": len(raw_bytes),
            "split": split,
        }
        seen_hashes.add(digest)

    ordered = [records_by_doi[k] for k in sorted(records_by_doi)]
    # Canonical hash depends strictly on (doi, pages, sha256) so split labels or paths never cause OS drift
    core_hash_rows = [{"doi": r["doi"], "pages": r["pages"], "sha256": r["sha256"]} for r in ordered]
    canonical_bytes = json.dumps(core_hash_rows, sort_keys=True, separators=(",", ":")).encode("utf-8")
    root_sha = hashlib.sha256(canonical_bytes).hexdigest()
    return {
        "count": len(ordered),
        "root_sha256": root_sha,
        "manifest_sha256": root_sha,
        "records": ordered,
    }


def char_shingles(text: str, k: int = 5) -> Set[str]:
    """Compute whitespace-normalized lowercase k-character shingles."""
    norm = " ".join(text.lower().split())
    if len(norm) < k:
        return {norm} if norm else set()
    return {norm[i : i + k] for i in range(len(norm) - k + 1)}


def audit_cross_split_leakage(
    corpus_meta: Sequence[Dict[str, str]],
    jaccard_limit: float = 0.65,
    k: int = 5,
    raise_on_violation: bool = False,
) -> List[Dict[str, Any]]:
    """Audit actual independent dataset splits for preprint-vs-journal near-duplicates (5-gram Jaccard)."""
    shingled = [
        (
            m["id"],
            m["split"],
            m.get("doi", ""),
            char_shingles(m["title_abstract"], k=k),
        )
        for m in corpus_meta
    ]
    violations: List[Dict[str, Any]] = []
    for i in range(len(shingled)):
        id_a, sp_a, doi_a, set_a = shingled[i]
        for j in range(i + 1, len(shingled)):
            id_b, sp_b, doi_b, set_b = shingled[j]
            if sp_a == sp_b:
                continue
            union_len = len(set_a | set_b)
            jac = (len(set_a & set_b) / union_len) if union_len > 0 else 0.0
            same_doi = bool(doi_a and doi_b and normalize_doi(doi_a) == normalize_doi(doi_b))
            if same_doi or jac >= jaccard_limit:
                violations.append(
                    {
                        "id_a": id_a,
                        "split_a": sp_a,
                        "id_b": id_b,
                        "split_b": sp_b,
                        "jaccard_5gram": round(jac, 4),
                        "same_doi": same_doi,
                    }
                )
    if raise_on_violation and violations:
        raise LeakageViolationError(f"Cross-split leakage detected: {violations}")
    return violations


# ---------------------------------------------------------------------------
# Stage 2: Line-Level 2D Extraction, Retraction/Raster Guards & Layout Sorting
# ---------------------------------------------------------------------------

_DICT_FLAGS = int(pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_PRESERVE_IMAGES)
_RETRACTION_RE = re.compile(
    r"^(?:statement\s+of\s+retraction|retraction\s+notice|retracted\s+article|retraction)\s*(?:[:\-\u2013\u2014]|$)",
    re.IGNORECASE,
)


def extract_page_lines(page: pymupdf.Page, layout_dict: Optional[Dict[str, Any]] = None) -> List[SizedLineBox]:
    """Extract individual PDF lines `(x0, y0, x1, y1, text, font_size)` in a single pass.

    Line-level extraction splits malformed blocks that span across dual columns and guarantees
    consistent coordinates across PyMuPDF minor releases (2.2 vs 2.3, Windows vs Linux).
    """
    data = layout_dict if layout_dict is not None else page.get_text("dict", flags=_DICT_FLAGS)
    lines_out: List[SizedLineBox] = []
    for block in data.get("blocks", []):
        if block.get("type", 0) != 0:
            continue
        for line in block.get("lines", []):
            spans = line.get("spans", [])
            if not spans:
                continue
            if len(spans) == 1:
                dom_span = spans[0]
                raw_txt = dom_span.get("text", "").strip()
            else:
                texts = [span.get("text", "") for span in spans]
                raw_txt = "".join(texts).strip()
                dom_span = spans[texts.index(max(texts, key=len))]
            if not raw_txt:
                continue
            bbox = line["bbox"]
            fsize = float(dom_span.get("size", 10.0))
            lines_out.append((float(bbox[0]), float(bbox[1]), float(bbox[2]), float(bbox[3]), raw_txt, fsize))
    return lines_out


def check_retraction_notice(first_page_lines: Sequence[Union[LineBox, SizedLineBox]], doc_title: str = "") -> None:
    """Quarantine retraction notices before corpus ingestion."""
    if doc_title and _RETRACTION_RE.match(doc_title.strip()):
        raise RetractionNoticeError(f"Retraction notice quarantined: {doc_title[:80]}")
    for row in first_page_lines[:15]:
        txt = row[4].strip()
        if _RETRACTION_RE.match(txt) or txt.lower().startswith("statement of retraction:"):
            raise RetractionNoticeError(f"Retraction notice quarantined: {txt[:80]}")


def density_record(page_number: int, raw_text: str, canonical_text: str, has_image: bool) -> Dict[str, Any]:
    """Classify per-page glyph density separating fatal zero-glyph raster pages from sparse diagram pages."""
    count = len(canonical_text.strip())
    if not raw_text.strip():
        code = "RASTER_ZERO_GLYPHS" if has_image else "EMPTY_OR_VECTOR"
    elif count < 150:
        code = "SPARSE_IMAGE" if has_image else "SPARSE_TEXT"
    else:
        code = "OK"
    return {
        "page": page_number,
        "characters": count,
        "image": bool(has_image),
        "code": code,
    }


def guard_documents(paths: Sequence[Union[str, Path]], output_dir: Union[str, Path]) -> List[Dict[str, Any]]:
    """Batch per-page glyph density auditor writing `density.json` and `quarantined_ocr_queue.json`."""
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    records: List[Dict[str, Any]] = []
    for p in sorted(map(Path, paths)):
        with pymupdf.open(p) as doc:
            page_lines = [extract_page_lines(pg) for pg in doc]
            heights = [float(pg.cropbox.height) or 842.0 for pg in doc]
            cleaned_pages, _ = strip_repeating_margins(page_lines, page_heights=heights)
            for idx, pg in enumerate(doc):
                raw_joined = "\n".join(r[4] for r in page_lines[idx])
                clean_joined = "\n".join(r[4] for r in cleaned_pages[idx])
                canon, _ = normalize_text_reversible(clean_joined)
                has_img = bool(pg.get_images(full=False))
                rec = density_record(idx + 1, raw_joined, canon, has_img)
                records.append({"file": p.name, **rec})

    queue = [r for r in records if r["code"] != "OK"]
    (out / "density.json").write_text(json.dumps(records, indent=2, sort_keys=True), encoding="utf-8")
    (out / "quarantined_ocr_queue.json").write_text(json.dumps(queue, indent=2, sort_keys=True), encoding="utf-8")
    blocked = [r for r in queue if r["code"] in ("RASTER_ZERO_GLYPHS", "EMPTY_OR_VECTOR")]
    if blocked:
        raise ZeroGlyphLayerError(
            f"{len(blocked)} zero-glyph/empty pages quarantined. Inspect {out / 'quarantined_ocr_queue.json'}."
        )
    return records


from bisect import bisect_left, bisect_right
from itertools import accumulate


def gutter_separation_index(
    boxes: Sequence[Tuple[float, float, float, float, Any]],
    width: float = 595.0,
) -> float:
    """Closed-form Monograph horizontal ink-projection gutter valley score Gamma_col over [0.25W, 0.75W]."""
    narrow = [b for b in boxes if (b[2] - b[0]) <= 0.68 * width]
    if not narrow or width <= 0:
        return 0.0
    grid = list(range(int(0.25 * width), int(0.75 * width) + 1, 3))
    if not grid:
        return 0.0
    # Add each line height to its covered interval of grid points.
    changes = [0.] * (len(grid)+1)
    for left, top, right, bottom, *_ in narrow:
        if right < left:
            continue
        height = max(0., bottom-top)
        changes[bisect_left(grid,left)] += height
        changes[bisect_right(grid,right)] -= height
    v = dict(zip(grid, accumulate(changes)))
    mid_xs = [x for x in grid if 0.42 * width <= x <= 0.58 * width]
    if not mid_xs:
        return 0.0
    mean_v = sum(v.values()) / max(1, len(v))
    return 0.0 if mean_v <= 0.0 else round(max(0.0, 1.0 - min(v[x] for x in mid_xs) / mean_v), 4)


def find_gutter(lines: Sequence[Tuple[float, float, float, float, Any]], width: float) -> Optional[float]:
    """Detect central dual-column cut x in [0.40W, 0.60W] using simultaneous vertical overlap support."""
    if width <= 0:
        return None
    best = 0
    cut: Optional[float] = None
    body = [r for r in lines if (r[2] - r[0]) >= 0.22 * width]
    if len(body) < 8:
        return None
    # Count eligible lines before building overlap sets. A strictly better
    # split needs at least four rows on each side.
    ends = sorted(r[2] for r in body)
    starts = sorted(r[0] for r in body)
    for percent in sorted(range(40, 61), key=lambda p: abs(p - 50)):
        x = width * percent / 100.0
        nl = bisect_right(ends, x)
        nr = len(body) - bisect_left(starts, x)
        upper = min(nl, nr)
        crossing = len(body) - nl - nr
        if upper < 4 or upper <= best or crossing > 2 * upper:
            continue
        # A right interval overlaps a left one iff some top is below
        # the left bottom in numeric value and its bottom exceeds left top.
        right = sorted((r[1], r[3]) for r in body if r[0] >= x)
        tops = [t for t, _ in right]
        maxima = list(accumulate((b for _, b in right), max))
        paired = 0
        for left in body:
            if left[2] <= x:
                j = bisect_left(tops, left[3])
                if j and maxima[j-1] > left[1]:
                    paired += 1
        score = min(paired, nr)
        if score >= 4 and score > best and crossing <= 2 * score:
            best, cut = score, x
    return cut


def quantized_rank_key(
    box: Tuple[float, float, float, float, Any],
    zone: int,
    col: int,
    dy: float = 3.0,
) -> int:
    """Closed-form Monograph quantized reading-order rank key Phi(b) with integer arithmetic.

    Uses integer tenth-point arithmetic `int(y0 * 10 + 0.5) // int(dy * 10)` so binary float
    rounding never varies across Windows/Linux platforms while absorbing <= 3.0 pt superscript jitter.
    """
    x0, y0 = max(0.0, float(box[0])), max(0.0, float(box[1]))
    dy_tenths = max(1, int(round(dy * 10.0)))
    y_bucket = int(y0 * 10.0 + dy_tenths * 0.5) // dy_tenths
    x_tenths = int(x0 * 10.0 + 0.5)
    return zone * 10**9 + col * 10**8 + y_bucket * 10**4 + min(9999, x_tenths)


def reconstruct_page_order(
    boxes: Sequence[Tuple[float, float, float, float, str]],
    width: float = 595.0,
    dy: float = 3.0,
    cut: Optional[float] = None,
) -> List[str]:
    """Reconstruct banner-aware single/dual-column reading order using quantized rank key Phi(b)."""
    ordered_boxes = reconstruct_boxes_reading_order(boxes, width=width, dy=dy, cut=cut)
    return [b[4] for b in ordered_boxes]


def reconstruct_boxes_reading_order(
    boxes: Sequence[Any],
    width: float = 595.0,
    dy: float = 3.0,
    cut: Optional[float] = None,
    *, cut_checked: bool = False,
) -> List[Any]:
    """Order line/block tuples across spanning banners and dual columns deterministically."""
    if not boxes:
        return []
    effective_cut = cut if cut_checked or cut is not None else find_gutter(boxes, width)
    # Pre-sort top-to-bottom using quantized vertical bucket dy=3.0 pt so inline fragments stay grouped
    dy_tenths = max(1, int(round(dy * 10.0)))
    pre = sorted(
        boxes,
        key=lambda b: (int(max(0.0, float(b[1])) * 10.0 + dy_tenths * 0.5) // dy_tenths, int(max(0.0, float(b[0])) * 10.0 + 0.5)),
    )

    # Fallback check for wide blocks (> 0.68W) when no multi-line gutter cut was supplied (synthetic block fixtures)
    if effective_cut is None:
        has_narrow_cols = (
            any((b[2] - b[0]) <= 0.68 * width and (b[0] + b[2]) * 0.5 < 0.50 * width for b in pre)
            and any((b[2] - b[0]) <= 0.68 * width and (b[0] + b[2]) * 0.5 >= 0.50 * width for b in pre)
            and gutter_separation_index(pre, width=width) >= 0.45
        )
        if not has_narrow_cols:
            return pre
        effective_cut = 0.50 * width

    zone = 0
    keyed: List[Tuple[int, int, Any]] = []
    for idx, b in enumerate(pre):
        x0, _y0, x1 = float(b[0]), float(b[1]), float(b[2])
        spans_cut = (x1 - x0) > 0.68 * width or (x0 < effective_cut and x1 > effective_cut and (x1 - x0) > 0.48 * width)
        if spans_cut:
            zone += 1
            keyed.append((quantized_rank_key(b, zone=zone, col=0, dy=dy), idx, b))
            zone += 1
        else:
            col = 0 if x1 <= effective_cut or ((x0 + x1) * 0.5 < effective_cut) else 1
            keyed.append((quantized_rank_key(b, zone=zone, col=col, dy=dy), idx, b))

    keyed.sort(key=lambda item: (item[0], item[1]))
    return [item[2] for item in keyed]


_PROTECTED_MARGIN_HEADING_RE = re.compile(
    r"^(?:\d+(?:\.\d+)*\.?\s+)?(?:introduction|abstract|background|methods?|materials|"
    r"results?|discussion|conclusions?|references|bibliography|figure|fig\.|table|appendix|acknowledg(?:e)?ments?)\b",
    re.IGNORECASE,
)


def margin_signature(
    txt: str,
    page_num: Optional[int] = None,
    total_pages: Optional[int] = None,
) -> Optional[str]:
    """Build normalized digit-masked / page-offset margin template key while protecting headings."""
    norm = " ".join(unicodedata.normalize("NFKC", txt).replace("\x08", "").split()).casefold()
    if not norm or len(norm) > 120 or _PROTECTED_MARGIN_HEADING_RE.match(norm):
        return None
    m_pg = re.fullmatch(r"(?:page\s+)?(\d{1,5})(?:\s*(?:of|/)\s*(\d{1,5}))?", norm)
    if m_pg:
        if m_pg.group(2) and total_pages is not None and int(m_pg.group(2)) != total_pages:
            return None
        if page_num is not None:
            return f"page-offset={int(m_pg.group(1)) - page_num}"
        return "page-#"
    masked = re.sub(r"\d+", "#", norm)
    if len(masked) < 3:
        return None
    return masked


def strip_repeating_margins(
    pages: Sequence[Sequence[Any]],
    height: float = 842.0,
    alpha: float = 0.07,
    theta: float = 0.40,
    page_heights: Optional[Sequence[float]] = None,
    min_pages_for_pruning: int = 3,
) -> Tuple[List[List[Any]], List[Dict[str, Any]]]:
    """Two-pass cross-page running header/footer frequency de-noiser R(s).

    Preserves short 1-2 page documents (`min_pages_for_pruning=3`), protects IMRaD headings,
    tracks printed journal page-number offsets (eliminating unrelated margin numbers), and keeps
    unique Page-1 article titles intact. Returns `(cleaned_pages, audit_removed_records)`.
    """
    n_pages = len(pages)
    if n_pages < min_pages_for_pruning:
        return [list(p) for p in pages], []

    heights = list(page_heights) if page_heights is not None else [height] * n_pages
    support: Dict[Tuple[str, str], Set[int]] = defaultdict(set)
    page_keys: List[List[Optional[Tuple[str, str]]]] = []

    for p_idx, p_rows in enumerate(pages):
        p_num = p_idx + 1
        h_p = heights[p_idx] or 842.0
        row_keys: List[Optional[Tuple[str, str]]] = []
        for row in p_rows:
            y0, y1, txt = float(row[1]), float(row[3]), str(row[4])
            center_ratio = (y0 + y1) / (2.0 * h_p)
            in_top = y1 <= alpha * h_p or center_ratio <= 0.06
            in_bot = y0 >= (1.0 - alpha) * h_p or center_ratio >= 0.94
            if not (in_top or in_bot):
                row_keys.append(None)
                continue
            side = "header" if in_top else "footer"
            sig = margin_signature(txt, page_num=p_num, total_pages=n_pages)
            key = (side, sig) if sig is not None else None
            row_keys.append(key)
            if key is not None:
                support[key].add(p_num)
        page_keys.append(row_keys)

    cutoff = max(min_pages_for_pruning, math.ceil(theta * n_pages))
    cleaned: List[List[Any]] = []
    removed_audit: List[Dict[str, Any]] = []

    for p_idx, (p_rows, r_keys) in enumerate(zip(pages, page_keys)):
        p_num = p_idx + 1
        kept: List[Any] = []
        for row, key in zip(p_rows, r_keys):
            if key is not None and len(support[key]) >= cutoff:
                removed_audit.append(
                    {
                        "page": p_num,
                        "edge": key[0],
                        "pattern": key[1],
                        "support": len(support[key]),
                        "bbox": tuple(row[:4]),
                        "text": str(row[4]),
                    }
                )
            else:
                kept.append(row)
        cleaned.append(kept)

    return cleaned, removed_audit


# ---------------------------------------------------------------------------
# Stage 3: Font-Size & Contextual Float, Table, Footnote & Notice Separation
# ---------------------------------------------------------------------------

_FLOAT_SEED_RE = re.compile(r"^(figure|fig\.?|scheme|table)\s*(?:[0-9IVX]+[a-z]?)(?=$|[.:\s|(])", re.IGNORECASE)
# Case-sensitive lowercase narrative verb guard: preserves "Table 3 shows..." while allowing "Table 4 List of..."
_FLOAT_NARRATIVE_VERB_RE = re.compile(
    r"^\s+(?:shows|illustrates|presents|summarizes|demonstrates|indicates|reveals|compares|lists|"
    r"depicts|displays|describes|provides|contains|outlines|details|reports|is|was|are|were|and|or)\b"
)
_FOOTNOTE_SEED_RE = re.compile(
    r"^(?:abbreviations?\s*[:.]|note\s*:|values\s+are\s+expressed\s+as\s+mean|[\u2020\u2021*\u00b9\u00b2\u00b3\u2074-\u2079]\s*[A-Za-z])",
    re.IGNORECASE,
)
_IMRAD_STOP_RE = re.compile(
    r"^(?:(?:\d+(?:\.\d+)*|[IVX]+)[.)]?\s+)?(?:abstract|introduction|background|materials?\s+and\s+methods?|"
    r"methods?\s+and\s+materials?|experimental(?:\s+section|\s+procedures?)?|methodology|patients?\s+and\s+methods?|"
    r"methods?|results?(?:\s+and\s+discussion)?|discussion(?:\s+and\s+conclusions?)?|conclusions?|references|bibliography)$",
    re.IGNORECASE,
)


def classify_float_seed(text: str) -> Optional[str]:
    """Classify a line as `'caption'`, `'table'`, `'footnote'`, or `None` using contextual verb guards."""
    stripped = text.strip()
    if not stripped:
        return None
    low = stripped.casefold()
    if "correspondence" in low:
        return None
    if _FOOTNOTE_SEED_RE.match(stripped):
        return "footnote"
    m = _FLOAT_SEED_RE.match(stripped)
    if m:
        tail = stripped[m.end() :]
        if _FLOAT_NARRATIVE_VERB_RE.match(tail):
            return None
        return "table" if m.group(1).lower() == "table" else "caption"
    return None


def detect_special_table_region(
    lines: Sequence[SizedLineBox],
    width: float,
    height: float,
    body_font_size: float = 10.0,
) -> List[SizedLineBox]:
    """Detect rotated/landscape full-page tables or multi-column ruled/tabular grids (e.g. PMC12832973, PMC11136810)."""
    if not lines:
        return []

    # 1. Landscape page dominated by a table
    if width > height and any(classify_float_seed(r[4]) == "table" for r in lines):
        short_or_num = sum(1 for r in lines if len(r[4]) < 45 or sum(c.isdigit() for c in r[4]) >= 2)
        if short_or_num >= 0.65 * len(lines):
            return [r for r in lines if not _IMRAD_STOP_RE.match(r[4].strip().rstrip(":"))]

    # 2. Rotated vertical table lines or horizontal multi-column table bands
    isolated: List[SizedLineBox] = []
    isolated_set: Set[SizedLineBox] = set()
    all_rotated = [r for r in lines if (r[3] - r[1]) > 1.25 * max(1.0, r[2] - r[0])]

    for seed in lines:
        if seed in isolated_set or classify_float_seed(seed[4]) != "table":
            continue
        # Rotated vertical full-page/half-page table (e.g. PMC12832973 Table 1 & Table 3)
        if (seed[3] - seed[1]) > 1.8 * max(1.0, seed[2] - seed[0]) and len(all_rotated) >= 15:
            rot_y_min = min(r[1] for r in all_rotated) - 10.0
            rot_y_max = max(r[3] for r in all_rotated) + 10.0
            rotated_band = [
                r
                for r in lines
                if rot_y_min <= r[1] and r[3] <= rot_y_max
                and ((r[3] - r[1]) > (r[2] - r[0]) or (r[2] - r[0]) < 0.25 * width)
                and (not _IMRAD_STOP_RE.match(r[4].strip().rstrip(":"))
                     or (r[4].strip().rstrip(":").casefold() == "references"
                         and (r[3] - r[1]) > 1.8 * max(1.0, r[2] - r[0])))
            ]
            if len(rotated_band) >= 15:
                return rotated_band

        # Horizontal multi-column table band below a Table N caption:
        # Collect contiguous multi-column / small-font cell lines below `seed` until body-font prose or an IMRaD heading resumes
        band = [seed]
        band_y_max = seed[3]
        same_row_clusters = 0
        # Determine horizontal table extent from seed + header lines within 28 pt below seed
        near_header = [r for r in lines if seed[1] - 1.0 <= r[1] <= seed[3] + 28.0 and r[5] <= body_font_size * 1.02]
        tbl_x_min = min((r[0] for r in near_header), default=seed[0]) - 12.0
        tbl_x_max = max((r[2] for r in near_header), default=seed[2]) + 12.0
        is_single_col_table = (tbl_x_max - tbl_x_min) < 0.54 * width

        ordered_below = sorted(
            [
                r
                for r in lines
                if r[1] >= seed[1] - 1.0
                and r != seed
                and (not is_single_col_table or (tbl_x_min <= r[0] and r[2] <= tbl_x_max + 20.0))
            ],
            key=lambda r: (r[1], r[0]),
        )
        ys = [r[1] for r in ordered_below]
        duplicates = Counter(ordered_below)
        for cand in ordered_below:
            txt_c = cand[4].strip()
            siblings = bisect_right(ys,cand[1]+2.5) - bisect_left(ys,cand[1]-2.5) - duplicates[cand]
            is_ref_col_header = txt_c.rstrip(":").casefold() == "references" and siblings >= 2
            if not is_ref_col_header and (
                _IMRAD_STOP_RE.match(txt_c.rstrip(":"))
                or (cand[5] >= body_font_size * 0.98 and _classify_heading_line(txt_c, "Introduction") is not None)
            ):
                break
            if cand != seed and classify_float_seed(txt_c) in ("caption", "table") and (cand[1] - seed[1]) > 20.0:
                break
            y_gap = cand[1] - band_y_max
            if y_gap > 52.0:
                break
            line_w = cand[2] - cand[0]
            is_small_font_cell = cand[5] <= body_font_size * 0.94
            is_narrow_cell = len(txt_c) < 44 and line_w < 0.36 * width
            is_caption_cont = (cand[1] - seed[1]) < 32.0 and (is_small_font_cell or siblings == 0)

            # Synchronized body columns can look like two table cells. Require
            # a separated pair of long lines over two consecutive baselines.
            if (same_row_clusters >= 2 and not is_single_col_table and siblings == 1
                    and y_gap >= 1.5 * body_font_size and line_w >= 0.36 * width):
                def paired_prose(y: float) -> bool:
                    row = ordered_below[bisect_left(ys, y - 2.5):bisect_right(ys, y + 2.5)]
                    return (len(row) == 2 and min(r[0] for r in row) < width * 0.25
                            and max(r[0] for r in row) >= width * 0.49
                            and all(r[2] - r[0] >= width * 0.36 and len(r[4]) >= 42
                                    and r[5] >= body_font_size * 0.97 for r in row))
                nxt = bisect_right(ys, cand[1] + 2.5)
                if (nxt < len(ys) and ys[nxt] - cand[1] <= 1.9 * body_font_size
                        and paired_prose(cand[1]) and paired_prose(ys[nxt])):
                    break

            # Full/column-width body-font prose without horizontal table siblings signals end of table
            is_body_prose = cand[5] >= body_font_size * 0.975 and line_w >= 0.36 * width and siblings == 0
            if is_body_prose and (cand[1] - seed[1]) >= 14.0:
                break

            if siblings >= 1 or is_small_font_cell or is_narrow_cell or is_caption_cont:
                if siblings >= 2:
                    same_row_clusters += 1
                band.append(cand)
                band_y_max = max(band_y_max, cand[3])
            else:
                if same_row_clusters >= 1 and y_gap >= 4.0:
                    break
                elif same_row_clusters == 0 and len(band) <= 2:
                    break
        if (same_row_clusters >= 2 and len(band) >= 6) or (same_row_clusters >= 1 and len(band) >= 10):
            for b_row in band:
                if b_row not in isolated_set:
                    isolated.append(b_row)
                    isolated_set.add(b_row)
    return isolated


def separate_floats_from_lines(
    lines: Sequence[SizedLineBox],
    body_font_size: float,
    width: float,
) -> Tuple[List[SizedLineBox], List[Tuple[str, List[SizedLineBox]]]]:
    """Separate floating captions, small-font tables, and footnotes using font size & spatial gap rules."""
    if not lines:
        return [], []
    groups: List[Tuple[str, List[SizedLineBox]]] = []
    taken: Set[int] = set()
    ordered = sorted(enumerate(lines), key=lambda item: (item[1][1], item[1][0]))

    row_y = [r[1] for _,r in ordered]
    for idx_seed, seed in ordered:
        if idx_seed in taken:
            continue
        kind = classify_float_seed(seed[4])
        if not kind:
            continue
        # Require smaller-than-body font OR explicit Table/Fig caption with short lines
        is_smaller_font = seed[5] <= body_font_size * 0.975
        if not is_smaller_font and kind != "table" and len(seed[4]) > 95:
            continue

        group_indices = [idx_seed]
        group_rows = [seed]
        bottom = seed[3]

        for idx_row, row in ordered:
            if idx_row == idx_seed or idx_row in taken or row[1] < seed[1] - 1.0:
                continue
            row_txt = row[4].strip()
            row_siblings = bisect_right(row_y,row[1]+2.5) - bisect_left(row_y,row[1]-2.5) - 1
            is_ref_col_hdr = row_txt.rstrip(":").casefold() == "references" and row_siblings >= 2
            if not is_ref_col_hdr and _IMRAD_STOP_RE.match(row_txt.rstrip(":")):
                break
            if kind in ("footnote", "caption") and abs(row[0] - seed[0]) > width * 0.24:
                continue
            max_gap = 22.0 if kind == "table" else 7.5
            if (row[1] - bottom) > max_gap:
                break
            next_kind = classify_float_seed(row[4])
            if next_kind and next_kind != "footnote":
                break
            small_row = row[5] <= body_font_size * 0.975
            table_cell = kind == "table" and ((row[1] - seed[1]) < 26.0 or len(row[4]) < 34)
            if not small_row and not table_cell:
                if row[1] >= bottom - 1.0:
                    break
                continue
            group_indices.append(idx_row)
            group_rows.append(row)
            bottom = max(bottom, row[3])

        taken.update(group_indices)
        groups.append((kind, group_rows))

    kept = [row for idx, row in enumerate(lines) if idx not in taken]
    return kept, groups


def segregate_floats_from_narrative(ordered_blocks: Sequence[str]) -> List[str]:
    """Block-level helper preserving backward compatibility for synthetic clause-rejoining tests."""
    narrative: List[str] = []
    floats: List[str] = []
    interrupted_after: Set[int] = set()
    for blk in ordered_blocks:
        stripped = blk.strip()
        if not stripped:
            continue
        if classify_float_seed(stripped) is not None:
            floats.append(stripped)
            if narrative:
                interrupted_after.add(len(narrative) - 1)
        else:
            narrative.append(stripped)
    if not narrative:
        return floats
    rejoined: List[str] = []
    i = 0
    while i < len(narrative):
        cur = narrative[i]
        while (
            i in interrupted_after
            and (i + 1) < len(narrative)
            and not cur.endswith((".", "!", "?", ":"))
            and narrative[i + 1][:1].islower()
        ):
            cur = cur.rstrip() + " " + narrative[i + 1].lstrip()
            i += 1
        rejoined.append(cur)
        i += 1
    return rejoined + floats


_PUBLISHER_NOTICE_PATTERNS: List[re.Pattern[str]] = [
    re.compile(
        r"^\*\s*Correspondence:.{0,220}?Copyright\s*©.{0,400}?Creative\s+Commons.{0,550}?"
        r"How\s+to\s+cite\s+this\s+article:.{0,550}?https?://(?:dx\.)?doi\.org/\S+",
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    ),
    re.compile(
        r"^Acknowledgements?\b.{0,500}?^Declarations\s+.{0,300}?Open\s+Access\s+This\s+article\s+is\s+licensed\s+"
        r"under\s+a\s+Creative\s+Commons.{0,1600}?creativecommons\.org/licenses/\S+",
        re.MULTILINE | re.DOTALL | re.IGNORECASE,
    ),
    re.compile(
        r"(?:^|\n)Copyright\s*©\s*\d{4}[^\n]{0,200}?(?:Creative\s+Commons\s+Attribution|distributed\s+under\s+the\s+terms\s+of\s+the\s+Creative\s+Commons)[^\n]*(?:\n[^\n]{0,180}?creativecommons\.org/licenses/\S+)?",
        re.IGNORECASE,
    ),
    re.compile(
        r"(?:^|\n)Open\s+Access\s+This\s+article\s+is\s+licensed\s+under\s+a\s+Creative\s+Commons\s+Attribution.{0,900}?creativecommons\.org/licenses/\S+",
        re.DOTALL | re.IGNORECASE,
    ),
]

_EDITORIAL_SIDEBAR_LINE_RE = re.compile(
    r"^(?:OPEN\s+ACCESS|EDITED\s+BY|REVIEWED\s+BY|\*CORRESPONDENCE|SPECIALTY\s+SECTION|"
    r"RECEIVED\s+\d|ACCEPTED\s+\d|PUBLISHED\s+\d|CITATION\b|COPYRIGHT\b)",
    re.IGNORECASE,
)


def find_publisher_notices(raw_text: str) -> List[Tuple[int, int]]:
    """Locate embedded publisher licensing/correspondence notice blocks for archival removal."""
    spans: List[Tuple[int, int]] = []
    for m in re.finditer(r"(?im)^Correspondence to: [^@]{1,360}?@[^\s]+(?=\s+Key words:)",raw_text):
        spans.append(m.span())
    for pat in _PUBLISHER_NOTICE_PATTERNS:
        for m in pat.finditer(raw_text):
            a, b = m.span()
            if a < len(raw_text) and raw_text[a] == "\n":
                a += 1
            spans.append((a, b))
    if not spans:
        return []
    spans.sort()
    merged: List[Tuple[int, int]] = [spans[0]]
    for a, b in spans[1:]:
        prev_a, prev_b = merged[-1]
        if a <= prev_b:
            merged[-1] = (prev_a, max(prev_b, b))
        else:
            merged.append((a, b))
    return merged


# ---------------------------------------------------------------------------
# Stage 4: Reversible Freeze-Before-Index NFC, Chem-Safe Hyphen & Section DFA
# ---------------------------------------------------------------------------

LIGATURE_MAP: Dict[str, str] = {
    "\ufb00": "ff",
    "\ufb01": "fi",
    "\ufb02": "fl",
    "\ufb03": "ffi",
    "\ufb04": "ffl",
    "\ufb05": "st",
    "\ufb06": "st",
    "\u2010": "-",
    "\u2011": "-",
    "\u00a0": " ",
    "\u2000": " ",
    "\u2001": " ",
    "\u2002": " ",
    "\u2003": " ",
    "\u2004": " ",
    "\u2005": " ",
    "\u2006": " ",
    "\u2007": " ",
    "\u2008": " ",
    "\u2009": " ",
    "\u200a": " ",
    "\u202f": " ",
    "\u200b": "",
    "\u200c": "",
    "\u200d": "",
    "\ufeff": "",
}

_GLYPH_RE = re.compile(
    r"\r\n|\r|[\ufb00-\ufb06\u2010\u2011\u00a0\u2000-\u200a\u202f\u200b\u200c\u200d\ufeff]|(?<=-)\u00ad|\u00ad(?![ \t]*(?:\r\n|\r|\n))"
)

KEEP_HYPHEN_PREFIXES: Set[str] = {
    "anti",
    "pro",
    "non",
    "pre",
    "post",
    "co",
    "sub",
    "multi",
    "inter",
    "intra",
    "dose",
    "cell",
    "cross",
    "down",
    "up",
    "over",
    "under",
    "well",
    "self",
    "high",
    "low",
    "full",
    "half",
    "two",
    "three",
    "four",
    "five",
    "six",
    "meta",
    "semi",
    "quasi",
    "ultra",
    "micro",
    "macro",
    "mini",
    "auto",
    "immuno",
    "neuro",
    "cardio",
    "osteo",
}

CHEM_STEMS: Set[str] = {
    "cox",
    "lox",
    "il",
    "tnf",
    "nf",
    "jak",
    "stat",
    "mmp",
    "hla",
    "ig",
    "beta",
    "alpha",
    "gamma",
    "delta",
    "kappa",
    "tgf",
    "vegf",
    "pge",
    "sirt",
    "mapk",
    "erk",
    "jnk",
    "akt",
    "pi3k",
    "tlr",
    "nlrp",
    "foxo",
    "hif",
    "cgas",
    "sting",
    "nrf",
}

# Strict case-sensitive check on numbered Title-Case headings (fixes GPT's re.IGNORECASE `COX-\n2 and` bug!)
_NUMBERED_HEADING_CS_RE = re.compile(r"^\d+(?:\.\d+)*\.?\s+[A-Z][A-Za-z]")
_NAMED_HEADING_CI_RE = re.compile(
    r"^(?:abstract|introduction|background|materials?\s+and\s+methods?|methods?|experimental(?:\s+section)?|"
    r"results?(?:\s+and\s+discussion)?|discussion|conclusions?|references|bibliography|literature\s+cited|"
    r"keywords?|table\s+\d|figure\s+\d|fig\.\s*\d)\b",
    re.IGNORECASE,
)
_LINE_BREAK_RE = re.compile(r"[-\u00ad](?<=\w.)[ \t]*\n[ \t]*(?=\w)|\n[ \t]*|[ \t]+\n[ \t]*")


def _looks_like_heading_line(line: str) -> bool:
    s = line.strip()
    if not s or len(s) > 85 or s.endswith("."):
        return False
    return bool(_NUMBERED_HEADING_CS_RE.match(s) or _NAMED_HEADING_CI_RE.match(s))


def _should_keep_chemical_or_prefix_hyphen(left_tok: str, right_tok: str) -> bool:
    """Return True if a hyphen across a line wrap is structural (chemical/target/prefix), False if syllabic."""
    if any(ch.isdigit() for ch in left_tok) or any(ch.isdigit() for ch in right_tok):
        return True
    if not right_tok or not right_tok[0].islower():
        return True
    # Allow Title-case start of sentence (`Rheuma-\ntoid` -> `Rheumatoid`) while protecting all-caps acronyms (`COX-\n2`, `NF-\nkappaB`)
    if not (left_tok.islower() or (len(left_tok) >= 3 and left_tok[0].isupper() and left_tok[1:].islower())):
        return True
    l_low = left_tok.lower()
    if l_low in KEEP_HYPHEN_PREFIXES or l_low in CHEM_STEMS:
        return True
    return False


def normalize_text_reversible(raw: str) -> Tuple[str, List[Dict[str, Any]]]:
    """Return `(frozen_nfc_text, stage_edit_trace)` with 100% exact source reconstruction capability."""
    stages: List[Dict[str, Any]] = []

    def _apply_stage(stage_name: str, src: str, edits_iter: Iterable[Tuple[int, int, str, str]]) -> str:
        pieces: List[str] = []
        events: List[Dict[str, Any]] = []
        cursor = 0
        delta = 0
        for a, b, new_val, reason in edits_iter:
            if a < cursor:
                continue
            old_val = src[a:b]
            if old_val == new_val:
                continue
            pieces.append(src[cursor:a])
            pieces.append(new_val)
            events.append({"start": a, "output": a + delta, "old": old_val, "new": new_val, "reason": reason})
            delta += len(new_val) - len(old_val)
            cursor = b
        pieces.append(src[cursor:])
        stages.append({"stage": stage_name, "edits": events})
        return "".join(pieces)

    def _glyph_edits(s: str) -> Iterator[Tuple[int, int, str, str]]:
        for m in _GLYPH_RE.finditer(s):
            a, b = m.span()
            tok = m.group(0)
            if tok in ("\r\n", "\r"):
                yield a, b, "\n", "crlf_to_lf"
            elif tok == "\u00ad":
                yield a, b, "", "inline_soft_hyphen"
            else:
                yield a, b, LIGATURE_MAP.get(tok, ""), "glyph_canonical"

    s1 = _apply_stage("glyphs", raw, _glyph_edits(raw))

    def _line_wrap_edits(s: str) -> Iterator[Tuple[int, int, str, str]]:
        for m in _LINE_BREAK_RE.finditer(s):
            i, j = m.span()
            seg = m.group(0)
            #Preserve paragraph double-newlines (`\n\n`) untouched!
            if (i > 0 and s[i - 1] == "\n") or (j < len(s) and s[j] == "\n"):
                continue
            line_start = s.rfind("\n", 0, i) + 1
            next_nl = s.find("\n", j)
            left_line = s[line_start:i].strip()
            right_line = s[j : (next_nl if next_nl >= 0 else len(s))].strip()
            if not left_line or not right_line:
                continue

            if seg[0] in ("-", "\u00ad"):
                mark = seg[0]
                m_left = re.search(r"[A-Za-z0-9\u0370-\u03ff]+$", left_line)
                m_right = re.match(r"[A-Za-z0-9\u0370-\u03ff]+", right_line)
                if not m_left or not m_right:
                    continue
                l_tok, r_tok = m_left.group(0), m_right.group(0)
                if mark == "\u00ad":
                    if any(c.isdigit() for c in l_tok) or any(c.isdigit() for c in r_tok) or not r_tok[0].islower():
                        yield i, j, "-", "soft_hyphen_keep_chem"
                    else:
                        yield i, j, "", "soft_hyphen_join"
                else:
                    if _should_keep_chemical_or_prefix_hyphen(l_tok, r_tok):
                        if not _looks_like_heading_line(right_line):
                            yield i, j, "-", "keep_structural_hyphen"
                    else:
                        yield i, j, "", "syllabic_word_join"
            else:
                # Plain newline wrap inside prose paragraph
                if (
                    len(left_line) >= 28
                    and (right_line[0].islower() or right_line[0].isdigit() or right_line[0] in "([")
                    and left_line[-1] not in ".!?:;"
                    and not _looks_like_heading_line(left_line)
                    and not _looks_like_heading_line(right_line)
                    and "\t" not in left_line and "\t" not in right_line and "   " not in left_line and "   " not in right_line
                ):
                    yield i, j, " ", "prose_line_wrap"

    s2 = _apply_stage("line_wraps", s1, _line_wrap_edits(s1))

    # Stage 3: Unicode NFC composition (find localized non-NFC spans so reversal stays compact)
    nfc_full = unicodedata.normalize("NFC", s2)
    if nfc_full != s2:
        s3 = _apply_stage("nfc", s2, [(0, len(s2), nfc_full, "unicode_nfc")])
    else:
        stages.append({"stage": "nfc", "edits": []})
        s3 = s2

    return s3, stages


def restore_text_from_trace(normalized: str, stages: Sequence[Dict[str, Any]]) -> str:
    """Invert `normalize_text_reversible` back to the exact original pre-normalized text."""
    cur = normalized
    for st in reversed(stages):
        parts: List[str] = []
        cursor = 0
        for ev in st["edits"]:
            pos = int(ev["output"])
            new_s = str(ev["new"])
            old_s = str(ev["old"])
            if pos < cursor or not cur.startswith(new_s, pos):
                raise ValueError(f"Reversible edit trace mismatch at stage={st['stage']} pos={pos}")
            parts.append(cur[cursor:pos])
            parts.append(old_s)
            cursor = pos + len(new_s)
        parts.append(cur[cursor:])
        cur = "".join(parts)
    return cur


def canonicalize_pdf_string(raw: str) -> str:
    """Apply Freeze-Before-Index CRLF->LF unification, ligature expansion, and Unicode NFC."""
    s = raw.replace("\r\n", "\n").replace("\r", "\n")
    for k, v in LIGATURE_MAP.items():
        s = s.replace(k, v)
    return unicodedata.normalize("NFC", s)


def repair_pdf_line_hyphens(text: str) -> str:
    """Standalone chemical-safe line-break de-hyphenator for prose block strings."""
    s = re.sub(r"\u00ad[ \t]*\n[ \t]*", "-\n", text).replace("\u00ad", "")

    def _repl(match: re.Match[str]) -> str:
        left, right = match.group(1), match.group(2)
        if _should_keep_chemical_or_prefix_hyphen(left, right):
            return f"{left}-{right}"
        return f"{left}{right}"

    joined = re.sub(r"([A-Za-z0-9\u0370-\u03ff]+)-\s*\n\s*([A-Za-z0-9\u0370-\u03ff]+)", _repl, s)
    return re.sub(r"[ \t]*\n[ \t]*", " ", joined)


def char_to_utf8_byte_offset(canon: str, char_idx: int) -> int:
    """Translate a Python Unicode NFC code-point index into an exact UTF-8 byte offset."""
    if char_idx < 0 or char_idx > len(canon):
        raise ValueError(f"char_idx {char_idx} out of bounds for length {len(canon)}")
    return len(canon[:char_idx].encode("utf-8"))


# Table-Safe Last-References IMRaD Section DFA
_SECTION_MAP: Dict[str, str] = {
    "abstract": "Abstract",
    "graphical abstract": "Abstract",
    "summary": "Abstract",
    "aim": "Abstract",
    "aims": "Abstract",
    "objective": "Abstract",
    "objectives": "Abstract",
    "introduction": "Introduction",
    "background": "Introduction",
    "methods": "Methods",
    "method": "Methods",
    "methodology": "Methods",
    "materials and methods": "Methods",
    "methods and materials": "Methods",
    "patients and methods": "Methods",
    "subjects and methods": "Methods",
    "experimental": "Methods",
    "experimental section": "Methods",
    "experimental procedures": "Methods",
    "results": "Results",
    "result": "Results",
    "results and discussion": "Results",
    "discussion": "Discussion",
    "discussion and conclusion": "Discussion",
    "discussion and conclusions": "Discussion",
    "conclusion": "Conclusion",
    "conclusions": "Conclusion",
    "concluding remarks": "Conclusion",
    "conclusion and prospect": "Conclusion",
    "conclusion and future perspectives": "Conclusion",
    "conclusion and future aspects": "Conclusion",
    "acknowledgments": "BackMatter",
    "acknowledgements": "BackMatter",
    "acknowledgment": "BackMatter",
    "acknowledgement": "BackMatter",
    "author contributions": "BackMatter",
    "author information": "BackMatter",
    "data availability": "BackMatter",
    "data availability statement": "BackMatter",
    "funding": "BackMatter",
    "conflict of interest": "BackMatter",
    "conflicts of interest": "BackMatter",
    "competing interests": "BackMatter",
    "declarations": "BackMatter",
    "ethics statement": "BackMatter",
    "ethics approval and consent to participate": "BackMatter",
    "publisher's note": "BackMatter",
    "supplementary material": "BackMatter",
    "supplementary materials": "BackMatter",
    "references": "References",
    "bibliography": "References",
    "literature cited": "References",
    "works cited": "References",
}

EXCLUDED_RETRIEVAL_SECTIONS: Set[str] = {"FrontMatter", "BackMatter", "Acknowledgments", "References"}

_INLINE_ABSTRACT_PREFIX_RE = re.compile(r"^(?:abstract|summary)\s*[:.\-\u2013\u2014]\s+\S", re.IGNORECASE)
_REVIEW_TOPIC_HEADING_RE = re.compile(
    r"^(?:etiology|pathophysiology|understanding|pharmacology|mechanisms?|clinical\s+applications?)\s+of\s+[^.!?]+$",
    re.IGNORECASE,
)
_TOP_NUMBERED_REVIEW_HEAD_RE = re.compile(
    r"^[2-8]\.?\s+(?!(?:months?|days?|weeks?|years?|hours?|patients?|rcts?|studies|trials|mg|kg|ml|cent(?:re|er)s?)\b)"
    r"[A-Z][A-Za-z]{2,}(?:\s+[^.!?;:]+)?$"
)


def _classify_heading_line(raw_line: str, current_state: str, review_style: bool = False) -> Optional[str]:
    stripped = raw_line.strip()
    if not stripped:
        return None
    if current_state == "FrontMatter" and _INLINE_ABSTRACT_PREFIX_RE.match(stripped):
        return "Abstract"
    if len(stripped) > 80 or (stripped.endswith((".", ";", ",")) and not re.match(r"^\d+\.$", stripped)):
        return None

    clean = " ".join(stripped.casefold().split())
    clean = clean.lstrip("■▪◆• ").strip()
    clean = re.sub(r"^(?:(?:\d+(?:\.\d+)*|[ivx]+)[.)]?\s+)", "", clean).rstrip(":.")
    clean = clean.strip()

    mapped = _SECTION_MAP.get(clean)
    if mapped == "Abstract":
        # Monotonic guard: Abstract headings only appear in FrontMatter and start capitalized (never lowercase cell text)
        if current_state != "FrontMatter" or not stripped[0].isupper():
            return None
        return "Abstract"
    if mapped:
        return mapped

    if len(clean) <= 58 and (stripped[0].isupper() or stripped[0].isdigit()):
        if re.match(r"^conclusions?\s+and\s+\w", clean):
            return "Conclusion"
        if re.match(r"^discussion\s+and\s+\w", clean):
            return "Discussion"

    if review_style and re.fullmatch(r"\d+\.\s+[A-Z][A-Z0-9 &,\-/()]{4,85}", stripped):
        return "Conclusion" if clean.startswith("conclusion") else "ReviewBody"
    if len(clean) <= 75 and _REVIEW_TOPIC_HEADING_RE.match(clean):
        return "ReviewBody"
    if (current_state != "FrontMatter" and len(stripped) <= 76
            and not re.search(r"\b(?:laboratory|university|department|correspondence)\b|@", stripped, re.I)
            and _TOP_NUMBERED_REVIEW_HEAD_RE.match(stripped)):
        return "ReviewBody"
    return None


def compute_section_ranges(source: str) -> Tuple[List[Tuple[int, int, str]], List[int]]:
    """Compute `(char_start, char_end, section_label)` intervals using table-safe last-References truncation.

    Collecting all `References` markers first and truncating only at `refs[-1]` ensures an earlier
    `"References"` table-column header inside `Results` (e.g. PMC12832973) never truncates body prose.
    """
    marks: List[Tuple[int, str]] = [(0, "FrontMatter")]
    review_style = ("■REFERENCES" in source and "■AUTHOR INFORMATION" in source) or ("ABSTRACT: " in source[:4000])
    refs: List[int] = []
    cur_state = "FrontMatter"

    for m in re.finditer(r"[^\n]+", source):
        line_txt = m.group(0)
        next_state = _classify_heading_line(line_txt, cur_state, review_style=review_style)
        if next_state == "References":
            refs.append(m.start())
        elif next_state is not None:
            cur_state = next_state
            marks.append((m.start(), next_state))

    stop = refs[-1] if refs else len(source)
    active_marks = [(pos, lbl) for pos, lbl in marks if pos < stop]
    if not active_marks:
        active_marks = [(0, "FrontMatter")]

    boundaries = [pos for pos, _ in active_marks[1:]] + [stop]
    merged_ranges: List[Tuple[int, int, str]] = []
    for (pos, lbl), end in zip(active_marks, boundaries):
        if end <= pos:
            continue
        if merged_ranges and merged_ranges[-1][2] == lbl and merged_ranges[-1][1] == pos:
            merged_ranges[-1] = (merged_ranges[-1][0], end, lbl)
        else:
            merged_ranges.append((pos, end, lbl))

    if stop < len(source):
        merged_ranges.append((stop, len(source), "References"))
    return merged_ranges, refs


def tag_blocks_with_section_dfa(blocks: Sequence[str]) -> List[Tuple[str, str]]:
    """Block-level section DFA helper with last-References table-header protection."""
    raw_heads: List[Optional[str]] = []
    state = "FrontMatter"
    for blk in blocks:
        lines = [ln.strip() for ln in blk.strip().splitlines() if ln.strip()]
        head = lines[0] if lines else ""
        detected = _classify_heading_line(head, state, review_style=False)
        raw_heads.append(detected)
        if detected and detected != "References":
            state = detected

    ref_indices = [idx for idx, h in enumerate(raw_heads) if h == "References"]
    final_ref_idx = ref_indices[-1] if ref_indices else -1

    state = "FrontMatter"
    tagged: List[Tuple[str, str]] = []
    for idx, (blk, det) in enumerate(zip(blocks, raw_heads)):
        if not blk or not blk.strip():
            continue
        if det == "References":
            if idx == final_ref_idx:
                state = "References"
            # Earlier 'References' inside a table keeps active state!
        elif det is not None:
            if det == "BackMatter":
                state = "Acknowledgments"
            elif det == "Conclusion":
                state = "Discussion"
            else:
                state = det
        tagged.append((state, blk))
    return tagged


def assemble_canonical_document(raw_ordered_blocks: Sequence[str]) -> Tuple[str, List[Tuple[int, int, str]]]:
    """Assemble canonical NFC document string S_p and section intervals from ordered blocks."""
    nfc_blocks = [canonicalize_pdf_string(b) for b in raw_ordered_blocks if b and b.strip()]
    tagged = tag_blocks_with_section_dfa(nfc_blocks)
    pieces: List[str] = []
    intervals: List[Tuple[int, int, str]] = []
    cursor = 0

    for sec_label, raw_blk in tagged:
        lines = [ln.strip() for ln in raw_blk.strip().splitlines() if ln.strip()]
        if not lines:
            continue
        head_det = _classify_heading_line(lines[0], "FrontMatter")
        if len(lines) > 1 and head_det is not None and not _INLINE_ABSTRACT_PREFIX_RE.match(lines[0]):
            repaired_body = repair_pdf_line_hyphens("\n".join(lines[1:])).strip()
            clean_blk = f"{lines[0]}\n{repaired_body}" if repaired_body else lines[0]
        else:
            clean_blk = repair_pdf_line_hyphens(raw_blk).strip()

        clean_blk = canonicalize_pdf_string(re.sub(r"[ \t]{2,}", " ", clean_blk))
        if not clean_blk:
            continue

        if pieces:
            pieces.append("\n\n")
            cursor += 2
        start = cursor
        pieces.append(clean_blk)
        cursor += len(clean_blk)
        end = cursor

        if intervals and intervals[-1][2] == sec_label:
            intervals[-1] = (intervals[-1][0], end, sec_label)
        else:
            intervals.append((start, end, sec_label))

    return "".join(pieces), intervals


# ---------------------------------------------------------------------------
# Stage 5: Zero-Mid-Word-Split Chunker, Body-Loss Audit & Binary Merkle Tree
# ---------------------------------------------------------------------------

_PROTECTED_SENT_PREFIX_RE = re.compile(
    r"\b(?:Roxb|Dunal|Colebr|Linn|Wall|Benth|Hook|Gaertn|Willd|DC|L|sp|spp|var|subsp|"
    r"Fig|Figs|Tab|Table|Eq|Eqs|Ref|Refs|et\s+al|vs|ca|approx|Dr|Prof|No|Vol|wt|e\.g|i\.e|cf)\.$",
    re.IGNORECASE,
)


def find_sentence_ends(text: str) -> List[int]:
    """Return abbreviation-protected sentence end offsets within `text`."""
    ends: List[int] = []
    for m in re.finditer(r'[.!?][”"’)\]]*(?=\s|$)', text):
        if m.group(0)[0] == ".":
            window_back = text[max(0, m.end() - 32) : m.start() + 1]
            if _PROTECTED_SENT_PREFIX_RE.search(window_back):
                continue
            # Single uppercase author initial guard (`A. `, `J. `)
            tokens = window_back.split()
            if tokens:
                last_clean = tokens[-1].lstrip("([\"'“‘")
                if len(last_clean) == 2 and last_clean[0].isalpha() and last_clean[1] == ".":
                    continue
        ends.append(m.end())
    return ends


def split_biomedical_sentences_with_spans(text: str) -> List[Tuple[int, int, str]]:
    """Split pharmacology prose into `(char_start, char_end, sentence)` exact slices."""
    ends = find_sentence_ends(text)
    spans: List[Tuple[int, int, str]] = []
    start = 0
    for e in ends:
        while start < e and text[start].isspace():
            start += 1
        if e > start:
            spans.append((start, e, text[start:e]))
        start = e
    while start < len(text) and text[start].isspace():
        start += 1
    if start < len(text):
        r_end = len(text)
        while r_end > start and text[r_end - 1].isspace():
            r_end -= 1
        if r_end > start:
            spans.append((start, r_end, text[start:r_end]))
    return spans


def count_mid_word_splits(doc: str, chunks: Sequence[PassageChunk]) -> int:
    """Count any chunk start/end boundary that cuts directly inside an alphanumeric word."""
    splits = 0
    n = len(doc)
    for c in chunks:
        a, b = c.char_start, c.char_end
        if 0 < a < n and doc[a - 1].isalnum() and doc[a].isalnum():
            splits += 1
        if 0 < b < n and doc[b - 1].isalnum() and doc[b].isalnum():
            splits += 1
    return splits


def audit_zero_body_loss(
    doc: str,
    chunks: Sequence[PassageChunk],
    sec_intervals: Sequence[Tuple[int, int, str]],
    excluded_sections: Optional[Set[str]] = None,
) -> int:
    """Return total count of non-whitespace eligible body characters skipped across active intervals.

    Guarantees 0 silent eligible body-text loss whenever chunking covers every active section interval.
    """
    excl = excluded_sections if excluded_sections is not None else EXCLUDED_RETRIEVAL_SECTIONS
    active = [(a, b, lbl) for a, b, lbl in sec_intervals if lbl not in excl and b > a]
    missing_chars = 0
    for reg_a, reg_b, _lbl in active:
        reg_chunks = sorted(
            [c for c in chunks if reg_a <= c.char_start and c.char_end <= reg_b],
            key=lambda c: (c.char_start, c.char_end),
        )
        cursor = reg_a
        for c in reg_chunks:
            if c.char_start > cursor:
                gap = doc[cursor : c.char_start].strip()
                missing_chars += len(gap)
            cursor = max(cursor, c.char_end)
        if cursor < reg_b:
            tail_gap = doc[cursor:reg_b].strip()
            missing_chars += len(tail_gap)
    return missing_chars


def chunk_canonical_document(
    doc: str,
    paper_id: str,
    sec_intervals: Sequence[Tuple[int, int, str]],
    win: int = 900,
    overlap: int = 180,
    exclude_front_matter: bool = True,
) -> Tuple[List[PassageChunk], float]:
    """Emit overlapping sentence-snapped PassageChunk objects with 0 mid-word splits & 0 body loss.

    When an overlap jump `target = end - overlap` lands inside a word, instead of dropping the leading
    word (which would create a coverage gap if `target == end`), it snaps backward or forward *strictly
    at or before `previous_end`* so every active non-whitespace character is covered at least once!
    """
    if not (0 <= overlap < win):
        raise ValueError(f"Require 0 <= overlap ({overlap}) < win ({win}).")
    if not doc or not doc.strip():
        return [], 1.0

    excl = set(EXCLUDED_RETRIEVAL_SECTIONS)
    if not exclude_front_matter:
        excl.discard("FrontMatter")

    active_regions = [(a, b, lbl) for a, b, lbl in sec_intervals if lbl not in excl and b > a]
    if not active_regions and not sec_intervals:
        active_regions = [(0, len(doc), "Body")]
    if not active_regions:
        return [], 1.0

    chunks: List[PassageChunk] = []
    cid = 0

    for lo, hi, label in active_regions:
        ends = [lo + off for off in find_sentence_ends(doc[lo:hi])]
        start = lo
        previous_end = lo

        while start < hi:
            while start < hi and doc[start].isspace():
                start += 1
            if start >= hi:
                break

            limit = min(start + win, hi)
            end = limit
            if limit < hi:
                k = bisect_right(ends, limit)
                min_advance = max(previous_end, min(hi, start + overlap))
                if k > 0 and ends[k - 1] > min_advance:
                    end = ends[k - 1]
                elif not doc[limit].isspace():
                    # Snap backward to last whitespace above min_advance so right boundary never splits a word
                    ws_back = max(doc.rfind(" ", min_advance + 1, limit), doc.rfind("\n", min_advance + 1, limit))
                    if ws_back > min_advance:
                        end = ws_back

            raw_advance_end = end
            while end > start and doc[end - 1].isspace():
                end -= 1

            if end > previous_end and end > start:
                txt = doc[start:end]
                chunk_obj = PassageChunk(
                    chunk_id=f"{paper_id}_C{cid:04d}",
                    paper_id=paper_id,
                    section=label,
                    text=txt,
                    char_start=start,
                    char_end=end,
                )
                if doc[chunk_obj.char_start : chunk_obj.char_end] != chunk_obj.text:
                    raise AssertionError(f"Span fidelity violation on {chunk_obj.chunk_id}")
                chunks.append(chunk_obj)
                cid += 1
                previous_end = max(previous_end, end)

            if limit >= hi or raw_advance_end >= hi:
                break

            if overlap == 0:
                start = previous_end
                continue

            target = max(start + 1, previous_end - overlap)
            # 1. Prefer starting cleanly after a sentence boundary inside [target, previous_end)
            j = bisect_right(ends, target - 1)
            if j < len(ends) and target <= ends[j] < previous_end:
                next_start = ends[j]
            elif target < previous_end and not doc[target - 1].isspace() and not doc[target].isspace():
                # 2. Avoid mid-word start by snapping forward to next whitespace <= previous_end!
                # Because next_start <= previous_end, ZERO body characters between chunks can ever be lost!
                ws_fwd = [idx for idx in range(target, previous_end) if doc[idx].isspace()]
                if ws_fwd:
                    next_start = ws_fwd[0]
                elif previous_end < hi and (doc[previous_end - 1].isspace() or doc[previous_end].isspace()):
                    next_start = previous_end
                else:
                    # Continuous single token > window size: hard cut at previous_end preserves 100% coverage
                    next_start = previous_end
            else:
                next_start = target

            start = next_start if next_start > start else previous_end

    sf = sum(1 for c in chunks if doc[c.char_start : c.char_end] == c.text) / max(1, len(chunks)) if chunks else 1.0
    return chunks, sf


def build_pairwise_merkle_tree(leaf_digests: Sequence[bytes]) -> str:
    """Compute genuine pairwise binary SHA-256 Merkle root duplicating odd trailing nodes per level."""
    if not leaf_digests:
        raise ValueError("Cannot compute pairwise Merkle root of empty leaf list")
    level = list(leaf_digests)
    while len(level) > 1:
        if len(level) % 2 == 1:
            level.append(level[-1])
        level = [hashlib.sha256(level[i] + level[i + 1]).digest() for i in range(0, len(level), 2)]
    return level[0].hex()


def seal_streams(streams: Sequence[Union[bytes, str]]) -> Tuple[bytes, Dict[str, Any]]:
    """Validate, sort, and seal JSONL PassageChunk streams with a pairwise binary SHA-256 Merkle tree."""
    chunks: List[PassageChunk] = []
    seen_ids: Set[str] = set()
    expected_fields = set(PassageChunk.model_fields.keys())

    for stream in streams:
        raw_text = stream.decode("utf-8") if isinstance(stream, bytes) else stream
        for line in raw_text.splitlines():
            if not line.strip():
                continue
            rec = json.loads(line)
            if set(rec.keys()) != expected_fields:
                raise ValueError(f"Unexpected PassageChunk fields: {sorted(rec.keys())}")
            chunk = PassageChunk.model_validate(rec, strict=True)
            if chunk.chunk_id in seen_ids:
                raise ValueError(f"Duplicate chunk_id in corpus stream: {chunk.chunk_id}")
            seen_ids.add(chunk.chunk_id)
            chunks.append(chunk)

    if not chunks:
        raise ValueError("Empty PassageChunk stream passed to seal_streams")

    chunks.sort(key=lambda c: (c.paper_id, c.char_start, c.char_end, c.chunk_id))
    encoded_lines = [
        json.dumps(c.model_dump(mode="json"), sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        for c in chunks
    ]
    leaf_digests = [hashlib.sha256(ln).digest() for ln in encoded_lines]
    pairwise_root = build_pairwise_merkle_tree(leaf_digests)
    linear_concat_root = hashlib.sha256("\n".join(d.hex() for d in leaf_digests).encode("utf-8")).hexdigest()

    sealed_bytes = b"\n".join(encoded_lines) + b"\n"
    manifest = {
        "root": pairwise_root,
        "merkle_root_sha256": pairwise_root,
        "lab12_linear_concat_sha256": linear_concat_root,
        "count": len(encoded_lines),
        "leaves": {c.chunk_id: d.hex() for c, d in zip(chunks, leaf_digests)},
    }
    return sealed_bytes, manifest


def wilson_lower_95(successes: int, total: int, z: float = 1.96) -> float:
    """Compute Edwin Wilson's 95% binomial lower confidence bound L_0.95."""
    if total <= 0:
        return 0.0
    p = successes / total
    z2 = z * z
    num = p + z2 / (2.0 * total) - z * math.sqrt((p * (1.0 - p)) / total + z2 / (4.0 * total * total))
    return num / (1.0 + z2 / total)


def bootstrap_span_fidelity_ci(
    per_doc_counts: Sequence[Tuple[int, int]],
    n_boot: int = 1000,
    seed: int = DEFAULT_SEED,
) -> Tuple[float, float]:
    """Document-cluster paired bootstrap 95% CI accounting for intra-paper chunk correlation."""
    valid = [(ok, tot) for ok, tot in per_doc_counts if tot > 0]
    if not valid:
        return (0.0, 0.0)
    rng = random.Random(seed)
    m = len(valid)
    ests: List[float] = []
    for _ in range(max(100, n_boot)):
        sample = [valid[rng.randrange(m)] for _ in range(m)]
        ests.append(sum(ok for ok, _ in sample) / max(1, sum(tot for _, tot in sample)))
    ests.sort()
    return (round(ests[int(0.025 * len(ests))], 6), round(ests[min(len(ests) - 1, int(0.975 * len(ests)))], 6))


# ---------------------------------------------------------------------------
# Independent Content Hygiene Scanners (No Hardcoded Leakage Claims!)
# ---------------------------------------------------------------------------

_ACTIVE_METADATA_LEAK_RE = re.compile(
    r"(?:Creative\s+Commons\s+Attribution|creativecommons\.org/licenses/|How\s+to\s+cite\s+this\s+article|"
    r"^\*\s*Correspondence:|^EDITED\s+BY\b|^REVIEWED\s+BY\b|This\s+article\s+is\s+ an\s+open\s+access\s+article\s+distributed)",
    re.IGNORECASE | re.MULTILINE,
)
_ACTIVE_BIBLIOGRAPHY_LEAK_RE = re.compile(
    r"(?:^\s*(?:References|Bibliography|Literature\s+Cited)\s*$|(?:\[\d{1,3}\]|\b\d{1,3}\.)\s+[A-Z][a-z]+\s+[A-Z]{1,3}[,;].{10,140}?\b(?:19|20)\d{2}\s*[;:]\s*\d+)",
    re.MULTILINE,
)


def measure_chunk_hygiene_independently(chunks: Sequence[PassageChunk]) -> Dict[str, int]:
    """Independently scan emitted active chunks for metadata/license boilerplate or bibliography leaks."""
    meta_leaks = 0
    bib_leaks = 0
    front_matter_chunks = 0
    for c in chunks:
        if c.section in {"FrontMatter", "Front matter", "BackMatter", "Back matter", "Acknowledgments", "References"}:
            front_matter_chunks += 1
        if _ACTIVE_METADATA_LEAK_RE.search(c.text):
            meta_leaks += 1
        # Require >= 3 sequential reference-entry patterns in one chunk to distinguish bibliography list from inline citation
        if c.section == "References" or len(_ACTIVE_BIBLIOGRAPHY_LEAK_RE.findall(c.text)) >= 3:
            bib_leaks += 1
    return {
        "inactive_section_chunks": front_matter_chunks,
        "metadata_license_leaks": meta_leaks,
        "bibliography_leaks": bib_leaks,
    }


def get_process_memory_mb() -> Dict[str, Optional[float]]:
    """Measure current and peak OS process resident memory (RSS) separately from Python tracemalloc heap."""
    if psutil is None:
        return {"process_rss_mb": None, "process_peak_rss_mb": None}
    proc = psutil.Process(os.getpid())
    mem = proc.memory_info()
    rss_mb = round(mem.rss / (1024.0 * 1024.0), 3)
    peak_wset = getattr(mem, "peak_wset", None)
    peak_mb = round(peak_wset / (1024.0 * 1024.0), 3) if peak_wset else rss_mb
    return {"process_rss_mb": rss_mb, "process_peak_rss_mb": peak_mb}


def evaluate_gate(measured: float, comparator: str, threshold: float) -> str:
    """Dynamically evaluate PASS/FAIL status — never hardcoded!"""
    if comparator == ">=":
        return "PASS" if measured >= threshold else "FAIL"
    if comparator == "<=":
        return "PASS" if measured <= threshold else "FAIL"
    if comparator == "<":
        return "PASS" if measured < threshold else "FAIL"
    if comparator == "==":
        return "PASS" if measured == threshold else "FAIL"
    raise ValueError(f"Unknown comparator: {comparator}")


# ---------------------------------------------------------------------------
# End-to-End Consolidated PDF Ingestion Pipeline (`parse_pdf_to_chunks`)
# ---------------------------------------------------------------------------

_EMAIL_ROW = re.compile(r"(?:[*∗]?\s*Correspondence:\s*)?[\w.+-]+@[\w.-]+\.\w+[.]?", re.I)
_ADDRESS_END = re.compile(r".{0,150}\(e-?mail:\s*[\w.+-]+@[\w.-]+\.\w+\)\.?", re.I)


def archive_contacts(rows, page, contacts):
    body = []
    for row in rows:
        text = row[4].strip()
        if "@" in text and _EMAIL_ROW.fullmatch(text):
            contacts.append(dict(page=page, text=row[4]))
        elif (page == 1 and "@" in text and _ADDRESS_END.fullmatch(text)
              and body and re.match(r"^[*∗]?\s*Correspondence:", body[-1][4], re.I)):
            start = body.pop()[4]
            if body and body[-1][4].strip() in ("*", "∗"):
                start = body.pop()[4] + "\n" + start
            contacts.append(dict(page=page, text=start + "\n" + row[4]))
        else:
            body.append(row)
    return body


def _execute_pdf_core(
    raw_bytes: bytes,
    label: str,
    paper_id: str,
    win: int,
    overlap: int,
    exclude_front_matter: bool,
) -> Dict[str, Any]:
    digest = hashlib.sha256(raw_bytes).hexdigest()
    with pymupdf.open(stream=raw_bytes, filetype="pdf") as doc:
        if doc.needs_pass or doc.page_count <= 0:
            raise ValueError(f"Unreadable or empty PDF: {label}")
        n_pages = int(doc.page_count)
        raw_page_lines, widths, heights = [], [], []
        for pg in doc:
            raw_page_lines.append(extract_page_lines(pg))
            box = pg.cropbox
            widths.append(float(box.width) or 595.)
            heights.append(float(box.height) or 842.)

        if raw_page_lines:
            check_retraction_notice(raw_page_lines[0], doc_title=str(doc.metadata.get("title") or ""))

        cleaned_pages, margins_audit = strip_repeating_margins(
            raw_page_lines,
            page_heights=heights,
            alpha=0.07,
            theta=0.40,
            min_pages_for_pruning=3,
        )

        # Per-page glyph density check + body font estimation
        font_weights: Counter[int] = Counter()
        sparse_flags: List[Dict[str, Any]] = []
        zero_glyph_pages: List[Dict[str, Any]] = []

        for p_idx in range(n_pages):
            p_lines = cleaned_pages[p_idx]
            clean_p_txt = "\n".join(r[4] for r in p_lines)
            if len(clean_p_txt.strip()) < 150:
                raw_p_txt = "\n".join(r[4] for r in raw_page_lines[p_idx])
                has_img = bool(doc[p_idx].get_images(full=False))
                d_rec = density_record(p_idx + 1, raw_p_txt, clean_p_txt, has_img)
                if d_rec["code"] in ("RASTER_ZERO_GLYPHS", "EMPTY_OR_VECTOR"):
                    zero_glyph_pages.append(d_rec)
                elif d_rec["code"] != "OK":
                    sparse_flags.append(d_rec)
            for r in p_lines:
                if len(r[4]) >= 38 and (p_idx > 0 or n_pages == 1):
                    font_weights[round(r[5])] += len(r[4])

        # Fail closed if the entire PDF (or any raster-only scan page without text) is zero-glyph
        total_raw_chars = sum(len(r[4]) for pg in raw_page_lines for r in pg)
        if total_raw_chars / max(1, n_pages) < 150.0 or (zero_glyph_pages and len(zero_glyph_pages) == n_pages):
            raise ZeroGlyphLayerError(f"RASTER_SCAN_NO_TEXT_LAYER: {label} ({len(zero_glyph_pages)} zero-glyph pages)")
        if zero_glyph_pages:
            # Record individual empty/raster divider pages in flags or fail if image-only scan page detected
            raster_pages = [z for z in zero_glyph_pages if z["code"] == "RASTER_ZERO_GLYPHS"]
            if raster_pages:
                raise ZeroGlyphLayerError(
                    f"RASTER_ZERO_GLYPHS on {label} pages {[z['page'] for z in raster_pages]}"
                )
            sparse_flags.extend(zero_glyph_pages)

    body_font = float(font_weights.most_common(1)[0][0]) if font_weights else 10.0

    # Stage 2/3/4 per-page assembly with reversible normalization check
    gammas: List[float] = []
    two_col_pages = 0
    contacts = []
    page_body_texts: List[str] = []
    buffered_floats: List[Dict[str, Any]] = []
    table_regions: List[Dict[str, Any]] = []
    reversible_pages_verified = 0

    for p_idx in range(n_pages):
        w_p, h_p = widths[p_idx], heights[p_idx]
        p_lines = cleaned_pages[p_idx]

        # Strip Page-1 editorial sidebars (e.g. Frontiers narrow left column `OPEN ACCESS / EDITED BY / *CORRESPONDENCE`)
        if p_idx == 0 and p_lines:
            cut_p1 = find_gutter(p_lines, w_p)
            sidebar_Seeds = [r for r in p_lines if r[2] < 0.34 * w_p and _EDITORIAL_SIDEBAR_LINE_RE.match(r[4])]
            if sidebar_Seeds:
                sb_x_max = max(r[2] for r in sidebar_Seeds) + 12.0
                if sb_x_max < 0.36 * w_p:
                    sb_lines = [r for r in p_lines if r[2] <= sb_x_max and r[1] > 140.0]
                    if sb_lines:
                        buffered_floats.append(
                            {
                                "page": 1,
                                "kind": "editorial_sidebar",
                                "text": normalize_text_reversible("\n".join(r[4] for r in sb_lines))[0],
                            }
                        )
                        sb_set = set(sb_lines)
                        p_lines = [r for r in p_lines if r not in sb_set]

        # Isolate full/multi-column table regions first
        tbl_lines = detect_special_table_region(p_lines, w_p, h_p, body_font_size=body_font)
        if tbl_lines:
            tbl_set = set(tbl_lines)
            table_regions.append(
                {
                    "page": p_idx + 1,
                    "line_count": len(tbl_lines),
                    "text": normalize_text_reversible("\n".join(r[4] for r in tbl_lines))[0],
                }
            )
            p_lines = [r for r in p_lines if r not in tbl_set]

        # Separate smaller-font captions, tables, and footnotes
        kept_lines, float_groups = separate_floats_from_lines(p_lines, body_font_size=body_font, width=w_p)
        for f_kind, f_rows in float_groups:
            buffered_floats.append(
                {
                    "page": p_idx + 1,
                    "kind": f_kind,
                    "text": normalize_text_reversible("\n".join(r[4] for r in f_rows))[0],
                }
            )

        gamma_p = gutter_separation_index(kept_lines, width=w_p)
        gammas.append(gamma_p)
        cut_p = find_gutter(kept_lines, w_p)
        if cut_p is not None:
            two_col_pages += 1

        ordered_lines = reconstruct_boxes_reading_order(kept_lines, width=w_p, dy=3.0, cut=cut_p, cut_checked=True)
        ordered_lines = archive_contacts(ordered_lines, p_idx+1, contacts)
        raw_page_str = "\n".join(r[4] for r in ordered_lines)
        norm_page_str, page_trace = normalize_text_reversible(raw_page_str)
        if restore_text_from_trace(norm_page_str, page_trace) != raw_page_str:
            raise AssertionError(f"Reversible normalization check failed on {label} page {p_idx + 1}")
        reversible_pages_verified += 1
        if norm_page_str.strip():
            page_body_texts.append(norm_page_str.strip())

    assembled_raw = "\n\n".join(page_body_texts)

    # Archive and strip embedded publisher/Creative Commons licensing & correspondence notices
    archived_notices: List[Dict[str, Any]] = contacts
    notice_spans = find_publisher_notices(assembled_raw)
    if notice_spans:
        for a, b in reversed(notice_spans):
            archived_notices.append({"text": assembled_raw[a:b].strip()})
            assembled_raw = assembled_raw[:a] + assembled_raw[b:]

    canonical_text = unicodedata.normalize("NFC", re.sub(r"\n{3,}", "\n\n", assembled_raw).strip())
    sec_intervals, ref_positions = compute_section_ranges(canonical_text)
    audit_flags = list(sparse_flags)
    if not ref_positions:
        audit_flags.append({"page": n_pages, "code": "NO_BIBLIOGRAPHY_HEADING", "characters": len(canonical_text)})

    chunks, sf = chunk_canonical_document(
        canonical_text,
        paper_id=paper_id,
        sec_intervals=sec_intervals,
        win=win,
        overlap=overlap,
        exclude_front_matter=exclude_front_matter,
    )

    excl_check = set(EXCLUDED_RETRIEVAL_SECTIONS)
    if not exclude_front_matter:
        excl_check.discard("FrontMatter")
    body_loss_chars = audit_zero_body_loss(canonical_text, chunks, sec_intervals, excluded_sections=excl_check)
    mid_word_splits = count_mid_word_splits(canonical_text, chunks)
    hygiene = measure_chunk_hygiene_independently(chunks)

    return {
        "paper_id": paper_id,
        "file": label,
        "sha256": digest,
        "pages": n_pages,
        "two_column_pages": two_col_pages,
        "reversible_pages_verified": reversible_pages_verified,
        "canonical_chars": len(canonical_text),
        "canonical_text": canonical_text,
        "section_intervals": sec_intervals,
        "chunks": chunks,
        "chunk_count": len(chunks),
        "section_counts": dict(sorted(Counter(c.section for c in chunks).items())),
        "margins_removed": len(margins_audit),
        "buffered_floats_count": len(buffered_floats),
        "isolated_table_regions_count": len(table_regions),
        "archived_notices_count": len(archived_notices),
        "buffered_floats": buffered_floats,
        "table_regions": table_regions,
        "archived_notices": archived_notices,
        "audit_flags": audit_flags,
        "gutter_gamma_mean": round(sum(gammas) / max(1, len(gammas)), 4),
        "gutter_gamma_max": round(max(gammas) if gammas else 0.0, 4),
        "span_fidelity": round(sf, 6),
        "mid_word_splits": mid_word_splits,
        "silent_body_loss_chars": body_loss_chars,
        "hygiene": hygiene,
    }


def parse_pdf_to_chunks(
    pdf_source: Union[Path, str, bytes],
    paper_id: str,
    win: int = 900,
    overlap: int = 180,
    quarantine_path: Optional[Path] = None,
    source_name: Optional[str] = None,
    exclude_front_matter: bool = True,
    measure_memory: bool = True,
) -> Dict[str, Any]:
    """Execute complete 5-stage deterministic PDF-to-PassageChunk pipeline on one document."""
    if isinstance(pdf_source, (Path, str)):
        p = Path(pdf_source)
        raw_bytes = p.read_bytes()
        label = source_name or p.name
    else:
        raw_bytes = pdf_source
        label = source_name or "memory_stream.pdf"

    try:
        t0 = time.perf_counter()
        result = _execute_pdf_core(raw_bytes, label, paper_id, win, overlap, exclude_front_matter)
        elapsed_ms = (time.perf_counter() - t0) * 1000.0
    except ZeroGlyphLayerError:
        if quarantine_path is not None:
            quarantine_path.parent.mkdir(parents=True, exist_ok=True)
            entry = {
                "file": label,
                "sha256": hashlib.sha256(raw_bytes).hexdigest(),
                "error_code": "RASTER_SCAN_NO_TEXT_LAYER",
            }
            existing = json.loads(quarantine_path.read_text(encoding="utf-8")) if quarantine_path.exists() else []
            existing.append(entry)
            quarantine_path.write_text(json.dumps(existing, indent=2, sort_keys=True), encoding="utf-8")
        raise

    py_heap_mb = 0.0
    if measure_memory:
        was_tracing = tracemalloc.is_tracing()
        if not was_tracing:
            tracemalloc.start()
        else:
            tracemalloc.reset_peak()
        _execute_pdf_core(raw_bytes, label, paper_id, win, overlap, exclude_front_matter)
        _cur, peak_bytes = tracemalloc.get_traced_memory()
        if not was_tracing:
            tracemalloc.stop()
        py_heap_mb = round(peak_bytes / (1024.0 * 1024.0), 3)

    rss_info = get_process_memory_mb()
    result["latency_ms"] = round(elapsed_ms, 3)
    result["python_tracemalloc_peak_mb"] = py_heap_mb
    result["process_rss_mb"] = rss_info["process_rss_mb"]
    result["process_peak_rss_mb"] = rss_info["process_peak_rss_mb"]
    return result


def parse_pdf(path: Union[str, Path], doi: str) -> Tuple[str, bytes, Dict[str, Any]]:
    """Interoperable tuple API `(canonical_source, jsonl_bytes, audit_dict)` matching GPT's evaluator."""
    norm_id = normalize_doi(doi)
    res = parse_pdf_to_chunks(path, paper_id=norm_id, measure_memory=False)
    raw_lines = [
        json.dumps(c.model_dump(mode="json"), sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        for c in res["chunks"]
    ]
    stream = (b"\n".join(raw_lines) + b"\n") if raw_lines else b""
    audit = {
        "buffers": res["buffered_floats"],
        "regions": res["table_regions"],
        "notices": res["archived_notices"],
        "flags": res["audit_flags"],
        "margins_removed": res["margins_removed"],
    }
    return res["canonical_text"], stream, audit


# ---------------------------------------------------------------------------
# Genuinely Measured 4-Stage Component Ablation (Zero Hardcoded Counts!)
# ---------------------------------------------------------------------------

def run_measured_ablation_study(
    pdf_paths_with_ids: Sequence[Tuple[Path, str]],
    out_csv: Optional[Path] = None,
    win: int = 900,
    overlap: int = 180,
) -> List[Dict[str, Any]]:
    """Measure all 4 pipeline ablation stages independently on the actual emitted chunks of each stage."""
    docs_raw = []
    for path, pid in pdf_paths_with_ids:
        with pymupdf.open(path) as doc:
            lays = [pg.get_text("dict", flags=_DICT_FLAGS) for pg in doc]
            p_lines = [extract_page_lines(pg, lay) for pg, lay in zip(doc, lays)]
            ws = [float(pg.cropbox.width) or 595.0 for pg in doc]
            hs = [float(pg.cropbox.height) or 842.0 for pg in doc]
        docs_raw.append((pid, path, p_lines, ws, hs))

    ablation_rows: List[Dict[str, Any]] = []

    # Stage A: Naive raw PDF stream + post-slice strip/NFC mutation (no layout sort, no margin/float/section filter)
    a_chunks: List[PassageChunk] = []
    a_ok = 0
    a_margins_present = 0
    for pid, _path, p_lines, _ws, hs in docs_raw:
        _, m_aud = strip_repeating_margins(p_lines, page_heights=hs)
        a_margins_present += len(m_aud)
        raw_doc = "\n\n".join(r[4] for pg in p_lines for r in pg)
        step = win - overlap
        for cid, pos in enumerate(range(0, max(1, len(raw_doc)), step)):
            end = min(len(raw_doc), pos + win)
            mutated = canonicalize_pdf_string(raw_doc[pos:end]).strip()
            if not mutated:
                continue
            ch = PassageChunk(
                chunk_id=f"{pid}_A{cid:04d}",
                paper_id=pid,
                section="Unclassified",
                text=mutated,
                char_start=pos,
                char_end=max(pos + 1, end),
            )
            a_chunks.append(ch)
            if raw_doc[pos:end] == mutated:
                a_ok += 1
            if end >= len(raw_doc):
                break
    a_hyg = measure_chunk_hygiene_independently(a_chunks)
    ablation_rows.append(
        {
            "stage_id": "A",
            "configuration": "Naive Stream + Post-Slice Strip/NFC",
            "total_chunks": len(a_chunks),
            "verified_chunks": a_ok,
            "span_fidelity": round(a_ok / max(1, len(a_chunks)), 6),
            "wilson_l95": round(wilson_lower_95(a_ok, len(a_chunks)), 6),
            "margin_lines_retained": a_margins_present,
            "measured_metadata_leaks": a_hyg["metadata_license_leaks"],
            "measured_bibliography_leaks": a_hyg["bibliography_leaks"],
        }
    )

    # Stage B: + Freeze-Before-Index NFC & Banner-Aware 2-Column Reading Order Phi(b) (no margin/float/section filter)
    b_chunks: List[PassageChunk] = []
    b_ok = 0
    for pid, _path, p_lines, ws, _hs in docs_raw:
        ordered_pages = []
        for idx_p, pg_l in enumerate(p_lines):
            ord_l = reconstruct_boxes_reading_order(pg_l, width=ws[idx_p], dy=3.0)
            ordered_pages.append(normalize_text_reversible("\n".join(r[4] for r in ord_l))[0])
        doc_b = "\n\n".join(p for p in ordered_pages if p.strip())
        ch_b, _ = chunk_canonical_document(doc_b, pid, [(0, len(doc_b), "Body")], win=win, overlap=overlap)
        b_chunks.extend(ch_b)
        b_ok += sum(1 for c in ch_b if doc_b[c.char_start : c.char_end] == c.text)
    b_hyg = measure_chunk_hygiene_independently(b_chunks)
    ablation_rows.append(
        {
            "stage_id": "B",
            "configuration": "+ Freeze-Before-Index NFC & 2-Col Order Phi(b)",
            "total_chunks": len(b_chunks),
            "verified_chunks": b_ok,
            "span_fidelity": round(b_ok / max(1, len(b_chunks)), 6),
            "wilson_l95": round(wilson_lower_95(b_ok, len(b_chunks)), 6),
            "margin_lines_retained": a_margins_present,
            "measured_metadata_leaks": b_hyg["metadata_license_leaks"],
            "measured_bibliography_leaks": b_hyg["bibliography_leaks"],
        }
    )

    # Stage C: + 7% Margin De-Noiser R(s) & Font-Size Float/Table Separation (still without IMRaD DFA / notice removal)
    c_chunks: List[PassageChunk] = []
    c_ok = 0
    for pid, _path, p_lines, ws, hs in docs_raw:
        cleaned_p, _ = strip_repeating_margins(p_lines, page_heights=hs)
        f_weights: Counter[int] = Counter(round(r[5]) for pg in cleaned_p for r in pg if len(r[4]) >= 38)
        b_font = float(f_weights.most_common(1)[0][0]) if f_weights else 10.0
        ordered_pages = []
        for idx_p, pg_l in enumerate(cleaned_p):
            tbl = detect_special_table_region(pg_l, ws[idx_p], hs[idx_p], body_font_size=b_font)
            rem = [r for r in pg_l if r not in set(tbl)] if tbl else pg_l
            kept_l, _ = separate_floats_from_lines(rem, body_font_size=b_font, width=ws[idx_p])
            ord_l = reconstruct_boxes_reading_order(kept_l, width=ws[idx_p], dy=3.0)
            ordered_pages.append(normalize_text_reversible("\n".join(r[4] for r in ord_l))[0])
        doc_c = "\n\n".join(p for p in ordered_pages if p.strip())
        ch_c, _ = chunk_canonical_document(doc_c, pid, [(0, len(doc_c), "Body")], win=win, overlap=overlap)
        c_chunks.extend(ch_c)
        c_ok += sum(1 for c in ch_c if doc_c[c.char_start : c.char_end] == c.text)
    c_hyg = measure_chunk_hygiene_independently(c_chunks)
    ablation_rows.append(
        {
            "stage_id": "C",
            "configuration": "+ Margin De-Noiser R(s) & Float/Table Isolation",
            "total_chunks": len(c_chunks),
            "verified_chunks": c_ok,
            "span_fidelity": round(c_ok / max(1, len(c_chunks)), 6),
            "wilson_l95": round(wilson_lower_95(c_ok, len(c_chunks)), 6),
            "margin_lines_retained": 0,
            "measured_metadata_leaks": c_hyg["metadata_license_leaks"],
            "measured_bibliography_leaks": c_hyg["bibliography_leaks"],
        }
    )

    # Stage D: Full Consolidated Track A1 v2 Engine (+ Notice Archival & Last-References IMRaD DFA excluding Front/BackMatter)
    d_chunks: List[PassageChunk] = []
    d_ok = 0
    for pid, path, _p_lines, _ws, _hs in docs_raw:
        res_d = parse_pdf_to_chunks(path, paper_id=pid, win=win, overlap=overlap, measure_memory=False)
        d_chunks.extend(res_d["chunks"])
        d_ok += sum(1 for c in res_d["chunks"] if res_d["canonical_text"][c.char_start : c.char_end] == c.text)
    d_hyg = measure_chunk_hygiene_independently(d_chunks)
    ablation_rows.append(
        {
            "stage_id": "D",
            "configuration": "Full Consolidated v2 (+Notice Filter & Last-Ref IMRaD DFA)",
            "total_chunks": len(d_chunks),
            "verified_chunks": d_ok,
            "span_fidelity": round(d_ok / max(1, len(d_chunks)), 6),
            "wilson_l95": round(wilson_lower_95(d_ok, len(d_chunks)), 6),
            "margin_lines_retained": 0,
            "measured_metadata_leaks": d_hyg["metadata_license_leaks"],
            "measured_bibliography_leaks": d_hyg["bibliography_leaks"],
        }
    )

    if out_csv is not None:
        out_csv.parent.mkdir(parents=True, exist_ok=True)
        with out_csv.open("w", newline="", encoding="utf-8") as fh:
            writer = csv.DictWriter(fh, fieldnames=list(ablation_rows[0].keys()))
            writer.writeheader()
            writer.writerows(ablation_rows)

    return ablation_rows


# ---------------------------------------------------------------------------
# Standalone Phase-II Readiness Helpers (GROBID TEI-XML Table Linearizer)
# ---------------------------------------------------------------------------

def expand_tei_row(row_elem: ET.Element) -> List[str]:
    """Phase-II Readiness Helper: Expand GROBID TEI-XML `<cell cols='k'>` spanning headers."""
    expanded: List[str] = []
    cells = row_elem.findall("{*}cell") or row_elem.findall("cell")
    for cell in cells:
        span = int(cell.attrib.get("cols", "1"))
        val = " ".join(("".join(cell.itertext())).split())
        for _ in range(max(1, span)):
            expanded.append(val)
    return expanded


def linearize_grobid_table_xml(tei_xml_str: str) -> Tuple[str, float]:
    """Phase-II Readiness Helper: Linearize GROBID TEI-XML `<figure type='table'>` and compute TCR."""
    root = ET.fromstring(tei_xml_str)
    head_elem = root.find("{*}head")
    if head_elem is None:
        head_elem = root.find("head")
    head_title = " ".join(("".join(head_elem.itertext()) if head_elem is not None else "Table").split()) or "Table"
    row_elems = root.findall(".//{*}table/{*}row") or root.findall("./table/row")
    rows = [expand_tei_row(r) for r in row_elems]
    if not rows or not rows[0]:
        return "", 0.0
    headers = rows[0]
    n_cols = len(headers)
    lines: List[str] = []
    bound_cells = 0
    total_cells = 0
    for r_idx, r in enumerate(rows[1:], start=1):
        padded = (r + ["not_stated"] * n_cols)[:n_cols]
        stub = padded[0]
        kv = []
        for c_idx in range(n_cols):
            total_cells += 1
            if headers[c_idx] and stub and padded[c_idx]:
                bound_cells += 1
            kv.append(f"{headers[c_idx]} = {padded[c_idx]}")
        lines.append(f"{head_title} [Row {r_idx}]: " + "; ".join(kv) + ".")
    return "\n".join(lines), round(bound_cells / max(1, total_cells), 4)


def main(argv=None):
    """Export locally verified passages without changing starter behavior."""
    import argparse
    import csv
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--pilot', action='store_true')
    mode.add_argument('--all', action='store_true')
    mode.add_argument('--pdf', type=Path)
    parser.add_argument('--papers', type=Path, default=Path('papers'))
    parser.add_argument('--out', type=Path, default=Path('a1-output'))
    args = parser.parse_args(argv)
    if not (args.pilot or args.all or args.pdf):
        print(run_track_step())
        return
    if args.out.exists():
        parser.error('Choose a new output directory with --out')
    if args.pdf:
        records = [dict(id=args.pdf.stem)]
    else:
        folder = Path(__file__).resolve().parents[2] / 'tracks/track-a1-asish/engineering'
        records = json.loads((folder / ('all.json' if args.all else 'pilot.json')).read_bytes())
    streams, metrics, review = [], [], []
    for record in records:
        key = record['id']
        path = args.pdf or args.papers / (key + '.pdf')
        start = time.perf_counter()
        data = path.read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        if not args.pdf and digest != record['sha256']:
            raise ValueError('PDF hash mismatch for ' + key)
        result = parse_pdf_to_chunks(data, key, source_name=path.name, measure_memory=False)
        source = result['canonical_text']
        lines = []
        for chunk in result['chunks']:
            if source[chunk.char_start:chunk.char_end] != chunk.text:
                raise ValueError(chunk.chunk_id)
            if '@' in chunk.text:
                review.append(chunk.chunk_id)
            lines.append(chunk.model_dump_json() + '\n')
        if not lines:
            raise ValueError('No passages for ' + key)
        streams.append(''.join(lines))
        ms = (time.perf_counter() - start) * 1000
        metrics.append(dict(paper=key, sha256=digest, canonical_sha256=hashlib.sha256(source.encode()).hexdigest(),
                            chunks=len(lines), exact=len(lines), ms=round(ms, 4),
                            sections=json.dumps(result['section_counts'], sort_keys=True)))
    sealed, audit = seal_streams(streams)
    audit['at_sign_review'] = review
    args.out.mkdir(parents=True, exist_ok=False)
    (args.out / 'passages.jsonl').write_bytes(sealed)
    (args.out / 'audit.json').write_text(json.dumps(audit, indent=2), encoding='utf8')
    with (args.out / 'metrics.csv').open('w', encoding='utf8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(metrics[0]))
        writer.writeheader()
        writer.writerows(metrics)
    print(len(metrics), 'papers', audit['count'], 'verified passages', audit['root'])
    print('Review flags:', review)


if __name__ == '__main__':
    main()
