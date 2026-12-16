# -*- coding: utf-8 -*-
"""生成《毕业大作业（综合实训）》正文文档。

版式对齐模板：A4、宋体小四、1.5 倍行距、首行缩进 2 字符、
章标题居中黑体三号、节标题黑体四号、三级标题黑体小四。
"""
import os
import sys

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

OUT = os.environ.get(
    "DOCX_OUT",
    "G:/EMT/docs/毕业大作业（综合实训）-苏桂鑫.docx",
)

INK = RGBColor(0x00, 0x00, 0x00)
PLACEHOLDER_GRAY = RGBColor(0x8A, 0x86, 0x80)

TITLE = "基于大语言模型的智能导购 Agent 设计与实现"
SUBTITLE = "——以电商平台为落地场景"
STUDENT = "苏桂鑫"
CLASS_NAME = "24 软件 1 班"
DEPARTMENT = "信息工程学院"
ADVISOR = "陈宁凡"
FINISH_DATE = "2026 年 12 月 13 日"


# --------------------------------------------------------------------------
# 基础排版工具
# --------------------------------------------------------------------------
def set_run_font(run, size=12, bold=False, font_cn="宋体", font_en="Times New Roman",
                 color=INK):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font_en
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), font_cn)
    rfonts.set(qn("w:ascii"), font_en)
    rfonts.set(qn("w:hAnsi"), font_en)


def para(doc, text="", size=12, bold=False, font_cn="宋体", align=None,
         indent=True, space_before=0, space_after=0, line=1.5, color=INK):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing = line
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    if indent:
        pf.first_line_indent = Pt(size * 2)
    if align is not None:
        p.alignment = align
    if text:
        run = p.add_run(text)
        set_run_font(run, size, bold, font_cn, color=color)
    return p


def h1(doc, text, page_break=True):
    if page_break:
        doc.add_page_break()
    p = para(doc, text, size=16, bold=True, font_cn="黑体",
             align=WD_ALIGN_PARAGRAPH.CENTER, indent=False,
             space_before=12, space_after=16, line=1.5)
    return p


def h2(doc, text):
    return para(doc, text, size=14, bold=True, font_cn="黑体", indent=False,
                space_before=12, space_after=8)


def h3(doc, text):
    return para(doc, text, size=12, bold=True, font_cn="黑体", indent=False,
                space_before=8, space_after=4)


def caption(doc, text):
    return para(doc, text, size=10.5, font_cn="宋体",
                align=WD_ALIGN_PARAGRAPH.CENTER, indent=False,
                space_before=3, space_after=10)


# --------------------------------------------------------------------------
# 表格
# --------------------------------------------------------------------------
def set_cell_text(cell, text, size=10.5, bold=False, align=None):
    cell.text = ""
    p = cell.paragraphs[0]
    pf = p.paragraph_format
    pf.line_spacing = 1.3
    pf.space_before = Pt(2)
    pf.space_after = Pt(2)
    if align is not None:
        p.alignment = align
    run = p.add_run(text)
    set_run_font(run, size, bold)


def add_table(doc, header, rows, widths=None, size=10.5):
    table = doc.add_table(rows=1, cols=len(header))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, text in enumerate(header):
        set_cell_text(table.rows[0].cells[i], text, size, True,
                      WD_ALIGN_PARAGRAPH.CENTER)
    # 表头重复
    tr_pr = table.rows[0]._tr.get_or_add_trPr()
    tbl_header = OxmlElement("w:tblHeader")
    tbl_header.set(qn("w:val"), "true")
    tr_pr.append(tbl_header)
    for row in rows:
        cells = table.add_row().cells
        for i, text in enumerate(row):
            set_cell_text(cells[i], str(text), size, False,
                          WD_ALIGN_PARAGRAPH.CENTER if i and len(text) <= 8 else None)
    # 行跨页不拆开
    for row in table.rows:
        tr_pr = row._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        tr_pr.append(cant)
    if widths:
        for row in table.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)
    doc.add_paragraph().paragraph_format.space_after = Pt(6)
    return table


# --------------------------------------------------------------------------
# 图片占位框
# --------------------------------------------------------------------------
SHOTS = []


def shot(doc, fig_no, title, hint):
    """插入一个浅灰占位框，标注图号与截图内容。"""
    SHOTS.append((fig_no, title, hint))
    table = doc.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = table.rows[0].cells[0]
    cell.width = Cm(14.5)
    tr_pr = table.rows[0]._tr.get_or_add_trPr()
    cant = OxmlElement("w:cantSplit")
    tr_pr.append(cant)
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(28)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run("【此处插入截图】")
    set_run_font(run, 10.5, True, color=PLACEHOLDER_GRAY)
    p2 = cell.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_after = Pt(28)
    run2 = p2.add_run(hint)
    set_run_font(run2, 10, False, color=PLACEHOLDER_GRAY)
    caption(doc, f"图 {fig_no}　{title}")


