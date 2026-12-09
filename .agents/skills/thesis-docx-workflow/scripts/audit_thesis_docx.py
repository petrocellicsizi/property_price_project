"""Reusable BME GTK thesis .docx structural, formatting, citation, and pre-upload auditor."""
import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

import docx

NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
}


def check_word_lock(docx_path: Path) -> bool:
    lock_file = docx_path.parent / f"~${docx_path.name[2:]}"
    alt_lock = docx_path.parent / f"~${docx_path.name}"
    return lock_file.exists() or alt_lock.exists()


def refresh_toc_with_word(docx_path: Path, export_pdf: Path | None = None) -> dict:
    if check_word_lock(docx_path):
        return {
            "status": "blocked",
            "message": f"Lock file detected for {docx_path.name}. Close Microsoft Word first.",
        }
    abs_docx = str(docx_path.resolve()).replace("'", "''")
    pdf_cmd = ""
    if export_pdf:
        abs_pdf = str(export_pdf.resolve()).replace("'", "''")
        pdf_cmd = f"$doc.ExportAsFixedFormat('{abs_pdf}', 17)\n"

    ps_script = f"""
$ErrorActionPreference = 'Stop'
$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {{
    $doc = $word.Documents.Open('{abs_docx}')
    foreach ($toc in $doc.TablesOfContents) {{
        $toc.Update()
    }}
    $doc.Fields.Update() | Out-Null
    $doc.Save()
    {pdf_cmd}
    $doc.Close($false)
    Write-Output 'OK'
}} finally {{
    $word.Quit()
}}
"""
    with tempfile.NamedTemporaryFile("w", suffix=".ps1", delete=False, encoding="utf-8") as tf:
        tf.write(ps_script)
        ps_path = tf.name
    try:
        proc = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", ps_path],
            capture_output=True,
            text=True,
            timeout=120,
        )
        return {
            "status": "ok" if proc.returncode == 0 else "error",
            "stdout": proc.stdout.strip(),
            "stderr": proc.stderr.strip(),
        }
    finally:
        try:
            os.unlink(ps_path)
        except OSError:
            pass


