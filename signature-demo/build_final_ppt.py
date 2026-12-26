"""Tạo file PowerPoint thuần (.pptx) phong cách PowerPoint cơ bản, tối giản (không card bo tròn, không thanh trang trí):
'So sánh RSA-PSS, ECDSA và ML-DSA cho chữ ký tài liệu'
Logo HCMUNRE chỉ đặt ở trang bìa (giữa, dưới tên trường màu đen).
"""

import json
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION
from pptx.chart.data import CategoryChartData
from pptx.oxml.ns import qn

ROOT = Path(r"D:\mon hoc\ThinhAndTuan\Thinh")
LOGO_PATH = Path(r"C:\Users\ADMIN\.gemini\antigravity-cli\brain\c2ed8e09-2a46-42ff-b90a-e3a76b592922\.user_uploaded\uploaded_media_1797226261154.png")
ANALYSIS_DIR = ROOT / "signature-demo" / "results" / "analysis_ubuntu_20261018"
STATS = json.loads((ANALYSIS_DIR / "stats_summary.json").read_text(encoding="utf-8"))
OUT_PPTX = ROOT / "output" / "ppt" / "1150070040_NguyenPhuocThinh_11TMDT_BCCK_DoAn.pptx"
OUT_PPTX.parent.mkdir(parents=True, exist_ok=True)

# Tông màu tối giản trắng - đen - xám (biểu đồ dùng 3 màu chuẩn dễ phân biệt)
C_BLACK = RGBColor(0, 0, 0)
C_DARK = RGBColor(30, 30, 30)
C_GRAY = RGBColor(90, 90, 90)
C_LIGHT_GRAY = RGBColor(242, 242, 242)
C_BORDER = RGBColor(0, 0, 0)
C_WHITE = RGBColor(255, 255, 255)

# 3 màu chuẩn cho biểu đồ so sánh 3 thuật toán
CH_BLUE = RGBColor(47, 85, 151)
CH_GREEN = RGBColor(84, 130, 53)
CH_ORANGE = RGBColor(197, 90, 17)

FONT = "Times New Roman"


def set_vi_lang(run):
    """Đặt ngôn ngữ vi-VN để PowerPoint không gạch đỏ chính tả tiếng Việt."""
    rPr = run._r.get_or_add_rPr()
    rPr.set("lang", "vi-VN")


def set_slide_bg(slide):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = C_WHITE


def add_title(slide, title_text, slide_num):
    tb = slide.shapes.add_textbox(Inches(0.65), Inches(0.42), Inches(12.0), Inches(0.70))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = title_text
    run.font.name = FONT
    run.font.size = Pt(26)
    run.font.bold = True
    run.font.color.rgb = C_BLACK
    set_vi_lang(run)

    # Chỉ giữ số trang nhỏ góc phải dưới
    tb_pg = slide.shapes.add_textbox(Inches(12.2), Inches(7.05), Inches(0.75), Inches(0.30))
    p_pg = tb_pg.text_frame.paragraphs[0]
    p_pg.alignment = PP_ALIGN.RIGHT
    r_pg = p_pg.add_run()
    r_pg.text = str(slide_num)
    r_pg.font.name = FONT
    r_pg.font.size = Pt(11)
    r_pg.font.color.rgb = C_GRAY


def add_bullets(slide, left, top, width, height, heading=None, items=None, font_size=16, space_after=8):
    """Ghi nội dung dạng chấm tròn thuần trực tiếp trên nền trắng (không hộp, không viền)."""
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0

    first = True
    if heading:
        p = tf.paragraphs[0]
        r = p.add_run()
        r.text = heading
        r.font.name = FONT
        r.font.size = Pt(font_size + 2)
        r.font.bold = True
        r.font.color.rgb = C_BLACK
        set_vi_lang(r)
        p.space_after = Pt(8)
        first = False

    for item in (items or []):
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.space_after = Pt(space_after)
        # Nếu có dấu ":" ở phần nhãn đầu thì in đậm phần nhãn
        if isinstance(item, tuple):
            lead, body = item
            r1 = p.add_run()
            r1.text = f"• {lead}: "
            r1.font.name = FONT
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = C_BLACK
            set_vi_lang(r1)

            r2 = p.add_run()
            r2.text = body
            r2.font.name = FONT
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = C_DARK
            set_vi_lang(r2)
        else:
            r = p.add_run()
            r.text = f"• {item}"
            r.font.name = FONT
            r.font.size = Pt(font_size)
            r.font.color.rgb = C_DARK
            set_vi_lang(r)
    return tb


def set_cell_border(cell, color="000000", width="12700"):
    tcPr = cell._tc.get_or_add_tcPr()
    for edge in ("lnL", "lnR", "lnT", "lnB"):
        ln = tcPr.find(qn(f"a:{edge}"))
        if ln is not None:
            tcPr.remove(ln)
        ln = tcPr.makeelement(qn(f"a:{edge}"), {"w": width, "cap": "flat", "cmpd": "sng", "algn": "ctr"})
        solidFill = ln.makeelement(qn("a:solidFill"), {})
        srgbClr = solidFill.makeelement(qn("a:srgbClr"), {"val": color})
        solidFill.append(srgbClr)
        ln.append(solidFill)
        tcPr.append(ln)


def add_plain_table(slide, left, top, width, height, headers, rows, col_widths=None, font_size=12.5):
    """Bảng trắng đen sạch sẽ chuẩn học thuật."""
    tbl_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = tbl_shape.table
    if col_widths:
        for i, w in enumerate(col_widths):
            tbl.columns[i].width = Inches(w)

    for c_idx, h in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_LIGHT_GRAY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        set_cell_border(cell, "000000", "12700")
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = str(h)
        r.font.name = FONT
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = C_BLACK
        set_vi_lang(r)

    for r_idx, row in enumerate(rows):
        for c_idx, val in enumerate(row):
            cell = tbl.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = C_WHITE
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            set_cell_border(cell, "444444", "9525")
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c_idx == 0 else PP_ALIGN.CENTER
            r = p.add_run()
            r.text = str(val)
            r.font.name = FONT
            r.font.size = Pt(font_size)
            r.font.bold = (c_idx == 0)
            r.font.color.rgb = C_BLACK if c_idx == 0 else C_DARK
            set_vi_lang(r)
    return tbl_shape


