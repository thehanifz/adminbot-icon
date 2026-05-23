from docxtpl import DocxTemplate
from bot.config import TEMPLATE_PATH
from io import BytesIO

def generate_docx_bytes(data: dict) -> BytesIO:
    tpl = DocxTemplate(TEMPLATE_PATH)
    tpl.render(data)
    buffer = BytesIO()
    tpl.save(buffer)
    buffer.seek(0)
    return buffer
