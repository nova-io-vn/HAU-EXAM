"""Validate explicitly reviewed local source anchors, recording only locations and hashes."""

from argparse import ArgumentParser
import csv
from hashlib import sha256
from pathlib import Path
import re
import sys
import unicodedata
from audit_retained_data import OUT, ROOT, write_json


def normal(value):
    return " ".join(unicodedata.normalize("NFC", value).casefold().split())


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--pdf-module-path", type=Path)
    parser.add_argument("--ocr-dir", required=True, type=Path)
    args = parser.parse_args()
    if args.pdf_module_path:
        sys.path.insert(0, str(args.pdf_module_path))
    import pymupdf
    with (OUT / "data/document_inventory.csv").open(encoding="utf-8-sig") as stream:
        paths = {d["document_id"]: ROOT / d["file"] for d in csv.DictReader(stream)}
    folder = OUT / "evaluation/bank430"
    reviewed = {}
    cache = {}
    for line in (folder / "source_anchor_checks.psv").read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        uid, doc, search_pages, verdict, phrase, explanation = line.split("|", 5)
        scope = "PHYSICAL_PDF_PAGE"
        if search_pages.startswith("OCR:"):
            filename, page_label = search_pages[4:].split("@")
            source = normal((args.ocr_dir / filename).read_text(encoding="utf-8-sig"))
            candidates = [(page_label, source)]
            scope = "RETAINED_OCR_WINDOW"
        else:
            if doc not in cache:
                with pymupdf.open(paths[doc]) as pdf:
                    cache[doc] = [normal(p.get_text()) for p in pdf]
            page_limits = [int(n) for n in re.findall(r"\d+", search_pages)]
            candidates = [(str(i), cache[doc][i - 1]) for i in range(page_limits[0], page_limits[-1] + 1)]
        matches = [(page, sha256(text.encode()).hexdigest()) for page, text in candidates if normal(phrase) in text]
        if len(matches) != 1:
            print(f"{uid} unresolved anchor, candidates={len(matches)}", file=sys.stderr)
            continue
        assert uid not in reviewed and verdict in {"SUPPORTS", "RELATED", "CONTRADICTS"}
        page, digest = matches[0]
        reviewed[uid] = dict(document_id=doc, physical_page_or_window=page, location_scope=scope,
                             source_support=verdict, explanation=explanation, source_text_sha256=digest,
                             shown_in_original_prompt=None)
    write_json("evaluation/bank430/source_anchor_checks.json", reviewed)
    print(f"{len(reviewed)} anchors resolved")


if __name__ == "__main__":
    main()
