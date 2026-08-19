from core.imap_client import IMAPClient
from core.pdf_processor import PDFProcessor
from tools import (
    connect_to_email,
    create_folder,
    delete_email,
    delete_folder,
    disconnect_from_email,
    download_attachment,
    extract_pdf_page_text,
    extract_pdf_text,
    fetch_email_by_uid,
    list_folders,
    mark_email_as_read,
    move_email,
    read_pdf_attachment,
    search_emails,
)

__all__ = [
    "IMAPClient",
    "PDFProcessor",
    "connect_to_email",
    "create_folder",
    "delete_email",
    "delete_folder",
    "disconnect_from_email",
    "download_attachment",
    "extract_pdf_page_text",
    "extract_pdf_text",
    "fetch_email_by_uid",
    "list_folders",
    "mark_email_as_read",
    "move_email",
    "read_pdf_attachment",
    "search_emails",
]
