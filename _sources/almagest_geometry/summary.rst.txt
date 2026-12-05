:layout: book
:type: summary
:title: The Almagest (Book I) — Summary
:canonical_id: Almagest Book I (Summary)
:breadcrumb_title: Summary
:folio: heiberg_1898_syntaxis_vol1_pt1:0014
:tracks: English: index | Greek: title-el | Summary: summary
:excerpt: Book-level analytical summary of Ptolemy's Almagest Book I (Chs. 1–16), spanning spherical cosmology, sexagesimal chord trigonometry, and spherical Menelaus geometry.

.. _almagest-geometry-summary:
.. _almagest-summary:

The Almagest (Book I) — Analytical Summary
==========================================

Overview of *Syntaxis Mathematica* Book I
-----------------------------------------

Book I of :person:`Claudius Ptolemy's <ptolemy>` :term:`*Almagest* <syntaxis-mathematike>` (*Μαθηματικὴ Σύνταξις*, Alexandria, c. 150 CE; edited from :person:`J. L. Heiberg's <heiberg>` 1898 Teubner Greek witness, Vol. I.1, pp. 4–85, folios ``0014``–``0095``) lays the complete philosophical, cosmological, trigonometric, and spherical-geometric foundation for the entire thirteen-book mathematical astronomy.

Structural Progression (Chapters 1–16)
--------------------------------------

1. **Epistemology & Spherical Cosmology (Chapters 1–8, pp. 4–30)**:
   Ptolemy opens with an Aristotelian preface to :person:`Syrus <syrus>` elevating mathematics above theology and physics as the sole domain of indisputable demonstration, then establishes the six geocentric postulates—spherical heavens, sensibly spherical earth, central position, point-like ratio to the stellar sphere, terrestrial immobility, and the decomposition of celestial motion into uniform diurnal westward revolution and oblique eastward zodiacal motion.

2. **Sexagesimal Chord Trigonometry & Table of Chords (Chapters 9–11, pp. 30–63)**:
   In **Chapter 10**—one of the supreme geometric masterpieces of antiquity—Ptolemy derives every chord in a circle of diameter :math:`120^p` from first principles:

   * Single-circle construction of the regular decagon (:math:`\operatorname{crd} 36^\circ = R/\phi`) and regular pentagon (:math:`\operatorname{crd} 72^\circ = \sqrt{R^2 + s_{10}^2}`) over :math:`\mathbb{Q}(\phi)`.
   * **Ptolemy's Theorem** on cyclic quadrilaterals (:math:`AC \cdot BD = AB \cdot CD + BC \cdot DA`), yielding exact chord-difference, chord-sum, and half-arc reduction formulas.
   * **Ptolemy's Chord-Inequality Lemma** bounding :math:`\operatorname{crd} 1^\circ \approx 1;2,50` between :math:`\operatorname{crd} \frac{3}{4}^\circ` and :math:`\operatorname{crd} \frac{3}{2}^\circ`, implying :math:`\pi \approx 3;8,30 = \frac{377}{120}`.
   * **Chapter 11** tabulates all 360 chords from :math:`0.5^\circ` to :math:`180^\circ` in half-degree steps with sexagesimal sixtieths for linear interpolation.

3. **Obliquity of the Ecliptic & Spherical Menelaus Trigonometry (Chapters 12–16, pp. 64–85)**:
   Ptolemy describes the meridian armillary and plinth yielding :math:`2\varepsilon = \frac{11}{83}` of the circle (:math:`\varepsilon \approx 23^\circ 51' 20''`), proves the planar and 3D spherical **Menelaus Sector Theorems** (*kata synthesin* and *kata diairesin*) in **Chapter 13**, computes and tabulates solar declinations for the entire quadrant (**Chapters 14–15**), and determines right-sphere ascensions of the zodiacal signs (**Chapter 16**).

Cross-Corpus & Symbolic Connections
-----------------------------------

* Executable exact symbolic demonstrations (zero floating-point approximations) live in :mod:`geometor.ptolemy.pentagon_chords`, :mod:`geometor.ptolemy.cyclic_quadrilateral`, and :mod:`geometor.ptolemy.menelaus_sphaerica` (see :doc:`/demos/index`).
* For Ptolemy's companion treatise projecting the celestial sphere conformally onto the equatorial plane, see :doc:`Planisphere </planisphaerium/index>`.
