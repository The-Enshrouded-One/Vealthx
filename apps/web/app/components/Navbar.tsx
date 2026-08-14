import React, { useState } from "react";
import { Compass, BookOpen, ShieldCheck, HelpCircle, History, Download, Radio, Menu, X, Sparkles, Layers } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

interface NavbarProps {
  onNavigate: (tab: "discover" | "history" | "docs" | "how-it-works") => void;
  activeTab: string;
  isDemoMode: boolean;
  onToggleDemoMode: () => void;
  hasActiveSession?: boolean;
  onOpenExport?: () => void;
}

export const Navbar: React.FC<NavbarProps> = ({
  onNavigate,
  activeTab,
  isDemoMode,
  onToggleDemoMode,
  hasActiveSession = false,
  onOpenExport,
}) => {
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  const navItems = [
    { id: "discover", label: "Trace Discovery", icon: Compass },
    { id: "how-it-works", label: "Methodology", icon: HelpCircle },
    { id: "docs", label: "Sources & Governance", icon: BookOpen },
    { id: "history", label: "Search History", icon: History },
  ];

  return (
    <header className="sticky top-0 z-50 w-full border-b border-white/5 bg-[#06090e]/85 backdrop-blur-xl transition-all">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo & Title */}
          <div
            className="flex items-center gap-3 cursor-pointer group select-none"
            onClick={() => onNavigate("discover")}
          >
            <div className="w-9 h-9 rounded-xl bg-blue-500/10 border border-blue-500/30 flex items-center justify-center text-blue-400 group-hover:border-blue-400 group-hover:bg-blue-500/20 transition-all shadow-md shadow-blue-950/40">
              <Compass className="w-5 h-5 transition-transform group-hover:rotate-45 duration-300" />
            </div>
            <div>
              <div className="flex items-center gap-2">
                <span className="font-bold text-slate-100 text-sm tracking-tight group-hover:text-white transition-colors">
                  Ancestral Land Trace
                </span>
                <span className="text-[9px] font-mono font-semibold uppercase tracking-wider px-1.5 py-0.5 rounded bg-blue-500/10 text-blue-400 border border-blue-500/20">
                  Karnataka SSLR
                </span>
              </div>
              <p className="text-[11px] text-slate-400 font-normal">
                Land Records & Cadastral Mapping
              </p>
            </div>
          </div>

          {/* Center Navigation Links (Desktop) */}
          <nav className="hidden md:flex items-center space-x-1" aria-label="Main Navigation">
            {navItems.map((item) => {
              const isActive = activeTab === item.id;
              const Icon = item.icon;
              return (
                <button
                  key={item.id}
                  onClick={() => onNavigate(item.id as any)}
                  className={`relative px-3.5 py-1.5 text-xs font-medium rounded-lg transition-all flex items-center gap-1.5 ${
                    isActive
                      ? "text-slate-100 font-semibold"
                      : "text-slate-400 hover:text-slate-200 hover:bg-white/5"
                  }`}
                >
                  <Icon className={`w-3.5 h-3.5 ${isActive ? "text-blue-400" : "text-slate-400"}`} />
                  <span>{item.label}</span>
                  {isActive && (
                    <motion.div
                      layoutId="activeNavIndicator"
                      className="absolute inset-0 bg-white/5 border border-white/10 rounded-lg -z-10 shadow-sm"
                      transition={{ type: "spring", stiffness: 400, damping: 30 }}
                    />
                  )}
                </button>
              );
            })}
          </nav>

          {/* Right Action Tools: Live/Demo Switch & Export Button */}
          <div className="flex items-center gap-3">
            {/* Quick Export Trigger if results exist */}
            {hasActiveSession && onOpenExport && (
              <button
                onClick={onOpenExport}
                className="hidden sm:inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-blue-600/20 hover:bg-blue-600/30 text-blue-300 border border-blue-500/30 text-xs font-medium transition-all"
              >
                <Download className="w-3.5 h-3.5" />
                <span>Export Package</span>
              </button>
            )}

            {/* Live / Demo Mode Switcher */}
            <button
              onClick={onToggleDemoMode}
              title="Click to toggle between Demo Dataset and Live API connection mode"
              className={`inline-flex items-center gap-2 px-3 py-1.5 rounded-lg text-xs font-mono transition-all border ${
                isDemoMode
                  ? "bg-amber-500/10 text-amber-300 border-amber-500/30 hover:bg-amber-500/20"
                  : "bg-emerald-500/10 text-emerald-300 border-emerald-500/30 hover:bg-emerald-500/20"
              }`}
            >
              <span
                className={`w-2 h-2 rounded-full ${
                  isDemoMode ? "bg-amber-400 animate-pulse" : "bg-emerald-400"
                }`}
              />
              <span className="font-semibold text-[11px]">
                {isDemoMode ? "DEMO DATA MODE" : "LIVE API READY"}
              </span>
            </button>

            {/* Mobile Hamburger Menu Toggle */}
            <button
              onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
              className="md:hidden p-2 rounded-lg text-slate-400 hover:text-slate-100 hover:bg-white/5 transition-colors"
              aria-label="Toggle navigation menu"
            >
              {mobileMenuOpen ? <X className="w-5 h-5" /> : <Menu className="w-5 h-5" />}
            </button>
          </div>
        </div>
      </div>

      {/* Mobile Drawer */}
      <AnimatePresence>
        {mobileMenuOpen && (
          <motion.div
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: "auto" }}
            exit={{ opacity: 0, height: 0 }}
            className="md:hidden border-t border-white/5 bg-[#0b111b] px-4 py-3 space-y-1"
          >
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => {
                    onNavigate(item.id as any);
                    setMobileMenuOpen(false);
                  }}
                  className={`w-full flex items-center gap-2.5 px-3 py-2 text-xs font-medium rounded-lg transition-colors ${
                    isActive
                      ? "bg-blue-600/20 text-blue-300 border border-blue-500/30"
                      : "text-slate-300 hover:bg-white/5"
                  }`}
                >
                  <Icon className="w-4 h-4 text-slate-400" />
                  <span>{item.label}</span>
                </button>
              );
            })}
          </motion.div>
        )}
      </AnimatePresence>
    </header>
  );
};
