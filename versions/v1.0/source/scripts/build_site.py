#!/usr/bin/env python3
"""Build the static site from the structured files in data/.

The generated pages live at the repository root so GitHub Pages can publish
them directly.  Run this script after editing data/profile.json,
data/publications.json, or data/curation.json.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import re
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
TEMPLATE_DIR = ROOT / "templates"
SITE_URL = "https://rongshisong.github.io"

TOKEN_RE = re.compile(r"\{\{([A-Z0-9_]+)\}\}")
CJK_RE = re.compile(r"[\u3400-\u9fff]")

TYPE_LABELS = {
    "article": "Article",
    "meta-analysis": "Meta-analysis",
    "review": "Review",
    "book-chapter": "Book chapter",
    "journal-article": "Article",
}
ROLE_LABELS = {
    "first": "First author",
    "last": "Last author",
    "sole": "Sole author",
}


def esc(value: Any) -> str:
    return html.escape(str(value), quote=True)


def load_json(name: str) -> dict[str, Any]:
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


def load_template(name: str) -> str:
    return (TEMPLATE_DIR / name).read_text(encoding="utf-8")


def render(template: str, tokens: dict[str, Any], *, source: str = "") -> str:
    missing: set[str] = set()

    def replace(match: re.Match[str]) -> str:
        key = match.group(1)
        if key not in tokens:
            missing.add(key)
            return ""
        return str(tokens[key])

    output = TOKEN_RE.sub(replace, template)
    if missing:
        label = f" in {source}" if source else ""
        raise KeyError(f"Missing template token(s){label}: {', '.join(sorted(missing))}")
    return output


def arrow_icon(size: int = 14) -> str:
    return (
        f'<svg class="icon-arrow" width="{size}" height="{size}" viewBox="0 0 24 24" '
        'aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" '
        'stroke-linecap="round" stroke-linejoin="round"><path d="M7 17 17 7"/>'
        '<path d="M8 7h9v9"/></svg>'
    )


def is_cjk(text: str) -> bool:
    return bool(CJK_RE.search(text or ""))


def type_label(value: str) -> str:
    if value in TYPE_LABELS:
        return TYPE_LABELS[value]
    return str(value or "Article").replace("-", " ").replace("_", " ").capitalize()


def pub_url(pub: dict[str, Any]) -> str | None:
    doi = (pub.get("doi") or "").strip()
    if doi:
        return f"https://doi.org/{doi}"
    url = (pub.get("url") or "").strip()
    if url:
        return url
    pmid = (pub.get("pmid") or "").strip()
    if pmid:
        return f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/"
    return None


def author_markup(name: str, is_self: bool) -> str:
    escaped = esc(name)
    if is_self:
        return f'<strong class="pub-self">{escaped}</strong>'
    return escaped


def authors_html(pub: dict[str, Any]) -> str:
    authors = [str(name) for name in (pub.get("authors") or []) if str(name).strip()]
    self_index = pub.get("self_index")

    if not authors:
        return '<p class="pub-authors"><strong class="pub-self">Shi Song Rong</strong></p>'

    if len(authors) == 1:
        inner = author_markup(authors[0], self_index == 0)
    else:
        shown = authors[:3]
        pieces = [
            author_markup(name, isinstance(self_index, int) and index == self_index)
            for index, name in enumerate(shown)
        ]
        inner = ", ".join(pieces)
        if len(authors) > 3:
            inner += ", et al."
        if isinstance(self_index, int) and self_index >= 3 and self_index < len(authors):
            inner += (
                ' <span class="pub-incl">(incl. '
                + author_markup(authors[self_index], True)
                + ")</span>"
            )
    return f'<p class="pub-authors">{inner}</p>'


def title_html(pub: dict[str, Any]) -> str:
    title = str(pub.get("title") or "")
    alt = str(pub.get("title_alt") or "")
    url = pub_url(pub)

    primary_lang = ' lang="zh-Hans"' if is_cjk(title) else ""
    primary = f'<span class="pub-title-text"{primary_lang}>{esc(title)}</span>'
    secondary = ""
    if alt and alt.strip().lower() != title.strip().lower():
        alt_lang = ' lang="zh-Hans"' if is_cjk(alt) else ' lang="en"'
        secondary = f'<span class="pub-title-alt"{alt_lang}>{esc(alt)}</span>'

    content = primary + secondary
    if url:
        content = (
            f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{content}</a>'
        )
    return content


def meta_html(pub: dict[str, Any], *, show_role: bool = False) -> str:
    bits: list[str] = []
    venue = str(pub.get("venue") or "").strip()
    if venue:
        venue_markup = f'<span class="pub-journal">{esc(venue)}</span>'
        if pub.get("venue_alt"):
            venue_markup += (
                f' <span class="pub-journal-alt" lang="zh-Hans">{esc(pub["venue_alt"])}</span>'
            )
        bits.append(venue_markup)

    bits.append(f'<span class="pub-type">{esc(type_label(str(pub.get("type") or "")))}</span>')

    if pub.get("language") == "zh":
        bits.append(
            '<span class="pub-lang" title="Published in a Chinese-language journal">中文</span>'
        )

    if show_role:
        role = ROLE_LABELS.get(str(pub.get("self_position") or ""))
        if role:
            bits.append(f'<span class="pub-role">{role}</span>')

    citations = int(pub.get("citations") or 0)
    if citations > 0:
        source = pub.get("citations_source") or "Google Scholar"
        citation_word = "citation" if citations == 1 else "citations"
        bits.append(
            f'<span class="pub-citations" title="{esc(source)} citations">'
            f"{citations:,} {citation_word}</span>"
        )

    separator = '<span class="pub-sep" aria-hidden="true">·</span>'
    return '<div class="pub-meta">' + separator.join(bits) + "</div>"


def search_text(pub: dict[str, Any]) -> str:
    values: list[str] = [
        str(pub.get("title") or ""),
        str(pub.get("title_alt") or ""),
        " ".join(str(name) for name in (pub.get("authors") or [])),
        str(pub.get("venue") or ""),
        str(pub.get("venue_alt") or ""),
        str(pub.get("year") or ""),
        type_label(str(pub.get("type") or "")),
    ]
    if pub.get("language") == "zh":
        values.append("中文 Chinese")
    return re.sub(r"\s+", " ", " ".join(values)).strip().lower()


def publication_html(pub: dict[str, Any], *, show_role: bool = False) -> str:
    url = pub_url(pub)
    if url:
        trailing = (
            f'<a class="pub-arrow" href="{esc(url)}" target="_blank" '
            'rel="noopener noreferrer" aria-label="Open publication in a new tab">'
            f"{arrow_icon(15)}</a>"
        )
    else:
        trailing = '<span class="pub-arrow pub-arrow--empty" aria-hidden="true"></span>'

    return (
        f'<article class="pub" data-pub-item data-year="{esc(pub.get("year", ""))}" '
        f'data-citations="{int(pub.get("citations") or 0)}" '
        f'data-search="{esc(search_text(pub))}">\n'
        f'  <p class="pub-year">{esc(pub.get("year", ""))}</p>\n'
        '  <div class="pub-main">\n'
        f'    <h3 class="pub-title">{title_html(pub)}</h3>\n'
        f"    {authors_html(pub)}\n"
        f"    {meta_html(pub, show_role=show_role)}\n"
        "  </div>\n"
        f"  {trailing}\n"
        "</article>"
    )


def human_count(value: int) -> str:
    return f"{value:,}"


def main() -> None:
    profile = load_json("profile.json")
    publication_data = load_json("publications.json")
    curation = load_json("curation.json")

    identity = profile["identity"]
    site = profile["site"]
    hero = profile["hero"]
    about = profile["about"]
    research = profile["research"]
    publications = profile["publications"]
    publications_page = profile["publications_page"]
    background = profile["background"]
    code = profile["code"]
    footer = profile["footer"]
    links = profile["links"]
    link_by_key = {link["key"]: link for link in links}

    international = publication_data["international"]
    chinese = publication_data["chinese"]
    all_publications = international + chinese
    by_doi = {
        str(pub.get("doi") or "").lower(): pub
        for pub in all_publications
        if pub.get("doi")
    }
    selected: list[dict[str, Any]] = []
    missing_selected: list[str] = []
    for doi in curation["selected"]:
        item = by_doi.get(str(doi).lower())
        if item is None:
            missing_selected.append(str(doi))
        else:
            selected.append(item)
    if missing_selected:
        raise SystemExit(
            "curation.json references DOI(s) missing from publications.json: "
            + ", ".join(missing_selected)
        )

    total = len(all_publications)
    chinese_count = len(chinese)
    book_chapters = sum(1 for pub in all_publications if pub.get("type") == "book-chapter")
    international_count = len(international)
    years = sorted({int(pub["year"]) for pub in all_publications if pub.get("year")})
    year_span = f"{years[0]}–{years[-1]}"
    sorted_publications = sorted(
        all_publications,
        key=lambda pub: (
            -int(pub.get("year") or 0),
            -int(pub.get("citations") or 0),
            str(pub.get("title") or "").lower(),
        ),
    )

    today = dt.date.today()
    copyright_year = today.year
    og_image = f"{SITE_URL.rstrip('/')}/{site['og_image'].lstrip('/')}"
    og_image_alt = (
        "Shi Song Rong — Research Scientist, Ocular Genomics Institute, "
        "Mass Eye and Ear and Harvard Medical School"
    )

    # JSON-LD: keep the person description factual and free of private contact data.
    person_ld: dict[str, Any] = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": identity["name"],
        "alternateName": identity.get("alternate_names", []),
        "honorificSuffix": identity.get("credentials", ""),
        "jobTitle": identity.get("job_title", ""),
        "description": site["description"],
        "url": f"{SITE_URL.rstrip('/')}/",
        "image": f"{SITE_URL.rstrip('/')}/{hero['portrait'].lstrip('/')}",
        "affiliation": [
            {"@type": "Organization", "name": affiliation}
            for affiliation in identity.get("affiliations", [])
        ],
        "alumniOf": [
            {"@type": "Organization", "name": organization}
            for organization in identity.get("alumni_of", [])
        ],
        "knowsAbout": identity.get("knows_about", []),
        "sameAs": [link["url"] for link in links],
        "identifier": {
            "@type": "PropertyValue",
            "propertyID": "ORCID",
            "value": "https://orcid.org/0000-0001-8352-6363",
        },
    }
    json_ld = (
        json.dumps(person_ld, ensure_ascii=False, indent=2).replace("</", "<\\/")
    )

    def footer_profile_links() -> str:
        lines = []
        for link in links:
            lines.append(
                '              <li><a href="'
                + esc(link["url"])
                + '" target="_blank" rel="me noopener noreferrer">'
                + esc(link["label"])
                + '<span class="ext-arrow" aria-hidden="true">↗</span></a></li>'
            )
        return "\n".join(lines)

    def base_page(
        *,
        output_path: str,
        title: str,
        description: str,
        canonical: str,
        page: str,
        body_class: str,
        home: str,
        publications_href: str,
        publications_current: str,
        main_html: str,
        robots: str = "index, follow, max-image-preview:large",
        og_type: str = "website",
    ) -> None:
        tokens: dict[str, Any] = {
            "LANG": esc(site.get("language", "en")),
            "TITLE": esc(title),
            "DESCRIPTION": esc(description),
            "ROBOTS": esc(robots),
            "CANONICAL": esc(canonical),
            "OG_TYPE": esc(og_type),
            "OG_IMAGE": esc(og_image),
            "OG_IMAGE_ALT": esc(og_image_alt),
            "THEME_COLOR": esc(site.get("theme_color", "#f5f1e9")),
            "HOME": home,
            "PUBLICATIONS_HREF": publications_href,
            "PUBLICATIONS_CURRENT": publications_current,
            "JSON_LD": json_ld,
            "MAIN": main_html,
            "BODY_CLASS": body_class,
            "PAGE": page,
            "FOOTER_TAGLINE": esc(footer["tagline"]),
            "FOOTER_PROFILE_LINKS": footer_profile_links(),
            "LAST_UPDATED": esc(site["last_updated"]),
            "FOOTER_COLOPHON": esc(footer["colophon"]),
            "COPYRIGHT_YEAR": copyright_year,
        }
        base = load_template("base.html")
        output = render(base, tokens, source="templates/base.html")
        target = ROOT / output_path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(output, encoding="utf-8", newline="\n")

    # ------------------------------------------------------------------ home
    hero_roles = "\n".join(
        f'        <span class="hero-role">{esc(role)}</span>' for role in hero["roles"]
    )
    actions = [
        '<a class="btn btn-primary" href="#publications">Selected publications '
        '<span class="btn-arrow" aria-hidden="true">↓</span></a>'
    ]
    for key in ("scholar", "orcid"):
        link = link_by_key.get(key)
        if link:
            actions.append(
                f'<a class="text-link" href="{esc(link["url"])}" target="_blank" '
                'rel="me noopener noreferrer">'
                f'{esc(link["label"])} {arrow_icon(14)}</a>'
            )
    hero_actions = "\n        ".join(actions)

    metric_items = list(profile["metrics"]["items"]) + [
        {"label": "Publications", "value": human_count(total)}
    ]
    metrics_html = "\n      ".join(
        '<div class="metric">'
        f'<span class="metric-value">{esc(item["value"])}</span>'
        f'<span class="metric-label">{esc(item["label"])}</span>'
        "</div>"
        for item in metric_items
    )
    metrics_note = (
        f'{profile["metrics"]["source"]} metrics, {profile["metrics"]["as_of"]}. '
        f"{total} publications, including {chinese_count} articles in "
        f"Chinese-language journals and {book_chapters} book chapters."
    )

    about_paragraphs = "\n        ".join(
        f"<p>{esc(paragraph)}</p>" for paragraph in about["paragraphs"]
    )
    about_keywords = "\n          ".join(
        f"<li>{esc(keyword)}</li>" for keyword in about["keywords"]
    )

    theme_markup = []
    for index, theme in enumerate(research["themes"], start=1):
        keywords = "\n            ".join(
            f"<li>{esc(keyword)}</li>" for keyword in theme["keywords"]
        )
        theme_markup.append(
            '<article class="theme">\n'
            f'          <p class="theme-index">{index:02d}</p>\n'
            f'          <h3 class="theme-title">{esc(theme["title"])}</h3>\n'
            f'          <p class="theme-text">{esc(theme["text"])}</p>\n'
            '          <ul class="keywords keywords--theme">\n'
            f"            {keywords}\n"
            "          </ul>\n"
            "        </article>"
        )
    research_themes = "\n        ".join(theme_markup)

    selected_markup = "\n        ".join(
        "        " + publication_html(pub, show_role=True) for pub in selected
    )

    def timeline_items(items: list[dict[str, Any]]) -> str:
        rendered = []
        for item in items:
            is_current = str(item.get("end") or "").strip().lower() == "present"
            classes = "timeline-item is-current" if is_current else "timeline-item"
            end = str(item.get("end") or "").strip()
            start = str(item.get("start") or "").strip()
            time_label = f"{start}–{end}" if end else start
            rendered.append(
                f'<li class="{classes}">'
                f'<p class="timeline-time">{esc(time_label)}</p>'
                '<div class="timeline-body">'
                f'<h4 class="timeline-role">{esc(item["role"])}</h4>'
                f'<p class="timeline-org">{esc(item["org"])}</p>'
                "</div></li>"
            )
        return "\n          ".join(rendered)

    appointments_html = timeline_items(background["appointments"])
    education_html = timeline_items(background["education"])

    code_cards = []
    for project in code["projects"]:
        note = project.get("note") or ""
        language = project.get("language") or ""
        meta_bits = []
        if language:
            meta_bits.append(f'<span class="code-lang">{esc(language)}</span>')
        if note:
            meta_bits.append(f"<span>{esc(note)}</span>")
        meta = '<span class="pub-sep" aria-hidden="true">·</span>'.join(meta_bits)
        code_cards.append(
            '<article class="code-card">\n'
            '          <div class="code-main">\n'
            f'            <p class="code-meta">{meta}</p>\n'
            '            <h3 class="code-name">'
            f'<a href="{esc(project["url"])}" target="_blank" rel="noopener noreferrer">'
            f'{esc(project["name"])}</a></h3>\n'
            f'            <p class="code-desc">{esc(project["description"])}</p>\n'
            "          </div>\n"
            f'          <a class="code-link" href="{esc(project["url"])}" target="_blank" '
            'rel="noopener noreferrer">View on GitHub '
            f"{arrow_icon(14)}</a>\n"
            "        </article>"
        )
    code_html = "\n        ".join(code_cards)

    home_tokens: dict[str, Any] = {
        "HOME": "./",
        "HERO_EYEBROW": esc(hero["eyebrow"]),
        "HERO_FIRST_NAME": esc(identity["first_name"]),
        "HERO_LAST_NAME": esc(identity["last_name"]),
        "HERO_STATEMENT": esc(hero["statement"]),
        "HERO_ROLES": hero_roles,
        "HERO_ACTIONS": hero_actions,
        "PORTRAIT_SRC": "./" + esc(hero["portrait"]),
        "PORTRAIT_ALT": esc(hero["portrait_alt"]),
        "PORTRAIT_CAPTION": esc(hero["portrait_caption"]),
        "METRICS_ITEMS": metrics_html,
        "METRICS_NOTE": esc(metrics_note),
        "ABOUT_LABEL": esc(about["label"]),
        "ABOUT_HEADING": esc(about["heading"]),
        "ABOUT_PARAGRAPHS": about_paragraphs,
        "ABOUT_KEYWORDS": about_keywords,
        "RESEARCH_LABEL": esc(research["label"]),
        "RESEARCH_HEADING": esc(research["heading"]),
        "RESEARCH_INTRO": esc(research["intro"]),
        "RESEARCH_THEMES": research_themes,
        "PUBLICATIONS_LABEL": esc(publications["label"]),
        "PUBLICATIONS_HEADING": esc(publications["heading"]),
        "PUBLICATIONS_INTRO": esc(publications["intro"]),
        "PUBLICATIONS_NOTE": esc(publications["note"]),
        "SELECTED_PUBLICATIONS": selected_markup,
        "PUBLICATIONS_COUNT": total,
        "BACKGROUND_LABEL": esc(background["label"]),
        "BACKGROUND_HEADING": esc(background["heading"]),
        "BACKGROUND_INTRO": esc(background["intro"]),
        "BACKGROUND_APPOINTMENTS": appointments_html,
        "BACKGROUND_EDUCATION": education_html,
        "CODE_LABEL": esc(code["label"]),
        "CODE_HEADING": esc(code["heading"]),
        "CODE_INTRO": esc(code["intro"]),
        "CODE_CARDS": code_html,
    }
    home_main = render(load_template("home.html"), home_tokens, source="templates/home.html")
    base_page(
        output_path="index.html",
        title=site["title"],
        description=site["description"],
        canonical=f"{SITE_URL.rstrip('/')}/",
        page="home",
        body_class="page-home",
        home="./",
        publications_href="publications/",
        publications_current="",
        main_html=home_main,
    )

    # ----------------------------------------------------------- publications
    all_markup = "\n        ".join(
        "        " + publication_html(pub, show_role=False) for pub in sorted_publications
    )
    publications_tokens: dict[str, Any] = {
        "PUBLICATIONS_PAGE_LABEL": esc(publications_page["label"]),
        "PUBLICATIONS_PAGE_HEADING": esc(publications_page["heading"]),
        "PUBLICATIONS_PAGE_INTRO": esc(publications_page["intro"]),
        "PUBLICATIONS_TOTAL": total,
        "PUBLICATIONS_SPAN": esc(year_span),
        "ALL_PUBLICATIONS": all_markup,
        "PUBLICATIONS_PAGE_NOTE": esc(publications_page["note"]),
    }
    publications_main = render(
        load_template("publications.html"),
        publications_tokens,
        source="templates/publications.html",
    )
    base_page(
        output_path="publications/index.html",
        title=f"Publications — {identity['name']}",
        description=(
            f"A complete record of publications by {identity['name']}, {identity['credentials']} — "
            "glaucoma genetics, ocular genomics, inherited eye disease, and translational ophthalmology."
        ),
        canonical=f"{SITE_URL.rstrip('/')}/publications/",
        page="publications",
        body_class="page-publications",
        home="../",
        publications_href="./",
        publications_current=' aria-current="page"',
        main_html=publications_main,
    )

    # ---------------------------------------------------------------- 404
    not_found_main = render(
        load_template("404.html"), {"HOME": "./"}, source="templates/404.html"
    )
    base_page(
        output_path="404.html",
        title=f"Page not found — {identity['name']}",
        description="The requested page could not be found.",
        canonical=f"{SITE_URL.rstrip('/')}/404.html",
        page="404",
        body_class="page-404",
        home="./",
        publications_href="publications/",
        publications_current="",
        main_html=not_found_main,
        robots="noindex, follow",
    )

    # -------------------------------------------------------- sitemap etc.
    lastmod = today.isoformat()
    sitemap = (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        "  <url>\n"
        f"    <loc>{esc(SITE_URL.rstrip('/'))}/</loc>\n"
        f"    <lastmod>{lastmod}</lastmod>\n"
        "  </url>\n"
        "  <url>\n"
        f"    <loc>{esc(SITE_URL.rstrip('/'))}/publications/</loc>\n"
        f"    <lastmod>{lastmod}</lastmod>\n"
        "  </url>\n"
        "</urlset>\n"
    )
    (ROOT / "sitemap.xml").write_text(sitemap, encoding="utf-8", newline="\n")
    robots = (
        "User-agent: *\n"
        "Allow: /\n"
        f"Sitemap: {SITE_URL.rstrip('/')}/sitemap.xml\n"
    )
    (ROOT / "robots.txt").write_text(robots, encoding="utf-8", newline="\n")

    print(
        f"Built site: {total} publications ({international_count} international, "
        f"{chinese_count} Chinese-language, {book_chapters} book chapters)."
    )
    print("Files: index.html, publications/index.html, 404.html, sitemap.xml, robots.txt")
    print(f"Selected publications: {len(selected)}")


if __name__ == "__main__":
    main()
