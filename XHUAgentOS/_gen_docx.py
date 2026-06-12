"""
将5份答辩演讲稿 Markdown 转换为 Word (.docx) 文档
"""
import re
import os
from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

BASE = r"d:\xwechat_files\wxid_ba18krq5ow7b22_9fab\msg\file\2026-06\XHUAgentOS-main\XHUAgentOS-main"

FILES = [
    ("答辩演讲稿_人员1_基础系统与权限模块.md", "答辩演讲稿_人员1_基础系统与权限模块.docx"),
    ("答辩演讲稿_人员2_AI对话与问数模块.md", "答辩演讲稿_人员2_AI对话与问数模块.docx"),
    ("答辩演讲稿_人员3_瞭望采集与数据仓库模块.md", "答辩演讲稿_人员3_瞭望采集与数据仓库模块.docx"),
    ("答辩演讲稿_人员4_数字员工与协作模块.md", "答辩演讲稿_人员4_数字员工与协作模块.docx"),
    ("答辩演讲稿_人员5_数智大屏与舆情模块.md", "答辩演讲稿_人员5_数智大屏与舆情模块.docx"),
]


def set_cell_border(cell, **kwargs):
    """设置单元格边框"""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement('w:tcBorders')
    for edge in ('start', 'top', 'end', 'bottom', 'insideH', 'insideV'):
        edge_data = kwargs.get(edge)
        if edge_data:
            element = OxmlElement(f'w:{edge}')
            for attr in ['sz', 'val', 'color', 'space']:
                if attr in edge_data:
                    element.set(qn(f'w:{attr}'), str(edge_data[attr]))
            tcBorders.append(element)
    tcPr.append(tcBorders)


def set_narrow_border(cell):
    """设置单元格细边框"""
    set_cell_border(
        cell,
        top={"sz": "4", "val": "single", "color": "999999"},
        bottom={"sz": "4", "val": "single", "color": "999999"},
        start={"sz": "4", "val": "single", "color": "999999"},
        end={"sz": "4", "val": "single", "color": "999999"},
    )


def add_horizontal_rule(doc):
    """添加一条分隔线"""
    p = doc.add_paragraph()
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement('w:pBdr')
    bottom = OxmlElement('w:bottom')
    bottom.set(qn('w:val'), 'single')
    bottom.set(qn('w:sz'), '6')
    bottom.set(qn('w:space'), '1')
    bottom.set(qn('w:color'), 'CCCCCC')
    pBdr.append(bottom)
    pPr.append(pBdr)
    p.space_after = Pt(6)


def add_bold_paragraph(doc, text, font_size=11, bold=False, alignment=None, space_after=6):
    """添加带格式的普通段落"""
    p = doc.add_paragraph()
    run = p.add_run(text)
    run.font.size = Pt(font_size)
    run.font.name = '微软雅黑'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
    run.bold = bold
    if alignment is not None:
        p.alignment = alignment
    p.space_after = Pt(space_after)
    return p


def add_mixed_paragraph(doc, segments, alignment=None, space_after=6, indent_left=None):
    """添加含多种格式的段落（粗体+普通混合）
    segments: [(text, bold, font_size), ...]
    """
    p = doc.add_paragraph()
    for seg in segments:
        text = seg[0]
        is_bold = seg[1] if len(seg) > 1 else False
        size = seg[2] if len(seg) > 2 else 11
        run = p.add_run(text)
        run.font.size = Pt(size)
        run.font.name = '微软雅黑'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
        run.bold = is_bold
    if alignment is not None:
        p.alignment = alignment
    p.space_after = Pt(space_after)
    if indent_left:
        p.paragraph_format.left_indent = Cm(indent_left)
    return p


def parse_markdown_simple(md_text):
    """
    解析 Markdown，返回结构化的行列表。
    每行: (type, content, extra)
    type: 'h1', 'h2', 'h3', 'p', 'bold_start', 'bold_end', 'hr', 'code', 'list_number', 'list_bullet', 'table_row', 'table_sep', 'empty'
    """
    lines = md_text.strip().split('\n')
    result = []
    in_code_block = False
    code_lines = []

    for line in lines:
        # Code block handling
        if line.strip().startswith('```'):
            if in_code_block:
                result.append(('code', '\n'.join(code_lines), None))
                code_lines = []
                in_code_block = False
            else:
                in_code_block = True
            continue
        if in_code_block:
            code_lines.append(line)
            continue

        # Horizontal rule
        if line.strip() == '---':
            result.append(('hr', '', None))
            continue

        # Empty line
        if line.strip() == '':
            result.append(('empty', '', None))
            continue

        # Headers
        if line.startswith('### '):
            result.append(('h3', line[4:].strip(), None))
            continue
        if line.startswith('## '):
            result.append(('h2', line[3:].strip(), None))
            continue
        if line.startswith('# '):
            result.append(('h1', line[2:].strip(), None))
            continue

        # Table separator
        if re.match(r'^\|[-:\s|]+\|$', line.strip()):
            result.append(('table_sep', '', None))
            continue

        # Table row
        if line.strip().startswith('|') and line.strip().endswith('|'):
            cells = [c.strip() for c in line.strip().split('|')][1:-1]
            result.append(('table_row', cells, None))
            continue

        # Numbered list
        m = re.match(r'^(\d+)\.\s+(.+)$', line.strip())
        if m:
            num = m.group(1)
            text = m.group(2)
            result.append(('list_number', text, num))
            continue

        # Bullet list
        if line.strip().startswith('- '):
            result.append(('list_bullet', line.strip()[2:], None))
            continue

        # Normal paragraph
        result.append(('p', line.strip(), None))

    return result


