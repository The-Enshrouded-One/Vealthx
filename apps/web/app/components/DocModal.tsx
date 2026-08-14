import React from "react";
import {
  X,
  BookOpen,
  ShieldCheck,
  Database,
  Layers,
  CheckCircle2,
  Lock,
  ExternalLink,
} from "lucide-react";
import { motion } from "framer-motion";

interface DocModalProps {
  isOpen: boolean;
  onClose: () => void;
}

export const DocModal: React.FC<DocModalProps> = ({ isOpen, onClose }) => {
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
              <BookOpen className="w-5 h-5 text-blue-400" />
              <span>System Documentation & Governance</span>
            </h3>
            <p className="text-xs text-slate-400 mt-0.5">
              Karnataka Ancestral Land Discovery & Cadastral Mapping Architecture.
            </p>
          </div>

          <button
            onClick={onClose}
            className="p-1 rounded-lg text-slate-400 hover:text-slate-100 hover:bg-white/5 transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <div className="space-y-6 text-xs text-slate-300">
          {/* 1. Official Sources */}
          <div className="space-y-2">
            <h4 className="font-bold text-slate-100 text-sm flex items-center gap-2">
              <Database className="w-4 h-4 text-emerald-400" />
              <span>1. Supported Karnataka Revenue & Registration Systems</span>
            </h4>
            <div className="p-4 rounded-xl surface-card border border-white/5 space-y-2">
              <ul className="space-y-1.5 list-disc list-inside text-slate-400 leading-relaxed">
                <li>
                  <strong className="text-slate-200">Bhoomi Live RTC (Pahani):</strong> Column 9 Khatedar names, joint ownership shares, total extent (Acres-Guntas-Annas), and Column 11 encumbrance liabilities.
                </li>
                <li>
                  <strong className="text-slate-200">Bhoomi Mutation Register (MR):</strong> Form 21 mutation orders, inheritance transfers, court decrees, and partition entries.
                </li>
                <li>
                  <strong className="text-slate-200">Kaveri 2.0:</strong> Registered sale deeds, partition deeds, and Encumbrance Certificates (Form 15 & 16) from SRO archives.
                </li>
                <li>
                  <strong className="text-slate-200">Dishank SSLR GIS:</strong> Cadastral plot vector boundaries in WGS84 EPSG:4326.
                </li>
                <li>
                  <strong className="text-slate-200">Nadakacheri AJSK:</strong> Vamsha Vruksha legal heir context and coparcener trees.
                </li>
              </ul>
            </div>
          </div>

          {/* 2. Statutory Legal Disclaimer */}
          <div className="space-y-2">
            <h4 className="font-bold text-slate-100 text-sm flex items-center gap-2">
              <ShieldCheck className="w-4 h-4 text-amber-400" />
              <span>2. Statutory Legal Title Disclaimer</span>
            </h4>
            <div className="p-4 bg-amber-500/10 border border-amber-500/30 rounded-xl text-amber-200 leading-relaxed space-y-2">
              <p>
                <strong>Important:</strong> This application is an automated land-record discovery and research aid. It does not establish, confirm, or determine legal ownership or marketable title.
              </p>
              <p className="text-[11px] text-amber-300">
                Official revenue extracts (certified Bhoomi RTC copies, Form 15 EC) issued by the competent Tahsildar / Sub-Registrar and qualified legal counsel must be consulted for legal opinions and property transactions.
              </p>
            </div>
          </div>

          {/* 3. Entity Resolution & Confidence Engine */}
          <div className="space-y-2">
            <h4 className="font-bold text-slate-100 text-sm flex items-center gap-2">
              <Layers className="w-4 h-4 text-purple-400" />
              <span>3. Transparent Multi-Factor Match Engine</span>
            </h4>
            <div className="p-4 rounded-xl surface-card border border-white/5 space-y-2 leading-relaxed text-slate-400">
              <p>
                Every candidate match is evaluated across 4 weighted factors:
              </p>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 pt-1 font-mono text-[11px]">
                <div className="p-2 rounded-lg bg-white/5 text-slate-200 text-center">
                  Phonetic Name (35%)
                </div>
                <div className="p-2 rounded-lg bg-white/5 text-slate-200 text-center">
                  Location Match (25%)
                </div>
                <div className="p-2 rounded-lg bg-white/5 text-slate-200 text-center">
                  Parent / Lineage (25%)
                </div>
                <div className="p-2 rounded-lg bg-white/5 text-slate-200 text-center">
                  Survey Continuity (15%)
                </div>
              </div>
            </div>
          </div>

          {/* 4. Privacy & Data Minimization */}
          <div className="space-y-2">
            <h4 className="font-bold text-slate-100 text-sm flex items-center gap-2">
              <Lock className="w-4 h-4 text-blue-400" />
              <span>4. Privacy & Data Minimization Architecture</span>
            </h4>
            <p className="text-slate-400 leading-relaxed">
              No mass harvesting or bulk citizen scraping is performed. Searches are strictly on-demand based on explicit user-initiated queries. All session data is stored ephemerally.
            </p>
          </div>
        </div>

        {/* Footer */}
        <div className="pt-4 border-t border-white/10 flex justify-end">
          <button
            onClick={onClose}
            className="px-5 py-2 bg-slate-800 hover:bg-slate-700 text-slate-200 font-semibold rounded-xl transition-colors border border-white/10"
          >
            Close Documentation
          </button>
        </div>
      </motion.div>
    </div>
  );
};
