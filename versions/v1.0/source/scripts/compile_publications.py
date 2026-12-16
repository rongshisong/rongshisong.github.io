#!/usr/bin/env python3
"""Build the structured publication dataset from saved public-profile snapshots.

Inputs (all under ../sources):
  - orcid_record.json        ORCID public record
  - openalex_works.json      OpenAlex works for A5047228229
  - openalex_author.json     OpenAlex author record
  - scholar_publications.json  Google Scholar rows captured for the profile
  - crossref_selected.json   Crossref records for the three book chapters

Output:
  - ../data/publications.json

The compiler is intentionally dependency-free (Python 3.9+, standard library only).
"""

from __future__ import annotations

import difflib
import hashlib
import html
import json
import re
import sys
import unicodedata
from datetime import date
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SOURCES = ROOT / "sources"
DATA = ROOT / "data"
OUTPUT = DATA / "publications.json"

ORCID_ID = "0000-0001-8352-6363"
ORCID_URL = f"https://orcid.org/{ORCID_ID}"
OPENALEX_AUTHOR_ID = "A5047228229"
SELF_DISPLAY = "Shi Song Rong"

SELF_ALIASES = {
    "shi song rong",
    "shisong rong",
    "shi-song rong",
    "rong shi song",
    "rong shisong",
    "荣世松",
}

CHINESE_DOI_PREFIXES = ("10.3760/", "10.13281/")

TITLE_FIXES = {
    "Association of CFH and SERPING1polymorphisms with anterior uveitis":
        "Association of CFH and SERPING1 polymorphisms with anterior uveitis",
    "ASSOCIATION OF DIABETIC MACULAR EDEMA WITH QUALITY OF LIFE IN PATIENTS WITH TYPE 2 DIABETES: The Fushun Diabetic Retinopathy Cohort Study":
        "Association of Diabetic Macular Edema With Quality of Life in Patients With Type 2 Diabetes: The Fushun Diabetic Retinopathy Cohort Study",
}

META_ANALYSIS_RE = re.compile(r"meta[-\s]?analys[ie]s", re.IGNORECASE)

# OpenAlex types a few original-research papers as reviews.  Keep those as
# articles so the public record reflects what they actually are.
ARTICLE_TYPE_OVERRIDES = {
    "10.1111/ceo.13744",   # CAV1-CAV2 locus and normal-tension glaucoma
    "10.3390/ijms24043925",  # Body fat measurements and primary open-angle glaucoma
}


def normalize_publication_type(wtype: str, title: str, doi: str | None) -> str:
    """Return a display-friendly publication type.

    Meta-analyses are labelled as such whether the source database calls them
    articles or reviews.  The two original-research papers OpenAlex mislabels
    as reviews are kept as articles.
    """

    if doi and doi.lower() in ARTICLE_TYPE_OVERRIDES:
        return "article"
    if wtype in {"article", "review"} and META_ANALYSIS_RE.search(title):
        return "meta-analysis"
    return wtype


VENUE_FIXES = {
    "plos one": "PLOS ONE",
    "british journal of nutrition": "British Journal of Nutrition",
    "diabetes metabolic syndrome and obesity": "Diabetes, Metabolic Syndrome and Obesity",
    "investigative ophthalmology & visual science": "Investigative Ophthalmology & Visual Science",
    "ophthalmic epidemiology": "Ophthalmic Epidemiology",
}

GENERIC_VENUES = {"", "pubmed", "pubmed central", "europe pmc"}

