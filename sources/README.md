# Source snapshots and provenance

This folder keeps the public-profile snapshots used to build and update the
site. The snapshots were collected on **16 December 2026**
(America/New_York), except where a file's contents indicate an earlier or
partial capture.

## Profile sources

- ORCID: https://orcid.org/0000-0001-8352-6363
- Google Scholar: https://scholar.google.com/citations?user=xT9lmlUAAAAJ&hl=en
- OpenAlex author: https://openalex.org/A5047228229
- LinkedIn: https://www.linkedin.com/in/rong-shi-song/
- ResearchGate: https://www.researchgate.net/profile/Shi-Song-Rong-2
- SciProfiles: https://sciprofiles.com/profile/1640601
- GitHub: https://github.com/rongshisong

LinkedIn, ResearchGate and the Harvard Scholars page returned authentication
walls or blocks during capture; those pages are retained only as access
records and are not used for facts. The site itself is based on ORCID,
OpenAlex, Google Scholar, the public SciProfiles biography, and the public
GitHub repositories.

## Files used by the build pipeline

These structured snapshots are the inputs to `scripts/compile_publications.py`:

| File | Content |
| --- | --- |
| `orcid_record.json` | Full public ORCID record (employments, education, works). |
| `openalex_author.json` | OpenAlex author record and metrics. |
| `openalex_works.json` | OpenAlex works records for author A5047228229. |
| `scholar_publications.json` | Google Scholar profile rows: title, authors, venue, year, citations, Scholar link. |
| `crossref_selected.json` | Crossref metadata used to correct the three book-chapter containers. |

Supporting snapshots include `google_scholar*.html`, `sciprofiles.html`,
`jina_sciprofiles*.txt`, `github_*.json`, `gh_*.json`, `current_site.html`,
and the photos. `scholar_photo_250.jpg` is the public Google Scholar portrait
used on the site. `fonts_ttf/` holds local font copies used by
`scripts/make_images.py`; the web font files live in `assets/fonts/`.

`preview/` is a local QA area (iframe-based responsive preview harness and
screenshots). It is ignored by Git and is not needed to rebuild or publish
the site.

## Refreshing

1. Replace the structured snapshots above with fresh public data. Keep the
   existing file names and top-level shapes expected by the compiler: ORCID
   record JSON, OpenAlex works response with `results`, and a Scholar rows
   list.
2. Run:

   ```bash
   python scripts/compile_publications.py
   ```

   The compiler prints the international/Chinese counts and records skipped
   OpenAlex records under `excluded_international`. Review that list.
3. Review the types in `data/publications.json`. Meta-analyses are detected
   from titles; add a DOI to `ARTICLE_TYPE_OVERRIDES` in
   `scripts/compile_publications.py` if OpenAlex mislabels other original
   research as a review.
4. Update citation numbers and the "as of" date in `data/profile.json` if the
   Google Scholar metrics changed.
5. Run `python scripts/build_site.py` and check the site locally.

## Version 2 reference material

The version-2 redesign also read the local research-planning pack at
`D:\DSH_workspaces\GitHub_manager\Local profile\`:

- `眼科研究转化方向.pptx` — the three research directions and the
  clinical / research / translation narrative, plus the research-output panel.
- `文章与方向.xlsx` — the working classification workbook. Its
  `征求意见稿参考文献` sheet (55 entries) is the authority for which papers
  are highlighted as first-or-corresponding; the workbook's practice and
  attribution tables were used to map all 77 records.
- `插图_v2.pptx` — the slide diagrams and the teal / rose / amber / slate /
  sand colour palette that informed the new site visual system.

Local profile and visual-identity notes were also read from the adjacent
`linkedin_rong-shi-song` folder. Copies of the three reference files and the
profile notes are kept under `work/reference/inputs/` and
`work/reference/profile/`. Extracted workbook data, matching tables, PMC/JATS
files, publisher checks, image extracts and the annotation builder live under
`work/reference/`. `work/reference/s2_retina.json` is an unrelated Semantic
Scholar snapshot retained for audit only.

The `work/` directory is deliberately local-only: it is ignored by Git and
never published. The curated result of this evidence work is committed in
`data/directions.json`, `data/publication_annotations.json`,
`data/wellness.json` and `data/version.json`. To rebuild or update content,
those data files — not the raw workbook or XML — are the operational source.
