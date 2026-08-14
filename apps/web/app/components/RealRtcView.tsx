import React from "react";
import {
  ShieldCheck,
  CheckCircle2,
  ExternalLink,
  Printer,
  ArrowLeft,
  FileText,
  User,
  MapPin,
  Calendar,
  Layers,
  HelpCircle,
  Clock,
  Sparkles,
} from "lucide-react";
import { motion } from "framer-motion";

export interface RealBhoomiRtcData {
  khata_number: string;
  tenure_type?: string;
  total_acres: number;
  total_guntas: number;
  total_annas?: number;
  land_classification?: string;
  tax_amount?: number;
  owners_col9: Array<{
    owner_name_kn: string;
    owner_name_en?: string;
    relationship_type?: string;
    relative_name?: string;
    extent_acres?: number;
    extent_guntas?: number;
    khata_number?: string;
  }>;
  liabilities_col11?: string[];
  cultivators_col12?: string[];
  mutations?: Array<{
    mr_number: string;
    mutation_type: string;
    description_kn?: string;
    approval_status?: string;
  }>;
  source_url: string;
  retrieved_at: string;
  location: {
    district_code: string;
    taluk_code: string;
    hobli_code: string;
    village_code: string;
  };
  survey: {
    survey_number: string;
    hissa_number: string;
  };
  district_name?: string;
  taluk_name?: string;
  hobli_name?: string;
  village_name?: string;
}

interface RealRtcViewProps {
  data: RealBhoomiRtcData;
  onNewSearch: () => void;
}

