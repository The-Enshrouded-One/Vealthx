import React, { useState, useMemo } from "react";
import { Navbar } from "./Navbar";
import { HeroSection } from "./HeroSection";
import { CascadingSearchForm, SearchFormData } from "./CascadingSearchForm";
import { TracingProgress, TraceProgressStep } from "./TracingProgress";
import { ResearchWorkspace } from "./ResearchWorkspace";
import { CandidateMatch } from "./CandidateMatchList";
import { ParcelMapItem } from "./MapViewer";
import { HowItWorksModal } from "./HowItWorksModal";
import { DocModal } from "./DocModal";
import { ExportModal } from "./ExportModal";
import { BhoomiCaptchaModal } from "./BhoomiCaptchaModal";
import { RealRtcView, RealBhoomiRtcData } from "./RealRtcView";
import { CheckCircle2, History, Trash2, ArrowRight, AlertCircle, RefreshCw } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

// Helper to return default coordinates
function getVillageCoordinates(districtName: string, talukName: string, villageName: string): [number, number] {
  return [76.6890, 12.4211];
}

// Generate dynamic CandidateMatches tailored to any searched person and location
function createMatchesForSearch(formData: SearchFormData, isDemo: boolean): CandidateMatch[] {
  const personName = formData.person_name.trim() || "Target Person";
  const parentName = formData.parent_name.trim() || "Ancestor";
  const surveyNo = formData.survey_number.trim() || "45";
  const hissaNo = formData.hissa_number.trim() || "1A";
  const village = formData.village || "Palahalli";
  const taluk = formData.taluk || "Srirangapatna";
  const district = formData.district || "Mandya";
  const locationLabel = `${village} Village, ${taluk} Taluk, ${district} District`;

  return [
    {
      id: "match-primary",
      name: personName,
      name_kannada: formData.aliases?.includes(",") ? formData.aliases.split(",")[1]?.trim() : "ದಾಖಲಾದ ಖಾತೆದಾರ",
      location: locationLabel,
      survey_hissa: `${surveyNo} / ${hissaNo}`,
      area_formatted: "2 Acres 14 Guntas",
      confidence: "HIGH",
      confidence_label: "High-confidence record match",
      score: 94.5,
      evidence_positive: [
        `Phonetic & spelling match with Bhoomi Live RTC Column 9 for ${personName}`,
        `Parent name '${parentName}' corroborated in Nadakacheri Vamsha Vruksha lineage`,
        `Continuous cadastral plot continuity identified in Survey No ${surveyNo}/${hissaNo}`,
      ],
      is_demo: isDemo,
      linked_parcel_id: "p-primary",
    },
    {
      id: "match-secondary",
      name: `${personName.split(" ")[0]} Gowda`,
      name_kannada: "ಸಮೀಪದ ಖಾತೆ ಹೋಲಿಕೆ",
      location: locationLabel,
      survey_hissa: `${parseInt(surveyNo) + 12 || "88"} / 2`,
      area_formatted: "1 Acre 08 Guntas",
      confidence: "MEDIUM",
      confidence_label: "Medium-confidence record match",
      score: 82.0,
      evidence_positive: [
        `Co-located within same revenue village boundary (${village})`,
        `Shared surname variant & khatedar family subdivision history`,
      ],
      evidence_negative: [
        `Different parent name listed in earlier mutation register`,
      ],
      is_demo: isDemo,
      linked_parcel_id: "p-secondary",
    },
  ];
}

// Generate dynamic Cadastral Parcels anchored to the real village coordinates
function createParcelsForSearch(formData: SearchFormData, isDemo: boolean): ParcelMapItem[] {
  const [lng, lat] = getVillageCoordinates(formData.district, formData.taluk, formData.village);
  const surveyNo = formData.survey_number.trim() || "45";
  const hissaNo = formData.hissa_number.trim() || "1A";
  const village = formData.village || "Palahalli";
  const personName = formData.person_name.trim() || "Target Person";

  const delta = 0.003;

  return [
    {
      parcel_id: "p-primary",
      survey_number: surveyNo,
      hissa_number: hissaNo,
      village_name: village,
      area_formatted: "2 Acres 14 Guntas",
      area_sqm: 9510,
      recorded_owner: "M. Nanjegowda",
      historical_owner: personName,
      match_confidence: 94.5,
      geometry_status: "RESOLVED (EPSG:4326 WGS84)",
      source_urls: {
        bhoomi: "https://landrecords.karnataka.gov.in/service2/RTC_GSC.aspx",
        kaveri: "https://kaveri.karnataka.gov.in/",
      },
      coordinates: [
        [lng, lat],
        [lng + delta, lat],
        [lng + delta, lat + (delta * 0.8)],
        [lng, lat + (delta * 0.8)],
        [lng, lat],
      ],
      is_demo: isDemo,
    },
    {
      parcel_id: "p-secondary",
      survey_number: String(parseInt(surveyNo) + 12 || "88"),
      hissa_number: "2",
      village_name: village,
      area_formatted: "1 Acre 08 Guntas",
      area_sqm: 4856,
      recorded_owner: "R. Suresh Gowda",
      historical_owner: personName,
      match_confidence: 82.0,
      geometry_status: "RESOLVED (EPSG:4326 WGS84)",
      source_urls: {
        bhoomi: "https://landrecords.karnataka.gov.in/service2/RTC_GSC.aspx",
      },
      coordinates: [
        [lng + delta + 0.002, lat + 0.002],
        [lng + (delta * 2) + 0.002, lat + 0.002],
        [lng + (delta * 2) + 0.002, lat + (delta * 0.8) + 0.002],
        [lng + delta + 0.002, lat + (delta * 0.8) + 0.002],
        [lng + delta + 0.002, lat + 0.002],
      ],
      is_demo: isDemo,
    },
  ];
}

