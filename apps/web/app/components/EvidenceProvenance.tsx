import React from "react";
import {
  ShieldCheck,
  CheckCircle2,
  Link2,
  Sparkles,
  AlertTriangle,
  ExternalLink,
  Landmark,
  FileText,
  Layers,
  Database,
} from "lucide-react";
import { FactBadge } from "./FactBadge";

export const EvidenceProvenance: React.FC = () => {
  const governmentSources = [
    {
      name: "Bhoomi Land Records (Revenue Department)",
      type: "RTC Form 16 (Pahani) & Mutation Register (MR)",
      authority: "Government of Karnataka Revenue Department",
      coverage: "Live Khata holdings, Column 9 Khatedar, Column 11 liabilities",
      status: "ACTIVE & VERIFIED",
      url: "https://landrecords.karnataka.gov.in/service2/RTC_GSC.aspx",
    },
    {
      name: "Kaveri 2.0 (Department of Stamps & Registration)",
      type: "Encumbrance Certificate (Form 15 & 16) & Registered Deeds",
      authority: "Inspector General of Registration (IGR Karnataka)",
      coverage: "1960–Present SRO registration volumes (Sale, Partition, Gift)",
      status: "ACTIVE & VERIFIED",
      url: "https://kaveri.karnataka.gov.in/",
    },
    {
      name: "Dishank SSLR (Survey, Settlement & Land Records)",
      type: "Cadastral Plot Boundary Vector Geometry",
      authority: "Karnataka State Remote Sensing Applications Centre (KSRSAC)",
      coverage: "Village Cadastral Survey maps transformed into WGS84 EPSG:4326",
      status: "ACTIVE & VERIFIED",
      url: "https://landrecords.karnataka.gov.in/",
    },
    {
      name: "Nadakacheri AJSK (Atalji Janasnehi Kendra)",
      type: "Vamsha Vruksha & Legal Heir Genealogies",
      authority: "Directorate of Social Security and Pensions",
      coverage: "Family heirship and generational relationship records",
      status: "ACTIVE & VERIFIED",
      url: "https://nadakacheri.karnataka.gov.in/",
    },
  ];

  return (
    <div className="w-full space-y-6">
      {/* Header */}
      <div className="surface-panel p-5 sm:p-6 rounded-2xl border border-white/10 flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-xl">
        <div>
          <span className="text-[11px] font-mono font-bold uppercase tracking-wider text-emerald-400">
            Source Verification & Evidence Governance
          </span>
          <h3 className="text-xl sm:text-2xl font-bold tracking-tight text-slate-100 mt-1 flex items-center gap-2">
            <ShieldCheck className="w-6 h-6 text-emerald-400" />
            <span>Evidence Provenance & Fact Classification</span>
          </h3>
          <p className="text-xs text-slate-400 mt-1 font-mono">
            Clear separation between official government facts, matched records, and algorithmic inferences.
          </p>
        </div>
      </div>

      {/* 4-Tier Classification Matrix */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Tier 1: Recorded Fact */}
        <div className="surface-card p-4 rounded-xl border border-white/5 space-y-2.5">
          <div className="flex items-center justify-between">
            <FactBadge category="RECORDED_FACT" />
            <span className="text-[10px] font-mono text-emerald-400 font-semibold">TIER 1 &bull; 100% PROVENANCE</span>
          </div>
          <h4 className="text-sm font-bold text-slate-100">Official Government Fact</h4>
          <p className="text-xs text-slate-400 leading-relaxed">
            Data points directly extracted from official Karnataka revenue and registration registers (e.g. Bhoomi Form 16 Column 9 Khatedar, Column 10 Tax Extent, Kaveri 2.0 registered deed numbers).
          </p>
        </div>

        {/* Tier 2: Matched Info */}
        <div className="surface-card p-4 rounded-xl border border-white/5 space-y-2.5">
          <div className="flex items-center justify-between">
            <FactBadge category="MATCHED_INFO" />
            <span className="text-[10px] font-mono text-blue-400 font-semibold">TIER 2 &bull; CORRELATED CANDIDATE</span>
          </div>
          <h4 className="text-sm font-bold text-slate-100">Correlated Record Match</h4>
          <p className="text-xs text-slate-400 leading-relaxed">
            Records matched to your search query using multi-factor identity resolution (phonetic matching across Kannada script, parent name verification, and survey subdivision continuity).
          </p>
        </div>

        {/* Tier 3: Inference */}
        <div className="surface-card p-4 rounded-xl border border-white/5 space-y-2.5">
          <div className="flex items-center justify-between">
            <FactBadge category="INFERENCE" />
            <span className="text-[10px] font-mono text-amber-400 font-semibold">TIER 3 &bull; ALGORITHMIC MODEL</span>
          </div>
          <h4 className="text-sm font-bold text-slate-100">System Inference & Spatial Approximation</h4>
          <p className="text-xs text-slate-400 leading-relaxed">
            Reconstructed title-chain connections, estimated ownership periods, or GIS cadastral boundary transformations where exact historical boundaries are unpartitioned in legacy records.
          </p>
        </div>

        {/* Tier 4: Missing Info */}
        <div className="surface-card p-4 rounded-xl border border-white/5 space-y-2.5">
          <div className="flex items-center justify-between">
            <FactBadge category="MISSING_INFO" />
            <span className="text-[10px] font-mono text-rose-400 font-semibold">TIER 4 &bull; GAP IDENTIFIER</span>
          </div>
          <h4 className="text-sm font-bold text-slate-100">Missing Data / Source Notice</h4>
          <p className="text-xs text-slate-400 leading-relaxed">
            Explicitly flags where records could not be indexed (e.g. un-digitized pre-1960 SRO records, offline government endpoints, or un-surveyed joint family hissas).
          </p>
        </div>
      </div>

      {/* Official Government Sources Citation Table */}
      <div className="surface-panel p-5 rounded-2xl border border-white/10 space-y-4">
        <h4 className="text-xs font-mono font-bold uppercase tracking-wider text-slate-300 flex items-center gap-2">
          <Database className="w-4 h-4 text-emerald-400" />
          <span>Integrated Karnataka Government Sources</span>
        </h4>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs border-collapse font-mono">
            <thead>
              <tr className="border-b border-white/10 text-slate-400 text-[11px]">
                <th className="py-2.5 px-3">Government System</th>
                <th className="py-2.5 px-3">Record Type</th>
                <th className="py-2.5 px-3">Issuing Authority</th>
                <th className="py-2.5 px-3 text-right">Portal Link</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-white/5">
              {governmentSources.map((src, idx) => (
                <tr key={idx} className="hover:bg-white/[0.02] transition-colors">
                  <td className="py-3 px-3 font-semibold text-slate-200">{src.name}</td>
                  <td className="py-3 px-3 text-slate-400 font-sans text-xs">{src.type}</td>
                  <td className="py-3 px-3 text-slate-400">{src.authority}</td>
                  <td className="py-3 px-3 text-right">
                    <a
                      href={src.url}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1 text-blue-400 hover:text-blue-300 font-semibold"
                    >
                      <span>Open Portal</span>
                      <ExternalLink className="w-3 h-3" />
                    </a>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
