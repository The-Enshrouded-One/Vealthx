import React from "react";
import {
  X,
  Search,
  FileText,
  Layers,
  CheckCircle2,
  ShieldAlert,
  Sparkles,
  MapPin,
  Clock,
  Landmark,
  Users,
} from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

interface HowItWorksModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export const HowItWorksModal: React.FC<HowItWorksModalProps> = ({
  isOpen,
  onClose,
}) => {
  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-[#04060a]/80 backdrop-blur-md">
      <motion.div
        initial={{ opacity: 0, scale: 0.95 }}
        animate={{ opacity: 1, scale: 1 }}
        exit={{ opacity: 0, scale: 0.95 }}
        className="surface-panel max-w-3xl w-full p-6 sm:p-8 rounded-2xl border border-white/10 shadow-2xl space-y-6 max-h-[90vh] overflow-y-auto"
      >
        {/* Header */}
        <div className="flex items-center justify-between border-b border-white/10 pb-4">
          <div>
            <h3 className="text-lg font-bold text-slate-100 flex items-center gap-2">
              <Search className="w-5 h-5 text-blue-400" />
              <span>How Ancestral Land Tracing Works</span>
            </h3>
            <p className="text-xs text-slate-400 mt-0.5">
              Automated 17-step Karnataka revenue and cadastral record discovery engine.
            </p>
          </div>

          <button
            onClick={onClose}
            className="p-1 rounded-lg text-slate-400 hover:text-slate-100 hover:bg-white/5 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* 4 Core Discovery Phases */}
        <div className="space-y-3.5 text-xs">
          <div className="flex items-start gap-3.5 p-4 rounded-xl surface-card border border-white/5">
            <div className="w-8 h-8 rounded-xl bg-blue-500/10 text-blue-400 border border-blue-500/30 flex items-center justify-center flex-shrink-0 font-bold font-mono text-sm">
              1
            </div>
            <div className="space-y-1">
              <h4 className="font-bold text-slate-200 text-sm">
                Location Hierarchy & Kannada Name Normalization
              </h4>
              <p className="text-slate-400 leading-relaxed">
                Normalizes district, taluk, hobli, and revenue village codes using official Karnataka Revenue Directory codes. Evaluates name queries using Dravidian phonetic matching across English Romanization and Kannada Unicode script (e.g. `ರಾಮಪ್ಪ` ➔ `Ramappa`).
              </p>
            </div>
          </div>

          <div className="flex items-start gap-3.5 p-4 rounded-xl surface-card border border-white/5">
            <div className="w-8 h-8 rounded-xl bg-emerald-500/10 text-emerald-400 border border-emerald-500/30 flex items-center justify-center flex-shrink-0 font-bold font-mono text-sm">
              2
            </div>
            <div className="space-y-1">
              <h4 className="font-bold text-slate-200 text-sm">
                Bhoomi RTC Pahani & Mutation History (MR) Indexing
              </h4>
              <p className="text-slate-400 leading-relaxed">
                Connects to Bhoomi revenue databases to extract Form 16 Pahani (Column 9 Khatedar listings, Column 10 area in Acres-Guntas-Annas, and Column 11 liabilities). Reconstructs mutation registers (Jameen Joth, inheritance, partition, and court decrees).
              </p>
            </div>
          </div>

          <div className="flex items-start gap-3.5 p-4 rounded-xl surface-card border border-white/5">
            <div className="w-8 h-8 rounded-xl bg-purple-500/10 text-purple-400 border border-purple-500/30 flex items-center justify-center flex-shrink-0 font-bold font-mono text-sm">
              3
            </div>
            <div className="space-y-1">
              <h4 className="font-bold text-slate-200 text-sm">
                Kaveri 2.0 Encumbrance (EC) & Registered Deed Cross-Referencing
              </h4>
              <p className="text-slate-400 leading-relaxed">
                Searches SRO index volumes (Form 15 & 16) to discover registered sale deeds, family settlements, partition deeds, and mortgages executed between 1960 and the present day.
              </p>
            </div>
          </div>

          <div className="flex items-start gap-3.5 p-4 rounded-xl surface-card border border-white/5">
            <div className="w-8 h-8 rounded-xl bg-amber-500/10 text-amber-400 border border-amber-500/30 flex items-center justify-center flex-shrink-0 font-bold font-mono text-sm">
              4
            </div>
            <div className="space-y-1">
              <h4 className="font-bold text-slate-200 text-sm">
                Dishank Spatial Polygon Resolution & Title-Chain Assembly
              </h4>
              <p className="text-slate-400 leading-relaxed">
                Resolves cadastral survey vector polygons into WGS84 coordinates (`EPSG:4326`), correlates genealogical trees from Nadakacheri Vamsha Vruksha, and compiles an evidence-backed chronological title-chain graph.
              </p>
            </div>
          </div>
        </div>

        {/* Footer & Disclaimer */}
        <div className="pt-4 border-t border-white/10 flex flex-col sm:flex-row items-center justify-between gap-3 text-xs">
          <div className="flex items-center gap-2 text-slate-400">
            <ShieldAlert className="w-4 h-4 text-amber-400 flex-shrink-0" />
            <span>Research discovery aid only &mdash; does not determine legal title.</span>
          </div>

          <button
            onClick={onClose}
            className="px-5 py-2 bg-blue-600 hover:bg-blue-500 text-white font-semibold rounded-xl transition-colors shadow-lg shadow-blue-900/30"
          >
            Understood
          </button>
        </div>
      </motion.div>
    </div>
  );
};
