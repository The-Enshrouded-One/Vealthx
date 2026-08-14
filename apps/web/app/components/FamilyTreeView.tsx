import React from "react";
import { Users, ShieldAlert, HeartHandshake, FileBadge, ChevronDown } from "lucide-react";
import { motion } from "framer-motion";

export interface LineageTreeNode {
  member_id: string;
  person_id?: string;
  member_name_en: string;
  member_name_kn?: string;
  generation_level: number;
  relationship_to_head: string;
  life_status: string;
  is_coparcener: boolean;
  children: LineageTreeNode[];
  linked_land_events: Array<{ party_name?: string; event?: string }>;
}

export interface FamilyTreeGraph {
  family_tree_id: string;
  head_of_family?: LineageTreeNode;
  total_generations: number;
  total_members: number;
  source_type: string;
  statutory_disclaimer: string;
}

interface FamilyTreeViewProps {
  tree: FamilyTreeGraph;
}

const TreeNodeCard: React.FC<{ node: LineageTreeNode }> = ({ node }) => {
  return (
    <div className="flex flex-col items-center space-y-3">
      {/* Node Card */}
      <div className="w-64 surface-panel border border-white/10 rounded-xl p-4 shadow-lg hover:border-purple-500/40 transition-all relative">
        <div className="flex items-center justify-between gap-2 mb-2">
          <span className="text-[10px] font-mono font-bold uppercase tracking-wider px-2 py-0.5 rounded bg-purple-500/10 text-purple-300 border border-purple-500/30">
            Gen {node.generation_level} &bull; {node.relationship_to_head}
          </span>
          <span
            className={`text-[10px] font-mono px-2 py-0.5 rounded font-semibold ${
              node.life_status === "DECEASED"
                ? "bg-white/5 text-slate-400 border border-white/10"
                : "bg-emerald-500/10 text-emerald-400 border border-emerald-500/30"
            }`}
          >
            {node.life_status}
          </span>
        </div>

        <h4 className="font-bold text-slate-100 text-sm tracking-tight">
          {node.member_name_en}
        </h4>
        {node.member_name_kn && (
          <p className="text-xs text-slate-400 font-mono mt-0.5">{node.member_name_kn}</p>
        )}

        {node.is_coparcener && (
          <div className="mt-2 text-[11px] flex items-center gap-1 font-semibold text-purple-400">
            <HeartHandshake className="w-3.5 h-3.5" />
            <span>Coparcener Status</span>
          </div>
        )}

        {/* Linked Land Events */}
        {node.linked_land_events && node.linked_land_events.length > 0 && (
          <div className="mt-3 pt-2.5 border-t border-white/5 space-y-1">
            <span className="text-[9px] font-mono uppercase font-bold text-slate-400">
              Linked Revenue Record Footprint
            </span>
            {node.linked_land_events.map((ev, idx) => (
              <div
                key={idx}
                className="text-[11px] text-emerald-400 flex items-center gap-1 font-mono"
              >
                <FileBadge className="w-3 h-3 flex-shrink-0" />
                <span className="truncate">{ev.event || "Khata No 102/A Match"}</span>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Children Tree Connectors */}
      {node.children && node.children.length > 0 && (
        <div className="flex flex-col items-center">
          <ChevronDown className="w-4 h-4 text-purple-400/60 -my-0.5" />
          <div className="flex items-start gap-6 pt-3 border-t border-purple-500/30">
            {node.children.map((child) => (
              <TreeNodeCard key={child.member_id} node={child} />
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export const FamilyTreeView: React.FC<FamilyTreeViewProps> = ({ tree }) => {
  return (
    <div className="w-full space-y-6">
      {/* Header */}
      <div className="surface-panel p-5 sm:p-6 rounded-2xl border border-white/10 flex flex-col sm:flex-row sm:items-center justify-between gap-4 shadow-xl">
        <div>
          <span className="text-[11px] font-mono font-bold uppercase tracking-wider text-purple-400">
            Nadakacheri Vamsha Vruksha & Lineage Graph
          </span>
          <h3 className="text-xl sm:text-2xl font-bold tracking-tight text-slate-100 mt-1 flex items-center gap-2">
            <Users className="w-6 h-6 text-purple-400" />
            <span>Family Heirship Context Graph</span>
          </h3>
          <p className="text-xs text-slate-400 mt-1 font-mono">
            Lineage Depth: {tree.total_generations} Generations &bull; {tree.total_members} Documented Members &bull; Source: {tree.source_type}
          </p>
        </div>
      </div>

      {/* Statutory Legal Disclaimer Banner */}
      <div className="p-4 bg-amber-500/10 border-l-4 border-amber-500 rounded-r-xl text-amber-200 text-xs flex items-start gap-3">
        <ShieldAlert className="w-4 h-4 text-amber-400 flex-shrink-0 mt-0.5" />
        <div>
          <strong className="font-semibold block text-amber-300 mb-0.5">
            Statutory Heirship Disclaimer
          </strong>
          {tree.statutory_disclaimer ||
            "This genealogical tree displays recorded revenue heirship context from Nadakacheri Vamsha Vruksha archives. It does not constitute legal heirship certification."}
        </div>
      </div>

      {/* Hierarchical Tree Render */}
      {tree.head_of_family ? (
        <div className="overflow-x-auto p-8 surface-panel rounded-2xl border border-white/10 flex justify-center shadow-2xl">
          <TreeNodeCard node={tree.head_of_family} />
        </div>
      ) : (
        <div className="text-center p-8 surface-card rounded-2xl border border-white/5 text-slate-400 text-xs font-mono">
          No family tree lineage nodes available for this search session.
        </div>
      )}
    </div>
  );
};
