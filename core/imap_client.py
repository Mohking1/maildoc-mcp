import logging
import os
from datetime import date

from dotenv import load_dotenv
from imap_tools import A, MailBox
from imap_tools.errors import ImapToolsError

load_dotenv()

logger = logging.getLogger("maildoc.imap")


class IMAPClient:
    def __init__(
        self,
        host: str | None = None,
        port: int | None = None,
        user: str | None = None,
        password: str | None = None,
    ):
        self.imap_server = host or os.getenv("IMAP_SERVER", "imap.gmail.com")
        self.imap_port = int(port or os.getenv("IMAP_PORT", "993"))
        self.email_user = (
            user or os.getenv("GMAIL_USERNAME") or os.getenv("EMAIL_USERNAME")
        )
        self.email_pass = (
            password or os.getenv("GMAIL_APP_PASSWORD") or os.getenv("EMAIL_PASSWORD")
        )
        self.mailbox = None

        if not self.email_user or not self.email_pass:
            raise ValueError(
                "GMAIL_USERNAME and GMAIL_APP_PASSWORD must be set in environment"
            )

    def connect(self) -> bool:
        try:
            logger.info("Connecting to %s:%s...", self.imap_server, self.imap_port)
            self.mailbox = MailBox(self.imap_server, port=self.imap_port)
            self.mailbox.login(self.email_user, self.email_pass, initial_folder="INBOX")
            return True
        except (ImapToolsError, OSError) as e:
            logger.error("Failed to connect: %s", e)
            self.mailbox = None
            return False

    def disconnect(self) -> None:
        if self.mailbox:
            try:
                self.mailbox.logout()
            except (ImapToolsError, OSError) as e:
                logger.warning("Error during logout: %s", e)
            finally:
                self.mailbox = None

    def search_and_fetch(
        self,
        sender: str | None = None,
        subject: str | None = None,
        body: str | None = None,
        seen: bool | None = None,
        date_gte: date | None = None,
        date_lt: date | None = None,
        with_attachments: bool = False,
        folder: str = "INBOX",
        limit: int = 10,
    ):
        if not self.mailbox:
            logger.warning("Not connected.")
            return []

        try:
            self.mailbox.folder.set(folder)
        except (ImapToolsError, OSError) as e:
            logger.error("Failed to switch folder '%s': %s", folder, e)
            return []

        criteria_kwargs = {}
        if sender:
            criteria_kwargs["from_"] = sender
        if subject:
            criteria_kwargs["subject"] = subject
        if body:
            criteria_kwargs["body"] = body
        if seen is not None:
            criteria_kwargs["seen"] = seen
        if date_gte:
            criteria_kwargs["date_gte"] = date_gte
        if date_lt:
            criteria_kwargs["date_lt"] = date_lt

        args = []
        if with_attachments and "gmail" in self.imap_server.lower():
            args.append('X-GM-RAW "has:attachment"')

        criteria = A(*args, **criteria_kwargs) if (args or criteria_kwargs) else "ALL"

        try:
            return self.mailbox.fetch(
                criteria, mark_seen=False, limit=limit, reverse=True
            )
        except (ImapToolsError, OSError) as e:
            logger.error("Failed to fetch emails: %s", e)
            return []

    def mark_as_read(self, uid: str) -> None:
        if self.mailbox:
            self.mailbox.flag([uid], r"\Seen", True)

    def move_email(self, uid: str, destination_folder: str) -> None:
        if self.mailbox:
            self.mailbox.move([uid], destination_folder)

    def delete_email(self, uid: str) -> None:
        if self.mailbox:
            self.mailbox.delete([uid])

    def create_folder(self, folder_name: str) -> None:
        if self.mailbox:
            self.mailbox.folder.create(folder_name)

    def delete_folder(self, folder_name: str) -> None:
        if self.mailbox:
            self.mailbox.folder.delete(folder_name)
