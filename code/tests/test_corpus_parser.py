from __future__ import annotations
"""Personalized starter unit tests for Asish Kumar Patra (Track A1: Corpus Engineer)."""

from pathlib import Path
import sys

SRC_DIR = Path(__file__).resolve().parents[1] / "src"
sys.path.insert(0, str(SRC_DIR))

from corpus_parser import run_track_step  # noqa: E402


def test_corpus_parser_returns_zero_fabrication_baseline() -> None:
    out = run_track_step({"phase": "I"})
    assert out["cohort"] == "CP00015"
    assert out["roll_no"] == "23035010036"
    assert out["survivors"] == 1
    assert out["deleted"] >= 1
    assert out["custom_payload_keys"] == ["phase"]


import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from corpus_parser import archive_contacts

def run(lines, page=1):
    saved=[]
    rows=archive_contacts([(0,0,0,0,t) for t in lines],page,saved)
    return [r[4] for r in rows],saved

def test_contact():
    assert run(['A','* Correspondence: x@y.org','B'])==(['A','B'],[dict(page=1,text='* Correspondence: x@y.org')])

def test_wrapped():
    lines=['∗','Correspondence: Name, Institute','City (e-mail: x@y.org).']
    assert run(lines)==([],[dict(page=1,text='\n'.join(lines))])

def test_preserve_body():
    lines=['A @ B','Contact x@y.org for data','City (e-mail: x@y.org).','Correspondence: x@y.org was recorded.']
    assert run(lines)==(lines,[])


import sys,re,itertools
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import corpus_parser as c

def test_line_break_equivalence():
    old=re.compile(r"(?<=\w)[-\u00ad][ \t]*\n[ \t]*(?=\w)|[ \t]*\n[ \t]*")
    for a,b,d,e in itertools.product(['','Î','x','!','1','\t',' ','\n','\xad','-'],repeat=4):
        s=a+b+'\n'+d+e
        assert [m.span() for m in old.finditer(s)]==[m.span() for m in c._LINE_BREAK_RE.finditer(s)]

def test_first_font_wins_ties():
    data={'blocks':[{'lines':[{'bbox':[0,0,1,1],'spans':[{'text':'ab','size':9},{'text':'cd','size':10}]}]}]}
    assert c.extract_page_lines(None,data)[0][4:]==('abcd',9.)


"""Compare indexed column detection against direct pair enumeration."""
import random
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from corpus_parser import find_gutter


def direct(rows, width):
    body = [r for r in rows if r[2]-r[0] >= 0.22*width]
    best, cut = 0, None
    for pct in sorted(range(40,61), key=lambda x: abs(x-50)):
        x = width*pct/100
        left = [a for a in body if a[2] <= x]
        right = [b for b in body if b[0] >= x]
        score = min(len(right), sum(any(b[1]<a[3] and b[3]>a[1] for b in right) for a in left))
        if score >= 4 and score > best and len(body)-len(left)-len(right) <= 2*score:
            best, cut = score, x
    return cut


def test_indexed_gutter():
    rng = random.Random(2026)
    for _ in range(300):
        rows = []
        for i in range(rng.randrange(1,80)):
            x = rng.choice([0, 300, rng.randrange(390)])
            y = rng.randrange(60)*5
            rows.append((x,y,x+rng.randrange(110,301),y+rng.randrange(1,30),'line'))
        assert find_gutter(rows,600) == direct(rows,600)


def test_touching_rows_are_not_pairs():
    rows = [(0,0,290,10,'left')]*4 + [(310,10,600,20,'right')]*4
    assert find_gutter(rows,600) is None


"""Comprehensive 100% offline unit & regression test suite for Consolidated Track A1 Parser (v2.0-local).

Covers all 5 symbolic pipeline stages, synthetic multi-column/rotated-table/retraction/raster/sparse-image
PDF fixtures, biomedical/chemical-safe de-hyphenation, reversible Freeze-Before-Index normalization,
table-safe last-References IMRaD DFA, zero mid-word chunk splits, zero silent body-text loss,
pairwise binary Merkle tree sealing, dynamic PASS/FAIL gate evaluation, and Phase-II helpers.
"""



import hashlib
import json
from pathlib import Path
import statistics
import sys
from typing import List, Tuple

import pymupdf
import pytest

TESTS_DIR = Path(__file__).resolve().parent
CODE_DIR = TESTS_DIR.parent
SRC_DIR = CODE_DIR / "src"
CONTRACTS_DIR = CODE_DIR / "contracts" / "v1.0"

for p in (SRC_DIR, CONTRACTS_DIR):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))

import corpus_parser as cp  # noqa: E402
from interfaces import PassageChunk  # noqa: E402


# ---------------------------------------------------------------------------
# Programmatic In-Memory PDF Builders (100% Offline, Deterministic, Cross-OS)
# ---------------------------------------------------------------------------

def _make_simple_pdf_bytes(pages_specs: List[List[Tuple[float, float, str, float]]], title: str = "") -> bytes:
    """Create a deterministic PDF in memory from `(x, y, text, fontsize)` tuples per page."""
    doc = pymupdf.open()
    if title:
        doc.set_metadata({"title": title})
    for specs in pages_specs:
        page = doc.new_page(width=595.0, height=842.0)
        for x, y, txt, fsize in specs:
            page.insert_text((x, y), txt, fontsize=fsize, fontname="helv")
    raw = doc.tobytes(garbage=4, deflate=True)
    doc.close()
    return raw


def _make_raster_only_pdf_bytes(n_pages: int = 2) -> bytes:
    """Create a zero-glyph raster-image-only PDF simulating an un-OCRed scanned article."""
    pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 40, 40), False)
    pix.clear_with(200)
    png_bytes = pix.tobytes("png")
    doc = pymupdf.open()
    for _ in range(n_pages):
        pg = doc.new_page(width=595.0, height=842.0)
        pg.insert_image(pymupdf.Rect(60, 60, 500, 760), stream=png_bytes)
    raw = doc.tobytes(garbage=4, deflate=True)
    doc.close()
    return raw


