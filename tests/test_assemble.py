"""Deterministic source-first assembly & archival-coverage tests for GEOMETOR Ptolemy."""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest

from geometor.ptolemy.assemble import (
    EDITIONS,
    _clean_folio_lines,
    assemble_all,
    assemble_edition,
    compile_unit_original_body,
    slice_folio_for_unit,
)

REPO_ROOT = Path(__file__).resolve().parents[1]
RESOURCES = REPO_ROOT / "resources"
DOCSRC = REPO_ROOT / "docsrc"

_NON_CONTENT_KINDS = frozenset({"blank", "archive_boilerplate", "bound_with"})
_UNIT_BREAK_RE = re.compile(r"^\.\.\s+unit-break::\s+\S+\s*$")


def _load_structure_map(edition_slug: str) -> dict:
    """Load ``structure_map.json`` for ``edition_slug``."""
    return json.loads(
        (RESOURCES / edition_slug / "structure_map.json").read_text(encoding="utf-8")
    )


@pytest.mark.parametrize(
    ("edition_slug", "expected_scans", "expected_content", "expected_units", "expected_graphics"),
    [
        ("heiberg_1898_syntaxis_vol1_pt1", 562, 86, 16, 16),
        ("heiberg_1907_opera_minora_vol2", 492, 36, 20, 15),
    ],
)
def test_structure_maps_cover_all_scans(
    edition_slug: str,
    expected_scans: int,
    expected_content: int,
    expected_units: int,
    expected_graphics: int,
) -> None:
    """Verify structure_map.json classifies 100% of scans with complete folio assets."""
    ed_dir = RESOURCES / edition_slug
    folios_dir = ed_dir / "folios"
    smap = _load_structure_map(edition_slug)

    assert smap["edition"] == edition_slug
    assert smap["total_scans"] == expected_scans
    assert len(smap["units"]) == expected_units

    disk_scans = {p.stem for p in folios_dir.glob("[0-9][0-9][0-9][0-9].png")}
    assert len(disk_scans) == expected_scans
    assert set(smap["folios"].keys()) == disk_scans

    # Legacy OCR / uncropped extraction folders must be cleaned up
    assert not (ed_dir / "extracted_text").exists()
    assert not (ed_dir / "extracted_graphics").exists()

    content_count = 0
    total_graphics = 0
    for fid, info in sorted(smap["folios"].items()):
        json_path = folios_dir / f"{fid}.json"
        notes_path = folios_dir / f"{fid}.notes.rst"
        assert json_path.is_file(), f"Missing {edition_slug}/folios/{fid}.json"
        assert notes_path.is_file(), f"Missing {edition_slug}/folios/{fid}.notes.rst"

        payload = json.loads(json_path.read_text(encoding="utf-8"))
        for gfx in payload.get("graphics", []):
            total_graphics += 1
            assert gfx["type"] == "diagram"
            assert gfx["publish_png"] is False
            assert len(gfx["bbox"]) == 4 and all(isinstance(v, int) for v in gfx["bbox"])
            assert (folios_dir / gfx["file"]).is_file(), f"Missing crop {gfx['file']}"
            assert (folios_dir / gfx["svg_file"]).is_file(), f"Missing SVG {gfx['svg_file']}"

        if info["kind"] not in _NON_CONTENT_KINDS:
            content_count += 1
            rst_path = folios_dir / f"{fid}.rst"
            assert rst_path.is_file(), f"Missing content transcription {fid}.rst"

    assert content_count == expected_content
    assert total_graphics == expected_graphics


@pytest.mark.parametrize(
    ("edition_slug", "expected_shared_min"),
    [
        ("heiberg_1898_syntaxis_vol1_pt1", 11),
        ("heiberg_1907_opera_minora_vol2", 16),
    ],
)
def test_shared_boundary_folios_slice_losslessly(
    edition_slug: str,
    expected_shared_min: int,
) -> None:
    """Verify every shared boundary folio partitions without duplicating or dropping lines."""
    cfg = EDITIONS[edition_slug]
    smap = _load_structure_map(edition_slug)
    folios_dir = RESOURCES / edition_slug / "folios"

    folio_to_units: dict[str, list[str]] = {}
    for unit in smap["units"]:
        uid = str(unit["unit_id"])
        for fid in unit["folios"]:
            folio_to_units.setdefault(str(fid), []).append(uid)

    shared_folios = {fid: uids for fid, uids in folio_to_units.items() if len(uids) > 1}
    assert len(shared_folios) == expected_shared_min

    for fid, uids in sorted(shared_folios.items()):
        raw_text = (folios_dir / f"{fid}.rst").read_text(encoding="utf-8")
        _meta, body_lines = _clean_folio_lines(raw_text)
        raw_content = [
            ln for ln in body_lines if ln.strip() and not _UNIT_BREAK_RE.match(ln.strip())
        ]
        rejoined: list[str] = []
        for uid in uids:
            seg = slice_folio_for_unit(raw_text, uid, book_docsrc=cfg.book_docsrc)
            rejoined.extend(ln for ln in seg if ln.strip())
        assert rejoined == raw_content, f"Lossy or duplicate split on {edition_slug}:{fid}"


