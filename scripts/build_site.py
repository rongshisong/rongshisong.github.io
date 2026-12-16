#!/usr/bin/env python3
"""Build the static v2 site from the structured files in data/.

The site is generated twice from the same data and templates:

* at the repository root, where GitHub Pages publishes the current site;
* at versions/v<site version>/, a self-contained snapshot that keeps the
  current design, content and source together for future reference.

Run this script after editing data/profile.json, data/directions.json,
data/publication_annotations.json, data/publications.json,
data/curation.json, data/wellness.json, data/version.json, templates/,
assets/ or scripts/make_images.py.
"""

from __future__ import annotations

import datetime as dt
import html
import json
import re
import shutil
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
TEMPLATE_DIR = ROOT / "templates"
ASSETS_DIR = ROOT / "assets"
VERSIONS_DIR = ROOT / "versions"
SITE_URL = "https://rongshisong.github.io"

TOKEN_RE = re.compile(r"\{\{([A-Z0-9_]+)\}\}")
CJK_RE = re.compile(r"[\u3400-\u9fff]")
NUM_RE = re.compile(r"[^0-9]")

TYPE_LABELS = {
    "article": "Article",
    "meta-analysis": "Meta-analysis",
    "review": "Review",
    "book-chapter": "Book chapter",
    "journal-article": "Article",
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
        raise KeyError(
            f"Missing template token(s){label}: {', '.join(sorted(missing))}"
        )
    return output


def arrow_icon(size: int = 14) -> str:
    return (
        f'<svg class="icon-arrow" width="{size}" height="{size}" viewBox="0 0 24 24" '
        'aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" '
        'stroke-linecap="round" stroke-linejoin="round"><path d="M7 17 17 7"/>'
        "<path d=\"M8 7h9v9\"/></svg>"
    )


def arrow_right_icon(size: int = 16) -> str:
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" aria-hidden="true" '
        'fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" '
        'stroke-linejoin="round"><path d="M5 12h14"/><path d="m13 6 6 6-6 6"/></svg>'
    )


def icon_svg(name: str) -> str:
    path = ASSETS_DIR / "img" / "art" / "icons" / f"{name}.svg"
    if not path.exists():
        return ""
    return path.read_text(encoding="utf-8").strip()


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


def human_count(value: int) -> str:
    return f"{value:,}"


def numbered(n: int) -> str:
    return f"{n:02d}"


