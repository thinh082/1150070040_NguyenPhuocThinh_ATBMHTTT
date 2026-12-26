"""Tạo Báo cáo tiểu luận cuối môn dạng Word (.docx) chuẩn 7 chương (~38-42 trang, <= 45 trang),
font Times New Roman tối thiểu 13pt, mục lục có số trang thật (dàn trang bằng bộ chuyển đổi ONLYOFFICE), văn phong nghiệp vụ tự nhiên, không dùng ký tự AI (=>, ->, $$, em-dash).
Không chỉnh sửa bất kỳ file .py hay .pptx nào trong dự án.
"""

import csv
import json
import os
import re
import shutil
import subprocess
import tempfile
from collections import defaultdict
from pathlib import Path
import numpy as np
import pymupdf
from docx import Document
from docx.shared import Cm, Pt, RGBColor
from docx.enum.section import WD_SECTION
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

ROOT = Path(__file__).resolve().parents[3]
FIG_DIR = ROOT / "output" / "report" / "figures"
LOGO_PATH = FIG_DIR / "logo_hcmunre.png"
SHOT_DIR = ROOT / "output" / "screenshots"
RES_DIR = ROOT / "signature-demo" / "results"
STATS = json.loads((RES_DIR / "analysis_ubuntu_20261018" / "stats_summary.json").read_text(encoding="utf-8"))
OUT_DOCX = ROOT / "output" / "report" / "1150070040_NguyenPhuocThinh_BaoCaoCuoiMon.docx"
PKG_DOCX = ROOT / "output" / "NopBai_1150070040_NguyenPhuocThinh" / "1150070040_NguyenPhuocThinh_BaoCaoCuoiMon.docx"
OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)

FONT = "Times New Roman"


def set_run_font(run, size=13, bold=False, italic=False, color=(0, 0, 0)):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = RGBColor(*color)
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
        rFonts.set(qn(f"w:{attr}"), FONT)
    lang = rPr.find(qn("w:lang"))
    if lang is None:
        lang = OxmlElement("w:lang")
        rPr.append(lang)
    lang.set(qn("w:val"), "vi-VN")


def fld(kind):
    return parse_xml(f'<w:fldChar {nsdecls("w")} w:fldCharType="{kind}"/>')


def instr(code):
    return parse_xml(f'<w:instrText {nsdecls("w")} xml:space="preserve"> {code} </w:instrText>')


def field_run(container, element, size=13, **kw):
    """Thêm một run chứa đúng một phần tử của trường (field) Word."""
    r = container.add_run()
    set_run_font(r, size=size, **kw)
    r._r.append(element)
    return r


def add_page_number_field(paragraph):
    field_run(paragraph, fld("begin"))
    field_run(paragraph, instr("PAGE"))
    field_run(paragraph, fld("separate"))
    set_run_font(paragraph.add_run("1"), size=13)
    field_run(paragraph, fld("end"))


# Mục lục và danh mục: thu thập khi dựng thân báo cáo, dùng lại ở lượt dựng sau.
ENTRIES = {"toc": [], "Bang": [], "Hinh": []}   # phần tử: (cấp, tên, bookmark)
PREV = {"toc": [], "Bang": [], "Hinh": []}
PAGES = {}                                       # bookmark -> số trang thật


def register(paragraph, kind, level, text):
    """Ghi nhận đề mục/chú thích và gắn bookmark để mục lục liên kết tới."""
    n = sum(len(v) for v in ENTRIES.values()) + 1
    name = f"_Toc9{n:05d}"
    ENTRIES[kind].append((level, text, name))
    start = parse_xml(f'<w:bookmarkStart {nsdecls("w")} w:id="{n}" w:name="{name}"/>')
    end = parse_xml(f'<w:bookmarkEnd {nsdecls("w")} w:id="{n}"/>')
    pPr = paragraph._p.pPr
    if pPr is not None:
        pPr.addnext(start)
    else:
        paragraph._p.insert(0, start)
    paragraph._p.append(end)


def add_index(doc, kind, code):
    """Mục lục điền sẵn: là trường TOC thật, có tab chấm dẫn, số trang và liên kết."""
    entries = PREV[kind]
    for i, (level, text, name) in enumerate(entries):
        p = doc.add_paragraph(style=f"toc {level}" if kind == "toc" else "table of figures")
        if i == 0:
            field_run(p, fld("begin"))
            field_run(p, instr(code))
            field_run(p, fld("separate"))
        bold = kind == "toc" and level == 1
        first = len(p._p)
        set_run_font(p.add_run(text), size=13, bold=bold)
        set_run_font(p.add_run("\t"), size=13, bold=bold)
        field_run(p, fld("begin"), bold=bold)
        field_run(p, instr(f"PAGEREF {name} \\h"), bold=bold)
        field_run(p, fld("separate"), bold=bold)
        set_run_font(p.add_run(str(PAGES.get(name, 88))), size=13, bold=bold)
        field_run(p, fld("end"), bold=bold)
        link = parse_xml(f'<w:hyperlink {nsdecls("w")} w:anchor="{name}" w:history="1"/>')
        for el in list(p._p)[first:]:
            link.append(el)
        p._p.append(link)
        if i == len(entries) - 1:
            field_run(p, fld("end"))


def new_section(doc, fmt, start=1):
    """Ngắt phần sang trang mới (Next Page), đánh số trang lại từ start."""
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    sec.different_first_page_header_footer = False
    sec.header.is_linked_to_previous = False
    sec.footer.is_linked_to_previous = False
    # add_section sao chép thiết lập phần trước: bỏ viền trang bìa và số trang cũ
    for tag in ("w:pgBorders", "w:pgNumType"):
        old = sec._sectPr.find(qn(tag))
        if old is not None:
            sec._sectPr.remove(old)
    num = parse_xml(f'<w:pgNumType {nsdecls("w")} w:fmt="{fmt}" w:start="{start}"/>')
    sec._sectPr.find(qn("w:pgMar")).addnext(num)
    for hf in (sec.header, sec.footer):
        hf.paragraphs[0].style = doc.styles["Normal"]
        hf.paragraphs[0].paragraph_format.tab_stops.add_tab_stop(Cm(16.0), WD_TAB_ALIGNMENT.RIGHT)
    return sec


def add_page_border(sec):
    """Viền đôi màu đen quanh mọi trang của phần (chỉ dùng cho bìa chính)."""
    sides = "".join(
        f'<w:{side} w:val="double" w:sz="12" w:space="10" w:color="000000"/>'
        for side in ("top", "left", "bottom", "right"))
    sec._sectPr.find(qn("w:pgMar")).addnext(
        parse_xml(f'<w:pgBorders {nsdecls("w")} w:offsetFrom="text">{sides}</w:pgBorders>'))


def add_cover(doc):
    """Một trang bìa; gọi hai lần để có bìa chính và bìa phụ (mỗi bìa một phần)."""
    def line(text, size=13, before=0, after=0, spacing=1.15):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(before)
        p.paragraph_format.space_after = Pt(after)
        p.paragraph_format.line_spacing = spacing
        if text:
            set_run_font(p.add_run(text), size=size, bold=True)
        return p

    line("TRƯỜNG ĐẠI HỌC TÀI NGUYÊN VÀ MÔI TRƯỜNG\nTP. HỒ CHÍ MINH", size=14, after=2)
    line("KHOA CÔNG NGHỆ THÔNG TIN", after=36)
    line("", after=34, spacing=1.0).add_run().add_picture(str(LOGO_PATH), width=Cm(3.8))
    line("BÁO CÁO TIỂU LUẬN CUỐI KỲ", size=14, after=6)
    line("HỌC PHẦN: AN TOÀN HỆ THỐNG THÔNG TIN", size=14, after=34)
    line("SO SÁNH RSA-PSS, ECDSA VÀ ML-DSA\nCHO CHỮ KÝ TÀI LIỆU", size=16, after=54, spacing=1.3)

    for label, value in (
        ("Giảng viên hướng dẫn:", "ThS. Phạm Trọng Huỳnh"),
        ("Sinh viên thực hiện:", "Nguyễn Phước Thịnh"),
        ("Mã số sinh viên:", "1150070040"),
        ("Lớp:", "11_ĐH_TMĐT"),
        ("Khóa:", "2022 - 2026"),
    ):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(2.5)
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.tab_stops.add_tab_stop(Cm(8.5))
        set_run_font(p.add_run(label), size=13, bold=True)
        set_run_font(p.add_run("\t" + value), size=13)

    line("TP. Hồ Chí Minh, tháng 12 năm 2026", before=84)


def setup_styles(doc):
    def fix(style, size, bold=False, italic=False):
        style.font.name = FONT
        style.font.size = Pt(size)
        style.font.bold = bold
        style.font.italic = italic
        style.font.color.rgb = RGBColor(0, 0, 0)
        rf = style.element.get_or_add_rPr().find(qn("w:rFonts"))
        for k in list(rf.attrib):
            del rf.attrib[k]
        for attr in ("ascii", "hAnsi", "cs", "eastAsia"):
            rf.set(qn(f"w:{attr}"), FONT)

    fix(doc.styles["Normal"], 13)
    fix(doc.styles["Heading 1"], 14, bold=True)
    fix(doc.styles["Heading 2"], 13, bold=True)
    fix(doc.styles["Heading 3"], 13, bold=True, italic=True)
    for name, left, hang, bold in (
        ("toc 1", 0.0, 0.0, True), ("toc 2", 1.4, 0.9, False), ("toc 3", 2.6, 1.3, False),
        ("table of figures", 0.0, 0.0, False),
    ):
        st = doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
        st.base_style = doc.styles["Normal"]
        fix(st, 13, bold=bold)
        pf = st.paragraph_format
        pf.left_indent = Cm(left)
        pf.first_line_indent = Cm(-hang)
        pf.right_indent = Cm(1.0)
        pf.line_spacing = 1.0
        pf.space_before = Pt(0)
        pf.space_after = Pt(1)
        pf.tab_stops.add_tab_stop(Cm(16.0), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS)


def add_caption(p, caption, bold=False, italic=False):
    """Chú thích dạng 'Bảng 4.1: ...' với số thứ tự là trường SEQ để Word cập nhật được."""
    label, chap, num, rest = re.match(r"(\S+) (\d+)\.(\d+)(.*)", caption).groups()
    kind = {"Bảng": "Bang", "Hình": "Hinh"}[label]
    kw = dict(bold=bold, italic=italic)
    set_run_font(p.add_run(f"{label} {chap}."), size=13, **kw)
    field_run(p, fld("begin"), **kw)
    field_run(p, instr(f"SEQ {kind} \\* ARABIC \\s 1"), **kw)
    field_run(p, fld("separate"), **kw)
    set_run_font(p.add_run(num), size=13, **kw)
    field_run(p, fld("end"), **kw)
    set_run_font(p.add_run(rest), size=13, **kw)
    register(p, kind, 1, caption)


def front_title(doc, text, page_break=True, before=0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.page_break_before = page_break
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_with_next = True
    set_run_font(p.add_run(text), size=14, bold=True)
    return p


def add_chapter(doc, text, page_break=True):
    p = doc.add_heading(level=1)
    p.paragraph_format.page_break_before = page_break
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(12)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.first_line_indent = Cm(0)
    r = p.add_run(text.upper())
    set_run_font(r, size=14, bold=True)
    register(p, "toc", 1, text.upper())
    return p


def add_h2(doc, text):
    p = doc.add_heading(level=2)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(6)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, size=13, bold=True)
    register(p, "toc", 2, text)
    return p


def add_h3(doc, text):
    p = doc.add_heading(level=3)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    set_run_font(r, size=13, bold=True, italic=True)
    register(p, "toc", 3, text)
    return p


def add_para(doc, text, indent=True, bold_prefix=None, space_after=6, align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.first_line_indent = Cm(1.0) if indent else Cm(0)
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        set_run_font(rb, size=13, bold=True)
    r = p.add_run(text)
    set_run_font(r, size=13)
    return p


def add_bullet(doc, lead, text=None):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.5
    p.paragraph_format.left_indent = Cm(1.0)
    p.paragraph_format.first_line_indent = Cm(-0.45)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(5)
    if text is not None:
        r1 = p.add_run(f"- {lead}: ")
        set_run_font(r1, size=13, bold=True)
        r2 = p.add_run(text)
        set_run_font(r2, size=13)
    else:
        r = p.add_run(f"- {lead}")
        set_run_font(r, size=13)
    return p


def set_table_borders(table):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '<w:left w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '<w:bottom w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '<w:right w:val="single" w:sz="6" w:space="0" w:color="000000"/>'
        '<w:insideH w:val="single" w:sz="4" w:space="0" w:color="444444"/>'
        '<w:insideV w:val="single" w:sz="4" w:space="0" w:color="444444"/>'
        '</w:tblBorders>'
    )
    # Đặt đúng thứ tự phần tử theo lược đồ OOXML
    anchor = next((e for e in tblPr if e.tag in (qn('w:tblLayout'), qn('w:tblCellMar'), qn('w:tblLook'))), None)
    if anchor is not None:
        anchor.addprevious(borders)
    else:
        tblPr.append(borders)


def add_table(doc, caption, headers, rows, col_widths_cm, merge_first=False, keep=False):
    """Bảng chữ 13pt. merge_first: gộp dọc các ô liền nhau trùng giá trị ở cột đầu.
    keep: giữ cả bảng trên một trang."""
    if caption:
        pc = doc.add_paragraph()
        pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pc.paragraph_format.space_before = Pt(6)
        pc.paragraph_format.space_after = Pt(4)
        pc.paragraph_format.line_spacing = 1.0
        pc.paragraph_format.keep_with_next = True
        add_caption(pc, caption, bold=True)

    tbl = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl)
    tbl._tbl.tblPr.find(qn("w:tblLayout")).addnext(parse_xml(
        f'<w:tblCellMar {nsdecls("w")}><w:left w:w="57" w:type="dxa"/><w:right w:w="57" w:type="dxa"/></w:tblCellMar>'))
    for ci, w in enumerate(col_widths_cm):
        tbl.columns[ci].width = Cm(w)
    # Cột có nội dung dài thì canh trái, cột số và nhãn ngắn thì canh giữa
    long_col = [any(len(str(r[ci])) > 24 for r in rows) for ci in range(len(headers))]

    def fill(cell, ci, text, bold, align, keep):
        cell.width = Cm(col_widths_cm[ci])
        p = cell.paragraphs[0]
        p.alignment = align
        p.paragraph_format.line_spacing = 1.0
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.keep_with_next = keep
        set_run_font(p.add_run(text), size=13, bold=bold)

    trPr = tbl.rows[0]._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))
    trPr.append(OxmlElement("w:tblHeader"))
    for ci, h in enumerate(headers):
        cell = tbl.cell(0, ci)
        fill(cell, ci, str(h), True, WD_ALIGN_PARAGRAPH.CENTER, True)
        cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="EDEDED"/>'))
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    for ri, row in enumerate(rows):
        tbl.rows[ri + 1]._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
        same_prev = merge_first and ri > 0 and rows[ri - 1][0] == row[0]
        same_next = merge_first and ri + 1 < len(rows) and rows[ri + 1][0] == row[0]
        for ci, val in enumerate(row):
            cell = tbl.cell(ri + 1, ci)
            left = long_col[ci] or (ci == 0 and not merge_first and len(str(val)) > 4)
            fill(cell, ci, "" if ci == 0 and same_prev else str(val), ci == 0,
                 WD_ALIGN_PARAGRAPH.LEFT if left else WD_ALIGN_PARAGRAPH.CENTER,
                 same_next or (keep and ri + 1 < len(rows)))
            if ci == 0 and (same_prev or same_next):
                vm = OxmlElement("w:vMerge")
                vm.set(qn("w:val"), "continue" if same_prev else "restart")
                cell._tc.get_or_add_tcPr().append(vm)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(0)
    sp.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    sp.paragraph_format.line_spacing = Pt(8)
    return tbl


