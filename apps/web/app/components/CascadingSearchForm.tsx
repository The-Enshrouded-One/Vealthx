import React, { useState, useEffect } from "react";
import {
  Search,
  MapPin,
  User,
  Layers,
  HelpCircle,
  AlertCircle,
  RefreshCw,
} from "lucide-react";
import { SearchableSelect, LocationOption } from "./SearchableSelect";

export interface SearchFormData {
  person_name: string;
  aliases: string;
  district: string;
  district_code?: string;
  taluk: string;
  taluk_code?: string;
  hobli: string;
  hobli_code?: string;
  village: string;
  village_code?: string;
  parent_name: string;
  ownership_period: string;
  knows_survey: boolean;
  survey_number: string;
  hissa_number: string;
  gsc_application_number?: string;
}

interface CascadingSearchFormProps {
  onSearch: (data: SearchFormData) => void;
  onHowItWorks: () => void;
  isSubmitting?: boolean;
  initialData?: SearchFormData;
  isDemoMode?: boolean;
}

export const CascadingSearchForm: React.FC<CascadingSearchFormProps> = ({
  onSearch,
  onHowItWorks,
  isSubmitting = false,
  initialData,
  isDemoMode = false,
}) => {
  const [formData, setFormData] = useState<SearchFormData>(() => {
    if (initialData) return initialData;
    if (isDemoMode) {
      return {
        person_name: "Kengegowda Ramappa",
        aliases: "K. Ramappa, ರಾಮಪ್ಪ",
        district: "MANDYA",
        district_code: "22",
        taluk: "SRIRANGAPATNA",
        taluk_code: "4",
        hobli: "BELAGOLA",
        hobli_code: "5",
        village: "PALAHALLI",
        village_code: "17",
        parent_name: "Kengegowda",
        ownership_period: "1958 - 2004",
        knows_survey: true,
        survey_number: "45",
        hissa_number: "1",
        gsc_application_number: "",
      };
    }
    // Live Mode starts completely clean
    return {
      person_name: "",
      aliases: "",
      district: "",
      district_code: "",
      taluk: "",
      taluk_code: "",
      hobli: "",
      hobli_code: "",
      village: "",
      village_code: "",
      parent_name: "",
      ownership_period: "",
      knows_survey: true,
      survey_number: "",
      hissa_number: "1",
      gsc_application_number: "",
    };
  });

  // Dynamic Location Options from Authoritative Bhoomi API
  const [districts, setDistricts] = useState<LocationOption[]>([]);
  const [taluks, setTaluks] = useState<LocationOption[]>([]);
  const [hoblis, setHoblis] = useState<LocationOption[]>([]);
  const [villages, setVillages] = useState<LocationOption[]>([]);

  // Loading & Error States
  const [loadingDistricts, setLoadingDistricts] = useState(false);
  const [loadingTaluks, setLoadingTaluks] = useState(false);
  const [loadingHoblis, setLoadingHoblis] = useState(false);
  const [loadingVillages, setLoadingVillages] = useState(false);
  const [locationError, setLocationError] = useState<string | null>(null);

  // 1. Fetch Official Districts on Mount
  const fetchDistricts = async () => {
    setLoadingDistricts(true);
    setLocationError(null);
    try {
      const res = await fetch("http://127.0.0.1:8000/api/v1/locations/districts");
      if (!res.ok) throw new Error("Failed to connect to Bhoomi location service");
      const data = await res.json();
      if (data.status === "success" && Array.isArray(data.data)) {
        setDistricts(data.data);
      }
    } catch (err: any) {
      setLocationError(err.message || "Official location data could not be loaded.");
    } finally {
      setLoadingDistricts(false);
    }
  };

  useEffect(() => {
    fetchDistricts();
  }, []);

  // Sync if initialData changes
  useEffect(() => {
    if (initialData) {
      setFormData(initialData);
    }
  }, [initialData]);

  // 2. Handle District Change
  const handleDistrictChange = async (distCode: string) => {
    const selectedDist = districts.find((d) => d.code === distCode);
    const distName = selectedDist ? selectedDist.name : "";

    setFormData((prev) => ({
      ...prev,
      district: distName,
      district_code: distCode,
      taluk: "",
      taluk_code: "",
      hobli: "",
      hobli_code: "",
      village: "",
      village_code: "",
    }));

    setTaluks([]);
    setHoblis([]);
    setVillages([]);

    if (!distCode) return;

    setLoadingTaluks(true);
    setLocationError(null);
    try {
      const res = await fetch(`http://127.0.0.1:8000/api/v1/locations/taluks?district_code=${distCode}`);
      if (!res.ok) throw new Error(`Failed to load taluks for district code ${distCode}`);
      const data = await res.json();
      if (data.status === "success" && Array.isArray(data.data)) {
        setTaluks(data.data);
      }
    } catch (err: any) {
      setLocationError(err.message || "Failed to load taluks from official portal.");
    } finally {
      setLoadingTaluks(false);
    }
  };

  // 3. Handle Taluk Change
  const handleTalukChange = async (talukCode: string) => {
    const selectedTaluk = taluks.find((t) => t.code === talukCode);
    const talukName = selectedTaluk ? selectedTaluk.name : "";

    setFormData((prev) => ({
      ...prev,
      taluk: talukName,
      taluk_code: talukCode,
      hobli: "",
      hobli_code: "",
      village: "",
      village_code: "",
    }));

    setHoblis([]);
    setVillages([]);

    if (!talukCode || !formData.district_code) return;

    setLoadingHoblis(true);
    setLocationError(null);
    try {
      const res = await fetch(
        `http://127.0.0.1:8000/api/v1/locations/hoblis?district_code=${formData.district_code}&taluk_code=${talukCode}`
      );
      if (!res.ok) throw new Error(`Failed to load hoblis for taluk code ${talukCode}`);
      const data = await res.json();
      if (data.status === "success" && Array.isArray(data.data)) {
        setHoblis(data.data);
      }
    } catch (err: any) {
      setLocationError(err.message || "Failed to load hoblis from official portal.");
    } finally {
      setLoadingHoblis(false);
    }
  };

  // 4. Handle Hobli Change
  const handleHobliChange = async (hobliCode: string) => {
    const selectedHobli = hoblis.find((h) => h.code === hobliCode);
    const hobliName = selectedHobli ? selectedHobli.name : "";

    setFormData((prev) => ({
      ...prev,
      hobli: hobliName,
      hobli_code: hobliCode,
      village: "",
      village_code: "",
    }));

    setVillages([]);

    if (!hobliCode || !formData.district_code || !formData.taluk_code) return;

    setLoadingVillages(true);
    setLocationError(null);
    try {
      const res = await fetch(
        `http://127.0.0.1:8000/api/v1/locations/villages?district_code=${formData.district_code}&taluk_code=${formData.taluk_code}&hobli_code=${hobliCode}`
      );
      if (!res.ok) throw new Error(`Failed to load villages for hobli code ${hobliCode}`);
      const data = await res.json();
      if (data.status === "success" && Array.isArray(data.data)) {
        setVillages(data.data);
      }
    } catch (err: any) {
      setLocationError(err.message || "Failed to load villages from official portal.");
    } finally {
      setLoadingVillages(false);
    }
  };

  // 5. Handle Village Change
  const handleVillageChange = (villageCode: string) => {
    const selectedVillage = villages.find((v) => v.code === villageCode);
    const villageName = selectedVillage ? selectedVillage.name : "";

    setFormData((prev) => ({
      ...prev,
      village: villageName,
      village_code: villageCode,
    }));
  };

  const isFormValid = Boolean(
    formData.district_code &&
    formData.taluk_code &&
    formData.hobli_code &&
    formData.village_code &&
    formData.survey_number.trim()
  );

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!isFormValid && !isDemoMode) {
      return;
    }
    onSearch(formData);
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      {/* Mode Banner Indicator */}
      <div className="flex items-center justify-between p-3 rounded-xl bg-white/[0.02] border border-white/10 text-xs">
        <div className="flex items-center gap-2">
          {isDemoMode ? (
            <>
              <span className="w-2 h-2 rounded-full bg-amber-400 animate-pulse" />
              <span className="font-semibold text-amber-300 font-mono">DEMO DATA MODE</span>
              <span className="text-slate-400">— Offline simulation for instant exploration</span>
            </>
          ) : (
            <>
              <span className="w-2 h-2 rounded-full bg-emerald-400" />
              <span className="font-semibold text-emerald-300 font-mono">LIVE BHOOMI API MODE</span>
              <span className="text-slate-400">— Connects directly to Karnataka Bhoomi portal</span>
            </>
          )}
        </div>
        {!isDemoMode && (
          <span className="text-[11px] text-blue-400 font-mono">
            Mandatory: District, Taluk, Hobli, Village, Survey No
          </span>
        )}
      </div>

      {/* Location Hierarchy Network Error Banner */}
      {locationError && (
        <div className="p-4 rounded-xl bg-rose-500/10 border border-rose-500/30 flex items-center justify-between gap-3 text-xs text-rose-300">
          <div className="flex items-center gap-2">
            <AlertCircle className="w-4 h-4 text-rose-400 shrink-0" />
            <span>{locationError}</span>
          </div>
          <button
            type="button"
            onClick={fetchDistricts}
            className="px-3 py-1.5 rounded-lg bg-rose-500/20 hover:bg-rose-500/30 text-rose-200 text-xs font-semibold flex items-center gap-1.5 transition-colors shrink-0"
          >
            <RefreshCw className="w-3.5 h-3.5" />
            <span>Retry</span>
          </button>
        </div>
      )}

      {/* 1. Target Person Details */}
      <div className="p-5 rounded-2xl bg-[#090d18] border border-white/10 space-y-4">
        <div className="flex items-center gap-2 pb-2 border-b border-white/5">
          <User className="w-4 h-4 text-blue-400" />
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-200">
            Target Person / Ancestor Identity
          </h3>
          <span className="text-[10px] text-slate-500 font-mono ml-auto">
            {isDemoMode ? "Required for Demo" : "Optional for RTC Lookup"}
          </span>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="space-y-1.5">
            <label className="block text-xs font-semibold text-slate-300">
              Person / Ancestor Name
            </label>
            <input
              type="text"
              value={formData.person_name}
              onChange={(e) => setFormData({ ...formData, person_name: e.target.value })}
              placeholder="e.g. Kengegowda Ramappa / Syed Yaseen"
              className="w-full px-3.5 py-2.5 rounded-xl bg-white/[0.04] border border-white/10 text-slate-100 placeholder-slate-500 text-xs focus:outline-none focus:ring-1 focus:ring-blue-500/50"
            />
          </div>

          <div className="space-y-1.5">
            <label className="block text-xs font-semibold text-slate-300">
              Parent / Spouse Name (Genealogical link)
            </label>
            <input
              type="text"
              value={formData.parent_name}
              onChange={(e) => setFormData({ ...formData, parent_name: e.target.value })}
              placeholder="e.g. Late Kengegowda"
              className="w-full px-3.5 py-2.5 rounded-xl bg-white/[0.04] border border-white/10 text-slate-100 placeholder-slate-500 text-xs focus:outline-none focus:ring-1 focus:ring-blue-500/50"
            />
          </div>
        </div>
      </div>

      {/* 2. Cascading Karnataka Revenue Hierarchy (Compact Searchable Dropdowns) */}
      <div className="p-5 rounded-2xl bg-[#090d18] border border-white/10 space-y-4">
        <div className="flex items-center gap-2 pb-2 border-b border-white/5">
          <MapPin className="w-4 h-4 text-emerald-400" />
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-200">
            Karnataka Revenue Hierarchy <span className="text-rose-400">*</span>
          </h3>
          <span className="text-[10px] text-emerald-400 font-mono ml-auto">
            Authoritative Bhoomi (32 Districts)
          </span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3.5">
          {/* District Searchable Dropdown */}
          <SearchableSelect
            label="District"
            kannadaLabel="ಜಿಲ್ಲೆ"
            placeholder="-- Select District --"
            value={formData.district_code || ""}
            options={districts}
            onChange={handleDistrictChange}
            loading={loadingDistricts}
            loadingText="Loading 32 Districts..."
            required
          />

          {/* Taluk Searchable Dropdown */}
          <SearchableSelect
            label="Taluk"
            kannadaLabel="ತಾಲೂಕು"
            placeholder="-- Select Taluk --"
            value={formData.taluk_code || ""}
            options={taluks}
            onChange={handleTalukChange}
            disabled={!formData.district_code}
            disabledText="-- Select District First --"
            loading={loadingTaluks}
            loadingText="Fetching Taluks..."
            required
          />

          {/* Hobli Searchable Dropdown */}
          <SearchableSelect
            label="Hobli"
            kannadaLabel="ಹೋಬಳಿ"
            placeholder="-- Select Hobli --"
            value={formData.hobli_code || ""}
            options={hoblis}
            onChange={handleHobliChange}
            disabled={!formData.taluk_code}
            disabledText="-- Select Taluk First --"
            loading={loadingHoblis}
            loadingText="Fetching Hoblis..."
            required
          />

          {/* Village Searchable Dropdown */}
          <SearchableSelect
            label="Village"
            kannadaLabel="ಗ್ರಾಮ"
            placeholder="-- Select Village --"
            value={formData.village_code || ""}
            options={villages}
            onChange={handleVillageChange}
            disabled={!formData.hobli_code}
            disabledText="-- Select Hobli First --"
            loading={loadingVillages}
            loadingText="Fetching Villages..."
            required
          />
        </div>
      </div>

      {/* 3. Cadastral Survey & Hissa Filter */}
      <div className="p-5 rounded-2xl bg-[#090d18] border border-white/10 space-y-4">
        <div className="flex items-center justify-between pb-2 border-b border-white/5">
          <div className="flex items-center gap-2">
            <Layers className="w-4 h-4 text-indigo-400" />
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-200">
              Cadastral Survey / Hissa Target <span className="text-rose-400">*</span>
            </h3>
          </div>
          <span className="text-[10px] text-indigo-300 font-mono">
            Bhoomi Form 16 Key
          </span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="space-y-1.5">
            <label className="block text-xs font-semibold text-slate-300">
              Survey Number (ಸರ್ವೆ ನಂಬರ್) <span className="text-rose-400">*</span>
            </label>
            <input
              type="text"
              value={formData.survey_number}
              onChange={(e) => setFormData({ ...formData, survey_number: e.target.value })}
              placeholder="e.g. 45 or 112"
              required
              className="w-full px-3.5 py-2.5 rounded-xl bg-white/[0.04] border border-white/10 text-slate-100 placeholder-slate-500 text-xs font-mono focus:outline-none focus:ring-1 focus:ring-blue-500/50"
            />
          </div>

          <div className="space-y-1.5">
            <label className="block text-xs font-semibold text-slate-300">
              Hissa / Surnoc (ಹಿಸ್ಸಾ)
            </label>
            <input
              type="text"
              value={formData.hissa_number}
              onChange={(e) => setFormData({ ...formData, hissa_number: e.target.value })}
              placeholder="e.g. 1, 2, or *"
              className="w-full px-3.5 py-2.5 rounded-xl bg-white/[0.04] border border-white/10 text-slate-100 placeholder-slate-500 text-xs font-mono focus:outline-none focus:ring-1 focus:ring-blue-500/50"
            />
          </div>
        </div>
      </div>

      {/* Submit Button & Help Link */}
      <div className="flex flex-col sm:flex-row items-center justify-between gap-4 pt-2">
        <button
          type="button"
          onClick={onHowItWorks}
          className="text-xs text-slate-400 hover:text-blue-400 transition-colors flex items-center gap-1.5"
        >
          <HelpCircle className="w-4 h-4" />
          <span>How Bhoomi & Revenue verification works</span>
        </button>

        <button
          type="submit"
          disabled={isSubmitting || (!isDemoMode && !isFormValid)}
          className="w-full sm:w-auto px-8 py-3.5 rounded-xl bg-gradient-to-r from-blue-600 to-indigo-600 hover:from-blue-500 hover:to-indigo-500 disabled:opacity-40 disabled:cursor-not-allowed text-xs font-bold uppercase tracking-wider text-white shadow-xl shadow-blue-900/40 transition-all flex items-center justify-center gap-2"
        >
          {isSubmitting ? (
            <>
              <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
              <span>Connecting to Bhoomi...</span>
            </>
          ) : (
            <>
              <Search className="w-4 h-4" />
              <span>{isDemoMode ? "Start Demo Land Trace" : "Start Live Bhoomi Trace"}</span>
            </>
          )}
        </button>
      </div>
    </form>
  );
};
