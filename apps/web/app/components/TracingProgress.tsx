import React from "react";
import { CheckCircle2, Clock, AlertTriangle, Sparkles, Compass, ShieldCheck } from "lucide-react";
import { motion } from "framer-motion";
import { StatusRadar } from "./StatusRadar";

export interface TraceProgressStep {
  id: number;
  label: string;
  sublabel?: string;
  source?: string;
}

interface TracingProgressProps {
  personName: string;
  locationFormatted: string;
  currentStepIndex: number;
  completedSteps: number[];
  steps: TraceProgressStep[];
  onCancel?: () => void;
}

export const TracingProgress: React.FC<TracingProgressProps> = ({
  personName,
  locationFormatted,
  currentStepIndex,
  completedSteps,
  steps,
  onCancel,
}) => {
  return (
    <div className="max-w-2xl mx-auto px-4 py-8 text-center space-y-6">
      {/* Radar scanning beacon */}
      <StatusRadar
        statusText={`Tracing Land Records for ${personName}`}
        subtext={`Resolving official revenue, registration, and cadastral datasets in ${locationFormatted}`}
      />

      {/* Sequential Progress Card */}
      <motion.div
        initial={{ opacity: 0, y: 15 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.3 }}
        className="surface-panel p-6 rounded-2xl border border-white/10 text-left space-y-3.5 shadow-2xl"
      >
        <div className="flex items-center justify-between pb-2 border-b border-white/5 text-xs text-slate-400">
          <span className="font-mono uppercase tracking-wider">Discovery Pipeline Status</span>
          <span className="font-mono text-blue-400">
            {completedSteps.length} of {steps.length} completed
          </span>
        </div>

        <div className="space-y-3">
          {steps.map((step, idx) => {
            const isDone = completedSteps.includes(step.id);
            const isCurrent = currentStepIndex === idx && !isDone;

            return (
              <motion.div
                key={step.id}
                initial={{ opacity: 0, x: -10 }}
                animate={{ opacity: 1, x: 0 }}
                transition={{ delay: idx * 0.05 }}
                className={`flex items-start gap-3 p-2.5 rounded-xl transition-all ${
                  isCurrent
                    ? "bg-blue-500/10 border border-blue-500/30"
                    : isDone
                    ? "bg-white/[0.02]"
                    : "opacity-40"
                }`}
              >
                {/* Status Indicator Icon */}
                <div className="mt-0.5 flex-shrink-0">
                  {isDone ? (
                    <CheckCircle2 className="w-4 h-4 text-emerald-400" />
                  ) : isCurrent ? (
                    <div className="w-4 h-4 rounded-full border-2 border-blue-400 border-t-transparent animate-spin" />
                  ) : (
                    <div className="w-4 h-4 rounded-full border border-slate-700 flex items-center justify-center text-[10px] font-mono text-slate-500">
                      {step.id}
                    </div>
                  )}
                </div>

                <div className="flex-1 min-w-0">
                  <div className="flex items-center justify-between gap-2">
                    <span
                      className={`text-xs font-medium ${
                        isDone
                          ? "text-slate-200"
                          : isCurrent
                          ? "text-blue-300 font-semibold"
                          : "text-slate-500"
                      }`}
                    >
                      {step.label}
                    </span>

                    {step.source && (
                      <span className="text-[10px] font-mono px-1.5 py-0.2 rounded bg-white/5 text-slate-400">
                        {step.source}
                      </span>
                    )}
                  </div>

                  {step.sublabel && (
                    <p className="text-[11px] text-slate-500 mt-0.5 leading-normal">
                      {step.sublabel}
                    </p>
                  )}
                </div>
              </motion.div>
            );
          })}
        </div>
      </motion.div>

      {/* Partial Result & Source Resilience Notice */}
      <motion.div
        initial={{ opacity: 0 }}
        animate={{ opacity: 1 }}
        transition={{ delay: 0.4 }}
        className="p-3.5 surface-card border border-white/5 rounded-xl text-[11px] text-slate-400 flex items-center justify-center gap-2"
      >
        <Sparkles className="w-4 h-4 text-blue-400 flex-shrink-0" />
        <span>
          Partial Result Resilient: If an individual government portal (e.g. Kaveri EC) is offline, the trace automatically continues using all available revenue records.
        </span>
      </motion.div>
    </div>
  );
};
