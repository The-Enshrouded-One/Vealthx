# Trust, Safety & Legal Governance Model
**Ancestral Land Discovery & Mapping — Karnataka**

---

## 1. What the System Can Determine

The application is designed strictly as an **analytical land-record discovery and research aid**. It can deterministically extract, normalize, and correlate recorded government land entries across Karnataka:

- **Bhoomi RTC/Pahani Holdings:** Column 9 revenue entries (owners, co-owners, extent in Acres-Guntas-Annas, khata numbers, land classification).
- **Mutation Register History (MR):** Mutation order numbers, order dates, transaction reasons (Inheritance, Sale, Partition, Mortgage), previous owners, and new khata holders.
- **Kaveri 2.0 Registered Deeds:** Encumbrance Certificate (EC Form 15/16) entries, registered document numbers, registration years, Sub-Registrar Offices (SRO), deed natures (Sale, Gift, Partition, Release, Mortgage, Will), and party details.
- **Nadakacheri Vamsha Vruksha Attestations:** Family tree attestation references (GSC numbers) and legal heir certificate linkages.
- **Dishank GIS Cadastral Boundaries:** Survey plot geometries, WGS84 coordinates, and metric area calculations.
- **Entity Resolution Scores:** Multi-factor match confidence scores ($0.0\%$ to $100.0\%$) and evidence breakdowns for person name matches.

---

## 2. What the System CANNOT Determine

The application **NEVER determines legal ownership or confirms title**. Specifically, it CANNOT:

- **Declare Legal Ownership:** The system will never say *"You legally own this property"* or *"User owns Survey No X"*.
- **Resolve Civil Title Disputes:** Revenue khata entries or registered deeds do not constitute conclusive legal title under Indian property jurisprudence.
- **Override Offline Court Orders:** Pending civil suits, interim injunction orders, or un-digitized revenue court decrees pre-dating portal digitization are not automatically reflected.
- **Guarantee Physical Possession:** Recorded revenue tenancy/possession entries on RTC Form 16 do not substitute for actual ground survey verification.

---

## 3. Difference Between Revenue Records and Conclusive Legal Title

A fundamental legal distinction enforced across the application is:

| Feature | Revenue Records (Bhoomi RTC & MR) | Registered Deeds (Kaveri 2.0 EC & Index II) | Conclusive Legal Title |
| :--- | :--- | :--- | :--- |
| **Primary Purpose** | State land tax collection & khata management. | Notice of registered transactions under Indian Registration Act 1908. | Absolute legal ownership right over immovable property. |
| **Legal Effect** | Khata entry is **presumptive evidence of possession/fiscal liability only**. It does NOT confer title (*Suraj Bhan v. Financial Commr.*). | Evidence of executed transfer instrument between parties. | Final legal title confirmed by competent civil court decree or undisputed title chain. |
| **Governing Authority** | Karnataka Revenue Department (Tahsildar / Village Accountant). | Department of Stamps & Registration (Sub-Registrar). | Judiciary / Competent Civil Court. |

---

## 4. Confidence Model

The Entity Resolution Engine computes a transparent **multi-factor confidence score** ($0.0\%$ to $100.0\%$) broken down into positive, negative, and missing evidence:

$$\text{Overall Score} = (0.45 \times \text{Name Match}) + (0.25 \times \text{Parent Name}) + (0.20 \times \text{Location Context}) + (0.10 \times \text{Survey Plot})$$

- **HIGH ($\ge 80\%$):** High name similarity, matching parent/husband name, matching village, and no negative evidence.
- **MEDIUM ($65\% - 79\%$):** Name and location match, but parent name missing or minor spelling variation.
- **LOW ($45\% - 64\%$):** Low name similarity or location mismatch. Manual verification required.
- **AMBIGUOUS:** Multiple candidate records exist with close scores.

---

## 5. Ambiguity & Disambiguation Handling

The system adheres to a strict **Conservative Disambiguation Rule**:

- **No Silent Selection:** If multiple candidates match (e.g. two individuals named "Ramappa" in the same village), **the system displays ALL candidate matches**.
- **Explicit Warning:** The UI flags `ambiguity_flag=True` and tags candidates as `AMBIGUOUS`, displaying:
  > *"Multiple similar candidate matches exist; manual verification required."*

---

## 6. Human Verification Requirements

Before relying on discovery results for legal or financial research, users must perform human-in-the-loop verification:

1. **Physical SRO Inspection:** For documents pre-dating 2004 (pre-digitization), inspect physical **Index II Registers** at the local Sub-Registrar Office.
2. **Certified Copy Application:** Obtain official certified copies of RTC (Form 16), MR extracts, and Encumbrance Certificates (Form 15/16) from revenue authorities.
3. **Legal Title Opinion:** Engage a qualified advocate practicing in Karnataka property law to review the title chain.

---

## 7. Privacy & Anti-Bot Compliance

- **No Portal Bypassing:** The application **NEVER bypasses CAPTCHA, authentication controls, mobile OTP verification, or technical restrictions** on Karnataka portals (`landrecords.karnataka.gov.in`, `kaveri.karnataka.gov.in`).
- **Human-in-the-Loop OTP Relay:** Mobile SMS OTP codes for Kaveri citizen portal logins are explicitly submitted by the user.
- **PII Redaction:** Mobile numbers, Aadhaar numbers, and PAN cards are automatically redacted from system logs.
- **SSRF Protection:** External HTTP requests are strictly restricted to whitelisted Karnataka government domains.

---

## 8. Mandatory Statutory Legal Disclaimer

> **STATUTORY DISCLAIMER:**
> *This application is a land-record discovery and research aid. It does not establish, confirm, or determine legal ownership. Official records and qualified legal/revenue authorities must be consulted for legal conclusions.*
