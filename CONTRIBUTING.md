# Contributing to Ancestral Land Discovery & Mapping — Karnataka

Thank you for your interest in contributing! This project is an evidence-backed land record discovery aid engineered for Karnataka's administrative, revenue, registration, family heirship, and cadastral survey frameworks.

---

## Code of Conduct & Core Guidelines

1. **Obey Portal Access Controls:** Do **NEVER** bypass CAPTCHA, authentication controls, mobile SMS OTP verification, or technical rate limits on government portals (`landrecords.karnataka.gov.in`, `kaveri.karnataka.gov.in`).
2. **Preserve Provenance:** Every claim extracted or synthesized by the system **MUST** include direct `[View Source]` links and explicit fact classification badges (`RECORDED FACT`, `MATCHED INFORMATION`, `INFERENCE`, `MISSING INFORMATION`).
3. **No Presumptive Ownership Determination:** The system **MUST NEVER** claim *"User owns property X"*. Khata entries are presumptive evidence of fiscal possession/tax liability only under Indian property law.

---

## Development & Contribution Workflow

1. **Fork & Clone:**
   ```bash
   git clone https://github.com/YOUR_ORGANIZATION/ancestral-land-karnataka.git
   cd ancestral-land-karnataka
   ```

2. **Environment Setup:**
   ```bash
   cp .env.example .env
   ```

3. **Running Local Test Suite:**
   ```bash
   cd apps/api
   python -m pytest tests/ -v
   ```

4. **Pull Request Checklist:**
   - [ ] All automated Pytest unit and integration tests pass (`python -m pytest apps/api/tests`).
   - [ ] No real PII (Aadhaar, PAN, phone numbers) or API keys are committed.
   - [ ] Mandatory statutory legal disclaimer text is preserved in all reports and UI headers.
