import React, { useState } from "react";
import {
  FileText,
  CheckCircle2,
  AlertCircle,
  MapPin,
  Compass,
  ArrowUpRight,
  Sparkles,
  Search,
  Filter,
} from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { FactBadge } from "./FactBadge";
import { ConfidencePill, ConfidenceTier } from "./ConfidencePill";

export interface CandidateMatch {
  id: string;
  name: string;
  name_kannada?: string;
  location: string;
  survey_hissa: string;
  area_formatted: string;
  confidence: ConfidenceTier | string;
  confidence_label: string;
  score: number;
  evidence_positive: string[];
  evidence_negative?: string[];
  is_demo?: boolean;
  linked_parcel_id?: string;
}

interface CandidateMatchListProps {
  matches: CandidateMatch[];
  selectedMatchId?: string;
  onSelectMatch: (match: CandidateMatch) => void;
}

export const CandidateMatchList: React.FC<CandidateMatchListProps> = ({
  matches,
  selectedMatchId,
  onSelectMatch,
}) => {
  const [filterTier, setFilterTier] = useState<string>("ALL");

  const filteredMatches = matches.filter((m) => {
    if (filterTier === "ALL") return true;
    return m.confidence.toUpperCase() === filterTier;
  });

  return (
    <div className="space-y-3">
      {/* Header & Filter Pill Bar */}
      <div className="flex items-center justify-between gap-2 pb-1">
        <div className="flex items-center gap-2">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-300 flex items-center gap-1.5">
            <FileText className="w-3.5 h-3.5 text-blue-400" />
            <span>Potential Record Matches</span>
          </h3>
          <span className="px-2 py-0.5 text-[10px] font-mono font-semibold rounded-full bg-white/5 text-slate-300 border border-white/10">
            {matches.length}
          </span>
        </div>

        {/* Filter buttons */}
        <div className="flex items-center gap-1 text-[10px] font-mono">
          <button
            onClick={() => setFilterTier("ALL")}
            className={`px-2 py-0.5 rounded transition-colors ${
              filterTier === "ALL"
                ? "bg-blue-500/20 text-blue-300 border border-blue-500/30"
                : "text-slate-500 hover:text-slate-300"
            }`}
          >
            ALL
          </button>
          <button
            onClick={() => setFilterTier("HIGH")}
            className={`px-2 py-0.5 rounded transition-colors ${
              filterTier === "HIGH"
                ? "bg-emerald-500/20 text-emerald-300 border border-emerald-500/30"
                : "text-slate-500 hover:text-slate-300"
            }`}
          >
            HIGH
          </button>
          <button
            onClick={() => setFilterTier("MEDIUM")}
            className={`px-2 py-0.5 rounded transition-colors ${
              filterTier === "MEDIUM"
                ? "bg-amber-500/20 text-amber-300 border border-amber-500/30"
                : "text-slate-500 hover:text-slate-300"
            }`}
          >
            MEDIUM
          </button>
        </div>
      </div>

      {/* Match Cards List */}
      <div className="space-y-3 max-h-[580px] overflow-y-auto pr-1">
        <AnimatePresence mode="popLayout">
          {filteredMatches.map((m, idx) => {
            const isSelected = selectedMatchId === m.id;

            return (
              <motion.div
                key={m.id}
                initial={{ opacity: 0, y: 10 }}
                animate={{ opacity: 1, y: 0 }}
                exit={{ opacity: 0, scale: 0.95 }}
                transition={{ duration: 0.2, delay: idx * 0.05 }}
                onClick={() => onSelectMatch(m)}
                className={`p-4 rounded-xl border cursor-pointer transition-all relative ${
                  isSelected
                    ? "bg-[#141f33] border-blue-500/50 shadow-lg shadow-blue-950/40 ring-1 ring-blue-500/30"
                    : "surface-card border-white/5 hover:border-white/15"
                }`}
              >
                {/* Top Row: Name & Confidence Pill */}
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <div className="flex items-center gap-2">
                      <h4 className="text-sm font-bold text-slate-100 tracking-tight">
                        {m.name}
                      </h4>
                      {m.name_kannada && (
                        <span className="text-xs text-slate-400 font-normal">
                          ({m.name_kannada})
                        </span>
                      )}
                    </div>
                    <p className="text-[11px] text-slate-400 mt-0.5 flex items-center gap-1.5 font-mono">
                      <span>Sy No {m.survey_hissa}</span>
                      <span>&bull;</span>
                      <span>Extent: {m.area_formatted}</span>
                    </p>
                  </div>

                  <ConfidencePill
                    confidence={m.confidence}
                    score={m.score}
                    label={m.confidence_label}
                  />
                </div>

                {/* Positive Evidence Points */}
                <div className="mt-3 pt-3 border-t border-white/5 space-y-1.5">
                  {m.evidence_positive.map((ev, eIdx) => (
                    <div
                      key={eIdx}
                      className="flex items-start gap-2 text-[11px] text-slate-300 leading-normal"
                    >
                      <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400 flex-shrink-0 mt-0.5" />
                      <span>{ev}</span>
                    </div>
                  ))}

                  {/* Negative / Ambiguity Evidence Points */}
                  {m.evidence_negative &&
                    m.evidence_negative.map((neg, nIdx) => (
                      <div
                        key={nIdx}
                        className="flex items-start gap-2 text-[11px] text-amber-300 leading-normal"
                      >
                        <AlertCircle className="w-3.5 h-3.5 text-amber-400 flex-shrink-0 mt-0.5" />
                        <span>{neg}</span>
                      </div>
                    ))}
                </div>

                {/* Bottom Provenance Row */}
                <div className="mt-3.5 flex items-center justify-between text-[10px] text-slate-400">
                  <div className="flex items-center gap-2">
                    <FactBadge category="MATCHED_INFO" text="CORRELATED CANDIDATE" />
                    {m.is_demo && (
                      <span className="font-mono text-amber-400 px-1.5 py-0.2 rounded bg-amber-500/10 border border-amber-500/20">
                        DEMO RECORD
                      </span>
                    )}
                  </div>

                  <div className="flex items-center gap-1 text-blue-400 font-medium hover:underline">
                    <span>Inspect Parcel</span>
                    <ArrowUpRight className="w-3 h-3" />
                  </div>
                </div>
              </motion.div>
            );
          })}
        </AnimatePresence>

        {filteredMatches.length === 0 && (
          <div className="p-8 text-center surface-card rounded-xl border border-white/5 text-slate-500 text-xs">
            No matches found for the selected filter tier.
          </div>
        )}
      </div>
    </div>
  );
};