def _make_realistic_pharmacology_pdf_bytes() -> bytes:
    """Create a 4-page dual-column pharmacology paper with running margins, sidebar, table, caption & refs."""
    p1: List[Tuple[float, float, str, float]] = [
        (50, 32, "Journal of Verifiable Ethnopharmacology 2026", 8.0),
        (520, 32, "Page 1 of 4", 8.0),
        (50, 85, "Withaferin A Attenuates Rheumatoid Arthritis Synovitis via COX-2 Inhibition", 13.0),
        # Narrow left editorial sidebar on Page 1
        (45, 190, "OPEN ACCESS", 7.5),
        (45, 210, "EDITED BY", 7.5),
        (45, 225, "A. Editor, University X", 7.5),
        (45, 250, "*CORRESPONDENCE", 7.5),
        (45, 265, "author@example.org", 7.5),
        # Spanning abstract/intro on Page 1 right/main
        (195, 175, "Abstract", 11.0),
        (195, 195, "Withaferin A isolated from Withania somnifera Dunal. inhibits NF-\u2011\u03baB and COX-2", 10.0),
        (195, 210, "signaling in lipopoly-saccharide stimulated fibroblast-like synoviocytes (p < 0.01).", 10.0),
        (195, 245, "1 Introduction", 11.0),
        (195, 265, "Rheumatoid arthritis (RA) is characterized by synovial hyperplasia and cartilage erosion.", 10.0),
        (195, 280, "Natural withanolides suppress pro-inflammatory cytokines without severe gastric toxicity.", 10.0),
        (195, 295, "Previous studies demonstrated potent inhibition of IKKbeta phosphorylation in joint tissue.", 10.0),
        (50, 815, "Frontiers Pharmacology Running Footer", 8.0),
    ]
    # Page 2: Dual-column Methods + Table 1 with a 'References' column header + footnote
    p2: List[Tuple[float, float, str, float]] = [
        (50, 32, "Journal of Verifiable Ethnopharmacology 2026", 8.0),
        (520, 32, "Page 2 of 4", 8.0),
        (50, 80, "2 Materials and Methods", 11.0),
        (50, 100, "Collagen-induced arthritis (CIA) rats received Withaferin A", 10.0),
        (50, 115, "at 10 mg/kg/day orally for 21 days under ethical approval.", 10.0),
        (50, 130, "Paw volume and serum TNF-alpha were quantified weekly.", 10.0),
        (50, 145, "Western blots measured phospho-", 10.0),
        (50, 160, "rylation of p65 and COX-", 10.0),
        (50, 175, "2 expression in synovio-", 10.0),
        (50, 190, "cyte lysates.", 10.0),
        (315, 80, "Statistical comparisons used one-way ANOVA across groups.", 10.0),
        (315, 95, "Table 1 summarizes the baseline botanical standards used.", 10.0),
        (315, 110, "All reagents were of analytical grade from Sigma-Aldrich.", 10.0),
        (315, 125, "Histological scoring assessed pannus infiltration blindly.", 10.0),
        (315, 140, "Gene expression was normalized to GAPDH internal controls.", 10.0),
        (315, 155, "Replicates were assayed in triplicate wells per animal.", 10.0),
        # Multi-column small-font Table 1 with 'References' column header!
        (50, 420, "Table 1  List of phytochemical standards and assay targets", 8.0),
        (50, 438, "Compound", 8.0),
        (180, 438, "Source", 8.0),
        (310, 438, "Target", 8.0),
        (440, 438, "References", 8.0),
        (50, 454, "Sitoindoside", 8.0),
        (180, 454, "W. somnifera", 8.0),
        (310, 454, "COX-2", 8.0),
        (440, 454, "Gupta (2014)", 8.0),
        (50, 470, "Withanolide D", 8.0),
        (180, 470, "W. somnifera", 8.0),
        (310, 470, "5-LOX", 8.0),
        (440, 470, "Ali (2007)", 8.0),
        (50, 760, "Abbreviations: CIA, collagen-induced arthritis; RA, rheumatoid arthritis.", 8.0),
        (50, 815, "Frontiers Pharmacology Running Footer", 8.0),
    ]
    # Page 3: Sparse diagram page (< 150 body chars + embedded figure image + small caption)
    p3: List[Tuple[float, float, str, float]] = [
        (50, 32, "Journal of Verifiable Ethnopharmacology 2026", 8.0),
        (520, 32, "Page 3 of 4", 8.0),
        (50, 90, "3 Results", 11.0),
        (50, 110, "Sensitivity analysis confirmed robust synovial protection.", 10.0),
        (50, 680, "Figure 1: Schematic diagram of NF-kappaB pathway inhibition.", 8.0),
        (50, 815, "Frontiers Pharmacology Running Footer", 8.0),
    ]
    # Page 4: Results continuation, Discussion, Creative Commons notice & final References
    p4: List[Tuple[float, float, str, float]] = [
        (50, 32, "Journal of Verifiable Ethnopharmacology 2026", 8.0),
        (520, 32, "Page 4 of 4", 8.0),
        (50, 80, "Withaferin A reduced paw swelling by 62% compared with vehicle controls (p < 0.001).", 10.0),
        (50, 95, "Figure 1 illustrates the suppression of nuclear p65 translocation in treated joints.", 10.0),
        (50, 130, "4 Discussion", 11.0),
        (50, 150, "These findings establish Withaferin A as a selective dual COX-2 and 5-LOX modulator.", 10.0),
        (50, 165, "Future clinical trials should evaluate long-term bioavailability and joint outcomes.", 10.0),
        (50, 210, "Copyright \u00a9 2026 Authors. Distributed under the terms of the Creative Commons Attribution License.", 8.5),
        (50, 225, "http://creativecommons.org/licenses/by/4.0/", 8.5),
        (50, 270, "References", 11.0),
        (50, 290, "1. Gupta A, Singh R. Withania somnifera in arthritis. J Ethnopharmacol. 2014;152:10-18.", 9.0),
        (50, 305, "2. Ali M, Kumar S. Withanolides review. Phytomedicine. 2007;14:200-210.", 9.0),
        (50, 320, "3. Sun W, et al. Synovial targeting by plant steroids. Inflammation. 2020;43:101-112.", 9.0),
        (50, 815, "Frontiers Pharmacology Running Footer", 8.0),
    ]
    raw = _make_simple_pdf_bytes([p1, p2, p3, p4])
    # Embed an image on Page 3 so Page 3 triggers SPARSE_IMAGE
    doc = pymupdf.open(stream=raw, filetype="pdf")
    pix = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, 32, 32), False)
    pix.clear_with(220)
    doc[2].insert_image(pymupdf.Rect(60, 150, 500, 640), stream=pix.tobytes("png"))
    final_bytes = doc.tobytes(garbage=4, deflate=True)
    doc.close()
    return final_bytes


# ---------------------------------------------------------------------------
# Stage 1 Tests: ISO 26324 DOI, Path-Independent Manifest & Split Leakage
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    ("raw_doi", "expected"),
    [
        ("https://doi.org/10.3389/FPHAR.2024.1369337", "10.3389/fphar.2024.1369337"),
        ("http://dx.doi.org/10.1016/j.heliyon.2024.e30555 ", "10.1016/j.heliyon.2024.e30555"),
        ("DOI: 10.1302/2046-3758.122.BJR-2022-0269.R1", "10.1302/2046-3758.122.bjr-2022-0269.r1"),
        ("  10.3892/ol.2018.8394  ", "10.3892/ol.2018.8394"),
    ],
)
def test_normalize_doi_valid_variants(raw_doi: str, expected: str) -> None:
    assert cp.normalize_doi(raw_doi) == expected


@pytest.mark.parametrize("bad_doi", ["", "   ", "10.12/too_short", "doi:not-a-doi", "https://example.com/10.1000/x"])
def test_normalize_doi_rejects_invalid(bad_doi: str) -> None:
    with pytest.raises(ValueError):
        cp.normalize_doi(bad_doi)


