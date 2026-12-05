# Validates web/files.js (TinyFiles): pure-JS .py/.md/.csv/.docx/.xlsx/.pdf generation
import io
import json
import shutil
import subprocess
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
FILES_JS = ROOT / "web" / "files.js"


def _run_tiny_files(js_expr: str):
    code = f"const TinyFiles = require({json.dumps(str(FILES_JS))});\n{js_expr}"
    r = subprocess.run(["node", "-e", code], capture_output=True, text=True, check=True)
    return json.loads(r.stdout)


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_files_js_syntax():
    r = subprocess.run(["node", "--check", str(FILES_JS)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_filename_format_and_inline_detection():
    res = _run_tiny_files("""
    console.log(JSON.stringify({
      pyName: TinyFiles.guessFilename("def binary_search(arr, x):\\n  pass", "python", "write binary search"),
      sqlName: TinyFiles.guessFilename("SELECT * FROM students;", "sql", "get students"),
      fmtPdf: TinyFiles.detectRequestedFormat("convert this answer to pdf please"),
      fmtDocx: TinyFiles.detectRequestedFormat("make a word docx document"),
      fmtXlsx: TinyFiles.detectRequestedFormat("export this table to excel"),
      fmtMd: TinyFiles.detectRequestedFormat("save as .md markdown file"),
      fmtPy: TinyFiles.detectRequestedFormat("make a python file"),
      fmtRs: TinyFiles.detectRequestedFormat("create a rust file"),
      fmtJava: TinyFiles.detectRequestedFormat("export Helper.java file"),
      fmtHtml: TinyFiles.detectRequestedFormat("make an html file"),
      fmtPs1: TinyFiles.detectRequestedFormat("write a powershell script"),
      goName: TinyFiles.guessFilename("package main\\nfunc calcTax() {}", "golang", "calculate gst"),
      cppName: TinyFiles.guessFilename("int main(){return 0;}", "c++", "quicksort in cpp"),
      csExt: TinyFiles.extensionForLang("c#"),
      ktExt: TinyFiles.extensionForLang("kotlin"),
      reqRust: TinyFiles.detectFileRequest("make a rust file"),
      reqKt: TinyFiles.detectFileRequest("create Main.kt file"),
      reqXlsx: TinyFiles.detectFileRequest("convert to excel sheet"),
      reqQuestion: TinyFiles.detectFileRequest("what is a python file?"),
      inlineYes: TinyFiles.wantsInlineCode("write binary search and show it here"),
      inlineNo: TinyFiles.wantsInlineCode("write binary search"),
    }));
    """)
    assert res["pyName"] == "binary_search.py"
    assert res["sqlName"] == "get_students.sql"
    assert res["fmtPdf"] == "pdf"
    assert res["fmtDocx"] == "docx"
    assert res["fmtXlsx"] == "xlsx"
    assert res["fmtMd"] == "md"
    assert res["fmtPy"] == "py"
    assert res["fmtRs"] == "rs"
    assert res["fmtJava"] == "java"
    assert res["fmtHtml"] == "html"
    assert res["fmtPs1"] == "ps1"
    assert res["goName"] == "calctax.go"
    assert res["cppName"] == "quicksort.cpp"
    assert res["csExt"] == "cs"
    assert res["ktExt"] == "kt"
    assert res["reqRust"] == {"kind": "code", "ext": "rs"}
    assert res["reqKt"] == {"kind": "code", "ext": "kt"}
    assert res["reqXlsx"] == {"kind": "table", "format": "xlsx", "ext": "xlsx"}
    assert res["reqQuestion"] is None
    assert res["inlineYes"] is True
    assert res["inlineNo"] is False


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_docx_generates_valid_ooxml_zip():
    raw_bytes = _run_tiny_files("""
    const b = TinyFiles.buildDocxBytes("# Constitution of India\\n\\n- **Article 14**: Equality\\n- `Article 21`: Life", "Polity Notes");
    console.log(JSON.stringify(Array.from(b)));
    """)
    data = bytes(raw_bytes)
    with zipfile.ZipFile(io.BytesIO(data), "r") as zf:
        assert zf.testzip() is None
        names = set(zf.namelist())
        assert {"[Content_Types].xml", "_rels/.rels", "word/document.xml"}.issubset(names)
        for name in names:
            ET.fromstring(zf.read(name))
        doc_xml = zf.read("word/document.xml").decode("utf-8")
        assert "Polity Notes" in doc_xml
        assert "Constitution of India" in doc_xml
        assert "Article 21" in doc_xml


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_xlsx_generates_valid_ooxml_workbook():
    raw_bytes = _run_tiny_files("""
    const md = "| State | Capital | Year |\\n|---|---|---|\\n| Maharashtra | Mumbai | 1960 |\\n| Karnataka | Bengaluru | 1956 |";
    const b = TinyFiles.buildXlsxBytes(md, "States");
    console.log(JSON.stringify(Array.from(b)));
    """)
    data = bytes(raw_bytes)
    with zipfile.ZipFile(io.BytesIO(data), "r") as zf:
        assert zf.testzip() is None
        names = set(zf.namelist())
        assert {"[Content_Types].xml", "xl/workbook.xml", "xl/worksheets/sheet1.xml", "xl/styles.xml"}.issubset(names)
        for name in names:
            ET.fromstring(zf.read(name))
        sheet_xml = zf.read("xl/worksheets/sheet1.xml").decode("utf-8")
        assert "Maharashtra" in sheet_xml
        assert "Mumbai" in sheet_xml
        assert "<v>1960</v>" in sheet_xml


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_pdf_generates_valid_multipage_pdf():
    lines = "\n".join([f"{i}. Item number {i} costs ₹{i * 100}" for i in range(1, 70)])
    raw_bytes = _run_tiny_files(f"""
    const b = TinyFiles.buildPdfBytes({json.dumps(lines)}, "India Budget Report");
    console.log(JSON.stringify(Array.from(b)));
    """)
    pdf_bytes = bytes(raw_bytes)
    text = pdf_bytes.decode("latin1")
    assert text.startswith("%PDF-1.4\n")
    assert text.endswith("%%EOF\n")
    assert "/Count 2" in text  # 70 lines + title split cleanly across 2 A4 pages
    assert "Rs. 100" in text
    assert "xref\n" in text
    # Verify recorded xref offset actually points to 'xref\n'
    m_off = int(text.split("startxref\n")[1].split("\n")[0])
    assert text[m_off:m_off + 5] == "xref\n"


@pytest.mark.skipif(shutil.which("node") is None, reason="node is not installed")
def test_docx_and_pdf_clean_tables_and_links():
    raw = _run_tiny_files("""
    const md = "## Portal Summary\\n| Name | Site |\\n| :--- | :--- |\\n| [UIDAI](https://uidai.gov.in) | Aadhaar |\\n---";
    const docx = Array.from(TinyFiles.buildDocxBytes(md, "Guide"));
    const pdf = Array.from(TinyFiles.buildPdfBytes(md, "Guide"));
    console.log(JSON.stringify({ docx, pdf }));
    """)
    with zipfile.ZipFile(io.BytesIO(bytes(raw["docx"])), "r") as zf:
        doc_xml = zf.read("word/document.xml").decode("utf-8")
        assert "UIDAI (https://uidai.gov.in)" in doc_xml
        assert ":---" not in doc_xml
    pdf_txt = bytes(raw["pdf"]).decode("latin1")
    assert "UIDAI \\(https://uidai.gov.in\\)" in pdf_txt
    assert ":---" not in pdf_txt
