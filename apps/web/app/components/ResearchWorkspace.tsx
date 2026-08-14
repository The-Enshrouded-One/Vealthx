import React, { useState } from "react";
import {
  User,
  MapPin,
  Calendar,
  Layers,
  FileText,
  Clock,
  Download,
  ExternalLink,
  ShieldCheck,
  AlertCircle,
  HelpCircle,
  CheckCircle2,
  Maximize2,
  ChevronRight,
  Sparkles,
  Users,
  Compass,
  ArrowLeft,
} from "lucide-react";
import { motion, AnimatePresence } from "framer-motion";
import { CandidateMatch, CandidateMatchList } from "./CandidateMatchList";
import { MapViewer, ParcelMapItem } from "./MapViewer";
import { TimelineView, TitleChainGraph } from "./TimelineView";
import { FamilyTreeView, FamilyTreeGraph } from "./FamilyTreeView";
import { EvidenceProvenance } from "./EvidenceProvenance";
import { MetricCounter } from "./MetricCounter";
import { FactBadge } from "./FactBadge";

interface ResearchWorkspaceProps {
  searchSummary: {
    person_name: string;
    location_formatted: string;
    search_date: string;
    search_id?: string;
    total_records: number;
    potential_matches_count: number;
    mapped_parcels_count: number;
  };
  metrics?: {
    potential_records_found: number;
    rtc_records_retrieved: number;
    mutation_histories_retrieved: number;
    ec_histories_retrieved: number;
    parcels_mapped: number;
    ambiguous_ownership_matches: number;
    unavailable_geometries: number;
  };
  matches: CandidateMatch[];
  parcels: ParcelMapItem[];
  timelineEvents: any[];
  timelineAnomalies: any[];
  timelineGraph?: TitleChainGraph;
  familyGraph?: FamilyTreeGraph;
  onDownloadReport: (format: "pdf" | "html" | "geojson" | "kml") => void;
  onStartNewTrace: () => void;
  isDemoMode?: boolean;
}

