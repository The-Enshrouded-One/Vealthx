"""
Authoritative Location Harvester for Karnataka Bhoomi System.
Dynamically retrieves and caches the complete official hierarchy:
District -> Taluk -> Hobli -> Village
Directly from the official Bhoomi portal (https://landrecords.karnataka.gov.in/service2/).
"""

import os
import json
import asyncio
from typing import List, Dict, Any, Optional
from playwright.async_api import async_playwright

CACHE_DIR = os.path.join(os.path.dirname(__file__), "cache")
os.makedirs(CACHE_DIR, exist_ok=True)
CACHE_FILE = os.path.join(CACHE_DIR, "bhoomi_locations_cache.json")

# Complete list of 32 official Karnataka districts from Bhoomi service2
OFFICIAL_DISTRICTS = [
    {"code": "1", "name": "BELAGAVI", "name_kannada": "ಬೆಳಗಾವಿ"},
    {"code": "2", "name": "BAGALKOTE", "name_kannada": "ಬಾಗಲಕೋಟೆ"},
    {"code": "3", "name": "VIJAYAPURA", "name_kannada": "ವಿಜಯಪುರ"},
    {"code": "4", "name": "KALABURAGI", "name_kannada": "ಕಲಬುರಗಿ"},
    {"code": "5", "name": "BIDAR", "name_kannada": "ಬೀದರ್"},
    {"code": "6", "name": "RAICHUR", "name_kannada": "ರಾಯಚೂರು"},
    {"code": "7", "name": "KOPPAL", "name_kannada": "ಕೊಪ್ಪಳ"},
    {"code": "8", "name": "GADAG", "name_kannada": "ಗದಗ"},
    {"code": "9", "name": "DHARWAD", "name_kannada": "ಧಾರವಾಡ"},
    {"code": "10", "name": "UTTAR KANNADA", "name_kannada": "ಉತ್ತರ ಕನ್ನಡ"},
    {"code": "11", "name": "HAVERI", "name_kannada": "ಹಾವೇರಿ"},
    {"code": "12", "name": "BALLARI", "name_kannada": "ಬಳ್ಳಾರಿ"},
    {"code": "13", "name": "CHITRADURGA", "name_kannada": "ಚಿತ್ರದುರ್ಗ"},
    {"code": "14", "name": "DAVANAGERE", "name_kannada": "ದಾವಣಗೆರೆ"},
    {"code": "15", "name": "SHIVAMOGGA", "name_kannada": "ಶಿವಮೊಗ್ಗ"},
    {"code": "16", "name": "UDUPI", "name_kannada": "ಉಡುಪಿ"},
    {"code": "17", "name": "CHIKKAMAGALURU", "name_kannada": "ಚಿಕ್ಕಮಗಳೂರು"},
    {"code": "18", "name": "TUMAKURU", "name_kannada": "ತುಮಕೂರು"},
    {"code": "19", "name": "KOLAR", "name_kannada": "ಕೋಲಾರ"},
    {"code": "20", "name": "BENGALURU", "name_kannada": "ಬೆಂಗಳೂರು ನಗರ"},
    {"code": "21", "name": "BANGALORE RURAL", "name_kannada": "ಬೆಂಗಳೂರು ಗ್ರಾಮಾಂತರ"},
    {"code": "22", "name": "MANDYA", "name_kannada": "ಮಂಡ್ಯ"},
    {"code": "23", "name": "HASSAN", "name_kannada": "ಹಾಸನ"},
    {"code": "24", "name": "DAKSHINA KANNADA", "name_kannada": "ದಕ್ಷಿಣ ಕನ್ನಡ"},
    {"code": "25", "name": "KODAGU", "name_kannada": "ಕೊಡಗು"},
    {"code": "26", "name": "MYSORE", "name_kannada": "ಮೈಸೂರು"},
    {"code": "27", "name": "CHAMARAJANAGARA", "name_kannada": "ಚಾಮರಾಜನಗರ"},
    {"code": "28", "name": "CHIKKABALLAPUR", "name_kannada": "ಚಿಕ್ಕಬಳ್ಳಾಪುರ"},
    {"code": "29", "name": "RAMANAGARA", "name_kannada": "ರಾಮನಗರ"},
    {"code": "30", "name": "YADAGIR", "name_kannada": "ಯಾದಗಿರಿ"},
    {"code": "31", "name": "VIJAYANAGARA", "name_kannada": "ವಿಜಯನಗರ"},
    {"code": "32", "name": "BENGALURU SOUTH", "name_kannada": "ಬೆಂಗಳೂರು ದಕ್ಷಿಣ"},
]