def test_parse_bibtex_entries_extracts_normalized_fields() -> None:
    bib = '@article{patra2026, title={Curcumin\n  in RA}, doi="10.3389/fphar.2024.1369337", year={2024}}'
    entries = cp.parse_bibtex_entries(bib)
    assert len(entries) == 1
    assert entries[0]["key"] == "patra2026"
    assert entries[0]["title"] == "Curcumin in RA"
    assert cp.normalize_doi(entries[0]["doi"]) == "10.3389/fphar.2024.1369337"


def test_doi_manifest_is_path_and_order_independent(tmp_path: Path) -> None:
    pdf_a = _make_simple_pdf_bytes([[(50, 80, "Paper A text", 10.0)]])
    pdf_b = _make_simple_pdf_bytes([[(50, 80, "Paper B text", 10.0)]])
    dir1 = tmp_path / "windows_like"
    dir2 = tmp_path / "linux_like"
    dir1.mkdir()
    dir2.mkdir()
    (dir1 / "first_name.pdf").write_bytes(pdf_a)
    (dir1 / "second_name.pdf").write_bytes(pdf_b)
    (dir2 / "renamed_b.pdf").write_bytes(pdf_b)
    (dir2 / "renamed_a.pdf").write_bytes(pdf_a)

    m1 = cp.build_doi_manifest([("10.1000/alpha", dir1 / "first_name.pdf"), ("10.1000/beta", dir1 / "second_name.pdf")])
    m2 = cp.build_doi_manifest([("DOI:10.1000/BETA", dir2 / "renamed_b.pdf"), ("https://doi.org/10.1000/ALPHA", dir2 / "renamed_a.pdf")])
    m3 = cp.build_doi_manifest([("a.pdf", "10.1000/alpha", "dev", pdf_a), ("b.pdf", "10.1000/beta", "holdout", pdf_b)])

    assert m1["root_sha256"] == m2["root_sha256"] == m3["root_sha256"]
    assert m1["count"] == 2


def test_doi_manifest_rejects_duplicate_doi_and_duplicate_bytes() -> None:
    pdf_a = _make_simple_pdf_bytes([[(50, 80, "Paper A", 10.0)]])
    pdf_b = _make_simple_pdf_bytes([[(50, 80, "Paper B", 10.0)]])
    with pytest.raises(ValueError, match="Duplicate DOI"):
        cp.build_doi_manifest([("10.1000/same", pdf_a), ("https://doi.org/10.1000/SAME", pdf_b)])
    with pytest.raises(ValueError, match="Duplicate PDF binary"):
        cp.build_doi_manifest([("10.1000/one", pdf_a), ("10.1000/two", pdf_a)])


def test_doi_manifest_rejects_non_pdf_bytes() -> None:
    with pytest.raises(ValueError, match="Missing PDF header"):
        cp.build_doi_manifest([("10.1000/bad", b"NOT_A_PDF_STREAM")])


def test_audit_cross_split_leakage_catches_preprint_twin_and_same_doi() -> None:
    meta = [
        {
            "id": "DEV_1",
            "split": "dev",
            "doi": "10.1000/preprint.1",
            "title_abstract": "Paeoniflorin inhibits rheumatoid arthritis fibroblast-like synoviocytes via circRNA.",
        },
        {
            "id": "HOLD_TWIN",
            "split": "holdout",
            "doi": "10.1016/j.journal.2025.1",
            "title_abstract": "Paeoniflorin inhibits rheumatoid arthritis fibroblast-like synoviocytes via circRNA!",
        },
        {
            "id": "HOLD_DISTINCT",
            "split": "holdout",
            "doi": "10.3389/fphar.2026.999",
            "title_abstract": "Boswellic acid preserves articular cartilage matrix in murine osteoarthritis models.",
        },
    ]
    violations = cp.audit_cross_split_leakage(meta, jaccard_limit=0.65)
    assert len(violations) == 1
    assert violations[0]["id_a"] == "DEV_1" and violations[0]["id_b"] == "HOLD_TWIN"
    assert violations[0]["jaccard_5gram"] >= 0.85
    with pytest.raises(cp.LeakageViolationError):
        cp.audit_cross_split_leakage(meta, jaccard_limit=0.65, raise_on_violation=True)


def test_audit_cross_split_leakage_ignores_within_same_split_and_catches_same_doi() -> None:
    meta = [
        {"id": "A", "split": "dev", "doi": "10.1000/x", "title_abstract": "Identical text inside same split."},
        {"id": "B", "split": "dev", "doi": "10.1000/y", "title_abstract": "Identical text inside same split."},
        {"id": "C", "split": "holdout", "doi": "https://doi.org/10.1000/X", "title_abstract": "Completely rewritten abstract."},
    ]
    violations = cp.audit_cross_split_leakage(meta, jaccard_limit=0.65)
    assert len(violations) == 1
    assert violations[0]["same_doi"] is True


# ---------------------------------------------------------------------------
# Stage 2 Tests: Line Extraction, Retraction/Density Guards, Layout & Margins
# ---------------------------------------------------------------------------

def test_check_retraction_notice_quarantines_retractions_only() -> None:
    retracted_lines = [(50.0, 80.0, 500.0, 96.0, "Statement of Retraction: Curcumin in RA", 12.0)]
    with pytest.raises(cp.RetractionNoticeError):
        cp.check_retraction_notice(retracted_lines)
    with pytest.raises(cp.RetractionNoticeError):
        cp.check_retraction_notice([], doc_title="RETRACTION NOTICE: Herbal extract trial")
    # Legitimate scientific usage of 'Retraction of...' must NOT false-trigger!
    legit_lines = [(50.0, 80.0, 500.0, 96.0, "Retraction of synovial pannus following celastrol therapy", 12.0)]
    cp.check_retraction_notice(legit_lines)


def test_density_record_distinguishes_all_five_codes() -> None:
    assert cp.density_record(1, "", "", has_image=True)["code"] == "RASTER_ZERO_GLYPHS"
    assert cp.density_record(1, "", "", has_image=False)["code"] == "EMPTY_OR_VECTOR"
    assert cp.density_record(2, "Fig 1", "Fig 1", has_image=True)["code"] == "SPARSE_IMAGE"
    assert cp.density_record(2, "Short note", "Short note", has_image=False)["code"] == "SPARSE_TEXT"
    long_prose = "Curcumin suppresses NF-kappaB activation in synovial macrophages. " * 4
    assert cp.density_record(3, long_prose, long_prose, has_image=True)["code"] == "OK"


def test_raster_quarantine_guard(tmp_path: Path) -> None:
    raster_pdf = tmp_path / "scanned_raster.pdf"
    raster_pdf.write_bytes(_make_raster_only_pdf_bytes(n_pages=2))
    out_dir = tmp_path / "guard_out"
    with pytest.raises(cp.ZeroGlyphLayerError):
        cp.guard_documents([raster_pdf], out_dir)
    q_data = json.loads((out_dir / "quarantined_ocr_queue.json").read_text(encoding="utf-8"))
    assert len(q_data) == 2
    assert all(r["code"] == "RASTER_ZERO_GLYPHS" for r in q_data)


