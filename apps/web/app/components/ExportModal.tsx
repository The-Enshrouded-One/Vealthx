import React, { useState } from "react";
import {
  X,
  Download,
  FileText,
  Layers,
  Globe,
  Printer,
  Check,
  Copy,
  ShieldAlert,
  Sparkles,
} from "lucide-react";
import { motion } from "framer-motion";

interface ExportModalProps {
  isOpen: boolean;
  onClose: () => void;
  personName: string;
  sessionId?: string;
  onDownload: (format: "pdf" | "html" | "geojson" | "kml") => void;
}

export const ExportModal: React.FC<ExportModalProps> = ({
  isOpen,
  onClose,
  personName,
  sessionId = "demo-trace-session-2026",
  onDownload,
}) => {
  const [copied, setCopied] = useState(false);

  if (!isOpen) return null;

  const handleCopyLink = () => {
    navigator.clipboard.writeText(window.location.href);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-[#04060a]/80 backdrop-blur-md">
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        exit={{ opacity: 0, scale: 0.95 }}
        className="surface-panel max-w-xl w-full p-6 rounded-2xl border border-white/10 shadow-2xl space-y-6"
      >
        {/* Header */}
        <div className="flex items-center justify-between border-b border-white/10 pb-4">
          <div>
            <h3 className="text-base font-bold text-slate-100 flex items-center gap-2">
              <Download className="w-4 h-4 text-blue-400" />
              <span>Export Land Discovery Research Package</span>
            </h3>
            <p className="text-xs text-slate-400 mt-0.5 font-mono">
              Trace Target: {personName} &bull; ID: {sessionId.substring(0, 16)}
            </p>
          </div>

          <button
            onClick={onClose}
            className="p-1 rounded-lg text-slate-400 hover:text-slate-100 hover:bg-white/5 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* 4 Export Formats Grid */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
          {/* PDF Report */}
          <button
            onClick={() => onDownload("pdf")}
            className="p-4 rounded-xl surface-card border border-white/5 hover:border-blue-500/40 text-left transition-all group"
          >
            <div className="flex items-center justify-between mb-2">
              <div className="p-2 rounded-lg bg-blue-500/10 text-blue-400 group-hover:bg-blue-500/20">
                <FileText className="w-4 h-4" />
              </div>
              <span className="text-[10px] font-mono font-semibold px-2 py-0.5 rounded bg-blue-500/10 text-blue-300">
                PDF
              </span>
            </div>
            <h4 className="text-xs font-bold text-slate-100 group-hover:text-blue-300 transition-colors">
              Comprehensive Evidence Dossier
            </h4>
            <p className="text-[11px] text-slate-400 mt-1 leading-normal">
              16-section report with Bhoomi RTC, Kaveri deeds, title-chain timeline, and fact badges.
            </p>
          </button>

          {/* HTML Report */}
          <button
            onClick={() => onDownload("html")}
            className="p-4 rounded-xl surface-card border border-white/5 hover:border-emerald-500/40 text-left transition-all group"
          >
            <div className="flex items-center justify-between mb-2">
              <div className="p-2 rounded-lg bg-emerald-500/10 text-emerald-400 group-hover:bg-emerald-500/20">
                <Printer className="w-4 h-4" />
              </div>
              <span className="text-[10px] font-mono font-semibold px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-300">
                HTML
              </span>
            </div>
            <h4 className="text-xs font-bold text-slate-100 group-hover:text-emerald-300 transition-colors">
              Print-Ready Web Report
            </h4>
            <p className="text-[11px] text-slate-400 mt-1 leading-normal">
              Standalone responsive HTML with active source hyperlinks for offline review.
            </p>
          </button>

          {/* GeoJSON */}
          <button
            onClick={() => onDownload("geojson")}
            className="p-4 rounded-xl surface-card border border-white/5 hover:border-purple-500/40 text-left transition-all group"
          >
            <div className="flex items-center justify-between mb-2">
              <div className="p-2 rounded-lg bg-purple-500/10 text-purple-400 group-hover:bg-purple-500/20">
                <Layers className="w-4 h-4" />
              </div>
              <span className="text-[10px] font-mono font-semibold px-2 py-0.5 rounded bg-purple-500/10 text-purple-300">
                GEOJSON
              </span>
            </div>
            <h4 className="text-xs font-bold text-slate-100 group-hover:text-purple-300 transition-colors">
              Cadastral Vectors (GIS)
            </h4>
            <p className="text-[11px] text-slate-400 mt-1 leading-normal">
              WGS84 EPSG:4326 FeatureCollection compatible with QGIS, ArcGIS, and Leaflet.
            </p>
          </button>

          {/* Google Earth KML */}
          <button
            onClick={() => onDownload("kml")}
            className="p-4 rounded-xl surface-card border border-white/5 hover:border-amber-500/40 text-left transition-all group"
          >
            <div className="flex items-center justify-between mb-2">
              <div className="p-2 rounded-lg bg-amber-500/10 text-amber-400 group-hover:bg-amber-500/20">
                <Globe className="w-4 h-4" />
              </div>
              <span className="text-[10px] font-mono font-semibold px-2 py-0.5 rounded bg-amber-500/10 text-amber-300">
                KML
              </span>
            </div>
            <h4 className="text-xs font-bold text-slate-100 group-hover:text-amber-300 transition-colors">
              Google Earth KML
            </h4>
            <p className="text-[11px] text-slate-400 mt-1 leading-normal">
              Cadastral boundaries formatted for Google Earth 3D satellite inspection.
            </p>
          </button>
        </div>

        {/* Copy Shareable Link */}
        <div className="p-3 bg-[#080d16] rounded-xl border border-white/5 flex items-center justify-between gap-3 text-xs">
          <span className="text-slate-400 font-mono text-[11px] truncate">
            {typeof window !== "undefined" ? window.location.href : "https://karnataka-land-trace.gov.in"}
          </span>

          <button
            onClick={handleCopyLink}
            className="flex-shrink-0 inline-flex items-center gap-1 px-2.5 py-1 rounded-md bg-white/5 hover:bg-white/10 text-slate-200 font-mono text-[11px] border border-white/10 transition-colors"
          >
            {copied ? <Check className="w-3 h-3 text-emerald-400" /> : <Copy className="w-3 h-3" />}
            <span>{copied ? "Copied" : "Copy Link"}</span>
          </button>
        </div>

        {/* Statutory Legal Disclaimer */}
        <div className="pt-3 border-t border-white/10 flex items-center justify-between text-[11px] text-slate-400">
          <div className="flex items-center gap-1.5">
            <ShieldAlert className="w-3.5 h-3.5 text-amber-400 flex-shrink-0" />
            <span>Research aid export &mdash; does not determine legal title.</span>
          </div>

          <button
            onClick={onClose}
            className="px-4 py-1.5 rounded-lg bg-white/5 hover:bg-white/10 text-slate-200 font-medium transition-colors"
          >
            Close
          </button>
        </div>
      </motion.div>
    </div>
  );
};
