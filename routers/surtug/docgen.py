from docxtpl import DocxTemplate
from io import BytesIO
import os
import subprocess

def generate_surtug_docx_bytes(data: dict, template_name: str):
    """
    Membuat file Word Surat Tugas dari template sesuai pemberi tugas.

    Args:
        data (dict): Data yang akan dirender ke template.
        template_name (str): Nama file template tanpa prefix/suffix, contoh: "hanif"

    Returns:
        bytes: File .docx sebagai byte stream
    """
    template_path = os.path.join("templates", f"surtug_{template_name}.docx")

    if not os.path.exists(template_path):
        raise FileNotFoundError(f"Template {template_path} tidak ditemukan.")

    doc = DocxTemplate(template_path)
    doc.render(data)

    output = BytesIO()
    doc.save(output)
    return output.getvalue()


def convert_docx_to_pdf(input_path: str, output_dir: str = None) -> str:
    if output_dir is None:
        output_dir = os.path.dirname(input_path)

    subprocess.run([
        "libreoffice",
        "--headless",
        "--convert-to", "pdf",
        "--outdir", output_dir,
        input_path
    ], check=True)

    output_path = os.path.splitext(input_path)[0] + ".pdf"
    return output_path