def test_cross_folio_hyphen_healing_and_euclid_links() -> None:
    """Verify Greek/Latin cross-folio hyphen healing and canonical Euclid InterSphinx links."""
    # Almagest Ch. 14: περι- (0087) + φερείας (0088) -> περιφερείας
    alm_cfg = EDITIONS["heiberg_1898_syntaxis_vol1_pt1"]
    alm_units = {u["slug"]: u for u in _load_structure_map(alm_cfg.edition_slug)["units"]}
    ch14_body, ch14_svgs = compile_unit_original_body(
        alm_units["ch_14"],
        RESOURCES / alm_cfg.edition_slug / "folios",
        alm_cfg,
    )
    assert "περιφερείας" in ch14_body
    assert "περι-\n" not in ch14_body
    assert ch14_svgs == ["0086.g1.svg"]

    # Planisphaerium Prop. 9: ac- (0450) + crescet (0451) -> accrescet
    pln_cfg = EDITIONS["heiberg_1907_opera_minora_vol2"]
    pln_units = {u["slug"]: u for u in _load_structure_map(pln_cfg.edition_slug)["units"]}
    prop09_body, prop09_svgs = compile_unit_original_body(
        pln_units["prop_09"],
        RESOURCES / pln_cfg.edition_slug / "folios",
        pln_cfg,
    )
    assert "accrescet" in prop09_body
    assert "ac-\n" not in prop09_body
    assert prop09_svgs == []

    # Verify Euclid InterSphinx links in assembled notes & summaries
    ch10_notes = (DOCSRC / "almagest_geometry" / "ch_10" / "notes.rst").read_text(encoding="utf-8")
    assert ":ref:`Euclid IV.11 <euclid:iv.11>`" in ch10_notes

    prop03_notes = (DOCSRC / "planisphaerium" / "prop_03" / "notes.rst").read_text(encoding="utf-8")
    assert ":ref:`Euclid III.35 <euclid:iii.35>`" in prop03_notes

    prop03_sum = (DOCSRC / "planisphaerium" / "prop_03" / "summary.rst").read_text(encoding="utf-8")
    assert prop03_sum.count(":ref:`Euclid III.35 <euclid:iii.35>`") == 2


@pytest.mark.parametrize(
    ("edition_slug", "book_docsrc", "expected_units", "unit_prefix"),
    [
        ("heiberg_1898_syntaxis_vol1_pt1", "almagest_geometry", 16, "ch_"),
        ("heiberg_1907_opera_minora_vol2", "planisphaerium", 20, "prop_"),
    ],
)
def test_cold_rebuild_matches_committed_docsrc_byte_for_byte(
    tmp_path: Path,
    edition_slug: str,
    book_docsrc: str,
    expected_units: int,
    unit_prefix: str,
) -> None:
    """Verify a fresh cold rebuild into tmp_path matches docsrc/<book>/ byte-for-byte."""
    tmp_repo = tmp_path / "ptolemy"
    (tmp_repo / "resources").mkdir(parents=True)
    (tmp_repo / "resources" / edition_slug).symlink_to(RESOURCES / edition_slug)
    (tmp_repo / "docsrc").mkdir()

    res = assemble_edition(edition_slug, repo_root=tmp_repo, write=True)
    assert res["ok"] is True
    assert res["audit_ok"] is True
    assert res["units_count"] == expected_units
    assert res["diffs"] == []

    rebuilt_root = tmp_repo / "docsrc" / book_docsrc
    committed_root = DOCSRC / book_docsrc

    rebuilt_files = sorted(
        p.relative_to(rebuilt_root).as_posix()
        for p in rebuilt_root.rglob("*")
        if p.is_file()
    )
    # Compare all assembled book files (root index/title/summary + all unit directories)
    committed_assembled = sorted(
        p.relative_to(committed_root).as_posix()
        for p in committed_root.rglob("*")
        if p.is_file()
        and (
            p.relative_to(committed_root).parts[0].startswith(unit_prefix)
            or p.relative_to(committed_root).as_posix()
            in {"index.rst", "summary.rst", f"{EDITIONS[edition_slug].title_doc}.rst"}
        )
    )
    assert rebuilt_files == committed_assembled

    for rel in rebuilt_files:
        assert (rebuilt_root / rel).read_bytes() == (committed_root / rel).read_bytes(), (
            f"Byte mismatch on cold rebuild ({book_docsrc}): {rel}"
        )