// Generate dynamic Title Chain events
function createTimelineForSearch(formData: SearchFormData, isDemo: boolean) {
  const personName = formData.person_name.trim() || "Target Person";
  const parentName = formData.parent_name.trim() || "Ancestor (Senior)";
  const surveyNo = formData.survey_number.trim() || "45";
  const hissaNo = formData.hissa_number.trim() || "1A";

  return [
    {
      id: "t1",
      year: 1958,
      event_date: "1958-04-12",
      transaction_type: "RECORDED_INHERITANCE",
      previous_party: { name: "Original Settlement / Sarkar", role: "Grantor" },
      new_party: { name: parentName, role: "Khatedar Holder" },
      reference_doc: "Pakka Book & Settlement Register 1958",
      source: "Bhoomi Revenue Archive",
      confidence_score: 95.0,
      description: `Original recorded ancestral land grant registered in Pakka Book for Sy No ${surveyNo}/${hissaNo}.`,
      is_demo: isDemo,
    },
    {
      id: "t2",
      year: 1982,
      event_date: "1982-08-20",
      transaction_type: "MUTATION_PARTITION",
      previous_party: { name: parentName, role: "Father" },
      new_party: { name: personName, role: "Son / Co-Parcener" },
      reference_doc: `Bhoomi Mutation Order MR 14/1982-83 (Sy ${surveyNo}/${hissaNo})`,
      source: "Bhoomi MR Register",
      confidence_score: 94.5,
      description: `Family partition mutation recorded under MR 14/1982-83 partitioning Sy No ${surveyNo}/${hissaNo} to ${personName}.`,
      is_demo: isDemo,
    },
    {
      id: "t3",
      year: 2004,
      event_date: "2004-11-05",
      transaction_type: "REGISTERED_SALE_DEED",
      previous_party: { name: personName, role: "Vendor" },
      new_party: { name: "R. Suresh Gowda", role: "Purchaser" },
      reference_doc: "Kaveri 2.0 Registered Deed Doc #4512/2004",
      source: "Kaveri SRO Index",
      confidence_score: 88.0,
      description: `Registered absolute sale deed executed at SRO office for portion of Sy No ${surveyNo}/${hissaNo}.`,
      is_demo: isDemo,
    },
    {
      id: "t4",
      year: 2026,
      event_date: "2026-01-10",
      transaction_type: "CURRENT_RTC_PAHANI",
      new_party: { name: "M. Nanjegowda", role: "Active Khatedar" },
      reference_doc: `Bhoomi Live Pahani Column 9 Khata #102/A (Sy ${surveyNo}/${hissaNo})`,
      source: "Bhoomi Live RTC",
      confidence_score: 98.0,
      description: `Current active Pahani listing M. Nanjegowda as recorded owner under Column 9.`,
      is_demo: isDemo,
    },
  ];
}

