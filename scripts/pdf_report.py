#!/usr/bin/env python3
"""
pdf_report.py — Convert Markdown marketing reports to professional PDFs.

Usage:
    python3 scripts/pdf_report.py --input report.md --output report.pdf
    python3 scripts/pdf_report.py --input report.md --output report.pdf --brand "Acme Corp"
    python3 scripts/pdf_report.py --help

Requirements:
    pip install reportlab markdown2
    (or: pip install -r requirements.txt)
"""

import sys
import os
import argparse
import re
from datetime import datetime

try:
    from reportlab.lib.pagesizes import A4, letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch, cm
    from reportlab.lib import colors
    from reportlab.platypus import (
        SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
        HRFlowable, PageBreak, Preformatted
    )
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False


# ─── Brand Colors ────────────────────────────────────────────────────────────
BRAND_PURPLE = colors.HexColor("#6B46C1")
BRAND_LIGHT = colors.HexColor("#EDE9FE")
DARK_TEXT = colors.HexColor("#1A1A2E")
MEDIUM_TEXT = colors.HexColor("#4A5568")
ACCENT_GREEN = colors.HexColor("#38A169")
ACCENT_RED = colors.HexColor("#E53E3E")
ACCENT_ORANGE = colors.HexColor("#DD6B20")
LIGHT_BG = colors.HexColor("#F7FAFC")
BORDER_COLOR = colors.HexColor("#E2E8F0")


def create_styles():
    """Create custom paragraph styles."""
    styles = getSampleStyleSheet()

    custom = {
        "Cover_Title": ParagraphStyle(
            "Cover_Title",
            parent=styles["Title"],
            fontSize=32,
            textColor=BRAND_PURPLE,
            spaceAfter=12,
            alignment=TA_CENTER,
            fontName="Helvetica-Bold"
        ),
        "Cover_Subtitle": ParagraphStyle(
            "Cover_Subtitle",
            parent=styles["Normal"],
            fontSize=14,
            textColor=MEDIUM_TEXT,
            spaceAfter=8,
            alignment=TA_CENTER,
            fontName="Helvetica"
        ),
        "H1": ParagraphStyle(
            "H1",
            parent=styles["Heading1"],
            fontSize=20,
            textColor=BRAND_PURPLE,
            spaceBefore=20,
            spaceAfter=10,
            fontName="Helvetica-Bold",
            borderPad=4
        ),
        "H2": ParagraphStyle(
            "H2",
            parent=styles["Heading2"],
            fontSize=14,
            textColor=DARK_TEXT,
            spaceBefore=14,
            spaceAfter=6,
            fontName="Helvetica-Bold"
        ),
        "H3": ParagraphStyle(
            "H3",
            parent=styles["Heading3"],
            fontSize=12,
            textColor=MEDIUM_TEXT,
            spaceBefore=10,
            spaceAfter=4,
            fontName="Helvetica-Bold"
        ),
        "Body": ParagraphStyle(
            "Body",
            parent=styles["Normal"],
            fontSize=10,
            textColor=DARK_TEXT,
            spaceAfter=6,
            leading=15,
            fontName="Helvetica"
        ),
        "Bullet": ParagraphStyle(
            "Bullet",
            parent=styles["Normal"],
            fontSize=10,
            textColor=DARK_TEXT,
            spaceAfter=4,
            leftIndent=16,
            leading=14,
            fontName="Helvetica",
            bulletIndent=6
        ),
        "Code": ParagraphStyle(
            "Code",
            parent=styles["Code"],
            fontSize=8,
            textColor=DARK_TEXT,
            backColor=LIGHT_BG,
            spaceBefore=4,
            spaceAfter=4,
            fontName="Courier",
            leftIndent=12,
            rightIndent=12
        ),
        "Caption": ParagraphStyle(
            "Caption",
            parent=styles["Normal"],
            fontSize=8,
            textColor=MEDIUM_TEXT,
            alignment=TA_CENTER,
            fontName="Helvetica-Oblique"
        ),
        "Footer": ParagraphStyle(
            "Footer",
            parent=styles["Normal"],
            fontSize=8,
            textColor=MEDIUM_TEXT,
            alignment=TA_CENTER,
            fontName="Helvetica"
        )
    }

    return custom


