import React from 'react';
import { Filter, RotateCcw, Download } from 'lucide-react';

interface FilterBarProps {
  topics: string[];
  placementStatuses: string[];
  selectedTopic: string;
  selectedPlacement: string;
  onTopicChange: (topic: string) => void;
  onPlacementChange: (status: string) => void;
  onReset: () => void;
  onExportCsv?: () => void;
  exporting?: boolean;
  totalMatching?: number;
}

export const FilterBar: React.FC<FilterBarProps> = ({
  topics,
  placementStatuses,
  selectedTopic,
  selectedPlacement,
  onTopicChange,
  onPlacementChange,
  onReset,
  onExportCsv,
  exporting = false,
  totalMatching,
}) => {
  const hasFilters = selectedTopic !== 'All' || selectedPlacement !== 'All';

  return (
    <div className="flex flex-col gap-3 rounded-2xl border border-slate-800/90 bg-slate-900/80 p-4 lg:flex-row lg:items-center lg:justify-between">
      <div className="flex flex-wrap items-center gap-3">
        <div className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-slate-300">
          <Filter className="h-4 w-4 text-pink-400" />
          <span>Interactive Filters</span>
        </div>

        <select
          aria-label="Filter by Topic"
          value={selectedTopic}
          onChange={(e) => onTopicChange(e.target.value)}
          className="rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-xs font-medium text-white focus:border-pink-500 focus:outline-none"
        >
          <option value="All">All Topics (6)</option>
          {topics.map((t) => (
            <option key={t} value={t}>
              {t}
            </option>
          ))}
        </select>

        <select
          aria-label="Filter by Placement Status"
          value={selectedPlacement}
          onChange={(e) => onPlacementChange(e.target.value)}
          className="rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-xs font-medium text-white focus:border-pink-500 focus:outline-none"
        >
          <option value="All">All Placement Statuses</option>
          {placementStatuses.map((p) => (
            <option key={p} value={p}>
              {p}
            </option>
          ))}
        </select>

        {hasFilters && (
          <button
            type="button"
            onClick={onReset}
            className="inline-flex items-center gap-1.5 rounded-xl border border-slate-700 bg-slate-800/80 px-3 py-2 text-xs font-medium text-slate-200 hover:bg-slate-700 transition"
          >
            <RotateCcw className="h-3.5 w-3.5" />
            <span>Reset</span>
          </button>
        )}
      </div>

      <div className="flex flex-wrap items-center gap-3">
        {typeof totalMatching === 'number' && (
          <span className="rounded-xl border border-slate-800 bg-slate-950/90 px-3 py-1.5 text-xs text-slate-300">
            Showing <strong className="text-white">{totalMatching.toLocaleString()}</strong> records
          </span>
        )}
        {onExportCsv && (
          <button
            type="button"
            disabled={exporting}
            onClick={onExportCsv}
            className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-orange-500 via-pink-500 to-purple-600 px-3.5 py-2 text-xs font-semibold text-white shadow-md shadow-pink-500/20 hover:opacity-95 disabled:opacity-50 transition"
          >
            <Download className="h-3.5 w-3.5" />
            <span>{exporting ? 'Exporting...' : 'Export Filtered CSV'}</span>
          </button>
        )}
      </div>
    </div>
  );
};
