:site_title: Claudius Ptolemy

.. container:: author-overline

   semantic digital archive • the works of

================
Claudius Ptolemy
================

.. image:: _static/medallion.svg
   :alt: Claudius Ptolemy Medallion
   :class: repo-medallion-hero

:person:`Claudius Ptolemy <ptolemy>` (c. 100 – c. 170 CE) forged the mathematical language of spherical astronomy, chord trigonometry, and conformal map projection in second-century Alexandria. This archive presents the geometric heart of his *Almagest* (Book I) alongside his *Planisphere*, pairing critical Greek and Latin witnesses with English translations, interactive figures, and exact SymPy chord constructions.

Works in This Archive
---------------------

.. card:: almagest_geometry/index
   :layout: hero
   :highlights: Table of Chords (Ch. 10–11) <almagest_geometry/ch_10/index>, Spherical Trigonometry (Ch. 13) <almagest_geometry/ch_13/index>

.. card:: planisphaerium/index
   :layout: hero
   :highlights: Section 1 <planisphaerium/prop_01/index>, Astrolabe Radii (§ 4) <planisphaerium/prop_04/index>

Key Features
------------

.. container:: home-feature-grid

   .. container:: home-feature-card

      **Synchronized Greek & Latin Tracks**

      Compare English translations directly with Heiberg's Greek text of the *Almagest*, Hermann of Carinthia's Latin *Planisphaerium*, analytical **Summary** syntheses, and primary-source **Notes**.

   .. container:: home-feature-card

      **Exact Symbolic Chord Algebra**

      Inspect exact SymPy constructions of Ptolemy's :math:`36^\circ`/:math:`72^\circ` golden chords, the cyclic quadrilateral theorem, and stereographic circle inversions in :doc:`Symbolic Demos <demos/index>`.

   .. container:: home-feature-card

      **9 Calibrated Celestial & Planar Plates**

      Interactive SVG plates trace the celestial sphere, pentagon-decagon chord geometry, Menelaus's spherical theorem, and the astrolabe projection.

Reference & Project
-------------------

.. container:: home-columns

   .. container:: home-col

      .. rubric:: Scholarly Apparatus

      * :doc:`People <almagest_geometry/people/index>` — Ptolemy, Menelaus, Hipparchus, Hermann of Carinthia, and J. L. Heiberg
      * :doc:`Concordance <almagest_geometry/concordance>` & :doc:`Bibliography </bibliography/index>` — Heiberg folio pagination and critical sources
      * :doc:`Glossary <almagest_geometry/glossary>` — Key Greek and Latin trigonometric and astrolabe terms

   .. container:: home-col

      .. rubric:: About This Project

      * :doc:`About <about/index>` — Scope, sources, and connection to GEOMETOR
      * :doc:`Using This Edition <usage/index>` — Reading guide, track switching, and diagram controls
      * :doc:`Demos <demos/index>` & :doc:`Modules <modules/index>` — Executable Python demonstrations and API reference

.. toctree::
   :hidden:
   :maxdepth: 2

   almagest_geometry/index
   planisphaerium/index
   about/index
   usage/index
   demos/index
   modules/index
   concordance/index
   bibliography/index