def parse_markdown(text: str) -> list:
    """
    Parse markdown text into a list of (type, content) tuples.
    Supports: headers (h1-h3), bullets, code blocks, bold, horizontal rules.
    """
    elements = []
    lines = text.split("\n")
    i = 0
    in_code = False
    code_buffer = []

    while i < len(lines):
        line = lines[i]

        # Code block
        if line.strip().startswith("```"):
            if in_code:
                elements.append(("code", "\n".join(code_buffer)))
                code_buffer = []
                in_code = False
            else:
                in_code = True
            i += 1
            continue

        if in_code:
            code_buffer.append(line)
            i += 1
            continue

        # Horizontal rule
        if re.match(r'^[-*_]{3,}$', line.strip()):
            elements.append(("hr", ""))
            i += 1
            continue

        # H1
        if line.startswith("# "):
            elements.append(("h1", line[2:].strip()))
        # H2
        elif line.startswith("## "):
            elements.append(("h2", line[3:].strip()))
        # H3
        elif line.startswith("### "):
            elements.append(("h3", line[4:].strip()))
        # H4+
        elif line.startswith("#### "):
            elements.append(("h3", line[5:].strip()))
        # Bullet
        elif re.match(r'^[\-\*\+] ', line):
            content = line[2:].strip()
            elements.append(("bullet", content))
        # Numbered list
        elif re.match(r'^\d+\. ', line):
            content = re.sub(r'^\d+\. ', '', line).strip()
            elements.append(("bullet", content))
        # Table row
        elif line.strip().startswith("|"):
            elements.append(("table_row", line))
        # Empty line
        elif not line.strip():
            elements.append(("space", ""))
        # Normal paragraph
        else:
            if line.strip():
                elements.append(("para", line.strip()))

        i += 1

    return elements


def render_inline(text: str) -> str:
    """Convert markdown inline formatting to ReportLab XML tags."""
    # Bold+italic
    text = re.sub(r'\*\*\*(.+?)\*\*\*', r'<b><i>\1</i></b>', text)
    # Bold
    text = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text)
    text = re.sub(r'__(.+?)__', r'<b>\1</b>', text)
    # Italic
    text = re.sub(r'\*(.+?)\*', r'<i>\1</i>', text)
    text = re.sub(r'_(.+?)_', r'<i>\1</i>', text)
    # Code
    text = re.sub(r'`(.+?)`', r'<font face="Courier" size="9">\1</font>', text)
    # Escape remaining & < > that aren't part of our tags
    # (simple approach — not fully XSS-safe but fine for reports)
    return text