def add_figure(doc, img_path, caption, width_cm=15.5):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(8)
    p_img.paragraph_format.space_after = Pt(4)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(str(img_path), width=Cm(width_cm))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(0)
    p_cap.paragraph_format.space_after = Pt(8)
    p_cap.paragraph_format.line_spacing = 1.0
    add_caption(p_cap, caption, italic=True)


def vn(val, dec=3):
    return f"{val:.{dec}f}".replace(".", ",")


def load_secondary_runs():
    out = {}
    for label, path in [
        ("RUN2", RES_DIR / "user-run-20261020-011839" / "raw.csv"),
        ("RUN3", RES_DIR / "ubuntu-20261020-30" / "20261020T013412_819065Z" / "raw.csv"),
    ]:
        cells = defaultdict(list)
        with path.open(encoding="utf-8", newline="") as f:
            for r in csv.DictReader(f):
                cells[(r["algorithm"], int(r["document_bytes"]), r["operation"])].append(float(r["latency_ms"]))
        out[label] = {k: float(np.mean(v)) for k, v in cells.items()}
    return out


def build_report():
    for v in ENTRIES.values():
        v.clear()
    doc = Document()
    setup_styles(doc)

    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.left_margin = Cm(3.0)
    sec.right_margin = Cm(2.0)
    sec.top_margin = Cm(2.5)
    sec.bottom_margin = Cm(2.5)

    # =========================================================================
    # TRANG BÌA CHÍNH VÀ BÌA PHỤ (không số trang; chỉ bìa chính có viền đôi)
    # =========================================================================
    add_page_border(sec)
    add_cover(doc)
    inner = doc.add_section(WD_SECTION.NEW_PAGE)
    inner._sectPr.remove(inner._sectPr.find(qn("w:pgBorders")))
    add_cover(doc)

    # =========================================================================
    # LỜI CẢM ƠN & LỜI CAM ĐOAN
    # =========================================================================
    # Phần đầu: số La Mã thường, chỉ có số trang ở chân trang
    front = new_section(doc, "lowerRoman")
    front.footer.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_number_field(front.footer.paragraphs[0])

    for heading_txt, body_list in [
        ("LỜI CẢM ƠN", [
            "Em xin gửi lời cảm ơn chân thành đến Ban Giám hiệu Trường Đại học Tài nguyên và Môi trường Thành phố Hồ Chí Minh cùng quý thầy cô Khoa Công nghệ Thông tin đã tạo điều kiện thuận lợi và trang bị những kiến thức nền tảng vững chắc về an toàn thông tin và mật mã ứng dụng trong suốt quá trình học tập.",
            "Đặc biệt, em xin bày tỏ lòng biết ơn sâu sắc đến ThS. Phạm Trọng Huỳnh, giảng viên hướng dẫn môn học, đã trực tiếp định hướng đề tài, góp ý nghiêm túc về phương pháp thực nghiệm công bằng, kiểm định thống kê và chuẩn mực trình bày báo cáo khoa học. Dù đã nỗ lực hoàn thiện trong điều kiện thực nghiệm cho phép, báo cáo khó tránh khỏi những thiếu sót nhất định; em rất mong nhận được ý kiến đóng góp của thầy để tiếp tục hoàn thiện."
        ]),
        ("LỜI CAM ĐOAN", [
            "Em xin cam đoan toàn bộ quá trình thiết kế thực nghiệm, kiểm thử độ đúng, thu thập 5.400 mẫu đo chính thức cùng hai lần đo đối chiếu và phân tích kết quả trong báo cáo tiểu luận với đề tài \"So sánh RSA-PSS, ECDSA và ML-DSA cho chữ ký tài liệu\" là kết quả thực hiện trung thực của bản thân dưới sự hướng dẫn của ThS. Phạm Trọng Huỳnh.",
            "Mọi số liệu đo được đều lưu giữ đầy đủ dữ liệu gốc, không chỉnh sửa hay chọn lọc tùy tiện các kết quả thuận lợi. Bài báo khoa học dùng làm nền được trích dẫn đúng nguồn gốc kèm mã định danh DOI chính thức; các chuẩn mật mã quốc tế được nêu rõ tên và số hiệu ngay trong nội dung."
        ]),
    ]:
        front_title(doc, heading_txt, page_break=False, before=0 if heading_txt == "LỜI CẢM ƠN" else 10)
        for b in body_list:
            add_para(doc, b)

    p_sign = doc.add_paragraph()
    p_sign.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_sign.paragraph_format.space_before = Pt(12)
    set_run_font(p_sign.add_run("Sinh viên thực hiện\nNguyễn Phước Thịnh"), size=13, bold=True)

    # =========================================================================
    # MỤC LỤC + DANH MỤC TỪ VIẾT TẮT + DANH MỤC BẢNG & HÌNH
    # =========================================================================
    front_title(doc, "MỤC LỤC")
    add_index(doc, "toc", 'TOC \\o "1-3" \\h \\z \\u')
    front_title(doc, "DANH MỤC BẢNG")
    add_index(doc, "Bang", 'TOC \\h \\z \\c "Bang"')
    front_title(doc, "DANH MỤC HÌNH", page_break=False, before=12)
    add_index(doc, "Hinh", 'TOC \\h \\z \\c "Hinh"')

    front_title(doc, "DANH MỤC TỪ VIẾT TẮT")
    add_table(
        doc,
        None,
        ["Từ viết tắt", "Tên tiếng Anh đầy đủ", "Giải nghĩa tiếng Việt"],
        [
            ["ACVP", "Automated Cryptographic Validation Protocol", "Bộ vector kiểm thử mật mã tự động của NIST"],
            ["CI", "Confidence Interval", "Khoảng tin cậy thống kê"],
            ["CLI", "Command-Line Interface", "Giao diện dòng lệnh"],
            ["DER", "Distinguished Encoding Rules", "Định dạng mã hóa nhị phân chuẩn ASN.1"],
            ["ECDSA", "Elliptic Curve Digital Signature Algorithm", "Thuật toán chữ ký số dựa trên đường cong Elliptic"],
            ["FIPS", "Federal Information Processing Standards", "Chuẩn xử lý thông tin liên bang Hoa Kỳ"],
            ["IQR", "Interquartile Range", "Khoảng tứ phân vị (từ phân vị 25% đến 75%)"],
            ["ISIS", "Inhomogeneous Small Integer Solution", "Bài toán nghiệm số nguyên nhỏ không thuần nhất trên lưới"],
            ["LBAA", "Lattice-Based Lightweight Anonymous Authentication", "Giao thức xác thực ẩn danh hạng nhẹ dựa trên lưới"],
            ["ML-DSA", "Module-Lattice-Based Digital Signature Algorithm", "Thuật toán chữ ký số hậu lượng tử dựa trên lưới mô-đun"],
            ["NIST", "National Institute of Standards and Technology", "Viện Tiêu chuẩn và Công nghệ Quốc gia Hoa Kỳ"],
            ["PEM", "Privacy-Enhanced Mail", "Định dạng tệp khóa mã hóa văn bản Base64"],
            ["PKI", "Public Key Infrastructure", "Hạ tầng khóa công khai"],
            ["PQC", "Post-Quantum Cryptography", "Mật mã học hậu lượng tử"],
            ["PSS", "Probabilistic Signature Scheme", "Lược đồ đệm xác suất cho chữ ký RSA"],
            ["RFID", "Radio Frequency Identification", "Công nghệ nhận dạng bằng sóng vô tuyến"],
            ["ROR", "Real-or-Random", "Mô hình chứng minh an toàn khóa phiên"],
            ["SPKI", "Subject Public Key Info", "Cấu trúc chuẩn chứa khóa công khai và mã thuật toán"],
        ],
        col_widths_cm=[2.2, 6.8, 7.0],
    )

    # =========================================================================
    # CHƯƠNG 1: GIỚI THIỆU ĐỀ TÀI
    # =========================================================================
    # Phần chính: số Ả Rập, Chương 1 bắt đầu từ trang 1
    main_sec = new_section(doc, "decimal")
    set_run_font(main_sec.header.paragraphs[0].add_run("So sánh RSA-PSS, ECDSA và ML-DSA cho chữ ký tài liệu\tThS. Phạm Trọng Huỳnh"), size=13, italic=True, color=(80, 80, 80))
    fp = main_sec.footer.paragraphs[0]
    set_run_font(fp.add_run("Sinh viên thực hiện: Nguyễn Phước Thịnh\t"), size=13, color=(80, 80, 80))
    add_page_number_field(fp)
    add_chapter(doc, "CHƯƠNG 1: GIỚI THIỆU ĐỀ TÀI", page_break=False)

    add_h2(doc, "1.1. Lý do chọn đề tài")
    add_para(
        doc,
        "Trong quá trình chuyển đổi số tại các cơ quan nhà nước, ngân hàng và doanh nghiệp, chữ ký số đóng vai trò nền tảng để bảo đảm ba yêu cầu cốt lõi của tài liệu điện tử gồm tính toàn vẹn nội dung, tính xác thực nguồn gốc người ký và tính chống chối bỏ. Hàng triệu hợp đồng thương mại, hóa đơn điện tử, văn bằng chứng chỉ, hồ sơ đất đai và bản phát hành phần mềm đang dựa trực tiếp vào chữ ký số để duy trì giá trị pháp lý. Trong nhiều thập kỷ qua, hai họ thuật toán cổ điển là RSA (đặc biệt ở lược đồ đệm xác suất RSA-PSS) và ECDSA đã trở thành tiêu chuẩn mặc định nhờ độ tin cậy cao, chi phí triển khai hợp lý và khả năng tương thích gần như tuyệt đối trên các nền tảng phần cứng lẫn phần mềm."
    )
    add_para(
        doc,
        "Ở các mức tham số hiện hành như RSA 3072 bit và đường cong Elliptic P-256, cả RSA-PSS lẫn ECDSA đều chưa bị phá vỡ bởi các thuật toán chạy trên máy tính cổ điển. Tuy nhiên, đặc thù của nhiều loại tài liệu điện tử là vòng đời lưu trữ kéo dài từ 10 đến 30 năm, thậm chí lâu hơn đối với hồ sơ pháp lý và chứng thư gốc. Sự tiến bộ liên tục của công nghệ máy tính lượng tử đặt ra một rủi ro chiến lược dài hạn: nếu máy tính lượng tử đủ quy mô xuất hiện trong tương lai, bài toán phân tích thừa số nguyên lớn của RSA và bài toán logarit rời rạc trên đường cong Elliptic của ECDSA đều có thể bị phá vỡ về mặt lý thuyết. Khi đó, các tài liệu đã ký từ trước hoặc các khóa xác thực dài hạn sẽ đứng trước nguy cơ bị giả mạo chữ ký, làm mất giá trị kiểm chứng."
    )
    add_para(
        doc,
        "Nhằm chủ động ứng phó trước khi mối đe dọa lượng tử trở thành hiện thực, Viện Tiêu chuẩn và Công nghệ Quốc gia Hoa Kỳ (NIST) đã khởi xướng quá trình đánh giá nhiều vòng và chính thức ban hành chuẩn FIPS 204 vào năm 2024. Chuẩn này định nghĩa ML-DSA (Module-Lattice-Based Digital Signature Algorithm), thuật toán chữ ký số hậu lượng tử dựa trên mạng lưới mô-đun, để làm lựa chọn thay thế chủ lực cho các thuật toán cổ điển. Cùng thời điểm đó, các thư viện mật mã nguồn mở phổ biến như OpenSSL nhánh 3.5 đã bắt đầu tích hợp trực tiếp ML-DSA vào nhà cung cấp mặc định, mở ra khả năng thử nghiệm thực tế trên môi trường hệ điều hành tiêu chuẩn."
    )
    add_para(
        doc,
        "Dù vậy, việc đưa ML-DSA vào hệ thống ký tài liệu thực tế không đơn giản chỉ là thay đổi một dòng cấu hình. So với ECDSA và RSA-PSS, ML-DSA kéo theo sự gia tăng rất lớn về kích thước khóa công khai và kích thước chữ ký, đồng thời thay đổi cách thức băm và xử lý thông điệp đầu vào. Đối với người thiết kế hệ thống và nhà quản trị hạ tầng, câu hỏi đặt ra rất cụ thể: liệu ML-DSA có chậm hơn đáng kể hay không, độ trễ thay đổi ra sao khi tài liệu lớn dần, và sự phình to của chữ ký ảnh hưởng thế nào đến chi phí lưu trữ? Chính vì vậy, việc xây dựng một khung thực nghiệm công bằng để đo đạc và so sánh trực tiếp RSA-PSS, ECDSA và ML-DSA trên cùng một môi trường là hết sức cần thiết."
    )

    add_h2(doc, "1.2. Tổng quan ba họ thuật toán chữ ký số")
    add_para(
        doc,
        "Nghiên cứu lựa chọn ba cấu hình chữ ký số tiêu biểu đã được chuẩn hóa quốc tế gồm RSA-3072 PSS, ECDSA P-256 và ML-DSA-44. Ba cấu hình này đại diện cho ba thế hệ phát triển của mật mã khóa công khai, từ số học mô-đun truyền thống, hình học đường cong Elliptic gọn nhẹ cho đến mật mã mạng lưới hậu lượng tử."
    )

    add_h3(doc, "1.2.1. Thuật toán RSA-PSS")
    add_para(
        doc,
        "RSA-PSS được đặc tả chi tiết trong chuẩn PKCS #1 phiên bản 2.2 (RFC 8017), là phiên bản hiện đại và có chứng minh an toàn chặt chẽ hơn so với lược đồ đệm cũ PKCS #1 v1.5. Độ an toàn của RSA dựa trên độ khó của việc phân tích một số nguyên lớn thành tích hai số nguyên tố bí mật. Khi ký một tài liệu, hệ thống trước hết băm toàn bộ nội dung tài liệu bằng hàm băm SHA-256 để thu được một chuỗi băm cố định 32 byte, sau đó trộn chuỗi băm này với một giá trị muối ngẫu nhiên 32 byte thông qua hàm tạo mặt nạ MGF1-SHA256 trước khi thực hiện phép nâng lũy thừa mô-đun bằng khóa riêng 3072 bit."
    )
    add_para(
        doc,
        "Nhờ sử dụng muối ngẫu nhiên ở mỗi lần ký, cùng một tệp tài liệu khi ký lặp lại sẽ sinh ra các chữ ký khác nhau nhưng đều xác minh hợp lệ bằng cùng một khóa công khai. Một đặc điểm quan trọng của RSA-3072 PSS là độ dài chữ ký luôn cố định bằng kích thước mô-đun khóa, tức đúng 384 byte. Tuy nhiên, chi phí tính toán của phép lũy thừa với số mũ riêng lớn khiến thao tác ký RSA thường chậm hơn đáng kể so với thao tác xác minh (vốn dùng số mũ công khai nhỏ như 65537)."
    )

    add_h3(doc, "1.2.2. Thuật toán ECDSA")
    add_para(
        doc,
        "ECDSA được chuẩn hóa trong NIST FIPS 186-5, xây dựng trên bài toán logarit rời rạc thuộc nhóm điểm của đường cong Elliptic trên trường hữu hạn. Cấu hình phổ biến nhất hiện nay là đường cong NIST P-256 (còn gọi là prime256v1), cho mức an toàn cổ điển tương đương khoảng 128 bit nhưng chỉ cần khóa riêng dài 256 bit, nhỏ gọn hơn rất nhiều so với khóa RSA 3072 bit. Quy trình ký cũng băm tài liệu bằng SHA-256 trước, sau đó sinh một số ngẫu nhiên bí mật riêng cho từng phiên ký để tính ra cặp số nguyên (r, s) tạo thành chữ ký."
    )
    add_para(
        doc,
        "Ưu thế nổi bật của ECDSA P-256 là tốc độ sinh khóa nhanh, kích thước khóa và chữ ký cực kỳ nhỏ gọn, rất phù hợp với các hệ thống có băng thông hạn chế hoặc lưu trữ số lượng lớn chữ ký. Khi lưu trữ theo chuẩn mã hóa nhị phân ASN.1 DER, độ dài chữ ký ECDSA không hoàn toàn cố định một con số mà dao động từ 70 đến 72 byte tùy vào việc hai số nguyên (r, s) có cần thêm byte đệm dấu 0 ở đầu hay không. Điểm yếu về mặt vận hành của ECDSA là yêu cầu chất lượng bộ sinh số ngẫu nhiên cực kỳ nghiêm ngặt trong mỗi lần ký, đồng thời thuật toán không có khả năng kháng tấn công từ máy tính lượng tử."
    )

    add_h3(doc, "1.2.3. Thuật toán ML-DSA theo chuẩn NIST FIPS 204")
    add_para(
        doc,
        "ML-DSA là chuẩn chữ ký số hậu lượng tử chính thức đầu tiên dựa trên mạng lưới mô-đun do NIST ban hành trong FIPS 204. Thuật toán kế thừa trực tiếp từ thiết kế CRYSTALS-Dilithium, dựa trên độ khó của bài toán học có nhiễu trên mô-đun (Module-LWE) và bài toán nghiệm số nguyên nhỏ trên mô-đun (Module-SIS). Chuẩn FIPS 204 định nghĩa ba bộ tham số tăng dần theo mức bảo mật: ML-DSA-44 (nhóm an toàn 2), ML-DSA-65 (nhóm an toàn 3) và ML-DSA-87 (nhóm an toàn 5)."
    )
    add_para(
        doc,
        "Khác với RSA-PSS và ECDSA vốn tách rời bước băm SHA-256 trước khi ký, chế độ chuẩn thuần (pure ML-DSA) theo FIPS 204 hấp thụ trực tiếp thông điệp đầu vào cùng chuỗi ngữ cảnh (context) vào họ hàm băm SHAKE256 nằm bên trong lõi thuật toán. Chuẩn cũng quy định thêm chế độ băm trước (HashML-DSA) cho các tình huống dữ liệu quá lớn hoặc thiết bị không thể đệm toàn bộ thông điệp. Ở bộ tham số ML-DSA-44 được dùng trong phần đo hiệu năng của đề tài, chữ ký có kích thước cố định 2.420 byte và khóa công khai thô dài 1.312 byte (khi đóng gói chuẩn SPKI DER là 1.334 byte). Cần lưu ý rõ rằng RSA-3072 và ECDSA P-256 thuộc mức an toàn cổ điển 128 bit còn ML-DSA-44 thuộc nhóm an toàn hậu lượng tử 2 của NIST; báo cáo coi đây là ba cấu hình cơ sở phổ biến để so sánh thực tế chứ không khẳng định tương đương tuyệt đối về mức an toàn hậu lượng tử."
    )

    add_table(
        doc,
        "Bảng 1.1: So sánh đặc điểm cơ bản của ba họ thuật toán chữ ký số",
        ["Tiêu chí", "RSA-3072 PSS", "ECDSA P-256", "ML-DSA-44"],
        [
            ["Nền tảng toán học", "Phân tích thừa số nguyên lớn", "Logarit rời rạc đường cong Elliptic", "Mạng lưới mô-đun (Module-LWE/SIS)"],
            ["Khả năng kháng lượng tử", "Không", "Không", "Có (thiết kế hậu lượng tử)"],
            ["Cơ chế băm thông điệp", "Băm SHA-256 trước khi ký", "Băm SHA-256 trước khi ký", "Băm nội bộ SHAKE256 (chế độ thuần)"],
            ["Tính ngẫu nhiên khi ký", "Có (muối PSS 32 byte)", "Có (số ngẫu nhiên mỗi phiên)", "Có (ký ngẫu nhiên mặc định)"],
            ["Độ dài chữ ký chuẩn", "Cố định 384 byte", "Biến thiên 70 đến 72 byte (DER)", "Cố định 2.420 byte"],
        ],
        keep=True,
        col_widths_cm=[3.5, 4.1, 4.2, 4.2],
    )

    add_h2(doc, "1.3. Phân tích bài báo nền LBAA và các hạn chế cần khắc phục")
    add_para(
        doc,
        "Nghiên cứu kế thừa định hướng mật mã hậu lượng tử dựa trên mạng lưới từ bài báo nền của nhóm tác giả Fathenojavan, Moeini và Haj Seyyed Javadi công bố năm 2025 trên tạp chí Journal of Cybersecurity [1]. Bài báo tập trung vào bài toán xác thực hai chiều và bảo vệ quyền riêng tư ẩn danh cho thẻ RFID trong các hệ thống Internet vạn vật (IoT) có tài nguyên hạn chế. Để thay thế các giao thức dựa trên đường cong Elliptic vốn nhạy cảm trước máy tính lượng tử, nhóm tác giả đề xuất giao thức LBAA xây dựng trên độ khó của bài toán ISIS."
    )
    add_para(
        doc,
        "Kiến trúc của LBAA gồm ba thực thể: cơ quan đăng ký (RA) đáng tin cậy dùng để thiết lập ma trận hệ thống và cấp khóa, máy chủ bán tin cậy và các thẻ RFID. Giao thức vận hành qua bốn pha gồm thiết lập hệ thống, đăng ký máy chủ, đăng ký thẻ và pha xác thực hai chiều giữa thẻ và máy chủ. Nhóm tác giả đánh giá độ an toàn bằng phân tích phi hình thức, mô phỏng kiểm chứng bằng công cụ Scyther và lập luận trong mô hình ROR, đồng thời so sánh chi phí tính toán bằng cách đếm số phép nhân ma trận với vector, phép băm và phép sinh số ngẫu nhiên. Bảng 1.2 tóm tắt có hệ thống các thành phần chính của bài báo nền [1]."
    )

    add_table(
        doc,
        "Bảng 1.2: Phiếu tóm tắt và phân tích cấu trúc bài báo nền LBAA [1]",
        ["Thành phần", "Nội dung trích xuất từ bài báo nền [1]"],
        [
            ["Bài toán nghiên cứu", "Xác thực hai chiều ẩn danh cho thẻ RFID trong môi trường IoT có khả năng kháng tấn công lượng tử."],
            ["Giả định hệ thống", "Cơ quan đăng ký (RA) hoàn toàn tin cậy; kênh đăng ký ban đầu an toàn; máy chủ bán tin cậy; độ khó bài toán ISIS."],
            ["Quy trình giao thức", "4 pha: Thiết lập tham số ma trận, Đăng ký máy chủ, Đăng ký từng thẻ RFID và Xác thực hai chiều."],
            ["Dữ liệu thực nghiệm", "Không sử dụng tập dữ liệu thực nghiệm hay bộ vector kiểm thử chuẩn công khai."],
            ["Chỉ số đánh giá", "Bảng so sánh thuộc tính bảo mật định tính và bảng đếm số phép toán lý thuyết trên thẻ và máy chủ."],
            ["Kết quả tác giả công bố", "Các thuộc tính bí mật kiểm tra trên Scyther đạt trạng thái OK; phía thẻ tốn 2 phép sinh ngẫu nhiên, 2 phép băm, 1 phép nhân ma trận và 2 phép cộng/nhân vô hướng."],
            ["Mức độ kế thừa của đề tài", "Không tái lập giao thức RFID LBAA làm baseline số liệu; kế thừa hướng mật mã mạng lưới hậu lượng tử và khắc phục khoảng trống về thực nghiệm đo đạc."],
        ],
        col_widths_cm=[4.2, 11.8],
    )

    add_para(
        doc,
        "Khi đọc sâu toàn văn bài báo [1] dưới góc độ khả năng tái lập và đánh giá thực nghiệm, đề tài ghi nhận 6 hạn chế và điểm cần làm rõ quan trọng như trình bày ở Bảng 1.3. Những hạn chế này cho thấy khoảng cách đáng kể giữa một đề xuất giao thức hậu lượng tử trên giấy với việc kiểm chứng và đo lường một thuật toán chuẩn hóa trong điều kiện vận hành thực tế."
    )

    add_table(
        doc,
        "Bảng 1.3: Sáu hạn chế của bài báo nền LBAA [1] và hướng xử lý của đề tài",
        ["STT", "Hạn chế hoặc điểm chưa rõ trong bài báo nền [1]", "Hướng xử lý trong đề tài"],
        [
            ["1", "Không nêu giá trị cụ thể của các tham số lưới (n, m, q) và hàm băm sử dụng nên không xác định được mức an toàn hay dung lượng bản tin.", "Cố định và công bố minh bạch toàn bộ bộ tham số chuẩn của RSA-3072 PSS, ECDSA P-256 và ML-DSA-44."],
            ["2", "Chỉ đánh giá hiệu năng bằng cách đếm số phép toán lý thuyết, thiếu đo thời gian thực thi thực tế trên thiết bị.", "Đo độ trễ thực thi thực tế với 5.400 mẫu chính và 2 lần chạy đối chiếu trên Ubuntu 24.04 và OpenSSL 3.5.9."],
            ["3", "Không báo cáo kích thước khóa, dung lượng lưu trữ hay chi phí truyền tải dù định vị là giao thức hạng nhẹ.", "Đo và so sánh chi tiết kích thước khóa riêng, khóa công khai (PEM, DER) và kích thước chữ ký."],
            ["4", "Một số ký hiệu kích thước ma trận và mô tả khóa phiên giữa phần lời và giả mã chưa thật sự đồng nhất, gây khó khăn khi tái lập nguyên trạng.", "Chuẩn hóa cấu hình thống nhất, chỉ sử dụng chuẩn quốc tế đã ban hành và thư viện OpenSSL chính thức."],
            ["5", "Phần kiểm chứng hình thức chủ yếu liệt kê thuộc tính bí mật, chưa công bố mã nguồn mô hình cũng như bộ kiểm thử tiêu cực.", "Xây dựng bộ 24 tình huống kiểm thử đúng và lỗi kết hợp đối chiếu 45 vector chuẩn NIST FIPS 204."],
            ["6", "Thiếu mã nguồn mở, thông tin môi trường phần cứng và quy trình tái lập từ đầu cho người kiểm chứng độc lập.", "Lưu đầy đủ dữ liệu thô, mã kiểm tra toàn vẹn SHA-256, thông số môi trường và hướng dẫn chạy lại."],
        ],
        col_widths_cm=[1.4, 7.5, 7.1],
    )

    add_h2(doc, "1.4. Khoảng trống nghiên cứu và hướng phát triển của đề tài")
    add_para(
        doc,
        "Từ việc phân tích bài báo nền [1] và đối chiếu nhu cầu chuyển đổi chữ ký số tài liệu sang chuẩn FIPS 204, đề tài xác định ba khoảng trống thực nghiệm cụ thể cần giải quyết. Khoảng trống thứ nhất nằm ở tính công bằng và tính đồng nhất của phép đo: nhiều phân tích hiện nay mới chỉ trích dẫn kích thước khóa lý thuyết hoặc ghép số liệu tốc độ từ các bài đo chạy trên những máy tính và thư viện khác nhau, thiếu một nguyên mẫu thống nhất cho phép chạy cả ba họ thuật toán trên cùng giao diện và cùng điều kiện phần cứng."
    )
    add_para(
        doc,
        "Khoảng trống thứ hai nằm ở độ chặt chẽ thống kê: nhiều thực nghiệm chỉ công bố giá trị trung bình đơn lẻ mà bỏ qua khoảng tin cậy 95%, không hiệu chỉnh xác suất khi so sánh đồng thời nhiều cặp thuật toán, và không kiểm tra xem kết luận có bị đảo ngược khi lặp lại ở những thời điểm khác nhau hay không. Khoảng trống thứ ba nằm ở sự gắn kết giữa đo hiệu năng với kiểm thử độ đúng: một đánh giá đầy đủ cho chữ ký tài liệu cần chứng minh công cụ chạy đúng chuẩn trên bộ vector NIST công khai và xử lý chuẩn xác các tình huống lỗi thực tế như sửa tệp, tráo khóa, cắt chữ ký hay tệp rỗng trước khi kết luận về tốc độ."
    )

    add_h2(doc, "1.5. Phạm vi nghiên cứu và cấu trúc báo cáo")
    add_para(
        doc,
        "Về phạm vi, đề tài tập trung vào bài toán ký và xác minh tách rời trực tiếp trên dòng byte nguyên bản của tệp tài liệu, áp dụng cho ba cấu hình RSA-3072 PSS, ECDSA P-256 và ML-DSA-44 trên môi trường Ubuntu 24.04 với OpenSSL 3.5.9. Đề tài không thực hiện nhúng chữ ký vào cấu trúc nội bộ của tệp PDF, không xây dựng hệ thống quản lý chứng thư số PKI và không mô phỏng máy tính lượng tử."
    )
    add_para(
        doc,
        "Ngoài phần mở đầu và tài liệu tham khảo, nội dung chính của báo cáo được tổ chức thành 7 chương theo đúng quy chuẩn: Chương 1 trình bày bối cảnh, nền tảng thuật toán, phân tích bài báo nền và khoảng trống nghiên cứu; Chương 2 xác định mục tiêu, câu hỏi nghiên cứu và giả thuyết đánh giá; Chương 3 mô tả dữ liệu, kiến trúc nguyên mẫu, mô hình mối đe dọa và phương pháp thống kê; Chương 4 trình bày toàn bộ kết quả kiểm thử độ đúng, độ trễ, kiểm định thống kê, kích thước khóa/chữ ký và độ ổn định; Chương 5 thảo luận ý nghĩa thực tiễn và đối chiếu bài báo nền; Chương 6 nêu minh bạch các giới hạn nghiên cứu; và Chương 7 tổng kết đóng góp cùng hướng phát triển."
    )

    # =========================================================================
    # CHƯƠNG 2: MỤC TIÊU NGHIÊN CỨU
    # =========================================================================
    add_chapter(doc, "CHƯƠNG 2: MỤC TIÊU NGHIÊN CỨU")

    add_h2(doc, "2.1. Mục tiêu tổng quát")
    add_para(
        doc,
        "Mục tiêu tổng quát của đề tài là xây dựng và đánh giá một nguyên mẫu thực nghiệm công bằng, có khả năng tái lập nhằm so sánh toàn diện ba họ thuật toán chữ ký số RSA-PSS, ECDSA và ML-DSA cho bài toán ký tài liệu. Việc đánh giá hướng đến cung cấp bằng chứng định lượng đáng tin cậy về độ đúng mật mã, tốc độ ký và xác minh theo kích thước tài liệu, đặc tính kích thước khóa và chữ ký, cũng như tính khả thi của việc chuyển đổi linh hoạt giữa các thuật toán trong thực tế."
    )

    add_h2(doc, "2.2. Mục tiêu cụ thể")
    add_para(
        doc,
        "Để hiện thực hóa mục tiêu tổng quát trong phạm vi môn học, đề tài chia thành bốn mục tiêu cụ thể có thể kiểm chứng rõ ràng:"
    )
    add_bullet(doc, "Mục tiêu 1 (Xây dựng nguyên mẫu ký số linh hoạt mật mã)", "Thiết kế công cụ ký và xác minh tài liệu dùng chung cho RSA-3072 PSS, ECDSA P-256 và ML-DSA-44 trên nền tảng OpenSSL 3.5.9. Công cụ phải cho phép người dùng chuyển đổi thuật toán mà không thay đổi quy trình nghiệp vụ, khóa chặt cấu hình tham số, không tự động hạ cấp thuật toán và tách biệt rõ trạng thái hợp lệ, không hợp lệ và lỗi vận hành.")
    add_bullet(doc, "Mục tiêu 2 (Chuẩn hóa dữ liệu và kiểm thử độ đúng)", "Xây dựng bộ dữ liệu kiểm thử có kiểm soát toàn vẹn SHA-256 gồm bộ vector chuẩn NIST FIPS 204 cho ML-DSA, tập tài liệu đo ở ba kích thước đại diện (1 KiB, 64 KiB, 1 MiB) và bộ 24 tình huống kiểm thử tích hợp đúng/lỗi cho cả ba thuật toán.")
    add_bullet(doc, "Mục tiêu 3 (Đo hiệu năng công bằng và kiểm định thống kê)", "Thiết kế và vận hành ma trận đo 5.400 mẫu qua 3 lượt độc lập trên cùng một môi trường Ubuntu 24.04; đánh giá đầy đủ các chỉ số mô tả (Mean, Median, SD, IQR, P95), khoảng tin cậy 95% Bootstrap, kiểm định hoán vị hai phía có hiệu chỉnh Holm và kiểm tra độ nhạy qua hai lần chạy phụ.")
    add_bullet(doc, "Mục tiêu 4 (Bảo đảm tính tái lập và minh bạch khoa học)", "Lưu giữ toàn bộ dữ liệu đo thô, thông số phần cứng, phiên bản thư viện, mã kiểm tra toàn vẹn đầu vào và trình bày trung thực mọi giới hạn công cụ cũng như phạm vi kết luận.")

    add_h2(doc, "2.3. Câu hỏi nghiên cứu, giả thuyết và đối tượng đánh giá")
    add_para(
        doc,
        "Để quá trình thực nghiệm bám sát vấn đề cốt lõi và tránh các nhận định cảm tính, đề tài đặt ra ba câu hỏi nghiên cứu tương ứng với ba khía cạnh độ đúng, tốc độ và dung lượng:"
    )
    add_bullet(doc, "Câu hỏi 1 (CH1 - Độ đúng)", "Ba cấu hình thuật toán RSA-3072 PSS, ECDSA P-256 và ML-DSA-44 triển khai trên OpenSSL 3.5.9 có đáp ứng đúng 100% hành vi kỳ vọng trên 24 tình huống kiểm thử đúng/lỗi và 45 mẫu vector chuẩn NIST chế độ thuần hay không?")
    add_bullet(doc, "Câu hỏi 2 (CH2 - Hiệu năng theo cỡ tài liệu)", "Độ trễ ký và xác minh trọn gói của ML-DSA-44 so với RSA-3072 PSS và ECDSA P-256 thay đổi như thế nào khi dung lượng tài liệu tăng từ 1 KiB lên 64 KiB và 1 MiB, và các chênh lệch đó có bền vững qua kiểm định thống kê cũng như các lần chạy lặp lại hay không?")
    add_bullet(doc, "Câu hỏi 3 (CH3 - Đặc tính khóa và chữ ký)", "Kích thước khóa riêng, khóa công khai và chữ ký của ML-DSA-44 tăng hơn bao nhiêu lần so với hai thuật toán cổ điển, và mức tăng này tạo ra chi phí lưu trữ thực tế như thế nào ở các quy mô tài liệu khác nhau?")

    add_para(
        doc,
        "Tương ứng với ba câu hỏi trên, đề tài thiết lập bốn giả thuyết đánh giá (H1, H2a, H2b và H3) và ánh xạ trực tiếp sang bộ chỉ số cùng tiêu chí xác nhận trong Bảng 2.1. Các giả thuyết này được sử dụng làm khung kiểm chứng cho kết quả thực nghiệm tại Chương 4."
    )

    add_table(
        doc,
        "Bảng 2.1: Ánh xạ câu hỏi, giả thuyết, chỉ số và tiêu chí đánh giá",
        ["Câu hỏi", "Giả thuyết đánh giá", "Chỉ số đo lường", "Tiêu chí xác nhận"],
        [
            ["CH1", "H1: Mọi tình huống kiểm thử phản hồi đúng kỳ vọng; không có nhận nhầm hay từ chối nhầm trên 45 vector NIST.", "Số ca đạt/24; số vector đạt/45; tỷ lệ nhận nhầm và từ chối nhầm.", "Đạt 24/24 ca kiểm thử và 45/45 vector (0 sai sót)."],
            ["CH2", "H2a: Có sự khác biệt có ý nghĩa thống kê về độ trễ giữa các thuật toán ở cùng cỡ tài liệu.\nH2b: Chênh lệch của ML-DSA thay đổi rõ khi cỡ tệp tăng lên 1 MiB.", "Mean, Median, P95, khoảng tin cậy 95% Bootstrap, p-value hiệu chỉnh Holm, kiểm tra độ nhạy 9 lượt.", "Xác định rõ các cặp có p Holm < 0,05, điểm giao cắt tại 1 MiB và các kết luận giữ vững 9/9 lượt."],
            ["CH3", "H3: Khóa công khai và chữ ký ML-DSA-44 lớn hơn nhiều lần so với ECDSA P-256 và RSA-3072 PSS.", "Kích thước khóa (PEM, DER/SPKI) và chữ ký tính bằng byte; tỷ lệ gấp.", "Đo chính xác từ tệp khóa mã hóa và 2.700 mẫu chữ ký (trong tổng số 5.400 phép đo ký và xác minh)."],
        ],
        col_widths_cm=[1.8, 5.5, 4.5, 4.2],
    )

    # =========================================================================
    # CHƯƠNG 3: DỮ LIỆU VÀ PHƯƠNG PHÁP
    # =========================================================================
    add_chapter(doc, "CHƯƠNG 3: DỮ LIỆU VÀ PHƯƠNG PHÁP")

    add_h2(doc, "3.1. Quy trình nghiên cứu tổng quát")
    add_para(
        doc,
        "Để bảo đảm kết quả đánh giá không bị sai lệch do cấu hình lỗi hay dữ liệu không đồng nhất, nghiên cứu tuân thủ quy trình khép kín gồm bốn giai đoạn nối tiếp nhau như minh họa ở Hình 3.1. Giai đoạn đầu chuẩn bị và xác thực toàn vẹn dữ liệu đầu vào bằng mã băm SHA-256. Giai đoạn thứ hai thực thi toàn bộ bộ kiểm thử độ đúng (24 tình huống đúng/lỗi và 45 vector NIST) nhằm khẳng định hệ thống vận hành chính xác trước khi bấm giờ. Giai đoạn thứ ba tiến hành đo hiệu năng có kiểm soát trên cùng máy ảo Ubuntu 24.04 với 5.400 mẫu chính thức. Giai đoạn cuối thực hiện phân tích thống kê suy luận, hiệu chỉnh đa kiểm định và đối chiếu độ nhạy với hai lần chạy bổ sung."
    )
    add_figure(
        doc,
        FIG_DIR / "hinh_3_1_quy_trinh_nghien_cuu.png",
        "Hình 3.1. Quy trình thực nghiệm bốn giai đoạn của đề tài"
    )

    add_h2(doc, "3.2. Bộ dữ liệu kiểm thử chuẩn NIST và tập tài liệu đo hiệu năng")
    add_h3(doc, "3.2.1. Bộ vector kiểm thử chuẩn NIST FIPS 204 cho ML-DSA")
    add_para(
        doc,
        "Đối với một thuật toán mật mã hậu lượng tử mới chuẩn hóa như ML-DSA, chỉ thử nghiệm tự ký rồi tự xác minh trên cùng một phần mềm là chưa đủ để khẳng định tính tuân thủ chuẩn quốc tế. Vì vậy, đề tài sử dụng bộ vector kiểm thử công khai từ kho NIST ACVP (nhóm ML-DSA-sigVer-FIPS204) gồm hai tệp JSON độc lập: một tệp chứa 180 mẫu kiểm thử đầu vào chia thành 12 nhóm và một tệp chứa đáp án xác minh tương ứng. Trước khi chạy kiểm thử, quy trình tự động kiểm tra mã băm SHA-256 của cả hai tệp theo tệp kê khai toàn vẹn, xác minh sự trùng khớp mã định danh giữa đầu vào và đáp án, đồng thời kiểm tra dấu vân tay nội dung để bảo đảm không có mẫu nào bị trùng lặp."
    )
    add_para(
        doc,
        "Cấu trúc 12 nhóm trong bộ vector NIST bao gồm nhiều chế độ giao diện khác nhau như chế độ ký ngoài (external), chế độ nội bộ (internal) và chế độ băm trước (preHash). Bám sát phạm vi ký thuần (external/pure) của nguyên mẫu, đề tài lọc chọn đúng 3 nhóm gồm nhóm 1 (ML-DSA-44), nhóm 3 (ML-DSA-65) và nhóm 5 (ML-DSA-87), mỗi nhóm 15 mẫu (3 hợp lệ và 12 không hợp lệ), tổng cộng 45 mẫu kiểm thử. Toàn bộ 135 mẫu thuộc 9 nhóm còn lại được ghi nhãn bỏ qua (SKIP) một cách minh bạch và tuyệt đối không tính thành kết quả đạt. Bảng 3.1 và Bảng 3.2 trình bày thống kê tổng quan và phân bố chi tiết của cả 12 nhóm."
    )

    add_table(
        doc,
        "Bảng 3.1: Thống kê tổng quan bộ vector NIST ML-DSA-sigVer-FIPS204",
        ["Hạng mục thống kê", "Giá trị", "Ghi chú phạm vi"],
        [
            ["Tổng số nhóm kiểm thử / tổng số mẫu", "12 nhóm / 180 mẫu", "0 mẫu trùng lặp nội dung"],
            ["Số mẫu được chọn kiểm thử (external/pure)", "45 mẫu (3 nhóm)", "15 mẫu ML-DSA-44, 15 mẫu ML-DSA-65, 15 mẫu ML-DSA-87"],
            ["Phân bố nhãn trong 45 mẫu được chọn", "9 hợp lệ / 36 không hợp lệ", "Đánh giá đồng thời nhận đúng và từ chối đúng"],
            ["Số mẫu ngoài phạm vi (internal/preHash)", "135 mẫu (9 nhóm)", "Ghi nhãn SKIP, không cộng vào kết quả đạt"],
            ["Kiểm soát toàn vẹn đầu vào", "SHA-256 khớp 100%", "Giữ nguyên thông báo bản quyền NIST; chưa ghim mã commit tải gốc"],
        ],
        col_widths_cm=[6.5, 4.0, 5.5],
    )

    add_table(
        doc,
        "Bảng 3.2: Phân bố chi tiết 12 nhóm kiểm thử (180 mẫu) trong bộ vector NIST",
        ["Mã nhóm", "Bộ tham số", "Số mẫu", "Hợp lệ / Không", "Trạng thái áp dụng"],
        [
            ["Nhóm 1", "ML-DSA-44", "15", "3 / 12", "Chọn (external/pure)"],
            ["Nhóm 2", "ML-DSA-44", "15", "3 / 12", "Bỏ qua (ngoài phạm vi)"],
            ["Nhóm 3", "ML-DSA-65", "15", "3 / 12", "Chọn (external/pure)"],
            ["Nhóm 4", "ML-DSA-65", "15", "3 / 12", "Bỏ qua (ngoài phạm vi)"],
            ["Nhóm 5", "ML-DSA-87", "15", "3 / 12", "Chọn (external/pure)"],
            ["Nhóm 6", "ML-DSA-87", "15", "3 / 12", "Bỏ qua (ngoài phạm vi)"],
            ["Nhóm 7 và 8", "ML-DSA-44", "30", "6 / 24", "Bỏ qua (internal / preHash)"],
            ["Nhóm 9 và 10", "ML-DSA-65", "30", "6 / 24", "Bỏ qua (internal / preHash)"],
            ["Nhóm 11 và 12", "ML-DSA-87", "30", "6 / 24", "Bỏ qua (internal / preHash)"],
        ],
        keep=True,
        col_widths_cm=[3.2, 2.7, 1.8, 3.2, 5.1],
    )

    add_para(
        doc,
        "Một xử lý kỹ thuật quan trọng ở bước nạp dữ liệu là khóa công khai trong tệp vector NIST được lưu dưới dạng chuỗi thập lục phân thô (chỉ gồm các byte khóa, chưa có phần đầu định danh thuật toán). Do đó, hệ thống giải mã sang dạng nhị phân, kiểm tra đúng độ dài theo chuẩn (1.312 byte cho ML-DSA-44, 1.952 byte cho ML-DSA-65 và 2.592 byte cho ML-DSA-87) rồi đóng gói theo quy tắc mã hóa ASN.1 DER thành cấu trúc SubjectPublicKeyInfo (SPKI DER) gắn đúng mã định danh OID của NIST trước khi chuyển cho OpenSSL xác minh. Tệp đáp án chỉ được đọc để chấm điểm sau khi OpenSSL trả kết quả, tuyệt đối không can thiệp vào quá trình xác minh và loại trừ hoàn toàn tệp chứa khóa nội bộ khỏi bộ kiểm thử công khai."
    )

    add_h3(doc, "3.2.2. Tập tài liệu đo hiệu năng")
    add_para(
        doc,
        "Để quan sát tác động của dung lượng tài liệu tới độ trễ ký và xác minh, đề tài tạo một tập tài liệu tổng hợp gồm ba mức dung lượng đại diện cho các nhóm tài liệu nghiệp vụ phổ biến: tài liệu nhỏ 1 KiB (1.024 byte, tương đương biên lai, lệnh giao dịch hoặc văn bản ngắn), tài liệu vừa 64 KiB (65.536 byte, tương đương hợp đồng dịch vụ hoặc báo cáo văn bản thuần) và tài liệu lớn 1 MiB (1.048.576 byte, tương đương hồ sơ PDF có kèm bảng biểu hoặc hình ảnh)."
    )
    add_para(
        doc,
        "Cả ba tệp tài liệu được sinh cố định theo hạt giống 2026 để bảo đảm mọi thuật toán đều xử lý trên cùng một chuỗi byte nguyên bản và có thể tái tạo chính xác trên máy kiểm chứng khác. Bên cạnh tập tổng hợp, nguyên mẫu cũng hỗ trợ nhận danh sách tài liệu thực tế do người dùng chỉ định và tự động khử trùng lặp nội dung bằng mã băm SHA-256 (không chỉ dựa trên tên tệp). Vì đây là bài toán đánh giá thuật toán mật mã chứ không phải huấn luyện mô hình học máy nên không đặt ra bước chia tập huấn luyện và tập kiểm thử; hạt giống cố định chỉ điều khiển dữ liệu mẫu và thứ tự chạy khối, còn toàn bộ cặp khóa mật mã, muối PSS, số ngẫu nhiên ECDSA và tính ngẫu nhiên khi ký ML-DSA đều do bộ sinh số ngẫu nhiên an toàn của OpenSSL đảm nhiệm."
    )

    add_h2(doc, "3.3. Kiến trúc nguyên mẫu ký số và tính linh hoạt mật mã")
    add_para(
        doc,
        "Nguyên mẫu được thiết kế xoay quanh nguyên tắc linh hoạt mật mã (Crypto-Agility), nhằm mô phỏng khả năng chuyển đổi thuật toán không gây gián đoạn trong hệ thống tài liệu thực tế. Như thể hiện ở Hình 3.2, luồng nghiệp vụ gồm năm bước thống nhất cho cả ba họ thuật toán: (1) tiếp nhận yêu cầu thao tác sinh khóa, ký hoặc xác minh; (2) nạp bộ tham số tương ứng từ lớp quản lý cấu hình thuật toán tập trung; (3) kiểm tra sự tồn tại của tệp đầu vào, kiểm tra tính tương thích của khóa công khai và ngăn ghi đè khóa hay chữ ký cũ; (4) ủy thác hoàn toàn phép toán mật mã cho thư viện chuẩn OpenSSL 3.5.9; và (5) xuất tệp chữ ký tách rời hoặc kết luận hợp lệ/từ chối kèm bản ghi nhật ký đầy đủ thông tin cấu hình và mã băm SHA-256."
    )
    add_figure(
        doc,
        FIG_DIR / "hinh_3_2_luong_ky_xac_minh.png",
        "Hình 3.2. Luồng nghiệp vụ ký số, xác minh và lớp chuyển đổi linh hoạt thuật toán"
    )
    add_para(
        doc,
        "Toàn bộ cấu hình tham số của ba thuật toán được khóa cố định như Bảng 3.3. Nếu môi trường thiếu hỗ trợ ML-DSA hoặc khóa đầu vào không khớp thuật toán đã chọn, hệ thống lập tức báo lỗi thay vì tự ý chuyển sang thuật toán khác. Thiết kế này giúp phòng tránh nguy cơ hạ cấp thuật toán ngoài ý muốn trong quá trình vận hành. Đồng thời, toàn bộ quá trình ký và xác minh đều thực hiện trực tiếp trên dòng byte nguyên bản của tệp tài liệu mà không phân tích cú pháp nội dung văn bản, nhờ đó không phụ thuộc định dạng tệp và phát hiện tức thì mọi thay đổi dù chỉ một bit."
    )

    add_table(
        doc,
        "Bảng 3.3: Cấu hình tham số chuẩn hóa của ba thuật toán trong nguyên mẫu",
        ["Nhãn thuật toán", "Chuẩn áp dụng", "Cấu hình khóa", "Cấu hình ký và xác minh"],
        [
            ["RSA-PSS", "PKCS #1 v2.2 (RFC 8017)", "RSA 3072 bit", "Băm SHA-256, đệm PSS, MGF1-SHA256, muối 32 byte"],
            ["ECDSA", "NIST FIPS 186-5", "Đường cong P-256 (prime256v1)", "Băm SHA-256, chữ ký mã hóa ASN.1 DER"],
            ["ML-DSA", "NIST FIPS 204", "Bộ tham số ML-DSA-44", "Chế độ ký thuần (pure), ngữ cảnh rỗng, ký ngẫu nhiên"],
        ],
        keep=True,
        col_widths_cm=[2.6, 4.0, 3.8, 5.6],
    )

    add_h2(doc, "3.4. Mô hình mối đe dọa và các tình huống kiểm thử")
    add_para(
        doc,
        "Trước khi triển khai kiểm thử, đề tài xác định rõ ranh giới tin cậy và mô hình mối đe dọa cho nguyên mẫu ký tài liệu tách rời. Ba tài sản cốt lõi cần bảo vệ gồm bí mật của khóa riêng, tính toàn vẹn của tệp tài liệu đã ký và tính đúng đắn của khóa công khai dùng để xác minh. Hệ thống giả định khóa riêng được lưu trữ an toàn cục bộ (trên Linux chỉ cấp quyền đọc cho chủ sở hữu) và khóa công khai chính chủ đã được trao đổi qua kênh tin cậy từ trước. Trong phạm vi kiểm thử, kẻ tấn công có thể can thiệp sửa đổi nội dung tệp tài liệu, thay đổi hoặc cắt ngắn tệp chữ ký, hoặc đánh tráo bằng một khóa công khai khác cùng thuật toán. Mọi thử nghiệm đều chỉ tiến hành trên tệp dữ liệu tổng hợp và máy ảo thuộc quyền sở hữu của sinh viên, không tác động tới bất kỳ hệ thống nào bên ngoài."
    )
    add_para(
        doc,
        "Dựa trên mô hình mối đe dọa đó, đề tài thiết kế bộ 8 tình huống kiểm thử áp dụng đồng đều cho cả ba thuật toán (tổng 24 ca kiểm thử), được phân loại thành bốn nhóm rõ rệt như Bảng 3.4: tình huống chuẩn hợp lệ, các tình huống tấn công giả mạo mật mã, các tình huống lỗi vận hành tệp đầu vào và tình huống biên tệp rỗng 0 byte. Khóa dùng trong kiểm thử được tạo mới trong thư mục tạm và tự động xóa sạch sau khi chạy xong."
    )

    add_table(
        doc,
        "Bảng 3.4: Tám tình huống kiểm thử đúng và lỗi cho mỗi thuật toán",
        ["STT", "Tình huống kiểm thử", "Nhóm kiểm thử", "Hành vi kỳ vọng của hệ thống"],
        [
            ["1", "Tài liệu gốc, khóa đúng, chữ ký đúng", "Tích cực", "Xác minh thành công (Hợp lệ)"],
            ["2", "Tài liệu bị sửa đổi nội dung sau khi ký", "Tiêu cực (mật mã)", "Từ chối chữ ký (Không hợp lệ)"],
            ["3", "Xác minh bằng một cặp khóa công khai khác", "Tiêu cực (mật mã)", "Từ chối chữ ký (Không hợp lệ)"],
            ["4", "Chữ ký bị thay đổi một byte dữ liệu", "Tiêu cực (mật mã)", "Từ chối chữ ký (Không hợp lệ)"],
            ["5", "Chữ ký bị cắt ngắn so với độ dài gốc", "Tiêu cực (mật mã)", "Từ chối chữ ký hoặc báo lỗi giải mã cấu trúc DER"],
            ["6", "Tệp khóa bị hỏng định dạng", "Lỗi vận hành", "Báo lỗi rõ ràng, không tính là xác minh hợp lệ"],
            ["7", "Thiếu tệp tài liệu cần xác minh", "Lỗi vận hành", "Báo lỗi rõ ràng về tệp đầu vào"],
            ["8", "Tài liệu rỗng có dung lượng 0 byte", "Trường hợp biên", "RSA-PSS/ECDSA ký xác minh được; ML-DSA báo rõ giới hạn công cụ"],
        ],
        col_widths_cm=[1.3, 4.8, 3.4, 6.5],
    )

    add_h2(doc, "3.5. Thiết kế ma trận đo công bằng và phương pháp thống kê")
    add_para(
        doc,
        "Toàn bộ phép đo chính thức được tiến hành trên máy ảo VMware chạy Ubuntu 24.04 LTS, cấu hình 2 nhân CPU ảo (máy chủ AMD Ryzen 5 5500U có tập lệnh tăng tốc phần cứng sha_ni), RAM khoảng 4 GiB, Python 3.12.3 và OpenSSL 3.5.9 (Default Provider). Chi tiết môi trường và ma trận đo được tóm tắt trong Bảng 3.5."
    )

    add_table(
        doc,
        "Bảng 3.5: Thông số môi trường và thiết lập ma trận đo hiệu năng",
        ["Thông số", "Giá trị thiết lập"],
        [
            ["Hệ điều hành và nền tảng ảo hóa", "Ubuntu 24.04 (Linux x86_64) trên VMware Workstation"],
            ["Phần cứng cấp phát", "2 vCPU (AMD Ryzen 5 5500U, hỗ trợ sha_ni), RAM 4 GiB"],
            ["Thư viện mật mã và ngôn ngữ", "OpenSSL 3.5.9 (Default Provider), Python 3.12.3"],
            ["Cấu trúc ma trận đo chính", "3 lượt độc lập x 100 lần x 3 thuật toán x 3 cỡ tệp x 2 thao tác = 5.400 mẫu"],
            ["Chống thiên vị thứ tự và làm nóng", "Trộn ngẫu nhiên 9 khối công việc mỗi lượt theo hạt giống cố định; 3 lần làm nóng"],
            ["Phạm vi thời gian bấm giờ", "Trọn gói lệnh OpenSSL CLI (khởi tạo tiến trình, nạp khóa, đọc/ghi tệp, tính toán)"],
            ["Chính sách giữ mẫu", "Lưu toàn bộ 5.400 mẫu thô, không loại bỏ mẫu ngoại lệ tùy tiện"],
        ],
        col_widths_cm=[5.8, 10.2],
    )

    add_para(
        doc,
        "Về phạm vi đo, đồng hồ độ phân giải nano-giây ghi nhận toàn bộ thời gian thực thi trọn gói của từng lệnh OpenSSL (gồm khởi tạo tiến trình, nạp khóa, đọc tài liệu, tính toán mật mã và ghi chữ ký), không tách riêng thời gian lõi thư viện C thuần túy. Các bước sinh khóa, chuẩn bị tệp, 3 lần chạy làm nóng và ghi tệp kết quả đều nằm ngoài khoảng bấm giờ. Trong từng lượt, mỗi thuật toán sử dụng một cặp khóa mới và thứ tự 9 khối công việc (3 thuật toán nhân 3 cỡ tài liệu) được xáo trộn ngẫu nhiên nhằm giảm thiên vị do nhiệt độ hay bộ đệm hệ thống. Trong mỗi khối, 100 chu kỳ ký và xác minh chạy liên tiếp và mọi mẫu đều được ghi nhận ngay vào tệp dữ liệu gốc, không lọc bỏ ngoại lệ."
    )
    add_para(
        doc,
        "Về phương pháp phân tích thống kê, do phân bố thời gian thực thi trên hệ điều hành thường không tuân theo phân phối chuẩn mà có đuôi lệch phải (thỉnh thoảng xuất hiện các mẫu chậm nhẹ do lập lịch CPU của máy ảo), việc chỉ dùng kiểm định tham số truyền thống như kiểm định t có thể không chính xác. Vì vậy, đề tài kết hợp bộ chỉ số mô tả đầy đủ (Mean, Median, SD, IQR, P95) với hai phương pháp phi tham số:"
    )
    add_bullet(doc, "Khoảng tin cậy 95% bằng Bootstrap", "Từ 300 mẫu thực đo của mỗi ô, thực hiện tái lấy mẫu có hoàn lại 2.000 lần (cố định hạt giống 2026) để xác định phân vị 2,5% và 97,5% cho trung bình từng thuật toán cũng như cho hiệu trung bình giữa hai thuật toán (Delta = Mean A trừ Mean B; Delta âm cho thấy thuật toán A nhanh hơn B).")
    add_bullet(doc, "Kiểm định hoán vị hai phía (Permutation test) và hiệu chỉnh Holm", "Trộn ngẫu nhiên nhãn của hai mẫu so sánh qua 5.000 lần hoán vị để tính xác suất p theo công thức p = (b + 1) / (5.000 + 1), với b là số lần hoán vị có chênh lệch tuyệt đối lớn hơn hoặc bằng quan sát thực tế. Do B = 5.000, mức p nhỏ nhất đạt được là 1/5.001 (xấp xỉ 0,0002), vì vậy báo cáo ghi rõ p = 0,0002 chứ không ghi p = 0. Khi thực hiện đồng thời 18 phép so sánh cặp (3 cặp thuật toán nhân 3 cỡ tệp nhân 2 thao tác), đề tài áp dụng hiệu chỉnh đa kiểm định Holm theo thứ tự tăng dần của p gốc ở ngưỡng ý nghĩa 5% để kiểm soát sai lầm loại I.")

    # =========================================================================
    # CHƯƠNG 4: KẾT QUẢ THỰC NGHIỆM
    # =========================================================================
    add_chapter(doc, "CHƯƠNG 4: KẾT QUẢ THỰC NGHIỆM")

    add_h2(doc, "4.1. Kết quả kiểm thử độ đúng và phân tích tình huống lỗi")
    add_para(
        doc,
        "Ở giai đoạn kiểm thử độ đúng trên Ubuntu 24.04 với OpenSSL 3.5.9, cả hai bộ kiểm thử độc lập đều hoàn tất mà không phát sinh sai sót mật mã. Đối với 24 tình huống kiểm thử tích hợp (8 tình huống cho mỗi thuật toán), toàn bộ 24/24 ca đều khớp hành vi kỳ vọng như tổng hợp trong Bảng 4.1. Cả RSA-PSS, ECDSA và ML-DSA-44 đều xác minh hợp lệ tài liệu gốc và từ chối chính xác toàn bộ bốn tình huống giả mạo gồm sửa nội dung tài liệu, dùng sai khóa công khai, sửa một byte chữ ký và cắt ngắn chữ ký. Riêng ở tình huống cắt ngắn chữ ký, cả ba thuật toán, kể cả ECDSA với chữ ký mã hóa ASN.1 DER, đều trả về kết quả từ chối (không hợp lệ). Ở hai tình huống lỗi đầu vào (khóa hỏng và thiếu tệp), hệ thống đều báo lỗi rõ ràng ở mức vận hành thay vì nhầm lẫn với kết quả xác minh."
    )
    add_para(
        doc,
        "Tại tình huống biên tài liệu rỗng 0 byte, RSA-PSS và ECDSA ký và xác minh thành công bình thường. Ngược lại, công cụ dòng lệnh pkeyutl của OpenSSL 3.5.9 hiện chưa hỗ trợ đầu vào 0 byte cho ML-DSA. Nguyên mẫu đã chủ động phát hiện, báo lỗi rõ ràng và ghi nhận đúng là giới hạn công cụ dòng lệnh chứ không phải khuyết điểm của thuật toán ML-DSA theo chuẩn FIPS 204."
    )

    add_table(
        doc,
        "Bảng 4.1: Kết quả 24 tình huống kiểm thử và 45 vector NIST FIPS 204",
        ["Tình huống kiểm thử", "RSA-PSS", "ECDSA", "ML-DSA-44", "Đánh giá"],
        [
            ["1. Tài liệu gốc (hợp lệ)", "Hợp lệ", "Hợp lệ", "Hợp lệ", "Đạt"],
            ["2. Sửa nội dung tài liệu", "Từ chối", "Từ chối", "Từ chối", "Đạt"],
            ["3. Sai khóa công khai", "Từ chối", "Từ chối", "Từ chối", "Đạt"],
            ["4. Sửa dữ liệu chữ ký", "Từ chối", "Từ chối", "Từ chối", "Đạt"],
            ["5. Cắt ngắn chữ ký", "Từ chối", "Từ chối", "Từ chối", "Đạt"],
            ["6. Tệp khóa bị hỏng", "Báo lỗi", "Báo lỗi", "Báo lỗi", "Đạt"],
            ["7. Thiếu tệp tài liệu", "Báo lỗi", "Báo lỗi", "Báo lỗi", "Đạt"],
            ["8. Tài liệu rỗng (0 byte)", "Hợp lệ", "Hợp lệ", "Báo lỗi (giới hạn CLI)", "Đạt kỳ vọng"],
            ["9. Vector NIST FIPS 204 (45 mẫu)", "Không áp dụng", "Không áp dụng", "45/45 đạt (0 sai sót)", "Đạt (135 SKIP)"],
        ],
        keep=True,
        col_widths_cm=[5.2, 2.2, 2.5, 3.4, 2.7],
    )

    add_para(
        doc,
        "Ở bộ kiểm thử đối chiếu chuẩn NIST FIPS 204, toàn bộ 45/45 mẫu được chọn ở chế độ external/pure (gồm 15 mẫu ML-DSA-44, 15 mẫu ML-DSA-65 và 15 mẫu ML-DSA-87) đều đạt kết quả khớp 100% với đáp án chuẩn: 9/9 mẫu hợp lệ được xác nhận hợp lệ và 36/36 mẫu không hợp lệ bị từ chối đúng, không có bất kỳ ca nhận nhầm (false accept = 0) hay từ chối nhầm (false reject = 0) nào. 135 mẫu ngoài phạm vi được đánh dấu bỏ qua rõ ràng. Hình 4.1 và Hình 4.2 minh họa kết quả chạy thực tế trích xuất từ nhật ký terminal trên Ubuntu 24.04. Qua đó, giả thuyết H1 được xác nhận và câu hỏi CH1 được trả lời đầy đủ."
    )

    if (SHOT_DIR / "02_test_cases_24.png").exists():
        add_figure(
            doc,
            SHOT_DIR / "02_test_cases_24.png",
            "Hình 4.1. Minh họa kết quả chạy 24 tình huống kiểm thử từ nhật ký terminal trên Ubuntu 24.04",
            width_cm=15.0,
        )
    if (SHOT_DIR / "03_test_vectors_nist.png").exists():
        add_figure(
            doc,
            SHOT_DIR / "03_test_vectors_nist.png",
            "Hình 4.2. Minh họa kết quả chạy 45 vector chuẩn NIST FIPS 204 từ nhật ký terminal trên Ubuntu 24.04",
            width_cm=15.0,
        )

    add_h2(doc, "4.2. Kết quả độ trễ ký và xác minh theo kích thước tài liệu")
    add_para(
        doc,
        "Lần đo hiệu năng chính hoàn tất trọn vẹn 5.400 phép đo (n = 300 mẫu cho mỗi tổ hợp thuật toán, cỡ tài liệu và thao tác) với 0 lỗi. Bảng 4.2 tổng hợp đầy đủ các chỉ số trung bình kèm khoảng tin cậy 95% Bootstrap, trung vị và phân vị 95%, trong khi Hình 4.3 trực quan hóa sự biến thiên độ trễ khi kích thước tài liệu tăng từ 1 KiB lên 64 KiB và 1 MiB. Bên cạnh đó, Bảng 4.3 cung cấp số liệu chi tiết của từng lượt chạy độc lập (Lượt 1, Lượt 2, Lượt 3) để bảo đảm tính minh bạch của bộ số liệu gộp."
    )

    cell_map = {(c["algorithm"], c["size_bytes"], c["operation"]): c for c in STATS["summary_cells"]}
    size_lbl = {1024: "1 KiB", 65536: "64 KiB", 1048576: "1 MiB"}
    alg_lbl = {"rsa-pss": "RSA-PSS", "ecdsa": "ECDSA", "ml-dsa": "ML-DSA-44"}

    rows_4_2 = []
    for sz in (1024, 65536, 1048576):
        for alg in ("rsa-pss", "ecdsa", "ml-dsa"):
            cs = cell_map[(alg, sz, "sign")]
            cv = cell_map[(alg, sz, "verify")]
            rows_4_2.append([
                size_lbl[sz], alg_lbl[alg],
                f"{vn(cs['mean_ms'], 3)}\n[{vn(cs['ci95_lo'], 2)}; {vn(cs['ci95_hi'], 2)}]",
                vn(cs["median_ms"], 3),
                vn(cs["p95_ms"], 3),
                f"{vn(cv['mean_ms'], 3)}\n[{vn(cv['ci95_lo'], 2)}; {vn(cv['ci95_hi'], 2)}]",
                vn(cv["median_ms"], 3),
                vn(cv["p95_ms"], 3),
            ])

    add_table(
        doc,
        "Bảng 4.2: Độ trễ ký và xác minh tổng hợp trên 5.400 mẫu (đơn vị: ms, n = 300/ô, XM: xác minh)",
        ["Cỡ tệp", "Thuật toán", "Ký Mean\n[CI 95%]", "Ký Med", "Ký P95", "XM Mean\n[CI 95%]", "XM Med", "XM P95"],
        rows_4_2,
        keep=True,
        col_widths_cm=[1.6, 2.7, 2.85, 1.5, 1.5, 2.85, 1.5, 1.5],
        merge_first=True,
    )

    add_figure(
        doc,
        FIG_DIR / "hinh_4_1_do_tre_ky_xac_minh.png",
        "Hình 4.3. So sánh độ trễ trung bình kèm khoảng tin cậy 95% của phép ký và phép xác minh"
    )

    r_map = {(r["algorithm"], r["size_bytes"], r["operation"], r["round"]): r for r in STATS["round_stats"]}
    rows_4_3_rnd = []
    for sz in (1024, 65536, 1048576):
        for alg in ("rsa-pss", "ecdsa", "ml-dsa"):
            rows_4_3_rnd.append([
                size_lbl[sz], alg_lbl[alg],
                vn(r_map[(alg, sz, "sign", 1)]["median_ms"], 3),
                vn(r_map[(alg, sz, "sign", 2)]["median_ms"], 3),
                vn(r_map[(alg, sz, "sign", 3)]["median_ms"], 3),
                vn(r_map[(alg, sz, "verify", 1)]["median_ms"], 3),
                vn(r_map[(alg, sz, "verify", 2)]["median_ms"], 3),
                vn(r_map[(alg, sz, "verify", 3)]["median_ms"], 3),
            ])

    add_table(
        doc,
        "Bảng 4.3: Trung vị độ trễ theo từng lượt chạy độc lập (đơn vị: ms, n = 100 mẫu mỗi lượt, L: lượt, XM: xác minh)",
        ["Cỡ tệp", "Thuật toán", "Ký L1", "Ký L2", "Ký L3", "XM L1", "XM L2", "XM L3"],
        rows_4_3_rnd,
        keep=True,
        col_widths_cm=[1.7, 2.7, 1.93, 1.93, 1.93, 1.93, 1.93, 1.93],
        merge_first=True,
    )

    add_para(
        doc,
        "Nhìn tổng thể trên Bảng 4.2, Bảng 4.3 và Hình 4.3, hành vi tốc độ của ba thuật toán phân tách thành hai vùng rõ rệt theo dung lượng tài liệu. Ở vùng tài liệu nhỏ và vừa (1 KiB và 64 KiB), ECDSA P-256 dẫn đầu tốc độ ký (6,778 ms ở 1 KiB và 6,866 ms ở 64 KiB), ML-DSA-44 xếp thứ hai (7,446 ms và 7,753 ms) và nhanh hơn rõ rệt so với RSA-3072 PSS (9,234 ms và 9,155 ms). Đối với thao tác xác minh ở mức 1 KiB, cả ba thuật toán đều hội tụ quanh ngưỡng 5,73 đến 5,80 ms với đường phân vị 95% nằm sát nhau trong khoảng 6,97 đến 7,07 ms."
    )
    add_para(
        doc,
        "Ngược lại, khi tài liệu đạt dung lượng 1 MiB, một điểm giao cắt hiệu năng rõ rệt đã xuất hiện. Độ trễ ký trung bình của ML-DSA-44 nhảy vọt lên 11,347 ms (P95 = 12,987 ms), tăng 52,4% so với mức 1 KiB và trở nên chậm hơn cả RSA-3072 PSS (10,282 ms) lẫn ECDSA P-256 (7,740 ms). Mức tăng còn thể hiện mạnh hơn ở phép xác minh: trong khi RSA-PSS (6,784 ms) và ECDSA (6,724 ms) chỉ tăng khoảng 1 ms so với mức 1 KiB, ML-DSA-44 tăng tới 9,627 ms (tăng 68,1%). Ở tất cả 18 ô dữ liệu, giá trị trung bình đều cao hơn nhẹ so với trung vị do đặc trưng lệch phải tự nhiên của thời gian thực thi trên hệ điều hành."
    )

    add_h2(doc, "4.3. Kết quả kiểm định khác biệt thống kê")
    add_para(
        doc,
        "Nhằm đánh giá độ tin cậy của từng cặp chênh lệch và tránh ngộ nhận từ các dao động ngẫu nhiên nhỏ, Bảng 4.4 trình bày trọn bộ kết quả kiểm định cho cả 18 cặp so sánh (gồm 12 cặp của ML-DSA với hai thuật toán cổ điển và 6 cặp giữa RSA-PSS với ECDSA), kèm khoảng tin cậy 95% Bootstrap, giá trị p gốc từ 5.000 phép hoán vị và giá trị p sau hiệu chỉnh đa kiểm định Holm. Hình 4.4 minh họa trực quan toàn bộ 18 khoảng tin cậy này."
    )

    pw = STATS["pairwise_tests"]
    m = len(pw)
    indexed = sorted(enumerate(pw), key=lambda x: x[1]["p_value"])
    holm = [0.0] * m
    rmax = 0.0
    for rank, (oi, rec) in enumerate(indexed):
        rmax = max(rmax, min(1.0, rec["p_value"] * (m - rank)))
        holm[oi] = rmax

    pw_lookup = {}
    for i, rec in enumerate(pw):
        r2 = dict(rec)
        r2["p_holm"] = holm[i]
        pw_lookup[(rec["size_bytes"], rec["operation"], rec["alg_a"], rec["alg_b"])] = r2

    rows_4_4 = []
    for sz in (1024, 65536, 1048576):
        for op, opl in (("sign", "Ký"), ("verify", "Xác minh")):
            for a, b, plbl in (
                ("ml-dsa", "rsa-pss", "ML-DSA trừ RSA-PSS"),
                ("ml-dsa", "ecdsa", "ML-DSA trừ ECDSA"),
                ("rsa-pss", "ecdsa", "RSA-PSS trừ ECDSA"),
            ):
                rec = pw_lookup[(sz, op, a, b)]
                sig = "Có" if rec["p_holm"] < 0.05 else "Chưa"
                sgn = "+" if rec["diff_ms"] >= 0 else ""
                rows_4_4.append([
                    f"{size_lbl[sz]}\n{opl}",
                    plbl,
                    f"{sgn}{vn(rec['diff_ms'], 3)} [{vn(rec['ci95_lo'], 2)}; {vn(rec['ci95_hi'], 2)}]",
                    vn(rec["p_value"], 4),
                    vn(rec["p_holm"], 4),
                    sig,
                ])

    add_table(
        doc,
        "Bảng 4.4: Kiểm định chênh lệch độ trễ của 18 cặp so sánh (alpha = 0,05)",
        ["Cỡ tệp, thao tác", "Cặp so sánh", "Chênh lệch ms\n[CI 95%]", "p gốc", "p Holm", "Có ý nghĩa"],
        rows_4_4,
        keep=True,
        col_widths_cm=[2.0, 4.8, 4.5, 1.6, 1.6, 1.5],
        merge_first=True,
    )

    add_figure(
        doc,
        FIG_DIR / "hinh_4_3_kiem_dinh_holm_ci.png",
        "Hình 4.4. Biểu đồ chênh lệch trung bình kèm khoảng tin cậy 95% và p-value hiệu chỉnh Holm"
    )

    add_para(
        doc,
        "Kết quả kiểm định cho thấy sau hiệu chỉnh Holm, đúng 12/18 phép so sánh đạt ý nghĩa thống kê ở mức 5% (p Holm < 0,05). Cụ thể, ở thao tác ký, toàn bộ 9/9 cặp trên cả ba cỡ tệp đều có sự khác biệt rất rõ (p Holm = 0,0036): ML-DSA-44 ký nhanh hơn RSA-PSS ở 1 KiB (-1,788 ms) và 64 KiB (-1,402 ms) nhưng chậm hơn ở 1 MiB (+1,064 ms); so với ECDSA, ML-DSA-44 chậm hơn ở mọi cỡ tệp (+0,668 ms, +0,887 ms và +3,607 ms). Ngược lại, ở thao tác xác minh, cả ba cặp tại 1 KiB và cả ba cặp giữa RSA-PSS với ECDSA đều có khoảng tin cậy cắt qua 0 và p Holm từ 0,885 đến 1,000, cho thấy chưa phát hiện khác biệt có ý nghĩa. Đặc biệt, cặp ML-DSA trừ ECDSA ở xác minh 64 KiB có p gốc là 0,0092 nhưng sau hiệu chỉnh Holm tăng lên 0,0552, nhấn mạnh tầm quan trọng của hiệu chỉnh đa kiểm định khi diễn giải các chênh lệch nhỏ cỡ 0,12 ms. Đến mức 1 MiB, ML-DSA-44 xác minh chậm hơn rõ rệt so với cả RSA-PSS (+2,843 ms) và ECDSA (+2,903 ms) với p Holm = 0,0036. Những bằng chứng này xác nhận giả thuyết H2a và H2b."
    )

    add_h2(doc, "4.4. So sánh kích thước khóa và chữ ký")
    add_para(
        doc,
        "Bảng 4.5 và Hình 4.5 trình bày kích thước tệp khóa ở hai định dạng mã hóa chuẩn (DER nhị phân gọn và PEM văn bản Base64) cùng kích thước chữ ký thực tế đo trên 2.700 mẫu chữ ký (trong tổng số 5.400 phép đo ký và xác minh). Lưu ý rằng các con số này là dung lượng tệp mã hóa thực tế dùng trong lưu trữ và truyền tải, không phải kích thước khóa thô chưa đóng gói."
    )

    add_table(
        doc,
        "Bảng 4.5: Kích thước khóa và chữ ký của ba thuật toán (đơn vị: byte)",
        ["Thành phần", "ECDSA\nP-256", "RSA-3072\nPSS", "ML-DSA-44", "So với ECDSA", "So với RSA"],
        [
            ["Khóa riêng (PEM)", "241", "2.484", "3.613", "15,0 lần", "1,5 lần"],
            ["Khóa công khai (PEM)", "178", "625", "1.860", "10,4 lần", "3,0 lần"],
            ["Khóa riêng (DER)", "121", "1.766 đến\n1.768", "2.626", "21,7 lần", "1,5 lần"],
            ["Khóa công khai (SPKI DER)", "91", "422", "1.334", "14,7 lần", "3,2 lần"],
            ["Chữ ký (Signature)", "70 đến 72\n(TB 70,96)", "384", "2.420", "34,1 lần", "6,3 lần"],
        ],
        keep=True,
        col_widths_cm=[3.9, 2.3, 2.6, 2.8, 2.2, 2.2],
    )

    add_figure(
        doc,
        FIG_DIR / "hinh_4_2_kich_thuoc_khoa_chu_ky.png",
        "Hình 4.5. So sánh kích thước khóa định dạng DER và chữ ký giữa ba thuật toán"
    )

    add_para(
        doc,
        "Số liệu thực đo khẳng định mạnh mẽ giả thuyết H3 và trả lời câu hỏi CH3. ECDSA P-256 duy trì ưu thế gọn nhẹ tuyệt đối với khóa công khai SPKI DER chỉ 91 byte và chữ ký trung bình 70,96 byte (dao động 70 đến 72 byte tùy lần ký do mã hóa DER). RSA-3072 PSS nằm ở mức trung bình với khóa công khai 422 byte và chữ ký cố định 384 byte. Để đạt khả năng kháng máy tính lượng tử, ML-DSA-44 có chữ ký cố định 2.420 byte (lớn gấp 34,1 lần ECDSA và 6,3 lần RSA-PSS) cùng khóa công khai SPKI DER 1.334 byte (lớn gấp 14,7 lần ECDSA và 3,2 lần RSA-PSS). Khóa riêng DER của ML-DSA-44 cũng đạt 2.626 byte, gấp 21,7 lần ECDSA và 1,5 lần RSA-PSS."
    )

    add_h2(doc, "4.5. Đánh giá độ ổn định qua ba lượt chạy và kiểm tra độ nhạy")
    add_para(
        doc,
        "Hình 4.6 biểu diễn phân bố độ trễ phép ký qua ba lượt chạy độc lập (Lượt 1, Lượt 2, Lượt 3) của lần đo chính trên trục tung đầy đủ đến 20 ms nhằm hiển thị trung thực cả các giá trị cực đại (mẫu lớn nhất đo được đạt 18,404 ms). Khoảng tứ phân vị (hộp Q1 đến Q3) của cả ba thuật toán đều rất hẹp (khoảng 0,5 đến 0,9 ms) và thứ hạng trung vị hoàn toàn nhất quán trên cả ba lượt độc lập."
    )
    add_figure(
        doc,
        FIG_DIR / "hinh_4_4_on_dinh_3_luot.png",
        "Hình 4.6. Phân bố độ trễ phép ký qua ba lượt chạy độc lập ở cỡ tài liệu 64 KiB và 1 MiB"
    )
    add_para(
        doc,
        "Để kiểm tra độ nhạy của các kết luận trước dao động lập lịch của máy ảo, đề tài đối chiếu thêm với hai lần chạy thăm dò phụ thực hiện trên cùng máy ảo Ubuntu vào ngày 20/10 (mỗi lần 30 lượt lặp, tổng 1.620 mẫu mỗi lần; không gộp chung vào bộ 5.400 mẫu chính). Bảng 4.6 so sánh giá trị trung bình giữa ba lần chạy và Bảng 4.7 tổng hợp tỷ lệ giữ vững của năm nhận định tốc độ trên tổng số 9 lượt độc lập."
    )

    sec_runs = load_secondary_runs()
    rows_4_6 = []
    for sz in (1024, 65536, 1048576):
        for alg in ("rsa-pss", "ecdsa", "ml-dsa"):
            m_s = cell_map[(alg, sz, "sign")]["mean_ms"]
            m_v = cell_map[(alg, sz, "verify")]["mean_ms"]
            r2_s = sec_runs["RUN2"][(alg, sz, "sign")]
            r2_v = sec_runs["RUN2"][(alg, sz, "verify")]
            r3_s = sec_runs["RUN3"][(alg, sz, "sign")]
            r3_v = sec_runs["RUN3"][(alg, sz, "verify")]
            rows_4_6.append([
                size_lbl[sz], alg_lbl[alg],
                vn(m_s, 2), vn(r2_s, 2), vn(r3_s, 2),
                vn(m_v, 2), vn(r2_v, 2), vn(r3_v, 2),
            ])

    add_table(
        doc,
        "Bảng 4.6: Đối chiếu độ trễ trung bình giữa lần đo chính và hai lần chạy phụ (đơn vị: ms, XM: xác minh)",
        ["Cỡ tệp", "Thuật toán", "Ký Chính", "Ký Phụ 1", "Ký Phụ 2", "XM Chính", "XM Phụ 1", "XM Phụ 2"],
        rows_4_6,
        keep=True,
        col_widths_cm=[1.7, 2.7, 1.93, 1.93, 1.93, 1.93, 1.93, 1.93],
        merge_first=True,
    )

    add_table(
        doc,
        "Bảng 4.7: Độ nhạy của năm nhận định tốc độ qua 9 lượt chạy độc lập",
        ["Nhận định so sánh tốc độ", "Lần chính", "Lần phụ 1", "Lần phụ 2", "Mức độ vững"],
        [
            ["ML-DSA xác minh chậm nhất ở 1 MiB", "3/3", "3/3", "3/3", "Rất vững (9/9)"],
            ["ML-DSA ký chậm hơn ECDSA ở 1 MiB", "3/3", "3/3", "3/3", "Rất vững (9/9)"],
            ["ML-DSA ký nhanh hơn RSA-PSS ở 1 KiB và 64 KiB", "3/3", "3/3", "3/3", "Rất vững (9/9)"],
            ["ML-DSA ký chậm hơn RSA-PSS ở 1 MiB", "3/3", "3/3", "2/3", "Vững (8/9)"],
            ["ECDSA ký nhanh hơn ML-DSA ở 1 KiB", "3/3", "3/3", "1/3", "Nhạy với nhiễu (7/9)"],
        ],
        keep=True,
        col_widths_cm=[6.9, 1.6, 1.6, 1.6, 4.3],
    )

    add_para(
        doc,
        "Bảng 4.6 và Bảng 4.7 chỉ ra rằng dù nền độ trễ tuyệt đối có tăng nhẹ ở hai lần chạy phụ do trạng thái tải nền khác nhau của máy chủ, ba nhận định cốt lõi nhất vẫn giữ vững tuyệt đối 9/9 lượt. Riêng hai nhận định có biên độ chênh lệch hẹp hơn (đặc biệt là ECDSA so với ML-DSA ở mức ký 1 KiB trong lần phụ thứ hai) chịu ảnh hưởng của nhiễu máy ảo ở cỡ mẫu nhỏ 30 lần lặp, nên báo cáo giới hạn hai kết luận này trong phạm vi lần đo chính 5.400 mẫu."
    )

    # =========================================================================
    # CHƯƠNG 5: THẢO LUẬN
    # =========================================================================
    add_chapter(doc, "CHƯƠNG 5: THẢO LUẬN")

    add_h2(doc, "5.1. Diễn giải sự thay đổi hiệu năng theo kích thước tài liệu")
    add_para(
        doc,
        "Bức tranh thực nghiệm ở Chương 4 cho thấy nhận định phổ biến cho rằng mật mã hậu lượng tử luôn chậm hơn mật mã cổ điển là chưa đầy đủ. Khi đánh giá ở mức gọi công cụ dòng lệnh cho tài liệu nhỏ và vừa (1 KiB và 64 KiB), ML-DSA-44 thực tế ký nhanh hơn RSA-3072 PSS từ 1,40 đến 1,79 ms và có tốc độ xác minh ở mức 1 KiB tương đương cả RSA-PSS lẫn ECDSA. Nguyên nhân dễ thấy là ở tài liệu nhỏ, chi phí cố định để hệ điều hành khởi tạo tiến trình OpenSSL, nạp tệp khóa và thực hiện đọc/ghi đĩa (ước khoảng 5 ms) chiếm tỷ trọng áp đảo, làm mờ đi sự khác biệt tính toán ở mức dưới 1 ms của thao tác xác minh."
    )
    add_para(
        doc,
        "Khi kích thước tài liệu tăng lên 1 MiB, chi phí đọc và băm toàn bộ dữ liệu đầu vào trở nên rõ nét và tạo ra điểm giao cắt hiệu năng. Đối với RSA-PSS và ECDSA, dữ liệu 1 MiB được băm trước bằng SHA-256, vốn có thể khai thác tập lệnh tăng tốc phần cứng sha_ni tích hợp sẵn trên bộ xử lý AMD Ryzen 5 5500U, nhờ đó độ trễ chỉ tăng khoảng 1 ms so với tệp 1 KiB. Trong khi đó, chế độ pure ML-DSA theo FIPS 204 xử lý trực tiếp toàn bộ thông điệp lớn qua họ hàm băm SHAKE256 nội bộ và phải nạp đệm dữ liệu trong quá trình gọi lệnh, khiến độ trễ tăng thêm từ 3,9 ms (ký) đến 3,9 ms (xác minh). Vì nghiên cứu chưa tách đo riêng thời gian hàm băm so với phần đại số mạng lưới nên giải thích này được trình bày dưới dạng giả thuyết kỹ thuật hợp lý để kiểm chứng sâu hơn ở bước tiếp theo."
    )

    add_h2(doc, "5.2. Đánh đổi dung lượng lưu trữ và khuyến nghị triển khai thực tế")
    add_para(
        doc,
        "Một khía cạnh thực tiễn không kém phần quan trọng là chi phí lưu trữ và băng thông khi triển khai chữ ký hậu lượng tử trên quy mô lớn. Bảng 5.1 ước tính số học dung lượng riêng phần chữ ký tách rời (tính từ kích thước đo thực tế ở Bảng 4.5) cho ba quy mô lưu trữ: 10.000, 100.000 và 1.000.000 tài liệu."
    )

    add_table(
        doc,
        "Bảng 5.1: Ước tính dung lượng lưu trữ chữ ký theo số lượng tài liệu",
        ["Quy mô tài liệu", "ECDSA (70,96 B)", "RSA-PSS (384 B)", "ML-DSA-44 (2.420 B)", "ML-DSA trừ ECDSA"],
        [
            ["10.000 tài liệu", "0,71 MB", "3,84 MB", "24,20 MB", "+23,49 MB"],
            ["100.000 tài liệu", "7,10 MB", "38,40 MB", "242,00 MB", "+234,90 MB"],
            ["1.000.000 tài liệu", "70,96 MB", "384,00 MB", "2,42 GB", "+2,35 GB"],
        ],
        keep=True,
        col_widths_cm=[4.1, 2.9, 2.8, 2.9, 3.3],
    )

    add_para(
        doc,
        "Từ Bảng 5.1 có thể rút ra hai góc nhìn cân bằng. Một mặt, đối với kho lưu trữ 1 triệu chứng từ hoặc hợp đồng, mức dung lượng 2,42 GB chỉ riêng cho chữ ký ML-DSA-44 hoàn toàn nằm trong khả năng đáp ứng của hạ tầng lưu trữ máy chủ hiện đại, và với từng tệp PDF lớn 1 MiB thì chữ ký 2.420 byte chỉ chiếm khoảng 0,23% dung lượng tệp. Mặt khác, đối với các bản tin giao dịch cực nhỏ dưới 1 KiB truyền tải liên tục qua mạng di động hoặc lưu trên thiết bị nhúng, chữ ký ML-DSA lớn hơn gấp đôi chính dữ liệu gốc, gây áp lực đáng kể lên băng thông và bộ nhớ đệm."
    )
    add_para(
        doc,
        "Dựa trên tổng hợp cả tốc độ lẫn dung lượng, Bảng 5.2 đề xuất khuyến nghị lựa chọn và lộ trình chuyển đổi ba giai đoạn cho các tổ chức: (1) giai đoạn chuẩn bị tập trung kiểm kê tài liệu lưu trữ dài hạn và tái cấu trúc ứng dụng theo hướng linh hoạt mật mã; (2) giai đoạn chuyển tiếp hỗ trợ ký song song hoặc chữ ký lai kết hợp giữa thuật toán cổ điển và ML-DSA; và (3) giai đoạn chuẩn hóa chuyển hoàn toàn sang ML-DSA (kết hợp chế độ băm trước HashML-DSA cho tệp lớn) khi hạ tầng chứng thư số và đối tác đã sẵn sàng."
    )

    add_table(
        doc,
        "Bảng 5.2: Tổng hợp đánh đổi và khuyến nghị triển khai theo bối cảnh nghiệp vụ",
        ["Bối cảnh tài liệu", "Đánh đổi chính", "Khuyến nghị triển khai"],
        [
            ["Tài liệu nhỏ và vừa (<= 64 KiB) cần lưu trữ dài hạn", "Tốc độ ký ML-DSA-44 tốt hơn RSA-PSS; dung lượng tăng thêm khoảng 2,3 KB mỗi chữ ký.", "Khả thi chuyển đổi sớm sang ML-DSA-44 nếu hệ thống chấp nhận mức tăng dung lượng chữ ký."],
            ["Tài liệu dung lượng lớn (>= 1 MiB, hồ sơ PDF nhiều ảnh)", "Pure ML-DSA-44 tăng độ trễ rõ khi ký và xác minh; dung lượng chữ ký không đáng kể so với tệp.", "Cân nhắc chế độ băm trước HashML-DSA theo FIPS 204 hoặc gọi thư viện trực tiếp trong tiến trình."],
            ["Hệ thống vận hành nhiều đối tác cần chuyển đổi dần", "Chưa thể thay thế đồng loạt toàn bộ ứng dụng và chứng thư số trong một lần.", "Áp dụng kiến trúc linh hoạt mật mã, triển khai lộ trình 3 giai đoạn và bổ sung gói chữ ký gắn mã thuật toán."],
        ],
        col_widths_cm=[4.2, 5.4, 6.4],
    )

    add_h2(doc, "5.3. Đối chiếu với bài báo nền LBAA")
    add_para(
        doc,
        "Bảng 5.3 làm rõ ranh giới và sự ánh xạ giữa bài báo nền LBAA [1] với phần thực nghiệm của đề tài. Cả hai cùng theo đuổi mục tiêu ứng dụng mật mã dựa trên mạng lưới để hướng đến khả năng chống chịu trước máy tính lượng tử, nhưng giải quyết hai bài toán hoàn toàn khác nhau: bài báo [1] thiết kế giao thức xác thực phiên cho thẻ RFID còn đề tài đánh giá chuẩn chữ ký số quốc tế cho tài liệu điện tử. Chính vì khác biệt về bài toán và đơn vị đo (số phép toán lý thuyết so với mili-giây thực đo), báo cáo không so sánh trực tiếp số liệu và không tuyên bố vượt trội hơn bài báo nền [1]."
    )

    add_table(
        doc,
        "Bảng 5.3: Ánh xạ phạm vi giữa bài báo nền LBAA [1] và đề tài",
        ["Khía cạnh", "Bài báo nền LBAA [1]", "Đề tài hiện tại"],
        [
            ["Bài toán trọng tâm", "Xác thực hai chiều ẩn danh cho thẻ RFID/IoT", "So sánh RSA-PSS, ECDSA và ML-DSA cho chữ ký tài liệu"],
            ["Nền tảng mật mã", "Bài toán mạng lưới ISIS tự thiết kế", "Chuẩn quốc tế FIPS 204 (ML-DSA), FIPS 186-5, RFC 8017"],
            ["Kiểm chứng độ đúng", "Phân tích phi hình thức, Scyther, mô hình ROR", "24 tình huống kiểm thử đúng/lỗi và 45 vector chuẩn NIST"],
            ["Đánh giá hiệu năng", "Đếm số phép toán lý thuyết", "Đo độ trễ thực thi thực tế 5.400 mẫu và kích thước byte"],
            ["Quan hệ kết luận", "Cơ sở định hướng hậu lượng tử và khoảng trống đo đạc", "Thực nghiệm độc lập, không tái lập và không tuyên bố vượt [1]"],
        ],
        keep=True,
        col_widths_cm=[3.2, 6.2, 6.6],
    )

    add_h2(doc, "5.4. Ý nghĩa của việc phân tách lỗi vận hành và lỗi mật mã")
    add_para(
        doc,
        "Một kinh nghiệm triển khai có giá trị rút ra từ bộ 24 tình huống kiểm thử là hệ thống ký số cần phân tách rạch ròi giữa ba trạng thái đầu ra: xác minh hợp lệ, chữ ký không hợp lệ về mặt mật mã và lỗi vận hành đầu vào (như hỏng tệp khóa, thiếu tệp tài liệu hoặc giới hạn tệp 0 byte). Trong vận hành thực tế, nếu gộp chung lỗi thiếu tệp hoặc lỗi cấu hình vào cùng trạng thái chữ ký không hợp lệ, bộ phận giám sát an ninh có thể phát sinh cảnh báo giả mạo nhầm, hoặc ngược lại bỏ sót các lỗi tích hợp nghiêm trọng khi chuyển đổi sang thuật toán hậu lượng tử mới."
    )

    # =========================================================================
    # CHƯƠNG 6: GIỚI HẠN NGHIÊN CỨU
    # =========================================================================
    add_chapter(doc, "CHƯƠNG 6: GIỚI HẠN NGHIÊN CỨU")

    add_h2(doc, "6.1. Giới hạn về phạm vi đo và môi trường")
    add_para(
        doc,
        "Thứ nhất, phép đo hiệu năng trong báo cáo ghi nhận toàn bộ thời gian thực thi của mỗi lệnh OpenSSL dòng lệnh (bao gồm tạo tiến trình, nạp khóa và đọc/ghi đĩa), không đo trực tiếp hàm mật mã C bên trong cùng một tiến trình. Do đó, các giá trị tuyệt đối từ 5 đến 12 ms phản ánh kịch bản gọi công cụ tách rời chứ không phản ánh thông lượng tối đa của dịch vụ ký số hiệu năng cao. Thứ hai, thực nghiệm chỉ chạy trên một máy ảo VMware duy nhất, không ghim nhân CPU, không cố định xung nhịp và chưa đo riêng mức tiêu thụ CPU, bộ nhớ RAM cũng như thời gian sinh cặp khóa (vốn là điểm RSA-3072 thường chậm hơn rõ rệt so với ECDSA và ML-DSA)."
    )

    add_h2(doc, "6.2. Giới hạn về thống kê và dữ liệu kiểm thử")
    add_para(
        doc,
        "Về thống kê, 300 mẫu đo của mỗi ô được thu thập trong 3 lượt chạy với 3 cặp khóa khác nhau, nên việc gộp chung mẫu khi chạy Bootstrap có thể làm khoảng tin cậy hơi hẹp hơn thực tế nếu có sự biến thiên giữa các cặp khóa. Đồng thời, như đã công bố ở Bảng 4.7, hai lần chạy phụ 30 mẫu có độ nhiễu máy ảo cao hơn khiến thứ hạng của cặp chênh lệch nhỏ ở mức 1 KiB không hoàn toàn cố định. Về dữ liệu kiểm thử, đề tài mới đối chiếu 45/180 mẫu vector NIST chế độ external/pure, chưa kiểm thử chế độ băm trước (preHash) hay chế độ nội bộ, chưa áp dụng bộ vector tham chiếu tương đương cho RSA-PSS và ECDSA, chưa ghim mã commit tải gốc của bộ vector trong tệp kê khai toàn vẹn, và công cụ OpenSSL dòng lệnh hiện chưa hỗ trợ tệp rỗng 0 byte với ML-DSA."
    )

    add_h2(doc, "6.3. Giới hạn về kiến trúc hệ thống và phạm vi so sánh")
    add_para(
        doc,
        "Về mặt kiến trúc, nguyên mẫu mới dừng ở mức ký và xác minh tệp tách rời bằng ba cấu hình cơ sở (trong đó ML-DSA mới đo tốc độ cho bộ tham số ML-DSA-44, chưa đo mở rộng ML-DSA-65 và ML-DSA-87). Tệp chữ ký hiện chưa đóng gói kèm siêu dữ liệu thuật toán hay chính sách chấp nhận thuật toán để chống tấn công hạ cấp hoàn chỉnh, và hệ thống chưa tích hợp hạ tầng chứng thư số PKI hay quản lý thu hồi khóa. Toàn bộ bốn nhóm giới hạn cùng mức độ ảnh hưởng và hướng khắc phục được tổng hợp minh bạch trong Bảng 6.1."
    )

    add_table(
        doc,
        "Bảng 6.1: Tổng hợp các giới hạn của nghiên cứu, ảnh hưởng và hướng khắc phục",
        ["Nhóm giới hạn", "Ảnh hưởng tới kết luận", "Hướng khắc phục trong tương lai"],
        [
            ["Đo trọn gói lệnh CLI trên 1 máy ảo", "Chi phí tiến trình (~5 ms) che lấp chênh lệch nhỏ ở tệp 1 KiB; chưa có số liệu CPU/RAM và sinh khóa.", "Đo trực tiếp qua API trong tiến trình trên máy vật lý; bổ sung đo sinh khóa và tài nguyên."],
            ["Mẫu lồng trong 3 lượt; nhiễu máy ảo", "Khoảng tin cậy Bootstrap có thể hơi hẹp; thứ hạng tệp nhỏ nhạy với nhiễu.", "Tăng số lượt và số cặp khóa độc lập; ghim nhân CPU khi chạy đo."],
            ["Phạm vi kiểm thử 45/180 vector; tệp 0 byte", "Chưa đánh giá chế độ HashML-DSA và không thay thế chứng nhận NIST chính thức.", "Mở rộng kiểm thử chế độ preHash và ghim mã commit nguồn NIST ACVP."],
            ["Chỉ đo ML-DSA-44; chưa có gói chữ ký và PKI", "Chưa phản ánh chi phí của ML-DSA-65/87 và chưa hoàn thiện chống hạ cấp.", "Bổ sung ML-DSA-65/87, thiết kế gói chữ ký gắn mã thuật toán và tích hợp chứng thư số."],
        ],
        col_widths_cm=[4.2, 5.8, 6.0],
    )

    # =========================================================================
    # CHƯƠNG 7: KẾT LUẬN
    # =========================================================================
    add_chapter(doc, "CHƯƠNG 7: KẾT LUẬN")

    add_h2(doc, "7.1. Tóm tắt kết quả đạt được")
    add_para(
        doc,
        "Báo cáo đã hoàn thành việc xây dựng và đánh giá một nguyên mẫu thực nghiệm công bằng nhằm so sánh ba họ thuật toán chữ ký số RSA-3072 PSS, ECDSA P-256 và ML-DSA-44 cho bài toán ký tài liệu trên nền tảng Ubuntu 24.04 và OpenSSL 3.5.9, qua đó trả lời đầy đủ cả ba câu hỏi nghiên cứu đặt ra."
    )
    add_para(
        doc,
        "Thứ nhất, về độ đúng mật mã (CH1), nguyên mẫu vượt qua 24/24 tình huống kiểm thử tích hợp đúng và lỗi (công bố minh bạch giới hạn công cụ dòng lệnh đối với tệp 0 byte của ML-DSA) và đạt 45/45 mẫu khi đối chiếu bộ vector chuẩn NIST FIPS 204 chế độ thuần (trải đều trên ML-DSA-44, ML-DSA-65 và ML-DSA-87), không ghi nhận sai sót nhận nhầm hay từ chối nhầm."
    )
    add_para(
        doc,
        "Thứ hai, về hiệu năng thực thi (CH2), trên 5.400 mẫu đo chính thức kèm kiểm định hoán vị hiệu chỉnh Holm (12/18 cặp có ý nghĩa ở mức 5%), ECDSA P-256 đạt tốc độ ký nhanh nhất ở mọi cỡ tài liệu. Ở cỡ tài liệu nhỏ và vừa (1 KiB và 64 KiB), ML-DSA-44 ký nhanh hơn RSA-3072 PSS từ 1,40 đến 1,79 ms (p Holm = 0,0036), còn phép xác minh ở 1 KiB chưa phát hiện khác biệt có ý nghĩa giữa ba thuật toán. Khi tài liệu tăng lên 1 MiB, ML-DSA-44 tăng độ trễ mạnh lên 11,347 ms (ký) và 9,627 ms (xác minh), chậm hơn rõ rệt so với cả RSA-PSS lẫn ECDSA. Ba nhận định cốt lõi này tiếp tục giữ vững tuyệt đối 9/9 lượt khi kiểm tra độ nhạy qua hai lần chạy phụ."
    )
    add_para(
        doc,
        "Thứ ba, về đặc tính kích thước (CH3), ML-DSA-44 tạo ra sự đánh đổi rõ rệt nhất về dung lượng lưu trữ với chữ ký cố định 2.420 byte (gấp 34,1 lần ECDSA P-256 và 6,3 lần RSA-3072 PSS) cùng khóa công khai SPKI DER 1.334 byte (gấp 14,7 lần ECDSA và 3,2 lần RSA-PSS)."
    )

    add_h2(doc, "7.2. Đóng góp của đề tài")
    add_bullet(doc, "Về nguyên mẫu thực nghiệm", "Hoàn thiện công cụ ký và xác minh tài liệu tách rời gọn nhẹ theo hướng linh hoạt mật mã, vận hành thống nhất cho cả ba họ thuật toán mà không phụ thuộc thư viện ngoài thư viện chuẩn Python và OpenSSL 3.5.9.")
    add_bullet(doc, "Về phương pháp đánh giá", "Kết hợp đồng bộ kiểm thử 24 tình huống lỗi, đối chiếu 45 vector chuẩn NIST và bộ đo 5.400 mẫu có khoảng tin cậy 95% Bootstrap, hiệu chỉnh đa kiểm định Holm và kiểm tra độ nhạy 9 lượt.")
    add_bullet(doc, "Về giá trị ứng dụng", "Cung cấp số liệu định lượng về điểm giao cắt hiệu năng tại 1 MiB và ước tính chi phí lưu trữ theo quy mô tài liệu, hỗ trợ xây dựng lộ trình chuyển đổi hậu lượng tử thực tế.")

    add_h2(doc, "7.3. Hướng phát triển trong tương lai")
    add_para(
        doc,
        "Từ nền tảng và các giới hạn đã chỉ ra, đề tài có thể tiếp tục mở rộng theo ba hướng chính: (1) nâng cấp cơ chế linh hoạt mật mã bằng định dạng gói chữ ký có gắn phiên bản, mã thuật toán, bộ tham số và bộ kiểm thử chống tấn công hạ cấp; (2) mở rộng ma trận đo sang hai mức bảo mật cao hơn là ML-DSA-65 và ML-DSA-87, đánh giá thêm chế độ băm trước HashML-DSA, đo riêng thời gian sinh khóa và thử nghiệm trên tập tài liệu PDF thực tế; và (3) chuyển sang đo trực tiếp qua API trong tiến trình kết hợp đóng gói container khóa phiên bản nhằm nâng cao độ chính xác và khả năng tái lập trên nhiều nền tảng phần cứng."
    )

    # =========================================================================
    # TÀI LIỆU THAM KHẢO (một bài báo nền có DOI)
    # =========================================================================
    add_chapter(doc, "TÀI LIỆU THAM KHẢO")

    refs = [
        ("[1] ", "Fathenojavan, S., Moeini, A., & Haj Seyyed Javadi, H. (2025). A post-quantum lattice-based lightweight anonymous authentication scheme for IoT. Journal of Cybersecurity, 11(1), tyaf004. DOI: https://doi.org/10.1093/cybsec/tyaf004"),
    ]
    for num, body in refs:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.5
        p.paragraph_format.left_indent = Cm(1.0)
        p.paragraph_format.first_line_indent = Cm(-1.0)
        p.paragraph_format.space_after = Pt(8)
        set_run_font(p.add_run(num), size=13, bold=True)
        set_run_font(p.add_run(body), size=13)

    doc.save(str(OUT_DOCX))
    return doc


