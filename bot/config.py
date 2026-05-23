import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
GOOGLE_SHEET_NAME = os.getenv("GOOGLE_SHEET_NAME")
GOOGLE_CREDENTIALS_PATH = os.getenv("GOOGLE_CREDENTIALS_PATH")

TEMPLATE_PATH = "templates/ppi.docx"
GOOGLE_SHEET_SURTUG_NAME = os.getenv("GOOGLE_SHEET_NAME")
ALLOWED_GROUP_IDS = list(map(int, os.getenv("ALLOWED_GROUP_IDS").split(",")))

DOCUMENT_NAME = os.getenv("DOCUMENT_NAME")
SHEET_NAME = os.getenv("SHEET_NAME")