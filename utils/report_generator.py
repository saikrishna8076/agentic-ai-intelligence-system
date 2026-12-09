from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import letter
from xml.sax.saxutils import escape
from tempfile import NamedTemporaryFile
import re


def clean_text(text):
    text = str(text)
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.IGNORECASE)
    text = text.replace("\r\n", "\n")
    return escape(text).replace("\n", "<br/>")


def generate_report(query, answer):

    with NamedTemporaryFile(suffix=".pdf", delete=False) as temp:
        filename = temp.name

    styles = getSampleStyleSheet()

    elements = [
        Paragraph("AI Research Report", styles["Title"]),
        Spacer(1, 20),
        Paragraph("Query:", styles["Heading3"]),
        Paragraph(clean_text(query), styles["BodyText"]),
        Spacer(1, 20),
        Paragraph("Final Answer:", styles["Heading3"]),
        Paragraph(clean_text(answer), styles["BodyText"])
    ]

    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        rightMargin=72,
        leftMargin=72,
        topMargin=72,
        bottomMargin=72
    )

    doc.build(elements)

    return filename
