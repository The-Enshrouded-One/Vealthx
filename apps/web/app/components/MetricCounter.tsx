import React from "react";
import { LucideIcon } from "lucide-react";
import { motion } from "framer-motion";

interface MetricCounterProps {
  label: string;
  value: number | string;
  icon: LucideIcon;
  color?: "emerald" | "blue" | "amber" | "violet" | "rose" | "slate";
  subtext?: string;
  delay?: number;
}

export const MetricCounter: React.FC<MetricCounterProps> = ({
  label,
  value,
  icon: Icon,
  color = "blue",
  subtext,
  delay = 0,
}) => {
  const colorMap = {
    emerald: {
      text: "text-emerald-400",
      bg: "bg-emerald-500/10",
      border: "border-emerald-500/20",
    },
    blue: {
      text: "text-blue-400",
      bg: "bg-blue-500/10",
      border: "border-blue-500/20",
    },
    amber: {
      text: "text-amber-400",
      bg: "bg-amber-500/10",
      border: "border-amber-500/20",
    },
    violet: {
      text: "text-purple-400",
      bg: "bg-purple-500/10",
      border: "border-purple-500/20",
    },
    rose: {
      text: "text-rose-400",
      bg: "bg-rose-500/10",
      border: "border-rose-500/20",
    },
    slate: {
      text: "text-slate-300",
      bg: "bg-slate-800/60",
      border: "border-slate-700/40",
    },
  };

  const scheme = colorMap[color];

  return (
    <motion.div
      initial={{ opacity: 0, y: 10 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.3, delay }}
      className="p-3.5 rounded-xl surface-card border border-white/5 flex flex-col justify-between hover:border-white/10 transition-all"
    >
      <div className="flex items-center justify-between gap-2">
        <span className="text-[11px] font-medium text-slate-400 uppercase tracking-wider">
          {label}
        </span>
        <div className={`p-1.5 rounded-lg ${scheme.bg} ${scheme.border} border`}>
          <Icon className={`w-3.5 h-3.5 ${scheme.text}`} />
        </div>
      </div>

      <div className="mt-2 flex items-baseline gap-2">
        <span className={`text-2xl font-bold font-mono tracking-tight ${scheme.text}`}>
          {value}
        </span>
        {subtext && <span className="text-[11px] text-slate-500">{subtext}</span>}
      </div>
    </motion.div>
  );
};