def test_assemble_check_mode_clean() -> None:
    """Verify check mode reports zero diffs and audit_ok=True for both editions."""
    res_write_false = assemble_all(REPO_ROOT, write=False)
    assert res_write_false["ok"] is True
    for ed_res in res_write_false["editions"]:
        assert ed_res["audit_ok"] is True
        assert ed_res["diffs"] == []
        assert ed_res["ok"] is True

    res_check_true = assemble_all(REPO_ROOT, check=True)
    assert res_check_true["ok"] is True
    for ed_res in res_check_true["editions"]:
        assert ed_res["audit_ok"] is True
        assert ed_res["diffs"] == []
        assert ed_res["ok"] is True


def test_docsrc_books_purity() -> None:
    """Verify zero .. py_file::, zero .. folio::, and zero superseded .g*.png in docsrc/."""
    for cfg in EDITIONS.values():
        book_dir = DOCSRC / cfg.book_docsrc
        rst_files = sorted(book_dir.rglob("*.rst"))
        assert len(rst_files) >= 60
        for rst_path in rst_files:
            text = rst_path.read_text(encoding="utf-8")
            rel = rst_path.relative_to(REPO_ROOT).as_posix()
            assert ".. py_file::" not in text, f"Forbidden .. py_file:: in {rel}"
            assert ".. folio::" not in text, f"Forbidden inline .. folio:: in {rel}"
        superseded_pngs = list(book_dir.rglob("*.g*.png"))
        assert superseded_pngs == [], f"Superseded diagram PNGs left in {cfg.book_docsrc}: {superseded_pngs}"


def _extract_frontmatter_and_h1(rst_path: Path) -> tuple[dict[str, str], str]:
    """Extract leading RST frontmatter dictionary and first H1 (``===``) heading."""
    lines = rst_path.read_text(encoding="utf-8").splitlines()
    fm: dict[str, str] = {}
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if not s:
            i += 1
            if fm:
                break
            continue
        if s.startswith(":") and ":" in s[1:]:
            k, v = s[1:].split(":", 1)
            fm[k.strip()] = v.strip()
            i += 1
            continue
        break

    h1 = ""
    for idx in range(i, len(lines) - 1):
        s = lines[idx].strip()
        nxt = lines[idx + 1].strip()
        if s and not s.startswith((":", "..")) and nxt and len(nxt) >= 3 and set(nxt) == {"="}:
            assert len(nxt) >= len(s), f"Short H1 underline in {rst_path}: {s!r}"
            h1 = s
            break
    return fm, h1


