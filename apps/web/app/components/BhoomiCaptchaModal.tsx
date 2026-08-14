import React, { useState } from "react";
import { ShieldCheck, RefreshCw, AlertCircle, Lock, ArrowRight, X } from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";

interface BhoomiCaptchaModalProps {
  isOpen: boolean;
  captchaImageBase64: string;
  sessionId: string;
  locationSummary: string;
  surveySummary: string;
  onSubmitCaptcha: (captchaText: string) => void;
  onCancel: () => void;
  isLoading: boolean;
  errorMessage?: string | null;
}

export const BhoomiCaptchaModal: React.FC<BhoomiCaptchaModalProps> = ({
  isOpen,
  captchaImageBase64,
  sessionId,
  locationSummary,
  surveySummary,
  onSubmitCaptcha,
  onCancel,
  isLoading,
  errorMessage,
}) => {
  const [captchaInput, setCaptchaInput] = useState("");

  if (!isOpen) return null;

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (captchaInput.trim()) {
      onSubmitCaptcha(captchaInput.trim());
    }
  };

  // Format base64 image src (supports both SVG and PNG data URIs)
  const imageSrc = captchaImageBase64.startsWith("data:")
    ? captchaImageBase64
    : captchaImageBase64.startsWith("PHN2Zy")
    ? `data:image/svg+xml;base64,${captchaImageBase64}`
    : `data:image/png;base64,${captchaImageBase64}`;

  return (
    <AnimatePresence>
      <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/80 backdrop-blur-md">
        <motion.div
          initial={{ opacity: 0, scale: 0.95, y: 10 }}
          animate={{ opacity: 1, scale: 1, y: 0 }}
          exit={{ opacity: 0, scale: 0.95, y: 10 }}
          className="w-full max-w-lg rounded-2xl bg-[#0b0f19] border border-blue-500/30 shadow-2xl shadow-blue-950/60 overflow-hidden"
        >
          {/* Header */}
          <div className="px-6 py-4 border-b border-white/10 bg-gradient-to-r from-blue-950/40 via-[#0d1527] to-slate-900/40 flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="w-9 h-9 rounded-xl bg-blue-500/10 border border-blue-500/30 flex items-center justify-center text-blue-400">
                <ShieldCheck className="w-5 h-5" />
              </div>
              <div>
                <h3 className="text-base font-bold text-white tracking-tight flex items-center gap-2">
                  Official Bhoomi Verification
                  <span className="text-[10px] uppercase font-mono px-2 py-0.5 rounded bg-emerald-500/10 text-emerald-400 border border-emerald-500/30">
                    Live Portal
                  </span>
                </h3>
                <p className="text-xs text-slate-400">
                  Karnataka Revenue Department security challenge
                </p>
              </div>
            </div>
            <button
              onClick={onCancel}
              className="p-1 rounded-lg text-slate-400 hover:text-white hover:bg-white/10 transition-colors"
            >
              <X className="w-5 h-5" />
            </button>
          </div>

          {/* Body */}
          <div className="p-6 space-y-5">
            {/* Target Query Details */}
            <div className="p-3.5 rounded-xl bg-white/[0.03] border border-white/5 space-y-1.5 text-xs">
              <div className="flex justify-between">
                <span className="text-slate-400">Revenue Jurisdiction:</span>
                <span className="font-semibold text-slate-200">{locationSummary}</span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-400">Cadastral Target:</span>
                <span className="font-mono font-bold text-blue-400">{surveySummary}</span>
              </div>
            </div>

            {/* Error Message if previous attempt failed */}
            {errorMessage && (
              <div className="p-3 rounded-xl bg-rose-500/10 border border-rose-500/30 flex items-start gap-2.5 text-xs text-rose-300">
                <AlertCircle className="w-4 h-4 text-rose-400 mt-0.5 flex-shrink-0" />
                <span>{errorMessage}</span>
              </div>
            )}

            {/* Live CAPTCHA Box */}
            <div className="space-y-2">
              <label className="block text-xs font-semibold text-slate-300">
                1. Solve the official government CAPTCHA below:
              </label>
              <div className="p-4 rounded-xl bg-black/60 border border-white/10 flex flex-col items-center justify-center gap-3">
                {captchaImageBase64 ? (
                  <div className="bg-white p-2 rounded-lg shadow-inner">
                    {/* eslint-disable-next-line @next/next/no-img-element */}
                    <img
                      src={imageSrc}
                      alt="Bhoomi Government CAPTCHA"
                      className="h-12 object-contain select-none"
                    />
                  </div>
                ) : (
                  <div className="flex items-center gap-2 text-xs text-slate-400 py-3">
                    <RefreshCw className="w-4 h-4 animate-spin text-blue-400" />
                    <span>Loading security token from Bhoomi...</span>
                  </div>
                )}
                <span className="text-[11px] text-slate-400">
                  Transmitted directly from{" "}
                  <code className="text-blue-300 font-mono">landrecords.karnataka.gov.in</code>
                </span>
              </div>
            </div>

            {/* User Input Form */}
            <form onSubmit={handleSubmit} className="space-y-4">
              <div className="space-y-1.5">
                <label
                  htmlFor="bhoomi-captcha-input"
                  className="block text-xs font-semibold text-slate-300"
                >
                  2. Enter exact CAPTCHA characters:
                </label>
                <input
                  id="bhoomi-captcha-input"
                  type="text"
                  value={captchaInput}
                  onChange={(e) => setCaptchaInput(e.target.value)}
                  placeholder="Enter characters shown above..."
                  autoFocus
                  required
                  disabled={isLoading}
                  className="w-full px-4 py-3 rounded-xl bg-white/[0.04] border border-blue-500/40 text-slate-100 placeholder-slate-500 text-sm font-mono tracking-widest text-center uppercase focus:outline-none focus:ring-2 focus:ring-blue-500/50 transition-all"
                />
              </div>

              {/* Action Buttons */}
              <div className="flex items-center gap-3 pt-2">
                <button
                  type="button"
                  onClick={onCancel}
                  disabled={isLoading}
                  className="w-1/3 py-2.5 rounded-xl border border-white/10 bg-white/5 hover:bg-white/10 text-xs font-semibold text-slate-300 transition-colors"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  disabled={isLoading || !captchaInput.trim()}
                  className="w-2/3 py-2.5 rounded-xl bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 disabled:opacity-50 disabled:cursor-not-allowed text-xs font-bold text-white shadow-lg shadow-blue-900/40 transition-all flex items-center justify-center gap-2"
                >
                  {isLoading ? (
                    <>
                      <RefreshCw className="w-4 h-4 animate-spin" />
                      <span>Fetching Bhoomi RTC...</span>
                    </>
                  ) : (
                    <>
                      <span>Verify & Retrieve Pahani</span>
                      <ArrowRight className="w-4 h-4" />
                    </>
                  )}
                </button>
              </div>
            </form>
          </div>
        </motion.div>
      </div>
    </AnimatePresence>
  );
};
