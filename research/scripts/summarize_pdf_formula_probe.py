"""Summarize manual visual comparison and extracted-text checks for eight formula blocks."""

from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from audit_retained_data import OUT, write_csv, write_json


def metrics(file):
    raw = file.read_bytes()
    text = raw.decode("utf-8-sig")
    return len(text), sum(0xE000 <= ord(c) <= 0xF8FF for c in text), sha256(raw).hexdigest()


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument("pdfbox", type=Path)
    p.add_argument("pymupdf", type=Path)
    args = p.parse_args()
    rows = []
    for line in (OUT / "experiments/phase07/pdf_formula_reference.psv").read_text(encoding="utf-8").splitlines():
        if line.startswith("#") or not line:
            continue
        doc, page, ref, box_status, mu_status, origin, notes = line.split("|", 6)
        box_len, box_pua, box_hash = metrics(args.pdfbox / doc / f"{page}.txt")
        mupdf_len, mupdf_pua, mupdf_hash = metrics(args.pymupdf / f"{doc}-{page}.txt")
        rows.append(dict(document_id=doc, physical_page=int(page), visual_reference=ref,
                         pdfbox_status=box_status, pymupdf_status=mu_status, primary_failure_origin=origin,
                         pdfbox_characters=box_len, pymupdf_characters=mupdf_len,
                         pdfbox_private_use_characters=box_pua, pymupdf_private_use_characters=mupdf_pua,
                         pdfbox_text_sha256=box_hash, pymupdf_text_sha256=mupdf_hash, note=notes))
    assert len(rows) == 8
    report = dict(blocks=len(rows), documents=len(set(x["document_id"] for x in rows)), pdfbox="3.0.5",
                  pdfbox_status=dict(Counter(x["pdfbox_status"] for x in rows)),
                  pymupdf_status=dict(Counter(x["pymupdf_status"] for x in rows)),
                  known_source_typos=sum(x["primary_failure_origin"] == "SOURCE_AND_EXTRACTION" for x in rows))
    write_csv("tables/pdf_formula_probe.csv", rows)
    write_json("statistics/pdf_formula_probe.json", report)
    print(report)


if __name__ == "__main__":
    main()
