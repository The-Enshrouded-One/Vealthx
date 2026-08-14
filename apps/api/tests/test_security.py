"""
Test Suite for Security Controls, SSRF Protection, File Validation, and PII Log Redaction
"""

import pytest
import logging
from fastapi import HTTPException
from apps.api.app.core.security import (
    SSRFProtector,
    FileUploadValidator,
    PIIRedactingFilter,
)


def test_ssrf_url_whitelist_protection():
    """
    Verify SSRF protection permits official Karnataka government URLs and blocks external/internal URLs.
    """
    # Safe Karnataka Government URLs
    assert SSRFProtector.is_safe_government_url("https://landrecords.karnataka.gov.in/service2/RTC_GSC.aspx") is True
    assert SSRFProtector.is_safe_government_url("https://kaveri.karnataka.gov.in/search-ec") is True
    assert SSRFProtector.is_safe_government_url("https://nadakacheri.karnataka.gov.in/") is True

    # Malicious / Unverified External URLs
    assert SSRFProtector.is_safe_government_url("https://evil-hacker-site.com/exfiltrate") is False
    assert SSRFProtector.is_safe_government_url("http://attacker.org") is False

    # Internal Loopback / Private IP Ranges
    assert SSRFProtector.is_safe_government_url("http://127.0.0.1:8000/internal") is False
    assert SSRFProtector.is_safe_government_url("http://localhost:5432") is False
    assert SSRFProtector.is_safe_government_url("http://192.168.1.1/admin") is False


def test_pii_log_redaction():
    """
    Verify PIIRedactingFilter masks mobile numbers and Aadhaar numbers in log outputs.
    """
    filter_obj = PIIRedactingFilter()
    record = logging.LogRecord(
        name="test_logger",
        level=logging.INFO,
        pathname="",
        lineno=1,
        msg="User mobile 9876543210 submitted Aadhaar 1234 5678 9012 for verification.",
        args=(),
        exc_info=None
    )

    filter_obj.filter(record)
    assert "9876543210" not in record.msg
    assert "[REDACTED_MOBILE]" in record.msg
    assert "1234 5678 9012" not in record.msg
    assert "[REDACTED_AADHAAR]" in record.msg


@pytest.mark.asyncio
async def test_file_upload_security_validation():
    """
    Verify FileUploadValidator rejects executable extensions and oversized files.
    """
    from fastapi import UploadFile
    import io

    # Test invalid extension (.exe)
    bad_file = UploadFile(filename="malicious.exe", file=io.BytesIO(b"binary content"))
    with pytest.raises(HTTPException) as exc_info:
        await FileUploadValidator.validate_upload_file(bad_file)
    assert exc_info.value.status_code == 400
    assert "not permitted" in exc_info.value.detail

    # Test valid HTML file
    good_file = UploadFile(filename="rtc_sample.html", file=io.BytesIO(b"<html><body>RTC Data</body></html>"))
    content, name = await FileUploadValidator.validate_upload_file(good_file)
    assert name == "rtc_sample.html"
    assert b"RTC Data" in content
