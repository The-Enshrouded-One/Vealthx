import React from "react";
import { CheckCircle2, Link2, Sparkles, AlertTriangle } from "lucide-react";

export type FactCategory =
  | "RECORDED_FACT"
  | "RECORDED FACT"
  | "MATCHED_INFO"
  | "MATCHED INFORMATION"
  | "INFERENCE"
  | "MISSING_INFO"
  | "MISSING INFORMATION";

interface FactBadgeProps {
  category?: FactCategory | string;
  type?: FactCategory | string;
  text?: string;
  size?: "sm" | "md";
  showTooltip?: boolean;
}

export const FactBadge: React.FC<FactBadgeProps> = ({
  category,
  type,
  text,
  size = "sm",
  showTooltip = false,
}) => {
  const cat = (category || type || "RECORDED_FACT").toUpperCase();
  const isSmall = size === "sm";

  if (cat.includes("RECORDED")) {
    return (
      <span
        title={showTooltip ? "Official Karnataka revenue/registration record verified directly from official source" : undefined}
        className={`inline-flex items-center gap-1 font-mono font-medium rounded-md uppercase tracking-wider transition-colors ${
          isSmall ? "px-2 py-0.5 text-[10px]" : "px-2.5 py-1 text-xs"
        } bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 hover:bg-emerald-500/20`}
      >
        <CheckCircle2 className={isSmall ? "w-3 h-3 text-emerald-400" : "w-3.5 h-3.5 text-emerald-400"} />
        <span>{text || "RECORDED FACT"}</span>
      </span>
    );
  }

  if (cat.includes("MATCHED")) {
    return (
      <span
        title={showTooltip ? "Correlated record candidate matched using multi-factor identity and location algorithms" : undefined}
        className={`inline-flex items-center gap-1 font-mono font-medium rounded-md uppercase tracking-wider transition-colors ${
          isSmall ? "px-2 py-0.5 text-[10px]" : "px-2.5 py-1 text-xs"
        } bg-blue-500/10 text-blue-400 border border-blue-500/30 hover:bg-blue-500/20`}
      >
        <Link2 className={isSmall ? "w-3 h-3 text-blue-400" : "w-3.5 h-3.5 text-blue-400"} />
        <span>{text || "MATCHED INFO"}</span>
      </span>
    );
  }

  if (cat.includes("INFERENCE")) {
    return (
      <span
        title={showTooltip ? "Algorithmic inference or spatial approximation — not explicitly stated in source deed" : undefined}
        className={`inline-flex items-center gap-1 font-mono font-medium rounded-md uppercase tracking-wider transition-colors ${
          isSmall ? "px-2 py-0.5 text-[10px]" : "px-2.5 py-1 text-xs"
        } bg-amber-500/10 text-amber-400 border border-amber-500/30 hover:bg-amber-500/20`}
      >
        <Sparkles className={isSmall ? "w-3 h-3 text-amber-400" : "w-3.5 h-3.5 text-amber-400"} />
        <span>{text || "SYSTEM INFERENCE"}</span>
      </span>
    );
  }

  return (
    <span
      title={showTooltip ? "Information unavailable in indexed records or source portal temporarily inaccessible" : undefined}
      className={`inline-flex items-center gap-1 font-mono font-medium rounded-md uppercase tracking-wider transition-colors ${
        isSmall ? "px-2 py-0.5 text-[10px]" : "px-2.5 py-1 text-xs"
      } bg-rose-500/10 text-rose-400 border border-rose-500/30 hover:bg-rose-500/20`}
    >
      <AlertTriangle className={isSmall ? "w-3 h-3 text-rose-400" : "w-3.5 h-3.5 text-rose-400"} />
      <span>{text || "MISSING DATA"}</span>
    </span>
  );
};