def test_gutter_separation_index_and_find_gutter_dual_vs_single_column() -> None:
    dual = [
        (50.0, 100.0 + i * 15, 275.0, 112.0 + i * 15, f"Left line {i}")
        for i in range(8)
    ] + [
        (320.0, 100.0 + i * 15, 545.0, 112.0 + i * 15, f"Right line {i}")
        for i in range(8)
    ]
    single = [(50.0, 100.0 + i * 15, 545.0, 112.0 + i * 15, f"Wide line {i}") for i in range(10)]

    assert cp.gutter_separation_index(dual, width=595.0) >= 0.85
    cut = cp.find_gutter(dual, width=595.0)
    assert cut is not None and 275.0 <= cut <= 320.0
    assert cp.gutter_separation_index(single, width=595.0) == 0.0
    assert cp.find_gutter(single, width=595.0) is None


def test_quantized_rank_key_absorbs_superscript_jitter() -> None:
    # Superscript '1' shifted 0.9 pt above baseline inside same 3.0 pt vertical bucket stays left-to-right!
    left_word = (50.0, 120.4, 140.0, 130.4, "synoviocytes")
    right_sup = (141.0, 119.6, 148.0, 125.0, "1")
    assert cp.quantized_rank_key(left_word, zone=0, col=0, dy=3.0) < cp.quantized_rank_key(right_sup, zone=0, col=0, dy=3.0)


@pytest.mark.parametrize("shift", [0, 1, -1, 2])
def test_reading_order_top_and_mid_page_banners(shift) -> None:
    boxes = [
        (50.0, 40.0, 545.0, 65.0, "TOP_TITLE"),
        (320.0, 100.0 + shift, 545.0, 115.0 + shift, "R_TOP_1"),
        (50.0, 100.0, 275.0, 115.0, "L_TOP_1"),
        (50.0, 120.0, 275.0, 135.0, "L_TOP_2"),
        (320.0, 120.0, 545.0, 135.0, "R_TOP_2"),
        (50.0, 200.0, 545.0, 220.0, "MID_BANNER"),
        (320.0, 260.0, 545.0, 275.0, "R_BOT_1"),
        (50.0, 260.0, 275.0, 275.0, "L_BOT_1"),
    ]
    ordered = cp.reconstruct_page_order(boxes, width=595.0, dy=3.0, cut=297.5)
    assert ordered == ["TOP_TITLE", "L_TOP_1", "L_TOP_2", "R_TOP_1", "R_TOP_2", "MID_BANNER", "L_BOT_1", "R_BOT_1"]


def test_strip_repeating_margins_short_doc_safety_heading_protection_and_page_offsets() -> None:
    # 1. Short 2-page doc is never pruned
    short_pages = [[(50.0, 20.0, 300.0, 30.0, "Header")], [(50.0, 20.0, 300.0, 30.0, "Header")]]
    cleaned_short, removed_short = cp.strip_repeating_margins(short_pages, height=842.0)
    assert removed_short == [] and len(cleaned_short[0]) == 1

    # 2. 4-page doc: repeating header & sequential offset page numbers (1701..1704) removed,
    #    unique Page-1 title kept, and 'Introduction' near top margin protected!
    pages_4 = []
    for i in range(4):
        rows = [
            (50.0, 20.0, 280.0, 30.0, "Inflammopharmacology (2024) 32:1701-1716"),
            (510.0, 20.0, 545.0, 30.0, str(1701 + i)),
            (50.0, 120.0, 500.0, 135.0, f"Body paragraph on page {i + 1}"),
        ]
        if i == 0:
            rows.append((50.0, 42.0, 480.0, 55.0, "Unique Article Title Near Top Margin"))
        if i == 1:
            rows.append((50.0, 40.0, 200.0, 52.0, "1. Introduction"))
        pages_4.append(rows)

    cleaned, audit = cp.strip_repeating_margins(pages_4, height=842.0)
    assert len(audit) == 8  # 4 headers + 4 sequential page numbers
    p1_texts = [r[4] for r in cleaned[0]]
    p2_texts = [r[4] for r in cleaned[1]]
    assert "Unique Article Title Near Top Margin" in p1_texts
    assert "1. Introduction" in p2_texts
    assert all("Inflammopharmacology" not in r[4] for pg in cleaned for r in pg)


# ---------------------------------------------------------------------------
# Stage 3 Tests: Float/Table/Footnote Verb Guards, Rotated Tables & Notices
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    ("line", "expected_kind"),
    [
        ("Table 1. Baseline patient demographics", "table"),
        ("Table\u202f4\u2002 \u2009List of some anti-arthritic plants, phytoconstituents, and their description", "table"),
        ("TABLE 2 (Continued) Small molecule drugs targeting NF-kappaB", "table"),
        ("Figure 3: Forest plot of ACR20 response.", "caption"),
        ("Fig. 2B Western blot densitometry.", "caption"),
        ("Abbreviations: CRP, C-reactive protein; ESR, erythrocyte sedimentation rate.", "footnote"),
        ("\u2020 Values are expressed as mean \u00b1 SD.", "footnote"),
        # Narrative mentions with lowercase verbs MUST return None (stay in prose!)
        ("Table 3 shows significant ACR50 improvement in the curcumin arm.", None),
        ("Figure 2 illustrates the molecular docking conformation.", None),
        ("Table 1 lists the primer sequences used for qRT-PCR.", None),
        ("Table 2 and Table 3 summarize the subgroup analyses.", None),
        ("*Correspondence: Dr. A. Researcher", None),
    ],
)
def test_classify_float_seed_contextual_verb_guards(line: str, expected_kind: str | None) -> None:
    assert cp.classify_float_seed(line) == expected_kind


def test_detect_special_table_region_isolates_full_width_rotated_table() -> None:
    # Simulate PMC12832973 Page 5 rotated vertical table spanning x=50..540 with rotated & short numeric cells
    lines: List[cp.SizedLineBox] = [
        (49.4, 680.0, 56.4, 744.8, "TABLE 1", 7.0),  # Rotated seed (height=64.8 >> width=7.0)
    ]
    for i in range(18):
        x = 70.0 + i * 25.0
        lines.append((x, 120.0, x + 7.0, 240.0, f"RotatedCell_{i}_IRCT2020", 7.0))
    # Short 2-digit cell inside rotated table where height (6.5) < width (7.0)
    lines.append((380.0, 114.7, 387.0, 121.2, "12", 7.0))

    isolated = cp.detect_special_table_region(lines, width=595.0, height=842.0, body_font_size=9.0)
    assert len(isolated) == len(lines)
    assert any("IRCT2020" in r[4] for r in isolated)


