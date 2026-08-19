import logging

import pymupdf

logger = logging.getLogger("maildoc.pdf")


class PDFProcessor:
    def extract_text(self, pdf_bytes: bytes, password: str | None = None) -> str:
        try:
            with pymupdf.open(stream=pdf_bytes, filetype="pdf") as doc:
                if doc.is_encrypted and (
                    not password or not doc.authenticate(password)
                ):
                    logger.warning("Encrypted PDF requires a valid password.")
                    return ""
                return "".join(page.get_text() for page in doc)
        except (
            pymupdf.FileDataError,
            pymupdf.EmptyFileError,
            ValueError,
            TypeError,
            RuntimeError,
        ) as e:
            logger.error("PDF extraction error: %s", e)
            return ""

    def extract_text_from_page(
        self, pdf_bytes: bytes, page_number: int, password: str | None = None
    ) -> str:
        try:
            with pymupdf.open(stream=pdf_bytes, filetype="pdf") as doc:
                if doc.is_encrypted and (
                    not password or not doc.authenticate(password)
                ):
                    logger.warning("Encrypted PDF requires a valid password.")
                    return ""

                if 1 <= page_number <= len(doc):
                    return doc[page_number - 1].get_text()
                else:
                    logger.warning(
                        "Page %d out of bounds (%d pages).", page_number, len(doc)
                    )
                    return ""
        except (
            pymupdf.FileDataError,
            pymupdf.EmptyFileError,
            ValueError,
            TypeError,
            RuntimeError,
        ) as e:
            logger.error("PDF page extraction error: %s", e)
            return ""