def audit_docx(docx_path: Path) -> dict:
    locked = check_word_lock(docx_path)
    read_path = docx_path
    tmp_copy = None
    if locked:
        # Read from a temp copy so auditing never fails or collides with Word
        fd, tmp_copy = tempfile.mkstemp(suffix=".docx")
        os.close(fd)
        shutil.copy2(docx_path, tmp_copy)
        read_path = Path(tmp_copy)

    try:
        report: dict = {
            "file": str(docx_path),
            "word_lock_detected": locked,
            "stats": {},
            "toc": [],
            "headings": {},
            "tables": {},
            "figures": {},
            "equations": {},
            "formatting_issues": {},
            "bibliography": {},
            "pre_upload_checks": {},
        }

        with zipfile.ZipFile(read_path, "r") as z:
            namelist = z.namelist()
            root = ET.fromstring(z.read("word/document.xml"))
            body = root.find("w:body", NS)
            children = list(body) if body is not None else []

            # TOC entries inside <w:sdt>
            toc_entries = []
            for el in children[:60]:
                if el.tag.endswith("}sdt"):
                    for p in el.findall(".//w:p", NS):
                        txt = "".join(t.text for t in p.findall(".//w:t", NS) if t.text)
                        if txt.strip():
                            toc_entries.append(txt.strip())
            report["toc"] = toc_entries

            # Native OMML math count
            omath = root.findall(".//m:oMath", NS)
            omath_para = root.findall(".//m:oMathPara", NS)

            # Character counts without spaces (body + math text)
            all_nospace = 0
            all_withspace = 0
            main_body_nospace = 0
            in_main = False
            for el in children:
                txt = "".join(t.text for t in el.findall(".//w:t", NS) if t.text)
                m_txt = "".join(t.text for t in el.findall(".//m:t", NS) if t.text)
                combined = txt + m_txt
                stripped = txt.strip()
                if re.match(r"^(?:1\.?\s+)?Bevezet[eé]s$", stripped, re.IGNORECASE):
                    in_main = True
                if stripped == "Irodalomjegyzék":
                    in_main = False
                all_withspace += len(combined)
                ns_len = len("".join(combined.split()))
                all_nospace += ns_len
                if in_main:
                    main_body_nospace += ns_len

            # Tracked changes & comments
            ins_count = len(root.findall(".//w:ins", NS))
            del_count = len(root.findall(".//w:del", NS))
            comments_count = 0
            if "word/comments.xml" in namelist:
                c_root = ET.fromstring(z.read("word/comments.xml"))
                comments_count = len(c_root.findall(".//w:comment", NS))

            # Inline images
            blips = root.findall(".//{http://schemas.openxmlformats.org/drawingml/2006/main}blip")

        doc = docx.Document(str(read_path))
        paras = [(i, p.style.name if p.style else "", p.text) for i, p in enumerate(doc.paragraphs)]

        report["stats"] = {
            "paragraphs": len(paras),
            "tables": len(doc.tables),
            "inline_images": len(blips),
            "chars_without_spaces_total": all_nospace,
            "chars_without_spaces_main_body": main_body_nospace,
            "chars_with_spaces_total": all_withspace,
            "bme_bsc_length_ok": 65_000 <= all_nospace <= 140_000,
        }

        # Headings analysis
        headings = []
        heading_punctuation_issues = []
        for i, style, text in paras:
            t = text.strip()
            if not t:
                continue
            sl = style.lower()
            if "heading" in sl or "címsor" in sl:
                headings.append({"para_idx": i, "style": style, "text": t})
                if t.endswith(".") or t.endswith(":"):
                    heading_punctuation_issues.append({"para_idx": i, "text": t})
        report["headings"] = {
            "count": len(headings),
            "punctuation_issues": heading_punctuation_issues,
            "items": headings,
        }

        # Section boundaries
        bib_start = next((i for i, _, t in paras if t.strip() == "Irodalomjegyzék"), None)
        app_start = next((i for i, _, t in paras if t.strip().startswith("Függelék")), None)
        body_end = bib_start if bib_start is not None else len(paras)

        body_text = "\n".join(t for _, _, t in paras[:body_end])
        table_text = "\n".join(
            cell.text for tbl in doc.tables for row in tbl.rows for cell in row.cells
        )
        searchable_text = body_text + "\n" + table_text

        # Tables & figures captions + references
        table_captions = []
        figure_captions = []
        for i, _, text in paras:
            t = text.strip()
            tm = re.match(r"^(\d+)\.\s*táblázat\s*[:.]?\s*(.*)$", t, re.IGNORECASE)
            if tm:
                table_captions.append({"num": int(tm.group(1)), "para_idx": i, "text": t})
            fm = re.match(r"^(\d+)\.\s*ábra\s*[:.]?\s*(.*)$", t, re.IGNORECASE)
            if fm:
                figure_captions.append({"num": int(fm.group(1)), "para_idx": i, "text": t})

        unreferenced_tables = []
        for tc in table_captions:
            n = tc["num"]
            # Look for references outside the caption paragraph itself
            other_text = "\n".join(
                t for idx, _, t in paras[:body_end] if idx != tc["para_idx"]
            )
            if not re.search(rf"\b{n}\.\s*táblázat", other_text, re.IGNORECASE):
                unreferenced_tables.append(tc)

        unreferenced_figures = []
        for fc in figure_captions:
            n = fc["num"]
            other_text = "\n".join(
                t for idx, _, t in paras[:body_end] if idx != fc["para_idx"]
            )
            if not re.search(rf"\b{n}\.\s*ábr[aá]", other_text, re.IGNORECASE):
                unreferenced_figures.append(fc)

        relative_refs = []
        rel_pat = re.compile(
            r"\b(?:az\s+alábbi|a\s+következő|a\s+fenti)\s+(?:ábr[aá]|táblázat)",
            re.IGNORECASE,
        )
        for i, _, text in paras[:body_end]:
            if rel_pat.search(text):
                relative_refs.append({"para_idx": i, "excerpt": text.strip()[:140]})

        report["tables"] = {
            "caption_count": len(table_captions),
            "unreferenced": unreferenced_tables,
            "captions": table_captions,
        }
        report["figures"] = {
            "caption_count": len(figure_captions),
            "unreferenced": unreferenced_figures,
            "captions": figure_captions,
        }

        # Equations & raw underscores / space-separated HUF numbers
        raw_underscores = []
        space_nums_prose = []
        for i, _, text in paras[:body_end]:
            t = text.strip()
            if not t:
                continue
            cleaned = re.sub(r"[\w/.-]+\.py\b|build_dynamic_scenarios|https?://\S+", "", t)
            if "_" in cleaned:
                raw_underscores.append({"para_idx": i, "excerpt": t[:120]})
            m = re.findall(r"\b\d{1,3}(?: \d{3})+\b", t)
            if m:
                space_nums_prose.append({"para_idx": i, "matches": m, "excerpt": t[:100]})

        space_nums_tables = []
        for ti, tbl in enumerate(doc.tables, 1):
            for ri, row in enumerate(tbl.rows):
                for ci, cell in enumerate(row.cells):
                    m = re.findall(r"\b\d{1,3}(?: \d{3})+\b", cell.text)
                    if m:
                        space_nums_tables.append({"table": ti, "row": ri, "col": ci, "matches": m})

        report["equations"] = {
            "native_omml_inline_or_block_count": len(omath),
            "native_omml_display_para_count": len(omath_para),
        }
        report["formatting_issues"] = {
            "relative_fig_table_refs": relative_refs,
            "raw_underscores_in_prose": raw_underscores,
            "space_separated_numbers_prose": space_nums_prose,
            "space_separated_numbers_tables": space_nums_tables,
        }

        # Bibliography check
        bib_items = []
        uncited_bib = []
        order_warnings = []
        if bib_start is not None:
            bib_end = app_start if (app_start and app_start > bib_start) else len(paras)
            bib_items = [t.strip() for _, _, t in paras[bib_start + 1 : bib_end] if t.strip()]
            # Check alphabetical order on non-law entries
            author_keys = []
            for entry in bib_items:
                if re.match(r"^\d", entry):
                    continue
                first_tok = entry.split("(")[0].strip()
                author_keys.append(first_tok)
                # Extract surname (stripping Hungarian initials like "Banai Á." -> "Banai") or org name + year
                ym = re.search(r"\((\d{4}[a-z]?)\)", entry)
                raw_author = re.split(r"[,(\[]", first_tok)[0].strip()
                # Strip trailing single/digraph initials like "Á.", "Cs.", "Gy."
                surname = re.sub(r"(?:\s+[A-ZÁÉÍÓÖŐÚÜŰ][a-záéíóöőúüű]?\.)+$", "", raw_author).strip() or raw_author
                if ym and surname:
                    yr = ym.group(1)
                    if surname.lower() not in searchable_text.lower() or yr not in searchable_text:
                        uncited_bib.append({"entry": entry[:140], "surname": surname, "year": yr})
            for a, b in zip(author_keys, author_keys[1:]):
                if a.lower() > b.lower():
                    order_warnings.append([a, b])

        report["bibliography"] = {
            "bib_start_para": bib_start,
            "entry_count": len(bib_items),
            "alphabetical_warnings": order_warnings,
            "potentially_uncited_in_body": uncited_bib,
        }

        report["pre_upload_checks"] = {
            "tracked_insertions": ins_count,
            "tracked_deletions": del_count,
            "unresolved_comments": comments_count,
            "clean_for_submission": (ins_count == 0 and del_count == 0 and comments_count == 0),
        }

        return report
    finally:
        if tmp_copy:
            try:
                os.unlink(tmp_copy)
            except OSError:
                pass


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit and maintain BME GTK thesis .docx")
    parser.add_argument("--docx", required=True, help="Path to thesis .docx file")
    parser.add_argument("--out", help="Write full JSON audit report to this file")
    parser.add_argument("--refresh-toc", action="store_true", help="Refresh TOC & fields via Word COM")
    parser.add_argument("--export-pdf", help="Optional PDF path when using --refresh-toc")
    args = parser.parse_args()

    docx_path = Path(args.docx)
    if not docx_path.is_file():
        print(f"ERROR: File not found: {docx_path}", file=sys.stderr)
        return 1

    if args.refresh_toc:
        res = refresh_toc_with_word(docx_path, Path(args.export_pdf) if args.export_pdf else None)
        print(f"TOC refresh result: {res['status']} {res.get('message', '') or res.get('stderr', '')}".strip())
        if res["status"] != "ok":
            return 1

    report = audit_docx(docx_path)

    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"Audit JSON written to: {out_path}")

    s = report["stats"]
    fi = report["formatting_issues"]
    pre = report["pre_upload_checks"]
    bib = report["bibliography"]
    print(
        f"Summary | Lock={report['word_lock_detected']} | "
        f"Chars(no-space)={s['chars_without_spaces_total']} (OK={s['bme_bsc_length_ok']}) | "
        f"TOC={len(report['toc'])} | Tables={s['tables']} (unref={len(report['tables']['unreferenced'])}) | "
        f"Figs={report['figures']['caption_count']} (unref={len(report['figures']['unreferenced'])}) | "
        f"OMML={report['equations']['native_omml_inline_or_block_count']} | "
        f"RelRefs={len(fi['relative_fig_table_refs'])} | "
        f"Underscores={len(fi['raw_underscores_in_prose'])} | "
        f"SpaceNums(prose/tbl)={len(fi['space_separated_numbers_prose'])}/{len(fi['space_separated_numbers_tables'])} | "
        f"Bib={bib['entry_count']} (uncited?={len(bib['potentially_uncited_in_body'])}) | "
        f"PreUploadClean={pre['clean_for_submission']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
