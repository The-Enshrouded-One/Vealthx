import React from "react";
import { ShieldCheck, ShieldAlert, AlertCircle, HelpCircle } from "lucide-react";

export type ConfidenceTier = "HIGH" | "MEDIUM" | "LOW" | "AMBIGUOUS";

interface ConfidencePillProps {
  confidence: ConfidenceTier | string;
  score?: number;
  label?: string;
  showScore?: boolean;
}

export const ConfidencePill: React.FC<ConfidencePillProps> = ({
  confidence,
  score,
  label,
  showScore = true,
}) => {
  const tier = (confidence || "MEDIUM").toUpperCase() as ConfidenceTier;

  const config = {
    HIGH: {
      bg: "bg-emerald-500/10",
      text: "text-emerald-400",
      border: "border-emerald-500/30",
      icon: ShieldCheck,
      defaultLabel: "High-Confidence Match",
    },
    MEDIUM: {
      bg: "bg-amber-500/10",
      text: "text-amber-400",
      border: "border-amber-500/30",
      icon: ShieldAlert,
      defaultLabel: "Medium-Confidence Match",
    },
    LOW: {
      bg: "bg-rose-500/10",
      text: "text-rose-400",
      border: "border-rose-500/30",
      icon: AlertCircle,
      defaultLabel: "Low-Confidence Match",
    },
    AMBIGUOUS: {
      bg: "bg-purple-500/10",
      text: "text-purple-400",
      border: "border-purple-500/30",
      icon: HelpCircle,
      defaultLabel: "Ambiguous / Multiple Names",
    },
  }[tier] || {
    bg: "bg-slate-800",
    text: "text-slate-300",
    border: "border-slate-700",
    icon: HelpCircle,
    defaultLabel: "Match Candidate",
  };

  const IconComponent = config.icon;

  return (
    <div
      className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-md border text-xs font-semibold tracking-wide ${config.bg} ${config.text} ${config.border}`}
    >
      <IconComponent className="w-3.5 h-3.5 flex-shrink-0" />
      <span>{label || config.defaultLabel}</span>
      {showScore && score !== undefined && (
        <span className="ml-1 pl-1.5 border-l border-white/10 font-mono text-[11px] opacity-90">
          {score.toFixed(1)}%
        </span>
      )}
    </div>
  );
};
