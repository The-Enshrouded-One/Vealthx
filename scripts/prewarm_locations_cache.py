import asyncio
from playwright.async_api import async_playwright
import os
import json

CACHE_DIR = "apps/api/app/connectors/bhoomi/cache"
os.makedirs(CACHE_DIR, exist_ok=True)
CACHE_FILE = os.path.join(CACHE_DIR, "bhoomi_locations_cache.json")

async def prewarm_districts_and_taluks():
    print("PRE-WARMING AUTHORITATIVE BHOOMI LOCATION CACHE...", flush=True)
    cache = {}
    if os.path.exists(CACHE_FILE):
        try:
            with open(CACHE_FILE, "r", encoding="utf-8") as f:
                cache = json.load(f)
        except Exception:
            cache = {}
            
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        await page.goto("https://landrecords.karnataka.gov.in/service2/", timeout=35000, wait_until="domcontentloaded")
        
        # 1. Districts
        d_opts = await page.locator("select#ctl00_MainContent_ddlCDistrict option").all()
        districts = []
        for opt in d_opts:
            val = await opt.get_attribute("value")
            txt = (await opt.text_content() or "").strip()
            if val and val != "Select District" and val != "0":
                districts.append({"code": val, "name": txt})
                
        print(f"Discovered {len(districts)} official districts.", flush=True)
        
        # 2. Pre-fetch taluks for each district
        for idx, d in enumerate(districts):
            d_code = d["code"]
            d_name = d["name"]
            cache_key = f"taluks_{d_code}"
            
            if cache_key in cache and len(cache[cache_key]) > 0:
                print(f"[{idx+1}/{len(districts)}] {d_name} ({d_code}) taluks already cached ({len(cache[cache_key])} taluks).", flush=True)
                continue
                
            print(f"[{idx+1}/{len(districts)}] Fetching taluks for {d_name} ({d_code})...", flush=True)
            try:
                await page.select_option("select#ctl00_MainContent_ddlCDistrict", d_code)
                await page.wait_for_timeout(2000)
                t_opts = await page.locator("select#ctl00_MainContent_ddlCTaluk option").all()
                taluks = []
                for t in t_opts:
                    t_val = await t.get_attribute("value")
                    t_txt = (await t.text_content() or "").strip()
                    if t_val and t_val != "Select Taluk" and t_val != "0":
                        taluks.append({"code": t_val, "name": t_txt, "district_code": d_code})
                cache[cache_key] = taluks
                print(f"  -> Found {len(taluks)} taluks for {d_name}.", flush=True)
            except Exception as e:
                print(f"  -> Error for {d_name}: {e}", flush=True)
                
        # Save cache
        with open(CACHE_FILE, "w", encoding="utf-8") as f:
            json.dump(cache, f, indent=2, ensure_ascii=False)
        print(f"Successfully saved {len(cache)} cached location keys to {CACHE_FILE}!", flush=True)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(prewarm_districts_and_taluks())
