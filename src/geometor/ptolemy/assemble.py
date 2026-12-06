"""Deterministic source-first Book Codex assembler for GEOMETOR Ptolemy.

Compiles 100% of both multi-track Book Codices directly from vetted archival
folio sources under ``resources/`` on every ``publish assemble`` invocation:

1. **The Almagest (Book I, Chs. 1–16)** — ``resources/heiberg_1898_syntaxis_vol1_pt1/``
   (562 scans, 82 body + 4 frontmatter folios, 16 calibrated diagrams) ->
   ``docsrc/almagest_geometry/``.
2. **Planisphere (Sections 1–20)** — ``resources/heiberg_1907_opera_minora_vol2/``
   (492 scans, 33 body + 3 frontmatter folios, 15 calibrated diagrams) ->
   ``docsrc/planisphaerium/``.

Usage::

    python -m geometor.ptolemy.assemble --check
    python -m geometor.ptolemy.assemble
    python -m geometor.ptolemy.assemble --edition heiberg_1898_syntaxis_vol1_pt1
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

try:
    from photon_platform.publish.folio_assemble import (
        FolioRecord,
        audit_edition_structure,
        load_folio_graphics,
        render_provenance_colophon,
        sync_collection_containers,
    )
except ModuleNotFoundError:  # Fallback to sibling photon-platform/publish checkout
    _publish_src = Path(__file__).resolve().parents[5] / "photon-platform" / "publish" / "src"
    if _publish_src.is_dir() and str(_publish_src) not in sys.path:
        sys.path.insert(0, str(_publish_src))
    from photon_platform.publish.folio_assemble import (
        FolioRecord,
        audit_edition_structure,
        load_folio_graphics,
        render_provenance_colophon,
        sync_collection_containers,
    )

GH_ORG = "geometor"
GH_REPO = "ptolemy"
GH_BRANCH = "main"

_FOLIO_META_LINE_RE = re.compile(
    r"^:(?:folio|page|section|language|book|title|unit|kind|status|signature):(?:\s|$)"
)
_SOURCE_META_LINE_RE = re.compile(r"^:([a-zA-Z0-9_-]+):(?!`)\s*(.*)$")
_DIRECTIVE_START_RE = re.compile(r"^\.\.\s+[a-zA-Z0-9_-]+::")
_UNIT_BREAK_RE = re.compile(r"^\.\.\s+unit-break::\s+(\S+)\s*$")
_INLINE_FOLIO_DIRECTIVE_RE = re.compile(r"^\.\.\s+folio::\b")
_ANCHOR_LINE_RE = re.compile(r"^\.\.\s+_([^:]+):\s*$")
_HEADING_UNDERLINE_RE = re.compile(r"^[=\-~^\"+#*`]{3,}$")
_TRANSITION_RE = re.compile(r"^-{4,}$")
_SUPERSEDED_PNG_PIC_RE = re.compile(r"^\.\.\s+(?:picture|image|figure)::\s*(\d{4}\.g\d+\.png)\s*$")
_LOCAL_SVG_PIC_RE = re.compile(r"^\.\.\s+(?:picture|image|figure)::\s*(\d{4}\.g\d+\.svg)\s*$")
_HYPHEN_END_RE = re.compile(r"([A-Za-z\u00C0-\u024F\u0370-\u03FF\u1F00-\u1FFF])-\s*$")
_TERMINAL_PUNCT_RE = re.compile(r"[.?!:]$")
_TRAILING_CLOSERS_RE = re.compile(r"(\*|\)|\]|»|\"|\u201d)+\s*$")
_LIST_ITEM_RE = re.compile(r"^(?:[-*+]|\d+[.)])\s+")


@dataclass(frozen=True)
class EditionConfig:
    """Declarative assembly metadata for one Ptolemy archival witness edition."""

    edition_slug: str
    book_docsrc: str
    book_name: str
    lang_code: str
    lang_label: str
    title_doc: str
    unit_type: str
    rst_class: str
    book_heading_sub: str
    source_citation_tpl: str
    root_tracks: str
    unit_tracks: str
    summary_title: str
    summary_canonical_id: str
    summary_anchors: tuple[str, ...]
    summary_excerpt: str
    first_folio: str


EDITIONS: dict[str, EditionConfig] = {
    "heiberg_1898_syntaxis_vol1_pt1": EditionConfig(
        edition_slug="heiberg_1898_syntaxis_vol1_pt1",
        book_docsrc="almagest_geometry",
        book_name="Almagest (Book I)",
        lang_code="el",
        lang_label="Greek (1898)",
        title_doc="title-el",
        unit_type="chapter",
        rst_class="greek-text",
        book_heading_sub="*ΚΛΑΥΔΙΟΥ ΠΤΟΛΕΜΑΙΟΥ ΜΑΘΗΜΑΤΙΚΗΣ ΣΥΝΤΑΞΕΩΣ ΒΙΒΛΙΟΝ ΠΡΩΤΟΝ*",
        source_citation_tpl=(
            "Ed. :person:`J. L. Heiberg <heiberg>` (*Syntaxis Mathematica*, Pars I, "
            "Leipzig: B. G. Teubner, 1898, pp. {pages})."
        ),
        root_tracks="English: index | Greek: title-el | Summary: summary",
        unit_tracks="English: index | Greek (1898): el | Summary: summary | Notes: notes",
        summary_title="The Almagest (Book I) — Summary",
        summary_canonical_id="Almagest Book I (Summary)",
        summary_anchors=("almagest-geometry-summary", "almagest-summary"),
        summary_excerpt=(
            "Book-level analytical summary of Ptolemy's Almagest Book I (Chs. 1–16), "
            "spanning spherical cosmology, sexagesimal chord trigonometry, and spherical Menelaus geometry."
        ),
        first_folio="heiberg_1898_syntaxis_vol1_pt1:0014",
    ),
    "heiberg_1907_opera_minora_vol2": EditionConfig(
        edition_slug="heiberg_1907_opera_minora_vol2",
        book_docsrc="planisphaerium",
        book_name="Planisphaerium",
        lang_code="la",
        lang_label="Latin (1907)",
        title_doc="title-la",
        unit_type="section",
        rst_class="latin-text",
        book_heading_sub="*Claudii Ptolemaei Planisphaerium* (trans. :person:`Hermann of Carinthia <hermann>`, 1143)",
        source_citation_tpl=(
            "Ed. :person:`J. L. Heiberg <heiberg>` (*Claudii Ptolemaei Opera Astronomica Minora*, "
            "Vol. II, Leipzig: Teubner, 1907, pp. {pages})."
        ),
        root_tracks="English: index | Latin: title-la | Summary: summary",
        unit_tracks="English: index | Latin (1907): la | Summary: summary | Notes: notes",
        summary_title="Planisphere — Summary",
        summary_canonical_id="Planisphaerium (Summary)",
        summary_anchors=("planisphaerium-summary", "planisphere-summary"),
        summary_excerpt=(
            "Book-level analytical summary of Ptolemy's Planisphaerium (Sections 1–20), "
            "covering South-Pole stereographic projection, circular inversion, rising times, and ecliptic parallels."
        ),
        first_folio="heiberg_1907_opera_minora_vol2:0437",
    ),
}

__all__ = [
    "EDITIONS",
    "EditionConfig",
    "assemble_all",
    "assemble_book",
    "assemble_edition",
    "compile_unit_original_body",
    "default_repo_root",
    "main",
    "slice_folio_for_unit",
]


def default_repo_root() -> Path:
    """Return the root directory of the ``geometor/ptolemy`` repository."""
    return Path(__file__).resolve().parents[3]


def _write_if_changed(path: Path, content: str, *, write: bool) -> bool:
    """Write text ``content`` to ``path`` if it differs from disk; return whether changed."""
    existing = path.read_text(encoding="utf-8") if path.is_file() else None
    changed = existing != content
    if write and changed:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    return changed


def _write_bytes_if_changed(path: Path, data: bytes, *, write: bool) -> bool:
    """Write binary ``data`` to ``path`` if it differs from disk; return whether changed."""
    existing = path.read_bytes() if path.is_file() else None
    changed = existing != data
    if write and changed:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    return changed


def _rst_heading(title: str, char: str) -> str:
    """Format a single-line RST heading underlined with ``char``."""
    clean = " ".join(title.splitlines()).strip()
    return f"{clean}\n{char * max(len(clean), 3)}"


def _format_frontmatter(fields: list[tuple[str, str]]) -> str:
    """Format ordered ``(key, value)`` frontmatter lines omitting empty values."""
    return "\n".join(f":{k}: {v}" for k, v in fields if v)


def _split_source_meta_and_body(text: str) -> tuple[dict[str, str], str]:
    """Split leading RST frontmatter field lines from body text."""
    lines = text.splitlines()
    meta: dict[str, str] = {}
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if not s:
            i += 1
            if meta:
                break
            continue
        m = _SOURCE_META_LINE_RE.match(s)
        if m:
            meta[m.group(1).strip()] = m.group(2).strip()
            i += 1
            continue
        break
    while i < len(lines) and not lines[i].strip():
        i += 1
    return meta, "\n".join(lines[i:]).strip()


def _extract_leading_anchors(body: str) -> tuple[list[str], str]:
    """Extract leading ``.. _anchor:`` lines from ``body``."""
    lines = body.splitlines()
    anchors: list[str] = []
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if not s:
            i += 1
            continue
        m = _ANCHOR_LINE_RE.match(s)
        if m:
            anchors.append(m.group(1).strip())
            i += 1
            continue
        break
    return anchors, "\n".join(lines[i:]).strip()


def _dedupe_anchors(anchors: list[str]) -> list[str]:
    """Deduplicate Sphinx anchor targets case-insensitively while preserving order."""
    out: list[str] = []
    seen: set[str] = set()
    for anc in anchors:
        clean = anc.strip().lstrip("_").rstrip(":")
        key = clean.lower()
        if clean and key not in seen:
            seen.add(key)
            out.append(clean)
    return out


def _strip_inline_folio_directives(body: str) -> str:
    """Remove any stray inline ``.. folio::`` directive blocks from source prose."""
    lines = body.splitlines()
    out: list[str] = []
    i = 0
    n = len(lines)
    while i < n:
        if _INLINE_FOLIO_DIRECTIVE_RE.match(lines[i].strip()):
            i += 1
            while i < n:
                nxt = lines[i]
                if not nxt.strip():
                    i += 1
                    break
                if nxt.startswith((" ", "\t")):
                    i += 1
                    continue
                break
            continue
        out.append(lines[i])
        i += 1
    return re.sub(r"\n{3,}", "\n\n", "\n".join(out)).strip()


def _body_starts_with_h1(body: str) -> bool:
    """Return True if ``body`` begins with an ``===`` top-level RST heading."""
    lines = body.splitlines()
    if len(lines) >= 2 and lines[0].strip() and re.fullmatch(r"={3,}", lines[1].strip()):
        return True
    return bool(
        len(lines) >= 3
        and re.fullmatch(r"={3,}", lines[0].strip())
        and lines[1].strip()
        and re.fullmatch(r"={3,}", lines[2].strip())
    )


def _clean_folio_lines(text: str) -> tuple[dict[str, str], list[str]]:
    """Parse leading folio field lines and return ``(meta, body_lines)``."""
    lines = text.splitlines()
    meta: dict[str, str] = {}
    i = 0
    while i < len(lines):
        s = lines[i].strip()
        if not s:
            i += 1
            if meta:
                break
            continue
        if _FOLIO_META_LINE_RE.match(s):
            key, val = s[1:].split(":", 1)
            meta[key.strip()] = val.strip()
            i += 1
            continue
        break
    while i < len(lines) and not lines[i].strip():
        i += 1
    return meta, lines[i:]


def slice_folio_for_unit(
    folio_text: str,
    target_unit_id: str,
    *,
    book_docsrc: str,
) -> list[str]:
    """Extract the exact RST lines belonging to ``target_unit_id`` from a folio file.

    Shared boundary folios declare ``.. unit-break:: <book>/<slug>`` between units;
    lines before the first ``.. unit-break::`` belong to the folio's ``:unit:`` header.

    Args:
        folio_text: Raw contents of ``folios/<NNNN>.rst``.
        target_unit_id: Canonical unit identifier (e.g. ``almagest_geometry/ch_02``).
        book_docsrc: Book docsrc directory name used to qualify bare ``:unit:`` slugs.

    Returns:
        List of RST lines belonging to ``target_unit_id``.
    """
    meta, body_lines = _clean_folio_lines(folio_text)
    raw_unit = meta.get("unit", "").strip()
    current_uid = (
        raw_unit
        if "/" in raw_unit or not raw_unit
        else f"{book_docsrc}/{raw_unit}"
    )

    segments: list[tuple[str, list[str]]] = [(current_uid, [])]
    for ln in body_lines:
        m = _UNIT_BREAK_RE.match(ln.strip())
        if m:
            next_uid = m.group(1).strip()
            if "/" not in next_uid:
                next_uid = f"{book_docsrc}/{next_uid}"
            segments.append((next_uid, []))
            continue
        segments[-1][1].append(ln)

    collected: list[str] = []
    for uid, seg_lines in segments:
        if uid == target_unit_id:
            if collected:
                collected.append("")
            collected.extend(seg_lines)
    return collected


def _split_rst_blocks(lines: list[str]) -> list[str]:
    """Split RST lines into indentation-aware blocks preserving multi-line directives."""
    blocks: list[str] = []
    n = len(lines)
    i = 0
    while i < n:
        while i < n and not lines[i].strip():
            i += 1
        if i >= n:
            break
        if _DIRECTIVE_START_RE.match(lines[i]):
            start = i
            i += 1
            while i < n:
                if lines[i].strip() and not lines[i].startswith((" ", "\t")):
                    break
                i += 1
            blocks.append("\n".join(lines[start:i]).rstrip())
        else:
            start = i
            i += 1
            while i < n and lines[i].strip():
                if _DIRECTIVE_START_RE.match(lines[i]):
                    break
                i += 1
            blocks.append("\n".join(lines[start:i]).rstrip())
    return blocks


def _is_heading_block(block: str) -> bool:
    """Return True if ``block`` is a 2-line or overlined 3-line RST heading."""
    ls = [ln.rstrip() for ln in block.strip().splitlines() if ln.strip()]
    if len(ls) == 2 and _HEADING_UNDERLINE_RE.match(ls[1].strip()):
        return True
    return bool(
        len(ls) == 3
        and _HEADING_UNDERLINE_RE.match(ls[0].strip())
        and _HEADING_UNDERLINE_RE.match(ls[2].strip())
    )


def _is_structural_block(block: str) -> bool:
    """Return True if ``block`` is a heading, directive, table, transition, or list item."""
    s = block.strip()
    if not s or _is_heading_block(s):
        return True
    if _TRANSITION_RE.match(s) or s == "* * *":
        return True
    first = s.splitlines()[0].lstrip()
    if _DIRECTIVE_START_RE.match(first) or first.startswith(("| ", "+-", ".. _", ".. [")):
        return True
    return bool(_LIST_ITEM_RE.match(first))


def _is_picture_block(block: str) -> bool:
    """Return True if ``block`` is a ``.. picture::`` / ``image::`` / ``figure::`` directive."""
    first = block.strip().splitlines()[0].strip() if block.strip() else ""
    return bool(re.match(r"^\.\.\s+(?:picture|image|figure)::\s+\S+", first))


def _needs_prose_continuation(prev: str) -> bool:
    """Return True if prose block ``prev`` ends mid-word or without terminal punctuation."""
    if _is_structural_block(prev):
        return False
    if _HYPHEN_END_RE.search(prev):
        return True
    tail = _TRAILING_CLOSERS_RE.sub("", prev.strip())
    return bool(tail and not _TERMINAL_PUNCT_RE.search(tail))


def _join_prose(prev: str, nxt: str) -> str:
    """Join ``prev`` and ``nxt`` across a folio boundary, healing hyphenated words."""
    next_clean = nxt.strip()
    if _HYPHEN_END_RE.search(prev):
        return _HYPHEN_END_RE.sub(r"\1", prev) + next_clean
    return prev.rstrip() + " " + next_clean


def compile_unit_original_body(
    unit: dict[str, Any],
    folios_dir: Path,
    cfg: EditionConfig,
) -> tuple[str, list[str]]:
    """Compile de-paginated Greek or Latin body for one unit from ``folios/<NNNN>.rst``.

    Args:
        unit: Unit metadata dictionary from ``structure_map.json["units"]``.
        folios_dir: Path to ``resources/<edition>/folios/``.
        cfg: Edition configuration.

    Returns:
        Tuple ``(compiled_rst_body, referenced_local_svgs)`` where ``compiled_rst_body``
        is clean unindented RST and ``referenced_local_svgs`` lists co-located
        ``<NNNN>.g<k>.svg`` filenames used by this unit.
    """
    unit_id = str(unit["unit_id"])
    fids: list[str] = [str(f) for f in unit.get("folios") or []]

    assembled: list[str] = []
    referenced_svgs: list[str] = []
    seen_svgs: set[str] = set()

    for fid in fids:
        folio_path = folios_dir / f"{fid}.rst"
        sliced_lines = slice_folio_for_unit(
            folio_path.read_text(encoding="utf-8"),
            unit_id,
            book_docsrc=cfg.book_docsrc,
        )
        raw_blocks = _split_rst_blocks(sliced_lines)
        blocks: list[str] = []
        for blk in raw_blocks:
            first = blk.strip().splitlines()[0].strip() if blk.strip() else ""
            if _SUPERSEDED_PNG_PIC_RE.match(first):
                continue
            m_svg = _LOCAL_SVG_PIC_RE.match(first)
            if m_svg:
                svg_name = m_svg.group(1)
                if svg_name not in seen_svgs:
                    seen_svgs.add(svg_name)
                    referenced_svgs.append(svg_name)
            blocks.append(blk)

        if not blocks:
            continue

        # Float leading picture blocks past a mid-sentence continuation across folio turns
        if assembled and _needs_prose_continuation(assembled[-1]):
            leading_pics: list[str] = []
            idx = 0
            while idx < len(blocks) and _is_picture_block(blocks[idx]):
                leading_pics.append(blocks[idx])
                idx += 1
            if idx < len(blocks) and not _is_structural_block(blocks[idx]):
                assembled[-1] = _join_prose(assembled[-1], blocks[idx])
                assembled.extend(leading_pics)
                assembled.extend(blocks[idx + 1 :])
                continue

        assembled.extend(blocks)

    body = "\n\n".join(assembled).strip()
    return body, referenced_svgs


def _indent_container(body: str, rst_class: str) -> str:
    """Wrap ``body`` inside ``.. container:: <rst_class>`` with 3-space indentation."""
    indented_lines = [f"   {ln}" if ln.strip() else "" for ln in body.splitlines()]
    return f".. container:: {rst_class}\n\n" + "\n".join(indented_lines).rstrip()


def _sync_unit_graphics(
    *,
    referenced_svgs: list[str],
    unit_folios: list[str],
    folios_dir: Path,
    unit_dir: Path,
    write: bool,
) -> list[str]:
    """Copy calibrated SVGs referenced by this unit and prune superseded ``.g*.png`` files."""
    changed: list[str] = []

    for svg_name in referenced_svgs:
        src_svg = folios_dir / svg_name
        if src_svg.is_file():
            dst_svg = unit_dir / svg_name
            if _write_bytes_if_changed(dst_svg, src_svg.read_bytes(), write=write):
                changed.append(svg_name)

    # Prune superseded diagram PNGs in unit_dir
    superseded_pngs: set[str] = set()
    for fid in unit_folios:
        for gfx in load_folio_graphics(folios_dir / f"{fid}.json", fid):
            if gfx.svg_exists and not gfx.publish_png:
                superseded_pngs.add(gfx.file)

    if unit_dir.is_dir():
        for png_path in sorted(unit_dir.glob("*.g*.png")):
            if png_path.name in superseded_pngs or (unit_dir / png_path.with_suffix(".svg").name).is_file():
                if write:
                    png_path.unlink()
                changed.append(f"pruned:{png_path.name}")

    return changed


def _render_title_page(
    ed_dir: Path,
    book_docsrc: Path,
    cfg: EditionConfig,
    *,
    write: bool,
) -> list[str]:
    """Compile native-language title page (``title-el.rst`` or ``title-la.rst``)."""
    src_path = ed_dir / "frontmatter" / f"{cfg.title_doc}.rst"
    if not src_path.is_file():
        return []
    content = src_path.read_text(encoding="utf-8")
    dst_name = f"{cfg.title_doc}.rst"
    if _write_if_changed(book_docsrc / dst_name, content, write=write):
        return [dst_name]
    return []


def _render_book_summary(
    ed_dir: Path,
    book_docsrc: Path,
    cfg: EditionConfig,
    *,
    write: bool,
) -> list[str]:
    """Compile book-root ``summary.rst`` from ``resources/<edition>/summaries/index.rst``."""
    src_path = ed_dir / "summaries" / "index.rst"
    if not src_path.is_file():
        return []

    meta, raw_body = _split_source_meta_and_body(src_path.read_text(encoding="utf-8"))
    src_anchors, body = _extract_leading_anchors(raw_body)
    body = _strip_inline_folio_directives(body)
    anchors = _dedupe_anchors([*cfg.summary_anchors, *src_anchors])

    fm_fields = [
        ("layout", "book"),
        ("type", "summary"),
        ("title", meta.get("title") or cfg.summary_title),
        ("canonical_id", meta.get("canonical_id") or cfg.summary_canonical_id),
        ("breadcrumb_title", "Summary"),
        ("folio", cfg.first_folio),
        ("tracks", cfg.root_tracks),
        ("excerpt", meta.get("excerpt") or cfg.summary_excerpt),
    ]
    parts = [
        _format_frontmatter(fm_fields),
        "\n".join(f".. _{a}:" for a in anchors),
    ]
    if not _body_starts_with_h1(body):
        parts.append(_rst_heading(cfg.summary_title, "="))
    parts.append(body)
    rendered = "\n\n".join(p for p in parts if p).rstrip() + "\n"
    if _write_if_changed(book_docsrc / "summary.rst", rendered, write=write):
        return ["summary.rst"]
    return []


def _render_wrapped_track(
    *,
    src_path: Path,
    anchors: list[str],
    fm_fields: list[tuple[str, str]],
    default_title: str,
    extra_footer: str = "",
) -> str:
    """Wrap a curated source track (``en``, ``summaries``, ``notes``) with canonical metadata."""
    raw = src_path.read_text(encoding="utf-8") if src_path.is_file() else ""
    _src_meta, raw_body = _split_source_meta_and_body(raw)
    src_anchors, body = _extract_leading_anchors(raw_body)
    body = _strip_inline_folio_directives(body)
    # Strip any previously injected provenance colophon before re-injecting cleanly
    body = re.split(r"\n+\.\.\s+container::\s+provenance-colophon\b", body)[0].strip()

    all_anchors = _dedupe_anchors([*anchors, *src_anchors])
    parts: list[str] = [_format_frontmatter(fm_fields)]
    if all_anchors:
        parts.append("\n".join(f".. _{a}:" for a in all_anchors))
    if not _body_starts_with_h1(body):
        parts.append(_rst_heading(default_title, "="))
    if body:
        parts.append(body)
    if extra_footer:
        parts.append(extra_footer.strip())
    return "\n\n".join(p for p in parts if p).rstrip() + "\n"


def _build_unit_folio_records(
    folios: list[str],
    folios_dir: Path,
    smap_folios: dict[str, Any],
) -> list[FolioRecord]:
    """Construct lightweight ``FolioRecord`` entries for ``render_provenance_colophon``."""
    records: list[FolioRecord] = []
    for fid in folios:
        rst_path = folios_dir / f"{fid}.rst"
        png_path = folios_dir / f"{fid}.png"
        notes_path = folios_dir / f"{fid}.notes.rst"
        json_path = folios_dir / f"{fid}.json"
        info = smap_folios.get(fid) if isinstance(smap_folios, dict) else None
        page = str(info.get("page") or "") if isinstance(info, dict) else ""
        records.append(
            FolioRecord(
                folio_id=fid,
                rst_path=rst_path if rst_path.is_file() else None,
                png_path=png_path if png_path.is_file() else None,
                notes_path=notes_path if notes_path.is_file() else None,
                json_path=json_path if json_path.is_file() else None,
                page=page,
            )
        )
    return records


def assemble_edition(
    edition_slug: str,
    repo_root: Path | str | None = None,
    *,
    write: bool = True,
    check: bool = False,
) -> dict[str, Any]:
    """Deterministically compile one Ptolemy Book Codex from its archival folio layer.

    Args:
        edition_slug: Edition key in ``EDITIONS`` (``heiberg_1898_syntaxis_vol1_pt1``
            or ``heiberg_1907_opera_minora_vol2``).
        repo_root: Repository root override (defaults to detected ``geometor/ptolemy``).
        write: Write compiled files to ``docsrc/`` when True.
        check: Dry-run verification mode (forces ``write=False`` and fails if diffs exist).

    Returns:
        JSON-serializable assembly report dictionary compatible with ``publish assemble``.
    """
    if edition_slug not in EDITIONS:
        raise KeyError(
            f"Unknown edition {edition_slug!r}; expected one of {', '.join(sorted(EDITIONS))}"
        )

    cfg = EDITIONS[edition_slug]
    do_write = bool(write) and not bool(check)
    root = Path(repo_root).expanduser().resolve() if repo_root else default_repo_root()
    ed_dir = root / "resources" / cfg.edition_slug
    folios_dir = ed_dir / "folios"
    book_docsrc = root / "docsrc" / cfg.book_docsrc
    # Resolve repo root from ed_dir so symlinked resources/<ed> in cold-rebuild tests
    # produces the exact same GitHub path inside render_provenance_colophon.
    provenance_root = ed_dir.resolve().parents[1]

    smap = json.loads((ed_dir / "structure_map.json").read_text(encoding="utf-8"))
    smap_folios: dict[str, Any] = dict(smap.get("folios") or {})
    smap_units: list[dict[str, Any]] = list(smap.get("units") or [])
    containers: list[dict[str, Any]] = list(smap.get("collections") or [])

    audit = audit_edition_structure(ed_dir)

    diffs: list[str] = []
    written_files: list[str] = []

    # 1. Book Root .. collection:: container -> docsrc/<book>/index.rst
    coll_results = sync_collection_containers(book_docsrc, containers, write=do_write)
    for cr in coll_results:
        if cr.get("changed"):
            rel_c = str(cr.get("path") or "index.rst")
            diffs.append(rel_c)
            if do_write:
                written_files.append(rel_c)

    # 2. Native title page & book-root summary
    for rel_changed in _render_title_page(ed_dir, book_docsrc, cfg, write=do_write):
        diffs.append(rel_changed)
        if do_write:
            written_files.append(rel_changed)

    for rel_changed in _render_book_summary(ed_dir, book_docsrc, cfg, write=do_write):
        diffs.append(rel_changed)
        if do_write:
            written_files.append(rel_changed)

    # 3. Compile every unit across 4 synchronized tracks + synced calibrated SVGs
    units_out: list[dict[str, Any]] = []
    for umeta in smap_units:
        slug = str(umeta["slug"])
        unit_dir = book_docsrc / slug
        order_val = int(umeta.get("order") or 1)
        canon_id = str(umeta.get("canonical_id") or slug)
        crumb = str(umeta.get("breadcrumb_title") or canon_id)
        title_en = str(umeta.get("title_en") or canon_id)
        title_orig = str(umeta.get(f"title_{cfg.lang_code}") or title_en)
        pages_str = str(umeta.get("pages") or "")
        excerpt = str(umeta.get("excerpt") or "")
        header_fig = str(umeta.get("header_figure") or "")

        fids: list[str] = [str(f) for f in umeta.get("folios") or []]
        qual_folios = [f"{cfg.edition_slug}:{fid}" for fid in fids]
        folio_first = qual_folios[0] if qual_folios else ""
        folios_csv = ", ".join(qual_folios)

        changed_files: list[str] = []

        # Compile original Greek/Latin body directly from folios/<NNNN>.rst
        orig_body, ref_svgs = compile_unit_original_body(umeta, folios_dir, cfg)

        # Sync calibrated SVGs & prune superseded routine diagram PNGs
        changed_files.extend(
            _sync_unit_graphics(
                referenced_svgs=ref_svgs,
                unit_folios=fids,
                folios_dir=folios_dir,
                unit_dir=unit_dir,
                write=do_write,
            )
        )

        # Track 1: English primary track -> index.rst
        en_fm = [
            ("layout", "book"),
            ("order", str(order_val)),
            ("type", cfg.unit_type),
            ("book", cfg.book_name),
            ("canonical_id", canon_id),
            ("breadcrumb_title", crumb),
            ("title", title_en),
            ("excerpt", excerpt),
            ("folio", folio_first),
            ("folios", folios_csv),
            ("tracks", cfg.unit_tracks),
        ]
        rendered_en = _render_wrapped_track(
            src_path=ed_dir / "en" / f"{slug}.rst",
            anchors=list(umeta.get("anchors_en") or []),
            fm_fields=en_fm,
            default_title=title_en,
        )
        if _write_if_changed(unit_dir / "index.rst", rendered_en, write=do_write):
            changed_files.append("index.rst")

        # Track 2: Original Greek (el.rst) or Latin (la.rst) compiled from folios/
        orig_fm = _format_frontmatter(
            [
                ("layout", "book"),
                ("order", str(order_val)),
                ("type", cfg.unit_type),
                ("language", cfg.lang_code),
                ("book", cfg.book_name),
                ("canonical_id", canon_id),
                ("breadcrumb_title", crumb),
                ("title", title_orig),
                ("excerpt", excerpt),
                ("folio", folio_first),
                ("folios", folios_csv),
                ("tracks", cfg.unit_tracks),
            ]
        )
        orig_anchors = _dedupe_anchors(list(umeta.get(f"anchors_{cfg.lang_code}") or []))
        orig_parts: list[str] = [orig_fm]
        if orig_anchors:
            orig_parts.append("\n".join(f".. _{a}:" for a in orig_anchors))
        orig_parts.append(_rst_heading(title_orig, "="))
        orig_parts.append(_rst_heading(cfg.book_heading_sub, "-"))
        if pages_str:
            orig_parts.append(cfg.source_citation_tpl.format(pages=pages_str))
        if header_fig:
            orig_parts.append(f".. picture:: {header_fig}")
        orig_parts.append(_indent_container(orig_body, cfg.rst_class))
        rendered_orig = "\n\n".join(p for p in orig_parts if p).rstrip() + "\n"
        orig_fname = f"{cfg.lang_code}.rst"
        if _write_if_changed(unit_dir / orig_fname, rendered_orig, write=do_write):
            changed_files.append(orig_fname)

        # Track 3: Analytical Summary -> summary.rst
        sum_fm = [
            ("layout", "book"),
            ("order", str(order_val)),
            ("type", "summary"),
            ("book", cfg.book_name),
            ("canonical_id", f"{canon_id} (Summary)"),
            ("breadcrumb_title", "Summary"),
            ("title", f"{title_en.split(' · ')[0]} · Summary"),
            ("excerpt", excerpt),
            ("folio", folio_first),
            ("folios", folios_csv),
            ("tracks", cfg.unit_tracks),
        ]
        rendered_sum = _render_wrapped_track(
            src_path=ed_dir / "summaries" / f"{slug}.rst",
            anchors=list(umeta.get("anchors_summary") or []),
            fm_fields=sum_fm,
            default_title=f"{title_en.split(' · ')[0]} · Summary",
        )
        if _write_if_changed(unit_dir / "summary.rst", rendered_sum, write=do_write):
            changed_files.append("summary.rst")

        # Track 4: Scholarly Notes + deterministic GitHub provenance colophon -> notes.rst
        folio_records = _build_unit_folio_records(fids, folios_dir, smap_folios)
        colophon = render_provenance_colophon(
            folio_records,
            repo_root=provenance_root,
            gh_org=GH_ORG,
            gh_repo=GH_REPO,
            gh_branch=GH_BRANCH,
            unit_rel_docsrc=f"{cfg.book_docsrc}/{slug}",
        )
        not_fm = [
            ("layout", "book"),
            ("order", str(order_val)),
            ("type", "notes"),
            ("book", cfg.book_name),
            ("canonical_id", f"{canon_id} (Notes)"),
            ("breadcrumb_title", "Notes"),
            ("title", f"{title_en.split(' · ')[0]} · Notes"),
            ("excerpt", excerpt),
            ("folio", folio_first),
            ("folios", folios_csv),
            ("tracks", cfg.unit_tracks),
        ]
        rendered_not = _render_wrapped_track(
            src_path=ed_dir / "notes" / f"{slug}.rst",
            anchors=list(umeta.get("anchors_notes") or []),
            fm_fields=not_fm,
            default_title=f"{title_en.split(' · ')[0]} · Notes",
            extra_footer=colophon,
        )
        if _write_if_changed(unit_dir / "notes.rst", rendered_not, write=do_write):
            changed_files.append("notes.rst")

        for cf in changed_files:
            rel_u = f"{slug}/{cf}"
            diffs.append(rel_u)
            if do_write:
                written_files.append(rel_u)

        units_out.append(
            {
                "unit": slug,
                "canonical_id": canon_id,
                "folios": fids,
                "pages": pages_str,
                "svgs": ref_svgs,
                "changed_files": changed_files,
            }
        )

    audit_ok = bool(audit.get("ok"))
    return {
        "edition": cfg.edition_slug,
        "book_docsrc": cfg.book_docsrc,
        "audit": audit,
        "audit_ok": audit_ok,
        "ok": audit_ok and (do_write or not diffs),
        "collections": coll_results,
        "collections_count": len(coll_results),
        "units": units_out,
        "units_count": len(units_out),
        "diffs": [] if do_write else diffs,
        "written": written_files,
    }


assemble_book = assemble_edition


def assemble_all(
    repo_root: Path | str | None = None,
    *,
    write: bool = True,
    check: bool = False,
) -> dict[str, Any]:
    """Assemble every Ptolemy Book Codex registered in ``EDITIONS``.

    Args:
        repo_root: Repository root override.
        write: Write compiled files when True.
        check: Dry-run diff check mode.

    Returns:
        Combined report covering all registered editions.
    """
    editions_out = [
        assemble_edition(slug, repo_root=repo_root, write=write, check=check)
        for slug in sorted(EDITIONS)
    ]
    all_ok = bool(editions_out) and all(bool(item.get("ok")) for item in editions_out)
    return {
        "ok": all_ok,
        "editions": editions_out,
    }


def main(argv: list[str] | None = None) -> int:
    """CLI entrypoint for ``python -m geometor.ptolemy.assemble``."""
    parser = argparse.ArgumentParser(
        description="Assemble GEOMETOR Ptolemy Book Codices deterministically from archival folios.",
    )
    parser.add_argument(
        "--edition",
        choices=sorted(EDITIONS),
        default=None,
        help="Assemble a single edition (default: assemble all editions).",
    )
    parser.add_argument(
        "--repo",
        default=None,
        help="Path to repository root (default: auto-detected).",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Dry-run audit and diff check without writing files.",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        dest="as_json",
        help="Emit compact JSON assembly report.",
    )
    args = parser.parse_args(argv)

    targets = [args.edition] if args.edition else sorted(EDITIONS)
    results = [
        assemble_edition(ed, repo_root=args.repo, write=not args.check, check=args.check)
        for ed in targets
    ]
    overall_ok = all(bool(r["ok"]) for r in results)

    if args.as_json:
        payload: Any = results[0] if len(results) == 1 else {"ok": overall_ok, "editions": results}
        print(json.dumps(payload, indent=2, default=str))
    else:
        mode = "CHECK" if args.check else "ASSEMBLED"
        for res in results:
            audit = res["audit"]
            print(
                f"[{mode}] ptolemy:{res['edition']} -> docsrc/{res['book_docsrc']}: "
                f"{audit['content_folios']}/{audit['total_scans']} content folios, "
                f"units={res['units_count']}, diffs={len(res['diffs'])}, "
                f"audit_ok={res['audit_ok']}"
            )
            for diff_item in res["diffs"][:15]:
                print(f"  ! diff -> {diff_item}")
    return 0 if overall_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
