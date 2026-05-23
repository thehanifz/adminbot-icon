from docxtpl import DocxTemplate
from datetime import datetime
from io import BytesIO
import os
import tempfile
import subprocess

def generate_bast_pdf(info: dict, items: list) -> bytes:
    from docxtpl import DocxTemplate
    import subprocess
    from io import BytesIO
    import tempfile
    import os

    doc = DocxTemplate("templates/bast_template.docx")
    doc.render({**info, "items": items})

    with tempfile.TemporaryDirectory() as tmpdirname:
        docx_path = os.path.join(tmpdirname, "BAST_temp.docx")
        pdf_path = os.path.join(tmpdirname, "BAST_temp.pdf")

        doc.save(docx_path)

        subprocess.run([
            "libreoffice", "--headless", "--convert-to", "pdf",
            "--outdir", tmpdirname, docx_path
        ], check=True)

        with open(pdf_path, "rb") as f:
            return f.read()
