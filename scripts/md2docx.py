# -*- coding: utf-8 -*-
"""把 README.md 转成排版良好的 Word 文档。"""
import re
import os
from docx import Document
from docx.shared import Pt, Inches, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

SRC = os.environ.get("MD_SRC", "G:/EMT/README.md")
OUT = os.environ.get("MD_OUT", "G:/EMT/docs/智选商城-项目说明文档.docx")
IMG_BASE = "G:/EMT"

ACCENT = RGBColor(0xC2, 0x6A, 0x2B)   # 品牌橘
INK = RGBColor(0x2B, 0x27, 0x23)
MUTED = RGBColor(0x6B, 0x63, 0x5B)
CODE_BG = "F5F2EC"
QUOTE_BG = "FDF7F0"
HEAD_BG = "F3EFE8"
BORDER = "DCD5C9"


def set_cell_shading(cell, hex_color):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tcPr.append(shd)


def set_cell_borders(cell, color=BORDER, sz=4):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = OxmlElement("w:tcBorders")
    for edge in ("top", "left", "bottom", "right"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), str(sz))
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tcPr.append(borders)


def set_para_shading(paragraph, hex_color):
    pPr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    pPr.append(shd)


def set_para_border(paragraph, edge="left", color="C26A2B", sz=18, space=8):
    pPr = paragraph._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    el = OxmlElement(f"w:{edge}")
    el.set(qn("w:val"), "single")
    el.set(qn("w:sz"), str(sz))
    el.set(qn("w:space"), str(space))
    el.set(qn("w:color"), color)
    pBdr.append(el)
    pPr.append(pBdr)


def set_font(run, ascii_font=None, east_asia=None, size=None, bold=None, color=None):
    if size is not None:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold
    if color is not None:
        run.font.color.rgb = color
    if ascii_font:
        run.font.name = ascii_font
        run._element.rPr.rFonts.set(qn("w:eastAsia"), east_asia or ascii_font)


def style_document(doc):
    """全局样式：中文字体、行距、页边距。"""
    normal = doc.styles["Normal"]
    normal.font.name = "微软雅黑"
    normal.font.size = Pt(10.5)
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
    normal.font.color.rgb = INK
    pf = normal.paragraph_format
    pf.line_spacing = 1.55
    pf.space_after = Pt(6)

    for i, (size, color) in enumerate([(20, ACCENT), (15, INK), (12.5, INK), (11, MUTED)], start=1):
        st = doc.styles[f"Heading {i}"]
        st.font.name = "微软雅黑"
        st._element.rPr.rFonts.set(qn("w:eastAsia"), "微软雅黑")
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = color
        st.paragraph_format.space_before = Pt(16 if i == 1 else 12)
        st.paragraph_format.space_after = Pt(8)
        st.paragraph_format.line_spacing = 1.3
        st.paragraph_format.keep_with_next = True

    sec = doc.sections[0]
    sec.top_margin = Cm(2.2)
    sec.bottom_margin = Cm(2.2)
    sec.left_margin = Cm(2.4)
    sec.right_margin = Cm(2.4)


def add_page_number_footer(doc):
    footer = doc.sections[0].footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    for instr in ("PAGE",):
        fld_begin = OxmlElement("w:fldChar")
        fld_begin.set(qn("w:fldCharType"), "begin")
        instr_el = OxmlElement("w:instrText")
        instr_el.set(qn("xml:space"), "preserve")
        instr_el.text = instr
        fld_end = OxmlElement("w:fldChar")
        fld_end.set(qn("w:fldCharType"), "end")
        run._r.append(fld_begin)
        run._r.append(instr_el)
        run._r.append(fld_end)
    set_font(run, "微软雅黑", size=9, color=MUTED)


INLINE_RE = re.compile(
    r"(<https?://[^>\s]+>|\*\*.+?\*\*|`[^`]+`|!\[[^\]]*\]\([^)]+\)|\[[^\]]*\]\([^)]+\))"
)


