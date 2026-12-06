:layout: book
:order: 4
:type: notes
:book: Planisphaerium
:canonical_id: § 4 (Notes)
:breadcrumb_title: Notes
:title: Section 4 · Notes
:excerpt: Exact derivation of projected radii for the Tropics of Cancer and Capricorn and the circular-inversion relation equating their product to the square of the equatorial radius.
:folio: heiberg_1907_opera_minora_vol2:0442
:folios: heiberg_1907_opera_minora_vol2:0442, heiberg_1907_opera_minora_vol2:0443, heiberg_1907_opera_minora_vol2:0444, heiberg_1907_opera_minora_vol2:0445
:tracks: English: index | Latin (1907): la | Summary: summary | Notes: notes

.. _planisphaerium-prop-04-notes:

Section 4 · Notes
=================

.. rubric:: Circular Inversion & Astrolabe Radii from the Almagest

Connection to the *Almagest* & Practical Astrolabe Fabrication
--------------------------------------------------------------

1. **Explicit Cross-Reference to the *Almagest***:
   Ptolemy's explicit phrase on page 234, line 16—*quemadmodum in Almagesti constitutum est* ("as was established in the Almagest")—provides crucial internal evidence directly linking the *Planisphaerium* to the *Syntaxis Mathematica*. In the Arabic and medieval Latin traditions, this citation cemented the complementary status of the two works: the *Almagest* providing spherical astronomy and tabular parameters, and the *Planisphaerium* providing the practical planar geometry for instrument makers.

2. **Standard Astrolabe Dimensions**:
   In Islamic and Western European astrolabe workshops (from 10th-century Baghdad and al-Andalus through Renaissance Nuremberg and London), Ptolemy's exact radii from Section 4 governed the layout of every planispheric astrolabe:
   - Outer retaining rim of the *mater*: scaled to exceed :math:`r_{\text{Cap}} \approx 92.14^p`.
   - Equator line on the plate: circle of radius :math:`60^p`.
   - Inner horizon bounding circle: bounded by the Cancer circle (:math:`r_{\text{Can}} \approx 39.07^p`).
   - Ecliptic ring of the Rete: eccentric circle of diameter :math:`131;12,34^p` shifted along the meridian by :math:`26;31,58^p`.

3. **Symbolic Verification in ``geometor.ptolemy``**:
   In :func:`geometor.ptolemy.stereographic.construct_astrolabe_planisphere`, the geometric relationship :math:`ez \cdot eh = ed^2` is verified symbolically in pure algebra, establishing that the product of the radii is independent of the choice of obliquity :math:`\varepsilon`, being a geometric property of stereographic projection itself.

.. container:: provenance-colophon

   **Archival Provenance:** Folios ``0442``–``0445`` (pp. 232–235) · `Inspect witness scans & transcriptions on GitHub <https://github.com/geometor/ptolemy/tree/main/resources/heiberg_1907_opera_minora_vol2/folios>`_ · `Edit this unit <https://github.com/geometor/ptolemy/tree/main/docsrc/planisphaerium/prop_04>`_.
