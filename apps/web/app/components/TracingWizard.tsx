import React, { useState } from "react";
import {
  Search,
  MapPin,
  UserCheck,
  FileCheck,
  Download,
  AlertCircle,
  CheckCircle,
  Layers,
  Calendar,
  Users,
  ShieldAlert,
  Compass,
} from "lucide-react";
import { TimelineView } from "./TimelineView";
import { FamilyTreeView } from "./FamilyTreeView";

export const TracingWizard: React.FC = () => {
  const [personName, setPersonName] = useState("Kengegowda Ramappa");
  const [district, setDistrict] = useState("Mandya (20)");
  const [taluk, setTaluk] = useState("Srirangapatna (2005)");
  const [hobli, setHobli] = useState("Kasaba (200502)");
  const [village, setVillage] = useState("Palahalli (200502012)");
  const [surveyNo, setSurveyNo] = useState("45");
  const [hissaNo, setHissaNo] = useState("1A");

  const [loading, setLoading] = useState(false);
  const [sessionResult, setSessionResult] = useState<any>(null);
  const [activeTab, setActiveTab] = useState<"summary" | "timeline" | "family" | "map">("summary");

  const handleStartTracing = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);

    try {
      const response = await fetch("http://localhost:8000/api/v1/tracing/start-session", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          person_name: personName,
          known_aliases: ["Ramappa", "Ramagowda"],
          district_code: "20",
          taluk_code: "2005",
          hobli_code: "200502",
          village_code: "200502012",
          survey_number: surveyNo,
          hissa_number: hissaNo,
        }),
      });

      if (response.ok) {
        const data = await response.json();
        setSessionResult(data);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="w-full max-w-6xl mx-auto p-4 sm:p-6 space-y-6">
      {/* Header Banner */}
      <div className="bg-slate-900 text-white p-6 sm:p-8 rounded-2xl shadow-xl border border-slate-800 flex flex-col md:flex-row md:items-center justify-between gap-6">
        <div>
          <span className="text-xs font-bold uppercase tracking-widest text-emerald-400">
            Karnataka Revenue & Registration Discovery
          </span>
          <h1 className="text-2xl sm:text-3xl font-black tracking-tight mt-1 text-white">
            Ancestral Land Discovery & Mapping
          </h1>
          <p className="text-sm text-slate-300 mt-2 max-w-2xl">
            Correlate Bhoomi RTC Pahani, Mutation Register (MR), Kaveri 2.0 Registered Deeds, Nadakacheri Vamsha Vruksha, and Dishank GIS cadastral maps.
          </p>
        </div>

        <div className="flex items-center gap-2 bg-slate-800/90 px-4 py-3 rounded-xl border border-slate-700">
          <Compass className="w-6 h-6 text-emerald-400 flex-shrink-0" />
          <div className="text-xs">
            <div className="font-semibold text-white">17-Step Tracing Engine</div>
            <div className="text-slate-400">Partial Result Resilient</div>
          </div>
        </div>
      </div>

      {/* Mandatory Statutory Legal Disclaimer */}
      <div className="p-4 bg-amber-50 dark:bg-amber-950/40 border-l-4 border-amber-500 rounded-r-lg text-amber-900 dark:text-amber-200 text-xs sm:text-sm flex items-start gap-3">
        <ShieldAlert className="w-5 h-5 text-amber-600 flex-shrink-0 mt-0.5" />
        <div>
          <strong className="font-semibold block mb-0.5">Land Record Discovery Disclaimer</strong>
          This application is a land-record discovery and research aid. It does not establish, confirm, or determine legal ownership. Official revenue records and qualified legal/revenue authorities must be consulted for legal conclusions.
        </div>
      </div>

      {/* Search Input Form */}
      <form onSubmit={handleStartTracing} className="bg-white dark:bg-slate-900 p-6 rounded-2xl border border-slate-200 dark:border-slate-800 shadow-sm space-y-4">
        <h3 className="text-base font-bold text-slate-900 dark:text-white flex items-center gap-2">
          <Search className="w-4 h-4 text-emerald-600" /> Start Ancestral Investigation
        </h3>

        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-4 gap-4">
          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">Ancestor / Person Name</label>
            <input
              type="text"
              value={personName}
              onChange={(e) => setPersonName(e.target.value)}
              className="w-full px-3 py-2 text-sm border rounded-lg dark:bg-slate-800 dark:border-slate-700 text-slate-900 dark:text-white"
              required
            />
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">District</label>
            <select value={district} onChange={(e) => setDistrict(e.target.value)} className="w-full px-3 py-2 text-sm border rounded-lg dark:bg-slate-800 dark:border-slate-700 text-slate-900 dark:text-white">
              <option>Mandya (20)</option>
              <option>Bengaluru Urban (01)</option>
              <option>Mysuru (19)</option>
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">Taluk</label>
            <select value={taluk} onChange={(e) => setTaluk(e.target.value)} className="w-full px-3 py-2 text-sm border rounded-lg dark:bg-slate-800 dark:border-slate-700 text-slate-900 dark:text-white">
              <option>Srirangapatna (2005)</option>
              <option>Mandya (2001)</option>
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">Village</label>
            <select value={village} onChange={(e) => setVillage(e.target.value)} className="w-full px-3 py-2 text-sm border rounded-lg dark:bg-slate-800 dark:border-slate-700 text-slate-900 dark:text-white">
              <option>Palahalli (200502012)</option>
              <option>Ganjam (200502008)</option>
            </select>
          </div>
        </div>

        <div className="flex flex-wrap items-end justify-between gap-4 pt-2">
          <div className="flex items-center gap-3">
            <div>
              <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">Survey No</label>
              <input type="text" value={surveyNo} onChange={(e) => setSurveyNo(e.target.value)} className="w-24 px-3 py-2 text-sm border rounded-lg dark:bg-slate-800 dark:border-slate-700" />
            </div>
            <div>
              <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1">Hissa No</label>
              <input type="text" value={hissaNo} onChange={(e) => setHissaNo(e.target.value)} className="w-20 px-3 py-2 text-sm border rounded-lg dark:bg-slate-800 dark:border-slate-700" />
            </div>
          </div>

          <button
            type="submit"
            disabled={loading}
            className="px-6 py-2.5 bg-emerald-600 hover:bg-emerald-700 text-white font-bold text-sm rounded-lg shadow transition-colors flex items-center gap-2"
          >
            {loading ? "Tracing Records..." : "Execute 17-Step Tracing Workflow"}
          </button>
        </div>
      </form>

      {/* Results View */}
      {sessionResult && (
        <div className="space-y-6">
          {/* Summary Metrics Banner */}
          <div className="grid grid-cols-2 sm:grid-cols-4 md:grid-cols-7 gap-3">
            <div className="bg-white dark:bg-slate-900 p-3 rounded-xl border text-center shadow-sm">
              <div className="text-xs text-slate-500">Records Found</div>
              <div className="text-xl font-bold text-slate-900 dark:text-white">{sessionResult.metrics.potential_records_found}</div>
            </div>
            <div className="bg-white dark:bg-slate-900 p-3 rounded-xl border text-center shadow-sm">
              <div className="text-xs text-slate-500">RTC Pahani</div>
              <div className="text-xl font-bold text-emerald-600">{sessionResult.metrics.rtc_records_retrieved}</div>
            </div>
            <div className="bg-white dark:bg-slate-900 p-3 rounded-xl border text-center shadow-sm">
              <div className="text-xs text-slate-500">Mutation (MR)</div>
              <div className="text-xl font-bold text-emerald-600">{sessionResult.metrics.mutation_histories_retrieved}</div>
            </div>
            <div className="bg-white dark:bg-slate-900 p-3 rounded-xl border text-center shadow-sm">
              <div className="text-xs text-slate-500">Kaveri EC</div>
              <div className="text-xl font-bold text-indigo-600">{sessionResult.metrics.ec_histories_retrieved}</div>
            </div>
            <div className="bg-white dark:bg-slate-900 p-3 rounded-xl border text-center shadow-sm">
              <div className="text-xs text-slate-500">Parcels Mapped</div>
              <div className="text-xl font-bold text-purple-600">{sessionResult.metrics.parcels_mapped}</div>
            </div>
            <div className="bg-white dark:bg-slate-900 p-3 rounded-xl border text-center shadow-sm">
              <div className="text-xs text-slate-500">Ambiguous Match</div>
              <div className="text-xl font-bold text-amber-600">{sessionResult.metrics.ambiguous_ownership_matches}</div>
            </div>
            <div className="bg-white dark:bg-slate-900 p-3 rounded-xl border text-center shadow-sm">
              <div className="text-xs text-slate-500">No Geometry</div>
              <div className="text-xl font-bold text-rose-600">{sessionResult.metrics.unavailable_geometries}</div>
            </div>
          </div>

          {/* Navigation Tabs */}
          <div className="flex border-b border-slate-200 dark:border-slate-800 space-x-4">
            <button onClick={() => setActiveTab("summary")} className={`pb-2 px-3 font-semibold text-sm border-b-2 ${activeTab === "summary" ? "border-emerald-600 text-emerald-600" : "border-transparent text-slate-500"}`}>
              Discovery Summary
            </button>
            <button onClick={() => setActiveTab("timeline")} className={`pb-2 px-3 font-semibold text-sm border-b-2 ${activeTab === "timeline" ? "border-emerald-600 text-emerald-600" : "border-transparent text-slate-500"}`}>
              Ownership Timeline
            </button>
            <button onClick={() => setActiveTab("family")} className={`pb-2 px-3 font-semibold text-sm border-b-2 ${activeTab === "family" ? "border-emerald-600 text-emerald-600" : "border-transparent text-slate-500"}`}>
              Family Lineage
            </button>
          </div>

          {/* Tab Content */}
          {activeTab === "summary" && (
            <div className="bg-white dark:bg-slate-900 p-6 rounded-2xl border border-slate-200 dark:border-slate-800 space-y-4">
              <h3 className="font-bold text-lg text-slate-900 dark:text-white">Evidence-Backed Summary Report</h3>
              <pre className="p-4 bg-slate-50 dark:bg-slate-950 rounded-lg text-xs sm:text-sm font-mono whitespace-pre-wrap text-slate-800 dark:text-slate-200">
                {sessionResult.summary_report}
              </pre>

              <div className="flex items-center gap-3 pt-4">
                <a
                  href={`http://localhost:8000/api/v1/tracing/session/${sessionResult.session_id}/export-kml`}
                  download
                  className="px-4 py-2 bg-indigo-50 text-indigo-700 dark:bg-indigo-950/40 dark:text-indigo-300 font-semibold text-xs rounded-lg border border-indigo-200 flex items-center gap-1.5"
                >
                  <Download className="w-3.5 h-3.5" /> Download KML (Google Earth)
                </a>
                <a
                  href={`http://localhost:8000/api/v1/tracing/session/${sessionResult.session_id}/export-geojson`}
                  download
                  className="px-4 py-2 bg-purple-50 text-purple-700 dark:bg-purple-950/40 dark:text-purple-300 font-semibold text-xs rounded-lg border border-purple-200 flex items-center gap-1.5"
                >
                  <Download className="w-3.5 h-3.5" /> Download GeoJSON
                </a>
              </div>
            </div>
          )}

          {activeTab === "timeline" && sessionResult.timeline_graph && (
            <TimelineView graph={sessionResult.timeline_graph} />
          )}

          {activeTab === "family" && sessionResult.family_graph && (
            <FamilyTreeView tree={sessionResult.family_graph} />
          )}
        </div>
      )}
    </div>
  );
};
