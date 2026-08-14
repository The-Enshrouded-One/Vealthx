# Technical & Feasibility Research: Karnataka Government Land & Property Sources

This document provides a comprehensive research breakdown of Karnataka's government portals, registries, land records, survey systems, and urban/rural property services. Each source is evaluated across 20 precise criteria to establish automation viability for the **Ancestral Land Discovery & Mapping System**.

---

## 1. Bhoomi Portal (Karnataka Land Records Core)

1. **Official URL:** `https://landrecords.karnataka.gov.in/` (Services portal: `https://landrecords.karnataka.gov.in/service2/` or `https://landrecords.karnataka.gov.in/service3/`)
2. **Government Department:** Revenue Department, Government of Karnataka.
3. **Purpose:** Centralized digital database for agricultural land records, computerized RTC management, land conversion, and mutation tracking across Karnataka.
4. **Available Services:** View RTC/Pahani, View Mutation Register (MR), View Mutation Status, Revenue Maps download, RTC XML verification, i-RTC online purchase.
5. **Search Inputs:** District, Taluk, Hobli, Village, Survey Number, Surnoc, Hissa Number, Calendar Year/Tenure year.
6. **Search Outputs:** RTC view (Owner name, extent, soil category, water source, crops, liabilities/encumbrance notes), Mutation details, MR status report.
7. **Whether Owner-Name Search Exists:** **Partial / Limited.** Standard public search requires Survey Number. Direct owner name search is restricted or available only via specific citizen login modules/reports to prevent mass harvesting of owner PII.
8. **Whether Survey-Number Search Exists:** **Yes.** Survey number + Hissa number is the primary indexing key.
9. **Whether Historical Records Exist:** **Yes.** Digitized records generally cover post-2001 (when Bhoomi was launched statewide). Pre-2001 historical records exist as physical archives in Taluk office record rooms (Taluk Sheristedar/Record Keeper), though select legacy RTCs have been scanned.
10. **Whether Downloadable Documents Exist:** **Yes.** Viewable HTML/PDF formats; digitally signed i-RTC downloadable as PDF (requires payment of ₹15 fee).
11. **Whether APIs Exist:** **No open public REST API.** Official government integrations exist via **API Setu** (`apisetu.gov.in`) restricted to government agencies, banks, and authorized entities.
12. **Whether Browser Automation is Required:** **Yes.** Scraper/headless browser (Playwright/Puppeteer/Selenium) required to query public view forms.
13. **Captcha / Anti-Bot Requirements:** **High.** Visual alphanumeric CAPTCHA present on almost all query forms. Session timeouts after ~5-10 minutes of inactivity. IP rate-limiting implemented.
14. **Kannada / English Support:** **Bilingual UI.** Interface elements available in English and Kannada. However, land owner names, joint holding notes, and cultivator details are stored natively in **Kannada script (Unicode)**.
15. **Authentication Requirements:** Public view does not require login. i-RTC download requires citizen registration with Mobile Number + OTP.
16. **Whether Geometry is Available:** **No.** Bhoomi RTC database contains tabular text data and tabular attributes only (area in Acres-Guntas-Annas).
17. **Whether Coordinates are Available:** **No.** No latitude/longitude coordinates exist on standard Bhoomi RTC pages.
18. **Coordinate Reference System if Identifiable:** **N/A** (Tabular data only).
19. **Whether Automation is Realistically Possible:** **Medium / Partially Automatable.** Search submission requires automated CAPTCHA solving (or human-in-the-loop CAPTCHA prompt). Dynamic dropdown selection (District -> Taluk -> Hobli -> Village) can be automated via headless browser.
20. **Known Limitations:**
    - Owner names are in Kannada text with frequent spelling variations, phonetic shifts, and historical initials/patronymics.
    - Lack of open public APIs.
    - CAPTCHA gates prevent zero-touch bulk background execution without OCR or human intervention.

---

## 2. RTC / Pahani (Record of Rights, Tenancy and Crops)

