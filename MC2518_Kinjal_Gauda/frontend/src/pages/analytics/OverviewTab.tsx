import React, { useEffect, useState } from 'react';
import {
  Users,
  Columns3,
  CheckCircle2,
  XCircle,
  GraduationCap,
  Award,
  DollarSign,
  Code2,
  Sparkles,
  TrendingUp,
} from 'lucide-react';
import {
  analyticsDashboardApi,
  OverviewResponse,
} from '../../services/analyticsDashboardApi';
import {
  CHART_PALETTE,
  InteractiveDonutChart,
  InteractiveHistogram,
  InteractiveHorizontalBarChart,
  InteractiveVerticalBarChart,
} from '../../components/analytics/Charts';
import { FilterBar } from '../../components/analytics/FilterBar';

interface OverviewTabProps {
  topics: string[];
  placementStatuses: string[];
  selectedTopic: string;
  selectedPlacement: string;
  onTopicChange: (topic: string) => void;
  onPlacementChange: (status: string) => void;
  onResetFilters: () => void;
}

export const OverviewTab: React.FC<OverviewTabProps> = ({
  topics,
  placementStatuses,
  selectedTopic,
  selectedPlacement,
  onTopicChange,
  onPlacementChange,
  onResetFilters,
}) => {
  const [data, setData] = useState<OverviewResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [exporting, setExporting] = useState<boolean>(false);

  useEffect(() => {
    let active = true;
    setLoading(true);
    setError(null);
    analyticsDashboardApi
      .getOverview(selectedTopic, selectedPlacement)
      .then((res) => {
        if (active) setData(res);
      })
      .catch((err) => {
        if (active) setError(err?.response?.data?.error?.message || err.message || 'Failed to load overview analytics.');
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [selectedTopic, selectedPlacement]);

  const handleExport = async () => {
    setExporting(true);
    try {
      await analyticsDashboardApi.exportFilteredCsv({
        topic: selectedTopic,
        placementStatus: selectedPlacement,
      });
    } finally {
      setExporting(false);
    }
  };

  if (loading && !data) {
    return (
      <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-12 text-center">
        <div className="mx-auto h-9 w-9 animate-spin rounded-full border-4 border-pink-500 border-t-transparent" />
        <p className="mt-3 text-sm text-slate-400">Loading 50,000-row overview analytics...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="rounded-2xl border border-rose-500/40 bg-rose-950/30 p-6 text-sm text-rose-200">
        {error}
      </div>
    );
  }

  if (!data) return null;

  const { kpis } = data;

  const kpiCards = [
    {
      label: 'Total Students',
      value: kpis.total_students.toLocaleString(),
      sub: `${kpis.dataset_total_students.toLocaleString()} in full fused CSV`,
      icon: Users,
      accent: 'from-sky-500/20 to-blue-600/10 border-sky-500/30 text-sky-400',
    },
    {
      label: 'Total Attributes',
      value: kpis.total_attributes.toString(),
      sub: 'Columns in fused dataset',
      icon: Columns3,
      accent: 'from-purple-500/20 to-indigo-600/10 border-purple-500/30 text-purple-400',
    },
    {
      label: 'Placed Students',
      value: kpis.placed_students.toLocaleString(),
      sub: `${kpis.placement_rate_pct.toFixed(2)}% placement rate`,
      icon: CheckCircle2,
      accent: 'from-emerald-500/20 to-teal-600/10 border-emerald-500/30 text-emerald-400',
    },
    {
      label: 'Not Placed Students',
      value: kpis.not_placed_students.toLocaleString(),
      sub: `${(100 - kpis.placement_rate_pct).toFixed(2)}% of selection`,
      icon: XCircle,
      accent: 'from-rose-500/20 to-pink-600/10 border-rose-500/30 text-rose-400',
    },
    {
      label: 'Average CGPA',
      value: kpis.avg_cgpa.toFixed(3),
      sub: 'Scale: 0.00 – 4.00',
      icon: GraduationCap,
      accent: 'from-indigo-500/20 to-sky-600/10 border-indigo-500/30 text-indigo-400',
    },
    {
      label: 'Avg Employability Score',
      value: kpis.avg_employability_score.toFixed(2),
      sub: `Avg Skill: ${kpis.avg_programming_skill.toFixed(2)} / 10`,
      icon: Award,
      accent: 'from-amber-500/20 to-orange-600/10 border-amber-500/30 text-amber-400',
    },
    {
      label: 'Avg Starting Salary',
      value: `$${kpis.avg_starting_salary.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`,
      sub: 'Mean Starting_Salary_USD',
      icon: DollarSign,
      accent: 'from-teal-500/20 to-emerald-600/10 border-teal-500/30 text-teal-400',
    },
    {
      label: 'Avg Programming Skill',
      value: `${kpis.avg_programming_skill.toFixed(2)} / 10`,
      sub: `Avg Study: ${kpis.avg_study_hours.toFixed(1)} hrs/wk`,
      icon: Code2,
      accent: 'from-pink-500/20 to-purple-600/10 border-pink-500/30 text-pink-400',
    },
  ];

  return (
    <div className="space-y-6">
      <FilterBar
        topics={topics}
        placementStatuses={placementStatuses}
        selectedTopic={selectedTopic}
        selectedPlacement={selectedPlacement}
        onTopicChange={onTopicChange}
        onPlacementChange={onPlacementChange}
        onReset={onResetFilters}
        onExportCsv={handleExport}
        exporting={exporting}
        totalMatching={kpis.total_students}
      />

      {/* KPI Statistic Cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        {kpiCards.map((card) => {
          const Icon = card.icon;
          return (
            <div
              key={card.label}
              className="group rounded-2xl border border-slate-800/90 bg-slate-900/80 p-5 transition-all duration-200 hover:-translate-y-0.5 hover:border-slate-700 hover:shadow-lg hover:shadow-indigo-950/50"
            >
              <div className="flex items-center justify-between">
                <span className="text-xs font-medium text-slate-400">{card.label}</span>
                <div className={`rounded-xl border bg-gradient-to-br p-2 ${card.accent}`}>
                  <Icon className="h-4 w-4" />
                </div>
              </div>
              <div className="mt-3 text-2xl font-extrabold tracking-tight text-white">
                {card.value}
              </div>
              <div className="mt-1.5 text-[11px] text-slate-400">{card.sub}</div>
            </div>
          );
        })}
      </div>

      {/* Row 1: Placement Donut + Students by Topic */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 lg:col-span-5">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h3 className="text-base font-bold text-white">Student Placement Distribution</h3>
              <p className="text-xs text-slate-400">Click legend items to toggle series</p>
            </div>
            <span className="rounded-full border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-1 text-[11px] font-semibold text-emerald-300">
              {kpis.placement_rate_pct.toFixed(1)}% Placed
            </span>
          </div>
          <InteractiveDonutChart
            data={data.placement_distribution.map((p) => ({
              name: p.name,
              value: p.count,
              color: p.name === 'Placed' ? '#10b981' : '#f43f5e',
            }))}
            centerLabel="Students"
            centerValue={kpis.total_students.toLocaleString()}
          />
        </div>

        <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 lg:col-span-7">
          <div className="mb-4 flex items-center justify-between">
            <div>
              <h3 className="text-base font-bold text-white">Students by Topic</h3>
              <p className="text-xs text-slate-400">6 derived domain clusters from Major & Career Field</p>
            </div>
            <span className="rounded-full border border-sky-500/30 bg-sky-500/10 px-2.5 py-1 text-[11px] font-semibold text-sky-300">
              {data.topic_distribution.length} Topics
            </span>
          </div>
          <InteractiveHorizontalBarChart
            data={data.topic_distribution.map((t, idx) => ({
              label: t.topic,
              value: t.count,
              secondaryText: `(${t.percentage.toFixed(1)}%) • Avg CGPA ${t.avg_cgpa}`,
              color: CHART_PALETTE[idx % CHART_PALETTE.length],
            }))}
          />
        </div>
      </div>

      {/* Row 2: Skill Distribution + Employability + Starting Salary */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6">
          <div className="mb-4">
            <h3 className="text-base font-bold text-white">Student Skill Distribution</h3>
            <p className="text-xs text-slate-400">Programming Skill levels (1–10) & mean core skills</p>
          </div>
          <InteractiveVerticalBarChart
            data={data.skill_distribution.programming_levels.map((item, idx) => ({
              label: `Lvl ${item.level}`,
              value: item.count,
              color: CHART_PALETTE[idx % CHART_PALETTE.length],
            }))}
            height={175}
          />
          <div className="mt-4 grid grid-cols-2 gap-2">
            {data.skill_distribution.core_skill_averages.map((sk) => (
              <div
                key={sk.skill}
                className="flex items-center justify-between rounded-xl border border-slate-800 bg-slate-950/70 px-3 py-2 text-xs"
              >
                <span className="text-slate-400 truncate pr-2">{sk.skill}</span>
                <span className="font-bold text-white">{sk.average}/10</span>
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6">
          <div className="mb-4">
            <h3 className="text-base font-bold text-white">Employability Score Distribution</h3>
            <p className="text-xs text-slate-400">Mean: {kpis.avg_employability_score.toFixed(2)} across cohort</p>
          </div>
          <InteractiveHistogram
            bins={data.employability_distribution}
            color="#06b6d4"
            xLabel="Employability Score"
            height={220}
          />
        </div>

        <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6">
          <div className="mb-4">
            <h3 className="text-base font-bold text-white">Starting Salary Distribution</h3>
            <p className="text-xs text-slate-400">
              Mean: ${kpis.avg_starting_salary.toLocaleString(undefined, { maximumFractionDigits: 0 })} USD
            </p>
          </div>
          <InteractiveHistogram
            bins={data.salary_distribution}
            color="#10b981"
            xLabel="Starting Salary (USD)"
            height={220}
          />
        </div>
      </div>

      {/* Row 3: Automatic Data Insights */}
      <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6">
        <div className="mb-5 flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2.5">
            <div className="rounded-xl bg-gradient-to-br from-orange-500/20 to-pink-500/20 border border-pink-500/30 p-2 text-pink-400">
              <Sparkles className="h-5 w-5" />
            </div>
            <div>
              <h3 className="text-base font-bold text-white">Automatic Data Insights</h3>
              <p className="text-xs text-slate-400">
                Computed dynamically from PrepGenius_FUSED_DATASET_50000.csv & ml_results CSVs
              </p>
            </div>
          </div>
          <span className="inline-flex items-center gap-1 rounded-full border border-purple-500/30 bg-purple-500/10 px-3 py-1 text-[11px] font-semibold text-purple-300">
            <TrendingUp className="h-3.5 w-3.5" />
            Live Computed
          </span>
        </div>

        <div className="grid grid-cols-1 gap-4 md:grid-cols-2 xl:grid-cols-3">
          {data.automatic_insights.map((ins) => (
            <div
              key={ins.id}
              className="rounded-xl border border-slate-800 bg-slate-950/75 p-4 space-y-2 hover:border-pink-500/40 transition"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="rounded-full bg-slate-800 px-2.5 py-0.5 text-[10px] font-bold uppercase tracking-wider text-sky-300">
                  {ins.category}
                </span>
                <span className="text-xs font-extrabold text-pink-400">{ins.metric}</span>
              </div>
              <h4 className="text-sm font-bold text-white">{ins.title}</h4>
              <p className="text-xs leading-relaxed text-slate-300">{ins.summary}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};
