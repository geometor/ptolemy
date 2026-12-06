=========
Changelog
=========

0.2.1 (2026-12-06)
------------------

- **Publication-Grade Title & Track-Language Parity**: Verified *Planisphaerium* directly against Heiberg's 1907 300-DPI scans (``0437``–``0468``), replacing invented neo-Latin headings and anachronistic English subtitles (``Circular Inversion``) with strict Heiberg section numbering (``§ 1``–``§ 20`` on ``la.rst`` and ``Section 1``–``Section 20`` on ``index.rst``), moving all scannable topical descriptions cleanly into ``:excerpt:`` collection cards and ``.. rubric::`` headers inside ``summary.rst`` and ``notes.rst`` while preserving Tier-A Heiberg 1898 Greek/English parity across *Almagest Geometry*.
- **Provenance Colophon & Hygiene**: Upgraded ``src/geometor/ptolemy/assemble.py`` to use shared ``render_provenance_colophon`` across both books, preserved clean ``docsrc/sources/`` without ``_stats.rst.inc``, and added title-parity regression tests in ``tests/test_assemble.py``.
- **Verification**: Passed ``publish assemble --check`` (``diffs=[]``), ``publish audit-book --strict`` (``0`` errors/warnings), ``publish folio-links`` (580/580 badges resolved), ``pytest`` (16 passed), ``ruff`` (``0`` issues), title-parity validation (``0`` issues), and ``publish build --clean`` (``0`` warnings).

0.2.0 (2026-12-05)
------------------

- Standardized both archival witnesses (``resources/heiberg_1898_syntaxis_vol1_pt1/`` — 562 scans, 86 content folios, 16 paired diagram crops/SVGs; ``resources/heiberg_1907_opera_minora_vol2/`` — 492 scans, 36 content folios, 15 paired diagram crops/SVGs) into the canonical flat ``folios/`` Digital Scriptorium architecture with exact ``[x, y, w, h]`` bounding boxes, complete ``structure_map.json`` and ``folio_map.json``, and full ``publish folio`` side-by-side reviewability.
- Implemented deterministic multi-book assembler (``geometor.ptolemy.assemble``) compiling both ``docsrc/almagest_geometry/`` (16 chapters) and ``docsrc/planisphaerium/`` (20 propositions) strictly from ``resources/``, with footer-only qualified ``:folios:`` badges (580/580 resolved), curated ``:excerpt:`` cards, book-root summaries, Greek/Latin cross-folio hyphen healing, verified Euclid InterSphinx links, and 9 parity tests (``tests/test_assemble.py``).
- Retired legacy ``extracted_text/`` and ``extracted_graphics/`` directories and pruned 31 superseded raster diagram PNGs from ``docsrc/`` while preserving them in ``resources/`` for side-by-side folio review.
- Verified with ``publish assemble --check`` (``diffs=[]``), ``publish audit-book --strict`` (``0`` issues, ``0`` advisories), ``pytest`` (14 passed), ``ruff`` (0 issues), and clean Sphinx build (0 warnings).

0.1.5 (2026-11-29)
------------------

- Removed legacy ``mathjax3_config`` override from ``docsrc/conf.py`` to inherit ``photon-platform/publish`` ``v0.6.0`` MathJax v4 click-to-zoom and unified ``GeometorStage`` assets; refreshed social banners and rebuilt documentation.

0.1.4 (2026-11-15)
------------------

- Rebuilt codex documentation with ``photon-platform/publish`` ``v0.4.6`` so every inline ``.euclid-graphic`` SVG carries explicit ``viewBox`` pixel dimensions, per-diagram scoped ``<style>`` rules, and Nocturnal Codex dark/light theme parity.

0.1.3 (2026-11-15)
------------------

- Ensure canonical GEOMETOR ``logo.png`` and ``favicon.ico`` brand assets are provisioned in ``docsrc/_static/`` and rendered in site headers and browser tabs.

0.1.2 (2026-11-14)
------------------

- Standardized top-level ``About`` page (``docsrc/about/index.rst`` promoted to top header ``:order: 10``) with the three-pillar GEOMETOR semantic-extraction mission and archival provenance; retired ``docsrc/mission/`` stubs cleanly into Home and ``About``.

0.1.1 (2026-11-14)
------------------

* Standardized Book Title Page with publication metadata, reading instructions, and structured navigation.
* Added top-level Header Navigation (``Book``, ``People``, ``Bibliography``, ``Usage``) and dedicated Reader's Guide (``docsrc/usage/``).
* Enhanced ``People`` directory with featured Author and Translator biographical profiles.
* Standardized structural section headings and terminology in English across codex indices.

0.1.0 (Initial Codex & Symbolic Engine)
---------------------------------------

* **Digital Scriptorium Book Codex (`docsrc/almagest_geometry/`)**:
  * Four multi-track units (`:layout: book`) pairing original GEOMETOR English translations with scan-verified polytonic Greek (Heiberg 1898) and scientific Latin (Heiberg 1907), executive summaries, and historical/mathematical commentary.
  * Nine interactive `.euclid-graphic` SVG plates (`scripts/build_figures.py`) wired to `:g:`, `:eq:`, and `:just:` roles.
  * Complete apparatus (`concordance`, `bibliography`, `persons`, `glossary`) backed by JSON registries in `resources/almagest_geometry/`.
* **Exact Symbolic Geometry (`src/geometor/ptolemy/`)**:
  * `pentagon_chords`: Ptolemy's single-circle regular decagon & pentagon construction over $\mathbb{Q}(\phi)$, radical chord cascade ($120^\circ \to \frac{3}{4}^\circ$), sexagesimal arithmetic, and $\pi \approx 3;8,30 = \frac{377}{120}$.
  * `cyclic_quadrilateral`: Rational cyclic quadrilateral `@proposition` constructions (`pythagorean_65` & `brahmagupta`) and universal rational proof of Ptolemy's Theorem.
  * `menelaus_sphaerica`: Planar and 3D Spherical Menelaus lemmas and *Almagest* I.14 solar declination solver.
  * `stereographic`: 3D-to-2D stereographic projection, universal circle-preservation & conformal metric proofs, circular inversion ($r_+ \cdot r_- = R_{\text{eq}}^2$), and astrolabe construction.
