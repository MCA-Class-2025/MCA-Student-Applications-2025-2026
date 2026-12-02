import React, { useEffect, useState } from 'react';
import { BarChart3, Image as ImageIcon, CheckCircle2, AlertTriangle, GitCompare } from 'lucide-react';
import {
  analyticsDashboardApi,
  EdaExplorerResponse,
} from '../../services/analyticsDashboardApi';
import {
  CHART_PALETTE,
  CorrelationHeatmap,
  InteractiveBoxplotCard,
  InteractiveHistogram,
  InteractiveHorizontalBarChart,
} from '../../components/analytics/Charts';

export const EdaExplorerTab: React.FC = () => {
  const [data, setData] = useState<EdaExplorerResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [viewMode, setViewMode] = useState<'interactive' | 'original'>('interactive');

  useEffect(() => {
    let active = true;
    setLoading(true);
    analyticsDashboardApi
      .getEdaExplorer()
      .then((res) => {
        if (active) setData(res);
      })
      .catch((err) => {
        if (active) setError(err?.response?.data?.error?.message || err.message || 'Failed to load EDA outputs.');
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  if (loading && !data) {
    return (
      <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-12 text-center">
        <div className="mx-auto h-9 w-9 animate-spin rounded-full border-4 border-sky-500 border-t-transparent" />
        <p className="mt-3 text-sm text-slate-400">Computing Task 1 EDA distributions, boxplots & correlation matrix...</p>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="rounded-2xl border border-rose-500/40 bg-rose-950/30 p-6 text-sm text-rose-200">
        {error || 'Unable to load EDA data.'}
      </div>
    );
  }

  const { dataset_profile, fusion_resource_availability } = data;

  return (
    <div className="space-y-6">
      {/* Top Toolbar: Dataset Profile + Interactive vs Original PNG Toggle */}
      <div className="flex flex-col gap-4 rounded-2xl border border-slate-800/90 bg-slate-900/80 p-5 md:flex-row md:items-center md:justify-between">
        <div>
          <h2 className="text-lg font-bold text-white">Task 1 — Exploratory Data Analysis (EDA)</h2>
          <p className="text-xs text-slate-400 mt-0.5">
            Source: <span className="font-mono text-slate-200">{dataset_profile.filename}</span> •{' '}
            {dataset_profile.rows.toLocaleString()} rows × {dataset_profile.columns} cols •{' '}
            {dataset_profile.duplicate_count} duplicates •{' '}
            {dataset_profile.total_missing.toLocaleString()} missing cells (24 dynamic resource cols)
          </p>
        </div>

        <div className="inline-flex rounded-xl border border-slate-700 bg-slate-950 p-1 self-start">
          <button
            type="button"
            onClick={() => setViewMode('interactive')}
            className={`inline-flex items-center gap-2 rounded-lg px-3.5 py-2 text-xs font-semibold transition ${
              viewMode === 'interactive'
                ? 'bg-gradient-to-r from-orange-500 via-pink-500 to-purple-600 text-white shadow'
                : 'text-slate-400 hover:text-white'
            }`}
          >
            <BarChart3 className="h-3.5 w-3.5" />
            <span>Interactive Charts</span>
          </button>
          <button
            type="button"
            onClick={() => setViewMode('original')}
            className={`inline-flex items-center gap-2 rounded-lg px-3.5 py-2 text-xs font-semibold transition ${
              viewMode === 'original'
                ? 'bg-gradient-to-r from-orange-500 via-pink-500 to-purple-600 text-white shadow'
                : 'text-slate-400 hover:text-white'
            }`}
          >
            <ImageIcon className="h-3.5 w-3.5" />
            <span>Original Task 1 Plots ({data.plot_images.length})</span>
          </button>
        </div>
      </div>

      {/* Descriptive Statistics Cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4 xl:grid-cols-7">
        {data.descriptive_stats.map((st) => (
          <div
            key={st.variable}
            className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-4 space-y-2 hover:border-sky-500/40 transition"
          >
            <div className="text-[11px] font-bold uppercase tracking-wider text-sky-400 truncate" title={st.variable}>
              {st.variable.replace(/_/g, ' ')}
            </div>
            <div>
              <div className="text-lg font-extrabold text-white">
                {st.variable === 'Starting_Salary_USD'
                  ? `$${Math.round(st.mean).toLocaleString()}`
                  : st.mean.toFixed(2)}
              </div>
              <div className="text-[11px] text-slate-400">Mean</div>
            </div>
            <div className="border-t border-slate-800 pt-2 text-[11px] text-slate-300 space-y-0.5">
              <div className="flex justify-between">
                <span className="text-slate-500">Median:</span>
                <span className="font-semibold">
                  {st.variable === 'Starting_Salary_USD'
                    ? `$${Math.round(st.median).toLocaleString()}`
                    : st.median.toFixed(2)}
                </span>
              </div>
              <div className="flex justify-between">
                <span className="text-slate-500">Std Dev:</span>
                <span className="font-semibold">
                  {st.variable === 'Starting_Salary_USD'
                    ? `$${Math.round(st.std).toLocaleString()}`
                    : st.std.toFixed(2)}
                </span>
              </div>
            </div>
          </div>
        ))}
      </div>

      {/* Main Visualization Area: Interactive vs Original PNGs */}
      {viewMode === 'interactive' ? (
        <div className="space-y-6">
          {/* 3 Histograms */}
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
            <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-5">
              <h3 className="text-sm font-bold text-white mb-1">1. CGPA Histogram (30 Bins)</h3>
              <p className="text-xs text-slate-400 mb-4">Centered around mean 3.11 (range 2.00 – 4.00)</p>
              <InteractiveHistogram bins={data.histograms.cgpa} color="#3b82f6" xLabel="CGPA" height={200} />
            </div>

            <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-5">
              <h3 className="text-sm font-bold text-white mb-1">2. Employability Score Histogram</h3>
              <p className="text-xs text-slate-400 mb-4">Bell-shaped distribution around 213.99</p>
              <InteractiveHistogram
                bins={data.histograms.employability_score}
                color="#14b8a6"
                xLabel="Employability Score"
                height={200}
              />
            </div>

            <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-5">
              <h3 className="text-sm font-bold text-white mb-1">3. Starting Salary Histogram</h3>
              <p className="text-xs text-slate-400 mb-4">Bimodal (unplaced $0 vs placed cohorts)</p>
              <InteractiveHistogram
                bins={data.histograms.starting_salary}
                color="#10b981"
                xLabel="Starting Salary (USD)"
                height={200}
              />
            </div>
          </div>

          {/* 4. Topic Distribution & 5. Numerical Boxplots */}
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
            <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 lg:col-span-5">
              <h3 className="text-sm font-bold text-white mb-1">4. Topic Distribution</h3>
              <p className="text-xs text-slate-400 mb-4">Student counts & average employability per topic</p>
              <InteractiveHorizontalBarChart
                data={data.topic_distribution.map((t, idx) => ({
                  label: t.topic,
                  value: t.count,
                  secondaryText: `${t.percentage}% • ${t.placement_rate_pct}% placed`,
                  color: CHART_PALETTE[idx % CHART_PALETTE.length],
                }))}
              />
            </div>

            <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 lg:col-span-7">
              <h3 className="text-sm font-bold text-white mb-1">5. Numerical Boxplots (Quartiles & IQR)</h3>
              <p className="text-xs text-slate-400 mb-4">
                Exact Q1, Median (gold line), Q3, and whisker bounds across 6 key variables
              </p>
              <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                {data.boxplots.map((bp) => (
                  <InteractiveBoxplotCard key={bp.variable} stat={bp} />
                ))}
              </div>
            </div>
          </div>

          {/* 6. Correlation Heatmap */}
          <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6">
            <h3 className="text-sm font-bold text-white mb-1">6. Pearson Correlation Heatmap</h3>
            <p className="text-xs text-slate-400 mb-4">
              Hover any cell to inspect exact correlation coefficient between academic & career metrics
            </p>
            <CorrelationHeatmap
              labels={data.correlation_matrix.labels}
              values={data.correlation_matrix.values}
            />
          </div>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
          {data.plot_images.map((img) => (
            <div
              key={img.id}
              className="overflow-hidden rounded-2xl border border-slate-800/90 bg-slate-900/80 p-4 space-y-3"
            >
              <div className="flex items-center justify-between">
                <h4 className="text-sm font-bold text-white">{img.title}</h4>
                <span className="font-mono text-[11px] text-slate-400">ml_results/task1_eda/{img.filename}</span>
              </div>
              <div className="overflow-hidden rounded-xl border border-slate-800 bg-white">
                <img
                  src={img.url}
                  alt={img.title}
                  className="w-full h-auto object-contain"
                  loading="lazy"
                />
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Findings: Key Correlations, Topic Observations & Fusion Availability */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        {/* Important Correlations */}
        <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 space-y-4">
          <h3 className="text-sm font-bold text-white">Top Observed Correlations</h3>
          <div className="space-y-2.5">
            {data.top_correlations.slice(0, 6).map((pair, idx) => (
              <div
                key={idx}
                className="flex items-center justify-between rounded-xl border border-slate-800 bg-slate-950/75 px-3 py-2 text-xs"
              >
                <span className="text-slate-300 truncate pr-2">
                  {pair.var_a.replace(/_/g, ' ')} × {pair.var_b.replace(/_/g, ' ')}
                </span>
                <span className="font-mono font-bold text-sky-400 shrink-0">
                  r = {pair.correlation.toFixed(4)}
                </span>
              </div>
            ))}
          </div>
          <p className="text-xs leading-relaxed text-slate-400">
            Employability Score correlates most strongly with Interview Score, Programming Skill, and Starting Salary, explaining why salary regression reaches R² ≈ 0.29 while placement classification exceeds 81% accuracy.
          </p>
        </div>

        {/* Topic-wise Observations */}
        <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 space-y-3">
          <h3 className="text-sm font-bold text-white">Topic-Wise Observations</h3>
          <div className="space-y-2 max-h-72 overflow-y-auto pr-1">
            {data.topic_distribution.map((t) => (
              <div key={t.topic} className="rounded-xl border border-slate-800 bg-slate-950/75 p-3 text-xs space-y-1">
                <div className="flex items-center justify-between font-bold text-white">
                  <span className="truncate pr-2">{t.topic}</span>
                  <span className="text-sky-400 shrink-0">{t.count.toLocaleString()}</span>
                </div>
                <div className="flex flex-wrap gap-x-3 gap-y-1 text-[11px] text-slate-400">
                  <span>CGPA: {t.avg_cgpa}</span>
                  <span>Emp: {t.avg_employability}</span>
                  <span>Salary: ${Math.round(t.avg_salary).toLocaleString()}</span>
                  <span className="text-emerald-400">Placed: {t.placement_rate_pct}%</span>
                </div>
              </div>
            ))}
          </div>
        </div>

        {/* Fusion Resource Availability */}
        <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 space-y-4">
          <h3 className="text-sm font-bold text-white">Fusion-Based Resource Availability</h3>
          <div className="space-y-3 text-xs">
            <div className="rounded-xl border border-emerald-500/30 bg-emerald-950/20 p-3.5 flex items-start gap-3">
              <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0 mt-0.5" />
              <div>
                <div className="font-bold text-white">
                  {fusion_resource_availability.youtube_available.toLocaleString()} Students Matched (79.18%)
                </div>
                <p className="text-slate-300 mt-0.5">
                  Software Engineering, AI/ML, and Data Science cohorts have dynamic YouTube and Book matches in the fused CSV.
                </p>
              </div>
            </div>

            <div className="rounded-xl border border-amber-500/30 bg-amber-950/20 p-3.5 flex items-start gap-3">
              <AlertTriangle className="h-4 w-4 text-amber-400 shrink-0 mt-0.5" />
              <div>
                <div className="font-bold text-white">
                  {fusion_resource_availability.youtube_missing.toLocaleString()} Students Unmatched (20.82%)
                </div>
                <p className="text-slate-300 mt-0.5">
                  Cybersecurity (4,975), Business Analytics (2,885), and Embedded Systems (2,548) account for all 249,792 missing cells across 24 resource columns.
                </p>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Previous EDA vs New EDA Comparison */}
      <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6">
        <div className="mb-4 flex items-center gap-2.5">
          <GitCompare className="h-5 w-5 text-purple-400" />
          <div>
            <h3 className="text-sm font-bold text-white">Previous EDA (eda/eda.py) vs New Task 1 EDA (eda/task1_eda.py)</h3>
            <p className="text-xs text-slate-400">
              Verified repository comparison — unlogged prototype numbers are explicitly noted as unpersisted rather than fabricated
            </p>
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead>
              <tr className="border-b border-slate-800 text-slate-400">
                <th className="py-2.5 pr-4 font-semibold">Dimension</th>
                <th className="py-2.5 pr-4 font-semibold">Previous EDA (eda/eda.py)</th>
                <th className="py-2.5 font-semibold">New Task 1 EDA (eda/task1_eda.py)</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {data.previous_vs_new_eda.map((row) => (
                <tr key={row.dimension} className="hover:bg-slate-800/30">
                  <td className="py-3 pr-4 font-semibold text-white whitespace-nowrap">{row.dimension}</td>
                  <td className="py-3 pr-4 text-slate-400">{row.previous_eda}</td>
                  <td className="py-3 text-emerald-300">{row.new_eda}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