def test_planisphaerium_title_parity_with_heiberg_1907() -> None:
    """Enforce Heiberg 1907 numbered-section parity on Planisphaerium (zero invented titles)."""
    book_dir = DOCSRC / "planisphaerium"
    smap = _load_structure_map("heiberg_1907_opera_minora_vol2")
    assert len(smap["units"]) == 20

    for order, unit in enumerate(smap["units"], start=1):
        slug = unit["slug"]
        assert slug == f"prop_{order:02d}"
        assert unit["canonical_id"] == f"§ {order}"
        assert unit["title_en"] == f"Section {order}"
        assert unit["title_la"] == f"§ {order}"
        assert len(str(unit["excerpt"]).strip()) >= 40

        unit_dir = book_dir / slug

        # English primary track: strictly "Section N" — no modern editorial subtitles
        en_fm, en_h1 = _extract_frontmatter_and_h1(unit_dir / "index.rst")
        assert en_fm["title"] == f"Section {order}"
        assert en_h1 == f"Section {order}"
        assert "Circular Inversion" not in en_h1
        assert ":math:" not in en_h1 and ":cite:" not in en_h1
        assert len(en_fm["excerpt"]) >= 40

        # Latin critical track: strictly "§ N" — zero invented neo-Latin headings
        la_fm, la_h1 = _extract_frontmatter_and_h1(unit_dir / "la.rst")
        assert la_fm["title"] == f"§ {order}"
        assert la_h1 == f"§ {order}"
        assert "·" not in la_h1 and "Latin" not in la_h1
        assert ":math:" not in la_h1 and ":cite:" not in la_h1

        # Summary & Notes tracks carry scannable .. rubric:: topic descriptions + provenance colophon
        sum_text = (unit_dir / "summary.rst").read_text(encoding="utf-8")
        sum_fm, sum_h1 = _extract_frontmatter_and_h1(unit_dir / "summary.rst")
        assert sum_fm["title"] == f"Section {order} · Summary"
        assert sum_h1 == f"Section {order} · Summary"
        assert ".. rubric:: " in sum_text

        notes_text = (unit_dir / "notes.rst").read_text(encoding="utf-8")
        notes_fm, notes_h1 = _extract_frontmatter_and_h1(unit_dir / "notes.rst")
        assert notes_fm["title"] == f"Section {order} · Notes"
        assert notes_h1 == f"Section {order} · Notes"
        assert ".. rubric:: " in notes_text
        assert ".. container:: provenance-colophon" in notes_text
        assert "Inspect witness scans & transcriptions on GitHub" in notes_text


def test_almagest_geometry_title_parity_and_heading_hygiene() -> None:
    """Verify Almagest Book I Tier A titles, shared colophon primitive, and global heading hygiene."""
    from photon_platform.publish.folio_assemble import render_provenance_colophon

    import geometor.ptolemy.assemble as assemble_mod

    assert assemble_mod.render_provenance_colophon is render_provenance_colophon

    # Keep docsrc/sources/ clean of generated _stats.rst.inc sidecars
    assert list((DOCSRC / "sources").rglob("_stats.rst.inc")) == []

    # Almagest Book I retains authentic Heiberg Greek titles + faithful English translations
    book_dir = DOCSRC / "almagest_geometry"
    smap = _load_structure_map("heiberg_1898_syntaxis_vol1_pt1")
    assert len(smap["units"]) == 16
    for order, unit in enumerate(smap["units"], start=1):
        slug = unit["slug"]
        unit_dir = book_dir / slug

        en_fm, en_h1 = _extract_frontmatter_and_h1(unit_dir / "index.rst")
        assert en_fm["title"] == en_h1
        assert en_h1.startswith(f"Chapter {order} · ")
        assert ":math:" not in en_h1 and ":cite:" not in en_h1

        el_fm, el_h1 = _extract_frontmatter_and_h1(unit_dir / "el.rst")
        assert el_fm["title"] == el_h1
        assert re.search(r"[\u0370-\u03FF\u1F00-\u1FFF]", el_h1), f"Missing Greek in {slug}/el.rst H1"
        assert ":math:" not in el_h1 and ":cite:" not in el_h1

        notes_text = (unit_dir / "notes.rst").read_text(encoding="utf-8")
        assert ".. container:: provenance-colophon" in notes_text

    # Every RST heading underline across both books >= heading length; no ALL-CAPS in summary/notes
    for cfg in EDITIONS.values():
        for rst_path in sorted((DOCSRC / cfg.book_docsrc).rglob("*.rst")):
            lines = rst_path.read_text(encoding="utf-8").splitlines()
            is_apparatus = rst_path.name in {"summary.rst", "notes.rst"}
            for idx in range(len(lines) - 1):
                s = lines[idx].strip()
                nxt = lines[idx + 1].strip()
                if (
                    s
                    and not s.startswith((":", "..", "|", "* ", "- "))
                    and nxt
                    and len(nxt) >= 3
                    and len(set(nxt)) == 1
                    and nxt[0] in '=-~^"+#*`'
                ):
                    assert len(nxt) >= len(s), f"Short heading underline in {rst_path}:{idx + 1}: {s!r}"
                    if is_apparatus:
                        letters = [c for c in s if c.isalpha()]
                        assert not (len(letters) >= 6 and all(c.isupper() for c in letters)), (
                            f"Legacy ALL-CAPS header in {rst_path}:{idx + 1}: {s!r}"
                        )