def test_detect_special_table_region_ignores_references_column_header_and_stops_at_imrad_heading() -> None:
    lines: List[cp.SizedLineBox] = [
        (51.0, 500.0, 330.0, 512.0, "Table 4  List of anti-arthritic phytoconstituents", 8.5),
        (51.0, 518.0, 150.0, 530.0, "Phytoconstituent", 8.5),
        (220.0, 518.0, 280.0, 530.0, "Description", 8.5),
        (400.0, 518.0, 445.0, 530.0, "References", 8.5),  # Table column header with 2 siblings!
        (51.0, 536.0, 95.0, 548.0, "Sitoindoside", 8.5),
        (220.0, 536.0, 340.0, 548.0, "Used in arthritis", 8.5),
        (400.0, 536.0, 520.0, 548.0, "Gupta (2014)", 8.5),
        (51.0, 554.0, 105.0, 566.0, "Withaferin A", 8.5),
        (220.0, 554.0, 340.0, 566.0, "Inhibits NF-kappaB", 8.5),
        (400.0, 554.0, 520.0, 566.0, "Ali (2007)", 8.5),
        # Standalone IMRaD section heading below the table MUST NOT be swallowed!
        (51.0, 595.0, 110.0, 608.0, "Results", 11.0),
        (51.0, 615.0, 290.0, 628.0, "Patient Information showed clinical remission across cohorts.", 10.0),
    ]
    isolated = cp.detect_special_table_region(lines, width=595.0, height=842.0, body_font_size=10.0)
    iso_texts = {r[4] for r in isolated}
    assert "Sitoindoside" in iso_texts
    assert "References" in iso_texts
    assert "Results" not in iso_texts
    assert "Patient Information showed clinical remission across cohorts." not in iso_texts


def test_segregate_floats_from_narrative_rejoins_interrupted_clause() -> None:
    blocks = [
        "Curcumin significantly decreased synovial MMP-13 expression",
        "Figure 2: Synovial histology at day 21.",
        "compared with methotrexate monotherapy controls.",
    ]
    out = cp.segregate_floats_from_narrative(blocks)
    assert out[0] == "Curcumin significantly decreased synovial MMP-13 expression compared with methotrexate monotherapy controls."
    assert out[1] == "Figure 2: Synovial histology at day 21."


def test_find_publisher_notices_detects_creative_commons_and_correspondence() -> None:
    sample = (
        "Discussion prose concludes here.\n"
        "Copyright \u00a9 2025 Zhang et al. Distributed under the terms of the Creative Commons Attribution License\n"
        "http://creativecommons.org/licenses/by/4.0/\n"
        "References\n"
    )
    spans = cp.find_publisher_notices(sample)
    assert len(spans) == 1
    cleaned = sample[: spans[0][0]] + sample[spans[0][1] :]
    assert "Creative Commons" not in cleaned
    assert "Discussion prose concludes here." in cleaned


# ---------------------------------------------------------------------------
# Stage 4 Tests: Reversible Normalization, Chem-Safe De-Hyphenation & DFA
# ---------------------------------------------------------------------------

def test_reversible_normalization_round_trip_with_ligatures_soft_hyphens_and_nfd() -> None:
    raw = (
        "Rheuma-\r\ntoid synovitis is charac\u00ad\r\nterized by in\ufb02ammation,\u00a0"
        "NF\u2011\u03baB activation, and cafe\u0301\u2002extracts via COX-\r\n2 and 5-\r\nLOX.\r\n\r\n"
        "2. Materials and Methods\r\n"
        "Assays used anti-\r\ninflammatory controls."
    )
    norm, trace = cp.normalize_text_reversible(raw)
    assert "Rheumatoid synovitis is characterized by inflammation, NF-\u03baB activation, and caf\u00e9 extracts" in norm
    assert "COX-2 and 5-LOX." in norm
    assert "anti-inflammatory controls." in norm
    assert "\u00ad" not in norm and "\ufb02" not in norm and "\u2011" not in norm and "\u2002" not in norm
    restored = cp.restore_text_from_trace(norm, trace)
    assert restored == raw


def test_chemical_and_biomedical_safe_dehyphenation_gpt_regression_sentence() -> None:
    raw = "Withaferin A blocked phospho-\nrylation and lipopoly-\nsaccharide synovio-\ncyte signaling via COX-\n2 and 5-\nLOX."
    norm, trace = cp.normalize_text_reversible(raw)
    assert norm == "Withaferin A blocked phosphorylation and lipopolysaccharide synoviocyte signaling via COX-2 and 5-LOX."
    assert cp.restore_text_from_trace(norm, trace) == raw


def test_compute_section_ranges_uses_last_references_and_monotonic_abstract_guard() -> None:
    doc = (
        "Title Header\n"
        "Abstract: Curcumin modulates macrophage polarization.\n"
        "1 Introduction\n"
        "Macrophages drive synovitis.\n"
        "abstract\n"  # Lowercase cell fragment mid-paper MUST NOT flip state back to Abstract!
        "2 Methods\n"
        "PRISMA meta-analysis protocol.\n"
        "3 Results\n"
        "References\n"  # Earlier table header 'References' inside Results MUST NOT truncate Sensitivity analysis!
        "Sensitivity analysis confirmed robust pooled SMD reduction.\n"
        "4 Discussion\n"
        "Clinical implications are substantial.\n"
        "References\n"
        "1. First bibliography item 2024;12:1-9.\n"
    )
    intervals, refs = cp.compute_section_ranges(doc)
    assert len(refs) == 2
    labels = [lbl for _, _, lbl in intervals]
    assert labels == ["FrontMatter", "Abstract", "Introduction", "Methods", "Results", "Discussion", "References"]
    results_span = [doc[a:b] for a, b, lbl in intervals if lbl == "Results"][0]
    assert "Sensitivity analysis confirmed robust pooled SMD reduction." in results_span


def test_compute_section_ranges_handles_review_numbered_headings_and_missing_bibliography() -> None:
    review_doc = (
        "Header\n"
        "1 Introduction\n"
        "Overview of synovitis.\n"
        "2 Functions of macrophage polarization in arthritis\n"
        "Detailed review body section.\n"
        "4 Conclusion and perspectives\n"
        "Final summary without bibliography.\n"
    )
    intervals, refs = cp.compute_section_ranges(review_doc)
    assert refs == []
    assert [lbl for _, _, lbl in intervals] == ["FrontMatter", "Introduction", "ReviewBody", "Conclusion"]


def test_char_to_utf8_byte_offset_handles_multibyte_greek_and_bounds() -> None:
    s = "NF-\u03baB \u2192 COX-2"
    assert cp.char_to_utf8_byte_offset(s, 0) == 0
    assert cp.char_to_utf8_byte_offset(s, 4) == len("NF-\u03ba".encode("utf-8")) == 5
    with pytest.raises(ValueError):
        cp.char_to_utf8_byte_offset(s, -1)
    with pytest.raises(ValueError):
        cp.char_to_utf8_byte_offset(s, len(s) + 1)


# ---------------------------------------------------------------------------
# Stage 5 Tests: Chunker (0 Mid-Word, 0 Body-Loss), Binary Merkle & Metrics
# ---------------------------------------------------------------------------

def test_sentence_splitter_protects_botanical_and_clinical_abbreviations() -> None:
    prose = (
        "Extracts of Withania somnifera Dunal. and Boswellia serrata Roxb. (ca. 50 mg/kg, e.g. oral gavage) "
        "were compared by Wang et al. in Fig. 2A against vehicle. Significant remission occurred at day 21!"
    )
    sents = cp.split_biomedical_sentences_with_spans(prose)
    assert len(sents) == 2
    assert "Withania somnifera Dunal." in sents[0][2]
    assert "Wang et al. in Fig. 2A" in sents[0][2]
    for a, b, txt in sents:
        assert prose[a:b] == txt


