"""Measure native text extraction, without exporting source text."""
from argparse import ArgumentParser
from pathlib import Path
import re
import sys
from xml.etree import ElementTree
from zipfile import ZipFile
from audit_retained_data import ROOT, OUT, load, write_csv

META = {
    "S01": ("Bùi Xuân Diệu", "Đại học Bách khoa Hà Nội, lưu hành nội bộ", "2017", "Giải tích", "calculus-dieu", "Cao"),
    "S02": ("Bùi Xuân Diệu", "Đại học Bách khoa Hà Nội, lưu hành nội bộ", "2009", "Giải tích", "calculus-dieu", "Cao"),
    "S03": ("Vũ Văn Giang (chủ biên)", "UNETI, lưu hành nội bộ", "2019", "Hệ thống thông tin", "mis", "Thấp"),
    "S04": ("Usha Rani Vyasulu Reddi", "APCICT/ESCAP", "", "CNTT và phát triển", "ict", "Thấp"),
    "S05": ("Nguyễn Huy Hoàng, Nguyễn Trung Đông", "Đại học Tài chính – Marketing", "2020", "Toán cao cấp", "ufm-math", "Cao"),
    "S06": ("Ban Tuyên giáo Trung ương, Bộ Giáo dục và Đào tạo", "Bản đề tháng 6/2019", "2019", "Lịch sử", "party-history-pdf", "Thấp"),
    "S07": ("Nguyễn Văn Hảo, Nguyễn Đình Kháng, Lê Danh Tốn (đồng chủ biên)", "Bộ Giáo dục và Đào tạo, tái bản lần 2", "", "Kinh tế chính trị", "political-economy", "Trung bình"),
    "S08": ("Trần Nguyễn Ngọc Anh Thư (chủ biên)", "Đại học Tài chính – Marketing", "2021", "Kinh tế vĩ mô", "ufm-macro", "Cao"),
    "S09": ("Nguyễn Đức Chương, Trần Quốc Kế, Nguyễn Duy Trí", "Nhà xuất bản Xây dựng", "2005", "Kỹ thuật thi công", "construction", "Chưa định lượng"),
    "S10": ("", "Bản DOCX nội bộ chưa công bố", "", "Lịch sử", "party-history-docx", "Thấp"),
}
NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
GREEK_OR_MATH = re.compile(r"[\u0370-\u03ff\u2200-\u22ff]")
CHAPTER = re.compile(r"^\s*chương\s+([0-9]+|[ivxlcdm]+)(?=\s|[.:\-]|$)", re.I | re.M)


def chunks(words, length, overlap):
    if not words:
        return 0
    return 1 + (max(0, words - length) + length - overlap - 1) // (length - overlap)


def main():
    parser = ArgumentParser()
    parser.add_argument("--pdf-module-path", type=Path)
    opts = parser.parse_args()
    if opts.pdf_module_path:
        sys.path.insert(0, str(opts.pdf_module_path))
    import pymupdf

    manifest = load(OUT / "data/dataset_manifest.json")
    rows = []
    for row in manifest["sources"]:
        src = ROOT / row["file"]
        author, publisher, year, field, family, formula_scope = META[row["document_id"]]
        pages = blank = tables = printable = None
        if src.suffix.lower() == ".pdf":
            with pymupdf.open(src) as doc:
                text_pages = [page.get_text() for page in doc]
                pages = len(text_pages)
                blank = sum(not text.strip() for text in text_pages)
                text = "\n".join(text_pages)
            extraction = "NO_NATIVE_TEXT" if blank == pages else "NATIVE_TEXT_AVAILABLE"
        else:
            with ZipFile(src) as doc:
                xml = ElementTree.fromstring(doc.read("word/document.xml"))
                tables = len(xml.findall(f".//{{{NS}}}tbl"))
                text = "\n".join("".join(t.text or "" for t in para.iter(f"{{{NS}}}t"))
                                 for para in xml.iter(f"{{{NS}}}p"))
            extraction = "DOCX_XML_TEXT"
        printable = sum(c.isprintable() or c.isspace() for c in text)
        words = len(text.split())
        headings = len({m.group(1).lower() for m in CHAPTER.finditer(text)})
        rows.append(dict(**row, authors=author, publisher=publisher, year=year, field=field,
                         source_family=family, physical_pdf_pages=pages, pages_without_native_text=blank,
                         chapter_numbers_detected=headings or None, native_extraction=extraction,
                         extractor_version=pymupdf.VersionBind if pages else "OOXML",
                         characters=len(text), whitespace_units=words, llm_token_count=None,
                         estimated_full_text_chunks_100_15=chunks(words, 100, 15),
                         estimated_full_text_chunks_350_60=chunks(words, 350, 60),
                         estimated_full_text_chunks_500_80=chunks(words, 500, 80),
                         math_symbols_native_text=len(GREEK_OR_MATH.findall(text)),
                         formula_intensity_exploratory=formula_scope, ooxml_tables=tables,
                         replacement_characters=text.count("\ufffd"), nonprintable_characters=len(text)-printable))
    write_csv("data/document_inventory.csv", rows)
    for row in rows:
        print(*[row[key] for key in ("document_id", "physical_pdf_pages", "pages_without_native_text",
                                     "characters", "whitespace_units", "chapter_numbers_detected",
                                     "ooxml_tables", "replacement_characters")], sep="\t")


if __name__ == "__main__":
    main()