def add_inline(paragraph, text, size=10.5, color=INK, img_width=5.4):
    """处理 **bold**、`code`、[link](url)、![img](path)。"""
    for part in INLINE_RE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            r = paragraph.add_run(part[2:-2])
            set_font(r, "微软雅黑", size=size, bold=True, color=color)
        elif part.startswith("<http"):
            url = part[1:-1]
            r = paragraph.add_run(url)
            set_font(r, "Consolas", size=size - 1, color=RGBColor(0x1A, 0x5B, 0x8A))
            r.font.underline = True
        elif part.startswith("`") and part.endswith("`"):
            r = paragraph.add_run(part[1:-1])
            set_font(r, "Consolas", size=size - 1, color=RGBColor(0xA0, 0x44, 0x1E))
        elif part.startswith("!["):
            m = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", part)
            if m:
                add_image(paragraph, m.group(2), m.group(1), img_width)
        elif part.startswith("["):
            m = re.match(r"\[([^\]]*)\]\(([^)]+)\)", part)
            if m:
                if m.group(1).strip().startswith("http"):
                    label = m.group(1)
                else:
                    label = f"{m.group(1)}（{m.group(2)}）" if not m.group(2).startswith("#") else m.group(1)
                r = paragraph.add_run(label)
                set_font(r, "微软雅黑", size=size, color=RGBColor(0x1A, 0x5B, 0x8A))
                r.font.underline = True
        else:
            r = paragraph.add_run(part)
            set_font(r, "微软雅黑", size=size, color=color)


def add_image(paragraph, rel_path, alt="", max_width_in=5.4, max_height_in=7.2):
    full = os.path.join(IMG_BASE, rel_path.replace("/", os.sep))
    if not os.path.isfile(full):
        r = paragraph.add_run(f"[图片缺失：{rel_path}]")
        set_font(r, "微软雅黑", size=9, color=RGBColor(0xB0, 0x30, 0x30))
        return
    run = paragraph.add_run()
    width = Inches(max_width_in)
    try:
        # 同时限制高宽比：超长截图按高度反推宽度，避免整页被一张图占满
        try:
            from PIL import Image as PILImage
            with PILImage.open(full) as im:
                w, h = im.size
            if h / max(w, 1) * max_width_in > max_height_in:
                width = Inches(max_height_in * w / h)
        except Exception:
            pass
        run.add_picture(full, width=width)
    except Exception as e:
        r = paragraph.add_run(f"[图片读取失败：{e}]")
        set_font(r, "微软雅黑", size=9, color=RGBColor(0xB0, 0x30, 0x30))


def add_code_block(doc, lines, lang=""):
    # 目录树等含竖线对齐的块：行数不多时整块用一个段落并禁止跨页断开，
    # 否则 Word 会在换页处把框线切成两段。
    is_tree = any(("├──" in l or "└──" in l or "│" in l) for l in lines)
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.3)
    pf.right_indent = Cm(0.2)
    pf.space_before = Pt(6)
    pf.space_after = Pt(10)
    pf.line_spacing = 1.25
    # 空行在 Word 段落里会被压成 0 高，代码块的分段间距会消失，统一补一个空格
    lines = [l if l.strip() else " " for l in lines]
    if is_tree and len(lines) <= 40:
        pf.keep_together = True
    set_para_shading(p, CODE_BG)
    for edge in ("top", "bottom", "left", "right"):
        set_para_border(p, edge, "DCD5C9", 4, 6)
    for i, line in enumerate(lines):
        if i:
            p.add_run().add_break()
        r = p.add_run(line.replace("\t", "    "))
        set_font(r, "Consolas", "微软雅黑", size=9, color=RGBColor(0x33, 0x30, 0x2C))


def add_quote(doc, lines):
    """引用块：解析成「段落 + 列表项」序列后逐段渲染。

    早先的实现把所有行用空格拼成一段，导致引用块里的 `- ` 列表被压成行内
    文字、`**粗体**` 也被当普通文本。这里改为保留块内结构：空行分段，
    `- ` 开头的行渲染成带项目符号的独立段落。
    """
    blocks, cur = [], []
    for raw in lines:
        line = raw.strip()
        if not line:
            if cur:
                blocks.append(cur)
                cur = []
            continue
        if line.startswith("- "):
            if cur:
                blocks.append(cur)
                cur = []
            blocks.append([line])
            continue
        cur.append(line)
    if cur:
        blocks.append(cur)

    for idx, block in enumerate(blocks):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.left_indent = Cm(0.9 if block[0].startswith("- ") else 0.4)
        pf.first_line_indent = Cm(-0.4) if block[0].startswith("- ") else Cm(0)
        # 段间距取 0，让相邻段落的左侧竖线连成一条，不出现断口
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.line_spacing = 1.5
        set_para_shading(p, QUOTE_BG)
        set_para_border(p, "left", "C26A2B", 18, 10)
        text = " ".join(block)
        if text.startswith("- "):
            text = "• " + text[2:]
        add_inline(p, text, size=10, color=MUTED)


