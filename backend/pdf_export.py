# # backend/pdf_export.py

# from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
# from reportlab.lib.styles import getSampleStyleSheet
# import html

# def save_chat(chat_history, filename):
#     doc = SimpleDocTemplate(filename)
#     styles = getSampleStyleSheet()

#     content = []

#     for msg in chat_history:
#         # ✅ Handle both possible formats
#         role = msg.get("role", "unknown")
#         text = msg.get("content") or msg.get("text") or ""

#         # ✅ Skip empty messages
#         if not text.strip():
#             continue

#         # ✅ Escape problematic characters
#         text = html.escape(text)

#         formatted_text = f"<b>{role.capitalize()}:</b> {text}"

#         content.append(Paragraph(formatted_text, styles["Normal"]))
#         content.append(Spacer(1, 10))

#     # ✅ Fallback (prevents blank PDF)
#     if not content:
#         content.append(Paragraph("No chat history available.", styles["Normal"]))

#     doc.build(content)

import os
import markdown2

from xhtml2pdf import pisa


def save_chat(chat_history, output_path):

    html_content = """
    <html>
    <head>
    <style>

    body {
        font-family: Arial, sans-serif;
        padding: 20px;
        line-height: 1.6;
    }

    .user {
        background-color: #dbeafe;
        padding: 12px;
        border-radius: 10px;
        margin-bottom: 15px;
    }

    .assistant {
        background-color: #f3f4f6;
        padding: 12px;
        border-radius: 10px;
        margin-bottom: 20px;
    }

    h1, h2, h3 {
        color: #111827;
    }

    code {
        background-color: #eeeeee;
        padding: 2px 4px;
        border-radius: 4px;
    }

    pre {
        background-color: #eeeeee;
        padding: 10px;
        border-radius: 6px;
        overflow-x: auto;
    }

    table {
        width: 100%;
        border-collapse: collapse;
        margin-top: 10px;
        margin-bottom: 10px;
    }

    table, th, td {
        border: 1px solid black;
    }

    th, td {
        padding: 8px;
        text-align: left;
    }

    </style>
    </head>
    <body>
    """

    for msg in chat_history:

        role_class = (
            "user"
            if msg["role"] == "user"
            else "assistant"
        )

        role_title = (
            "User"
            if msg["role"] == "user"
            else "Assistant"
        )

        markdown_html = markdown2.markdown(
            msg["content"],
            extras=["tables", "fenced-code-blocks"]
        )

        html_content += f"""
        <div class="{role_class}">
            <h3>{role_title}</h3>
            {markdown_html}
        </div>
        """

    html_content += "</body></html>"

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    with open(output_path, "w+b") as result_file:

        pisa.CreatePDF(
            html_content,
            dest=result_file
        )