# Chinese-language journal articles.  The ORCID record contains some of these
# with English titles only; the Scholar snapshot contains the original titles.
# Author lists are taken from Scholar (full names in Chinese) unless OpenAlex
# has a matching record, in which case OpenAlex authors are used.
CHINESE_SPECS = [
    {
        "year": 2007,
        "venue": "China Practical Medicine",
        "venue_zh": "中国实用医药",
        "title_zh": "水银血压计测压操作有关影响因素的研究进展",
        "title_en": None,
        "doi": None,
        "pmid": None,
    },
    {
        "year": 2010,
        "venue": "Ophthalmology in China",
        "venue_zh": "眼科",
        "title_zh": "《 The Lancet》 近 15 年发表眼科文章分析",
        "title_en": "The analysis of articles on ophthalmology published in the Lancet in recent 15 years",
        "doi": None,
        "pmid": None,
    },
    {
        "year": 2011,
        "venue": "Ophthalmology in China",
        "venue_zh": "眼科",
        "title_zh": "邯郸地区原发性闭角型青光眼手术患者的远期随访状况调查",
        "title_en": "A retrospective survey of long-term follow-up on primary angle closure glaucoma after trabeculectomy",
        "doi": None,
        "pmid": None,
    },
    {
        "year": 2011,
        "venue": "Ophthalmology in China",
        "venue_zh": "眼科",
        "title_zh": "原发性慢性闭角型青光眼的初始治疗策略",
        "title_en": "The initial treatment strategy of primary angle-closure glaucoma",
        "doi": None,
        "pmid": None,
    },
    {
        "year": 2011,
        "venue": "Chinese Journal of Neonatology",
        "venue_zh": "中国新生儿科杂志",
        "title_zh": "妊娠糖尿病母亲母乳中真胰岛素水平及对婴儿生长的影响",
        "title_en": None,
        "doi": None,
        "pmid": None,
    },
    {
        "year": 2012,
        "venue": "Chinese Journal of General Practitioners",
        "venue_zh": "中华全科医师杂志",
        "title_zh": "小梁切除术后滤过量的早期物理干预",
        "title_en": None,
        "doi": None,
        "pmid": None,
    },
    {
        "year": 2012,
        "venue": "Ophthalmology in China",
        "venue_zh": "眼科",
        "title_zh": "筋膜下麻醉在后巩膜加固术中的应用研究",
        "title_en": "The application of sub-Tenon's anesthesia in posterior scleral reinforcement",
        "doi": None,
        "pmid": None,
    },
    {
        "year": 2012,
        "venue": "Chinese Journal of Ophthalmology",
        "venue_zh": "中华眼科杂志",
        "title_zh": "近距工作诱导的短暂性近视的研究现状",
        "title_en": "Advances in nearwork-induced transient myopia",
        "doi": "10.3760/cma.j.issn.0412-4081.2012.07.021",
        "pmid": None,
    },
    {
        "year": 2014,
        "venue": "Ophthalmology in China",
        "venue_zh": "眼科",
        "title_zh": "小梁切除术术中房水滤过量与术中及术后早期眼压无关",
        "title_en": "No relationship between filtration amount in trabeculectomy and intraoperative and early postoperative intraocular pressure",
        "doi": "10.13281/j.cnki.issn.1004-4469.2014.02.006",
        "pmid": None,
    },
    {
        "year": 2014,
        "venue": "Ophthalmology in China",
        "venue_zh": "眼科",
        "title_zh": "有无急性发作史的慢性闭角型青光眼患者小梁切除术 18 个月效果比较",
        "title_en": "Comparison on 18 months results of trabeculectomy for chronic angle closure glaucoma with acute attack to those without acute attack",
        "doi": "10.13281/j.cnki.issn.1004-4469.2014.06.008",
        "pmid": None,
    },
    {
        "year": 2017,
        "venue": "Chinese Journal of Ophthalmology",
        "venue_zh": "中华眼科杂志",
        "title_zh": "LOXL1基因与囊膜剥脱综合征关联分析",
        "title_en": "Association analysis between LOXL1 gene and exfoliation syndrome",
        "doi": "10.3760/cma.j.issn.0412-4081.2017.04.012",
        "pmid": None,
    },
    {
        "year": 2022,
        "venue": "Chinese Journal of Ophthalmology",
        "venue_zh": "中华眼科杂志",
        "title_zh": None,
        "title_en": "The impact of diabetic retinopathy on vision-related quality of life",
        "doi": "10.3760/cma.j.cn112142-20211210-00581",
        "pmid": "36220647",
    },
]


def read_json(path: Path):
    with path.open("r", encoding="utf-8") as fh:
        return json.load(fh)