1. **Official URL:** `https://landrecords.karnataka.gov.in/service2/RTC_GSC.aspx` (View RTC) / `https://landrecords.karnataka.gov.in/service71/` (i-RTC)
2. **Government Department:** Revenue Department, Government of Karnataka (managed by Village Accountant / Revenue Inspector / Tahsildar).
3. **Purpose:** Primary legal revenue record showing land ownership, land category (dry/wet/garden), total area, assessment tax, nature of rights, encumbrance/mortgage notes, and seasonal crop cultivation details.
4. **Available Services:** Current year RTC view, old year RTC view (historical lookup by year back to ~2001), digitally signed i-RTC.
5. **Search Inputs:** District, Taluk, Hobli, Village, Survey Number, Surnoc, Hissa Number, Year range.
6. **Search Outputs:** Text and tabular layout of Form No. 16 / RTC containing Column 9 (Owner Details & Extent), Column 10 (Type of Soil & Tax), Column 11 (Other Rights, Liabilities & Mortgages), Column 12 (Crop Details & Cultivator).
7. **Whether Owner-Name Search Exists:** **No.** Cannot search directly by typing a person's name on the public portal; must supply location + survey number.
8. **Whether Survey-Number Search Exists:** **Yes.** Survey number is mandatory.
9. **Whether Historical Records Exist:** **Yes (Partial).** Digital archives available from ~2001 to present. Pre-2001 RTCs require manual inspection of physical registers (*Khatuni/Pahani* books) at the District Archives / Taluk Record Room.
10. **Whether Downloadable Documents Exist:** **Yes.** Browser print to PDF for view copy; downloadable signed PDF for i-RTC.
11. **Whether APIs Exist:** **No public API.** Only internal G2G APIs via API Setu.
12. **Whether Browser Automation is Required:** **Yes.**
13. **Captcha / Anti-Bot Requirements:** **Yes.** Visual CAPTCHA required for every query.
14. **Kannada / English Support:** UI supports English/Kannada toggle. Critical columns (owner name, father's name, encumbrance text) are strictly in **Kannada**.
15. **Authentication Requirements:** None for basic view. Mobile OTP + login for paid i-RTC.
16. **Whether Geometry is Available:** **No.**
17. **Whether Coordinates are Available:** **No.**
18. **Coordinate Reference System if Identifiable:** **N/A.**
19. **Whether Automation is Realistically Possible:** **Medium.** Automated scraping requires solving CAPTCHA and parsing Kannada HTML table structure into structured JSON.
20. **Known Limitations:**
    - RTC is a **Revenue Record of possession & land tax liability**, NOT conclusive legal title.
    - Owner names frequently omit surnames or use varying initials (e.g., "K. Ramappa" vs "Kengegowda Ramappa").
    - Joint holdings list multiple owners under a single survey number without distinct parcel boundaries in the RTC text.

---

## 3. Mutation Register (MR) & Mutation Status

1. **Official URL:** `https://landrecords.karnataka.gov.in/service2/MR_GSC.aspx` (View MR) / `https://landrecords.karnataka.gov.in/service2/MR_Status_GSC.aspx` (MR Status)
2. **Government Department:** Revenue Department, Government of Karnataka.
3. **Purpose:** Record of all changes in land ownership/rights due to sale, inheritance (*Vamsha Vruksha/Prakatane*), partition, court decree, gift, mortgage, or government acquisition.
4. **Available Services:** View Mutation Register order details, check status of pending/approved mutation transactions (MR Number, Application No, Ack No).
5. **Search Inputs:** District, Taluk, Hobli, Village, Survey Number, MR Number, or Acknowledgement Number.
6. **Search Outputs:** Mutation Entry Number, Type of Mutation (Jameen Transfer, Inheritance, Partition, Mortgage), Order Date, Tahsildar/RI Approval status, Details of Seller/Grantor (Old Owner) and Purchaser/Acquirer (New Owner).
7. **Whether Owner-Name Search Exists:** **No.** Query requires location + survey number or MR Number.
8. **Whether Survey-Number Search Exists:** **Yes.**
9. **Whether Historical Records Exist:** **Yes.** Digital MR entries linked to Bhoomi RTCs post-2001. Historical MR books (*Hakkudaara Register*) pre-2001 are stored physically in Taluk office archives.
10. **Whether Downloadable Documents Exist:** **Yes.** HTML report viewable and printable as PDF.
11. **Whether APIs Exist:** **No public API.**
12. **Whether Browser Automation is Required:** **Yes.**
13. **Captcha / Anti-Bot Requirements:** **Yes.** Image CAPTCHA on query submission.
14. **Kannada / English Support:** Workflow text and mutation descriptions are written exclusively in **Kannada**.
15. **Authentication Requirements:** None for public search.
16. **Whether Geometry is Available:** **No.**
17. **Whether Coordinates are Available:** **No.**
18. **Coordinate Reference System if Identifiable:** **N/A.**
19. **Whether Automation is Realistically Possible:** **Medium.** Standard scraping flow with CAPTCHA step.
20. **Known Limitations:**
    - Mutation descriptions contain unstructured hand-typed Kannada text (e.g., details of legal heir agreement or court order numbers).
    - Parsing requires specialized Natural Language Processing (NLP) / regex pattern matching for Kannada land terms (*Varse*, *Podi*, *Vibhagavara*, *Pramana Patra*).

---

## 4. Kaveri 2.0 Portal (Registration & Stamps Department)

1. **Official URL:** `https://kaveri.karnataka.gov.in/`
2. **Government Department:** Department of Stamps and Registration, Government of Karnataka.
3. **Purpose:** Official portal for registration of immovable property, valuation calculation, search of registered deeds, generation of Encumbrance Certificates (EC), and Certified Copies (CC).
4. **Available Services:** Search Encumbrance Certificate (EC), Search Registered Documents, Property Valuation, Stamp Duty Calculator, Online Document Submission, Certified Copy Request.
5. **Search Inputs:**
   - **Option A (Property-based):** District, Sub-Registrar Office (SRO), Village/Town, Survey Number / Property Number / Plot Number / House Number, Boundaries.
   - **Option B (Party Name-based):** Party Name (Party 1 / Party 2 / Buyer / Seller / Claimant / Executant), District, SRO.
   - **Option C (Document-based):** Document Number, Book Number, Registration Year, SRO.
6. **Search Outputs:** Encumbrance summary list, Document registration dates, Nature of deed (Sale, Gift, Mortgage, Partition, Release), Consideration amount, Buyer/Seller names, Property description, Executant/Claimant details.
7. **Whether Owner-Name Search Exists:** **Yes.** Kaveri 2.0 allows searching registered deeds by Party Name across SRO jurisdictions (subject to login authentication and captcha).
8. **Whether Survey-Number Search Exists:** **Yes.** Search by Survey Number / Property ID is supported.
9. **Whether Historical Records Exist:** **Yes.** Kaveri 2.0 has indexed registered transactions from 2004 onwards statewide. Legacy records (1965–2003) are partially indexed in major SROs; pre-1965 records require manual search of index registers (*Index II*) at the local SRO.
10. **Whether Downloadable Documents Exist:** **Yes.** Search EC can be viewed/downloaded as PDF. Certified Copies (CC) of deeds are downloadable as digitally signed PDFs (upon fee payment).
11. **Whether APIs Exist:** **No open public API.** Integration with Bhoomi for auto-mutation (Kaveri-Bhoomi integration) exists internally via private G2G API.
12. **Whether Browser Automation is Required:** **Yes.**
13. **Captcha / Anti-Bot Requirements:** **High.** Image CAPTCHA on login and search. SMS OTP authentication required for citizen login sessions. WAF/Cloudflare security layers active.
14. **Kannada / English Support:** **Bilingual UI.** Search output and registered deed indexing available in both English and Kannada (depending on registration language of deed).
15. **Authentication Requirements:** **Mandatory Citizen Login.** User must register with Mobile Number, Email, and Password / OTP to perform searches.
16. **Whether Geometry is Available:** **No.** Kaveri records property schedules in textual schedule format (East, West, North, South boundaries and measurements in Feet/Meters/Yards).
17. **Whether Coordinates are Available:** **No.**
18. **Coordinate Reference System if Identifiable:** **N/A.**
19. **Whether Automation is Realistically Possible:** **Low to Medium.** Automation requires persistent citizen session credentials, automated OTP handling (user prompt), and CAPTCHA solving.
20. **Known Limitations:**
    - Survey numbers in old registered deeds may not reflect recent *Phodi* / sub-division numbers allocated in Bhoomi.
    - Name variations (e.g., English transliteration vs Kannada spelling) can cause missed hits during party name searches.

---

## 5. Encumbrance Certificate (EC)

1. **Official URL:** `https://kaveri.karnataka.gov.in/` (Online EC Service)
2. **Government Department:** Department of Stamps and Registration, Government of Karnataka.
3. **Purpose:** Legal certificate (Form 15 or Form 16) certifying all registered transactions/liabilities/encumbrances (mortgages, charges, sales, leases) on a specific property for a specified period (e.g., 13 to 30 years).
4. **Available Services:** View Uncertified Search EC (instant view), Apply for Certified Signed EC (Form 15 - showing transactions, or Form 16 - Nil Encumbrance).
5. **Search Inputs:** District, SRO, Village, Survey Number / Property No, Period (From Date to To Date), Boundaries (optional).
6. **Search Outputs:** Chronological list of registered deeds: Registration Date, Document Number, Volume/CD Number, Executant Name, Claimant Name, Property Description, Consideration Value, Nature of Deed.
7. **Whether Owner-Name Search Exists:** **Indirect.** Search EC is primarily indexed by Property Location/Survey Number, but party names recorded in the deeds appear in the EC statement.
8. **Whether Survey-Number Search Exists:** **Yes.** Primary search mechanism.
9. **Whether Historical Records Exist:** **Yes.** Digitized online EC generally covers from April 2004 to present. EC prior to 2004 requires manual application at SRO for physical verification of Index II registers.
10. **Whether Downloadable Documents Exist:** **Yes.** Uncertified search view is printable to PDF; Certified EC is delivered as a digitally signed PDF.
11. **Whether APIs Exist:** **No public API.**
12. **Whether Browser Automation is Required:** **Yes.**
13. **Captcha / Anti-Bot Requirements:** **High.** CAPTCHA + Authenticated session.
14. **Kannada / English Support:** Available in both English and Kannada based on indexed data.
15. **Authentication Requirements:** Mandatory Kaveri Citizen Portal User Login (Mobile OTP).
16. **Whether Geometry is Available:** **No.**
17. **Whether Coordinates are Available:** **No.**
18. **Coordinate Reference System if Identifiable:** **N/A.**
19. **Whether Automation is Realistically Possible:** **Medium.** Automatable with user session approval (OTP entry) and CAPTCHA prompt.
20. **Known Limitations:**
    - Form 15 EC only shows **registered** transactions. It does NOT reflect unregistered family arrangements, oral partitions, pending civil court litigation (*Lis Pendens*), or unrecorded equitable mortgages.
    - Title chain gaps occur if transactions occurred prior to 2004 without digitized index entries.

---

## 6. Registered Deed Information / Historical Deeds

1. **Official URL:** `https://kaveri.karnataka.gov.in/` (Document Search & CC Download)
2. **Government Department:** Department of Stamps and Registration, Government of Karnataka.
3. **Purpose:** Inspection and procurement of historical sale deeds, partition deeds, gift deeds, release deeds, and wills registered at Sub-Registrar offices.
4. **Available Services:** View Document Index, Order Certified Copy (CC) of Deed.
5. **Search Inputs:** Document Number, SRO Name, Book Number (Book 1 for immovable property), Year of Registration.
6. **Search Outputs:** PDF document copy of registered instrument containing complete legal text, recitals, boundaries, signatures, thumb impressions, and seller/buyer details.
7. **Whether Owner-Name Search Exists:** **Yes.** Accessible via Kaveri Document Search by Party Name.
8. **Whether Survey-Number Search Exists:** **Yes.**
9. **Whether Historical Records Exist:** **Yes.** Scanned digital copies available for deeds registered post-2004; partial scanning for 1995-2003; physical volume books at SRO for legacy deeds.
10. **Whether Downloadable Documents Exist:** **Yes.** Scanned PDF document copies downloadable after payment of CC fees.
11. **Whether APIs Exist:** **No public API.**
12. **Whether Browser Automation is Required:** **Yes.**
13. **Captcha / Anti-Bot Requirements:** **High.** Session authentication + CAPTCHA.
14. **Kannada / English Support:** Older deeds are often handwritten or typed in Kannada; newer deeds are in English or Kannada.
15. **Authentication Requirements:** Kaveri Citizen Portal Login.
16. **Whether Geometry is Available:** **No.** Hand-drawn sketches attached to historical deeds are non-georeferenced images.
17. **Whether Coordinates are Available:** **No.**
18. **Coordinate Reference System if Identifiable:** **N/A.**
19. **Whether Automation is Realistically Possible:** **Low to Medium.** PDF acquisition requires interactive workflow and fee payment. Text extraction requires specialized OCR for handwritten/archival Kannada script.
20. **Known Limitations:**
    - Historical deeds pre-1995 are frequently handwritten in legacy Kannada script (*Modi* script or older literary Kannada styles), making automated text parsing impossible without specialized domain OCR/human legal experts.

---

## 7. Nadakacheri (AJSK - Atalji Janasnehi Kendra)

1. **Official URL:** `https://nadakacheri.karnataka.gov.in/`
2. **Government Department:** Revenue Department, Government of Karnataka.
3. **Purpose:** Delivery of e-Attestation and Revenue Certificates including Family Tree (*Vamsha Vruksha*), Legal Heir Certificate, Caste/Income Certificates, and Surviving Family Member Certificate.
4. **Available Services:** Application for Family Tree Certificate, Legal Heir Certificate, Certificate status check, Online verification of issued certificates.
5. **Search Inputs:** Application GSC Number, Mobile Number, or Applicant ID.
6. **Search Outputs:** Digitally signed Family Tree / Legal Heir Certificate PDF showing deceased head of family, spouse, sons, daughters, and lineage relation.
7. **Whether Owner-Name Search Exists:** **No.** Search is by Application Number / Acknowledgement ID. Mass citizen search by name is blocked for privacy.
8. **Whether Survey-Number Search Exists:** **No.** Nadakacheri handles person/family identity records, not land survey units.
9. **Whether Historical Records Exist:** **Yes (Partial).** Issued digital certificates stored in database post-2012.
10. **Whether Downloadable Documents Exist:** **Yes.** Verified certificates downloadable as PDF.
11. **Whether APIs Exist:** **No public API.** Internal Seva Sindhu / Nadakacheri G2G API.
12. **Whether Browser Automation is Required:** **Yes.**
13. **Captcha / Anti-Bot Requirements:** **Medium.** Visual CAPTCHA present on status check and verification forms.
14. **Kannada / English Support:** Available in Kannada and English. Family relation charts are printed in **Kannada**.
15. **Authentication Requirements:** Public certificate status verification requires Application Number; applying for new certificates requires Mobile OTP / Seva Sindhu login.
16. **Whether Geometry is Available:** **No.**
17. **Whether Coordinates are Available:** **No.**
18. **Coordinate Reference System if Identifiable:** **N/A.**
19. **Whether Automation is Realistically Possible:** **Medium.** Status verification and PDF retrieval can be automated if the user provides their Nadakacheri Application GSC Number.
20. **Known Limitations:**
    - Nadakacheri certificates establish revenue/social identity, but legal heirship for disputed ancestral land ultimately relies on civil court decrees (*Succession Certificate* or *Partition Decree*) if challenged.

---

## 8. Seva Sindhu Portal

1. **Official URL:** `https://sevasindhu.karnataka.gov.in/`
2. **Government Department:** Department of Personnel and Administrative Reforms (e-Governance), Government of Karnataka.
3. **Purpose:** Single-window portal for all citizen-centric government services across departments in Karnataka.
4. **Available Services:** Revenue department services (Legal Heir, Family Tree, RTC corrections), Urban Development services, Khata transfer applications, Encumbrance certificate linkage.
5. **Search Inputs:** Application Reference Number, OTP / Login Credentials.
6. **Search Outputs:** Application tracking status, workflow approval stage, downloaded official certificates.
7. **Whether Owner-Name Search Exists:** **No.**
8. **Whether Survey-Number Search Exists:** **Indirect.** Only if entered within a specific land service application form.
9. **Whether Historical Records Exist:** **Yes.** Tracks all applications submitted through the portal since inception.
10. **Whether Downloadable Documents Exist:** **Yes.** Issued certificates downloadable in PDF format.
11. **Whether APIs Exist:** **No public API.**
12. **Whether Browser Automation is Required:** **Yes.**
13. **Captcha / Anti-Bot Requirements:** **High.** Login credentials, SMS OTP, visual CAPTCHA, rate-limiting.
14. **Kannada / English Support:** Full bilingual portal.
15. **Authentication Requirements:** Mandatory Mobile OTP / Aadhaar OTP login.
16. **Whether Geometry is Available:** **No.**
17. **Whether Coordinates are Available:** **No.**
18. **Coordinate Reference System if Identifiable:** **N/A.**
19. **Whether Automation is Realistically Possible:** **Low.** Heavy reliance on OTP authentication; best used via human-in-the-loop application tracking.
20. **Known Limitations:**
    - Front-end gateway to back-end department systems (Bhoomi, Nadakacheri, Kaveri); does not host independent land databases.

---

## 9. Mojini / Mojini v3 (Survey Settlement & Land Records)

1. **Official URL:** `https://bhoomojini.karnataka.gov.in/` (and `https://landrecords.karnataka.gov.in/service3/`)
2. **Government Department:** Department of Survey Settlement and Land Records (SSLR), Revenue Department, Karnataka.
3. **Purpose:** Land survey management system, handling pre-mutation land division (*Phodi*), 11E survey sketch applications, Tatkal Podi, and survey discrepancy tracking.
4. **Available Services:** View Survey Application Status, View 11E Sketch, Tatkal Podi application status, Mutation survey sketch retrieval.
5. **Search Inputs:** Application Number, Survey Number, District, Taluk, Hobli, Village.
6. **Search Outputs:** Survey status, Licensed Surveyor allotment details, 11E Survey Sketch PDF, survey measurement reports.
7. **Whether Owner-Name Search Exists:** **No.** Indexed strictly by Survey Number and Application ID.
8. **Whether Survey-Number Search Exists:** **Yes.**
9. **Whether Historical Records Exist:** **Yes.** Digital survey workflows post-2015 tracked in Mojini. Historical survey sketches exist in physical survey archives.
10. **Whether Downloadable Documents Exist:** **Yes.** Approved 11E survey sketches downloadable as PDF.
11. **Whether APIs Exist:** **No public API.** Internal SSLR-Bhoomi integration APIs.
12. **Whether Browser Automation is Required:** **Yes.**
13. **Captcha / Anti-Bot Requirements:** **Medium to High.** Visual CAPTCHA required for status search.
14. **Kannada / English Support:** Kannada primary for survey notes; English UI available.
15. **Authentication Requirements:** Public tracking requires Application ID / Location; surveyor modules require official biometric/smartcard login.
16. **Whether Geometry is Available:** **Partial.** 11E sketches contain 2D vector graphic/CAD drawings of sub-divided plots with dimensions in meters/links, but standard public Mojini downloads are non-georeferenced raster PDFs.
17. **Whether Coordinates are Available:** **No.** Absolute geo-coordinates are not exposed on standard public PDFs (dimension offsets from benchmark points are shown).
18. **Coordinate Reference System if Identifiable:** **Local Survey Units** (Guntas, Links, Chains, Meters) relative to field boundary marks (*Bandi / Stone marks*).
19. **Whether Automation is Realistically Possible:** **Medium.** Automatable for checking survey status and downloading PDF sketches given a valid Application ID.
20. **Known Limitations:**
    - Many older ancestral lands have un-surveyed joint holdings (*Bada Hissa* / pending *Phodi*), meaning official individual survey sketches do not exist until *Tatkal Podi* is completed.

---

## 10. Survey / Cadastral Records (SSLR Records)

1. **Official URL:** `https://landrecords.karnataka.gov.in/service3/` (SSLR Archives & Revenue Maps)
2. **Government Department:** Department of Survey Settlement and Land Records (SSLR), Government of Karnataka.
3. **Purpose:** Archival and maintenance of official land measurement records generated during Original Survey (circa 1880–1920) and Re-survey (circa 1960–1980).
4. **Available Services:** Inspection of village survey maps, request certified copy of Tippani, Pakka Book, Akarband, and Village Atlas.
5. **Search Inputs:** District, Taluk, Hobli, Village, Survey Number.
6. **Search Outputs:** Archival survey extracts, area calculation sheets, classification registers.
7. **Whether Owner-Name Search Exists:** **No.**
8. **Whether Survey-Number Search Exists:** **Yes.**
9. **Whether Historical Records Exist:** **Yes.** Archival records date back to British-era Original Settlement (late 19th / early 20th century).
10. **Whether Downloadable Documents Exist:** **Yes (Partial).** Digital extracts downloadable for scanned villages; legacy un-scanned records require physical application at District SSLR Record Room.
11. **Whether APIs Exist:** **No public API.**
12. **Whether Browser Automation is Required:** **Yes.**
13. **Captcha / Anti-Bot Requirements:** **Medium.** Visual CAPTCHA on query submission.
14. **Kannada / English Support:** Legacy archival documents are written in **Old Kannada script** or **English (Colonial SSLR forms)**.
15. **Authentication Requirements:** None for public map viewing; application submission requires user login.
16. **Whether Geometry is Available:** **Yes.** Cadastral maps show plot polygon shapes, roads, streams, and village boundaries.
17. **Whether Coordinates are Available:** **Unverified / Partial.** Raw cadastral map scans are non-georeferenced images; KSRSAC digitized layers have local projection coordinates.
18. **Coordinate Reference System if Identifiable:** **EPSG:4326 (WGS84)** or **EPSG:3857 (Web Mercator)** in GIS viewers (Dishank); legacy originals use Cassini-Soldner or local chain survey grids.
19. **Whether Automation is Realistically Possible:** **Low to Medium.** Search and retrieval of digitized map sheets is automatable; parsing geometric vector boundaries from raster scans requires manual digitization.
20. **Known Limitations:**
    - Discrepancies between 100-year-old survey measurements (in Chains/Links) and modern physical GPS measurements.

---

## 11. Tippani (Field Survey Sketch Record)

1. **Official URL:** `https://landrecords.karnataka.gov.in/service3/`
2. **Government Department:** Department of Survey Settlement and Land Records (SSLR).
3. **Purpose:** Hand-drawn field survey measurement record created during original land survey, showing exact distances, angles, offsets, and boundary markers (*Bandi*) for a specific survey number.
4. **Available Services:** View / Order Tippani Copy.
5. **Search Inputs:** District, Taluk, Hobli, Village, Survey Number.
6. **Search Outputs:** Scanned raster image/PDF of original Tippani field book page with field measurements in Chains and Links.
7. **Whether Owner-Name Search Exists:** **No.**
8. **Whether Survey-Number Search Exists:** **Yes.**
9. **Whether Historical Records Exist:** **Yes.** Created during Original Survey (late 19th/early 20th century).
10. **Whether Downloadable Documents Exist:** **Yes.** Scanned PDF/JPEG download where digitized.
11. **Whether APIs Exist:** **No public API.**
12. **Whether Browser Automation is Required:** **Yes.**
13. **Captcha / Anti-Bot Requirements:** **Medium.** CAPTCHA protected.
14. **Kannada / English Support:** Annotations are in **Old Kannada** or **Marathi/Modi script** depending on region (e.g., North Karnataka / Bombay Presidency records).
15. **Authentication Requirements:** Public view / SSLR request portal.
16. **Whether Geometry is Available:** **Partial.** Visual plot shape without geo-referencing.
17. **Whether Coordinates are Available:** **No.** Shows relative distances between boundary survey stones (*Pot Hissa stones*), not GPS coordinates.
18. **Coordinate Reference System if Identifiable:** **Local Chain Survey Grid** (Gunter's Chain / Links: 1 Chain = 66 ft = 100 Links).
19. **Whether Automation is Realistically Possible:** **Low.** Image download can be automated, but extracting boundaries into GIS format requires manual CAD/GIS vectorization.
20. **Known Limitations:**
    - Highly technical document requiring a trained land surveyor to interpret local measurement annotations.

---

## 12. Atlas (Village Survey Map Compilation)

1. **Official URL:** `https://landrecords.karnataka.gov.in/service3/`
2. **Government Department:** Department of Survey Settlement and Land Records (SSLR).
3. **Purpose:** Compiled map sheet showing all survey numbers, sub-divisions, topographies, roads, cart tracks, and water bodies within a village unit.
4. **Available Services:** View / Download Village Atlas Sheet.
5. **Search Inputs:** District, Taluk, Hobli, Village Name.
6. **Search Outputs:** High-resolution map image (PDF/JPEG) of the village layout.
7. **Whether Owner-Name Search Exists:** **No.**
8. **Whether Survey-Number Search Exists:** **Yes.** Survey numbers are labeled on the map sheet.
9. **Whether Historical Records Exist:** **Yes.** Re-survey and original survey map sheets.
10. **Whether Downloadable Documents Exist:** **Yes.** Downloadable PDF / raster map file.
11. **Whether APIs Exist:** **No public API.**
12. **Whether Browser Automation is Required:** **Yes.**
13. **Captcha / Anti-Bot Requirements:** **Medium.** CAPTCHA protected.
14. **Kannada / English Support:** Survey labels printed in **Kannada**.
15. **Authentication Requirements:** None for basic map viewer.
16. **Whether Geometry is Available:** **Yes.** Spatial plot layouts represented visually.
17. **Whether Coordinates are Available:** **Partial.** Scanned sheets often lack spatial geo-reference headers (GeoTIFF metadata); vector GIS versions exist in KSRSAC databases.
18. **Coordinate Reference System if Identifiable:** **EPSG:4326 (WGS84)** in digital GIS systems; non-projected paper coordinates on historical sheets.
19. **Whether Automation is Realistically Possible:** **Medium.** Map sheet image fetching is fully automatable; geo-referencing sheet onto modern satellite basemaps requires manual GIS control-point alignment.
20. **Known Limitations:**
    - Paper maps suffer from historical distortion, shrinkage, or scanning warps.

---

## 13. Akarband (Land Revenue & Assessment Register)

1. **Official URL:** `https://landrecords.karnataka.gov.in/service3/`
2. **Government Department:** Department of Survey Settlement and Land Records (SSLR).
3. **Purpose:** Register showing total survey area, uncultivable area (*Kharab* - A Kharab / B Kharab), cultivable area, land revenue tax assessment rate, and original survey classification.
4. **Available Services:** View / Download Akarband extract.
5. **Search Inputs:** District, Taluk, Hobli, Village, Survey Number.
6. **Search Outputs:** Tabular statement of total area (Acres-Guntas), Kharab classification, Net assessment rupees/paise.
7. **Whether Owner-Name Search Exists:** **No.**
8. **Whether Survey-Number Search Exists:** **Yes.**
9. **Whether Historical Records Exist:** **Yes.** Settled during initial land revenue settlement.
10. **Whether Downloadable Documents Exist:** **Yes.** PDF extract available where digitized.
11. **Whether APIs Exist:** **No public API.**
12. **Whether Browser Automation is Required:** **Yes.**
13. **Captcha / Anti-Bot Requirements:** **Medium.**
14. **Kannada / English Support:** Standard tabular Kannada format.
15. **Authentication Requirements:** None.
16. **Whether Geometry is Available:** **No.**
17. **Whether Coordinates are Available:** **No.**
18. **Coordinate Reference System if Identifiable:** **N/A.**
19. **Whether Automation is Realistically Possible:** **High.** Simple tabular data extraction once CAPTCHA is solved.
20. **Known Limitations:**
    - Crucial for identifying government *Kharab* land deductions (e.g., B-Kharab land reserved for public roads/lakes cannot be privately owned).

---

## 14. Pakka Book (Finalized Survey Settlement Record)

1. **Official URL:** `https://landrecords.karnataka.gov.in/service3/`
2. **Government Department:** Department of Survey Settlement and Land Records (SSLR).
3. **Purpose:** Consolidated master survey register recording finalized area calculations, sub-divisions (*Hissa*), and boundary adjustments following re-survey or settlement proceedings.
4. **Available Services:** View Pakka Book extracts (where digitized).
5. **Search Inputs:** District, Taluk, Hobli, Village, Survey Number.
6. **Search Outputs:** Tabular survey calculation log, sub-division history, area reconciliation notes.
7. **Whether Owner-Name Search Exists:** **No.**
8. **Whether Survey-Number Search Exists:** **Yes.**
9. **Whether Historical Records Exist:** **Yes.**
10. **Whether Downloadable Documents Exist:** **Yes (Partial).**
11. **Whether APIs Exist:** **No public API.**
12. **Whether Browser Automation is Required:** **Yes.**
13. **Captcha / Anti-Bot Requirements:** **Medium.**
14. **Kannada / English Support:** Kannada.
15. **Authentication Requirements:** None.
16. **Whether Geometry is Available:** **No.**
17. **Whether Coordinates are Available:** **No.**
18. **Coordinate Reference System if Identifiable:** **N/A.**
19. **Whether Automation is Realistically Possible:** **Medium.**
20. **Known Limitations:**
    - Highly archived document; many rural villages remain un-digitized, requiring physical inspection at SSLR archives.

---

## 15. Village Maps / Dishank App (KSRSAC & SSLR GIS)

1. **Official URL:** `https://landrecords.karnataka.gov.in/service3/` (Revenue Maps) / Mobile App: **Dishank** (Android / iOS by KSRSAC)
2. **Government Department:** Karnataka State Remote Sensing Applications Centre (KSRSAC) & Department of Survey Settlement and Land Records (SSLR).
3. **Purpose:** GIS spatial visualization of cadastral survey boundaries superimposed on satellite imagery or GPS coordinates. Allows location-based lookup of survey numbers.
4. **Available Services:** Interactive map view, GPS-based survey number locator ("What survey number am I standing on?"), Revenue map PDF download by village.
5. **Search Inputs:**
   - Web: District, Taluk, Hobli, Village Name.
   - Mobile App (Dishank): Device Lat/Long GPS coordinates or manual map navigation.
6. **Search Outputs:** Cadastral map layer displaying survey boundaries, survey numbers, Hissa boundaries, and linked Bhoomi owner details.
7. **Whether Owner-Name Search Exists:** **No.** Search is location/spatial or survey-number based.
8. **Whether Survey-Number Search Exists:** **Yes.** Highlight specific survey number plot polygon on map.
9. **Whether Historical Records Exist:** **No.** Displays current vector cadastral map layer.
10. **Whether Downloadable Documents Exist:** **Yes.** Geo-referenced PDF / raster revenue maps downloadable via SSLR web portal.
11. **Whether APIs Exist:** **UNVERIFIED / Restricted.** Internal WMS/WFS map tile services exist (`ksrsac.karnataka.gov.in`), but public API access is locked with key authentication and token headers.
12. **Whether Browser Automation is Required:** **Yes (for Web Portal)** / Mobile API reverse-engineering (for Dishank layer endpoints).
13. **Captcha / Anti-Bot Requirements:** **Low to Medium** on web map viewers; API tokens/headers on mobile backends.
14. **Kannada / English Support:** Map labels in Kannada; app interface in English/Kannada.
15. **Authentication Requirements:** None for basic Dishank mobile lookup / public map download.
16. **Whether Geometry is Available:** **Yes.** Spatial plot boundaries exist as vector polygon layers (GeoJSON / Shapefile in internal database).
17. **Whether Coordinates are Available:** **Yes.** Latitude and Longitude bounding boxes and polygon vertices exist in the underlying GIS system.
18. **Coordinate Reference System if Identifiable:** **EPSG:4326 (WGS84)** (Standard Geographic Lat/Long) and **EPSG:3857 (Web Mercator)**.
19. **Whether Automation is Realistically Possible:** **Medium to High.** Dishank reverse-engineered spatial endpoints or bounding-box WMS queries can render map overlays; fallback is PDF revenue map scraping and geo-referencing.
20. **Known Limitations:**
    - **Legal Disclaimer:** Dishank spatial boundaries are **indicative only** and not legally binding for property line disputes.
    - Vector geometry for individual *Hissa* (sub-divisions) is incomplete in many rural hoblis.

---

## 16. Urban Property Records: BBMP e-Aasthi & Rural e-Swathu

1. **Official URL:**
   - **BBMP e-Aasthi (Bengaluru Urban):** `https://e-aasthi.bbmpgov.in/`
   - **e-Swathu (Rural RDPR Gram Panchayats):** `https://e-swathu.kar.nic.in/`
2. **Government Department:**
   - e-Aasthi: Bruhat Bengaluru Mahanagara Palike (BBMP) / Urban Development Department.
   - e-Swathu: Rural Development & Panchayat Raj (RDPR) Department.
3. **Purpose:** Property tax registration, municipal Khata generation (Form 9 & Form 11B for e-Swathu; e-Khata with PID for BBMP), tracking urban/gram thana property titles.
4. **Available Services:** Search e-Khata, Verify Form 9/11B, View Property Identification Number (PID) details, Khata Transfer tracking.
5. **Search Inputs:** PID Number, Property Number, Owner Name, Door Number, Gram Panchayat / Ward Name.
6. **Search Outputs:** e-Khata Certificate PDF containing PID, owner details, property dimensions, built-up area, tax assessment class, structural photograph, property boundaries.
7. **Whether Owner-Name Search Exists:** **Yes.** Both e-Swathu and e-Aasthi permit property search by owner name within specific GP/Ward dropdown filters.
8. **Whether Survey-Number Search Exists:** **Indirect.** Only if ancestral survey number is recorded in the Khata conversion history column.
9. **Whether Historical Records Exist:** **Yes.** Post-digitization records (~2014 onwards for e-Swathu; 2021 onwards for BBMP e-Aasthi). Legacy manual Khatas exist in Gram Panchayat / BBMP Zonal records.
10. **Whether Downloadable Documents Exist:** **Yes.** Form 9/11B and e-Khata certificates downloadable as PDF.
11. **Whether APIs Exist:** **No public API.** Internal RDPR / BBMP G2G APIs.
12. **Whether Browser Automation is Required:** **Yes.**
13. **Captcha / Anti-Bot Requirements:** **Medium.** Image CAPTCHA on search forms.
14. **Kannada / English Support:** Bilingual UI; e-Khata certificates issued in English and Kannada.
15. **Authentication Requirements:** Public verification requires PID / Property No; application portal requires user login.
16. **Whether Geometry is Available:** **Partial.** Urban plot dimensions recorded textually; select BBMP e-Aasthi records feature GIS point coordinates of building entrance.
17. **Whether Coordinates are Available:** **Partial (Point coordinates).** Lat/Long geotag recorded during e-Khata mobile surveyor verification.
18. **Coordinate Reference System if Identifiable:** **EPSG:4326 (WGS84)**.
19. **Whether Automation is Realistically Possible:** **High.** Search by PID or Owner Name + Ward is highly automatable via headless browser once CAPTCHA is solved.
20. **Known Limitations:**
    - Transition zone issue: Ancestral agricultural land converted into layout sites often lacks linkage between old Bhoomi Survey Number and new municipal PID / e-Khata Number.

---

## 17. Kodagu / Jamma Bane Land Systems

1. **Official URL:** `https://landrecords.karnataka.gov.in/` (Integrated into Bhoomi framework) / District Portal: `https://kodagu.nic.in/`
2. **Government Department:** Revenue Department, Government of Karnataka (District Administration Kodagu).
3. **Purpose:** Management of unique ancestral land tenure systems in Kodagu district, specifically *Jamma*, *Sagavali Bane*, *Privileged Bane*, *Unprivileged Bane*, and *Jamma Malai* lands governed by the Coorg Land and Revenue Regulation (1899) and Karnataka Land Revenue Act (1964).
4. **Available Services:** View Bane land tenure status in Bhoomi RTC, track Bane tenure conversion/privilege updates under recent Karnataka Land Revenue Amendment Acts (2020/2025).
5. **Search Inputs:** District (Kodagu), Taluk (Madikeri, Virajpet, Somwarpet), Hobli, Village, Survey Number.
6. **Search Outputs:** Bhoomi RTC extract displaying special tenure classifications in Column 9/11 (e.g., "Jamma Bane", "Jamma Custodianship", "Alienated Bane", "Sagavali Bane").
7. **Whether Owner-Name Search Exists:** **No.** Standard Bhoomi search rules apply (Location + Survey Number).
8. **Whether Survey-Number Search Exists:** **Yes.**
9. **Whether Historical Records Exist:** **Yes.** Historical tenure roots back to the Royal Sanads (*Hukumnama*) issued by the Lingayat Rajas of Coorg (1600s–1834) and British Chief Commissioner orders.
10. **Whether Downloadable Documents Exist:** **Yes.** RTC extracts printable via Bhoomi.
11. **Whether APIs Exist:** **No public API.**
12. **Whether Browser Automation is Required:** **Yes.**
13. **Captcha / Anti-Bot Requirements:** **High.** Standard Bhoomi CAPTCHA gates.
14. **Kannada / English Support:** Kannada.
15. **Authentication Requirements:** Standard Bhoomi view rules.
16. **Whether Geometry is Available:** **No.**
17. **Whether Coordinates are Available:** **No.**
18. **Coordinate Reference System if Identifiable:** **N/A.**
19. **Whether Automation is Realistically Possible:** **Medium.** Automatable via standard Bhoomi RTC parser.
20. **Known Limitations:**
    - **Complex Ancestral Partition Rights:** Traditional *Jamma* lands are ancestral joint family properties (*Okka* / Clan holding). Ancestral title cannot be alienated or partitioned without clan-wide consent. Revenue RTC may list only the senior clan representative (*Pattedar*), hiding co-parceners. Requires specialized Kodagu ancestral legal rules in tracing logic.

---

## Summary Matrix of Core Sources

| Source | Official URL | Owner Search? | Survey Search? | APIs Exist? | Geometry / Coords? | Automation Viability |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Bhoomi (RTC/MR)** | `landrecords.karnataka.gov.in` | Limited | **Yes** | No (Public) | No | **Medium** (CAPTCHA) |
| **Kaveri 2.0 (EC/Deeds)** | `kaveri.karnataka.gov.in` | **Yes** | **Yes** | No (Public) | No | **Medium** (OTP + CAPTCHA) |
| **Mojini v3 (SSLR)** | `bhoomojini.karnataka.gov.in` | No | **Yes** | No | Partial (2D PDF Sketch) | **Medium** (CAPTCHA) |
| **Dishank / Maps** | `landrecords.karnataka.gov.in/service3/` | No | **Yes** | WMS (Internal) | **Yes** (EPSG:4326) | **High** (Map overlays) |
| **Nadakacheri** | `nadakacheri.karnataka.gov.in` | No | No | No | No | **Medium** (GSC No) |
| **BBMP e-Aasthi** | `e-aasthi.bbmpgov.in` | **Yes** | Indirect | No | Point Coords | **High** |
| **e-Swathu (RDPR)** | `e-swathu.kar.nic.in` | **Yes** | Indirect | No | No | **High** |
| **Kodagu Jamma** | `landrecords.karnataka.gov.in` | No | **Yes** | No | No | **Medium** (Bhoomi rules) |
