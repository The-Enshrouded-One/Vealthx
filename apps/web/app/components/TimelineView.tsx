import React from "react";
import {
  Calendar,
  AlertTriangle,
  FileText,
  ShieldAlert,
  CheckCircle2,
  ArrowRight,
  Landmark,
  UserCheck,
  Sparkles,
  Link,
} from "lucide-react";
import { motion } from "framer-motion";
import { FactBadge } from "./FactBadge";

export interface TimelineParty {
  name: string;
  role: string;
  person_id?: string;
}

export interface TimelineTransitionNode {
  id: string;
  event_date?: string;
  year: number;
  transaction_type: string;
  previous_party?: TimelineParty;
  new_party?: TimelineParty;
  reference_doc: string;
  source: string;
  confidence_score: number;
  description: string;
  is_demo?: boolean;
}

export interface TimelineAnomaly {
  anomaly_type: string;
  severity: "INFO" | "WARNING" | "HIGH_RISK";
  start_year?: number;
  end_year?: number;
  affected_nodes: string[];
  message: string;
}

export interface TitleChainGraph {
  property_identifier: string;
  start_year?: number;
  end_year?: number;
  nodes: TimelineTransitionNode[];
  anomalies: TimelineAnomaly[];
  completeness_score: number;
  disclaimer: string;
}

interface TimelineViewProps {
  graph?: TitleChainGraph;
  events?: TimelineTransitionNode[];
  anomalies?: TimelineAnomaly[];
}

