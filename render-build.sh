#!/usr/bin/env bash
# exit on error
set -o errexit

# Install Python dependencies from your requirements.txt
pip install -r requirements.txt

# Install the Tesseract OCR engine using apt-get
apt-get update
apt-get install -y tesseract-ocr