def as_text(value) -> str:
    return "" if value is None else str(value)


def strip_html(value) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", as_text(value)))


def clean_text(value, *, strip_period: bool = False) -> str:
    text = unicodedata.normalize("NFC", strip_html(value))
    text = text.replace("\u2010", "-").replace("\u2011", "-").replace("\u2012", "-")
    text = re.sub(r"\s+", " ", text).strip()
    if strip_period:
        text = re.sub(r"\.\s*$", "", text)
    return text


def norm_text(value) -> str:
    text = unicodedata.normalize("NFKC", strip_html(value)).casefold()
    text = text.replace("\u2010", "-").replace("\u2011", "-").replace("\u2012", "-")
    text = re.sub(r"[^0-9a-z\u4e00-\u9fff]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def title_key(value) -> str:
    return norm_text(value).replace(" ", "")


def normalize_doi(value):
    text = as_text(value).strip()
    if not text:
        return None
    text = re.sub(r"^https?://(dx\.)?doi\.org/", "", text, flags=re.IGNORECASE)
    return text.lower().strip() or None


def parse_int(value):
    if value is None:
        return None
    if isinstance(value, bool):
        return int(value)
    if isinstance(value, (int, float)):
        return int(value)
    digits = re.sub(r"[^0-9]", "", str(value))
    return int(digits) if digits else None


def parse_year(value):
    if isinstance(value, int):
        return value
    if not value:
        return None
    match = re.search(r"(19|20)\d{2}", str(value))
    return int(match.group(0)) if match else None


def ref_to_text(reference) -> str:
    """Return the string in an ORCID title/journal object."""
    if not isinstance(reference, dict):
        return ""
    return clean_text(reference.get("value") or "")


def self_match(author_id: str, display_name: str, orcid: str) -> bool:
    if author_id and author_id.endswith(OPENALEX_AUTHOR_ID):
        return True
    if orcid and ORCID_ID in orcid:
        return True
    return norm_text(display_name) in SELF_ALIASES


def self_position(index, total):
    if index is None:
        return None
    if total <= 1:
        return "sole"
    if index == 0:
        return "first"
    if index == total - 1:
        return "last"
    return "middle"


def make_id(doi, pmid, title):
    if doi:
        return "doi:" + doi
    if pmid:
        return "pmid:" + str(pmid)
    digest = hashlib.sha1(title_key(title).encode("utf-8")).hexdigest()[:12]
    return "title:" + digest


def venue_fix(venue: str) -> str:
    return VENUE_FIXES.get(venue.casefold(), venue)


def crossref_year(record) -> int | None:
    for key in ("published", "published-print", "published-online", "issued"):
        parts = (record.get(key) or {}).get("date-parts") or []
        if parts and parts[0]:
            year = parse_year(parts[0][0])
            if year:
                return year
    return None


def main():
    works = read_json(SOURCES / "openalex_works.json").get("results", [])
    orcid_record = read_json(SOURCES / "orcid_record.json")
    orcid_works = []
    for group in (
        orcid_record.get("activities-summary", {})
        .get("works", {})
        .get("group", [])
    ):
        for summary in group.get("work-summary", []):
            orcid_works.append(
                {
                    "title": ref_to_text(
                        (summary.get("title") or {}).get("title") or {}
                    ),
                    "journal": ref_to_text(summary.get("journal-title") or {}),
                    "type": summary.get("type"),
                    "year": parse_year(
                        (
                            (summary.get("publication-date") or {}).get("year")
                            or {}
                        ).get("value")
                    ),
                    "doi": next(
                        (
                            normalize_doi(ext.get("external-id-value"))
                            for ext in (
                                (summary.get("external-ids") or {}).get(
                                    "external-id", []
                                )
                            )
                            if as_text(ext.get("external-id-type")).lower() == "doi"
                        ),
                        None,
                    ),
                }
            )

    scholar_rows = read_json(SOURCES / "scholar_publications.json")
    scholar = []
    for row in scholar_rows:
        title = clean_text(row.get("title"), strip_period=True)
        scholar.append(
            {
                "title": title,
                "authors": clean_text(row.get("authors")),
                "venue": clean_text(row.get("venue")),
                "cites": parse_int(row.get("cites")) or 0,
                "year": parse_year(row.get("year")),
                "link": row.get("scholar_link"),
                "norm": norm_text(title),
            }
        )

    crossref_records = read_json(SOURCES / "crossref_selected.json")
    crossref_by_doi = {
        normalize_doi(doi): record for doi, record in crossref_records.items()
    }
    chinese_title_keys = {
        title_key(title)
        for spec in CHINESE_SPECS
        for title in (spec.get("title_zh"), spec.get("title_en"))
        if title
    }
    openalex_by_doi = {
        normalize_doi(work.get("doi")): work
        for work in works
        if normalize_doi(work.get("doi"))
    }

    def find_orcid(work, title):
        doi = normalize_doi(work.get("doi"))
        if doi:
            for record in orcid_works:
                if record["doi"] == doi:
                    return record
        target = norm_text(title)
        best = None
        best_ratio = 0.0
        for record in orcid_works:
            ratio = difflib.SequenceMatcher(None, target, norm_text(record["title"])).ratio()
            if ratio > best_ratio:
                best_ratio = ratio
                best = record
        return best if best_ratio >= 0.93 else None

    def find_scholar(title, preferred_year=None):
        target = norm_text(title)
        if not target:
            return None
        candidates = []
        for row in scholar:
            ratio = difflib.SequenceMatcher(None, target, row["norm"]).ratio()
            if ratio >= 0.88:
                candidates.append((ratio, row))
        if not candidates:
            return None
        best_ratio = max(ratio for ratio, _ in candidates)
        shortlist = [
            (ratio, row)
            for ratio, row in candidates
            if best_ratio - ratio <= 0.02
        ]
        if preferred_year:
            exact = [(ratio, row) for ratio, row in shortlist if row["year"] == preferred_year]
            if exact:
                return max(exact, key=lambda pair: pair[0])[1]
            shortlist.sort(
                key=lambda pair: (
                    abs((pair[1]["year"] or 0) - preferred_year),
                    -pair[0],
                )
            )
            return shortlist[0][1]
        return max(shortlist, key=lambda pair: pair[0])[1]

    def extract_authorship(authorships):
        authors = []
        self_index = None
        for index, authorship in enumerate(authorships or []):
            author = authorship.get("author") or {}
            name = clean_text(
                author.get("display_name")
                or authorship.get("raw_author_name")
                or ""
            )
            author_id = as_text(author.get("id"))
            orcid = as_text(author.get("orcid"))
            if self_match(author_id, name, orcid):
                self_index = index
                name = SELF_DISPLAY
            authors.append(name)
        return authors, self_index

    international = []
    skipped = []
    for work in works:
        wtype = as_text(work.get("type"))
        if wtype not in {"article", "review", "book-chapter"}:
            skipped.append((wtype, work.get("title")))
            continue
        title = clean_text(work.get("title"), strip_period=True)
        title = TITLE_FIXES.get(title, title)
        primary = work.get("primary_location") or {}
        source = (primary.get("source") or {}) if isinstance(primary, dict) else {}
        venue = clean_text(source.get("display_name") or "")
        doi = normalize_doi(work.get("doi"))
        display_type = normalize_publication_type(wtype, title, doi)
        if wtype == "review" and not doi and "investigative ophthalmology" in venue.casefold():
            skipped.append(("IOVS abstract (no DOI)", title))
            continue
        if doi and doi.startswith(CHINESE_DOI_PREFIXES):
            continue
        if title_key(title) in chinese_title_keys:
            continue
        if not title:
            skipped.append(("missing title", work.get("id")))
            continue

        orcid_match = find_orcid(work, title)
        preferred_year = (
            (orcid_match or {}).get("year")
            or parse_year(work.get("publication_year"))
        )
        scholar_match = find_scholar(title, preferred_year)

        if venue.casefold() in GENERIC_VENUES and orcid_match:
            venue = orcid_match["journal"] or venue
        venue = venue_fix(venue)

        year = (
            (scholar_match or {}).get("year")
            or (orcid_match or {}).get("year")
            or parse_year(work.get("publication_year"))
        )
        authors, self_index = extract_authorship(work.get("authorships"))
        if not authors:
            print(f"WARNING: no authors for {title}", file=sys.stderr)
        if self_index is None:
            print(f"WARNING: self not found in authors for {title}", file=sys.stderr)

        pmid_value = ((work.get("ids") or {}) if isinstance(work.get("ids"), dict) else {}).get("pmid")
        pmid = None
        if pmid_value:
            digits = re.sub(r"[^0-9]", "", str(pmid_value))
            pmid = digits or None

        if wtype == "book-chapter":
            crossref = crossref_by_doi.get(doi, {})
            containers = crossref.get("container-title") or []
            if containers:
                venue = clean_text(containers[-1])
            year = crossref_year(crossref) or year

        if not venue:
            print(f"WARNING: no venue for {title}", file=sys.stderr)

        citations = (
            scholar_match["cites"]
            if scholar_match is not None
            else parse_int(work.get("cited_by_count")) or 0
        )
        item = {
            "id": make_id(doi, pmid, title),
            "title": title,
            "title_alt": None,
            "language": "en",
            "authors": authors,
            "self_index": self_index,
            "self_position": self_position(self_index, len(authors)),
            "venue": venue,
            "venue_alt": None,
            "year": year,
            "doi": doi,
            "pmid": pmid,
            "url": (
                f"https://doi.org/{doi}"
                if doi
                else (f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else None)
            ),
            "type": display_type,
            "citations": citations,
            "citations_source": "Google Scholar" if scholar_match is not None else "OpenAlex",
            "google_scholar_citations": (
                scholar_match["cites"] if scholar_match is not None else None
            ),
            "openalex_citations": parse_int(work.get("cited_by_count")) or 0,
            "scholar_url": (scholar_match or {}).get("link"),
        }
        international.append(item)

    # Chinese-language journal articles: use Scholar for citation counts and the
    # original titles; use OpenAlex authors when a matching record exists.
    chinese = []
    for spec in CHINESE_SPECS:
        titles = [spec.get("title_zh"), spec.get("title_en")]
        titles = [t for t in titles if t]
        candidates = []
        for row in scholar:
            for wanted in titles:
                if norm_text(wanted) == row["norm"]:
                    candidates.append((1.0, row))
                    break
            else:
                best_ratio = max(
                    (
                        difflib.SequenceMatcher(None, norm_text(wanted), row["norm"]).ratio()
                        for wanted in titles
                    ),
                    default=0.0,
                )
                if best_ratio >= 0.94:
                    candidates.append((best_ratio, row))
        if not candidates:
            print(
                f"WARNING: no Scholar row for Chinese item {spec.get('title_zh') or spec.get('title_en')}",
                file=sys.stderr,
            )
            scholar_match = None
        else:
            scholar_match = max(candidates, key=lambda pair: pair[0])[1]

        title_zh = spec.get("title_zh")
        title_en = spec.get("title_en")
        if not title_zh and scholar_match:
            title_zh = scholar_match["title"] if re.search(r"[\u4e00-\u9fff]", scholar_match["title"]) else None
        primary_title = title_zh or title_en or (scholar_match or {}).get("title", "")
        alt_title = title_en if title_zh and title_en else None

        doi = normalize_doi(spec.get("doi"))
        openalex_work = openalex_by_doi.get(doi) if doi else None
        if openalex_work:
            authors, self_index = extract_authorship(openalex_work.get("authorships"))
        elif scholar_match:
            authors = [
                clean_text(name)
                for name in re.split(r"[,，]", scholar_match["authors"])
                if clean_text(name)
            ]
            self_index = next(
                (
                    idx
                    for idx, name in enumerate(authors)
                    if norm_text(name) in SELF_ALIASES
                ),
                None,
            )
        else:
            authors, self_index = [], None

        citations = scholar_match["cites"] if scholar_match else 0
        year = (scholar_match or {}).get("year") or spec.get("year")
        pmid = spec.get("pmid")
        item = {
            "id": make_id(doi, pmid, primary_title),
            "title": primary_title,
            "title_alt": alt_title,
            "language": "zh",
            "authors": authors,
            "self_index": self_index,
            "self_position": self_position(self_index, len(authors)),
            "venue": spec.get("venue"),
            "venue_alt": spec.get("venue_zh"),
            "year": year,
            "doi": doi,
            "pmid": pmid,
            "url": (
                f"https://doi.org/{doi}"
                if doi
                else (f"https://pubmed.ncbi.nlm.nih.gov/{pmid}/" if pmid else None)
            ),
            "type": "journal-article",
            "citations": citations,
            "citations_source": "Google Scholar" if scholar_match else "Scholarly record",
            "google_scholar_citations": scholar_match["cites"] if scholar_match else None,
            "openalex_citations": (
                parse_int(openalex_work.get("cited_by_count")) or 0
                if openalex_work
                else None
            ),
            "scholar_url": (scholar_match or {}).get("link"),
        }
        chinese.append(item)

    def sort_key(item):
        return (
            -(item.get("year") or 0),
            -(item.get("citations") or 0),
            item.get("title", "").casefold(),
        )

    international.sort(key=sort_key)
    chinese.sort(key=sort_key)

    international_types = {}
    for item in international:
        international_types[item["type"]] = international_types.get(item["type"], 0) + 1

    payload = {
        "schema_version": 1,
        "generated": date.today().isoformat(),
        "profile": {
            "name": SELF_DISPLAY,
            "orcid": ORCID_ID,
            "openalex_author_id": OPENALEX_AUTHOR_ID,
        },
        "sources": {
            "orcid": ORCID_URL,
            "openalex": "https://openalex.org/" + OPENALEX_AUTHOR_ID,
            "google_scholar": "https://scholar.google.com/citations?user=xT9lmlUAAAAJ&hl=en",
            "snapshots": [
                "sources/orcid_record.json",
                "sources/openalex_works.json",
                "sources/openalex_author.json",
                "sources/scholar_publications.json",
                "sources/crossref_selected.json",
            ],
        },
        "scope": (
            "International section: peer-reviewed journal articles, reviews and book "
            "chapters indexed by OpenAlex. Chinese section: Chinese-language journal "
            "articles recorded in ORCID/Google Scholar. Conference abstracts, preprints, "
            "errata and study registrations are excluded. Citation counts are Google "
            "Scholar where a matching item was available, otherwise OpenAlex."
        ),
        "counts": {
            "international_total": len(international),
            "international_types": international_types,
            "chinese_total": len(chinese),
            "peer_reviewed_total": len(international) + len(chinese),
        },
        "international": international,
        "chinese": chinese,
        "excluded_international": [
            {"reason": reason, "title": title}
            for reason, title in skipped
        ],
    }

    DATA.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8", newline="\n") as fh:
        json.dump(payload, fh, ensure_ascii=False, indent=2)
        fh.write("\n")

    print(f"Wrote {OUTPUT}")
    print(
        f"  international: {len(international)} "
        f"({', '.join(f'{k}={v}' for k, v in sorted(international_types.items()))})"
    )
    print(f"  chinese: {len(chinese)}")
    print(f"  total peer-reviewed: {len(international) + len(chinese)}")
    unmatched = [item["title"] for item in international if item["google_scholar_citations"] is None]
    if unmatched:
        print(f"  items without a Scholar match: {len(unmatched)}")
        for title in unmatched:
            print(f"    - {title}")
    if skipped:
        print(f"  excluded OpenAlex records: {len(skipped)}")
    bad_year = [item["title"] for item in international + chinese if not item.get("year")]
    if bad_year:
        print(f"WARNING: missing year for {len(bad_year)} items", file=sys.stderr)
    bad_authors = [
        item["title"] for item in international + chinese if not item.get("authors")
    ]
    if bad_authors:
        print(f"WARNING: missing authors for {len(bad_authors)} items", file=sys.stderr)


if __name__ == "__main__":
    main()
