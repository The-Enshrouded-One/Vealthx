"""
Bhoomi HTML Extract Parser
Parses HTML table extracts of Bhoomi RTC Form 16 and Mutation Register pages into structured Pydantic objects.
"""

import re
from datetime import datetime, date
from typing import List, Optional, Dict, Any
from bs4 import BeautifulSoup
from apps.api.app.connectors.bhoomi.models import (
    BhoomiRtcParsed,
    BhoomiLocationParams,
    BhoomiSurveyParams,
    BhoomiOwnerRaw,
    BhoomiMutationRaw,
)


class BhoomiParser:

    @staticmethod
    def parse_rtc_html(
        html_content: str,
        location: BhoomiLocationParams,
        survey: BhoomiSurveyParams
    ) -> BhoomiRtcParsed:
        """
        Parses raw Bhoomi RTC Form 16 HTML string into BhoomiRtcParsed object.
        """
        soup = BeautifulSoup(html_content, "lxml")

        # 1. Khata Number & Area Extraction
        khata_no = BhoomiParser._extract_khata_no(soup, html_content)
        total_acres, total_guntas, total_annas = BhoomiParser._extract_total_area(soup, html_content)
        land_class = BhoomiParser._extract_land_classification(soup, html_content)
        tax_amt = BhoomiParser._extract_tax(soup, html_content)

        # 2. Column 9: Owners
        owners = BhoomiParser._extract_col9_owners(soup)

        # 3. Column 11: Liabilities / Remarks
        liabilities = BhoomiParser._extract_col11_liabilities(soup)

        # 4. Column 12: Cultivator / Crops
        cultivators = BhoomiParser._extract_col12_cultivators(soup)

        # 5. Mutation References embedded in HTML
        mutations = BhoomiParser._extract_embedded_mutations(soup, html_content)

        return BhoomiRtcParsed(
            location=location,
            survey=survey,
            khata_number=khata_no,
            tenure_type="Patta",
            total_acres=total_acres,
            total_guntas=total_guntas,
            total_annas=total_annas,
            land_classification=land_class,
            tax_amount=tax_amt,
            owners_col9=owners,
            liabilities_col11=liabilities,
            cultivators_col12=cultivators,
            mutations=mutations,
            source_url="https://landrecords.karnataka.gov.in/service2/RTC_GSC.aspx",
            retrieved_at=datetime.utcnow(),
            raw_html=html_content
        )

    @staticmethod
    def parse_mutation_html(html_content: str) -> List[BhoomiMutationRaw]:
        """
        Parses Bhoomi Mutation Register (MR) HTML table extract.
        """
        soup = BeautifulSoup(html_content, "lxml")
        mutations: List[BhoomiMutationRaw] = []

        tables = soup.find_all("table")
        for table in tables:
            rows = table.find_all("tr")
            for row in rows:
                cols = [td.get_text(strip=True) for td in row.find_all(["td", "th"])]
                if len(cols) >= 3:
                    # Look for MR number pattern e.g. MR 12/2004-05 or ಎಂ.ಆರ್ 12/2004
                    match = re.search(r'(MR\s*[\d/A-Za-z-]+|ಎಂ\.ಆರ್\s*[\d/A-Za-z-]+)', cols[0], re.IGNORECASE)
                    if match:
                        mr_num = match.group(1)
                        m_type = cols[1] if len(cols) > 1 else "INHERITANCE"
                        desc = cols[2] if len(cols) > 2 else ""
                        
                        mutations.append(
                            BhoomiMutationRaw(
                                mr_number=mr_num,
                                mutation_type=BhoomiParser._map_mutation_type(m_type),
                                description_kn=desc,
                                approval_status="APPROVED"
                            )
                        )

        return mutations

    @staticmethod
    def _extract_khata_no(soup: BeautifulSoup, text: str) -> Optional[str]:
        # Search for Khata No pattern in tables or text
        match = re.search(r'(?:Khata|ಖಾತೆ|ಖಾತಾ)\s*(?:No|ಸಂಖ್ಯೆ)?[\s:]*([A-Za-z0-9/-]+)', text, re.IGNORECASE)
        if match:
            return match.group(1)
        return None

    @staticmethod
    def _extract_total_area(soup: BeautifulSoup, text: str):
        # Look for Acres-Guntas pattern e.g. "2-14-00" or "2 Acres 14 Guntas"
        acres, guntas, annas = 0, 0.0, 0.0
        match = re.search(r'(\d+)\s*[-:\s]\s*(\d+(?:\.\d+)?)\s*[-:\s]\s*(\d+(?:\.\d+)?)', text)
        if match:
            try:
                acres = int(match.group(1))
                guntas = float(match.group(2))
                annas = float(match.group(3))
            except ValueError:
                pass
        else:
            # Try single Acres/Guntas extraction
            m_a = re.search(r'(\d+)\s*(?:Acres|ಎಕರೆ)', text, re.IGNORECASE)
            m_g = re.search(r'(\d+(?:\.\d+)?)\s*(?:Guntas|ಗುಂಟೆ)', text, re.IGNORECASE)
            if m_a:
                acres = int(m_a.group(1))
            if m_g:
                guntas = float(m_g.group(1))

        return acres, guntas, annas

    @staticmethod
    def _extract_land_classification(soup: BeautifulSoup, text: str) -> str:
        if "Kushki" in text or "ಖುಷ್ಕಿ" in text or "Dry" in text:
            return "DRY"
        elif "Tari" in text or "ತರಿ" in text or "Wet" in text:
            return "WET"
        elif "Bagayat" in text or "ಬಾಗಾಯ್ತು" in text or "Garden" in text:
            return "GARDEN"
        return "DRY"

    @staticmethod
    def _extract_tax(soup: BeautifulSoup, text: str) -> float:
        match = re.search(r'(?:Tax|ಆಕಾರ|Assessment)[\s:]*Rs\.?\s*(\d+(?:\.\d+)?)', text, re.IGNORECASE)
        if match:
            try:
                return float(match.group(1))
            except ValueError:
                pass
        return 0.0

    @staticmethod
    def _extract_col9_owners(soup: BeautifulSoup) -> List[BhoomiOwnerRaw]:
        owners: List[BhoomiOwnerRaw] = []
        # Column 9 usually appears in specific cell/table ID or header matching 'ಹಕ್ಕುsubset/ಮಾಲಿಕರು'
        col9_cells = soup.find_all(text=re.compile(r'(?:Hakkudaararu|ಮಾಲಿಕರು|ಖಾತೆದಾರರು|Owner)', re.IGNORECASE))
        
        for cell in col9_cells:
            parent_td = cell.find_parent(["td", "th"])
            if parent_td:
                parent_tr = parent_td.find_parent("tr")
                if parent_tr:
                    next_trs = parent_tr.find_next_siblings("tr")
                    for tr in next_trs:
                        tds = tr.find_all("td")
                        if len(tds) >= 2:
                            name_text = tds[0].get_text(strip=True)
                            area_text = tds[1].get_text(strip=True) if len(tds) > 1 else "0-0-0"
                            
                            if name_text and len(name_text) > 2 and not name_text.startswith("Col"):
                                a, g, an = BhoomiParser._extract_total_area(soup, area_text)
                                owners.append(
                                    BhoomiOwnerRaw(
                                        raw_name_kn=name_text,
                                        extent_acres=a,
                                        extent_guntas=g,
                                        extent_annas=an
                                    )
                                )

        if not owners:
            # Fallback regex search for owner block
            matches = re.findall(r'(\d+[\.\)]\s*[\u0C80-\u0CFF\s]+)', soup.get_text())
            for m in matches[:5]:
                clean_name = m.strip()
                if len(clean_name) > 3:
                    owners.append(BhoomiOwnerRaw(raw_name_kn=clean_name))

        return owners

    @staticmethod
    def _extract_col11_liabilities(soup: BeautifulSoup) -> Optional[str]:
        col11_cells = soup.find_all(text=re.compile(r'(?:Encumbrance|ಋಣಬಾಧ್ಯತೆ|ಇತರೆ\s*ಹಕ್ಕುಗಳು)', re.IGNORECASE))
        for cell in col11_cells:
            parent = cell.find_parent(["td", "div", "tr"])
            if parent:
                txt = parent.get_text(strip=True)
                if len(txt) > 10:
                    return txt
        return None

    @staticmethod
    def _extract_col12_cultivators(soup: BeautifulSoup) -> Optional[str]:
        col12_cells = soup.find_all(text=re.compile(r'(?:Cultivator|ಅನುಭೋಗದಾರರು|ಬೆಳೆ\s*ವಿವರ)', re.IGNORECASE))
        for cell in col12_cells:
            parent = cell.find_parent(["td", "div", "tr"])
            if parent:
                txt = parent.get_text(strip=True)
                if len(txt) > 10:
                    return txt
        return None

    @staticmethod
    def _extract_embedded_mutations(soup: BeautifulSoup, text: str) -> List[BhoomiMutationRaw]:
        mutations: List[BhoomiMutationRaw] = []
        matches = re.findall(r'(MR\s*[\d/A-Za-z-]+|ಎಂ\.ಆರ್\s*[\d/A-Za-z-]+)', text, re.IGNORECASE)
        for m in set(matches):
            mutations.append(
                BhoomiMutationRaw(
                    mr_number=m,
                    mutation_type="INHERITANCE",
                    approval_status="APPROVED"
                )
            )
        return mutations

    @staticmethod
    def _map_mutation_type(raw_type: str) -> str:
        raw_type_lower = raw_type.lower()
        if "varse" in raw_type_lower or "inheritance" in raw_type_lower or "ವಾರಸು" in raw_type:
            return "INHERITANCE"
        elif "vibhag" in raw_type_lower or "partition" in raw_type_lower or "ವಿಭಾಗ" in raw_type:
            return "PARTITION"
        elif "kraya" in raw_type_lower or "sale" in raw_type_lower or "ಕ್ರಯ" in raw_type:
            return "SALE"
        elif "dána" in raw_type_lower or "gift" in raw_type_lower or "ದಾನ" in raw_type:
            return "GIFT"
        elif "podi" in raw_type_lower or "ಫೋಡಿ" in raw_type:
            return "PODI_SPLIT"
        return "INHERITANCE"