def main() -> None:
    profile = load_json("profile.json")
    publication_data = load_json("publications.json")
    annotations = load_json("publication_annotations.json")
    directions_data = load_json("directions.json")
    wellness = load_json("wellness.json")
    versions_data = load_json("version.json")
    curation = load_json("curation.json")

    identity = profile["identity"]
    site = profile["site"]
    hero = profile["hero"]
    about = profile["about"]
    home = profile["home"]
    publications_page = profile["publications_page"]
    research_page = profile["research_page"]
    background = profile["background"]
    code = profile["code"]
    footer = profile["footer"]
    links = profile["links"]
    navigation = profile["navigation"]
    role_defs = {role["key"]: role for role in publications_page["roles"]}
    role_order = [role["key"] for role in publications_page["roles"]]

    direction_items = directions_data["items"]
    direction_by_key = {item["key"]: item for item in direction_items}

    international = publication_data["international"]
    chinese = publication_data["chinese"]
    all_publications = international + chinese
    by_doi = {
        str(pub.get("doi") or "").lower(): pub
        for pub in all_publications
        if pub.get("doi")
    }
    by_id = {str(pub.get("id") or ""): pub for pub in all_publications}
    ann_items = annotations["items"]
    ann_by_id = {str(item.get("id") or ""): item for item in ann_items}

    # ------------------------------------------------------------- validation
    errors: list[str] = []
    missing_annotations = sorted(set(by_id) - set(ann_by_id))
    extra_annotations = sorted(set(ann_by_id) - set(by_id))
    if missing_annotations:
        errors.append("publications without annotations: " + ", ".join(missing_annotations))
    if extra_annotations:
        errors.append("annotations without publications: " + ", ".join(extra_annotations))
    for item in ann_items:
        if item.get("direction") not in direction_by_key:
            errors.append(f"unknown direction for {item.get('id')}: {item.get('direction')}")
        for role in item.get("roles") or []:
            if role not in role_defs:
                errors.append(f"unknown role for {item.get('id')}: {role}")
        if not item.get("roles"):
            errors.append(f"missing author role for {item.get('id')}")
        if not isinstance(item.get("byline_position"), int) or not isinstance(
            item.get("byline_total"), int
        ):
            errors.append(f"missing byline positions for {item.get('id')}")
    direction_counts = {key: 0 for key in direction_by_key}
    for item in ann_items:
        direction = item.get("direction")
        if direction in direction_counts:
            direction_counts[direction] += 1
    if sum(direction_counts.values()) != len(all_publications):
        errors.append("direction counts do not add up to the publication total")

    for item in direction_items:
        for doi in item.get("featured", []):
            if str(doi).lower() not in by_doi:
                errors.append(f"featured publication missing: {doi}")
    for section in wellness["sections"]:
        for doi in section.get("research", []):
            if str(doi).lower() not in by_doi:
                errors.append(f"wellness reference missing: {doi}")

    selected: list[dict[str, Any]] = []
    missing_selected: list[str] = []
    for doi in curation.get("home_selected", []):
        pub = by_doi.get(str(doi).lower())
        if pub is None:
            missing_selected.append(str(doi))
        else:
            selected.append(pub)
    if missing_selected:
        errors.append("home_selected references missing publications: " + ", ".join(missing_selected))
    if errors:
        raise SystemExit("\n".join("ERROR: " + message for message in errors))

    home_limit = curation.get("home_limit")
    if isinstance(home_limit, int) and home_limit > 0:
        selected = selected[:home_limit]
    elif home_limit is not None:
        raise SystemExit("ERROR: curation.json home_limit must be a positive integer")

    # --------------------------------------------------------------- helpers
    self_name = identity["name"]

    def relative(path: str, home_prefix: str) -> str:
        return home_prefix + str(path).lstrip("/")

    def author_markup(name: str, is_self: bool) -> str:
        escaped = esc(name)
        if is_self:
            return f'<strong class="pub-self">{escaped}</strong>'
        return escaped

    def authors_html(pub: dict[str, Any]) -> str:
        authors = [str(name) for name in (pub.get("authors") or []) if str(name).strip()]
        self_index = pub.get("self_index")
        if not authors:
            return (
                '<p class="pub-authors"><strong class="pub-self">'
                f"{esc(self_name)}</strong></p>"
            )
        if len(authors) == 1:
            inner = author_markup(authors[0], self_index == 0)
        else:
            shown = authors[:3]
            inner = ", ".join(
                author_markup(name, isinstance(self_index, int) and index == self_index)
                for index, name in enumerate(shown)
            )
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
        if pub.get("language") == "zh" and title and alt and is_cjk(title) and not is_cjk(alt):
            title, alt = alt, title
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
                f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">'
                f"{content}</a>"
            )
        return content

    def role_badge(role_key: str) -> str:
        role = role_defs.get(role_key)
        if role is None:
            return ""
        slug = role_key.replace("_", "-")
        return (
            f'<span class="role-badge role-badge--{slug}" data-role="{esc(role_key)}">'
            f'{esc(role["label"])}</span>'
        )

    def pub_roles_html(pub: dict[str, Any], *, compact: bool = False) -> str:
        annotation = ann_by_id[str(pub["id"])]
        badges = "".join(
            role_badge(role) for role in role_order if role in (annotation.get("roles") or [])
        )
        position = annotation.get("byline_position")
        total = annotation.get("byline_total")
        byline = (
            f'<span class="pub-byline">Byline {position} of {total}</span>'
            if isinstance(position, int) and isinstance(total, int)
            else ""
        )
        classes = "pub-roles" + (" pub-roles--mini" if compact else "")
        return f'<div class="{classes}">{badges}{byline}</div>'

    def direction_tag(direction_key: str) -> str:
        direction = direction_by_key.get(direction_key)
        if direction is None:
            return ""
        return (
            f'<span class="pub-direction pub-direction--{esc(direction_key)}">'
            f'<span class="direction-dot" aria-hidden="true"></span>'
            f'{esc(direction["short_label"])}</span>'
        )

    def meta_html(pub: dict[str, Any]) -> str:
        annotation = ann_by_id[str(pub["id"])]
        bits: list[str] = [direction_tag(annotation["direction"])]
        venue = str(pub.get("venue") or "").strip()
        if venue:
            venue_markup = f'<span class="pub-journal">{esc(venue)}</span>'
            if pub.get("venue_alt"):
                venue_markup += (
                    ' <span class="pub-journal-alt" lang="zh-Hans">'
                    f'{esc(pub["venue_alt"])}</span>'
                )
            bits.append(venue_markup)
        bits.append(
            f'<span class="pub-type">{esc(type_label(str(pub.get("type") or "")))}</span>'
        )
        if pub.get("language") == "zh":
            bits.append(
                '<span class="pub-lang" title="Published in a Chinese-language journal">Chinese</span>'
            )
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
        annotation = ann_by_id[str(pub["id"])]
        direction = direction_by_key[annotation["direction"]]
        values: list[str] = [
            str(pub.get("title") or ""),
            str(pub.get("title_alt") or ""),
            " ".join(str(name) for name in (pub.get("authors") or [])),
            str(pub.get("venue") or ""),
            str(pub.get("venue_alt") or ""),
            str(pub.get("year") or ""),
            type_label(str(pub.get("type") or "")),
            direction["short_label"],
            direction["title"],
            direction.get("summary", ""),
            " ".join(str(role_defs[r]["label"]) for r in annotation.get("roles") or []),
            f"byline {annotation.get('byline_position')} of {annotation.get('byline_total')}",
        ]
        if pub.get("language") == "zh":
            values.append("Chinese-language journal")
        return re.sub(r"\s+", " ", " ".join(values)).strip().lower()

    def publication_html(pub: dict[str, Any]) -> str:
        url = pub_url(pub)
        annotation = ann_by_id[str(pub["id"])]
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
            f'data-direction="{esc(annotation["direction"])}" '
            f'data-search="{esc(search_text(pub))}">\n'
            f'  <p class="pub-year">{esc(pub.get("year", ""))}</p>\n'
            '  <div class="pub-main">\n'
            f'    <h3 class="pub-title">{title_html(pub)}</h3>\n'
            f"    {authors_html(pub)}\n"
            f"    {pub_roles_html(pub)}\n"
            f"    {meta_html(pub)}\n"
            "  </div>\n"
            f"  {trailing}\n"
            "</article>"
        )

    def featured_pub_html(pub: dict[str, Any]) -> str:
        url = pub_url(pub)
        title = esc(pub.get("title") or "")
        if url:
            title = (
                f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">{title}</a>'
            )
        venue_year = " · ".join(
            part
            for part in (
                str(pub.get("venue") or ""),
                str(pub.get("year") or ""),
            )
            if part
        )
        return (
            '<li class="featured-paper">\n'
            f'  <p class="featured-title">{title}</p>\n'
            '  <div class="featured-bottom">\n'
            f'    <span class="featured-meta">{esc(venue_year)}</span>\n'
            f"    {pub_roles_html(pub, compact=True)}\n"
            "  </div>\n"
            "</li>"
        )

    def metrics_html() -> str:
        items = list(profile["metrics"]["items"]) + [
            {"label": "Publications", "value": str(len(all_publications))}
        ]
        result = []
        for item in items:
            raw = str(item["value"])
            numerical = NUM_RE.sub("", raw) or "0"
            result.append(
                '<div class="metric">'
                f'<span class="metric-value" data-count="{numerical}">{esc(raw)}</span>'
                f'<span class="metric-label">{esc(item["label"])}</span>'
                "</div>"
            )
        return "\n      ".join(result)

    def metrics_note() -> str:
        return (
            f'{profile["metrics"]["source"]} metrics, {profile["metrics"]["as_of"]}. '
            f"{human_count(len(all_publications))} publications, including "
            f"{len(chinese)} articles in Chinese-language journals and "
            f"{sum(1 for p in all_publications if p.get('type') == 'book-chapter')} book chapters."
        )

    def pillar_html(pillar: dict[str, Any]) -> str:
        return (
            '<article class="pillar" data-glow>\n'
            f'  <span class="pillar-icon" aria-hidden="true">{icon_svg(pillar.get("icon", ""))}</span>\n'
            '  <div class="pillar-copy">\n'
            f'    <p class="pillar-label">{esc(pillar["label"])}</p>\n'
            f'    <h3 class="pillar-title">{esc(pillar["title"])}</h3>\n'
            f'    <p class="pillar-text">{esc(pillar["text"])}</p>\n'
            "  </div>\n"
            "</article>"
        )

    def direction_card_html(direction: dict[str, Any], home_prefix: str) -> str:
        count = direction_counts[direction["key"]]
        href = f'{home_prefix}research/#{direction["key"]}'
        return (
            f'<a class="direction-card direction-card--{esc(direction["key"])}" '
            f'href="{esc(href)}" data-glow>\n'
            '  <div class="direction-card-top">\n'
            f'    <span class="direction-number">{esc(direction["number"])}</span>\n'
            f'    <span class="direction-short">{esc(direction["short_label"])}</span>\n'
            "  </div>\n"
            f'  <h3 class="direction-card-title">{esc(direction["title"])}</h3>\n'
            f'  <p class="direction-summary">{esc(direction["summary"])}</p>\n'
            '  <div class="direction-card-foot">\n'
            f'    <span>{count} publications</span>\n'
            f'    <span class="direction-card-arrow" aria-hidden="true">{arrow_right_icon(18)}</span>\n'
            "  </div>\n"
            "</a>"
        )

    def pipeline_html() -> str:
        return "\n".join(
            '<article class="pipeline-step">\n'
            f'  <span class="pipeline-number">{esc(step["number"])}</span>\n'
            f'  <h3 class="pipeline-title">{esc(step["title"])}</h3>\n'
            f'  <p class="pipeline-subtitle">{esc(step["subtitle"])}</p>\n'
            f'  <p class="pipeline-text">{esc(step["text"])}</p>\n'
            "</article>"
            for step in research_page["pipeline"]
        )

    def direction_blocks_html() -> str:
        blocks = []
        for direction in direction_items:
            key = direction["key"]
            count = direction_counts[key]
            paragraphs = "".join(
                f"<p>{esc(paragraph)}</p>" for paragraph in direction["explanation"]
            )
            questions = "".join(
                f"<li>{esc(question)}</li>" for question in direction["questions"]
            )
            keywords = "".join(
                f"<li>{esc(keyword)}</li>" for keyword in direction["keywords"]
            )
            featured = "".join(
                featured_pub_html(by_doi[str(doi).lower()])
                for doi in direction["featured"]
            )
            blocks.append(
                f'<section class="direction-block direction-block--{esc(key)}" '
                f'id="{esc(key)}" aria-labelledby="direction-{esc(key)}-title" data-glow>\n'
                '  <div class="direction-head">\n'
                '    <p class="direction-kicker">'
                f'<span class="direction-index">{esc(direction["number"])}</span>'
                f'{esc(direction["short_label"])}</p>\n'
                f'    <p class="direction-count">{count} publications</p>\n'
                "  </div>\n"
                '  <div class="direction-intro">\n'
                f'    <h2 class="direction-title" id="direction-{esc(key)}-title">'
                f'{esc(direction["title"])}</h2>\n'
                f'    <p class="direction-subtitle">{esc(direction["subtitle"])}</p>\n'
                "  </div>\n"
                '  <div class="direction-body">\n'
                f'    <div class="prose">{paragraphs}</div>\n'
                '    <aside class="direction-aside">\n'
                '      <p class="direction-side-label">Questions I keep asking</p>\n'
                f'      <ul class="direction-questions">{questions}</ul>\n'
                '      <ul class="keywords keywords--direction">' + keywords + "</ul>\n"
                "    </aside>\n"
                "  </div>\n"
                '  <div class="direction-featured">\n'
                '    <p class="featured-label">Selected papers</p>\n'
                f'    <ul class="featured-list">{featured}</ul>\n'
                "  </div>\n"
                '  <div class="direction-actions">\n'
                f'    <a class="link-arrow" href="../publications/?direction={esc(key)}">'
                f'Browse all {count} papers {arrow_right_icon(16)}</a>\n'
                "  </div>\n"
                "</section>"
            )
        return "\n".join(blocks)

    def methods_html() -> str:
        icons = ["lens", "spark", "eye", "bridge", "care"]
        cards = []
        for index, method in enumerate(research_page["methods"]):
            icon = icons[index % len(icons)]
            cards.append(
                '<article class="method-card" data-glow>\n'
                f'  <span class="method-icon" aria-hidden="true">{icon_svg(icon)}</span>\n'
                f'  <span class="method-number">{index + 1:02d}</span>\n'
                f'  <h3 class="method-title">{esc(method["title"])}</h3>\n'
                f'  <p class="method-text">{esc(method["text"])}</p>\n'
                "</article>"
            )
        return "\n".join(cards)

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

    def code_cards_html() -> str:
        cards = []
        for project in code["projects"]:
            meta_bits = []
            if project.get("language"):
                meta_bits.append(f'<span class="code-lang">{esc(project["language"])}</span>')
            if project.get("note"):
                meta_bits.append(f"<span>{esc(project['note'])}</span>")
            meta = '<span class="pub-sep" aria-hidden="true">·</span>'.join(meta_bits)
            cards.append(
                '<article class="code-card">\n'
                '  <div class="code-main">\n'
                f'    <p class="code-meta">{meta}</p>\n'
                '    <h3 class="code-name">'
                f'<a href="{esc(project["url"])}" target="_blank" rel="noopener noreferrer">'
                f'{esc(project["name"])}</a></h3>\n'
                f'    <p class="code-desc">{esc(project["description"])}</p>\n'
                "  </div>\n"
                f'  <a class="code-link" href="{esc(project["url"])}" target="_blank" '
                'rel="noopener noreferrer">View on GitHub ' + arrow_icon(14) + "</a>\n"
                "</article>"
            )
        return "\n".join(cards)

    # ---------------------------------------------------------- wellness HTML
    def wellness_research_links(dois: list[str]) -> str:
        if not dois:
            return ""
        rows = []
        for doi in dois:
            pub = by_doi[str(doi).lower()]
            url = pub_url(pub) or f"https://doi.org/{doi}"
            venue_year = " · ".join(
                part
                for part in (str(pub.get("venue") or ""), str(pub.get("year") or ""))
                if part
            )
            rows.append(
                '<li class="mini-pub">'
                f'<a href="{esc(url)}" target="_blank" rel="noopener noreferrer">'
                f'{esc(pub.get("title") or "")}</a>'
                f'<span class="mini-meta">{esc(venue_year)}</span>'
                f"{pub_roles_html(pub, compact=True)}"
                "</li>"
            )
        return (
            '<div class="research-links">'
            '<p class="research-links-label">Research behind this</p>'
            f'<ul class="mini-pubs">{"".join(rows)}</ul>'
            "</div>"
        )

    def wellness_sections_html() -> str:
        output = []
        for index, section in enumerate(wellness["sections"]):
            paragraphs = "".join(
                f"<p>{esc(paragraph)}</p>" for paragraph in section["paragraphs"]
            )
            takeaways = "".join(
                '<div class="takeaway">'
                f'<h4>{esc(item["title"])}</h4><p>{esc(item["text"])}</p>'
                "</div>"
                for item in section["takeaways"]
            )
            reversed_class = " is-reversed" if index % 2 else ""
            image = section.get("art")
            image_html = (
                '<figure class="wellness-section-art">'
                f'<img src="{esc(relative(image, "../"))}" alt="{esc(section.get("art_alt", ""))}" '
                'width="760" height="560" loading="lazy">'
                "</figure>"
                if image
                else ""
            )
            output.append(
                f'<section class="section wellness-section reveal" id="{esc(section["key"])}" '
                f'aria-labelledby="wellness-{esc(section["key"])}-title">\n'
                f'  <div class="container wellness-section-grid{reversed_class}">\n'
                f"    {image_html}\n"
                '    <div class="wellness-section-copy">\n'
                '      <p class="section-label">'
                f'<span class="section-num">{esc(section["number"])}</span>'
                f'{esc(section["eyebrow"])}</p>\n'
                f'      <h2 class="section-title" id="wellness-{esc(section["key"])}-title">'
                f'{esc(section["heading"])}</h2>\n'
                f'      <p class="lead">{esc(section["lead"])}</p>\n'
                f'      <div class="prose">{paragraphs}</div>\n'
                f'      <div class="takeaways">{takeaways}</div>\n'
                f"      {wellness_research_links(section.get('research', []))}\n"
                "    </div>\n"
                "  </div>\n"
                "</section>"
            )
        return "\n".join(output)

    def wellness_habits_html() -> str:
        habit_items = "".join(
            '<article class="habit-card">'
            f'<span class="habit-icon" aria-hidden="true">{icon_svg(item.get("icon", ""))}</span>'
            f'<h3 class="habit-title">{esc(item["title"])}</h3>'
            f'<p class="habit-text">{esc(item["text"])}</p>'
            "</article>"
            for item in wellness["habits"]["items"]
        )
        note = wellness["habits"].get("note") or ""
        return (
            '<section class="section wellness-habits reveal" id="habits" '
            'aria-labelledby="habits-title">\n'
            '  <div class="container">\n'
            '    <div class="wellness-heading">\n'
            f'      <p class="section-label">{esc(wellness["habits"]["label"])}</p>\n'
            f'      <h2 class="section-title" id="habits-title">{esc(wellness["habits"]["heading"])}</h2>\n'
            f'      <p class="lead">{esc(wellness["habits"]["intro"])}</p>\n'
            "    </div>\n"
            f'    <div class="habit-grid">{habit_items}</div>\n'
            + (f'    <p class="habit-note">{esc(note)}</p>\n' if note else "")
            + "  </div>\n</section>"
        )

    def wellness_questions_html() -> str:
        q = wellness["questions"]
        items = "".join(
            '<details class="faq-item">'
            '<summary><span class="faq-question">'
            f'{esc(item["question"])}</span>'
            '<span class="faq-icon" aria-hidden="true"></span></summary>'
            f'<div class="faq-answer"><p>{esc(item["answer"])}</p></div>'
            "</details>"
            for item in q["items"]
        )
        return (
            '<section class="section wellness-questions reveal" id="questions" '
            'aria-labelledby="questions-title">\n'
            '  <div class="container">\n'
            '    <div class="wellness-heading">\n'
            f'      <p class="section-label">{esc(q["label"])}</p>\n'
            f'      <h2 class="section-title" id="questions-title">{esc(q["heading"])}</h2>\n'
            f'      <p class="lead">{esc(q["intro"])}</p>\n'
            "    </div>\n"
            f'    <div class="faq-list">{items}</div>\n'
            "  </div>\n</section>"
        )

    def wellness_closing_html() -> str:
        ctas = wellness["ctas"]
        paragraphs = "".join(
            f"<p>{esc(paragraph)}</p>" for paragraph in wellness["closing"]["paragraphs"]
        )
        return (
            '<section class="closing-band closing-band--wellness" '
            'aria-labelledby="wellness-closing-title">\n'
            '  <div class="container closing-inner">\n'
            "    <div>\n"
            '      <p class="eyebrow">For every reader</p>\n'
            f'      <h2 class="closing-title" id="wellness-closing-title">'
            f'{esc(wellness["closing"]["heading"])}</h2>\n'
            f'      <div class="closing-text">{paragraphs}</div>\n'
            "    </div>\n"
            '    <div class="closing-actions">\n'
            f'      <a class="btn btn-primary btn-light" href="../research/">'
            f'{esc(ctas.get("research_label", "Research"))} '
            '<span class="btn-arrow" aria-hidden="true">→</span></a>\n'
            f'      <p class="closing-note">{esc(ctas.get("research_note", ""))}</p>\n'
            f'      <a class="text-link text-link--light" href="../publications/">'
            f'{esc(ctas.get("publications_label", "Read the research"))} '
            f"{arrow_icon(14)}</a>\n"
            f'      <a class="text-link text-link--light" href="../">'
            f'{esc(ctas.get("back_label", "Back to home"))} '
            f"{arrow_icon(14)}</a>\n"
            "    </div>\n"
            "  </div>\n"
            "</section>"
        )

    # ------------------------------------------------------------- navigation
    def header_nav(home_prefix: str, page_key: str) -> str:
        items = []
        for item in navigation:
            href = home_prefix + str(item["href"]).lstrip("/")
            active = ' class="is-current" aria-current="page"' if item["key"] == page_key else ""
            items.append(f'<a href="{esc(href)}"{active}>{esc(item["label"])}</a>')
        return "\n        ".join(items)

    def footer_nav(home_prefix: str) -> str:
        return "\n              ".join(
            f'<li><a href="{esc(home_prefix + str(item["href"]).lstrip("/"))}">'
            f'{esc(item["label"])}</a></li>'
            for item in navigation
        )

    def profile_links() -> str:
        return "\n              ".join(
            f'<li><a href="{esc(link["url"])}" target="_blank" rel="me noopener noreferrer">'
            f'{esc(link["label"])}<span class="ext-arrow" aria-hidden="true">↗</span></a></li>'
            for link in links
        )

    def footer_markup(home_prefix: str) -> dict[str, str]:
        return {
            "FOOTER_NAV": footer_nav(home_prefix),
            "FOOTER_PROFILE_LINKS": profile_links(),
        }

    # --------------------------------------------------------------- base data
    version = str(site.get("version") or "").strip()
    if not version:
        raise SystemExit("ERROR: site.version is required")
    version_meta = next(
        (item for item in versions_data["items"] if str(item.get("version")) == version),
        None,
    )
    if version_meta is None:
        raise SystemExit(f"ERROR: version.json has no entry for {version}")
    version_title = str(version_meta.get("title") or site["title"])
    today = dt.date.today()
    lastmod = today.isoformat()
    copyright_year = today.year
    site_url = SITE_URL.rstrip("/")
    og_image = f'{site_url}/{str(site["og_image"]).lstrip("/")}'
    og_image_alt = (
        f'{identity["name"]} — {hero.get("epigraph", "A pursuer of light and vision")}'
    )

    person_ld: dict[str, Any] = {
        "@context": "https://schema.org",
        "@type": "Person",
        "name": identity["name"],
        "alternateName": identity.get("alternate_names", []),
        "honorificSuffix": identity.get("credentials", ""),
        "jobTitle": identity.get("job_title", ""),
        "description": site["description"],
        "url": f"{site_url}/",
        "image": f'{site_url}/{str(hero.get("portrait", "")).lstrip("/")}',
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
    json_ld = json.dumps(person_ld, ensure_ascii=False, indent=2).replace("</", "<\\/")

    def page_title(text: str) -> str:
        return text if text == site["title"] else f"{text} — {identity['name']}"

    def archive_banner(snapshot: bool) -> str:
        if not snapshot:
            return ""
        return (
            '<div class="archive-banner" role="note"><div class="container">'
            f'<p><strong>Archived snapshot</strong> · Version {esc(version)} of '
            f'{esc(identity["name"])}’s site. Kept for reference. '
            '<a href="/">Return to the current site</a>.</p>'
            "</div></div>"
        )

    # ------------------------------------------------------------- site writer
    def build_site(output_root: Path, *, snapshot: bool) -> None:
        home_prefix = "./"
        output_root.mkdir(parents=True, exist_ok=True)

        def write_page(
            relative_path: str,
            *,
            title: str,
            description: str,
            canonical_path: str,
            page_key: str,
            body_class: str,
            home_prefix: str,
            main_html: str,
            robots: str | None = None,
            og_type: str = "website",
            versions_href: str | None = None,
        ) -> None:
            if snapshot:
                canonical = f"{site_url}/versions/v{version}{canonical_path}"
                robots_value = "noindex, follow"
            else:
                canonical = f"{site_url}{canonical_path}"
                robots_value = robots or "index, follow, max-image-preview:large"
            footer_tokens = footer_markup(home_prefix)
            tokens: dict[str, Any] = {
                "LANG": esc(site.get("language", "en")),
                "TITLE": esc(title),
                "DESCRIPTION": esc(description),
                "AUTHOR": esc(identity["name"]),
                "SITE_NAME": esc(site.get("short_name", identity["name"])),
                "ROBOTS": esc(robots_value),
                "CANONICAL": esc(canonical),
                "OG_TYPE": esc(og_type),
                "OG_IMAGE": esc(og_image),
                "OG_IMAGE_ALT": esc(og_image_alt),
                "THEME_COLOR": esc(site.get("theme_color", "#f5f1e9")),
                "HOME": home_prefix,
                "BRAND_LABEL": esc(f'{identity["name"]} — home'),
                "BRAND_NAME": esc(identity["name"]),
                "HEADER_NAV": header_nav(home_prefix, page_key),
                "ARCHIVE_BANNER": archive_banner(snapshot),
                "JSON_LD": json_ld,
                "PAGE": esc(page_key),
                "BODY_CLASS": esc(body_class),
                "MAIN": main_html,
                "FOOTER_TAGLINE": esc(footer["tagline"]),
                "FOOTER_NAV": footer_tokens["FOOTER_NAV"],
                "FOOTER_PROFILE_LINKS": footer_tokens["FOOTER_PROFILE_LINKS"],
                "COPYRIGHT_YEAR": copyright_year,
                "LAST_UPDATED": esc(site["last_updated"]),
                "FOOTER_COLOPHON": esc(footer["colophon"]),
                "VERSIONS_HREF": versions_href
                or ("/versions/" if not snapshot else "/versions/"),
                "VERSION_NOTE": esc(
                    f"Archived version {version}" if snapshot else f"Version {version}"
                ),
                "VERSION": esc(version),
            }
            page_html = render(load_template("base.html"), tokens, source="templates/base.html")
            page_html = "\n".join(line.rstrip() for line in page_html.splitlines()) + "\n"
            target = output_root / relative_path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(page_html, encoding="utf-8", newline="\n")

        # ------------------------------------------------------------- home
        hero_actions = (
            f'<a class="btn btn-primary" href="{home_prefix}wellness/">'
            f'Step into Wellness &amp; Vision <span class="btn-arrow" aria-hidden="true">→</span></a>\n'
            f'<a class="btn btn-ghost" href="{home_prefix}research/">Explore the research</a>\n'
        )
        hero_actions += '<span class="hero-actions-break" aria-hidden="true"></span>\n'
        for key in ("scholar", "orcid"):
            link = next((link for link in links if link["key"] == key), None)
            if link:
                hero_actions += (
                    f'<a class="text-link" href="{esc(link["url"])}" target="_blank" '
                    f'rel="me noopener noreferrer">{esc(link["label"])} {arrow_icon(14)}</a>\n'
                )
        hero_roles = "\n        ".join(
            f'<span class="hero-role">{esc(role)}</span>' for role in hero["roles"]
        )
        home_tokens: dict[str, Any] = {
            "HOME": home_prefix,
            "HERO_ART_SRC": esc(relative(hero.get("art", ""), home_prefix)),
            "HERO_ART_ALT": esc(hero.get("art_alt", "")),
            "HERO_EPIGRAPH": esc(hero["epigraph"]),
            "HERO_EYEBROW": esc(hero["eyebrow"]),
            "HERO_NAME": esc(identity["first_name"]),
            "HERO_LAST": esc(identity["last_name"]),
            "HERO_STATEMENT": esc(hero["statement"]),
            "HERO_ROLES": hero_roles,
            "HERO_ACTIONS": hero_actions,
            "PORTRAIT_SRC": esc(relative(hero["portrait"], home_prefix)),
            "PORTRAIT_ALT": esc(hero["portrait_alt"]),
            "PORTRAIT_CAPTION": esc(hero["portrait_caption"]),
            "METRICS_ITEMS": metrics_html(),
            "METRICS_NOTE": esc(metrics_note()),
            "PURPOSE_LABEL": esc(home["purpose"]["label"]),
            "PURPOSE_HEADING": esc(home["purpose"]["heading"]),
            "PURPOSE_INTRO": esc(home["purpose"]["intro"]),
            "PURPOSE_PILLARS": "\n".join(
                pillar_html(pillar) for pillar in home["purpose"]["pillars"]
            ),
            "PURPOSE_CLOSING": esc(home["purpose"]["closing"]),
            "WELLNESS_LABEL": esc(home["wellness"]["label"]),
            "WELLNESS_HEADING": esc(home["wellness"]["heading"]),
            "WELLNESS_LEAD": esc(home["wellness"]["lead"]),
            "WELLNESS_POINTS": "\n          ".join(
                f"<li>{esc(point)}</li>" for point in home["wellness"]["points"]
            ),
            "WELLNESS_CTA_LABEL": esc(home["wellness"]["cta_label"]),
            "WELLNESS_ART_SRC": esc(relative(home["wellness"]["art"], home_prefix)),
            "WELLNESS_ART_ALT": esc(home["wellness"]["art_alt"]),
            "STORY_LABEL": esc(home["story"]["label"]),
            "STORY_HEADING": esc(home["story"]["heading"]),
            "STORY_PARAGRAPHS": "".join(
                f"<p>{esc(paragraph)}</p>" for paragraph in home["story"]["paragraphs"]
            ),
            "DIRECTIONS_LABEL": esc(home["directions"]["label"]),
            "DIRECTIONS_HEADING": esc(home["directions"]["heading"]),
            "DIRECTIONS_INTRO": esc(home["directions"]["intro"]),
            "DIRECTION_CARDS": "\n".join(
                direction_card_html(direction, home_prefix) for direction in direction_items
            ),
            "DIRECTIONS_CTA_LABEL": esc(home["directions"]["cta_label"]),
            "PUBLICATIONS_LABEL": esc(home["publications"]["label"]),
            "PUBLICATIONS_HEADING": esc(home["publications"]["heading"]),
            "PUBLICATIONS_INTRO": esc(home["publications"]["intro"]),
            "SELECTED_PUBLICATIONS": "\n".join(
                publication_html(pub) for pub in selected
            ),
            "PUBLICATIONS_NOTE": esc(home["publications"]["note"]),
            "PUBLICATIONS_COUNT": str(len(all_publications)),
            "PUBLICATIONS_CTA_LABEL": esc(
                home["publications"].get("cta_label", "Browse all {count} publications").replace(
                    "{count}", str(len(all_publications))
                )
            ),
        }
        home_main = render(load_template("home.html"), home_tokens, source="templates/home.html")
        write_page(
            "index.html",
            title=site["title"],
            description=site["description"],
            canonical_path="/",
            page_key="home",
            body_class="page-home",
            home_prefix=home_prefix,
            main_html=home_main,
            versions_href="/versions/",
        )

        # ---------------------------------------------------------- research
        home_prefix = "../"
        research_tokens: dict[str, Any] = {
            "HOME": home_prefix,
            "RESEARCH_PAGE_LABEL": esc(research_page["label"]),
            "RESEARCH_PAGE_HEADING": esc(research_page["heading"]),
            "RESEARCH_PAGE_LEAD": esc(research_page["lead"]),
            "RESEARCH_HERO_ART": esc(f"{home_prefix}assets/img/art/research-loop.svg"),
            "RESEARCH_HERO_ART_ALT": "A loop of nested rings, linking clinic, genome, model, and care.",
            "PIPELINE_LABEL": esc(research_page["pipeline_label"]),
            "PIPELINE_HEADING": esc(research_page["pipeline_heading"]),
            "PIPELINE_INTRO": esc(research_page["pipeline_intro"]),
            "PIPELINE_ITEMS": pipeline_html(),
            "DIRECTIONS_LABEL": esc(directions_data["label"]),
            "DIRECTIONS_HEADING": esc(directions_data["heading"]),
            "DIRECTIONS_INTRO": esc(directions_data["intro"]),
            "DIRECTIONS_NOTE": esc(directions_data.get("note", "")),
            "DIRECTIONS_BLOCKS": direction_blocks_html(),
            "METHODS_LABEL": esc(research_page["methods_label"]),
            "METHODS_HEADING": esc(research_page["methods_heading"]),
            "METHODS_INTRO": esc(research_page["methods_intro"]),
            "METHODS_ITEMS": methods_html(),
            "CLOSING_HEADING": esc(research_page["closing_heading"]),
            "CLOSING_TEXT": esc(research_page["closing_text"]),
            "CLOSING_PRIMARY_LABEL": esc(research_page["closing_primary_label"]),
            "CLOSING_SECONDARY_LABEL": esc(research_page["closing_secondary_label"]),
        }
        research_main = render(
            load_template("research.html"), research_tokens, source="templates/research.html"
        )
        write_page(
            "research/index.html",
            title=page_title("Research"),
            description=research_page["lead"],
            canonical_path="/research/",
            page_key="research",
            body_class="page-research",
            home_prefix=home_prefix,
            main_html=research_main,
            versions_href="/versions/",
        )

        # ---------------------------------------------------------- wellness
        home_prefix = "../"
        jump_links = "\n          ".join(
            f'<a href="{esc(item["href"])}">{esc(item["label"])}</a>'
            for item in wellness["jump_links"]
        )

        def letter_html() -> str:
            letter = wellness["letter"]
            paragraphs = "".join(
                f"<p>{esc(paragraph)}</p>" for paragraph in letter["paragraphs"]
            )
            return (
                '<section class="section wellness-letter reveal" aria-labelledby="wellness-letter-title">\n'
                '  <div class="container">\n'
                '    <div class="letter-card" data-glow>\n'
                f'      <p class="eyebrow">{esc(letter["eyebrow"])}</p>\n'
                f'      <h2 class="letter-title" id="wellness-letter-title">{esc(letter["heading"])}</h2>\n'
                f'      <div class="prose">{paragraphs}</div>\n'
                f'      <p class="letter-signature">{esc(letter["signature"])}</p>\n'
                "    </div>\n"
                "  </div>\n"
                "</section>"
            )

        wellness_tokens: dict[str, Any] = {
            "WELLNESS_EYEBROW": esc(wellness["eyebrow"]),
            "WELLNESS_HEADING": esc(wellness["heading"]),
            "WELLNESS_INTRO": esc(wellness["intro"]),
            "WELLNESS_JUMP_LINKS": jump_links,
            "WELLNESS_HERO_ART": esc(f"{home_prefix}assets/img/art/wellness-hero.svg"),
            "WELLNESS_HERO_ART_ALT": esc(wellness["hero_art_alt"]),
            "WELLNESS_LETTER_HTML": letter_html(),
            "WELLNESS_SECTIONS_HTML": wellness_sections_html(),
            "WELLNESS_HABITS_HTML": wellness_habits_html(),
            "WELLNESS_QUESTIONS_HTML": wellness_questions_html(),
            "WELLNESS_CLOSING_HTML": wellness_closing_html(),
            "WELLNESS_DISCLAIMER": esc(wellness["disclaimer"]),
            "WELLNESS_UPDATED": esc(wellness["updated"]),
        }
        wellness_main = render(
            load_template("wellness.html"), wellness_tokens, source="templates/wellness.html"
        )
        write_page(
            "wellness/index.html",
            title=page_title("Wellness & Vision"),
            description=(
                "Clear, practical eye health for everyone: light, myopia, glaucoma, "
                "sleep, everyday habits, and the research behind them — from Shisong Rong, MD, PhD."
            ),
            canonical_path="/wellness/",
            page_key="wellness",
            body_class="page-wellness",
            home_prefix=home_prefix,
            main_html=wellness_main,
            versions_href="/versions/",
        )

        # -------------------------------------------------------- publications
        home_prefix = "../"
        direction_filters = [
            f'<button class="filter-chip is-active" type="button" data-direction-filter="all" '
            f'aria-pressed="true">All <span>{len(all_publications)}</span></button>'
        ]
        for direction in direction_items:
            direction_filters.append(
                f'<button class="filter-chip filter-chip--{esc(direction["key"])}" type="button" '
                f'data-direction-filter="{esc(direction["key"])}" aria-pressed="false">'
                f'{esc(direction["short_label"])} <span>{direction_counts[direction["key"]]}</span></button>'
            )
        role_legend = "\n        ".join(
            '<div class="role-card">'
            f'<span class="role-badge role-badge--{esc(key.replace("_", "-"))}" '
            f'data-role="{esc(key)}">{esc(role_defs[key]["label"])}</span>'
            f'<p>{esc(role_defs[key]["description"])}</p>'
            "</div>"
            for key in role_order
        )
        sorted_publications = sorted(
            all_publications,
            key=lambda pub: (
                -int(pub.get("year") or 0),
                -int(pub.get("citations") or 0),
                str(pub.get("title") or "").lower(),
            ),
        )
        years = sorted({int(pub["year"]) for pub in all_publications if pub.get("year")})
        year_span = f"{years[0]}–{years[-1]}" if years else ""
        publications_tokens: dict[str, Any] = {
            "PUBLICATIONS_PAGE_LABEL": esc(publications_page["label"]),
            "PUBLICATIONS_PAGE_HEADING": esc(publications_page["heading"]),
            "PUBLICATIONS_PAGE_INTRO": esc(publications_page["intro"]),
            "PUBLICATIONS_TOTAL": str(len(all_publications)),
            "PUBLICATIONS_SPAN": esc(year_span),
            "DIRECTION_FILTERS": "\n        ".join(direction_filters),
            "ROLES_LABEL": esc(publications_page["roles_label"]),
            "ROLES_INTRO": esc(publications_page["roles_intro"]),
            "ROLE_LEGEND": role_legend,
            "ROLE_NOTE": esc(publications_page["role_note"]),
            "ALL_PUBLICATIONS": "\n        ".join(
                publication_html(pub) for pub in sorted_publications
            ),
            "PUBLICATIONS_PAGE_NOTE": esc(publications_page["note"]),
        }
        publications_main = render(
            load_template("publications.html"),
            publications_tokens,
            source="templates/publications.html",
        )
        write_page(
            "publications/index.html",
            title=page_title("Publications"),
            description=(
                f"The complete publication record of {identity['name']}, "
                f"{identity['credentials']} — with verified author roles, research "
                "directions, and links to every paper."
            ),
            canonical_path="/publications/",
            page_key="publications",
            body_class="page-publications",
            home_prefix=home_prefix,
            main_html=publications_main,
            versions_href="/versions/",
        )

        # --------------------------------------------------------------- about
        home_prefix = "../"
        about_tokens: dict[str, Any] = {
            "ABOUT_LABEL": esc(about["label"]),
            "ABOUT_HEADING": esc(about["heading"]),
            "ABOUT_SECTION_HEADING": esc(about.get("section_heading", about["heading"])),
            "ABOUT_LEAD": esc(about.get("lead", "")),
            "PORTRAIT_SRC": esc(relative(hero["portrait"], home_prefix)),
            "PORTRAIT_ALT": esc(hero["portrait_alt"]),
            "PORTRAIT_CAPTION": esc(hero["portrait_caption"]),
            "ABOUT_PARAGRAPHS": "".join(
                f"<p>{esc(paragraph)}</p>" for paragraph in about["paragraphs"]
            ),
            "ABOUT_KEYWORDS": "\n          ".join(
                f"<li>{esc(keyword)}</li>" for keyword in about["keywords"]
            ),
            "BACKGROUND_LABEL": esc(background["label"]),
            "BACKGROUND_HEADING": esc(background["heading"]),
            "BACKGROUND_INTRO": esc(background["intro"]),
            "APPOINTMENTS_HTML": timeline_items(background["appointments"]),
            "EDUCATION_HTML": timeline_items(background["education"]),
            "CODE_LABEL": esc(code["label"]),
            "CODE_HEADING": esc(code["heading"]),
            "CODE_INTRO": esc(code["intro"]),
            "CODE_CARDS": code_cards_html(),
        }
        about_main = render(load_template("about.html"), about_tokens, source="templates/about.html")
        write_page(
            "about/index.html",
            title=page_title("About"),
            description=(
                f"About {identity['name']}, {identity['credentials']} — Research Scientist "
                "at the Ocular Genomics Institute, Mass Eye and Ear, Mass General Brigham, "
                "and Harvard Medical School."
            ),
            canonical_path="/about/",
            page_key="about",
            body_class="page-about",
            home_prefix=home_prefix,
            main_html=about_main,
            versions_href="/versions/",
        )

        # ------------------------------------------------------------ versions
        home_prefix = "../"
        if not snapshot:
            cards = []
            for item in versions_data["items"]:
                is_current = str(item.get("status", "")).lower() == "current"
                highlights = "".join(
                    f"<li>{esc(highlight)}</li>" for highlight in item.get("highlights", [])
                )
                cards.append(
                    f'<article class="version-card{" is-current" if is_current else ""}">\n'
                    '  <div class="version-card-top">\n'
                    f'    <span class="version-number">v{esc(item["version"])}</span>\n'
                    f'    <span class="version-status">{esc(item["status"])}</span>\n'
                    "  </div>\n"
                    f'  <p class="version-date">{esc(item["date"])}</p>\n'
                    f'  <h2 class="version-title">{esc(item["title"])}</h2>\n'
                    f'  <p class="version-summary">{esc(item["summary"])}</p>\n'
                    f'  <ul class="version-highlights">{highlights}</ul>\n'
                    f'  <p class="version-scope">{esc(item.get("data_scope", ""))}</p>\n'
                    f'  <a class="link-arrow" href="{esc(item["href"])}">Open this snapshot '
                    f"{arrow_right_icon(16)}</a>\n"
                    "</article>"
                )
            versions_tokens: dict[str, Any] = {
                "VERSIONS_LABEL": esc(versions_data["label"]),
                "VERSIONS_HEADING": esc(versions_data["heading"]),
                "VERSIONS_INTRO": esc(versions_data["intro"]),
                "VERSION_CARDS": "\n".join(cards),
                "VERSION_NOTE": esc(versions_data["note"]),
            }
            versions_main = render(
                load_template("versions.html"),
                versions_tokens,
                source="templates/versions.html",
            )
            write_page(
                "versions/index.html",
                title=page_title("Versions"),
                description=versions_data["intro"],
                canonical_path="/versions/",
                page_key="versions",
                body_class="page-versions",
                home_prefix=home_prefix,
                main_html=versions_main,
                robots="noindex, follow",
                versions_href="./",
            )

        # ---------------------------------------------------------------- 404
        home_prefix = "./"
        if not snapshot:
            not_found_main = render(
                load_template("404.html"), {"HOME": home_prefix}, source="templates/404.html"
            )
            write_page(
                "404.html",
                title=page_title("Page not found"),
                description="The requested page could not be found.",
                canonical_path="/404.html",
                page_key="404",
                body_class="page-404",
                home_prefix=home_prefix,
                main_html=not_found_main,
                robots="noindex, follow",
                versions_href="/versions/",
            )

    # Use a prefix that works with every page depth in both builds.
    home_prefix = "./"

    # Build the current site at the repository root.
    build_site(ROOT, snapshot=False)

    # Build the complete, self-contained snapshot for this version.
    snapshot_root = VERSIONS_DIR / f"v{version}"
    if snapshot_root.exists():
        shutil.rmtree(snapshot_root)
    build_site(snapshot_root, snapshot=True)
    shutil.copytree(ASSETS_DIR, snapshot_root / "assets", dirs_exist_ok=True)
    source_root = snapshot_root / "_source"
    for name in ("data", "scripts", "templates"):
        shutil.copytree(
            ROOT / name,
            source_root / name,
            dirs_exist_ok=True,
            ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
        )
    for name in ("_config.yml", "README.md"):
        source_file = ROOT / name
        if source_file.exists():
            shutil.copy2(source_file, source_root / name)
    version_lines = [
        f"# Version {version}",
        "",
        f"- **Date:** {version_meta.get('date', lastmod)}",
        f"- **Theme:** {version_meta.get('title', version_title)}",
        f"- **Status:** {version_meta.get('status', '')}",
        "",
        str(version_meta.get("summary", "")),
        "",
        "## Highlights",
        "",
    ]
    version_lines.extend(f"- {highlight}" for highlight in version_meta.get("highlights", []))
    version_lines.extend(
        [
            "",
            f"**Scope:** {version_meta.get('data_scope', '')}",
            "",
        ]
    )
    design_notes = version_meta.get("design_notes") or versions_data.get("design_notes", [])
    if design_notes:
        version_lines.extend(["## Design notes", ""])
        for note in design_notes:
            version_lines.extend([str(note), ""])
    version_lines.extend(
        [
            "## About this snapshot",
            "",
            "This directory is a complete, self-contained rendering of the site at the "
            "date above. Current pages live at the repository root. The `_source/` "
            "directory contains the data, scripts and templates used to build it; see "
            "the root README for the normal update workflow.",
            "",
        ]
    )
    (snapshot_root / "VERSION.md").write_text(
        "\n".join(version_lines), encoding="utf-8", newline="\n"
    )
    manifest = {
        "version": version,
        "generated": today.isoformat(),
        "publications": len(all_publications),
        "international_publications": len(international),
        "chinese_language_publications": len(chinese),
        "directions": direction_counts,
        "selected_publications": len(selected),
        "source_included": True,
    }
    (snapshot_root / "snapshot.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )

    # --------------------------------------------------------- sitemap / robots
    sitemap_paths = [
        ("/", 1.0),
        ("/wellness/", 0.9),
        ("/research/", 0.9),
        ("/publications/", 0.8),
        ("/about/", 0.7),
    ]
    sitemap_lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for path, priority in sitemap_paths:
        sitemap_lines.extend(
            [
                "  <url>",
                f"    <loc>{esc(site_url + path)}</loc>",
                f"    <lastmod>{lastmod}</lastmod>",
                f"    <priority>{priority:.1f}</priority>",
                "  </url>",
            ]
        )
    sitemap_lines.append("</urlset>")
    (ROOT / "sitemap.xml").write_text(
        "\n".join(sitemap_lines) + "\n", encoding="utf-8", newline="\n"
    )
    robots = (
        "User-agent: *\n"
        "Allow: /\n"
        f"Sitemap: {site_url}/sitemap.xml\n"
    )
    (ROOT / "robots.txt").write_text(robots, encoding="utf-8", newline="\n")

    print(
        f"Built v2 site: {len(all_publications)} publications "
        f"({len(international)} international, {len(chinese)} Chinese-language)."
    )
    print("Directions: " + ", ".join(f"{key}={value}" for key, value in direction_counts.items()))
    print(f"Selected on home: {len(selected)} of {len(all_publications)}")
    print(
        "Pages: index.html, research/index.html, wellness/index.html, "
        "publications/index.html, about/index.html, versions/index.html, 404.html"
    )
    print(f"Snapshot: versions/v{version}/ (with _source/)")
    print("Files: sitemap.xml, robots.txt")


if __name__ == "__main__":
    main()