# --------------------------------------------------------------------------
# 封面与页眉页脚
# --------------------------------------------------------------------------
def build_cover(doc):
    for _ in range(2):
        para(doc, "", indent=False)
    p = para(doc, "中山职业技术学院", size=22, bold=True, font_cn="黑体",
             align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, space_after=6)
    para(doc, "毕 业 大 作 业 （综 合 实 训）", size=18, bold=True, font_cn="黑体",
         align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, space_after=30)
    para(doc, "", indent=False)
    para(doc, "", indent=False)

    rows = [
        ("题　　　　目：", TITLE),
        ("系　　　　部：", DEPARTMENT),
        ("专业、班级：", CLASS_NAME),
        ("姓　　　　名：", STUDENT),
        ("指导教师：", ADVISOR),
        ("完成时间：", FINISH_DATE),
    ]
    for label, value in rows:
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.line_spacing = 2.0
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r1 = p.add_run(label)
        set_run_font(r1, 14, True, font_cn="黑体")
        r2 = p.add_run("　" + value)
        set_run_font(r2, 14, False, font_cn="宋体")
        # 下划线
        r2.font.underline = True

    para(doc, "", indent=False)
    para(doc, SUBTITLE, size=12, font_cn="楷体",
         align=WD_ALIGN_PARAGRAPH.CENTER, indent=False)
    doc.add_page_break()


def build_task_book(doc):
    para(doc, "毕 业 大 作 业（综合实训）任 务 书", size=16, bold=True, font_cn="黑体",
         align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, space_after=16)

    h3(doc, "1、题　　目")
    para(doc, f"{TITLE}（以电商平台为落地场景）")

    h3(doc, "2、功能（本人所负责的模块）")
    para(doc, "本人承担项目的技术主线，主要包含两大部分：智能导购 Agent 子系统，以及支撑该子系统的平台底座。", indent=True)
    items = [
        "导购 Agent 主流程编排：会话记忆加载、意图分发、结果封装与会话落库",
        "意图识别模块：九类意图定义与规则＋大模型双通道识别",
        "槽位提取模块：预算区间、品类别名、场景与卖点的规则提取，及大模型补全",
        "商品检索工具：把槽位转换为查询条件并完成候选评分",
        "推荐理由生成与幻觉拦截：价格、库存、属性、绝对化承诺四类校验",
        "商品对比 Agent：数量约束、同品类约束、维度矩阵与结论生成",
        "场景搭配 Agent：五种场景的预算分配与选品策略",
        "大模型接入层：超时控制、连续失败熔断、快慢模型分级与降级标记",
        "可解释性：Agent 执行日志与 WebSocket 实时推送",
        "平台底座：JWT 登录鉴权、统一响应与全局异常、分页参数校验、数据初始化与迁移",
        "前端 Agent 相关页面：AI 导购对话页、对比页、登录注册与执行轨迹组件",
    ]
    for i, item in enumerate(items, 1):
        para(doc, f"（{i}）{item}")

    h3(doc, "3、实施步骤")
    steps = [
        "实训准备、制定实训计划：①确定选题，小组内分工，明确技术主线与业务主线边界；②根据实训时间制定可行的系统开发方案。",
        "准备相关资料并复习所需知识：学习 LangChain4j 的模型调用方式、Spring Boot 拦截器机制、Vue 3 组合式 API 与 WebSocket 通信。",
        "设计系统总体架构与数据库：划分业务域与包结构，设计 24 张数据表与种子数据方案。",
        "逐个完成平台底座模块：统一响应、鉴权链路、全局异常、分页校验，为后续所有业务模块提供地基。",
        "实现 Agent 子系统：先完成意图识别与槽位提取，再接入检索、推荐与对比，最后补场景搭配、熔断与执行日志。",
        "联调各模块并做端到端测试：构建 45 条评测用例，跑评测、定位问题、修正后回归。",
        "总结，撰写毕业大作业（综合实训）报告。",
    ]
    for s in steps:
        para(doc, s)

    para(doc, "3、本毕业大作业（综合实训）任务书于 2026 年 11 月 20 日发出，应于 2026 年 12 月 31 日完成，然后进行成绩评定。",
         indent=True, space_before=6)

    h3(doc, "进度安排")
    add_table(doc, ["时间", "完成事项"], [
        ("11.20—11.25", "准备阶段：确定选题与分工，搜集大模型应用、电商系统相关文献与资料"),
        ("11.26—11.30", "需求分析与系统设计：功能分解、架构设计、数据库设计"),
        ("12.01—12.08", "平台底座开发：统一响应、鉴权、异常、分页、数据初始化"),
        ("12.09—12.20", "Agent 子系统开发：意图、槽位、检索、推荐、对比、场景搭配"),
        ("12.21—12.26", "前后端联调，评测用例编写与回归，缺陷修复"),
        ("12.27—12.31", "撰写毕业大作业报告，准备答辩"),
    ], widths=[4.0, 12.0])
    doc.add_page_break()


def build_page_setup(doc):
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(3.17)
    section.right_margin = Cm(3.17)

    # 页脚页码
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr)
    run._r.append(fld_end)
    set_run_font(run, 10.5)

# ==========================================================================
# 正文
# ==========================================================================
def build_body(doc):
    from thesis_ch123 import build_ch1, build_ch2, build_ch3
    from thesis_ch45 import build_ch4, build_ch5
    from thesis_end import (build_end, build_review, build_self_summary,
                            build_thanks)

    # 正文起始页
    para(doc, "毕业大作业（综合实训）正文", size=16, bold=True, font_cn="黑体",
         align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, space_after=16)

    build_ch1(doc)
    build_ch2(doc)
    build_ch3(doc)
    build_ch4(doc)
    build_ch5(doc)
    build_end(doc)
    build_thanks(doc)
    build_self_summary(doc)
    build_review(doc)


def main():
    doc = Document()
    # 默认样式
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)
    style.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

    build_page_setup(doc)
    build_cover(doc)
    build_task_book(doc)
    build_body(doc)

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    doc.save(OUT)
    print("saved:", OUT)
    print("shots:", len(SHOTS))
    for no, title, _ in SHOTS:
        print("  图", no, title)


if __name__ == "__main__":
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    main()