def build_pdf(input_file: str, output_file: str, brand_name: str = "",
              page_size=A4):
    """Build PDF from markdown input file."""
    if not REPORTLAB_AVAILABLE:
        print("ERROR: reportlab is not installed.", file=sys.stderr)
        print("Install it with: pip install reportlab", file=sys.stderr)
        sys.exit(1)

    with open(input_file, "r", encoding="utf-8") as f:
        content = f.read()

    styles = create_styles()
    doc = SimpleDocTemplate(
        output_file,
        pagesize=page_size,
        rightMargin=1.5 * cm,
        leftMargin=1.5 * cm,
        topMargin=2 * cm,
        bottomMargin=2 * cm,
        title=f"Marketing Report — {brand_name}" if brand_name else "Marketing Report",
        author="Claude AI Marketing Suite",
        subject="Marketing Analysis"
    )

    elements_parsed = parse_markdown(content)
    story = []

    # Cover page
    story.append(Spacer(1, 2 * inch))
    story.append(Paragraph("MARKETING STRATEGY REPORT", styles["Cover_Title"]))
    story.append(Spacer(1, 0.3 * inch))

    if brand_name:
        story.append(Paragraph(f"Prepared for: <b>{brand_name}</b>", styles["Cover_Subtitle"]))

    story.append(Paragraph(
        f"Prepared by: Claude AI Marketing Suite",
        styles["Cover_Subtitle"]
    ))
    story.append(Paragraph(
        f"Date: {datetime.now().strftime('%B %d, %Y')}",
        styles["Cover_Subtitle"]
    ))
    story.append(Spacer(1, 0.2 * inch))
    story.append(HRFlowable(
        width="80%", thickness=2, color=BRAND_PURPLE, spaceAfter=0.2 * inch
    ))
    story.append(Paragraph(
        "PRIVATE &amp; CONFIDENTIAL", styles["Caption"]
    ))
    story.append(PageBreak())

    # Table accumulation
    table_rows = []
    skip_separator = False

    for kind, text in elements_parsed:

        # Handle table rows
        if kind == "table_row":
            cells = [cell.strip() for cell in text.strip().strip("|").split("|")]
            # Skip separator rows (--- rows)
            if all(re.match(r'^[-:]+$', c.strip()) for c in cells if c.strip()):
                skip_separator = True
                continue
            table_rows.append(cells)
            continue
        else:
            # Flush table if we were accumulating
            if table_rows:
                col_count = max(len(row) for row in table_rows)
                # Normalize row lengths
                normalized = [row + [""] * (col_count - len(row)) for row in table_rows]

                col_width = (doc.width - 2 * cm) / col_count
                t = Table(normalized, colWidths=[col_width] * col_count)
                t.setStyle(TableStyle([
                    ("BACKGROUND", (0, 0), (-1, 0), BRAND_PURPLE),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 9),
                    ("GRID", (0, 0), (-1, -1), 0.5, BORDER_COLOR),
                    ("BACKGROUND", (0, 1), (-1, -1), LIGHT_BG),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, LIGHT_BG]),
                    ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("PADDING", (0, 0), (-1, -1), 6),
                    ("TOPPADDING", (0, 0), (-1, -1), 4),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
                ]))
                story.append(t)
                story.append(Spacer(1, 6))
                table_rows = []

        if kind == "h1":
            story.append(Paragraph(render_inline(text), styles["H1"]))
            story.append(HRFlowable(
                width="100%", thickness=1, color=BRAND_PURPLE,
                spaceBefore=2, spaceAfter=8
            ))
        elif kind == "h2":
            story.append(Paragraph(render_inline(text), styles["H2"]))
        elif kind == "h3":
            story.append(Paragraph(render_inline(text), styles["H3"]))
        elif kind == "bullet":
            story.append(Paragraph(f"• {render_inline(text)}", styles["Bullet"]))
        elif kind == "para":
            story.append(Paragraph(render_inline(text), styles["Body"]))
        elif kind == "code":
            story.append(Preformatted(text, styles["Code"]))
        elif kind == "hr":
            story.append(HRFlowable(
                width="100%", thickness=0.5, color=BORDER_COLOR,
                spaceBefore=6, spaceAfter=6
            ))
        elif kind == "space":
            story.append(Spacer(1, 4))

    # Footer on each page
    def add_footer(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(MEDIUM_TEXT)
        canvas.drawString(
            1.5 * cm,
            1 * cm,
            f"Claude AI Marketing Suite — Confidential"
        )
        canvas.drawRightString(
            doc.pagesize[0] - 1.5 * cm,
            1 * cm,
            f"Page {doc.page}"
        )
        canvas.restoreState()

    doc.build(story, onFirstPage=add_footer, onLaterPages=add_footer)
    print(f"✓ PDF generated: {output_file}")
    return output_file


def convert_to_html(input_file: str, output_file: str, brand_name: str = ""):
    """Fallback: Convert markdown to HTML when reportlab is not available."""
    with open(input_file, "r", encoding="utf-8") as f:
        content = f.read()

    html_content = content
    # Basic markdown to HTML
    html_content = re.sub(r'^### (.+)$', r'<h3>\1</h3>', html_content, flags=re.MULTILINE)
    html_content = re.sub(r'^## (.+)$', r'<h2>\1</h2>', html_content, flags=re.MULTILINE)
    html_content = re.sub(r'^# (.+)$', r'<h1>\1</h1>', html_content, flags=re.MULTILINE)
    html_content = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', html_content)
    html_content = re.sub(r'\*(.+?)\*', r'<em>\1</em>', html_content)
    html_content = re.sub(r'`(.+?)`', r'<code>\1</code>', html_content)
    html_content = re.sub(r'^[-*] (.+)$', r'<li>\1</li>', html_content, flags=re.MULTILINE)
    html_content = html_content.replace('\n\n', '</p><p>')

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>Marketing Report{' — ' + brand_name if brand_name else ''}</title>
<style>
  body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
          max-width: 900px; margin: 40px auto; padding: 0 20px;
          color: #1A1A2E; line-height: 1.6; }}
  h1 {{ color: #6B46C1; border-bottom: 2px solid #6B46C1; padding-bottom: 8px; }}
  h2 {{ color: #1A1A2E; border-bottom: 1px solid #E2E8F0; padding-bottom: 4px; }}
  h3 {{ color: #4A5568; }}
  code {{ background: #F7FAFC; padding: 2px 6px; border-radius: 3px;
          font-family: 'Courier New', monospace; font-size: 0.9em; }}
  pre {{ background: #F7FAFC; padding: 16px; border-radius: 6px;
         overflow-x: auto; border: 1px solid #E2E8F0; }}
  table {{ width: 100%; border-collapse: collapse; margin: 16px 0; }}
  th {{ background: #6B46C1; color: white; padding: 8px 12px; text-align: left; }}
  td {{ padding: 8px 12px; border-bottom: 1px solid #E2E8F0; }}
  tr:nth-child(even) {{ background: #F7FAFC; }}
  .footer {{ color: #4A5568; font-size: 0.85em; text-align: center;
             border-top: 1px solid #E2E8F0; margin-top: 40px; padding-top: 16px; }}
</style>
</head>
<body>
<p>{html_content}</p>
<div class="footer">
  <p>Claude AI Marketing Suite — Generated {datetime.now().strftime('%B %d, %Y')}</p>
</div>
</body>
</html>"""

    with open(output_file, "w", encoding="utf-8") as f:
        f.write(html)

    print(f"✓ HTML report generated: {output_file}")
    print("  (Install reportlab for PDF output: pip install reportlab)")


def main():
    parser = argparse.ArgumentParser(
        description="Convert markdown marketing reports to PDF",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python3 scripts/pdf_report.py --input report.md --output report.pdf
  python3 scripts/pdf_report.py --input report.md --output report.pdf --brand "Acme Corp"
  python3 scripts/pdf_report.py --input report.md --output report.html --html
        """
    )
    parser.add_argument("--input", "-i", required=True, help="Input markdown file")
    parser.add_argument("--output", "-o", required=True, help="Output file (PDF or HTML)")
    parser.add_argument("--brand", "-b", default="", help="Brand/client name for cover page")
    parser.add_argument("--html", action="store_true",
                        help="Force HTML output instead of PDF")
    parser.add_argument("--letter", action="store_true",
                        help="Use US Letter size instead of A4")

    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"ERROR: Input file not found: {args.input}", file=sys.stderr)
        sys.exit(1)

    if args.html or args.output.endswith(".html"):
        convert_to_html(args.input, args.output, args.brand)
    elif not REPORTLAB_AVAILABLE:
        print("reportlab not installed. Generating HTML instead.", file=sys.stderr)
        html_out = args.output.replace(".pdf", ".html")
        convert_to_html(args.input, html_out, args.brand)
    else:
        page_size = letter if args.letter else A4
        build_pdf(args.input, args.output, args.brand, page_size)


if __name__ == "__main__":
    main()
