# AdminBot ICONPLUS

This is a Telegram Bot used for administrative tasks, including generating SURTUG documents.

## System Prerequisites

This bot requires certain system-level packages to function correctly, particularly for generating PDF documents from Word files (`.docx` to `.pdf`).

### Ubuntu / Debian

Run the following commands to install the required system dependencies:

```bash
# Update package list
sudo apt-get update

# Install Python and venv
sudo apt-get install -y python3-pip python3-venv

# Install LibreOffice (REQUIRED for DOCX to PDF conversion)
# This fixes the "FileNotFoundError: [Errno 2] No such file or directory: 'libreoffice'" error
sudo apt-get install -y libreoffice-core libreoffice-writer
```

## Setup Instructions

1. Create and activate a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

2. Install Python dependencies:
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

3. Configure your secrets:
   - Copy `.env.example` to `.env` and fill in your actual values.
   - Copy `token.json.example` to `token.json` and fill it with your Google Service Account credentials.
   *(Note: `token.json` and `.env` are automatically ignored by Git to prevent secrets from being pushed).*

4. Run the bot using PM2 (or directly via Python):
   ```bash
   pm2 start main.py --name bot.admin
   ```