# =============================================================================
# DÀN TRANG THẬT BẰNG BỘ CHUYỂN ĐỔI CỦA ONLYOFFICE ĐỂ LẤY SỐ TRANG
# =============================================================================
X2T = Path(r"C:\Program Files\ONLYOFFICE\DesktopEditors\converter\x2t.exe")
OO_FONTS = Path(os.environ.get("LOCALAPPDATA", "")) / "ONLYOFFICE" / "DesktopEditors" / "data" / "fonts"


def render_pages(docx_path):
    """Trả về danh sách chữ của từng trang PDF (đã bỏ khoảng trắng)."""
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        shutil.copy2(docx_path, td / "in.docx")
        (td / "tmp").mkdir()
        (td / "p.xml").write_text(
            '<?xml version="1.0" encoding="utf-8"?><TaskQueueDataConvert>'
            f'<m_sFileFrom>{td / "in.docx"}</m_sFileFrom><m_sFileTo>{td / "out.pdf"}</m_sFileTo>'
            f'<m_nFormatTo>513</m_nFormatTo><m_sFontDir>{OO_FONTS}</m_sFontDir>'
            f'<m_sAllFontsPath>{OO_FONTS / "AllFonts.js"}</m_sAllFontsPath>'
            f'<m_sTempDir>{td / "tmp"}</m_sTempDir></TaskQueueDataConvert>', encoding="utf-8")
        subprocess.run([str(X2T), str(td / "p.xml")], check=True, capture_output=True, timeout=110)
        with pymupdf.open(td / "out.pdf") as pdf:
            return [re.sub(r"\s+", "", page.get_text()) for page in pdf]