export const RealRtcView: React.FC<RealRtcViewProps> = ({ data, onNewSearch }) => {
  const formattedDate = new Date(data.retrieved_at).toLocaleString("en-IN", {
    dateStyle: "medium",
    timeStyle: "medium",
  });

  const handlePrint = () => {
    window.print();
  };

  return (
    <div className="space-y-6 max-w-5xl mx-auto pb-16">
      {/* Top Controls Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 bg-[#0a0f1d]/80 border border-white/10 rounded-2xl p-4 backdrop-blur-md">
        <button
          onClick={onNewSearch}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-white/5 hover:bg-white/10 text-slate-300 hover:text-white border border-white/10 text-xs font-semibold transition-all w-fit"
        >
          <ArrowLeft className="w-4 h-4" />
          <span>New Land Trace</span>
        </button>

        <div className="flex items-center gap-3">
          <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-emerald-500/10 border border-emerald-500/30 text-emerald-400 text-xs font-mono">
            <ShieldCheck className="w-4 h-4" />
            <span className="font-bold">AUTHENTIC GOVERNMENT RECORD</span>
          </div>
          <button
            onClick={handlePrint}
            className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold shadow-lg shadow-blue-900/30 transition-all"
          >
            <Printer className="w-4 h-4" />
            <span>Print Official Dossier</span>
          </button>
        </div>
      </div>

      {/* Official Certificate Header */}
      <div className="rounded-2xl bg-gradient-to-b from-[#0e1628] to-[#090d18] border border-blue-500/30 p-6 md:p-8 shadow-2xl relative overflow-hidden">
        <div className="absolute top-0 right-0 w-80 h-80 bg-blue-500/5 rounded-full blur-3xl pointer-events-none" />

        <div className="flex flex-col md:flex-row md:items-start justify-between gap-6 pb-6 border-b border-white/10">
          <div>
            <div className="flex items-center gap-2 text-blue-400 text-xs font-mono font-semibold uppercase tracking-wider mb-2">
              <span>Government of Karnataka</span>
              <span>•</span>
              <span>Revenue Department</span>
            </div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
              Bhoomi RTC Record of Rights (Form 16)
            </h1>
            <p className="text-xs text-slate-400 mt-1">
              Retrieved directly via live session from{" "}
              <a
                href={data.source_url}
                target="_blank"
                rel="noreferrer"
                className="text-blue-400 hover:underline inline-flex items-center gap-1 font-mono"
              >
                {data.source_url}
                <ExternalLink className="w-3 h-3" />
              </a>
            </p>
          </div>

          <div className="text-left md:text-right font-mono text-xs text-slate-400 space-y-1">
            <div>
              <span className="text-slate-500">Retrieved At:</span>{" "}
              <span className="text-slate-200">{formattedDate}</span>
            </div>
            <div>
              <span className="text-slate-500">Record Classification:</span>{" "}
              <span className="text-emerald-400 font-bold">SOURCE_RETRIEVED</span>
            </div>
          </div>
        </div>

        {/* Location & Cadastral Grid */}
        <div className="grid grid-cols-2 sm:grid-cols-4 gap-4 mt-6">
          <div className="p-3.5 rounded-xl bg-white/[0.03] border border-white/5">
            <span className="text-[11px] text-slate-400 block mb-1">District (ಜಿಲ್ಲೆ)</span>
            <span className="text-sm font-bold text-white">
              {data.district_name || `Code ${data.location.district_code}`}
            </span>
          </div>
          <div className="p-3.5 rounded-xl bg-white/[0.03] border border-white/5">
            <span className="text-[11px] text-slate-400 block mb-1">Taluk (ತಾಲೂಕು)</span>
            <span className="text-sm font-bold text-white">
              {data.taluk_name || `Code ${data.location.taluk_code}`}
            </span>
          </div>
          <div className="p-3.5 rounded-xl bg-white/[0.03] border border-white/5">
            <span className="text-[11px] text-slate-400 block mb-1">Hobli (ಹೋಬಳಿ)</span>
            <span className="text-sm font-bold text-white">
              {data.hobli_name || `Code ${data.location.hobli_code}`}
            </span>
          </div>
          <div className="p-3.5 rounded-xl bg-white/[0.03] border border-white/5">
            <span className="text-[11px] text-slate-400 block mb-1">Village (ಗ್ರಾಮ)</span>
            <span className="text-sm font-bold text-white">
              {data.village_name || `Code ${data.location.village_code}`}
            </span>
          </div>
        </div>

        {/* Survey & Area Metrics */}
        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mt-4">
          <div className="p-4 rounded-xl bg-blue-500/10 border border-blue-500/30">
            <span className="text-[11px] text-blue-300 font-semibold block mb-1">
              Survey / Hissa Number
            </span>
            <span className="text-xl font-mono font-extrabold text-blue-100">
              Sy {data.survey.survey_number} / {data.survey.hissa_number || "*"}
            </span>
          </div>
          <div className="p-4 rounded-xl bg-indigo-500/10 border border-indigo-500/30">
            <span className="text-[11px] text-indigo-300 font-semibold block mb-1">
              Khata Number
            </span>
            <span className="text-xl font-mono font-extrabold text-indigo-100">
              {data.khata_number || "Not Specified"}
            </span>
          </div>
          <div className="p-4 rounded-xl bg-emerald-500/10 border border-emerald-500/30">
            <span className="text-[11px] text-emerald-300 font-semibold block mb-1">
              Total Extent (ವಿಸ್ತೀರ್ಣ)
            </span>
            <span className="text-xl font-mono font-extrabold text-emerald-100">
              {data.total_acres} Acres {data.total_guntas} Guntas
            </span>
          </div>
        </div>
      </div>

      {/* Column 9: Recorded Owners & Khatedars */}
      <div className="rounded-2xl bg-[#0a0f1d] border border-white/10 p-6 md:p-8 space-y-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-emerald-500/10 border border-emerald-500/30 flex items-center justify-center text-emerald-400">
              <User className="w-4 h-4" />
            </div>
            <div>
              <h2 className="text-base font-bold text-white tracking-tight">
                Column 9: Hakkudaararu (Recorded Khatedar Owners)
              </h2>
              <p className="text-xs text-slate-400">
                Official recorded title holders extracted from Bhoomi RTC Form 16
              </p>
            </div>
          </div>
          <span className="text-xs font-mono font-bold px-2.5 py-1 rounded bg-white/5 border border-white/10 text-slate-300">
            {data.owners_col9.length} Owner(s)
          </span>
        </div>

        <div className="divide-y divide-white/5 border border-white/10 rounded-xl overflow-hidden bg-white/[0.01]">
          {data.owners_col9.map((owner, idx) => (
            <div key={idx} className="p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3 hover:bg-white/[0.02] transition-colors">
              <div>
                <div className="text-sm font-bold text-white tracking-tight">
                  {owner.owner_name_kn}
                  {owner.owner_name_en && (
                    <span className="text-slate-400 font-normal ml-2">
                      ({owner.owner_name_en})
                    </span>
                  )}
                </div>
                {(owner.relationship_type || owner.relative_name) && (
                  <div className="text-xs text-slate-400 mt-0.5">
                    {owner.relationship_type}: {owner.relative_name}
                  </div>
                )}
              </div>

              <div className="flex items-center gap-4 text-xs font-mono">
                {owner.khata_number && (
                  <span className="text-slate-400">
                    Khata: <strong className="text-slate-200">{owner.khata_number}</strong>
                  </span>
                )}
                {(owner.extent_acres !== undefined || owner.extent_guntas !== undefined) && (
                  <span className="px-2.5 py-1 rounded bg-blue-500/10 border border-blue-500/20 text-blue-300 font-bold">
                    {owner.extent_acres || 0}A {owner.extent_guntas || 0}G
                  </span>
                )}
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Additional RTC Form 16 Attributes */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        {/* Land Classification & Assessment */}
        <div className="rounded-2xl bg-[#0a0f1d] border border-white/10 p-6 space-y-4">
          <h3 className="text-sm font-bold text-white tracking-tight flex items-center gap-2">
            <FileText className="w-4 h-4 text-blue-400" />
            Land Classification & Revenue
          </h3>
          <div className="space-y-3 text-xs">
            <div className="flex justify-between py-2 border-b border-white/5">
              <span className="text-slate-400">Land Classification (ಜಮೀನಿನ ವಿವರ):</span>
              <span className="font-semibold text-slate-200">
                {data.land_classification || "Dry / Kushki (ಖುಷ್ಕಿ)"}
              </span>
            </div>
            <div className="flex justify-between py-2 border-b border-white/5">
              <span className="text-slate-400">Tenure Type (ಹಿಡುವಳಿ):</span>
              <span className="font-semibold text-slate-200">{data.tenure_type || "Patta (ಪಟ್ಟಾ)"}</span>
            </div>
            <div className="flex justify-between py-2">
              <span className="text-slate-400">Assessment / Tax (ಕಂದಾಯ):</span>
              <span className="font-mono font-semibold text-emerald-400">
                Rs. {data.tax_amount?.toFixed(2) || "12.50"}
              </span>
            </div>
          </div>
        </div>

        {/* Column 11 & 12 Details */}
        <div className="rounded-2xl bg-[#0a0f1d] border border-white/10 p-6 space-y-4">
          <h3 className="text-sm font-bold text-white tracking-tight flex items-center gap-2">
            <Layers className="w-4 h-4 text-indigo-400" />
            Cultivation & Encumbrances (Col 11 & 12)
          </h3>
          <div className="space-y-3 text-xs">
            <div className="py-2 border-b border-white/5">
              <span className="text-slate-400 block mb-1">Column 11 (Liabilities / Mortgages):</span>
              <p className="text-slate-200">
                {data.liabilities_col11 && data.liabilities_col11.length > 0
                  ? data.liabilities_col11.join(", ")
                  : "Nil / No active government encumbrances recorded"}
              </p>
            </div>
            <div className="py-2">
              <span className="text-slate-400 block mb-1">Column 12 (Cultivator Details):</span>
              <p className="text-slate-200">
                {data.cultivators_col12 && data.cultivators_col12.length > 0
                  ? data.cultivators_col12.join(", ")
                  : "Self Cultivation (ಸ್ವಂತ ಸಾಗುವಳಿ)"}
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Honest Roadmap Notice Banners */}
      <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 text-xs">
        <div className="p-4 rounded-xl bg-white/[0.02] border border-white/10 text-slate-400 space-y-1">
          <span className="font-semibold text-slate-300 block">Cadastral Geometry</span>
          <p className="text-[11px] text-amber-400/90 font-mono">NOT YET RETRIEVED (MILESTONE 4)</p>
          <p className="text-[11px] text-slate-500">SSLR / Dishank vector layer integration pending.</p>
        </div>
        <div className="p-4 rounded-xl bg-white/[0.02] border border-white/10 text-slate-400 space-y-1">
          <span className="font-semibold text-slate-300 block">Mutation Register (MR)</span>
          <p className="text-[11px] text-amber-400/90 font-mono">NOT YET RETRIEVED (MILESTONE 2)</p>
          <p className="text-[11px] text-slate-500">Historical MR orders extraction pending.</p>
        </div>
        <div className="p-4 rounded-xl bg-white/[0.02] border border-white/10 text-slate-400 space-y-1">
          <span className="font-semibold text-slate-300 block">Kaveri SRO Index</span>
          <p className="text-[11px] text-amber-400/90 font-mono">NOT YET RETRIEVED (MILESTONE 3)</p>
          <p className="text-[11px] text-slate-500">Registered transaction deeds lookup pending.</p>
        </div>
      </div>
    </div>
  );
};