def col_widths(rows, cols, total_in=6.1):
    """按各列内容的「自然宽度」分配列宽。

    以代码/URL 为主的列（如接口表）通常很长但按空格断词，等宽分配会把
    `/api/product/list` 从中间劈开。这里按每列最长词的长度做加权，再把
    权重限制在合理区间，避免一列吃掉整页。
    """
    weights = []
    for ci in range(cols):
        longest = 1
        for row in rows:
            if ci < len(row):
                for tok in re.split(r"[\s、，,/]+", row[ci]):
                    longest = max(longest, len(tok))
        weights.append(longest)
    # 列宽主要看最长词，但不能超过总宽的一半以上
    wsum = sum(weights) or 1
    shares = [max(0.12, min(0.62, w / wsum)) for w in weights]
    ssum = sum(shares)
    return [Inches(total_in * s / ssum) for s in shares]


def add_table(doc, rows):
    if not rows:
        return
    # 若表格里含图片（README 的截图排版），改为把整张表渲染成「图注 + 大图」序列，
    # 避免多张 5.4in 宽的图并排挤在一行被裁切。
    has_img = any("![" in cell for row in rows for cell in row)
    if has_img:
        add_image_table(doc, rows)
        return

    cols = len(rows[0])
    table = doc.add_table(rows=len(rows), cols=cols)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    for ci, w in enumerate(col_widths(rows, cols)):
        table.columns[ci].width = w
    for ri, row in enumerate(rows):
        for ci in range(cols):
            cell = table.cell(ri, ci)
            cell.width = table.columns[ci].width
            cell.text = ""
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.25
            val = row[ci] if ci < len(row) else ""
            if ri == 0:
                set_cell_shading(cell, HEAD_BG)
                r = p.add_run(val.replace("**", ""))
                set_font(r, "微软雅黑", "微软雅黑", size=9.5, bold=True, color=INK)
            else:
                add_inline(p, val, size=9.5)
            set_cell_borders(cell)
    # 单行不允许被拆到两页：否则会出现上一页只有上半个单元格、
    # 下一页只剩一行残字的「空壳行」。
    for tr in table.rows:
        trPr = tr._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        cant.set(qn("w:val"), "true")
        trPr.append(cant)
    # 表头重复
    trPr = table.rows[0]._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    tblHeader.set(qn("w:val"), "true")
    trPr.append(tblHeader)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def add_image_table(doc, rows):
    """把带图片的表格渲染为纵向的「图注 + 大图」序列。

    图注优先用图片自身的 alt 文本（更可靠），没有 alt 才回退到同列的表头。
    keep_with_next 只加在「图注 → 图片」上，图片本身不加：否则每一张图都会被
    推到新一页开头，页尾留出大片空白。
    """
    head = rows[0] if rows and all("![" not in c for c in rows[0]) else []
    body = rows[1:] if head else rows
    for row in body:
        for ci, cell in enumerate(row):
            m = re.search(r"!\[([^\]]*)\]\(([^)]+)\)", cell)
            if not m:
                continue
            alt = m.group(1).strip()
            caption = alt or (head[ci] if ci < len(head) else "")
            if caption:
                cp = doc.add_paragraph()
                cp.paragraph_format.space_before = Pt(12)
                cp.paragraph_format.space_after = Pt(4)
                cp.paragraph_format.keep_with_next = True
                r = cp.add_run(caption)
                set_font(r, "微软雅黑", "微软雅黑", size=10, bold=True, color=ACCENT)
            ip = doc.add_paragraph()
            ip.alignment = WD_ALIGN_PARAGRAPH.CENTER
            ip.paragraph_format.space_after = Pt(12)
            add_image(ip, m.group(2), alt, 5.6)


def parse_md(path):
    with open(path, encoding="utf-8") as f:
        return f.read().split("\n")


def convert():
    convert_file(SRC, OUT)


