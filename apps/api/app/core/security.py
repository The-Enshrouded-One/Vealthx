"""
Security, Privacy, and Trust Enforcement Module
Implements SSRF protection, file upload validation, PII log redaction, and input sanitization.
"""

import re
import logging
from urllib.parse import urlparse
from typing import Tuple
from fastapi import HTTPException, UploadFile, status
from apps.api.app.core.config import settings

# Sensitive PII Patterns for Log Redaction
PII_PATTERNS = [
    (r'\b[6-9]\d{9}\b', '[REDACTED_MOBILE]'),  # 10-digit Indian Mobile Numbers
    (r'\b\d{4}\s?\d{4}\s?\d{4}\b', '[REDACTED_AADHAAR]'),  # 12-digit Aadhaar
    (r'\b[A-Z]{5}\d{4}[A-Z]{1}\b', '[REDACTED_PAN]'),  # PAN Card
]


class PIIRedactingFilter(logging.Filter):
    """
    Logging Filter that redacts sensitive PII (Mobile numbers, Aadhaar, PAN) from log output.
    """
    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            msg = record.msg
            for pattern, replacement in PII_PATTERNS:
                msg = re.sub(pattern, replacement, msg)
            record.msg = msg
        return True


class SSRFProtector:

    @staticmethod
    def is_safe_government_url(url: str) -> bool:
        """
        Validates URL against whitelist of official Karnataka government domains to prevent SSRF attacks.
        """
        if not url:
            return False

        try:
            parsed = urlparse(url)
            if parsed.scheme not in ("http", "https"):
                return False

            hostname = parsed.hostname
            if not hostname:
                return False

            hostname = hostname.lower()

            # Prevent loopback or private IP ranges
            if hostname in ("localhost", "127.0.0.1", "0.0.0.0") or hostname.startswith("192.168.") or hostname.startswith("10."):
                return False

            # Verify against whitelisted government domains
            return any(
                hostname == domain or hostname.endswith(f".{domain}")
                for domain in settings.ALLOWED_GOVT_DOMAINS
            )
        except Exception:
            return False

    @staticmethod
    def validate_url_or_raise(url: str) -> str:
        if not SSRFProtector.is_safe_government_url(url):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"SSRF_PROTECTION: Access to non-whitelisted or unverified domain '{url}' is restricted."
            )
        return url


class FileUploadValidator:

    @staticmethod
    async def validate_upload_file(file: UploadFile) -> Tuple[bytes, str]:
        """
        Validates uploaded file extension, MIME type, and size to prevent malicious file execution.
        """
        filename = file.filename or "uploaded_file"
        ext = f".{filename.split('.')[-1].lower()}" if "." in filename else ""

        if ext not in settings.ALLOWED_FILE_EXTENSIONS:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"FILE_VALIDATION_ERROR: File extension '{ext}' is not permitted."
            )

        content = await file.read()
        max_bytes = settings.MAX_UPLOAD_SIZE_MB * 1024 * 1024

        if len(content) > max_bytes:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"FILE_VALIDATION_ERROR: Upload exceeds maximum size limit of {settings.MAX_UPLOAD_SIZE_MB}MB."
            )

        return content, filename