def locate(pages):
    """Tìm trang của từng đề mục và chú thích trong phần thân, theo đúng thứ tự."""
    norm = lambda t: re.sub(r"\s+", "", t)
    body = max(i for i, t in enumerate(pages) if norm(ENTRIES["toc"][0][1]) in t)
    found = {}
    for kind, items in ENTRIES.items():
        at = body
        for _, text, name in items:
            at = next((i for i in range(at, len(pages)) if norm(text) in pages[i]), None)
            if at is None:
                raise RuntimeError(f"Không tìm thấy trong bản dàn trang: {text}")
            found[name] = at - body + 1      # số trang in ra, Chương 1 là trang 1
    return found


def audit(doc, pages):
    text = "\n".join(t.text or "" for t in doc.element.body.iter(qn("w:t")))
    forbidden = ["=>", "->", "→", "$$", "—", "arXiv", "arxiv", "[2]", "[3]", "[4]", "Mở tệp bằng"]
    bad = {k: text.count(k) for k in forbidden if k in text}
    assert not bad, f"Còn ký tự cấm: {bad}"
    first = PAGES[ENTRIES["toc"][0][2]]
    refs = PAGES[ENTRIES["toc"][-1][2]]
    assert len(pages) <= 45, f"Vượt 45 trang: {len(pages)}"
    print("DOI:", sorted(set(re.findall(r"10\.\d{4,}/[^\s]+", text))))
    print("Bảng có số:", len(ENTRIES["Bang"]), "| Hình:", len(ENTRIES["Hinh"]))
    front = len(pages) - max(PAGES.values()) - 2
    assert first == 1, "Chương 1 phải là trang 1"
    print(f"Tổng số trang: {len(pages)} = 2 bìa + {front} trang phần đầu + {max(PAGES.values())} trang phần chính")
    print(f"Chương 1 đến 7: trang {first}-{refs - 1}; Tài liệu tham khảo: trang {refs}")
    print("Ký tự cấm: 0")


def main():
    build_report()                       # lượt 1: thu thập đề mục
    for _ in range(5):                   # lặp tới khi số trang in ra khớp bản dàn trang
        for k in PREV:
            PREV[k] = list(ENTRIES[k])
        doc = build_report()
        pages = render_pages(OUT_DOCX)
        found = locate(pages)
        if found == PAGES:
            break
        PAGES.clear()
        PAGES.update(found)
    else:
        raise RuntimeError("Số trang mục lục không hội tụ")
    audit(doc, pages)
    if PKG_DOCX.parent.exists():
        shutil.copy2(OUT_DOCX, PKG_DOCX)
    print("Đã lưu:", OUT_DOCX)


if __name__ == "__main__":
    main()
