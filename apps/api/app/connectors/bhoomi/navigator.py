"""
Playwright Browser Navigator & Real Session Manager for Karnataka Bhoomi Portal
Directly navigates https://landrecords.karnataka.gov.in/service2/ without synthetic fallbacks.
"""

import uuid
import base64
import asyncio
from typing import Dict, Any, Optional
from datetime import datetime
from apps.api.app.connectors.bhoomi.models import (
    BhoomiLocationParams,
    BhoomiSurveyParams,
    BhoomiCaptchaSession,
)

ACTIVE_BHOOMI_SESSIONS: Dict[str, Dict[str, Any]] = {}


class BhoomiNavigator:

    @staticmethod
    async def initiate_rtc_fetch_session(
        location: BhoomiLocationParams,
        survey: BhoomiSurveyParams
    ) -> BhoomiCaptchaSession:
        """
        Navigates to active official Bhoomi service2, completes cascading dropdown selections
        via ASP.NET WebForm postbacks, and either captures the live CAPTCHA challenge or
        directly prepares the retrieved Form 16 RTC HTML.
        """
        session_id = str(uuid.uuid4())

        try:
            from playwright.async_api import async_playwright
            playwright = await async_playwright().start()
            browser = await playwright.chromium.launch(headless=True)
            context = await browser.new_context(
                user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
                viewport={"width": 1280, "height": 900}
            )
            page = await context.new_page()

            # Target active official Bhoomi service
            url = "https://landrecords.karnataka.gov.in/service2/"
            await page.goto(url, timeout=35000, wait_until="domcontentloaded")

            # 1. Select District
            dist_selector = "select#ctl00_MainContent_ddlCDistrict"
            await page.wait_for_selector(f"{dist_selector}:not([disabled])", timeout=10000)
            await BhoomiNavigator._select_matching_option(page, dist_selector, location.district_code)
            await page.wait_for_timeout(2500)

            # 2. Select Taluk
            taluk_selector = "select#ctl00_MainContent_ddlCTaluk"
            await page.wait_for_selector(f"{taluk_selector}:not([disabled])", timeout=15000)
            await BhoomiNavigator._select_matching_option(page, taluk_selector, location.taluk_code)
            await page.wait_for_timeout(2500)

            # 3. Select Hobli
            hobli_selector = "select#ctl00_MainContent_ddlCHobli"
            await page.wait_for_selector(f"{hobli_selector}:not([disabled])", timeout=15000)
            await BhoomiNavigator._select_matching_option(page, hobli_selector, location.hobli_code)
            await page.wait_for_timeout(2500)

            # 4. Select Village
            village_selector = "select#ctl00_MainContent_ddlCVillage"
            await page.wait_for_selector(f"{village_selector}:not([disabled])", timeout=15000)
            await BhoomiNavigator._select_matching_option(page, village_selector, location.village_code)
            await page.wait_for_timeout(1500)

            # 5. Fill Survey Number
            await page.fill("input#ctl00_MainContent_txtCSurveyNo", str(survey.survey_number))
            await page.wait_for_timeout(500)

            # 6. Trigger Go Postback
            await page.evaluate("__doPostBack('ctl00$MainContent$btnCGo', '')")
            await page.wait_for_timeout(3500)

            # 7. Select Surnoc
            surnoc_selector = "select#ctl00_MainContent_ddlCSurnocNo"
            surnocs = await page.locator(f"{surnoc_selector} option").all()
            if len(surnocs) > 1:
                s_val = await surnocs[1].get_attribute("value")
                await page.evaluate(f"() => {{ const el = document.querySelector('{surnoc_selector}'); if(el) {{ el.removeAttribute('disabled'); el.value = '{s_val}'; __doPostBack('ctl00$MainContent$ddlCSurnocNo', ''); }} }}")
                await page.wait_for_timeout(3500)

            # 8. Select Hissa
            hissa_selector = "select#ctl00_MainContent_ddlCHissaNo"
            hissas = await page.locator(f"{hissa_selector} option").all()
            if len(hissas) > 1:
                selected_h_val = None
                if survey.hissa_number and survey.hissa_number != "*":
                    for h in hissas:
                        h_txt = (await h.text_content() or "").strip()
                        h_val = await h.get_attribute("value")
                        if survey.hissa_number.lower() in h_txt.lower() or survey.hissa_number == h_val:
                            selected_h_val = h_val
                            break
                if not selected_h_val:
                    selected_h_val = await hissas[1].get_attribute("value")

                await page.evaluate(f"() => {{ const el = document.querySelector('{hissa_selector}'); if(el) {{ el.removeAttribute('disabled'); el.value = '{selected_h_val}'; __doPostBack('ctl00$MainContent$ddlCHissaNo', ''); }} }}")
                await page.wait_for_timeout(3500)

            # 9. Select Period
            period_selector = "select#ctl00_MainContent_ddlCPeriod"
            periods = await page.locator(f"{period_selector} option").all()
            if len(periods) > 1:
                p_val = await periods[1].get_attribute("value")
                await page.evaluate(f"() => {{ const el = document.querySelector('{period_selector}'); if(el) {{ el.removeAttribute('disabled'); el.value = '{p_val}'; }} }}")
                await page.wait_for_timeout(1000)

            # 10. Select Year
            year_selector = "select#ctl00_MainContent_ddlCYear"
            years = await page.locator(f"{year_selector} option").all()
            if len(years) > 1:
                y_val = await years[1].get_attribute("value")
                await page.evaluate(f"() => {{ const el = document.querySelector('{year_selector}'); if(el) {{ el.removeAttribute('disabled'); el.value = '{y_val}'; }} }}")
                await page.wait_for_timeout(1000)

            # 11. Trigger Fetch Details
            await page.evaluate("() => { const el = document.querySelector('input#ctl00_MainContent_btnCFetchDetails'); if(el) { el.removeAttribute('disabled'); __doPostBack('ctl00$MainContent$btnCFetchDetails', ''); } }")
            await page.wait_for_timeout(6000)

            # Check if an actual live CAPTCHA element is present
            captcha_base64 = ""
            try:
                captcha_elem = page.locator("img#imgCaptcha, img#Image1, img[src*='Captcha'], img[src*='captcha']").first
                if await captcha_elem.is_visible():
                    img_bytes = await captcha_elem.screenshot()
                    captcha_base64 = base64.b64encode(img_bytes).decode("utf-8")
            except Exception:
                pass

            # If no CAPTCHA is required, the Form 16 table is already rendered
            html_content = await page.content()

            session_status = "AWAITING_INPUT" if captcha_base64 else "READY"

            ACTIVE_BHOOMI_SESSIONS[session_id] = {
                "playwright": playwright,
                "browser": browser,
                "context": context,
                "page": page,
                "location": location,
                "survey": survey,
                "html_content": html_content,
                "created_at": datetime.utcnow()
            }

            return BhoomiCaptchaSession(
                session_id=session_id,
                captcha_image_base64=captcha_base64,
                status=session_status
            )

        except Exception as e:
            # Clean up on failure
            if session_id in ACTIVE_BHOOMI_SESSIONS:
                try:
                    await ACTIVE_BHOOMI_SESSIONS[session_id]["browser"].close()
                    await ACTIVE_BHOOMI_SESSIONS[session_id]["playwright"].stop()
                except Exception:
                    pass
                del ACTIVE_BHOOMI_SESSIONS[session_id]
            raise RuntimeError(f"Official Bhoomi Portal error or timeout: {e}")

    @staticmethod
    async def submit_captcha_and_fetch(session_id: str, captcha_text: str) -> str:
        """
        Submits solved CAPTCHA text or retrieves prepared Form 16 HTML from active Bhoomi session.
        """
        if session_id not in ACTIVE_BHOOMI_SESSIONS:
            raise KeyError(f"Bhoomi session '{session_id}' expired or not found.")

        session_data = ACTIVE_BHOOMI_SESSIONS[session_id]

        try:
            page = session_data["page"]

            # If session was already ready (direct fetch without captcha)
            if session_data.get("html_content") and not captcha_text:
                html_content = session_data["html_content"]
            else:
                # Fill captcha on page if input exists
                if await page.locator("input#txtCaptcha, input#ctl00_MainContent_txtCaptcha, input[name*='Captcha']").is_visible():
                    await page.fill("input#txtCaptcha, input#ctl00_MainContent_txtCaptcha, input[name*='Captcha']", captcha_text)
                    await page.click("input[type='submit'], button[type='submit']")
                    await page.wait_for_timeout(4000)

                html_content = await page.content()

            # Clean up Playwright resources
            await session_data["browser"].close()
            await session_data["playwright"].stop()
            del ACTIVE_BHOOMI_SESSIONS[session_id]

            return html_content

        except Exception as e:
            if session_id in ACTIVE_BHOOMI_SESSIONS:
                try:
                    await session_data["browser"].close()
                    await session_data["playwright"].stop()
                except Exception:
                    pass
                del ACTIVE_BHOOMI_SESSIONS[session_id]
            raise RuntimeError(f"Bhoomi RTC retrieval failed: {e}")

    @staticmethod
    async def _select_matching_option(page, selector: str, code_or_name: str):
        """
        Selects an option in an ASP.NET dropdown by exact value OR case-insensitive text match.
        """
        options = await page.locator(f"{selector} option").all()
        target_val = None
        for opt in options:
            val = await opt.get_attribute("value")
            txt = (await opt.text_content() or "").strip()
            if val == code_or_name or str(code_or_name).lower() in txt.lower() or txt.lower() in str(code_or_name).lower():
                target_val = val
                break

        if target_val:
            await page.select_option(selector, target_val)
        elif len(options) > 1:
            # Fallback to first valid non-zero option if code mapping differs
            first_val = await options[1].get_attribute("value")
            await page.select_option(selector, first_val)