def convert_file(src, out):
    lines = parse_md(src)
    doc = Document()
    style_document(doc)
    add_page_number_footer(doc)

    i = 0
    n = len(lines)
    in_code = False
    code_buf = []
    code_lang = ""
    table_buf = []
    quote_buf = []
    first_h1 = True

    def flush_table():
        nonlocal table_buf
        if table_buf:
            add_table(doc, table_buf)
            table_buf = []

    def flush_quote():
        nonlocal quote_buf
        if quote_buf:
            add_quote(doc, quote_buf)
            quote_buf = []

    while i < n:
        line = lines[i]
        stripped = line.strip()

        # 代码块
        if stripped.startswith("```"):
            if in_code:
                add_code_block(doc, code_buf, code_lang)
                code_buf = []
                in_code = False
            else:
                flush_table()
                flush_quote()
                in_code = True
                code_lang = stripped[3:].strip()
            i += 1
            continue
        if in_code:
            code_buf.append(line)
            i += 1
            continue

        # 表格
        if stripped.startswith("|") and stripped.endswith("|"):
            cells = [c.strip() for c in stripped.strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                i += 1
                continue
            table_buf.append(cells)
            i += 1
            continue
        else:
            flush_table()

        # 引用
        if stripped.startswith(">"):
            quote_buf.append(stripped.lstrip(">").strip())
            i += 1
            continue
        else:
            flush_quote()

        # 分隔线
        if re.fullmatch(r"-{3,}", stripped):
            i += 1
            continue

        # 标题
        m = re.match(r"^(#{1,4})\s+(.*)$", stripped)
        if m:
            level = len(m.group(1))
            text = m.group(2).strip()
            if level == 1 and first_h1:
                first_h1 = False
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(6)
                r = p.add_run(text)
                set_font(r, "微软雅黑", "微软雅黑", size=26, bold=True, color=INK)
                # 同时设置文档标题属性（大纲级别 1，供导航窗格使用），但不作为正文段落
                doc.core_properties.title = text
                i += 1
                continue
            h = doc.add_heading(level=min(level, 4))
            for part in INLINE_RE.split(text):
                if not part:
                    continue
                clean = part.strip("*`")
                r = h.add_run(clean)
                set_font(r, "微软雅黑", "微软雅黑",
                         size={1: 20, 2: 15, 3: 12.5, 4: 11}[min(level, 4)],
                         bold=True,
                         color=ACCENT if level <= 2 else INK)
            i += 1
            continue

        # 无序列表
        m = re.match(r"^(\s*)[-*]\s+(.*)$", line)
        if m:
            indent = len(m.group(1))
            p = doc.add_paragraph(style="List Bullet")
            p.paragraph_format.left_indent = Cm(0.75 + indent * 0.4)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.5
            add_inline(p, m.group(2))
            i += 1
            continue

        # 有序列表
        m = re.match(r"^(\s*)(\d+)\.\s+(.*)$", line)
        if m:
            indent = len(m.group(1))
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.75 + indent * 0.4)
            p.paragraph_format.first_line_indent = Cm(-0.55)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.line_spacing = 1.5
            r = p.add_run(f"{m.group(2)}. ")
            set_font(r, "微软雅黑", size=10.5, bold=True, color=ACCENT)
            add_inline(p, m.group(3))
            i += 1
            continue

        # 空行
        if not stripped:
            i += 1
            continue

        # 整行只有一张图：单独成段并居中，附上图注
        m_img = re.fullmatch(r"!\[([^\]]*)\]\(([^)]+)\)", stripped)
        if m_img:
            alt = m_img.group(1).strip()
            ip = doc.add_paragraph()
            ip.alignment = WD_ALIGN_PARAGRAPH.CENTER
            ip.paragraph_format.space_before = Pt(8)
            ip.paragraph_format.space_after = Pt(4)
            if alt:
                ip.paragraph_format.keep_with_next = True
            add_image(ip, m_img.group(2), alt, 5.6)
            if alt:
                cp = doc.add_paragraph()
                cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
                cp.paragraph_format.space_after = Pt(12)
                r = cp.add_run(alt)
                set_font(r, "微软雅黑", "微软雅黑", size=9.5, color=MUTED)
            else:
                ip.paragraph_format.space_after = Pt(12)
            i += 1
            continue

        # 普通段落
        p = doc.add_paragraph()
        add_inline(p, stripped)
        i += 1

    flush_table()
    flush_quote()
    if in_code and code_buf:
        add_code_block(doc, code_buf, code_lang)

    os.makedirs(os.path.dirname(out), exist_ok=True)
    doc.save(out)
    print("saved:", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    convert()