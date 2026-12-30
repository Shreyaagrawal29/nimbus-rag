
import io

import pymupdf
from googleapiclient.http import MediaIoBaseDownload

from connectors.google_drive import get_drive_service


GOOGLE_DOC_MIME = "application/vnd.google-apps.document"

SUPPORTED_MIME_TYPES = {
    "application/pdf",
    "text/plain",
    GOOGLE_DOC_MIME,
}


def download_drive_file(file_id, mime_type):
    """Download a Drive file or export a Google Doc."""

    service = get_drive_service()

    if mime_type == GOOGLE_DOC_MIME:
        request = service.files().export_media(
            fileId=file_id,
            mimeType="text/plain"
        )
    else:
        request = service.files().get_media(fileId=file_id)

    buffer = io.BytesIO()
    downloader = MediaIoBaseDownload(buffer, request)

    done = False
    while not done:
        _, done = downloader.next_chunk()

    return buffer.getvalue()


def extract_pdf_text(file_bytes):
    """Extract text from a PDF."""

    try:
        document = pymupdf.open(
            stream=file_bytes,
            filetype="pdf"
        )

        if document.needs_pass:
            document.close()
            raise ValueError("PDF is password protected.")

        pages = []

        for page in document:
            text = page.get_text("text")
            if text.strip():
                pages.append(text)

        document.close()
        return "\n".join(pages)

    except Exception as error:
        raise ValueError(f"PDF extraction failed: {error}")


def extract_txt_text(file_bytes):
    """Decode text files using common encodings."""

    encodings = ["utf-8-sig", "utf-16", "cp1252", "latin-1"]

    for encoding in encodings:
        try:
            return file_bytes.decode(encoding)
        except UnicodeDecodeError:
            continue

    raise ValueError("Unable to decode text file.")


def load_document(file_metadata):
    """Download and extract one supported Google Drive document."""

    file_id = file_metadata["id"]
    file_name = file_metadata["name"]
    mime_type = file_metadata["mimeType"]

    result = {
        "doc_id": file_id,
        "file_name": file_name,
        "source": "gdrive",
        "mime_type": mime_type,
        "modified_time": file_metadata.get("modifiedTime"),
        "text": "",
        "status": "success",
        "error": None,
    }

    if mime_type not in SUPPORTED_MIME_TYPES:
        result["status"] = "skipped"
        result["error"] = "Unsupported file type"
        return result

    try:
        file_bytes = download_drive_file(file_id, mime_type)

        if mime_type == "application/pdf":
            text = extract_pdf_text(file_bytes)
        else:
            text = extract_txt_text(file_bytes)

        result["text"] = text.strip()

        if not result["text"]:
            result["status"] = "empty"
            result["error"] = "No extractable text found (possibly scanned PDF)."

    except Exception as error:
        result["status"] = "error"
        result["error"] = str(error)

    return result
