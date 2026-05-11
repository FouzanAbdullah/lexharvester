"""
Push every parsed statute JSON under data/parsed/<source>/ into hackathon.db.

Covers all 7 jurisdictions the upstream parsers produce:
    CA leginfo (Vehicle Code), NY VAT, TX TN, CO CRS42, FL F316, NV NRS484, OR ORS59.

By default this is a FAST metadata-only insert (no embeddings) so the
Harvester sidebar populates immediately. Pass --embed to also chunk and
embed each statute for semantic search (~70min for 8k statutes).

Run:
    uv run python scripts/load_all_statutes_into_sqlite.py
    uv run python scripts/load_all_statutes_into_sqlite.py --embed
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from store.db import Database


# Source dirs to walk. Each contains nested folders of *.json statute records.
INPUT_DIRS = [
    Path("data/parsed/ca_leginfo_pages"),
    Path("data/parsed/ny_public_law"),
    Path("data/parsed/tx_public_law"),
    Path("data/parsed/co_public_law"),
    Path("data/parsed/fl_public_law"),
    Path("data/parsed/nv_public_law"),
    Path("data/parsed/or_public_law"),
]

JURISDICTION_LABEL = {
    "CA": "California",
    "NY": "New York",
    "TX": "Texas",
    "CO": "Colorado",
    "FL": "Florida",
    "NV": "Nevada",
    "OR": "Oregon",
}


def normalize(s: str | None) -> str:
    return (s or "").strip()


def section_url(jurisdiction: str, law_code: str, section: str, src_url: str | None) -> str:
    """Best-effort permalink. Used as the document's primary key."""
    if src_url:
        return src_url
    if jurisdiction == "CA":
        bare = section.split("(")[0]
        return (
            "https://leginfo.legislature.ca.gov/faces/codes_displaySection.xhtml"
            f"?lawCode={law_code}&sectionNum={bare}"
        )
    if jurisdiction == "NY":
        return f"https://www.nysenate.gov/legislation/laws/{law_code}/{section}"
    if jurisdiction == "TX":
        return (
            f"https://statutes.capitol.texas.gov/Docs/{law_code}/htm/"
            f"{law_code}.{section}.htm"
        )
    return f"about:{jurisdiction}/{law_code}/{section}"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--embed",
        action="store_true",
        help="Also chunk + embed each statute (~70min for 8k statutes). "
             "Default: metadata-only insert.",
    )
    args = parser.parse_args()

    db = Database()
    db.init_schema()

    idx = None
    if args.embed:
        from search.semantic import SemanticIndex
        idx = SemanticIndex(db)

    total_inserted = 0
    total_indexed_chunks = 0
    total_skipped = 0
    by_jurisdiction: dict[str, int] = {}

    for input_dir in INPUT_DIRS:
        if not input_dir.exists():
            print(f"missing dir: {input_dir}")
            continue

        # Skip generated artifacts (manifests, summary)
        files = [
            p
            for p in input_dir.rglob("*.json")
            if "manifest" not in p.name.lower() and p.name != "summary.json"
        ]
        files.sort()
        print(f"\n{input_dir} -> {len(files)} files")

        for i, p in enumerate(files):
            try:
                payload = json.loads(p.read_text(encoding="utf-8"))
            except Exception as e:
                print(f"  skip {p.name}: bad json ({e})")
                total_skipped += 1
                continue

            jurisdiction = normalize(payload.get("jurisdiction"))
            section = normalize(payload.get("section_num"))
            text = normalize(payload.get("text"))

            if not (jurisdiction and section and len(text) >= 30):
                total_skipped += 1
                continue

            law_code = normalize(payload.get("law_code")) or "?"
            code_name = normalize(payload.get("code_name")) or law_code
            section_name = normalize(payload.get("section_name"))
            src_url = normalize(payload.get("source_url"))

            citation_short = {
                "CA": "Cal. Veh. Code",
                "NY": f"NY {law_code}",
                "TX": f"Tex. {law_code}",
                "CO": f"Colo. {law_code}",
                "FL": f"Fla. {law_code}",
                "NV": f"Nev. {law_code}",
                "OR": f"Or. {law_code}",
            }.get(jurisdiction, f"{jurisdiction} {law_code}")

            metadata = {
                "state": JURISDICTION_LABEL.get(jurisdiction, jurisdiction),
                "jurisdiction": JURISDICTION_LABEL.get(jurisdiction, jurisdiction),
                "section": section,
                "citation": citation_short,
                "statute_name": section_name or None,
                "category_gold": None,
                "law_code": law_code,
                "code_name": code_name,
                "source_file": str(p),
            }

            url = section_url(jurisdiction, law_code, section, src_url)
            doc_id = db.insert_document(
                source_url=url,
                raw_text=text,
                metadata=metadata,
            )

            if idx is not None and not db.get_chunks_for_doc(doc_id):
                n = idx.index_document(doc_id, text)
                total_indexed_chunks += n

            total_inserted += 1
            by_jurisdiction[jurisdiction] = by_jurisdiction.get(jurisdiction, 0) + 1

            if (i + 1) % 200 == 0:
                print(f"  ... {i + 1}/{len(files)}")

    stats = db.stats()
    print(
        f"\ninserted/upserted: {total_inserted}, "
        f"skipped: {total_skipped}, "
        f"new chunks indexed: {total_indexed_chunks}"
    )
    print("by jurisdiction:")
    for k in sorted(by_jurisdiction):
        print(f"  {k}: {by_jurisdiction[k]}")
    print(f"DB now has: {stats}")


if __name__ == "__main__":
    main()
