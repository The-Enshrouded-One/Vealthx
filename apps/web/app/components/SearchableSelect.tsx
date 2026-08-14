import React, { useState, useRef, useEffect } from "react";
import { ChevronDown, Search, Check, Loader2, X } from "lucide-react";

export interface LocationOption {
  code: string;
  name: string;
  name_kannada?: string;
}

interface SearchableSelectProps {
  label: string;
  kannadaLabel?: string;
  placeholder?: string;
  value?: string;
  options: LocationOption[];
  onChange: (code: string) => void;
  disabled?: boolean;
  loading?: boolean;
  loadingText?: string;
  disabledText?: string;
  required?: boolean;
}

export const SearchableSelect: React.FC<SearchableSelectProps> = ({
  label,
  kannadaLabel,
  placeholder = "-- Select --",
  value = "",
  options = [],
  onChange,
  disabled = false,
  loading = false,
  loadingText = "Loading...",
  disabledText = "-- Select Previous First --",
  required = false,
}) => {
  const [isOpen, setIsOpen] = useState(false);
  const [searchTerm, setSearchTerm] = useState("");
  const containerRef = useRef<HTMLDivElement>(null);
  const searchInputRef = useRef<HTMLInputElement>(null);

  const selectedOption = options.find((opt) => opt.code === value);

  // Close when clicking outside
  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(e.target as Node)) {
        setIsOpen(false);
      }
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  // Auto-focus search input when opening
  useEffect(() => {
    if (isOpen && searchInputRef.current) {
      setTimeout(() => {
        searchInputRef.current?.focus();
      }, 50);
    } else {
      setSearchTerm("");
    }
  }, [isOpen]);

  const filteredOptions = options.filter((opt) => {
    if (!searchTerm.trim()) return true;
    const term = searchTerm.toLowerCase();
    return (
      opt.name.toLowerCase().includes(term) ||
      (opt.name_kannada && opt.name_kannada.includes(term)) ||
      opt.code.includes(term)
    );
  });

  const handleSelect = (code: string) => {
    onChange(code);
    setIsOpen(false);
    setSearchTerm("");
  };

  return (
    <div ref={containerRef} className="space-y-1.5 relative">
      <div className="flex items-center justify-between">
        <label className="block text-[11px] font-semibold text-slate-300">
          {label} {kannadaLabel ? `(${kannadaLabel})` : ""}{" "}
          {required && <span className="text-rose-400">*</span>}
        </label>
        {loading && <Loader2 className="w-3 h-3 text-blue-400 animate-spin" />}
      </div>

      {/* Trigger Button */}
      <button
        type="button"
        disabled={disabled || loading}
        onClick={() => setIsOpen(!isOpen)}
        className={`w-full flex items-center justify-between px-3 py-2.5 rounded-xl bg-white/[0.04] border text-xs text-left transition-all ${
          isOpen
            ? "border-blue-500/60 ring-1 ring-blue-500/30 bg-blue-950/20"
            : "border-white/10 hover:border-white/20"
        } ${
          disabled || loading
            ? "opacity-40 cursor-not-allowed text-slate-500"
            : "text-slate-100 cursor-pointer"
        }`}
      >
        <span className="truncate pr-2">
          {loading
            ? loadingText
            : disabled
            ? disabledText
            : selectedOption
            ? `${selectedOption.name} ${
                selectedOption.name_kannada ? `(${selectedOption.name_kannada})` : ""
              }`
            : placeholder}
        </span>
        <ChevronDown
          className={`w-3.5 h-3.5 text-slate-400 shrink-0 transition-transform ${
            isOpen ? "rotate-180 text-blue-400" : ""
          }`}
        />
      </button>

      {/* Compact Popover Dropdown (Never covers whole screen) */}
      {isOpen && !disabled && (
        <div className="absolute left-0 top-full z-50 mt-1.5 w-full min-w-[220px] rounded-xl bg-[#0a0f1d] border border-white/15 shadow-2xl shadow-black/80 backdrop-blur-2xl overflow-hidden animate-in fade-in zoom-in-95 duration-100">
          {/* Quick Search Header */}
          <div className="p-2 border-b border-white/10 bg-white/[0.02]">
            <div className="relative flex items-center">
              <Search className="w-3.5 h-3.5 text-slate-400 absolute left-2.5 pointer-events-none" />
              <input
                ref={searchInputRef}
                type="text"
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                placeholder={`Search ${label.toLowerCase()}...`}
                className="w-full pl-8 pr-7 py-1.5 rounded-lg bg-white/[0.06] border border-white/10 text-slate-100 placeholder-slate-500 text-xs focus:outline-none focus:border-blue-500/50"
              />
              {searchTerm && (
                <button
                  type="button"
                  onClick={() => setSearchTerm("")}
                  className="absolute right-2 text-slate-400 hover:text-slate-200"
                >
                  <X className="w-3 h-3" />
                </button>
              )}
            </div>
          </div>

          {/* Scrollable Compact List (max height 220px) */}
          <div className="max-h-56 overflow-y-auto p-1 space-y-0.5 custom-scrollbar">
            {filteredOptions.length === 0 ? (
              <div className="px-3 py-4 text-center text-xs text-slate-500">
                No matching {label.toLowerCase()} found
              </div>
            ) : (
              filteredOptions.map((opt) => {
                const isSelected = opt.code === value;
                return (
                  <button
                    key={opt.code}
                    type="button"
                    onClick={() => handleSelect(opt.code)}
                    className={`w-full flex items-center justify-between px-3 py-2 rounded-lg text-xs transition-colors text-left ${
                      isSelected
                        ? "bg-blue-600/30 text-blue-200 font-semibold border border-blue-500/30"
                        : "text-slate-300 hover:bg-white/[0.08] hover:text-white"
                    }`}
                  >
                    <span className="truncate">
                      {opt.name}{" "}
                      {opt.name_kannada && (
                        <span className="text-[11px] text-slate-400 font-normal ml-1">
                          ({opt.name_kannada})
                        </span>
                      )}
                    </span>
                    {isSelected && <Check className="w-3.5 h-3.5 text-blue-400 shrink-0 ml-2" />}
                  </button>
                );
              })
            )}
          </div>

          {/* Footer count indicator */}
          <div className="px-3 py-1.5 bg-white/[0.02] border-t border-white/5 text-[10px] text-slate-500 flex justify-between">
            <span>{filteredOptions.length} options</span>
            <span className="font-mono text-slate-600">Bhoomi LGD</span>
          </div>
        </div>
      )}
    </div>
  );
};
