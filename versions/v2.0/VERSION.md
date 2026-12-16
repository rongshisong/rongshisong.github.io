# Version 2.0

- **Date:** 2026-12-16
- **Theme:** A pursuer of light and vision
- **Status:** Current

A full redesign around one idea: clinical care, research, and translation working together for Wellness and Eye Care. Adds a public Wellness & Vision page, four research directions with plain-language explanations, verified author roles, and a new illustrated visual system.

## Highlights

- Wellness & Vision — a public guide to sight, eye health, and a whole life
- Four research directions, with every publication classified
- Verified author positions, including co-first and co-corresponding roles
- New illustrations, subtle motion, smaller single-line name treatment
- Self-contained version snapshots for future reference

**Scope:** 77 publications · 4 research directions · 9 highlighted papers

## Design notes

Narrative: the site is organized around one line — "A pursuer of light and vision" — and a working method in which clinical care asks the questions, research follows the clues, and translation carries the answers back to people. Wellness and Eye Care is the common destination.

Visual system: warm paper and deep green carry the editorial baseline; teal, rose, amber, slate and sand enter through the four research directions and the custom eye, orbit and light illustrations. Newsreader sets the reflective voice; Instrument Sans keeps small labels and controls quiet. Motion is slow and optional, and the reading order comes first.

Research taxonomy: four directions follow the local research-planning workbook — glaucoma; immune and inflammatory eye disease; sight-threatening eye disease; and evidence and care. All 77 publication records are classified in data/publication_annotations.json. The 55-entry reference list in 文章与方向.xlsx is the authority for author-position checks; additional papers were verified from their bylines, contributor notes, and publisher or PubMed records.

Data and provenance: page copy, research directions, annotations and wellness content stay in data/ rather than in templates. Compiler, site builder and image scripts remain repeatable. versions/v2.0 is a fixed snapshot that carries its rendered pages, assets and _source/ folder for later design review.

Accessibility and care: every page keeps landmarks, a skip link, keyboard focus, reduced-motion handling, searchable publication filters and theme-neutral contrast. The Wellness & Vision page is written for readers outside the clinic, with a plain-language disclaimer and no contact details.

## About this snapshot

This directory is a complete, self-contained rendering of the site at the date above. Current pages live at the repository root. The `_source/` directory contains the data, scripts and templates used to build it; see the root README for the normal update workflow.