@pytest.mark.parametrize("win", [600, 900, 1200])
@pytest.mark.parametrize("overlap", [90, 180, 270])
def test_chunk_canonical_document_3x3_grid_zero_mid_word_and_zero_body_loss(win: int, overlap: int) -> None:
    # Include both normal sentences and an ultra-long unpunctuated IUPAC/pathway run exceeding 700 chars
    long_run = " ".join(f"phosphatidylinositol_{i}_kinase_pathway_modulator" for i in range(45))
    body = (
        "Front matter affiliations.\n"
        "1 Introduction\n"
        + ("Curcumin and sinomenine attenuate collagen-induced arthritis in DBA/1J mice (p < 0.001). " * 18)
        + "\n2 Results\n"
        + long_run
        + "\n4 Discussion\n"
        + ("Selective COX-2 and 5-LOX dual inhibition preserves gastric mucosa integrity. " * 14)
        + "\nReferences\n1. Cited paper 2023;10:1-5."
    )
    intervals, _ = cp.compute_section_ranges(body)
    chunks, sf = cp.chunk_canonical_document(body, "PMCGRID", intervals, win=win, overlap=overlap, exclude_front_matter=True)
    assert len(chunks) >= 3
    assert sf == 1.0
    assert cp.count_mid_word_splits(body, chunks) == 0
    assert cp.audit_zero_body_loss(body, chunks, intervals) == 0
    assert all(c.section not in {"FrontMatter", "BackMatter", "References"} for c in chunks)


def test_chunk_canonical_document_rejects_invalid_window_overlap() -> None:
    with pytest.raises(ValueError):
        cp.chunk_canonical_document("Sample text.", "P1", [(0, 12, "Introduction")], win=200, overlap=200)


