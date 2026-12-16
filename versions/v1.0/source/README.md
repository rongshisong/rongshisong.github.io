# Shi Song Rong — Academic Homepage

Source and build pipeline for [rongshisong.github.io](https://rongshisong.github.io/).

This is a static, data-driven personal academic website. Pages are generated
by Python using only the standard library, from JSON files in `data/` and HTML
templates in `templates/`. There is no runtime framework, tracker, or build
service to maintain.

## At a glance

- **Home** — biography, four research themes, selected publications, training
  and appointments, and open code.
- **Publications** — a complete, searchable and sortable record: 77
  peer-reviewed works (65 international journal articles, meta-analyses,
  reviews and book chapters, plus 12 Chinese-language journal articles).
- **Selected work** — nine papers curated in `data/curation.json`.
- **Visual system** — Newsreader display serif and Instrument Sans text,
  warm paper / ink palette, responsive editorial layout, and a light/dark
  theme that follows the system preference and remembers the reader's choice.
- **Privacy** — no email address or postal address is published. Links point
  to academic profiles and GitHub only.

## Preview locally

```bash
python -m http.server 8000 --bind 127.0.0.1
# open http://127.0.0.1:8000/
```

The site is plain static files, so no build step is required just to serve
the current version.

## Rebuild

```bash
python scripts/build_site.py
```

This regenerates `index.html`, `publications/index.html`, `404.html`,
`sitemap.xml` and `robots.txt` from the files in `data/`. The script refuses
to finish if a publication selected in `data/curation.json` is missing, and
reports any unresolved template token.

## Project layout

```text
index.html                 generated home page
publications/index.html    generated full publication record
404.html                   generated not-found page
robots.txt, sitemap.xml    generated discovery files
assets/                    css, js, images, web fonts
data/profile.json          all editable site copy, links, metrics, timeline
data/publications.json     generated publication dataset
data/curation.json         selected-publication DOIs (e.g. for the home page)
templates/                 base, home, publications and 404 HTML templates
scripts/build_site.py      data -> static pages
scripts/compile_publications.py  sources -> data/publications.json
scripts/make_images.py     share card, favicons (needs Pillow)
sources/                   public-profile snapshots and provenance (see sources/README.md)
```

Do not edit generated HTML or `data/publications.json` by hand when the same
change can be made in the source data; a rebuild would overwrite it.

## Updating content

### Site copy, links, metrics and timeline

Edit `data/profile.json` and run `python scripts/build_site.py`. Some of the
most useful fields:

- `hero` — eyebrow, research statement, roles, portrait and caption.
- `about`, `research`, `publications`, `publications_page`, `background`,
  `code`, `footer` — section labels, copy, research themes, appointments,
  education, the `zebrafish_VMR_analysis` code card, and footer text.
- `links` — Google Scholar, ORCID, LinkedIn, ResearchGate, GitHub.
- `metrics` — citation counts and their "as of" date. Google Scholar has no
  official API, so these are refreshed manually.

### Selected publications

Edit `data/curation.json`:

```json
{"selected": ["10.1038/s41467-020-20851-4", "10.1136/bjo-2026-330847"]}
```

Use normalized DOIs without the `https://doi.org/` prefix. Selected works are
rendered newest-first on the home page with author-position and citation
metadata. Papers without a DOI can be added through the full record only.

### Full publication list

Publication data is compiled from the snapshots in `sources/`:

```bash
python scripts/compile_publications.py
python scripts/build_site.py
```

The compiler:

- combines ORCID, OpenAlex and the Google Scholar snapshot;
- excludes conference abstracts, preprints, errata and study registrations,
  and records them in `excluded_international`;
- labels meta-analyses explicitly and keeps two original-research papers that
  OpenAlex marks as reviews as articles (`ARTICLE_TYPE_OVERRIDES`);
- uses OpenAlex authors, with OpenAlex/ORCID matching to bold **Shi Song Rong**
  and record author position;
- prefers Google Scholar citations when a title match is available, otherwise
  OpenAlex citations;
- uses ORCID, Scholar or Crossref metadata to correct book-chapter containers
  and a handful of venue/year records.

See `sources/README.md` for the snapshot field layout and refresh notes.

### Share card and favicons

`scripts/make_images.py` regenerates `assets/img/og-card.jpg`,
`assets/img/favicon.svg`, the PNG favicons and the Apple touch icon from the
portrait and local font files under `sources/fonts_ttf/`. It requires Pillow
(the rest of the pipeline uses only the standard library):

```bash
python -m pip install Pillow
python scripts/make_images.py
```

## Design notes

- Display type: **Newsreader** (variable, roman and italic). Text: **Instrument
  Sans**. Both are self-hosted from `assets/fonts/` under the SIL Open Font
  License; the license files sit beside the WOFF2 files.
- Light palette: paper `#f5f1e9`, ink `#1d1d1b`, deep green accent `#2f4a3b`,
  ochre `#a16a3c`. Dark palette: `#12130f` ground, `#eeeae0` ink, sage accent.
- Theme preference is stored in `localStorage` under `theme`; without one the
  page follows `prefers-color-scheme`.
- Accessibility basics: semantic landmarks, skip link, visible focus styles,
  reduced-motion handling, labelled controls, and a proper 404 page.
- All external links open in a new tab with `rel="noopener noreferrer"`.

## Deployment

The generated files belong at the repository root, which is what GitHub Pages
serves for `https://rongshisong.github.io/`. `_config.yml` excludes
`data/`, `scripts/`, `sources/`, `templates/`, `README.md` and the local prompt
record from Jekyll output, so development files are not published.

The repository keeps its original `.github/workflows/jekyll-gh-pages.yml`. It
is harmless when Pages is set to serve from the branch, and it can build and
deploy the site when Pages is set to GitHub Actions.

After building and reviewing locally:

```bash
git add .
git commit -m "Rebuild personal academic website"
git push origin main
```

## Provenance

Snapshot data and source URLs are documented in
[`sources/README.md`](sources/README.md). The site is assembled from public
profile information (ORCID, Google Scholar, OpenAlex, SciProfiles, public
GitHub repositories and the Google Scholar portrait). Raw snapshots remain in
`sources/` for auditability. `sources/preview/` is intentionally ignored by
Git; it holds local QA screenshots and an iframe-based responsive preview
harness.

## Credits and licenses

- Fonts: Newsreader and Instrument Sans, SIL Open Font License 1.1 (license
  files in `assets/fonts/`).
- Portrait: public Google Scholar profile photo, retained locally in
  `sources/` and used at the owner's direction.
- Structured data: ORCID, OpenAlex, Google Scholar, Crossref and GitHub as
  documented in `sources/README.md`.

## 中文维护速查

- 本地预览：`python -m http.server 8000 --bind 127.0.0.1`，打开
  `http://127.0.0.1:8000/`。
- 修改简介、职位、研究方向、链接、指标、时间线：编辑 `data/profile.json`，
  然后运行 `python scripts/build_site.py`。
- 修改首页“Selected work”：编辑 `data/curation.json` 中的 DOI 列表，再构建。
- 更新论文：替换 `sources/` 中的公开资料快照，运行
  `python scripts/compile_publications.py`，检查输出后运行
  `python scripts/build_site.py`。快照说明见 `sources/README.md`。
- 重新生成分享图和 favicon：`python scripts/make_images.py`（需要 Pillow）。
- 网站为纯静态输出；发布时提交并推送到 `main`，GitHub Pages 会自动更新。
  切勿提交 `sources/preview/`、`.edge-profile*` 或 `prompt-log.txt`。
- 联系邮箱与通信地址按站点设置有意不公开。

