import React from "react";
import { Compass, Sparkles } from "lucide-react";

interface StatusRadarProps {
  statusText?: string;
  subtext?: string;
}

export const StatusRadar: React.FC<StatusRadarProps> = ({
  statusText = "Scanning Karnataka Land Databases",
  subtext = "Bhoomi RTC, Mutation Registers, Kaveri 2.0 Deeds & Dishank GIS",
}) => {
  return (
    <div className="flex flex-col items-center justify-center p-8 text-center space-y-4">
      {/* Radar Animation Node */}
      <div className="relative flex items-center justify-center w-24 h-24">
        <div className="absolute inset-0 rounded-full bg-blue-500/10 border border-blue-500/20 animate-radar-ping" />
        <div className="absolute inset-2 rounded-full bg-emerald-500/5 border border-emerald-500/20 animate-pulse" />
        <div className="w-14 h-14 rounded-2xl bg-[#0e1726] border border-blue-500/40 flex items-center justify-center text-blue-400 shadow-xl shadow-blue-950/50 z-10">
          <Compass className="w-7 h-7 animate-spin [animation-duration:8s]" />
        </div>
      </div>

      <div>
        <h3 className="text-base font-semibold text-slate-100 flex items-center justify-center gap-2">
          <span>{statusText}</span>
          <Sparkles className="w-4 h-4 text-blue-400 animate-pulse" />
        </h3>
        <p className="text-xs text-slate-400 mt-1 max-w-md mx-auto leading-relaxed">
          {subtext}
        </p>
      </div>
    </div>
  );
};