def render_to_docx(parsed, doc, file_label):
    """将解析后的内容渲染到 docx 文档"""

    list_counter = 0  # Track consecutive list items for spacing

    for item in parsed:
        tp, content, extra = item

        if tp == 'h1':
            # Title page / main heading
            p = doc.add_paragraph()
            run = p.add_run(content)
            run.font.size = Pt(22)
            run.font.name = '微软雅黑'
            run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
            run.bold = True
            run.font.color.rgb = RGBColor(0x1A, 0x56, 0xDB)
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.space_after = Pt(18)

        elif tp == 'h2':
            p = doc.add_paragraph()
            run = p.add_run(content)
            run.font.size = Pt(16)
            run.font.name = '微软雅黑'
            run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
            run.bold = True
            run.font.color.rgb = RGBColor(0x1A, 0x56, 0xDB)
            p.space_before = Pt(18)
            p.space_after = Pt(8)

        elif tp == 'h3':
            p = doc.add_paragraph()
            run = p.add_run(content)
            run.font.size = Pt(13)
            run.font.name = '微软雅黑'
            run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
            run.bold = True
            p.space_before = Pt(12)
            p.space_after = Pt(6)

        elif tp == 'hr':
            add_horizontal_rule(doc)
            list_counter = 0

        elif tp == 'code':
            for code_line in content.split('\n'):
                p = doc.add_paragraph()
                run = p.add_run('  ' + code_line)
                run.font.size = Pt(9)
                run.font.name = 'Consolas'
                run.font.color.rgb = RGBColor(0x33, 0x33, 0x33)
                p.space_after = Pt(1)
                p.space_before = Pt(1)
            # Add some space after code block
            doc.add_paragraph().space_after = Pt(6)
            list_counter = 0

        elif tp == 'list_number':
            num = extra
            text = content

            # Parse inline bold markers in list items
            p = doc.add_paragraph()
            p.style = doc.styles['Normal']
            p.paragraph_format.left_indent = Cm(1.0)
            p.paragraph_format.first_line_indent = Cm(-0.5)
            p.space_after = Pt(3)

            # Add number
            run_num = p.add_run(f'{num}. ')
            run_num.font.size = Pt(11)
            run_num.bold = True
            run_num.font.name = '微软雅黑'
            run_num._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

            # Parse bold segments
            render_mixed_text(p, text)

        elif tp == 'list_bullet':
            p = doc.add_paragraph()
            p.style = doc.styles['Normal']
            p.paragraph_format.left_indent = Cm(1.0)
            p.paragraph_format.first_line_indent = Cm(-0.5)
            p.space_after = Pt(3)

            run_bullet = p.add_run('• ')
            run_bullet.font.size = Pt(11)
            run_bullet.font.name = '微软雅黑'
            run_bullet._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')

            render_mixed_text(p, text)

        elif tp == 'table_row':
            cells = content
            # Check if previous was table_sep to know if this is header
            # For simplicity, first table row after any table_sep is treated as header
            is_header = False

            num_cols = len(cells)
            table = doc.add_table(rows=1, cols=num_cols)
            table.style = 'Table Grid'

            hdr_cells = table.rows[0].cells
            for i, cell_text in enumerate(cells):
                hdr_cells[i].text = ''
                run = hdr_cells[i].paragraphs[0].add_run(cell_text)
                run.font.size = Pt(10)
                run.font.name = '微软雅黑'
                run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
                run.bold = True
                # Light blue background
                shading = OxmlElement('w:shd')
                shading.set(qn('w:fill'), 'D6E4F0')
                shading.set(qn('w:val'), 'clear')
                hdr_cells[i]._tc.get_or_add_tcPr().append(shading)

            doc.add_paragraph()  # space after table
            list_counter = 0

        elif tp == 'table_sep':
            # Skip - just used for header detection
            pass

        elif tp == 'p':
            p = doc.add_paragraph()
            render_mixed_text(p, content)
            p.space_after = Pt(6)

        elif tp == 'empty':
            list_counter = 0
            continue


def render_mixed_text(paragraph, text):
    """解析文本中的 **bold** 标记，渲染混合格式"""
    parts = re.split(r'(\*\*.*?\*\*)', text)
    for part in parts:
        if part.startswith('**') and part.endswith('**'):
            inner = part[2:-2]
            run = paragraph.add_run(inner)
            run.bold = True
        else:
            run = paragraph.add_run(part)
        run.font.size = Pt(11)
        run.font.name = '微软雅黑'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')


def main():
    style = None  # will be used if needed

    for md_file, docx_file in FILES:
        md_path = os.path.join(BASE, md_file)
        docx_path = os.path.join(BASE, docx_file)

        print(f"处理: {md_file} ...")

        with open(md_path, 'r', encoding='utf-8') as f:
            md_text = f.read()

        doc = Document()

        # ----- Set default style -----
        style = doc.styles['Normal']
        style.font.name = '微软雅黑'
        style._element.rPr.rFonts.set(qn('w:eastAsia'), '微软雅黑')
        style.font.size = Pt(11)
        style.paragraph_format.line_spacing = 1.5

        # ----- Page margins -----
        section = doc.sections[0]
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)

        # ----- Parse and render -----
        parsed = parse_markdown_simple(md_text)
        render_to_docx(parsed, doc, md_file)

        # ----- Save -----
        doc.save(docx_path)
        print(f"  已生成: {docx_file}")

    print("\n全部完成！")


if __name__ == '__main__':
    main()