def add_bw_box(slide, left, top, width, height, text, font_size=13, bold=False):
    """Shape đơn giản nền trắng, viền đen, không bóng đổ."""
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    s.fill.solid()
    s.fill.fore_color.rgb = C_WHITE
    s.line.color.rgb = C_BLACK
    s.line.width = Pt(1.25)
    s.shadow.inherit = False
    tf = s.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = text
    r.font.name = FONT
    r.font.size = Pt(font_size)
    r.font.bold = bold
    r.font.color.rgb = C_BLACK
    set_vi_lang(r)
    return s


def add_bw_arrow(slide, left, top, width=0.36, height=0.22):
    a = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(left), Inches(top), Inches(width), Inches(height))
    a.fill.solid()
    a.fill.fore_color.rgb = C_BLACK
    a.line.fill.background()
    a.shadow.inherit = False
    return a


def build_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    cell_map = {(c["algorithm"], c["size_bytes"], c["operation"]): c for c in STATS["summary_cells"]}

    # =========================================================================
    # SLIDE 1: TRANG BÌA (Tên trường giữa trên logo không màu, logo ở giữa,
    #          tên đề tài & thông tin GVHD/họ tên bên trái có lề hợp lý)
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1)

    # Tên trường căn giữa phía trên logo, chữ đen (không màu)
    tb_uni = s1.shapes.add_textbox(Inches(1.0), Inches(0.45), Inches(11.333), Inches(0.55))
    tf_u = tb_uni.text_frame
    tf_u.word_wrap = True
    p_u = tf_u.paragraphs[0]
    p_u.alignment = PP_ALIGN.CENTER
    ru = p_u.add_run()
    ru.text = "TRƯỜNG ĐẠI HỌC TÀI NGUYÊN VÀ MÔI TRƯỜNG TP. HỒ CHÍ MINH"
    ru.font.name = FONT
    ru.font.size = Pt(20)
    ru.font.bold = True
    ru.font.color.rgb = C_BLACK
    set_vi_lang(ru)

    # Logo ở chính giữa, ngay dưới tên trường
    if LOGO_PATH.exists():
        logo_size = 1.55
        s1.shapes.add_picture(
            str(LOGO_PATH),
            Inches((13.333 - logo_size) / 2),
            Inches(1.10),
            width=Inches(logo_size),
            height=Inches(logo_size),
        )

    # Tên đề tài bên trái, khoảng cách vừa phải (không quá sát trái, không quá giữa)
    tb_title = s1.shapes.add_textbox(Inches(1.25), Inches(3.20), Inches(10.8), Inches(1.75))
    tf_t = tb_title.text_frame
    tf_t.word_wrap = True
    tf_t.margin_left = tf_t.margin_top = 0

    pt0 = tf_t.paragraphs[0]
    rt0 = pt0.add_run()
    rt0.text = "ĐỀ TÀI:"
    rt0.font.name = FONT
    rt0.font.size = Pt(16)
    rt0.font.bold = True
    rt0.font.color.rgb = C_GRAY
    set_vi_lang(rt0)
    pt0.space_after = Pt(6)

    pt1 = tf_t.add_paragraph()
    rt1 = pt1.add_run()
    rt1.text = "SO SÁNH RSA-PSS, ECDSA VÀ ML-DSA\nCHO CHỮ KÝ TÀI LIỆU"
    rt1.font.name = FONT
    rt1.font.size = Pt(32)
    rt1.font.bold = True
    rt1.font.color.rgb = C_BLACK
    set_vi_lang(rt1)

    # Thông tin GVHD, Họ tên ở bên trái (cùng trục lề 1.25")
    tb_info = s1.shapes.add_textbox(Inches(1.25), Inches(5.30), Inches(10.5), Inches(1.65))
    tf_i = tb_info.text_frame
    tf_i.word_wrap = True
    tf_i.margin_left = tf_i.margin_top = 0

    info_lines = [
        ("Giảng viên hướng dẫn: ", "TS. Phạm Trọng Huỳnh"),
        ("Sinh viên thực hiện: ", "Nguyễn Phước Thịnh"),
        ("MSSV: ", "1150070040   |   Lớp: 11TMDT"),
    ]
    for idx, (k, v) in enumerate(info_lines):
        pi = tf_i.paragraphs[0] if idx == 0 else tf_i.add_paragraph()
        pi.space_after = Pt(6)
        rk = pi.add_run()
        rk.text = k
        rk.font.name = FONT
        rk.font.size = Pt(16)
        rk.font.bold = True
        rk.font.color.rgb = C_BLACK
        set_vi_lang(rk)

        rv = pi.add_run()
        rv.text = v
        rv.font.name = FONT
        rv.font.size = Pt(16)
        rv.font.color.rgb = C_DARK
        set_vi_lang(rv)

    # =========================================================================
    # SLIDE 2: 1. GIỚI THIỆU — BỐI CẢNH & BÀI TOÁN
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    set_slide_bg(s2)
    add_title(s2, "1. Giới thiệu: Bối cảnh và bài toán", 2)

    # Slide 2
    add_bullets(
        s2, 0.70, 1.30, 11.9, 5.7,
        items=[
            ("Hạn chế của thuật toán ký số cũ", "Các thuật toán ký số phổ biến như RSA-PSS và ECDSA đã ra đời từ lâu, không còn đảm bảo an toàn trong thời đại máy tính lượng tử và dễ bị tấn công phá vỡ."),
            ("Chuẩn hóa mật mã hậu lượng tử", "Trước nguy cơ đó, Viện Tiêu chuẩn và Công nghệ Quốc gia Hoa Kỳ (NIST) đã ban hành chuẩn FIPS 204 nhằm thay thế dần chữ ký số cổ điển."),
            ("Sự ra đời của ML-DSA", "Thuật toán ML-DSA (dựa trên lưới) được NIST lựa chọn làm chuẩn chữ ký số hậu lượng tử chính nhờ khả năng kháng tấn công lượng tử."),
            ("Nhu cầu kiểm thử và so sánh thực tế", "Dù đã được ban hành, ML-DSA vẫn cần được kiểm thử độ đúng và so sánh thực tế với RSA-PSS, ECDSA về tốc độ ký/xác minh và kích thước khóa/chữ ký trước khi áp dụng cho chữ ký tài liệu."),
        ],
        font_size=18,
        space_after=14,
    )

    # =========================================================================
    # SLIDE 3: 1. GIỚI THIỆU — TỔNG HỢP CHUẨN & DỮ LIỆU LIÊN QUAN
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    set_slide_bg(s3)
    add_title(s3, "1. Giới thiệu: Thuật toán và dữ liệu kiểm thử", 3)

    add_plain_table(
        s3, 0.65, 1.55, 12.0, 4.10,
        headers=["Thuật toán", "Thông số thuật toán", "Dữ liệu kiểm thử"],
        rows=[
            ["RSA-PSS", "RSA 3072-bit, SHA-256, padding PSS, MGF1, salt 32 bytes", "Tài liệu mẫu & 3 cỡ tài liệu (1 KiB, 64 KiB, 1 MiB)"],
            ["ECDSA", "Đường cong P-256 (prime256v1), SHA-256, chữ ký DER", "Tài liệu mẫu & 3 cỡ tài liệu (1 KiB, 64 KiB, 1 MiB)"],
            ["ML-DSA", "ML-DSA-44 (NIST FIPS 204), pure, context rỗng", "Bộ vector chuẩn NIST (JSON) & 3 cỡ tài liệu"],
        ],
        col_widths=[2.2, 4.9, 4.9],
        font_size=18,
    )

    # =========================================================================
    # SLIDE 4: 1. GIỚI THIỆU — KHOẢNG TRỐNG & CÂU HỎI NGHIÊN CỨU (RÚT GỌN)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    set_slide_bg(s4)
    add_title(s4, "1. Giới thiệu: Khoảng trống và câu hỏi nghiên cứu", 4)

    add_bullets(
        s4, 0.70, 1.40, 5.75, 5.3,
        heading="Khoảng trống cần giải quyết",
        items=[
            "Nhiều tài liệu chỉ nêu lý thuyết ML-DSA lớn hoặc chậm hơn, ít đo thực tế cả 3 thuật toán trên cùng một máy.",
            "Thiếu kiểm định thống kê (95% CI, p-value) và kiểm tra độ ổn định qua nhiều lượt chạy.",
            "Ít kết hợp kiểm thử bằng bộ vector chuẩn NIST cùng các trường hợp lỗi (sửa file, sai khóa, cắt chữ ký, file rỗng).",
        ],
        font_size=18,
        space_after=10,
    )
    add_bullets(
        s4, 6.85, 1.40, 5.80, 5.3,
        heading="Câu hỏi nghiên cứu",
        items=[
            ("Câu hỏi 1 (Độ đúng)", "Cả 3 thuật toán có đạt 100% trên 24 ca kiểm thử lỗi và 45 vector chuẩn NIST hay không?"),
            ("Câu hỏi 2 (Tốc độ)", "Khi file tăng từ 1 KiB lên 1 MiB, độ trễ ký và xác minh của ML-DSA so với RSA-PSS và ECDSA thay đổi thế nào?"),
            ("Câu hỏi 3 (Kích thước)", "Khóa và chữ ký của ML-DSA phình to hơn bao nhiêu lần so với RSA-PSS và ECDSA?"),
        ],
        font_size=18,
        space_after=10,
    )

    # =========================================================================
    # SLIDE 5: 2. MỤC TIÊU NGHIÊN CỨU TỔNG QUÁT
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    set_slide_bg(s5)
    add_title(s5, "2. Mục tiêu nghiên cứu tổng quát", 5)

    add_plain_table(
        s5, 0.65, 1.45, 12.0, 5.1,
        headers=["Mục tiêu", "Nội dung thực hiện", "Kết quả đạt được"],
        rows=[
            [
                "Mục tiêu 1:\nHệ thống ký &\nChuyển đổi linh hoạt",
                "Xây dựng công cụ ký và xác minh tài liệu dùng chung cho 3 thuật toán RSA-PSS, ECDSA và ML-DSA, cho phép đổi thuật toán mà không đổi quy trình.",
                "Thực hiện sinh khóa, ký và xác minh thống nhất trên cả 3 thuật toán."
            ],
            [
                "Mục tiêu 2:\nKiểm thử độ đúng &\nXử lý tình huống lỗi",
                "Đối chiếu độ đúng của ML-DSA với bộ vector chuẩn NIST FIPS 204 và kiểm thử các tình huống sửa tài liệu, sai khóa, hỏng chữ ký.",
                "Đạt 24/24 tình huống kiểm thử và 45/45 vector chuẩn NIST."
            ],
            [
                "Mục tiêu 3:\nĐánh giá công bằng &\nKiểm định thống kê",
                "Đo hiệu năng trên cùng môi trường qua 3 lượt độc lập (5.400 mẫu), so sánh kích thước khóa/chữ ký và kiểm định thống kê (95% CI, p-value).",
                "Bảng số liệu, biểu đồ so sánh và bằng chứng tái lập đầy đủ."
            ],
        ],
        col_widths=[2.6, 5.7, 3.7],
        font_size=14,
    )

    # =========================================================================
    # SLIDE 6: 3. DỮ LIỆU VÀ PHƯƠNG PHÁP — DỮ LIỆU & TIỀN XỬ LÝ
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    set_slide_bg(s6)
    add_title(s6, "3. Dữ liệu và Phương pháp: Dữ liệu kiểm thử và tiền xử lý", 6)

    add_bullets(
        s6, 0.55, 1.25, 5.95, 5.7,
        heading="1) Bộ dữ liệu kiểm thử chuẩn NIST (ML-DSA)",
        items=[
            "Nguồn: Bộ vector kiểm thử chính thức từ NIST cho chuẩn ML-DSA (FIPS 204).",
            "Quy mô: 180 mẫu kiểm thử chia thành 12 nhóm, không có mẫu trùng lặp.",
            "Phạm vi chọn lọc: 45 mẫu chế độ chuẩn thuần (9 mẫu hợp lệ, 36 mẫu không hợp lệ); bỏ qua 135 mẫu ngoài phạm vi.",
            "Chuẩn hóa khóa: đóng gói khóa công khai thô sang định dạng chuẩn SPKI DER để kiểm định.",
            "Kiểm soát toàn vẹn: kiểm tra mã băm SHA-256 trước khi chạy; chỉ đối chiếu đáp án sau khi xác minh xong.",
        ],
        font_size=18,
        space_after=6,
    )
    add_bullets(
        s6, 6.75, 1.25, 6.00, 5.7,
        heading="2) Tập tài liệu đo hiệu năng",
        items=[
            "Chuẩn bị 3 cỡ tài liệu đại diện: nhỏ (1 KiB), vừa (64 KiB) và lớn (1 MiB).",
            "Dữ liệu đo được tạo cố định để đảm bảo mọi thuật toán đều chạy trên cùng một bộ tài liệu.",
            "Tự động loại bỏ tài liệu trùng nội dung bằng mã băm SHA-256.",
            "Không chia tập huấn luyện/kiểm thử vì đây là thuật toán mật mã xác định, không phải học máy.",
            "Khóa mật mã và yếu tố ngẫu nhiên khi ký đều do OpenSSL tạo độc lập theo đúng chuẩn an toàn.",
        ],
        font_size=18,
        space_after=6,
    )

    # =========================================================================
    # SLIDE 7: 3. DỮ LIỆU VÀ PHƯƠNG PHÁP — KIẾN TRÚC CLI (SHAPE ĐƠN TRẮNG ĐEN)
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    set_slide_bg(s8)
    add_title(s8, "3. Dữ liệu và Phương pháp: Quy trình ký số và tính linh hoạt mật mã", 7)

    y_box = 1.25
    add_bw_box(s8, 0.50, y_box, 2.10, 1.05, "1. Yêu cầu thao tác\nSinh khóa / Ký /\nXác minh", font_size=14, bold=True)
    add_bw_arrow(s8, 2.68, y_box + 0.42)
    add_bw_box(s8, 3.12, y_box, 2.10, 1.05, "2. Chọn thuật toán\nRSA-PSS / ECDSA /\nML-DSA-44", font_size=14, bold=True)
    add_bw_arrow(s8, 5.30, y_box + 0.42)
    add_bw_box(s8, 5.74, y_box, 2.10, 1.05, "3. Kiểm tra đầu vào\nKhóa, tài liệu,\nchữ ký", font_size=14, bold=True)
    add_bw_arrow(s8, 7.92, y_box + 0.42)
    add_bw_box(s8, 8.36, y_box, 2.05, 1.05, "4. Thực thi mật mã\nThư viện chuẩn\nOpenSSL 3.5.9", font_size=14, bold=True)
    add_bw_arrow(s8, 10.49, y_box + 0.42)
    add_bw_box(s8, 10.93, y_box, 1.85, 1.05, "5. Kết quả\nChữ ký số &\nHợp lệ / Từ chối", font_size=14, bold=True)

    add_bullets(
        s8, 0.55, 2.55, 5.95, 4.4,
        heading="Tính linh hoạt mật mã (Crypto-Agility)",
        items=[
            "Cho phép thay đổi giữa RSA-PSS, ECDSA và ML-DSA trên cùng một quy trình sử dụng thống nhất.",
            "Cấu hình từng thuật toán được khóa chặt, không tự ý hạ cấp hoặc chuyển đổi thuật toán khi xảy ra lỗi.",
            "Kiểm tra tính tương thích khóa công khai trước khi xác minh và từ chối ghi đè khóa/chữ ký cũ.",
            "Toàn bộ phép toán mật mã được giao cho thư viện chuẩn OpenSSL 3.5.9, không tự viết lại toán mật mã.",
        ],
        font_size=18,
        space_after=5,
    )
    add_bullets(
        s8, 6.75, 2.55, 6.00, 4.4,
        heading="Các kịch bản kiểm thử an toàn",
        items=[
            "Kiểm tra khả năng phát hiện khi tài liệu bị sửa đổi, chữ ký bị chỉnh sửa hoặc cắt ngắn.",
            "Kiểm tra tình huống dùng sai khóa công khai, khóa bị hỏng hoặc thiếu tài liệu.",
            "Giả định khóa riêng được bảo vệ an toàn cục bộ và khóa công khai đúng được trao đổi qua kênh tin cậy.",
        ],
        font_size=18,
        space_after=5,
    )

    # =========================================================================
    # SLIDE 8: 3. DỮ LIỆU VÀ PHƯƠNG PHÁP — QUY TRÌNH ĐO & THỐNG KÊ
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    set_slide_bg(s9)
    add_title(s9, "3. Dữ liệu và Phương pháp: Quy trình đo và kiểm định thống kê", 8)

    add_bullets(
        s9, 0.55, 1.25, 5.95, 5.7,
        heading="Quy trình thực nghiệm công bằng",
        items=[
            "Môi trường: Ubuntu 24.04 (2 vCPU, RAM 4 GiB), OpenSSL 3.5.9.",
            "Quy mô đo: 3 lượt độc lập × 100 lần × 3 thuật toán × 3 cỡ tài liệu × 2 thao tác = 5.400 mẫu.",
            "Trộn ngẫu nhiên thứ tự chạy giữa các thuật toán để tránh sai lệch theo thời điểm đo.",
            "Chạy làm nóng 3 lần trước mỗi lượt và tạo cặp khóa mới cho từng lượt đo.",
            "Ghi nhận toàn bộ thời gian thực thi và lưu đầy đủ dữ liệu gốc để đảm bảo tái lập.",
        ],
        font_size=18,
        space_after=6,
    )
    add_bullets(
        s9, 6.75, 1.25, 6.00, 5.7,
        heading="Tiêu chí đánh giá & Kiểm định thống kê",
        items=[
            "Tốc độ xử lý: Trung bình (Mean), Trung vị (Median), độ lệch chuẩn và phân vị 95% (P95).",
            "Chi phí không gian: kích thước khóa riêng, khóa công khai và kích thước chữ ký (bytes).",
            "Độ đúng: tỷ lệ vượt qua trên 24 tình huống kiểm thử lỗi và 45 vector chuẩn NIST.",
            "Khoảng tin cậy 95% (Bootstrap 2.000 lần) cho độ trễ trung bình và mức chênh lệch.",
            "Kiểm định thống kê (Permutation test, α = 0,05) để xác nhận sự khác biệt có ý nghĩa.",
        ],
        font_size=18,
        space_after=6,
    )

    # =========================================================================
    # SLIDE 9: 4. KẾT QUẢ — BẢNG BASELINE 5.400 MẪU
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    set_slide_bg(s10)
    add_title(s10, "4. Kết quả thực nghiệm: Bảng tổng hợp Baseline (5.400 mẫu)", 9)

    size_lbl = {1024: "1 KiB", 65536: "64 KiB", 1048576: "1 MiB"}
    alg_lbl = {"rsa-pss": "RSA-PSS", "ecdsa": "ECDSA", "ml-dsa": "ML-DSA-44"}
    t_rows = []
    for sz in (1024, 65536, 1048576):
        for alg in ("rsa-pss", "ecdsa", "ml-dsa"):
            cs = cell_map[(alg, sz, "sign")]
            cv = cell_map[(alg, sz, "verify")]
            t_rows.append([
                f"{size_lbl[sz]} — {alg_lbl[alg]}",
                f"{cs['mean_ms']:.3f} [{cs['ci95_lo']:.2f}, {cs['ci95_hi']:.2f}]",
                f"{cs['median_ms']:.3f}",
                f"{cs['p95_ms']:.3f}",
                f"{cv['mean_ms']:.3f} [{cv['ci95_lo']:.2f}, {cv['ci95_hi']:.2f}]",
                f"{cv['median_ms']:.3f}",
                f"{cv['p95_ms']:.3f}",
            ])

    add_plain_table(
        s10, 0.25, 1.18, 12.83, 5.15,
        headers=["Cỡ file — Thuật toán", "Sign Mean [95% CI]", "Sign Med", "Sign P95", "Verify Mean [95% CI]", "Verify Med", "Verify P95"],
        rows=t_rows,
        col_widths=[2.65, 2.45, 1.25, 1.25, 2.73, 1.25, 1.25],
        font_size=14,
    )

    add_bullets(
        s10, 0.45, 6.45, 12.4, 0.65,
        items=["Đơn vị: mili-giây (ms), đo trọn gói trên Ubuntu 24.04 / OpenSSL 3.5.9. Mỗi dòng n = 300 mẫu (3 lượt × 100 lần); không phát sinh lỗi."],
        font_size=14,
        space_after=2,
    )

    # =========================================================================
    # SLIDE 10: 4. KẾT QUẢ — GỘP BIỂU ĐỒ SIGN & VERIFY CẠNH NHAU
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    set_slide_bg(s11)
    add_title(s11, "4. Kết quả thực nghiệm: Độ trễ Ký (Sign) và Xác minh (Verify)", 10)

    ch_colors = [CH_BLUE, CH_GREEN, CH_ORANGE]

    def add_op_chart(slide, op, chart_title, left_in, y_max):
        cd = CategoryChartData()
        cd.categories = ["1 KiB", "64 KiB", "1 MiB"]
        cd.add_series("RSA-3072 PSS", [cell_map[("rsa-pss", s, op)]["mean_ms"] for s in (1024, 65536, 1048576)])
        cd.add_series("ECDSA P-256", [cell_map[("ecdsa", s, op)]["mean_ms"] for s in (1024, 65536, 1048576)])
        cd.add_series("ML-DSA-44", [cell_map[("ml-dsa", s, op)]["mean_ms"] for s in (1024, 65536, 1048576)])
        ch = slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(left_in), Inches(1.25), Inches(6.05), Inches(4.75), cd).chart
        ch.has_title = True
        ch.chart_title.text_frame.text = chart_title
        ch.chart_title.text_frame.paragraphs[0].font.name = FONT
        ch.chart_title.text_frame.paragraphs[0].font.size = Pt(18)
        ch.chart_title.text_frame.paragraphs[0].font.bold = True
        ch.has_legend = True
        ch.legend.position = XL_LEGEND_POSITION.BOTTOM
        ch.legend.include_in_layout = False
        ch.legend.font.name = FONT
        ch.legend.font.size = Pt(14)
        ch.value_axis.has_title = True
        ch.value_axis.axis_title.text_frame.text = "Độ trễ trung bình (ms)"
        ch.value_axis.axis_title.text_frame.paragraphs[0].font.name = FONT
        ch.value_axis.axis_title.text_frame.paragraphs[0].font.size = Pt(14)
        ch.value_axis.tick_labels.font.name = FONT
        ch.value_axis.tick_labels.font.size = Pt(12)
        ch.category_axis.tick_labels.font.name = FONT
        ch.category_axis.tick_labels.font.size = Pt(14)
        ch.value_axis.minimum_scale = 0.0
        ch.value_axis.maximum_scale = y_max
        for i, ser in enumerate(ch.series):
            ser.format.fill.solid()
            ser.format.fill.fore_color.rgb = ch_colors[i]
            ser.has_data_labels = True
            ser.data_labels.number_format = "0.00"
            ser.data_labels.font.name = FONT
            ser.data_labels.font.size = Pt(11)

    add_op_chart(s11, "sign", "Độ trễ phép Ký (Sign)", 0.45, 13.0)
    add_op_chart(s11, "verify", "Độ trễ phép Xác minh (Verify)", 6.80, 11.5)

    add_bullets(
        s11, 0.45, 6.08, 12.4, 1.0,
        items=[
            ("File nhỏ/vừa (1 KiB, 64 KiB)", "ECDSA ký nhanh nhất; ML-DSA-44 ký nhanh hơn RSA-PSS (1,40–1,79 ms); Xác minh 1 KiB cả 3 ngang nhau."),
            ("Điểm giao cắt tại 1 MiB", "ML-DSA-44 tăng vọt lên 11,35 ms (ký) và 9,63 ms (xác minh) do hấp thụ toàn bộ file bằng SHAKE256 nội bộ."),
        ],
        font_size=14,
        space_after=3,
    )

    # =========================================================================
    # SLIDE 11: 4. KẾT QUẢ — KÍCH THƯỚC KHÓA & CHỮ KÝ (100% BẢNG, KHÔNG BIỂU ĐỒ)
    # =========================================================================
    s13 = prs.slides.add_slide(blank)
    set_slide_bg(s13)
    add_title(s13, "4. Kết quả thực nghiệm: Kích thước Khóa và Chữ ký", 11)

    add_plain_table(
        s13, 0.55, 1.35, 12.23, 3.65,
        headers=["Thành phần", "ECDSA P-256", "RSA-3072 PSS", "ML-DSA-44", "ML-DSA so với ECDSA / RSA"],
        rows=[
            ["Khóa riêng (PEM)", "241 B", "2.484 B", "3.613 B", "15,0× / 1,5×"],
            ["Khóa công khai (PEM)", "178 B", "625 B", "1.860 B", "10,4× / 3,0×"],
            ["Khóa riêng (DER)", "121 B", "1.766–1.768 B", "2.626 B", "21,7× / 1,5×"],
            ["Khóa công khai (SPKI DER)", "91 B", "422 B", "1.334 B", "14,7× / 3,2×"],
            ["Chữ ký (Signature)", "70–72 B*", "384 B", "2.420 B", "34,1× / 6,3×"],
        ],
        col_widths=[3.10, 1.85, 2.15, 1.85, 3.28],
        font_size=14,
    )

    add_bullets(
        s13, 0.65, 5.25, 12.0, 1.75,
        heading="Nhận xét chính",
        items=[
            "ECDSA P-256 gọn nhẹ nhất; RSA-3072 PSS ở mức trung bình; ML-DSA-44 có kích thước lớn nhất để đổi lấy khả năng kháng lượng tử.",
            "Chữ ký ML-DSA-44 (2.420 B) lớn gấp 34,1× ECDSA (trung bình 70,96 B) và 6,3× RSA-PSS (384 B).",
            "*Lưu ý: ECDSA mã hóa chữ ký theo chuẩn ASN.1 DER nên độ dài dao động 70–72 B tùy lần ký; DER là dạng nhị phân gọn, PEM là dạng văn bản Base64.",
        ],
        font_size=14,
        space_after=5,
    )

    # =========================================================================
    # SLIDE 12: 4. KẾT QUẢ — KIỂM ĐỊNH THỐNG KÊ (BẢNG GỌN 6 DÒNG DỄ ĐỌC)
    # =========================================================================
    s14 = prs.slides.add_slide(blank)
    set_slide_bg(s14)
    add_title(s14, "4. Kết quả thực nghiệm: Kiểm định thống kê (ML-DSA so với RSA-PSS & ECDSA)", 12)

    pw_map = {(p["size_bytes"], p["operation"], p["alg_a"], p["alg_b"]): p for p in STATS["pairwise_tests"]}
    simple_rows = [
        ("1 KiB | ML-DSA vs RSA-PSS",  "-1,79 ms", "-0,05 ms", "Ký nhanh hơn (p < 0,001); Xác minh ngang nhau"),
        ("1 KiB | ML-DSA vs ECDSA",    "+0,67 ms", "-0,07 ms", "Ký chậm hơn (p < 0,001); Xác minh ngang nhau"),
        ("64 KiB | ML-DSA vs RSA-PSS", "-1,40 ms", "+0,14 ms", "Ký nhanh hơn (p < 0,001); Xác minh chậm nhẹ (p = 0,002)"),
        ("64 KiB | ML-DSA vs ECDSA",   "+0,89 ms", "+0,12 ms", "Ký và Xác minh chậm hơn nhẹ (p < 0,01)"),
        ("1 MiB | ML-DSA vs RSA-PSS",  "+1,06 ms", "+2,84 ms", "Ký và Xác minh đều chậm hơn rõ (p < 0,001)"),
        ("1 MiB | ML-DSA vs ECDSA",    "+3,61 ms", "+2,90 ms", "Ký và Xác minh đều chậm hơn rõ (p < 0,001)"),
    ]

    add_plain_table(
        s14, 0.45, 1.35, 12.43, 4.45,
        headers=["Cỡ file | Cặp so sánh", "Chênh lệch Ký", "Chênh lệch Xác minh", "Kết luận kiểm định (α = 0,05)"],
        rows=simple_rows,
        col_widths=[3.25, 2.00, 2.35, 4.83],
        font_size=14,
    )

    add_bullets(
        s14, 0.55, 6.05, 12.2, 0.95,
        items=[
            "Dấu âm (−): ML-DSA nhanh hơn; Dấu dương (+): ML-DSA chậm hơn. Kiểm định bằng Bootstrap 95% CI (2.000 lần) và Permutation test (5.000 lần).",
        ],
        font_size=14,
        space_after=4,
    )

    # =========================================================================
    # SLIDE 13: 4. KẾT QUẢ — ĐỘ ỔN ĐỊNH QUA 3 LƯỢT CHẠY (100% BIỂU ĐỒ NATIVE)
    # =========================================================================
    s15 = prs.slides.add_slide(blank)
    set_slide_bg(s15)
    add_title(s15, "4. Kết quả thực nghiệm: Độ ổn định qua 3 lượt chạy (R1 / R2 / R3)", 13)

    r_map = {(r["algorithm"], r["size_bytes"], r["operation"], r["round"]): r for r in STATS["round_stats"]}

    def add_round_chart(slide, size_bytes, chart_title, left_in, y_max):
        cd = CategoryChartData()
        cd.categories = ["RSA-PSS", "ECDSA", "ML-DSA-44"]
        for rnd in (1, 2, 3):
            cd.add_series(
                f"Lượt {rnd} (R{rnd})",
                [r_map[(alg, size_bytes, "sign", rnd)]["median_ms"] for alg in ("rsa-pss", "ecdsa", "ml-dsa")]
            )
        ch = slide.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(left_in), Inches(1.28), Inches(6.0), Inches(4.85), cd).chart
        ch.has_title = True
        ch.chart_title.text_frame.text = chart_title
        ch.chart_title.text_frame.paragraphs[0].font.name = FONT
        ch.chart_title.text_frame.paragraphs[0].font.size = Pt(18)
        ch.chart_title.text_frame.paragraphs[0].font.bold = True
        ch.has_legend = True
        ch.legend.position = XL_LEGEND_POSITION.BOTTOM
        ch.legend.include_in_layout = False
        ch.legend.font.name = FONT
        ch.legend.font.size = Pt(14)
        ch.value_axis.has_title = True
        ch.value_axis.axis_title.text_frame.text = "Median độ trễ ký (ms)"
        ch.value_axis.axis_title.text_frame.paragraphs[0].font.name = FONT
        ch.value_axis.axis_title.text_frame.paragraphs[0].font.size = Pt(14)
        ch.value_axis.tick_labels.font.name = FONT
        ch.value_axis.tick_labels.font.size = Pt(12)
        ch.category_axis.tick_labels.font.name = FONT
        ch.category_axis.tick_labels.font.size = Pt(14)
        ch.value_axis.minimum_scale = 0.0
        ch.value_axis.maximum_scale = y_max
        for i, ser in enumerate(ch.series):
            ser.format.fill.solid()
            ser.format.fill.fore_color.rgb = ch_colors[i]
            ser.has_data_labels = True
            ser.data_labels.number_format = "0.00"
            ser.data_labels.font.name = FONT
            ser.data_labels.font.size = Pt(11)

    add_round_chart(s15, 65536, "Phép Ký — File 64 KiB (n = 100 / lượt)", 0.50, 12.0)
    add_round_chart(s15, 1048576, "Phép Ký — File 1 MiB (n = 100 / lượt)", 6.80, 14.0)

    add_bullets(
        s15, 0.45, 6.22, 12.4, 0.85,
        items=[
            "Thứ hạng 3 thuật toán nhất quán ở cả 3 lượt R1, R2, R3 (độ lệch median < 0,6 ms ở 64 KiB và < 0,7 ms ở 1 MiB), chứng minh kết quả ổn định."
        ],
        font_size=14,
        space_after=2,
    )

    # =========================================================================
    # SLIDE 14: 4. KẾT QUẢ — KIỂM THỬ ĐỘ ĐÚNG & FAILURE CASES (FULL BẢNG)
    # =========================================================================
    s16 = prs.slides.add_slide(blank)
    set_slide_bg(s16)
    add_title(s16, "4. Kết quả thực nghiệm: Kiểm thử độ đúng và tình huống lỗi", 14)

    add_plain_table(
        s16, 0.45, 1.25, 12.43, 5.15,
        headers=["Tình huống kiểm thử", "RSA-PSS", "ECDSA", "ML-DSA-44", "Đánh giá / Ghi chú"],
        rows=[
            ["1. Tài liệu gốc (hợp lệ)", "Hợp lệ", "Hợp lệ", "Hợp lệ", "Đạt — xác minh đúng"],
            ["2. Sửa nội dung tài liệu", "Từ chối", "Từ chối", "Từ chối", "Đạt — phát hiện sửa đổi"],
            ["3. Sai khóa công khai", "Từ chối", "Từ chối", "Từ chối", "Đạt — chặn tráo khóa"],
            ["4. Sửa dữ liệu chữ ký", "Từ chối", "Từ chối", "Từ chối", "Đạt — phát hiện chữ ký giả"],
            ["5. Cắt ngắn chữ ký", "Từ chối", "Từ chối", "Từ chối", "Đạt — từ chối chữ ký lỗi"],
            ["6. File khóa bị hỏng", "Báo lỗi", "Báo lỗi", "Báo lỗi", "Đạt — báo lỗi rõ ràng"],
            ["7. Thiếu file tài liệu", "Báo lỗi", "Báo lỗi", "Báo lỗi", "Đạt — báo lỗi rõ ràng"],
            ["8. Tài liệu rỗng (0 byte)", "Hợp lệ", "Hợp lệ", "Giới hạn*", "Giới hạn công cụ OpenSSL (không phải lỗi thuật toán)"],
            ["9. Vector chuẩn NIST FIPS 204", "—", "—", "45/45 đạt", "9 hợp lệ, 36 từ chối; 0 nhận/từ chối nhầm"],
        ],
        col_widths=[3.15, 1.35, 1.35, 1.55, 5.03],
        font_size=14,
    )

    add_bullets(
        s16, 0.55, 6.50, 12.2, 0.55,
        items=["Tổng kết: Đạt 24/24 tình huống kiểm thử đúng/sai và 45/45 mẫu vector chuẩn NIST FIPS 204 (chế độ thuần)."],
        font_size=14,
        space_after=2,
    )

    # =========================================================================
    # SLIDE 15: 5. THẢO LUẬN
    # =========================================================================
    s18 = prs.slides.add_slide(blank)
    set_slide_bg(s18)
    add_title(s18, "5. Thảo luận: Đánh đổi kỹ thuật và khuyến nghị triển khai", 15)

    add_plain_table(
        s18, 0.65, 1.32, 12.0, 2.55,
        headers=["Tiêu chí", "RSA-3072 PSS", "ECDSA P-256", "ML-DSA-44 (FIPS 204)"],
        rows=[
            ["Kháng lượng tử", "Không", "Không", "Có (dựa trên lưới)"],
            ["Độ trễ Ký (1 KiB → 1 MiB)", "9,23 → 10,28 ms", "6,78 → 7,74 ms (nhanh nhất)", "7,45 → 11,35 ms (tăng ở 1 MiB)"],
            ["Chữ ký / Public Key (DER)", "384 B / 422 B", "70–72 B / 91 B (nhỏ nhất)", "2.420 B / 1.334 B (lớn 6×–34×)"],
        ],
        col_widths=[2.9, 2.9, 3.0, 3.2],
        font_size=14,
    )

    add_bullets(
        s18, 0.70, 4.10, 11.9, 2.85,
        heading="Khuyến nghị ứng dụng thực tế",
        items=[
            ("Tài liệu nhỏ và vừa (≤ 64 KiB)", "ML-DSA-44 ký nhanh hơn RSA-3072 PSS và xác minh tương đương; điểm cần lưu ý chủ yếu là dung lượng chữ ký lớn hơn (+2,3 KB mỗi chữ ký)."),
            ("Tài liệu dung lượng lớn (≥ 1 MiB)", "Nên cân nhắc biến thể băm trước (HashML-DSA) thay vì ký thuần để giảm độ trễ xử lý thông điệp lớn."),
            ("Lộ trình chuyển đổi hậu lượng tử", "Cần thiết kế hệ thống linh hoạt mật mã để có thể thay đổi thuật toán hoặc chạy song song mà không gián đoạn nghiệp vụ."),
        ],
        font_size=14,
        space_after=6,
    )

    # =========================================================================
    # SLIDE 16: 6. GIỚI HẠN CỦA NGHIÊN CỨU
    # =========================================================================
    s19 = prs.slides.add_slide(blank)
    set_slide_bg(s19)
    add_title(s19, "6. Giới hạn của nghiên cứu", 16)

    add_bullets(
        s19, 0.65, 1.30, 12.0, 5.7,
        items=[
            ("Phạm vi phép đo", "Thời gian đo bao gồm toàn bộ quá trình gọi công cụ và đọc/ghi tệp, không tách riêng thời gian tính toán thuần bên trong lõi thuật toán."),
            ("Phạm vi bộ tham số", "Thực nghiệm đo tốc độ mới tập trung vào ML-DSA-44; chưa mở rộng đo ML-DSA-65, ML-DSA-87 và chưa đo riêng thời gian sinh khóa."),
            ("Phạm vi kiểm thử chuẩn", "Mới đối chiếu 45/180 mẫu vector NIST chế độ thuần; chưa kiểm thử chế độ băm trước và chưa dùng vector chuẩn cho RSA-PSS, ECDSA."),
            ("Quản lý chứng thư số", "Nguyên mẫu mới dừng ở mức ký tách rời tài liệu, chưa tích hợp hạ tầng khóa công khai (PKI), chứng thư số hay cơ chế chống hạ cấp hoàn chỉnh."),
            ("Môi trường thực nghiệm", "Thực hiện trên máy ảo VMware và chịu giới hạn của công cụ OpenSSL khi xử lý tệp rỗng 0 byte với ML-DSA."),
        ],
        font_size=18,
        space_after=8,
    )

    # =========================================================================
    # SLIDE 17: 7. KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN
    # =========================================================================
    s20 = prs.slides.add_slide(blank)
    set_slide_bg(s20)
    add_title(s20, "7. Kết luận và hướng phát triển", 17)

    add_bullets(
        s20, 0.55, 1.25, 5.95, 5.7,
        heading="Kết luận chính",
        items=[
            "Xây dựng thành công nguyên mẫu ký và xác minh tài liệu linh hoạt cho 3 họ thuật toán RSA-PSS, ECDSA và ML-DSA.",
            "Chứng minh độ đúng 100% trên 24 tình huống kiểm thử lỗi và 45 mẫu vector chuẩn NIST FIPS 204.",
            "Hoàn thành đánh giá công bằng 5.400 mẫu kèm kiểm định thống kê (95% CI, p-value) và chứng minh tính ổn định qua 3 lượt đo.",
            "Làm rõ 2 đánh đổi quan trọng của ML-DSA-44: kích thước chữ ký lớn (2.420 B) và tốc độ giảm rõ khi tài liệu đạt 1 MiB.",
        ],
        font_size=18,
        space_after=6,
    )
    add_bullets(
        s20, 6.75, 1.25, 6.00, 5.7,
        heading="Hướng phát triển",
        items=[
            "Bổ sung định dạng gói chữ ký có gắn thông tin thuật toán và cơ chế chống tấn công hạ cấp thuật toán.",
            "Mở rộng thực nghiệm sang ML-DSA-65, ML-DSA-87, chế độ băm trước (HashML-DSA) và tài liệu PDF thực tế.",
            "Đóng gói môi trường thực nghiệm chuẩn hóa để dễ dàng triển khai và kiểm chứng trên nhiều hệ thống khác nhau.",
        ],
        font_size=18,
        space_after=6,
    )

    # =========================================================================
    # SLIDE 18: TÀI LIỆU THAM KHẢO (TRỐNG CHỜ TỰ ĐIỀN DOI)
    # =========================================================================
    s21 = prs.slides.add_slide(blank)
    set_slide_bg(s21)
    add_title(s21, "Tài liệu tham khảo", 18)

    add_bullets(
        s21, 0.75, 1.45, 11.8, 5.3,
        items=[
            "NIST FIPS 204 — Module-Lattice-Based Digital Signature Standard (ML-DSA).",
            "NIST ACVP-Server — ML-DSA-sigVer-FIPS204 Reference Test Vectors.",
            "OpenSSL 3.5 Documentation — openssl-pkeyutl & EVP_SIGNATURE-ML-DSA.",
            "[1]–[10] (Tự bổ sung danh sách bài báo khoa học có DOI chính thức — không dùng arXiv).",
        ],
        font_size=18,
        space_after=14,
    )

    prs.save(str(OUT_PPTX))
    print("Saved clean PPTX:", OUT_PPTX)


if __name__ == "__main__":
    build_deck()
