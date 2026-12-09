from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, LongTable, TableStyle
)
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from xml.sax.saxutils import escape
from tempfile import NamedTemporaryFile
import re


def clean_text(text):
    text = str(text)
    text = text.replace("\u2011", "-")
    text = text.replace("\u202f", " ")
    text = text.replace("\u00a0", " ")
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.I)
    text = escape(text)
    text = re.sub(r"\*\*([^*]+)\*\*", r"<b>\1</b>", text)
    return text.replace("\n", "<br/>")


def generate_report(query, answer):

    with NamedTemporaryFile(suffix=".pdf", delete=False) as temp:
        filename = temp.name

    styles = getSampleStyleSheet()
    body = styles["BodyText"]

    elements = [
        Paragraph("AI Research Report", styles["Title"]),
        Spacer(1, 12),
        Paragraph("Query", styles["Heading3"]),
        Paragraph(clean_text(query), body),
        Spacer(1, 12),
        Paragraph("Final Answer", styles["Heading3"])
    ]

    lines = str(answer).splitlines()
    i = 0

    while i < len(lines):
        line = lines[i].strip()

        if (
            line.startswith("|")
            and i + 1 < len(lines)
            and re.fullmatch(r"[|:\-\s]+", lines[i+1].strip())
        ):
            rows = [line.strip("|").split("|")]
            i += 2

            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(lines[i].strip().strip("|").split("|"))
                i += 1

            n = len(rows[0])

            if all(len(row) == n for row in rows):
                data = [
                    [Paragraph(clean_text(cell.strip()), body)
                     for cell in row]
                    for row in rows
                ]

                table = LongTable(
                    data,
                    colWidths=[468/n] * n,
                    repeatRows=1,
                    splitInRow=1
                )

                table.setStyle(TableStyle([
                    ("BACKGROUND", (0,0), (-1,0),
                     colors.HexColor("#dce8f2")),
                    ("GRID", (0,0), (-1,-1),
                     0.4, colors.lightgrey),
                    ("VALIGN", (0,0), (-1,-1), "TOP"),
                    ("ROWBACKGROUNDS", (0,1), (-1,-1),
                     [colors.white, colors.HexColor("#f5f7fa")])
                ]))

                elements.extend([table, Spacer(1, 8)])

            else:
                for row in rows:
                    elements.append(
                        Paragraph(clean_text(" | ".join(row)), body)
                    )

            continue

        if line.startswith("#"):
            elements.append(
                Paragraph(
                    clean_text(line.lstrip("#").strip()),
                    styles["Heading3"]
                )
            )

        elif line and line != "---":
            elements.append(Paragraph(clean_text(line), body))

        else:
            elements.append(Spacer(1, 5))

        i += 1

    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        rightMargin=72,
        leftMargin=72,
        topMargin=54,
        bottomMargin=54
    )

    doc.build(elements)
    return filename
