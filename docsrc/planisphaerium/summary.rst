:layout: book
:type: summary
:title: Planisphere — Summary
:canonical_id: Planisphaerium (Summary)
:breadcrumb_title: Summary
:folio: heiberg_1907_opera_minora_vol2:0437
:tracks: English: index | Latin: title-la | Summary: summary
:excerpt: Book-level analytical summary of Ptolemy's Planisphaerium (Sections 1–20), covering South-Pole stereographic projection, circular inversion, rising times, and ecliptic parallels.

.. _planisphaerium-summary:
.. _planisphere-summary:

Planisphere (*Planisphaerium*) — Analytical Summary
===================================================

Overview of the *Planisphaerium*
--------------------------------

Composed at Alexandria by :person:`Claudius Ptolemy <ptolemy>` under the Greek title *Ἅπλωσις ἐπιφανείας σφαίρας* ("Unfolding of the Surface of a Sphere") and transmitted to Latin Europe through :person:`Hermann of Carinthia's <hermann>` 1143 translation from Arabic (edited by :person:`J. L. Heiberg <heiberg>`, *Opera Astronomica Minora*, Vol. II, Leipzig: Teubner, 1907, pp. 227–259, folios ``0437``–``0469``), the *Planisphaerium* is the foundational classical treatise on **South-Pole stereographic projection** and the mathematical theory of the planispheric astrolabe.

Structural Progression (Sections 1–20)
--------------------------------------

1. **Fundamental Projection, Horizon & Parallel Inversion (Sections 1–7, pp. 227–236)**:
   Ptolemy projects the celestial sphere from the South Celestial Pole onto the equatorial plane centered on the North Pole:

   * Meridians map to concurrent rays through the center; parallels map to concentric circles with the equator fixed at radius :math:`R_{\text{eq}} = 60^p`.
   * Every inclined great circle (ecliptic and local horizons) maps to a circle bisecting the equator at diametrically opposite points; via :ref:`Euclid III.35 <euclid:iii.35>`, the horizon cuts the zodiac in antipodal degrees (**Sections 1–3**).
   * Opposite parallels obey exact circular inversion :math:`r_{\text{Cap}} \cdot r_{\text{Can}} = R_{\text{eq}}^2`, letting Ptolemy tabulate the astrolabe radii for the tropics, zodiacal declination parallels, and the horizon of Rhodes directly from *Almagest* Book I (**Sections 4–7**).

2. **Right-Sphere & Oblique-Sphere Rising Times (Sections 8–13, pp. 236–249)**:
   Using purely planar chord geometry on the projected circles, Ptolemy derives the rising times (*ortus signorum*) of all twelve zodiacal signs first on the right sphere (**Sections 8–9**) and then on the oblique sphere for the clime of Rhodes (**Sections 10–13**), verifying daylight extrema directly in the projection plane.

3. **Ecliptic Parallels, Non-Concentricity & Limiting Line (Sections 14–20, pp. 249–259)**:
   The final third of the treatise constructs circles parallel to the ecliptic for plotting fixed stars on the astrolabe rete (*aranea*), determines the projected ecliptic pole, proves that projected zodiacal parallels are **non-concentric** with the projected pole (**Section 17**), examines circles enclosing the South Pole (**Section 18**), and establishes the limiting case in which a circle passing through the South Pole projects to a straight line (**Section 19**).

Cross-Corpus & Symbolic Connections
-----------------------------------

* Exact symbolic verification of stereographic circle preservation, conformal metric invariance, circular inversion, and the folded-meridian astrolabe construction lives in :mod:`geometor.ptolemy.stereographic` (see :doc:`/demos/index`).
* For Ptolemy's foundational spherical cosmology and chord tables, see :doc:`The Almagest </almagest_geometry/index>`.
