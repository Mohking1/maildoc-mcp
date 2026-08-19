import logging
from datetime import date
from typing import Any

from imap_tools.errors import ImapToolsError

from core.imap_client import IMAPClient
from core.pdf_processor import PDFProcessor

logger = logging.getLogger("maildoc.tools")

_imap_client: IMAPClient | None = None
_pdf_processor: PDFProcessor = PDFProcessor()


def _get_imap_client() -> IMAPClient:
    global _imap_client
    if _imap_client is None:
        _imap_client = IMAPClient()
    return _imap_client


def connect_to_email() -> bool:
    """Connect to the configured IMAP server."""
    client = _get_imap_client()
    return client.connect()


def disconnect_from_email() -> None:
    """Disconnect from the IMAP server."""
    global _imap_client
    if _imap_client:
        _imap_client.disconnect()
        _imap_client = None


def search_emails(
    sender: str | None = None,
    subject: str | None = None,
    body: str | None = None,
    seen: bool | None = None,
    date_gte: str | None = None,
    date_lt: str | None = None,
    with_attachments: bool = False,
    folder: str = "INBOX",
    limit: int = 10,
) -> list[dict[str, Any]]:
    """Search for emails matching the provided criteria."""
    client = _get_imap_client()
    if not client.mailbox and not connect_to_email():
        return []

    d_gte = None
    if date_gte:
        try:
            d_gte = date.fromisoformat(date_gte)
        except ValueError:
            logger.warning("Invalid date_gte '%s', expected YYYY-MM-DD", date_gte)

    d_lt = None
    if date_lt:
        try:
            d_lt = date.fromisoformat(date_lt)
        except ValueError:
            logger.warning("Invalid date_lt '%s', expected YYYY-MM-DD", date_lt)

    emails = client.search_and_fetch(
        sender=sender,
        subject=subject,
        body=body,
        seen=seen,
        date_gte=d_gte,
        date_lt=d_lt,
        with_attachments=with_attachments,
        folder=folder,
        limit=limit,
    )

    email_list = []
    for msg in emails:
        email_list.append(
            {
                "uid": msg.uid,
                "from": msg.from_,
                "to": msg.to,
                "cc": msg.cc,
                "bcc": msg.bcc,
                "reply_to": msg.reply_to,
                "subject": msg.subject,
                "date": msg.date.isoformat() if msg.date else None,
                "text": msg.text,
                "html": msg.html,
                "flags": list(msg.flags),
                "attachments": [
                    {
                        "filename": att.filename,
                        "content_type": att.content_type,
                        "size": len(att.payload),
                    }
                    for att in msg.attachments
                ],
            }
        )
    return email_list


def fetch_email_by_uid(uid: str, folder: str = "INBOX") -> dict[str, Any] | None:
    """Fetch email details and headers by UID."""
    client = _get_imap_client()
    if not client.mailbox and not connect_to_email():
        return None

    try:
        client.mailbox.folder.set(folder)
        emails = list(client.mailbox.fetch(f"UID {uid}", limit=1))
        if emails:
            msg = emails[0]
            return {
                "uid": msg.uid,
                "from": msg.from_,
                "to": msg.to,
                "cc": msg.cc,
                "bcc": msg.bcc,
                "reply_to": msg.reply_to,
                "subject": msg.subject,
                "date": msg.date.isoformat() if msg.date else None,
                "text": msg.text,
                "html": msg.html,
                "flags": list(msg.flags),
                "headers": dict(msg.headers),
                "attachments": [
                    {
                        "filename": att.filename,
                        "content_type": att.content_type,
                        "size": len(att.payload),
                    }
                    for att in msg.attachments
                ],
            }
    except (ImapToolsError, OSError) as e:
        logger.error("Error fetching UID %s: %s", uid, e)
    return None


def download_attachment(
    uid: str, attachment_filename: str, folder: str = "INBOX"
) -> bytes | None:
    """Download raw attachment bytes by filename and email UID."""
    client = _get_imap_client()
    if not client.mailbox and not connect_to_email():
        return None

    try:
        client.mailbox.folder.set(folder)
        emails = list(client.mailbox.fetch(f"UID {uid}", limit=1))
        if emails:
            for att in emails[0].attachments:
                if att.filename == attachment_filename:
                    return att.payload
            logger.warning(
                "Attachment '%s' not found for UID %s", attachment_filename, uid
            )
    except (ImapToolsError, OSError) as e:
        logger.error("Error downloading attachment '%s': %s", attachment_filename, e)
    return None


def extract_pdf_text(pdf_bytes: bytes, password: str | None = None) -> str:
    """Extract all text from a PDF."""
    return _pdf_processor.extract_text(pdf_bytes, password)


def extract_pdf_page_text(
    pdf_bytes: bytes, page_number: int, password: str | None = None
) -> str:
    """Extract text from a specific 1-indexed page of a PDF."""
    return _pdf_processor.extract_text_from_page(pdf_bytes, page_number, password)


def read_pdf_attachment(
    uid: str,
    attachment_filename: str,
    password: str | None = None,
    folder: str = "INBOX",
) -> str:
    """Download a PDF attachment from an email and extract its text directly."""
    pdf_bytes = download_attachment(uid, attachment_filename, folder=folder)
    if not pdf_bytes:
        return ""
    return extract_pdf_text(pdf_bytes, password=password)


def mark_email_as_read(uid: str, folder: str = "INBOX") -> bool:
    """Mark an email as read."""
    client = _get_imap_client()
    if not client.mailbox and not connect_to_email():
        return False

    try:
        client.mailbox.folder.set(folder)
        client.mark_as_read(uid)
        return True
    except (ImapToolsError, OSError) as e:
        logger.error("Error marking UID %s as read: %s", uid, e)
        return False


def move_email(uid: str, destination_folder: str, source_folder: str = "INBOX") -> bool:
    """Move an email to another folder."""
    client = _get_imap_client()
    if not client.mailbox and not connect_to_email():
        return False

    try:
        client.mailbox.folder.set(source_folder)
        client.move_email(uid, destination_folder)
        return True
    except (ImapToolsError, OSError) as e:
        logger.error("Error moving UID %s: %s", uid, e)
        return False


def delete_email(uid: str, folder: str = "INBOX") -> bool:
    """Delete an email."""
    client = _get_imap_client()
    if not client.mailbox and not connect_to_email():
        return False

    try:
        client.mailbox.folder.set(folder)
        client.delete_email(uid)
        return True
    except (ImapToolsError, OSError) as e:
        logger.error("Error deleting UID %s: %s", uid, e)
        return False


def create_folder(folder_name: str) -> bool:
    """Create a mailbox folder."""
    client = _get_imap_client()
    if not client.mailbox and not connect_to_email():
        return False

    try:
        client.create_folder(folder_name)
        return True
    except (ImapToolsError, OSError) as e:
        logger.error("Error creating folder '%s': %s", folder_name, e)
        return False


def delete_folder(folder_name: str) -> bool:
    """Delete a mailbox folder."""
    client = _get_imap_client()
    if not client.mailbox and not connect_to_email():
        return False

    try:
        client.delete_folder(folder_name)
        return True
    except (ImapToolsError, OSError) as e:
        logger.error("Error deleting folder '%s': %s", folder_name, e)
        return False


def list_folders() -> list[str]:
    """List mailbox folders."""
    client = _get_imap_client()
    if not client.mailbox and not connect_to_email():
        return []

    try:
        return [folder.name for folder in client.mailbox.folder.list()]
    except (ImapToolsError, OSError) as e:
        logger.error("Error listing folders: %s", e)
        return []