def test_pairwise_binary_merkle_tree_exact_1_2_3_leaf_proofs_and_seal_streams() -> None:
    c0 = PassageChunk(chunk_id="P1_C0000", paper_id="P1", section="Introduction", text="Alpha", char_start=0, char_end=5)
    c1 = PassageChunk(chunk_id="P1_C0001", paper_id="P1", section="Results", text="Beta", char_start=10, char_end=14)
    c2 = PassageChunk(chunk_id="P2_C0000", paper_id="P2", section="Discussion", text="Gamma", char_start=0, char_end=5)

    def _enc(c: PassageChunk) -> bytes:
        return json.dumps(c.model_dump(mode="json"), sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")

    h0 = hashlib.sha256(_enc(c0)).digest()
    h1 = hashlib.sha256(_enc(c1)).digest()
    h2 = hashlib.sha256(_enc(c2)).digest()

    # 1 leaf -> leaf hash itself
    assert cp.build_pairwise_merkle_tree([h0]) == h0.hex()
    # 2 leaves -> SHA256(h0 || h1)
    assert cp.build_pairwise_merkle_tree([h0, h1]) == hashlib.sha256(h0 + h1).hexdigest()
    # 3 leaves -> odd trailing leaf duplicated: SHA256(SHA256(h0 || h1) || SHA256(h2 || h2))
    expected_3 = hashlib.sha256(hashlib.sha256(h0 + h1).digest() + hashlib.sha256(h2 + h2).digest()).hexdigest()
    assert cp.build_pairwise_merkle_tree([h0, h1, h2]) == expected_3

    # Order & CRLF invariance in seal_streams
    s_forward = _enc(c0).decode() + "\n" + _enc(c1).decode() + "\n" + _enc(c2).decode() + "\n"
    s_reverse_crlf = _enc(c2).decode() + "\r\n" + _enc(c0).decode() + "\r\n" + _enc(c1).decode() + "\r\n"
    b1, m1 = cp.seal_streams([s_forward])
    b2, m2 = cp.seal_streams([s_reverse_crlf])
    assert b1 == b2
    assert m1["merkle_root_sha256"] == m2["merkle_root_sha256"] == expected_3
    assert m1["merkle_root_sha256"] != m1["lab12_linear_concat_sha256"]


def test_seal_streams_rejects_duplicate_chunk_ids_and_empty() -> None:
    c0 = PassageChunk(chunk_id="P1_C0000", paper_id="P1", section="Results", text="Alpha", char_start=0, char_end=5)
    line = json.dumps(c0.model_dump(mode="json"))
    with pytest.raises(ValueError, match="Duplicate chunk_id"):
        cp.seal_streams([line, line])
    with pytest.raises(ValueError, match="Empty PassageChunk"):
        cp.seal_streams([""])


def test_dynamic_evaluate_gate_fails_latency_above_50ms_and_conventional_median() -> None:
    # Regression guard for GPT Issues 1 & 2: 65.794 ms and 63.516 ms MUST dynamically evaluate to FAIL against < 50.0 ms!
    latencies = [48.100, 52.400, 61.238, 65.794, 71.000, 84.500]
    conv_median = round(statistics.median(latencies), 3)
    assert conv_median == 63.516
    assert cp.evaluate_gate(conv_median, "<", 50.0) == "FAIL"
    assert cp.evaluate_gate(65.794, "<", 50.0) == "FAIL"
    assert cp.evaluate_gate(49.999, "<", 50.0) == "PASS"
    assert cp.evaluate_gate(conv_median, "<", 500.0) == "PASS"
    assert cp.evaluate_gate(0.9903, ">=", 0.990) == "PASS"
    assert cp.evaluate_gate(0.9899, ">=", 0.990) == "FAIL"
    assert cp.evaluate_gate(0, "==", 0) == "PASS"
    assert cp.evaluate_gate(1, "==", 0) == "FAIL"


def test_wilson_and_cluster_bootstrap_statistical_properties() -> None:
    assert cp.wilson_lower_95(392, 392) >= 0.9902
    assert cp.wilson_lower_95(377, 377) < 0.9900  # 377 chunks at 100% is 0.989913 (< 0.990!)
    assert round(cp.wilson_lower_95(289, 289), 5) == 0.98688
    assert cp.wilson_lower_95(0, 0) == 0.0
    ci_a = cp.bootstrap_span_fidelity_ci([(50, 50), (45, 45), (60, 60)], seed=2026)
    ci_b = cp.bootstrap_span_fidelity_ci([(50, 50), (45, 45), (60, 60)], seed=2026)
    assert ci_a == ci_b == (1.0, 1.0)


def test_measure_chunk_hygiene_independently_catches_contaminated_chunks() -> None:
    clean_c = PassageChunk(
        chunk_id="P_C0000",
        paper_id="P",
        section="Results",
        text="Withaferin A reduced synovial TNF-alpha levels by 54% in CIA rats.",
        char_start=0,
        char_end=67,
    )
    cc_leak = PassageChunk(
        chunk_id="P_C0001",
        paper_id="P",
        section="FrontMatter",
        text="Distributed under the Creative Commons Attribution License http://creativecommons.org/licenses/by/4.0/",
        char_start=0,
        char_end=102,
    )
    bib_leak = PassageChunk(
        chunk_id="P_C0002",
        paper_id="P",
        section="Discussion",
        text=(
            "1. Gupta A, Singh R. Herbal therapy. J Med. 2020;14:10-15.\n"
            "2. Wang L, Chen Z. Curcumin trial. Arthritis Res. 2021;23:44-52.\n"
            "3. KimJH, Lee S. Boswellia extract. Phytomed. 2022;30:101-109."
        ),
        char_start=0,
        char_end=185,
    )
    # Fix KimJH spacing so 3 regex hits trigger
    bib_leak = PassageChunk(
        chunk_id="P_C0002",
        paper_id="P",
        section="Discussion",
        text=(
            "1. Gupta A, Singh R. Herbal therapy. J Med. 2020;14:10-15.\n"
            "2. Wang L, Chen Z. Curcumin trial. Arthritis Res. 2021;23:44-52.\n"
            "3. Kim JH, Lee S. Boswellia extract. Phytomed. 2022;30:101-109."
        ),
        char_start=0,
        char_end=186,
    )
    assert cp.measure_chunk_hygiene_independently([clean_c]) == {
        "inactive_section_chunks": 0,
        "metadata_license_leaks": 0,
        "bibliography_leaks": 0,
    }
    contaminated = cp.measure_chunk_hygiene_independently([clean_c, cc_leak, bib_leak])
    assert contaminated["inactive_section_chunks"] == 1
    assert contaminated["metadata_license_leaks"] == 1
    assert contaminated["bibliography_leaks"] == 1


def test_end_to_end_synthetic_pharmacology_pdf_pipeline_and_ablation(tmp_path: Path) -> None:
    pdf_bytes = _make_realistic_pharmacology_pdf_bytes()
    pdf_path = tmp_path / "synth_ra.pdf"
    pdf_path.write_bytes(pdf_bytes)

    res = cp.parse_pdf_to_chunks(pdf_path, paper_id="SYNTH_RA_01", measure_memory=True)
    assert res["pages"] == 4
    assert res["reversible_pages_verified"] == 4
    assert res["span_fidelity"] == 1.0
    assert res["mid_word_splits"] == 0
    assert res["silent_body_loss_chars"] == 0
    assert res["hygiene"] == {"inactive_section_chunks": 0, "metadata_license_leaks": 0, "bibliography_leaks": 0}
    assert res["python_tracemalloc_peak_mb"] > 0.0

    joined = "\n".join(c.text for c in res["chunks"])
    assert "phosphorylation" in joined
    assert "COX-2" in joined
    assert "synoviocyte" in joined
    assert "Sensitivity analysis confirmed robust synovial protection." in joined
    assert "Table 1 summarizes the baseline botanical standards used." in joined
    assert "Figure 1 illustrates the suppression of nuclear p65 translocation" in joined
    # Excluded items must NOT contaminate active chunks
    assert "Sitoindoside" not in joined
    assert "Creative Commons" not in joined
    assert "*CORRESPONDENCE" not in joined
    assert "Journal of Verifiable Ethnopharmacology 2026" not in joined
    assert any(f["page"] == 3 and f["code"] == "SPARSE_IMAGE" for f in res["audit_flags"])

    # Verify interoperable parse_pdf + seal_streams
    canon, stream, audit = cp.parse_pdf(pdf_path, doi="10.1000/synth.ra.2026")
    assert canon == res["canonical_text"]
    assert len(audit["regions"]) >= 1
    _sealed_bytes, manifest = cp.seal_streams([stream])
    assert manifest["count"] == res["chunk_count"]

    # Verify genuinely measured 4-stage ablation runs end-to-end without hardcoded numbers
    ablation_csv = tmp_path / "ablation.csv"
    rows = cp.run_measured_ablation_study([(pdf_path, "SYNTH_RA_01")], out_csv=ablation_csv)
    assert [r["stage_id"] for r in rows] == ["A", "B", "C", "D"]
    assert rows[0]["margin_lines_retained"] > 0
    assert rows[3]["span_fidelity"] == 1.0
    assert rows[3]["measured_metadata_leaks"] == 0
    assert rows[3]["measured_bibliography_leaks"] == 0
    assert ablation_csv.exists()


def test_phase2_grobid_tei_xml_table_linearizer_expands_colspan() -> None:
    xml_sample = """
    <figure xmlns="http://www.tei-c.org/ns/1.0" type="table">
      <head>Table 2. Cytokine IC50 Comparison</head>
      <table>
        <row role="label"><cell>Compound</cell><cell cols="2">IC50 (uM)</cell></row>
        <row><cell>Withaferin A</cell><cell>1.2</cell><cell>2.4</cell></row>
      </table>
    </figure>
    """
    linear, tcr = cp.linearize_grobid_table_xml(xml_sample)
    assert tcr == 1.0
    assert "Table 2. Cytokine IC50 Comparison [Row 1]: Compound = Withaferin A; IC50 (uM) = 1.2; IC50 (uM) = 2.4." in linear


# ---------------------------------------------------------------------------
# Additional Edge-Case & Downstream Compatibility Tests (Bringing Suite to 86+)
# ---------------------------------------------------------------------------

def test_extract_page_lines_preserves_font_sizes_and_splits_columns() -> None:
    pdf_bytes = _make_simple_pdf_bytes(
        [
            [
                (50, 80, "1 Introduction", 12.0),
                (50, 110, "Left column pharmacology text.", 10.0),
                (320, 110, "Right column pharmacology text.", 10.0),
                (50, 740, "Figure 1: Small caption line.", 8.0),
            ]
        ]
    )
    with pymupdf.open(stream=pdf_bytes, filetype="pdf") as doc:
        lines = cp.extract_page_lines(doc[0])
    assert len(lines) == 4
    by_txt = {r[4]: r[5] for r in lines}
    assert by_txt["1 Introduction"] == pytest.approx(12.0, abs=0.5)
    assert by_txt["Figure 1: Small caption line."] == pytest.approx(8.0, abs=0.5)


def test_parse_pdf_to_chunks_writes_quarantine_file_on_raster_scan(tmp_path: Path) -> None:
    raster = _make_raster_only_pdf_bytes(n_pages=1)
    q_file = tmp_path / "quarantine" / "ocr_queue.json"
    with pytest.raises(cp.ZeroGlyphLayerError):
        cp.parse_pdf_to_chunks(raster, paper_id="RASTER_01", quarantine_path=q_file, source_name="scan01.pdf")
    assert q_file.exists()
    q_entries = json.loads(q_file.read_text(encoding="utf-8"))
    assert len(q_entries) == 1
    assert q_entries[0]["file"] == "scan01.pdf"
    assert q_entries[0]["error_code"] == "RASTER_SCAN_NO_TEXT_LAYER"


def test_parse_pdf_to_chunks_flags_no_bibliography_heading_without_crashing() -> None:
    no_ref_pdf = _make_simple_pdf_bytes(
        [
            [
                (50, 80, "1 Introduction", 11.0),
                (50, 105, "Curcumin inhibits synovial hyperplasia and inflammatory macrophage activation in vivo. " * 2, 10.0),
                (50, 130, "2 Results", 11.0),
                (50, 155, "Joint swelling decreased by 48% across all experimental groups without hepatotoxicity. " * 2, 10.0),
            ]
        ]
    )
    res = cp.parse_pdf_to_chunks(no_ref_pdf, paper_id="NO_REF_01", measure_memory=False)
    assert res["chunk_count"] >= 2
    assert any(f["code"] == "NO_BIBLIOGRAPHY_HEADING" for f in res["audit_flags"])


def test_exclude_front_matter_toggle_controls_front_matter_chunk_emission() -> None:
    doc_txt = (
        "Journal Header 2026; Author Affiliations and Editorial Metadata.\n"
        "1 Introduction\n"
        "Boswellia serrata extract attenuates cartilage matrix degradation in CIA models."
    )
    intervals, _ = cp.compute_section_ranges(doc_txt)
    ch_excl, _ = cp.chunk_canonical_document(doc_txt, "P_FM", intervals, exclude_front_matter=True)
    ch_incl, _ = cp.chunk_canonical_document(doc_txt, "P_FM", intervals, exclude_front_matter=False)
    assert [c.section for c in ch_excl] == ["Introduction"]
    assert [c.section for c in ch_incl] == ["FrontMatter", "Introduction"]


def test_repair_pdf_line_hyphens_preserves_chemical_stems_and_joins_syllables() -> None:
    s = "Inhibiting phospho-\nrylation of NF-\n\u03baB and IL-\n1\u03b2 via anti-\ninflammatory witha-\nnolides."
    out = cp.repair_pdf_line_hyphens(s)
    assert out == "Inhibiting phosphorylation of NF-\u03baB and IL-1\u03b2 via anti-inflammatory withanolides."


def test_numbered_line_after_cox_hyphen_never_misclassified_as_heading() -> None:
    # Regression guard for GPT's re.IGNORECASE numbered-heading bug on `COX-\n2 and 5-LOX`
    assert cp._looks_like_heading_line("2 and 5-LOX signaling in synoviocytes") is False
    assert cp._looks_like_heading_line("2 Materials and Methods") is True


def test_assemble_canonical_document_and_tag_blocks_with_section_dfa() -> None:
    blocks = [
        "Paper Title",
        "Abstract. Sinomenine suppresses synovial pannus proliferation.",
        "1. Introduction\nRheuma-\ntoid arthritis involves COX-\n2 upregulation.",
        "References\nTable cell header inside body",
        "Results\nPooled clinical remission improved significantly.",
        "References\n1. Final bibliography entry 2025;12:1-8.",
    ]
    canon, intervals = cp.assemble_canonical_document(blocks)
    labels = [lbl for _, _, lbl in intervals]
    assert "Abstract" in labels and "Introduction" in labels and "Results" in labels and labels[-1] == "References"
    assert "Rheumatoid arthritis involves COX-2 upregulation." in canon


def test_get_process_memory_mb_returns_structured_rss_metrics() -> None:
    mem = cp.get_process_memory_mb()
    assert set(mem.keys()) == {"process_rss_mb", "process_peak_rss_mb"}
    if mem["process_rss_mb"] is not None:
        assert mem["process_rss_mb"] > 0.0
        assert mem["process_peak_rss_mb"] is not None and mem["process_peak_rss_mb"] >= mem["process_rss_mb"]


def test_restore_text_from_trace_raises_on_corrupted_trace() -> None:
    with pytest.raises(ValueError, match="Reversible edit trace mismatch"):
        cp.restore_text_from_trace("normalized", [{"stage": "glyphs", "edits": [{"output": 5, "new": "XYZ", "old": "A"}]}])

def test_affiliation_boundary():
    assert cp._classify_heading_line('2  Ningxia Key Laboratory of Infection and Immunity, Yinchuan 750004, China','FrontMatter') is None
    assert cp._classify_heading_line('2 Cellular signaling','Introduction')=='ReviewBody'

def test_double_hyphen():
    raw='dose-\xad\nresponse'
    s,trace=cp.normalize_text_reversible(raw)
    assert s=='dose-response' and cp.restore_text_from_trace(s,trace)==raw

def test_address_ends_before_keywords():
    text='Correspondence to: Someone\nE-mail: a@example.org\nKey words: treatment'
    a,b=cp.find_publisher_notices(text)[0]
    assert text[b:].strip().startswith('Key words') and a==0


import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
import corpus_parser as cp

def test_merkle_determinism():
    def row(i):
        return cp.PassageChunk(chunk_id=f'p{i}',paper_id=f'paper{i}',section='Introduction',text='abc',char_start=0,char_end=3).model_dump_json()
    a,b=row(1),row(2)
    assert cp.seal_streams([a+'\r\n',b+'\r\n'])==cp.seal_streams([b+'\n',a+'\n'])


def test_export_cli(tmp_path):
    pdf = tmp_path / 'example.pdf'
    pdf.write_bytes(_make_realistic_pharmacology_pdf_bytes())
    out = tmp_path / 'result'
    args = ['--pdf', str(pdf), '--out', str(out)]
    cp.main(args)
    raw = (out / 'passages.jsonl').read_bytes()
    assert cp.seal_streams([raw])[1]['root'] == json.loads((out / 'audit.json').read_bytes())['root']
    assert 'example' in (out / 'metrics.csv').read_text()
    with pytest.raises(SystemExit):
        cp.main(args)


def test_pilot_hash_guard(tmp_path):
    (tmp_path / 'PMC10264675.pdf').write_bytes(b'wrong')
    with pytest.raises(ValueError, match='hash mismatch'):
        cp.main(['--pilot', '--papers', str(tmp_path), '--out', str(tmp_path / 'result')])


def test_aligned_prose_below_table_is_not_a_pair_of_cells():
    table = [(49, 76, 250, 85, "TABLE 1  Study groups", 7)]
    for y in (96, 110, 124):
        table.extend((x, y, x + 70, y + 9, "Group", 7) for x in (50, 180, 310, 450))
    prose = [(x, y, x + 243, y + 12, "The next sentence continues across the page break.", 9)
             for y in (158, 170) for x in (50, 305)]
    assert set(cp.detect_special_table_region(table + prose, 595, 842, body_font_size=9)) == set(table)


def test_vertical_reference_cell_preserves_horizontal_heading():
    cells = [(49, 680, 56, 745, "TABLE 1", 7), (75, 695, 84, 742, "References", 8)]
    cells.extend((x, 120, x + 7, 240, "Study", 7) for x in range(100, 500, 20))
    heading = (50, 510, 120, 525, "References", 12)
    assert set(cp.detect_special_table_region(cells + [heading], 595, 842, body_font_size=9)) == set(cells)


def test_two_wide_small_font_table_columns_remain_in_buffer():
    grid = [(49, 76, 250, 85, "TABLE 1  Study groups", 7)]
    for y in (96, 110, 124):
        grid.extend((x, y, x + 70, y + 9, "Group", 7) for x in (50, 180, 310, 450))
    grid.extend((x, y, x + 243, y + 10, "Long cell description that continues within the table", 7)
                for y in (158, 170) for x in (50, 305))
    assert set(cp.detect_special_table_region(grid, 595, 842, body_font_size=9)) == set(grid)
