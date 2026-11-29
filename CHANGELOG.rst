=========
Changelog
=========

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
