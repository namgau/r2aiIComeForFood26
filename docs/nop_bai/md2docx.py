"""Chuyển THUYET_MINH.md (tiêu đề, đoạn, danh sách, bảng, ảnh, khối code; **đậm** và `code`) sang .docx.
    python docs/nop_bai/md2docx.py <in.md> <out.docx>"""
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.shared import Cm, Pt

src, dst = Path(sys.argv[1]), Path(sys.argv[2])
doc = Document()
st = doc.styles["Normal"]
st.font.name, st.font.size = "Calibri", Pt(11)
for s in doc.sections:
    s.left_margin = s.right_margin = Cm(2)
INLINE = re.compile(r"(\*\*[^*]+\*\*|`[^`]+`)")


def runs(par, text):
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**"):
            par.add_run(part[2:-2]).bold = True
        elif part.startswith("`"):
            r = par.add_run(part[1:-1]); r.font.name = "Consolas"; r.font.size = Pt(9.5)
        else:
            par.add_run(part)


lines = src.read_text(encoding="utf-8").splitlines()
i = 0
while i < len(lines):
    ln = lines[i]
    if ln.startswith("```"):
        j = i + 1
        while j < len(lines) and not lines[j].startswith("```"):
            j += 1
        p = doc.add_paragraph()
        r = p.add_run("\n".join(lines[i + 1:j])); r.font.name = "Consolas"; r.font.size = Pt(9)
        i = j + 1
        continue
    if ln.startswith("|"):
        rows = []
        while i < len(lines) and lines[i].startswith("|"):
            cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                rows.append(cells)
            i += 1
        t = doc.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
        for r_i, row in enumerate(rows):
            for c_i, cell in enumerate(row[:len(rows[0])]):
                par = t.cell(r_i, c_i).paragraphs[0]
                runs(par, cell)
                for r in par.runs:
                    r.font.size = Pt(9.5)
                    if r_i == 0:
                        r.bold = True
        doc.add_paragraph()
        continue
    m = re.match(r"!\[[^\]]*\]\(([^)]+)\)", ln)
    if m:
        doc.add_picture(str(src.parent / m.group(1)), width=Cm(17))
    elif ln.startswith("#"):
        level = len(ln) - len(ln.lstrip("#"))
        doc.add_heading(ln.lstrip("#").strip(), level=min(level - 1, 3) if level > 1 else 0)
    elif re.match(r"\s*(- |\d+\. )", ln):
        indent = (len(ln) - len(ln.lstrip())) // 3
        numbered = bool(re.match(r"\s*\d+\. ", ln))
        style = ("List Number" if numbered else "List Bullet") + (" 2" if indent else "")
        p = doc.add_paragraph(style=style)
        runs(p, re.sub(r"^\s*(- |\d+\. )", "", ln))
    elif ln.strip():
        runs(doc.add_paragraph(), ln)
    i += 1
doc.save(dst)
print("saved", dst)
