"""
File Helper
Responsibility: Reading text content from uploaded PDF and Word documents,
and managing file paths in the storage sandbox.
"""
import os
import shutil
import logging
import pdfplumber
from docx import Document

logger = logging.getLogger(__name__)

class FileHelper:
    """Utilities for reading files and structuring storage folders."""

    @staticmethod
    def extract_text_from_pdf(file_path: str) -> str:
        """Extracts plain text strings from a PDF document page-by-page."""
        logger.info(f"Extracting text from PDF: {file_path}")
        text = ""
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            return text.strip()
        except Exception as e:
            logger.error(f"Failed to parse PDF document text: {e}")
            raise e

    @staticmethod
    def extract_text_from_docx(file_path: str) -> str:
        """Extracts plain text strings from a Word (.docx) document."""
        logger.info(f"Extracting text from DOCX: {file_path}")
        try:
            doc = Document(file_path)
            full_text = []
            for para in doc.paragraphs:
                full_text.append(para.text)
            return "\n".join(full_text).strip()
        except Exception as e:
            logger.error(f"Failed to parse DOCX document text: {e}")
            raise e

    @staticmethod
    def copy_file_to_sandbox(source_path: str, destination_dir: str) -> str:
        """Copies an uploaded document into the sandboxed storage sandbox."""
        logger.info(f"Copying file {source_path} to sandbox directory {destination_dir}")
        os.makedirs(destination_dir, exist_ok=True)
        filename = os.path.basename(source_path)
        name, ext = os.path.splitext(filename)
        dest_path = os.path.join(destination_dir, filename)
        
        # Avoid duplicate names by prefixing with a counter
        counter = 1
        while os.path.exists(dest_path):
            dest_path = os.path.join(destination_dir, f"{name}_{counter}{ext}")
            counter += 1
            
        shutil.copy2(source_path, dest_path)
        return dest_path