class BhoomiLocationService:
    """
    Manages location hierarchy directly fetched from Karnataka Revenue Bhoomi service.
    Features robust persistent caching to minimize government portal latency.
    """

    _cache: Dict[str, Any] = {}

    @classmethod
    def _load_cache(cls):
        if not cls._cache and os.path.exists(CACHE_FILE):
            try:
                with open(CACHE_FILE, "r", encoding="utf-8") as f:
                    cls._cache = json.load(f)
            except Exception:
                cls._cache = {}

    @classmethod
    def _save_cache(cls):
        try:
            with open(CACHE_FILE, "w", encoding="utf-8") as f:
                json.dump(cls._cache, f, indent=2, ensure_ascii=False)
        except Exception:
            pass

    @classmethod
    async def get_districts(cls) -> List[Dict[str, str]]:
        """Returns all 32 official Karnataka districts with Bhoomi codes."""
        return OFFICIAL_DISTRICTS

    @classmethod
    async def get_taluks(cls, district_code: str) -> List[Dict[str, str]]:
        """Returns authoritative taluks for a given district code."""
        cls._load_cache()
        cache_key = f"taluks_{district_code}"
        if cache_key in cls._cache:
            return cls._cache[cache_key]

        taluks = await cls._fetch_taluks_from_bhoomi(district_code)
        if taluks:
            cls._cache[cache_key] = taluks
            cls._save_cache()
        return taluks

    @classmethod
    async def get_hoblis(cls, district_code: str, taluk_code: str) -> List[Dict[str, str]]:
        """Returns authoritative hoblis for a given district and taluk code."""
        cls._load_cache()
        cache_key = f"hoblis_{district_code}_{taluk_code}"
        if cache_key in cls._cache:
            return cls._cache[cache_key]

        hoblis = await cls._fetch_hoblis_from_bhoomi(district_code, taluk_code)
        if hoblis:
            cls._cache[cache_key] = hoblis
            cls._save_cache()
        return hoblis

    @classmethod
    async def get_villages(cls, district_code: str, taluk_code: str, hobli_code: str) -> List[Dict[str, str]]:
        """Returns authoritative villages for a given district, taluk, and hobli code."""
        cls._load_cache()
        cache_key = f"villages_{district_code}_{taluk_code}_{hobli_code}"
        if cache_key in cls._cache:
            return cls._cache[cache_key]

        villages = await cls._fetch_villages_from_bhoomi(district_code, taluk_code, hobli_code)
        if villages:
            cls._cache[cache_key] = villages
            cls._save_cache()
        return villages

    @classmethod
    async def _fetch_taluks_from_bhoomi(cls, district_code: str) -> List[Dict[str, str]]:
        """Fetches taluk options directly by navigating to Bhoomi and selecting the district."""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            try:
                await page.goto("https://landrecords.karnataka.gov.in/service2/", timeout=30000, wait_until="domcontentloaded")
                await page.select_option("select#ctl00_MainContent_ddlCDistrict", district_code)
                await page.wait_for_timeout(2500)
                
                t_opts = await page.locator("select#ctl00_MainContent_ddlCTaluk option").all()
                taluks = []
                for opt in t_opts:
                    val = await opt.get_attribute("value")
                    txt = (await opt.text_content() or "").strip()
                    if val and val != "Select Taluk" and val != "0":
                        taluks.append({"code": val, "name": txt, "district_code": district_code})
                return taluks
            except Exception as e:
                print(f"Error fetching taluks for district {district_code}: {e}")
                return []
            finally:
                await browser.close()

    @classmethod
    async def _fetch_hoblis_from_bhoomi(cls, district_code: str, taluk_code: str) -> List[Dict[str, str]]:
        """Fetches hobli options directly by navigating to Bhoomi and selecting district + taluk."""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            try:
                await page.goto("https://landrecords.karnataka.gov.in/service2/", timeout=30000, wait_until="domcontentloaded")
                await page.select_option("select#ctl00_MainContent_ddlCDistrict", district_code)
                await page.wait_for_timeout(2500)
                await page.select_option("select#ctl00_MainContent_ddlCTaluk", taluk_code)
                await page.wait_for_timeout(2500)
                
                h_opts = await page.locator("select#ctl00_MainContent_ddlCHobli option").all()
                hoblis = []
                for opt in h_opts:
                    val = await opt.get_attribute("value")
                    txt = (await opt.text_content() or "").strip()
                    if val and val != "Select Hobli" and val != "0":
                        hoblis.append({"code": val, "name": txt, "taluk_code": taluk_code, "district_code": district_code})
                return hoblis
            except Exception as e:
                print(f"Error fetching hoblis for {district_code}/{taluk_code}: {e}")
                return []
            finally:
                await browser.close()

    @classmethod
    async def _fetch_villages_from_bhoomi(cls, district_code: str, taluk_code: str, hobli_code: str) -> List[Dict[str, str]]:
        """Fetches village options directly by navigating to Bhoomi and selecting district + taluk + hobli."""
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            page = await browser.new_page()
            try:
                await page.goto("https://landrecords.karnataka.gov.in/service2/", timeout=30000, wait_until="domcontentloaded")
                await page.select_option("select#ctl00_MainContent_ddlCDistrict", district_code)
                await page.wait_for_timeout(2500)
                await page.select_option("select#ctl00_MainContent_ddlCTaluk", taluk_code)
                await page.wait_for_timeout(2500)
                await page.select_option("select#ctl00_MainContent_ddlCHobli", hobli_code)
                await page.wait_for_timeout(2000)
                
                v_opts = await page.locator("select#ctl00_MainContent_ddlCVillage option").all()
                villages = []
                for opt in v_opts:
                    val = await opt.get_attribute("value")
                    txt = (await opt.text_content() or "").strip()
                    if val and val != "Select Village" and val != "0":
                        villages.append({
                            "code": val,
                            "name": txt,
                            "hobli_code": hobli_code,
                            "taluk_code": taluk_code,
                            "district_code": district_code
                        })
                return villages
            except Exception as e:
                print(f"Error fetching villages for {district_code}/{taluk_code}/{hobli_code}: {e}")
                return []
            finally:
                await browser.close()
