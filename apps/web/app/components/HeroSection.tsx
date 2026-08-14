import React from "react";
import {
  FileText,
  Clock,
  MapPin,
  Layers,
  ShieldAlert,
  ArrowDown,
  Sparkles,
  HelpCircle,
  Zap,
} from "lucide-react";
import { motion } from "framer-motion";

interface HeroSectionProps {
  onLearnMore: () => void;
  onScrollToSearch: () => void;
  onApplyPreset?: (presetKey: string) => void;
}

export const HeroSection: React.FC<HeroSectionProps> = ({
  onLearnMore,
  onScrollToSearch,
  onApplyPreset,
}) => {
  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.1,
      },
    },
  };

  const itemVariants = {
    hidden: { opacity: 0, y: 15 },
    visible: { opacity: 1, y: 0, transition: { duration: 0.4 } },
  };

  return (
    <motion.div
      variants={containerVariants}
      initial="hidden"
      animate="visible"
      className="relative pt-6 pb-4 text-center max-w-5xl mx-auto px-4 sm:px-6"
    >
      {/* Eyebrow badge */}
      <motion.div variants={itemVariants} className="inline-flex items-center gap-2 mb-4">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-blue-500/10 border border-blue-500/20 text-blue-300 text-xs font-mono font-medium shadow-sm">
          <span className="w-1.5 h-1.5 rounded-full bg-blue-400 animate-pulse" />
          <span>KARNATAKA LAND RECORD DISCOVERY</span>
        </div>
      </motion.div>

      {/* Main Title */}
      <motion.h1
        variants={itemVariants}
        className="text-3xl sm:text-5xl md:text-6xl font-bold tracking-tight text-slate-100 max-w-4xl mx-auto leading-[1.12]"
      >
        Trace Your <span className="text-gradient-azure">Ancestral Land</span>
      </motion.h1>

      {/* Subtitle */}
      <motion.p
        variants={itemVariants}
        className="text-sm sm:text-base md:text-lg text-slate-400 max-w-2xl mx-auto mt-4 font-normal leading-relaxed"
      >
        Connect land records, ownership history, and parcel maps across Karnataka&apos;s available official government sources.
      </motion.p>

      {/* Action Buttons */}
      <motion.div variants={itemVariants} className="flex flex-wrap items-center justify-center gap-3 mt-6">
        <button
          onClick={onScrollToSearch}
          className="inline-flex items-center gap-2 px-6 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-500 text-white text-xs sm:text-sm font-semibold shadow-lg shadow-blue-900/30 transition-all hover:scale-[1.02] active:scale-[0.98]"
        >
          <span>Start a Land Trace</span>
          <ArrowDown className="w-4 h-4" />
        </button>

        <button
          onClick={onLearnMore}
          className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl surface-card text-slate-300 hover:text-white text-xs sm:text-sm font-medium border border-white/10 hover:border-white/20 transition-all"
        >
          <HelpCircle className="w-4 h-4 text-slate-400" />
          <span>How It Works</span>
        </button>
      </motion.div>

      {/* Quick Demo Search Presets */}
      {onApplyPreset && (
        <motion.div variants={itemVariants} className="mt-8 flex flex-wrap items-center justify-center gap-2 text-xs">
          <span className="text-slate-500 font-mono flex items-center gap-1">
            <Zap className="w-3.5 h-3.5 text-amber-400" /> Demo Presets:
          </span>
          <button
            onClick={() => onApplyPreset("mandya")}
            className="px-2.5 py-1 rounded-md bg-white/5 hover:bg-white/10 text-slate-300 border border-white/10 hover:border-blue-500/40 text-[11px] transition-colors"
          >
            Kengegowda Ramappa (Palahalli, Mandya)
          </button>
          <button
            onClick={() => onApplyPreset("mysuru")}
            className="px-2.5 py-1 rounded-md bg-white/5 hover:bg-white/10 text-slate-300 border border-white/10 hover:border-blue-500/40 text-[11px] transition-colors"
          >
            Doddaiah Patel (Varuna, Mysuru)
          </button>
          <button
            onClick={() => onApplyPreset("hassan")}
            className="px-2.5 py-1 rounded-md bg-white/5 hover:bg-white/10 text-slate-300 border border-white/10 hover:border-blue-500/40 text-[11px] transition-colors"
          >
            Chikkanna (Hirisave, Hassan)
          </button>
        </motion.div>
      )}

      {/* Four-Pillar Evidence Foundation */}
      <motion.div
        variants={itemVariants}
        className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 text-left max-w-4xl mx-auto mt-8"
      >
        <div className="surface-card p-3.5 rounded-xl border border-white/5 hover:border-blue-500/30 transition-all">
          <div className="flex items-center gap-2 text-blue-400 text-xs font-semibold mb-1">
            <FileText className="w-4 h-4 text-blue-400 flex-shrink-0" />
            <span>Bhoomi RTC Pahani</span>
          </div>
          <p className="text-[11px] text-slate-400 leading-relaxed">
            Khatedar listings, Column 9 ownership, tax extent (A-G-A), and mutation entries.
          </p>
        </div>

        <div className="surface-card p-3.5 rounded-xl border border-white/5 hover:border-emerald-500/30 transition-all">
          <div className="flex items-center gap-2 text-emerald-400 text-xs font-semibold mb-1">
            <Clock className="w-4 h-4 text-emerald-400 flex-shrink-0" />
            <span>Kaveri 2.0 Encumbrance</span>
          </div>
          <p className="text-[11px] text-slate-400 leading-relaxed">
            Registered sale, partition, and inheritance deeds indexed across SRO archives.
          </p>
        </div>

        <div className="surface-card p-3.5 rounded-xl border border-white/5 hover:border-amber-500/30 transition-all">
          <div className="flex items-center gap-2 text-amber-400 text-xs font-semibold mb-1">
            <MapPin className="w-4 h-4 text-amber-400 flex-shrink-0" />
            <span>Nadakacheri Lineage</span>
          </div>
          <p className="text-[11px] text-slate-400 leading-relaxed">
            Vamsha Vruksha genealogical records and coparcener legal heir trees.
          </p>
        </div>

        <div className="surface-card p-3.5 rounded-xl border border-white/5 hover:border-purple-500/30 transition-all">
          <div className="flex items-center gap-2 text-purple-400 text-xs font-semibold mb-1">
            <Layers className="w-4 h-4 text-purple-400 flex-shrink-0" />
            <span>Dishank SSLR GIS</span>
          </div>
          <p className="text-[11px] text-slate-400 leading-relaxed">
            Cadastral plot geometry in EPSG:4326 WGS84 for spatial parcel discovery.
          </p>
        </div>
      </motion.div>
    </motion.div>
  );
};