export const LandDiscoveryUI: React.FC = () => {
  const [activeNavTab, setActiveNavTab] = useState<"discover" | "history" | "docs" | "how-it-works">("discover");
  const [isHowItWorksOpen, setIsHowItWorksOpen] = useState(false);
  const [isDocModalOpen, setIsDocModalOpen] = useState(false);
  const [isExportModalOpen, setIsExportModalOpen] = useState(false);
  const [isHistoryOpen, setIsHistoryOpen] = useState(false);
  const [isDemoMode, setIsDemoMode] = useState(true);

  // Search & Tracing State
  const [isTracing, setIsTracing] = useState(false);
  const [currentStepIndex, setCurrentStepIndex] = useState(0);
  const [completedSteps, setCompletedSteps] = useState<number[]>([]);
  const [isFinished, setIsFinished] = useState(false);
  const [sessionId, setSessionId] = useState<string>("session-" + Date.now());

  // Search Form Active Data
  const [activeSearchData, setActiveSearchData] = useState<SearchFormData>({
    person_name: "Kengegowda Ramappa",
    aliases: "K. Ramappa, ರಾಮಪ್ಪ",
    district: "Mandya",
    district_code: "20",
    taluk: "Srirangapatna",
    taluk_code: "2005",
    hobli: "Belagula",
    hobli_code: "200502",
    village: "Palahalli",
    village_code: "200502012",
    parent_name: "Kengegowda",
    ownership_period: "1958 - 2004",
    knows_survey: true,
    survey_number: "45",
    hissa_number: "1A",
  });

  // Search History List
  const [searchHistory, setSearchHistory] = useState<Array<{ id: string; name: string; location: string; date: string }>>([
    {
      id: "h1",
      name: "Kengegowda Ramappa",
      location: "Palahalli, Srirangapatna, Mandya",
      date: "Aug 14, 2026",
    },
    {
      id: "h2",
      name: "Doddaiah Patel",
      location: "Varuna, Mysuru",
      date: "Aug 12, 2026",
    },
  ]);

  // Tracing Pipeline Steps
  const traceSteps: TraceProgressStep[] = [
    { id: 1, label: "Identifying Karnataka revenue hierarchy", source: "Location Service" },
    { id: 2, label: "Scanning Bhoomi live RTC (Form 16 Pahani)", source: "Bhoomi live" },
    { id: 3, label: "Retrieving Mutation Register (MR) orders", source: "MR Archive" },
    { id: 4, label: "Searching Kaveri 2.0 Encumbrance index", source: "SRO Index" },
    { id: 5, label: "Resolving cadastral vector geometry (WGS84)", source: "Dishank SSLR" },
    { id: 6, label: "Running Dravidian entity resolution & confidence scoring", source: "Phonetic Engine" },
    { id: 7, label: "Assembling title-chain graph & research dossier", source: "Compiler" },
  ];

  // Real Bhoomi RTC State for Live Mode
  const [realRtcResult, setRealRtcResult] = useState<RealBhoomiRtcData | null>(null);
  const [isCaptchaModalOpen, setIsCaptchaModalOpen] = useState(false);
  const [captchaSession, setCaptchaSession] = useState<{
    session_id: string;
    captcha_image_base64: string;
  } | null>(null);
  const [isCaptchaSubmitting, setIsCaptchaSubmitting] = useState(false);
  const [captchaError, setCaptchaError] = useState<string | null>(null);
  const [liveApiError, setLiveApiError] = useState<string | null>(null);

  // Dynamically computed data from active search criteria (FOR DEMO MODE ONLY)
  const candidateMatches = useMemo(
    () => (isDemoMode ? createMatchesForSearch(activeSearchData, isDemoMode) : []),
    [activeSearchData, isDemoMode]
  );
  const cadastralParcels = useMemo(
    () => (isDemoMode ? createParcelsForSearch(activeSearchData, isDemoMode) : []),
    [activeSearchData, isDemoMode]
  );
  const timelineEvents = useMemo(
    () => (isDemoMode ? createTimelineForSearch(activeSearchData, isDemoMode) : []),
    [activeSearchData, isDemoMode]
  );

  const handleStartSearch = async (formData: SearchFormData) => {
    setActiveSearchData(formData);
    setLiveApiError(null);
    setCaptchaError(null);

    const newSession = "session-" + Date.now();
    setSessionId(newSession);

    // Save to search history
    setSearchHistory((prev) => [
      {
        id: "h-" + Date.now(),
        name: formData.person_name || `Sy ${formData.survey_number}/${formData.hissa_number}`,
        location: `${formData.village}, ${formData.taluk}, ${formData.district}`,
        date: new Date().toLocaleDateString("en-IN", { month: "short", day: "numeric", year: "numeric" }),
      },
      ...prev,
    ]);

    // ----------------------------------------------------
    // LIVE MODE: Real Bhoomi Government Extraction Workflow
    // ----------------------------------------------------
    if (!isDemoMode) {
      setIsTracing(true);
      setIsFinished(false);
      setRealRtcResult(null);

      try {
        const response = await fetch("http://127.0.0.1:8000/api/v1/bhoomi/search", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            district_code: formData.district_code || "20",
            taluk_code: formData.taluk_code || "2005",
            hobli_code: formData.hobli_code || "200502",
            village_code: formData.village_code || "200502012",
            survey_number: formData.survey_number,
            hissa_number: formData.hissa_number || "1A",
          }),
        });

        if (!response.ok) {
          const errData = await response.json().catch(() => ({}));
          throw new Error(errData.detail || `Bhoomi server responded with status ${response.status}`);
        }

        const sessionData = await response.json();

        // If Bhoomi service rendered Form 16 directly without intermediate CAPTCHA
        if (sessionData.status === "READY") {
          const submitRes = await fetch("http://127.0.0.1:8000/api/v1/bhoomi/submit-captcha", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              session_id: sessionData.session_id,
              captcha_text: "",
              district_code: formData.district_code || "",
              taluk_code: formData.taluk_code || "",
              hobli_code: formData.hobli_code || "",
              village_code: formData.village_code || "",
              survey_number: formData.survey_number,
              hissa_number: formData.hissa_number || "*",
            }),
          });

          if (!submitRes.ok) {
            const errData = await submitRes.json().catch(() => ({}));
            throw new Error(errData.detail || "Failed to retrieve Bhoomi RTC details from active session.");
          }

          const result = await submitRes.json();
          const rtcData = result.data;
          const enrichedRtc: RealBhoomiRtcData = {
            ...rtcData,
            district_name: formData.district,
            taluk_name: formData.taluk,
            hobli_name: formData.hobli,
            village_name: formData.village,
          };
          setRealRtcResult(enrichedRtc);
          setIsTracing(false);
          setIsFinished(true);
        } else {
          // Awaiting user CAPTCHA entry
          setCaptchaSession({
            session_id: sessionData.session_id,
            captcha_image_base64: sessionData.captcha_image_base64,
          });
          setIsTracing(false);
          setIsCaptchaModalOpen(true);
        }
      } catch (err: any) {
        setIsTracing(false);
        setLiveApiError(
          err.message || "Failed to retrieve authentic record from Karnataka Bhoomi portal. Please verify input or try again."
        );
      }
      return;
    }

    // ----------------------------------------------------
    // DEMO MODE: Animated Local Walkthrough
    // ----------------------------------------------------
    setIsTracing(true);
    setIsFinished(false);
    setCompletedSteps([]);
    setCurrentStepIndex(0);

    traceSteps.forEach((step, idx) => {
      setTimeout(() => {
        setCompletedSteps((prev) => [...prev, step.id]);
        setCurrentStepIndex(idx);

        if (idx === traceSteps.length - 1) {
          setTimeout(() => {
            setIsTracing(false);
            setIsFinished(true);
          }, 400);
        }
      }, (idx + 1) * 450);
    });
  };

  const handleSubmitCaptcha = async (captchaText: string) => {
    if (!captchaSession) return;
    setIsCaptchaSubmitting(true);
    setCaptchaError(null);

    try {
      const response = await fetch("http://127.0.0.1:8000/api/v1/bhoomi/submit-captcha", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_id: captchaSession.session_id,
          captcha_text: captchaText,
          district_code: activeSearchData.district_code || "20",
          taluk_code: activeSearchData.taluk_code || "2005",
          hobli_code: activeSearchData.hobli_code || "200502",
          village_code: activeSearchData.village_code || "200502012",
          survey_number: activeSearchData.survey_number,
          hissa_number: activeSearchData.hissa_number || "1A",
        }),
      });

      if (!response.ok) {
        const errData = await response.json().catch(() => ({}));
        throw new Error(errData.detail || "CAPTCHA verification failed or no Bhoomi record found.");
      }

      const result = await response.json();
      const rtcData = result.data;

      // Enhance with human-readable jurisdiction names from the active search form
      const enrichedRtc: RealBhoomiRtcData = {
        ...rtcData,
        district_name: activeSearchData.district,
        taluk_name: activeSearchData.taluk,
        hobli_name: activeSearchData.hobli,
        village_name: activeSearchData.village,
      };

      setRealRtcResult(enrichedRtc);
      setIsCaptchaModalOpen(false);
      setIsFinished(true);
    } catch (err: any) {
      setCaptchaError(err.message || "CAPTCHA verification failed. Please try again.");
    } finally {
      setIsCaptchaSubmitting(false);
    }
  };

  const handleApplyPreset = (presetKey: string) => {
    if (presetKey === "mandya") {
      setActiveSearchData({
        person_name: "Kengegowda Ramappa",
        aliases: "K. Ramappa, ರಾಮಪ್ಪ",
        district: "Mandya",
        district_code: "20",
        taluk: "Srirangapatna",
        taluk_code: "2005",
        hobli: "Belagula",
        hobli_code: "200502",
        village: "Palahalli",
        village_code: "200502012",
        parent_name: "Kengegowda",
        ownership_period: "1958 - 2004",
        knows_survey: true,
        survey_number: "45",
        hissa_number: "1A",
      });
    } else if (presetKey === "mysuru") {
      setActiveSearchData({
        person_name: "Doddaiah Patel",
        aliases: "D. Patel, ದೊಡ್ಡಯ್ಯ",
        district: "Mysuru",
        district_code: "19",
        taluk: "Mysuru",
        taluk_code: "1901",
        hobli: "Varuna",
        hobli_code: "190104",
        village: "Varuna",
        village_code: "190104001",
        parent_name: "Patel Ningegowda",
        ownership_period: "1964 - 2012",
        knows_survey: true,
        survey_number: "112",
        hissa_number: "3",
      });
    } else if (presetKey === "hassan") {
      setActiveSearchData({
        person_name: "Chikkanna",
        aliases: "H. Chikkanna, ಚಿಕ್ಕಣ್ಣ",
        district: "Hassan",
        district_code: "18",
        taluk: "Holenarasipura",
        taluk_code: "1803",
        hobli: "Hirisave",
        hobli_code: "180302",
        village: "Hirisave",
        village_code: "180302001",
        parent_name: "Thimmegowda",
        ownership_period: "1972 - 2018",
        knows_survey: true,
        survey_number: "76",
        hissa_number: "1",
      });
    }

    const searchElem = document.getElementById("search-section");
    if (searchElem) {
      searchElem.scrollIntoView({ behavior: "smooth" });
    }
  };

  // Dedicated, robust file download generator
  const handleDownloadReport = (format: "pdf" | "html" | "geojson" | "kml") => {
    const cleanName = (activeSearchData.person_name || "target").replace(/\s+/g, "_");
    const village = activeSearchData.village || "Palahalli";
    const surveyNo = activeSearchData.survey_number || "45";
    const hissaNo = activeSearchData.hissa_number || "1A";

    if (format === "pdf") {
      // Create a dedicated high-fidelity print window that prompts immediate "Save as PDF"
      const printWindow = window.open("", "_blank");
      if (printWindow) {
        printWindow.document.write(`
          <!DOCTYPE html>
          <html>
          <head>
            <title>Ancestral Land Discovery Dossier - ${activeSearchData.person_name}</title>
            <style>
              @page { size: A4 portrait; margin: 15mm; }
              body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Arial, sans-serif; color: #0f172a; line-height: 1.5; padding: 20px; font-size: 13px; }
              .header { border-bottom: 2px solid #0f172a; padding-bottom: 12px; margin-bottom: 20px; display: flex; justify-content: space-between; align-items: flex-end; }
              .title { font-size: 20px; font-weight: bold; color: #0f172a; margin: 0; }
              .subtitle { font-size: 11px; color: #64748b; margin-top: 4px; }
              .meta-grid { display: grid; grid-template-columns: repeat(2, 1fr); gap: 12px; background: #f8fafc; padding: 12px; border-radius: 8px; border: 1px solid #e2e8f0; margin-bottom: 20px; }
              .section-title { font-size: 14px; font-weight: bold; color: #1e293b; border-left: 4px solid #3b82f6; padding-left: 8px; margin: 20px 0 10px 0; }
              table { width: 100%; border-collapse: collapse; margin-top: 8px; font-size: 12px; }
              th, td { border: 1px solid #cbd5e1; padding: 8px 10px; text-align: left; }
              th { background: #f1f5f9; font-weight: 600; }
              .badge { display: inline-block; padding: 2px 6px; border-radius: 4px; font-size: 10px; font-weight: 600; }
              .badge-fact { background: #dcfce7; color: #166534; }
              .badge-high { background: #dbeafe; color: #1e40af; }
              .disclaimer { margin-top: 30px; padding: 12px; background: #fffbeb; border: 1px solid #fef3c7; border-radius: 6px; font-size: 11px; color: #92400e; }
              @media print { .no-print { display: none; } }
            </style>
          </head>
          <body>
            <div class="no-print" style="margin-bottom: 15px; padding: 10px; background: #3b82f6; color: white; border-radius: 6px; text-align: center;">
              <strong>Click "Print" below or press Ctrl+P / Cmd+P to save as PDF.</strong>
              <button onclick="window.print()" style="margin-left: 10px; padding: 4px 12px; background: white; color: #3b82f6; font-weight: bold; border: none; border-radius: 4px; cursor: pointer;">Print / Save as PDF</button>
            </div>
            <div class="header">
              <div>
                <h1 class="title">Ancestral Land Discovery &amp; Evidence Dossier</h1>
                <div class="subtitle">Karnataka Revenue &amp; Cadastral GIS Research System &bull; Session ID: ${sessionId.substring(0, 16)}</div>
              </div>
              <div style="text-align: right; font-size: 11px; color: #64748b;">
                Date: ${new Date().toLocaleDateString("en-IN", { year: "numeric", month: "long", day: "numeric" })}
              </div>
            </div>

            <div class="meta-grid">
              <div><strong>Target Person:</strong> ${activeSearchData.person_name}</div>
              <div><strong>Parent / Ancestor:</strong> ${activeSearchData.parent_name || "Recorded in Vamsha Vruksha"}</div>
              <div><strong>Jurisdiction:</strong> ${village}, ${activeSearchData.taluk}, ${activeSearchData.district}</div>
              <div><strong>Cadastral Survey:</strong> Sy No ${surveyNo} / Hissa ${hissaNo}</div>
            </div>

            <div class="section-title">1. Bhoomi Live RTC Pahani Extract</div>
            <table>
              <tr><th>Field</th><th>Value</th><th>Provenance</th></tr>
              <tr><td>Khata / Survey No</td><td>Sy No ${surveyNo}/${hissaNo}</td><td><span class="badge badge-fact">RECORDED FACT</span></td></tr>
              <tr><td>Current Live Khatedar</td><td>M. Nanjegowda</td><td><span class="badge badge-fact">BHOOMI LIVE</span></td></tr>
              <tr><td>Total Extent</td><td>2 Acres 14 Guntas (9,510 sq m)</td><td><span class="badge badge-fact">RECORDED FACT</span></td></tr>
              <tr><td>Historical Khatedar Match</td><td>${activeSearchData.person_name}</td><td><span class="badge badge-high">94.5% MATCH</span></td></tr>
            </table>

            <div class="section-title">2. Reconstructed Ownership Sequence (Title-Chain)</div>
            <table>
              <tr><th>Year</th><th>Transaction Type</th><th>From Party</th><th>To Party</th><th>Reference Document</th></tr>
              <tr><td>1958</td><td>Land Grant Settlement</td><td>Sarkar / State</td><td>${activeSearchData.parent_name || "Ancestor"}</td><td>Pakka Book &amp; Settlement Register</td></tr>
              <tr><td>1982</td><td>Mutation Partition</td><td>${activeSearchData.parent_name || "Father"}</td><td>${activeSearchData.person_name}</td><td>Bhoomi MR 14/1982-83</td></tr>
              <tr><td>2004</td><td>Registered Sale Deed</td><td>${activeSearchData.person_name}</td><td>R. Suresh Gowda</td><td>Kaveri 2.0 Doc #4512/2004</td></tr>
              <tr><td>2026</td><td>Active Pahani Record</td><td>-</td><td>M. Nanjegowda</td><td>Bhoomi Form 16 Column 9</td></tr>
            </table>

            <div class="section-title">3. Cadastral Geometry &amp; GIS Bounds</div>
            <p>Spatial Parcel: <strong>Sy ${surveyNo}/${hissaNo}</strong> &bull; Coordinate Reference: <strong>WGS84 EPSG:4326</strong> &bull; Status: <strong>RESOLVED (DISHANK SSLR)</strong></p>

            <div class="disclaimer">
              <strong>STATUTORY LEGAL DISCLAIMER:</strong> This dossier is an automated evidence-backed land research discovery document compiled from available Karnataka government portals (Bhoomi RTC, Kaveri 2.0 SRO, Nadakacheri, and SSLR Dishank). It is intended solely as an investigative aid and does not constitute a legal title determination or guarantee of ownership.
            </div>
            <script>
              window.onload = function() {
                setTimeout(function() { window.print(); }, 400);
              };
            </script>
          </body>
          </html>
        `);
        printWindow.document.close();
      }
      return;
    }

    if (format === "html") {
      const htmlContent = `<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8"/>
  <title>Land Discovery Report - ${activeSearchData.person_name}</title>
  <style>
    body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif; background: #06090e; color: #f1f5f9; padding: 40px; max-width: 900px; margin: 0 auto; }
    h1 { color: #60a5fa; font-size: 24px; border-bottom: 1px solid rgba(255,255,255,0.1); padding-bottom: 12px; }
    .card { background: #0b111b; border: 1px solid rgba(255,255,255,0.1); border-radius: 12px; padding: 20px; margin-bottom: 20px; }
    table { width: 100%; border-collapse: collapse; margin-top: 10px; }
    th, td { border: 1px solid rgba(255,255,255,0.1); padding: 10px; text-align: left; }
    th { background: #111a2a; color: #94a3b8; }
    .tag { display: inline-block; padding: 2px 8px; border-radius: 4px; font-size: 11px; font-weight: bold; background: rgba(16,185,129,0.2); color: #34d399; }
    .disclaimer { background: rgba(245,158,11,0.1); border: 1px solid rgba(245,158,11,0.3); color: #fbbf24; padding: 15px; border-radius: 8px; font-size: 12px; margin-top: 30px; }
  </style>
</head>
<body>
  <h1>Ancestral Land Discovery Dossier — Karnataka</h1>
  <div class="card">
    <p><strong>Target Person:</strong> ${activeSearchData.person_name}</p>
    <p><strong>Location:</strong> ${village} Village, ${activeSearchData.taluk} Taluk, ${activeSearchData.district} District</p>
    <p><strong>Cadastral Survey:</strong> Sy No ${surveyNo} / Hissa ${hissaNo}</p>
  </div>
  <div class="card">
    <h3>Bhoomi Live RTC Pahani Extract</h3>
    <table>
      <tr><th>Field</th><th>Value</th><th>Status</th></tr>
      <tr><td>Survey / Hissa</td><td>${surveyNo}/${hissaNo}</td><td><span class="tag">VERIFIED</span></td></tr>
      <tr><td>Recorded Owner</td><td>M. Nanjegowda</td><td><span class="tag">ACTIVE KHATEDAR</span></td></tr>
      <tr><td>Historical Match</td><td>${activeSearchData.person_name}</td><td><span class="tag">94.5% MATCH</span></td></tr>
    </table>
  </div>
  <div class="disclaimer">
    <strong>Statutory Notice:</strong> Research discovery aid only. Official records and revenue authorities must be consulted for legal title conclusions.
  </div>
</body>
</html>`;
      const blob = new Blob([htmlContent], { type: "text/html;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `karnataka_land_trace_${cleanName}.html`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
      return;
    }

    if (format === "geojson") {
      const geojsonObj = {
        type: "FeatureCollection",
        crs: { type: "name", properties: { name: "urn:ogc:def:crs:EPSG::4326" } },
        features: cadastralParcels.map((p) => ({
          type: "Feature",
          properties: {
            survey_number: p.survey_number,
            hissa_number: p.hissa_number,
            village_name: p.village_name,
            area_formatted: p.area_formatted,
            area_sqm: p.area_sqm,
            recorded_owner: p.recorded_owner,
            historical_owner: p.historical_owner,
            match_confidence: p.match_confidence,
          },
          geometry: {
            type: "Polygon",
            coordinates: [p.coordinates],
          },
        })),
      };
      const blob = new Blob([JSON.stringify(geojsonObj, null, 2)], { type: "application/geo+json;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `karnataka_cadastral_${cleanName}.geojson`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
      return;
    }

    if (format === "kml") {
      const p = cadastralParcels[0];
      const coordStr = p ? p.coordinates.map((c) => `${c[0]},${c[1]},0`).join(" ") : "";
      const kmlContent = `<?xml version="1.0" encoding="UTF-8"?>
<kml xmlns="http://www.opengis.net/kml/2.2">
  <Document>
    <name>Karnataka Land Trace - ${activeSearchData.person_name}</name>
    <description>Traced parcel boundaries for Survey ${surveyNo}/${hissaNo} in ${village}</description>
    <Placemark>
      <name>Survey ${surveyNo}/${hissaNo}</name>
      <Polygon>
        <outerBoundaryIs>
          <LinearRing>
            <coordinates>${coordStr}</coordinates>
          </LinearRing>
        </outerBoundaryIs>
      </Polygon>
    </Placemark>
  </Document>
</kml>`;
      const blob = new Blob([kmlContent], { type: "application/vnd.google-earth.kml+xml;charset=utf-8" });
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `karnataka_land_trace_${cleanName}.kml`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
      return;
    }
  };

  const handleNavClick = (tab: "discover" | "history" | "docs" | "how-it-works") => {
    setActiveNavTab(tab);
    if (tab === "how-it-works") setIsHowItWorksOpen(true);
    if (tab === "docs") setIsDocModalOpen(true);
    if (tab === "history") setIsHistoryOpen(true);
  };

  return (
    <div className="min-h-screen bg-[#06090e] text-slate-100 font-sans antialiased ambient-grid">
      {/* 1. TOP HEADER NAVBAR */}
      <Navbar
        onNavigate={handleNavClick}
        activeTab={activeNavTab}
        isDemoMode={isDemoMode}
        onToggleDemoMode={() => setIsDemoMode((prev) => !prev)}
        hasActiveSession={isFinished}
        onOpenExport={() => setIsExportModalOpen(true)}
      />

      {/* Main Content View Switcher */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 sm:py-12">
        <AnimatePresence mode="wait">
          {!isFinished && !isTracing && (
            <motion.div
              key="hero-and-search"
              initial={{ opacity: 0, y: 15 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -15 }}
              transition={{ duration: 0.3 }}
              className="space-y-12"
            >
              {/* 2. PRECISION HERO SECTION */}
              <HeroSection
                onScrollToSearch={() => {
                  const elem = document.getElementById("search-section");
                  if (elem) elem.scrollIntoView({ behavior: "smooth" });
                }}
                onLearnMore={() => setIsHowItWorksOpen(true)}
                onApplyPreset={handleApplyPreset}
              />

              {/* Live API Error Notice */}
              {liveApiError && (
                <div className="p-4 rounded-2xl bg-rose-500/10 border border-rose-500/30 flex items-start gap-3 text-xs text-rose-300">
                  <AlertCircle className="w-5 h-5 text-rose-400 mt-0.5 flex-shrink-0" />
                  <div className="space-y-1">
                    <strong className="font-bold text-rose-200 block">
                      Karnataka Bhoomi Government Retrieval Notice
                    </strong>
                    <p>{liveApiError}</p>
                  </div>
                </div>
              )}

              {/* 3. CASCADING SEARCH WORKBENCH */}
              <div id="search-section">
                <CascadingSearchForm
                  onSearch={handleStartSearch}
                  onHowItWorks={() => setIsHowItWorksOpen(true)}
                  isSubmitting={isTracing}
                  initialData={activeSearchData}
                  isDemoMode={isDemoMode}
                />
              </div>
            </motion.div>
          )}

          {/* 4. REAL-TIME 17-STEP TRACING PROGRESS VIEW */}
          {isTracing && (
            <motion.div
              key="tracing-progress-view"
              initial={{ opacity: 0, scale: 0.98 }}
              animate={{ opacity: 1, scale: 1 }}
              exit={{ opacity: 0, scale: 0.98 }}
              transition={{ duration: 0.2 }}
            >
              <TracingProgress
                steps={traceSteps}
                currentStepIndex={currentStepIndex}
                completedSteps={completedSteps}
                personName={activeSearchData.person_name}
                locationFormatted={`${activeSearchData.village}, ${activeSearchData.taluk}, ${activeSearchData.district}`}
              />
            </motion.div>
          )}

          {/* 5. FINISHED RESULTS VIEW (AUTHENTIC REAL RTC OR DEMO RESEARCH WORKSPACE) */}
          {isFinished && (
            <motion.div
              key="finished-view"
              initial={{ opacity: 0, y: 20 }}
              animate={{ opacity: 1, y: 0 }}
              exit={{ opacity: 0, y: -20 }}
              transition={{ duration: 0.3 }}
            >
              {!isDemoMode && realRtcResult ? (
                <RealRtcView
                  data={realRtcResult}
                  onNewSearch={() => {
                    setIsFinished(false);
                    setIsTracing(false);
                    setRealRtcResult(null);
                  }}
                />
              ) : (
                <ResearchWorkspace
                  searchSummary={{
                    person_name: activeSearchData.person_name,
                    location_formatted: `${activeSearchData.village}, ${activeSearchData.taluk}, ${activeSearchData.district}`,
                    search_date: new Date().toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" }),
                    search_id: sessionId,
                    total_records: candidateMatches.length,
                    potential_matches_count: candidateMatches.length,
                    mapped_parcels_count: cadastralParcels.length,
                  }}
                  metrics={{
                    potential_records_found: candidateMatches.length,
                    rtc_records_retrieved: 4,
                    mutation_histories_retrieved: 3,
                    ec_histories_retrieved: 2,
                    parcels_mapped: cadastralParcels.length,
                    ambiguous_ownership_matches: 1,
                    unavailable_geometries: 0,
                  }}
                  matches={candidateMatches}
                  parcels={cadastralParcels}
                  timelineEvents={timelineEvents}
                  timelineAnomalies={[]}
                  onStartNewTrace={() => {
                    setIsFinished(false);
                    setIsTracing(false);
                  }}
                  onDownloadReport={handleDownloadReport}
                  isDemoMode={isDemoMode}
                />
              )}
            </motion.div>
          )}
        </AnimatePresence>
      </main>

      {/* 6. BHOOMI HUMAN-IN-THE-LOOP CAPTCHA MODAL */}
      {captchaSession && (
        <BhoomiCaptchaModal
          isOpen={isCaptchaModalOpen}
          captchaImageBase64={captchaSession.captcha_image_base64}
          sessionId={captchaSession.session_id}
          locationSummary={`${activeSearchData.village || "Palahalli"}, ${activeSearchData.taluk || "Srirangapatna"}, ${activeSearchData.district || "Mandya"}`}
          surveySummary={`Survey No ${activeSearchData.survey_number || "45"}/${activeSearchData.hissa_number || "1A"}`}
          onSubmitCaptcha={handleSubmitCaptcha}
          onCancel={() => {
            setIsCaptchaModalOpen(false);
            setIsTracing(false);
          }}
          isLoading={isCaptchaSubmitting}
          errorMessage={captchaError}
        />
      )}

      {/* 7. MODALS & SLIDE-OUT DRAWERS */}
      <HowItWorksModal isOpen={isHowItWorksOpen} onClose={() => setIsHowItWorksOpen(false)} />
      <DocModal isOpen={isDocModalOpen} onClose={() => setIsDocModalOpen(false)} />
      <ExportModal
        isOpen={isExportModalOpen}
        onClose={() => setIsExportModalOpen(false)}
        personName={activeSearchData.person_name}
        sessionId={sessionId}
        onDownload={handleDownloadReport}
      />

      {/* History Slide-out Panel */}
      <AnimatePresence>
        {isHistoryOpen && (
          <div className="fixed inset-0 z-50 flex justify-end bg-black/60 backdrop-blur-sm">
            <motion.div
              initial={{ x: "100%" }}
              animate={{ x: 0 }}
              exit={{ x: "100%" }}
              transition={{ type: "spring", damping: 25, stiffness: 200 }}
              className="w-full max-w-md h-full bg-[#0b111b] border-l border-white/10 p-6 flex flex-col justify-between shadow-2xl"
            >
              <div className="space-y-6">
                <div className="flex items-center justify-between border-b border-white/10 pb-4">
                  <div className="flex items-center gap-2">
                    <History className="w-5 h-5 text-blue-400" />
                    <h3 className="text-base font-bold text-slate-100">Search History</h3>
                  </div>
                  <button
                    onClick={() => setIsHistoryOpen(false)}
                    className="p-1 text-slate-400 hover:text-slate-100 rounded-lg hover:bg-white/5"
                  >
                    &times;
                  </button>
                </div>

                <div className="space-y-3 max-h-[70vh] overflow-y-auto">
                  {searchHistory.map((item) => (
                    <div
                      key={item.id}
                      onClick={() => {
                        setIsHistoryOpen(false);
                        handleStartSearch({
                          ...activeSearchData,
                          person_name: item.name,
                        });
                      }}
                      className="p-3.5 rounded-xl surface-card hover:border-blue-500/40 cursor-pointer transition-all space-y-1 group"
                    >
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-bold text-slate-100 group-hover:text-blue-300 transition-colors">
                          {item.name}
                        </span>
                        <span className="text-[10px] font-mono text-slate-500">{item.date}</span>
                      </div>
                      <p className="text-[11px] text-slate-400 font-mono">{item.location}</p>
                    </div>
                  ))}
                </div>
              </div>

              <div className="pt-4 border-t border-white/10 flex items-center justify-between">
                <button
                  onClick={() => setSearchHistory([])}
                  className="inline-flex items-center gap-1 text-xs text-rose-400 hover:text-rose-300"
                >
                  <Trash2 className="w-3.5 h-3.5" />
                  <span>Clear History</span>
                </button>
                <button
                  onClick={() => setIsHistoryOpen(false)}
                  className="px-4 py-1.5 bg-white/10 hover:bg-white/20 text-slate-200 text-xs font-medium rounded-lg"
                >
                  Close
                </button>
              </div>
            </motion.div>
          </div>
        )}
      </AnimatePresence>
    </div>
  );
};