export const ResearchWorkspace: React.FC<ResearchWorkspaceProps> = ({
  searchSummary,
  metrics,
  matches,
  parcels,
  timelineEvents,
  timelineAnomalies,
  timelineGraph,
  familyGraph,
  onDownloadReport,
  onStartNewTrace,
  isDemoMode = true,
}) => {
  const [selectedMatchId, setSelectedMatchId] = useState<string>(
    matches[0]?.id || ""
  );
  const [selectedParcel, setSelectedParcel] = useState<ParcelMapItem | null>(
    parcels[0] || null
  );
  const [activeTab, setActiveTab] = useState<
    "overview" | "timeline" | "family" | "evidence"
  >("overview");

  // Summary KPI values
  const defaultMetrics = metrics || {
    potential_records_found: matches.length || 4,
    rtc_records_retrieved: 4,
    mutation_histories_retrieved: 3,
    ec_histories_retrieved: 2,
    parcels_mapped: parcels.length || 2,
    ambiguous_ownership_matches: 1,
    unavailable_geometries: 0,
  };

  const handleSelectMatch = (m: CandidateMatch) => {
    setSelectedMatchId(m.id);
    if (m.linked_parcel_id) {
      const linked = parcels.find((p) => p.parcel_id === m.linked_parcel_id);
      if (linked) setSelectedParcel(linked);
    }
  };

  const tabs = [
    { id: "overview", label: "Research Workspace & Map", icon: Layers },
    {
      id: "timeline",
      label: `Ownership Timeline (${timelineEvents.length || timelineGraph?.nodes.length || 4})`,
      icon: Clock,
    },
    { id: "family", label: "Family Lineage Graph", icon: Users },
    { id: "evidence", label: "Evidence & Sources", icon: ShieldCheck },
  ];

  return (
    <div className="space-y-6 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 pb-20">
      {/* 1. TOP SEARCH SUMMARY BAR */}
      <motion.div
        initial={{ opacity: 0, y: -10 }}
        animate={{ opacity: 1, y: 0 }}
        className="surface-panel p-4 sm:p-5 rounded-2xl border border-white/10 flex flex-wrap items-center justify-between gap-4 shadow-xl"
      >
        <div className="flex flex-wrap items-center gap-4 text-xs">
          <button
            onClick={onStartNewTrace}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-white/5 hover:bg-white/10 text-slate-200 border border-white/10 transition-colors font-medium text-xs mr-2"
          >
            <ArrowLeft className="w-3.5 h-3.5" />
            <span>New Trace</span>
          </button>

          <div className="flex items-center gap-2">
            <User className="w-4 h-4 text-blue-400" />
            <span className="text-slate-400">Target Person:</span>
            <span className="font-bold text-slate-100">
              {searchSummary.person_name}
            </span>
          </div>

          <div className="h-4 w-px bg-white/10 hidden md:block" />

          <div className="flex items-center gap-2">
            <MapPin className="w-4 h-4 text-emerald-400" />
            <span className="text-slate-400">Location:</span>
            <span className="font-medium text-slate-200 font-mono text-[11px]">
              {searchSummary.location_formatted}
            </span>
          </div>

          <div className="h-4 w-px bg-white/10 hidden lg:block" />

          <div className="flex items-center gap-2">
            <Calendar className="w-4 h-4 text-amber-400" />
            <span className="text-slate-400">Search Date:</span>
            <span className="font-mono text-slate-300 text-[11px]">
              {searchSummary.search_date}
            </span>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex items-center gap-2">
          <button
            onClick={() => onDownloadReport("pdf")}
            className="inline-flex items-center gap-1.5 px-3.5 py-1.5 bg-blue-600 hover:bg-blue-500 text-white text-xs font-semibold rounded-lg shadow-md shadow-blue-900/30 transition-all"
          >
            <Download className="w-3.5 h-3.5" />
            <span>Download Report (PDF)</span>
          </button>

          <button
            onClick={() => onDownloadReport("geojson")}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 surface-card hover:bg-white/10 text-slate-200 text-xs font-medium rounded-lg border border-white/10 transition-colors"
          >
            <Layers className="w-3.5 h-3.5 text-emerald-400" />
            <span>GeoJSON</span>
          </button>
        </div>
      </motion.div>

      {/* 2. SUMMARY METRICS / DISCOVERY KPIS */}
      <div className="grid grid-cols-2 sm:grid-cols-4 lg:grid-cols-7 gap-2.5">
        <MetricCounter
          label="Potential Records"
          value={defaultMetrics.potential_records_found}
          icon={FileText}
          color="blue"
          delay={0.05}
        />
        <MetricCounter
          label="Bhoomi RTC"
          value={defaultMetrics.rtc_records_retrieved}
          icon={CheckCircle2}
          color="emerald"
          delay={0.1}
        />
        <MetricCounter
          label="Mutation (MR)"
          value={defaultMetrics.mutation_histories_retrieved}
          icon={Clock}
          color="emerald"
          delay={0.15}
        />
        <MetricCounter
          label="Kaveri Deeds"
          value={defaultMetrics.ec_histories_retrieved}
          icon={FileText}
          color="violet"
          delay={0.2}
        />
        <MetricCounter
          label="Parcels Mapped"
          value={defaultMetrics.parcels_mapped}
          icon={Layers}
          color="emerald"
          delay={0.25}
        />
        <MetricCounter
          label="Ambiguous Match"
          value={defaultMetrics.ambiguous_ownership_matches}
          icon={AlertCircle}
          color="amber"
          delay={0.3}
        />
        <MetricCounter
          label="Unresolved Geometry"
          value={defaultMetrics.unavailable_geometries}
          icon={Compass}
          color="slate"
          delay={0.35}
        />
      </div>

      {/* 3. WORKSPACE TABS */}
      <div className="flex items-center space-x-2 border-b border-white/10 pb-2 overflow-x-auto">
        {tabs.map((tab) => {
          const isActive = activeTab === tab.id;
          const Icon = tab.icon;
          return (
            <button
              key={tab.id}
              onClick={() => setActiveTab(tab.id as any)}
              className={`relative px-4 py-2 text-xs font-semibold rounded-xl transition-all flex items-center gap-2 whitespace-nowrap ${
                isActive
                  ? "text-white"
                  : "text-slate-400 hover:text-slate-200 hover:bg-white/5"
              }`}
            >
              <Icon className={`w-4 h-4 ${isActive ? "text-blue-400" : "text-slate-500"}`} />
              <span>{tab.label}</span>
              {isActive && (
                <motion.div
                  layoutId="activeWorkspaceTab"
                  className="absolute inset-0 bg-blue-600/15 border border-blue-500/30 rounded-xl -z-10 shadow-sm"
                  transition={{ type: "spring", stiffness: 400, damping: 30 }}
                />
              )}
            </button>
          );
        })}
      </div>

      {/* 4. TAB CONTENTS */}
      <AnimatePresence mode="wait">
        {/* TAB 1: OVERVIEW & GIS MAP */}
        {activeTab === "overview" && (
          <motion.div
            key="overview"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            transition={{ duration: 0.2 }}
            className="grid grid-cols-1 lg:grid-cols-12 gap-6"
          >
            {/* Left Column: Candidate Matches (5 cols) */}
            <div className="lg:col-span-5">
              <CandidateMatchList
                matches={matches}
                selectedMatchId={selectedMatchId}
                onSelectMatch={handleSelectMatch}
              />
            </div>

            {/* Right Column: GIS Map & Context Inspector (7 cols) */}
            <div className="lg:col-span-7 space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="text-xs font-bold uppercase tracking-wider text-slate-300 flex items-center gap-2">
                  <Layers className="w-3.5 h-3.5 text-emerald-400" />
                  <span>Mapped Cadastral Parcels (SSLR / Dishank)</span>
                </h3>
                <span className="text-[10px] font-mono text-slate-400">
                  WGS84 EPSG:4326
                </span>
              </div>

              <MapViewer
                parcels={parcels}
                selectedParcelId={selectedParcel?.parcel_id}
                onSelectParcel={(p) => setSelectedParcel(p)}
                onDownloadKml={() => onDownloadReport("kml")}
              />
            </div>
          </motion.div>
        )}

        {/* TAB 2: OWNERSHIP TIMELINE */}
        {activeTab === "timeline" && (
          <motion.div
            key="timeline"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            transition={{ duration: 0.2 }}
          >
            <TimelineView
              graph={timelineGraph}
              events={timelineEvents}
              anomalies={timelineAnomalies}
            />
          </motion.div>
        )}

        {/* TAB 3: FAMILY LINEAGE GRAPH */}
        {activeTab === "family" && (
          <motion.div
            key="family"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            transition={{ duration: 0.2 }}
          >
            <FamilyTreeView
              tree={
                familyGraph || {
                  family_tree_id: "tree-mandya-1958",
                  total_generations: 3,
                  total_members: 4,
                  source_type: "Nadakacheri Vamsha Vruksha",
                  statutory_disclaimer:
                    "This family tree is compiled from Nadakacheri Vamsha Vruksha revenue archives and does not establish legal heirship certification.",
                  head_of_family: {
                    member_id: "m1",
                    member_name_en: "Kengegowda (Senior)",
                    member_name_kn: "ಕೆಂಗೆಗೌಡ (ಹಿರಿಯ)",
                    generation_level: 1,
                    relationship_to_head: "Head of Family",
                    life_status: "DECEASED",
                    is_coparcener: true,
                    linked_land_events: [
                      { event: "Pakka Book 1958 Khata #102/A" },
                    ],
                    children: [
                      {
                        member_id: "m2",
                        member_name_en: "Kengegowda Ramappa",
                        member_name_kn: "ಕೆಂಗೆಗೌಡ ರಾಮಪ್ಪ",
                        generation_level: 2,
                        relationship_to_head: "Son",
                        life_status: "DECEASED",
                        is_coparcener: true,
                        linked_land_events: [
                          { event: "MR 14/1982-83 Partition Sy 45/1A" },
                        ],
                        children: [
                          {
                            member_id: "m3",
                            member_name_en: "R. Suresh Gowda",
                            member_name_kn: "ಆರ್. ಸುರೇಶ್ ಗೌಡ",
                            generation_level: 3,
                            relationship_to_head: "Grandson",
                            life_status: "LIVING",
                            is_coparcener: false,
                            linked_land_events: [
                              { event: "Doc #4512/2004 Sale Deed" },
                            ],
                            children: [],
                          },
                        ],
                      },
                    ],
                  },
                }
              }
            />
          </motion.div>
        )}

        {/* TAB 4: EVIDENCE PROVENANCE & SOURCES */}
        {activeTab === "evidence" && (
          <motion.div
            key="evidence"
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -10 }}
            transition={{ duration: 0.2 }}
          >
            <EvidenceProvenance />
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
};