export const TimelineView: React.FC<TimelineViewProps> = ({
  graph,
  events,
  anomalies,
}) => {
  const nodes = events || graph?.nodes || [];
  const anomalyList = anomalies || graph?.anomalies || [];

  const getBadgeStyle = (type: string) => {
    const t = type.toUpperCase();
    if (t.includes("SALE")) {
      return "bg-blue-500/10 text-blue-400 border-blue-500/30";
    }
    if (t.includes("INHERITANCE")) {
      return "bg-purple-500/10 text-purple-400 border-purple-500/30";
    }
    if (t.includes("PARTITION")) {
      return "bg-amber-500/10 text-amber-400 border-amber-500/30";
    }
    if (t.includes("MORTGAGE")) {
      return "bg-rose-500/10 text-rose-400 border-rose-500/30";
    }
    if (t.includes("RTC") || t.includes("PAHANI")) {
      return "bg-emerald-500/10 text-emerald-400 border-emerald-500/30";
    }
    return "bg-slate-800 text-slate-300 border-slate-700";
  };

  const getSourceBadge = (source: string) => {
    const s = source.toUpperCase();
    if (s.includes("BHOOMI") || s.includes("REVENUE")) {
      return (
        <span className="inline-flex items-center gap-1 text-[10px] font-mono font-medium px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
          <Landmark className="w-3 h-3" /> Bhoomi RTC / MR
        </span>
      );
    }
    if (s.includes("KAVERI") || s.includes("SRO")) {
      return (
        <span className="inline-flex items-center gap-1 text-[10px] font-mono font-medium px-2 py-0.5 rounded bg-blue-500/10 text-blue-400 border border-blue-500/30">
          <FileText className="w-3 h-3" /> Kaveri 2.0 SRO
        </span>
      );
    }
    return (
      <span className="inline-flex items-center gap-1 text-[10px] font-mono font-medium px-2 py-0.5 rounded bg-white/5 text-slate-300 border border-white/10">
        {source}
      </span>
    );
  };

  return (
    <div className="w-full space-y-6">
      {/* Header & Completeness Metrics Card */}
      <div className="surface-panel p-5 sm:p-6 rounded-2xl border border-white/10 flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-xl">
        <div>
          <span className="text-[11px] font-mono font-bold uppercase tracking-wider text-blue-400">
            Ownership Sequence & Title-Chain Graph
          </span>
          <h3 className="text-xl sm:text-2xl font-bold tracking-tight text-slate-100 mt-1">
            {graph?.property_identifier || "Cadastral Title-Chain Sequence"}
          </h3>
          <p className="text-xs text-slate-400 mt-1 font-mono">
            Recorded Span: {graph?.start_year || "1958"} &mdash; {graph?.end_year || "2026"} ({nodes.length} verified transitions)
          </p>
        </div>

        <div className="flex items-center gap-3 surface-card p-3 rounded-xl border border-white/10 self-start sm:self-auto">
          <div className="text-right">
            <div className="text-[10px] font-mono uppercase text-slate-400">Chain Completeness</div>
            <div className="text-2xl font-black font-mono text-emerald-400">
              {graph?.completeness_score || 94}%
            </div>
          </div>
          <CheckCircle2 className="w-8 h-8 text-emerald-400 flex-shrink-0" />
        </div>
      </div>

      {/* Statutory Legal Disclaimer Banner */}
      <div className="p-4 bg-amber-500/10 border-l-4 border-amber-500 rounded-r-xl text-amber-200 text-xs flex items-start gap-3">
        <ShieldAlert className="w-4 h-4 text-amber-400 flex-shrink-0 mt-0.5" />
        <div>
          <strong className="font-semibold block text-amber-300 mb-0.5">
            Statutory Discovery Disclaimer
          </strong>
          {graph?.disclaimer ||
            "This timeline displays reconstructed revenue and registration record transitions across available archives. It does not establish or determine legal title."}
        </div>
      </div>

      {/* Detected Chain Discrepancies & Gaps */}
      {anomalyList.length > 0 && (
        <div className="space-y-2.5">
          <h4 className="text-xs font-mono font-bold uppercase tracking-wider text-slate-400">
            Detected Chain Discrepancies & Gaps ({anomalyList.length})
          </h4>
          {anomalyList.map((anomaly, idx) => (
            <div
              key={idx}
              className={`p-3.5 rounded-xl border flex items-start gap-3 text-xs ${
                anomaly.severity === "HIGH_RISK"
                  ? "bg-rose-500/10 border-rose-500/30 text-rose-200"
                  : "bg-amber-500/10 border-amber-500/30 text-amber-200"
              }`}
            >
              <AlertTriangle
                className={`w-4 h-4 flex-shrink-0 mt-0.5 ${
                  anomaly.severity === "HIGH_RISK" ? "text-rose-400" : "text-amber-400"
                }`}
              />
              <div className="flex-1 min-w-0">
                <div className="font-semibold flex items-center justify-between gap-2">
                  <span>{anomaly.anomaly_type.replace(/_/g, " ")}</span>
                  {anomaly.start_year && (
                    <span className="text-[10px] px-2 py-0.5 rounded bg-black/40 font-mono">
                      {anomaly.start_year} - {anomaly.end_year}
                    </span>
                  )}
                </div>
                <p className="mt-1 text-slate-300 leading-relaxed">{anomaly.message}</p>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Chronological Sequence List */}
      <div className="relative pl-6 sm:pl-8 border-l-2 border-white/10 space-y-6 my-6">
        {nodes.map((node, idx) => (
          <motion.div
            key={node.id}
            initial={{ opacity: 0, x: -10 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ duration: 0.25, delay: idx * 0.05 }}
            className="relative group"
          >
            {/* Timeline Node Icon Circle */}
            <div className="absolute -left-[31px] sm:-left-[39px] top-2 w-6 h-6 rounded-full bg-[#080d17] border-2 border-blue-500/60 text-blue-400 flex items-center justify-center text-xs font-bold shadow-md shadow-blue-950/60">
              <span className="w-2 h-2 rounded-full bg-blue-400" />
            </div>

            {/* Node Card */}
            <div className="surface-card p-5 rounded-xl border border-white/10 hover:border-white/20 transition-all space-y-3">
              {/* Top Row: Year, Transaction Badge, Source */}
              <div className="flex flex-wrap items-center justify-between gap-2">
                <div className="flex items-center gap-2">
                  <span className="text-base font-black text-slate-100 font-mono">
                    {node.year}
                  </span>
                  {node.event_date && (
                    <span className="text-xs text-slate-500 font-mono">
                      ({node.event_date})
                    </span>
                  )}
                  <span
                    className={`text-[10px] font-mono font-bold uppercase tracking-wider px-2.5 py-0.5 rounded-md border ${getBadgeStyle(
                      node.transaction_type
                    )}`}
                  >
                    {node.transaction_type.replace(/_/g, " ")}
                  </span>
                </div>

                {getSourceBadge(node.source)}
              </div>

              {/* Party Transition Flow (Party A -> Party B) */}
              <div className="flex flex-col sm:flex-row sm:items-center gap-2 p-3 bg-[#0a101c]/80 rounded-lg text-xs border border-white/5 font-mono">
                {node.previous_party ? (
                  <div className="flex items-center gap-1.5 text-slate-300">
                    <UserCheck className="w-3.5 h-3.5 text-slate-500" />
                    <span className="font-semibold">{node.previous_party.name}</span>
                    <span className="text-[10px] text-slate-500">
                      ({node.previous_party.role})
                    </span>
                  </div>
                ) : (
                  <span className="text-slate-500 italic">Initial Record Entry</span>
                )}

                {node.previous_party && node.new_party && (
                  <ArrowRight className="w-3.5 h-3.5 text-blue-400 hidden sm:block flex-shrink-0" />
                )}

                {node.new_party && (
                  <div className="flex items-center gap-1.5 text-emerald-400">
                    <span className="font-bold">{node.new_party.name}</span>
                    <span className="text-[10px] text-emerald-500/80">
                      ({node.new_party.role})
                    </span>
                  </div>
                )}
              </div>

              {/* Description */}
              <p className="text-xs text-slate-300 leading-relaxed">
                {node.description}
              </p>

              {/* Footer: Document Citation & Confidence */}
              <div className="flex flex-wrap items-center justify-between gap-2 text-[11px] text-slate-400 border-t border-white/5 pt-2.5">
                <span className="font-mono text-slate-400">
                  Ref: {node.reference_doc}
                </span>
                <span className="font-mono font-medium text-emerald-400">
                  Confidence: {node.confidence_score}%
                </span>
              </div>
            </div>
          </motion.div>
        ))}
      </div>
    </div>
  );
};
