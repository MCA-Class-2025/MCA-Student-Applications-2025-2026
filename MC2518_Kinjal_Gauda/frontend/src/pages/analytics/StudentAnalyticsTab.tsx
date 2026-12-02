import React, { useEffect, useState } from 'react';
import {
  BarChart2,
  Database,
  Search,
  ChevronLeft,
  ChevronRight,
  Table2,
  FileSpreadsheet,
  Sparkles,
} from 'lucide-react';
import {
  AdvancedVisualizationsResponse,
  analyticsDashboardApi,
  DatasetRowsResponse,
  DatasetSchemaResponse,
  StudentAnalyticsResponse,
} from '../../services/analyticsDashboardApi';
import {
  CHART_PALETTE,
  GroupedComparisonBarChart,
  InteractiveHistogram,
  InteractiveScatterPlot,
  InteractiveVerticalBarChart,
} from '../../components/analytics/Charts';
import {
  AdvancedCorrelationHeatmap,
  InteractiveBubbleChart,
  InteractiveParallelCoordinates,
  InteractiveRadarChart,
  InteractiveTreemap,
  InteractiveTrendScatterPlot,
  InteractiveViolinPlot,
} from '../../components/analytics/AdvancedCharts';
import { FilterBar } from '../../components/analytics/FilterBar';

interface StudentAnalyticsTabProps {
  topics: string[];
  placementStatuses: string[];
  selectedTopic: string;
  selectedPlacement: string;
  onTopicChange: (topic: string) => void;
  onPlacementChange: (status: string) => void;
  onResetFilters: () => void;
}

export const StudentAnalyticsTab: React.FC<StudentAnalyticsTabProps> = ({
  topics,
  placementStatuses,
  selectedTopic,
  selectedPlacement,
  onTopicChange,
  onPlacementChange,
  onResetFilters,
}) => {
  const [subView, setSubView] = useState<'charts' | 'explorer' | 'schema'>('charts');
  const [analytics, setAnalytics] = useState<StudentAnalyticsResponse | null>(null);
  const [advancedViz, setAdvancedViz] = useState<AdvancedVisualizationsResponse | null>(null);
  const [schemaData, setSchemaData] = useState<DatasetSchemaResponse | null>(null);
  const [rowsData, setRowsData] = useState<DatasetRowsResponse | null>(null);

  const [searchQuery, setSearchQuery] = useState<string>('');
  const [debouncedQuery, setDebouncedQuery] = useState<string>('');
  const [page, setPage] = useState<number>(1);
  const [limit, setLimit] = useState<number>(20);
  const [loadingCharts, setLoadingCharts] = useState<boolean>(true);
  const [loadingAdvanced, setLoadingAdvanced] = useState<boolean>(true);
  const [loadingRows, setLoadingRows] = useState<boolean>(false);
  const [exporting, setExporting] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const timer = setTimeout(() => {
      setDebouncedQuery(searchQuery);
      setPage(1);
    }, 300);
    return () => clearTimeout(timer);
  }, [searchQuery]);

  useEffect(() => {
    setPage(1);
  }, [selectedTopic, selectedPlacement]);

  useEffect(() => {
    let active = true;
    setLoadingCharts(true);
    setLoadingAdvanced(true);
    setError(null);
    Promise.all([
      analyticsDashboardApi.getStudentAnalytics(selectedTopic, selectedPlacement),
      analyticsDashboardApi.getAdvancedVisualizations(selectedTopic, selectedPlacement),
    ])
      .then(([studentRes, advRes]) => {
        if (active) {
          setAnalytics(studentRes);
          setAdvancedViz(advRes);
        }
      })
      .catch((err) => {
        if (active) setError(err?.response?.data?.error?.message || err.message || 'Failed to load student analytics.');
      })
      .finally(() => {
        if (active) {
          setLoadingCharts(false);
          setLoadingAdvanced(false);
        }
      });
    return () => {
      active = false;
    };
  }, [selectedTopic, selectedPlacement]);

  useEffect(() => {
    if (subView !== 'schema' || schemaData) return;
    analyticsDashboardApi.getDatasetSchema().then(setSchemaData).catch(console.error);
  }, [subView, schemaData]);

  useEffect(() => {
    if (subView !== 'explorer') return;
    let active = true;
    setLoadingRows(true);
    analyticsDashboardApi
      .getDatasetRows({
        page,
        limit,
        q: debouncedQuery,
        topic: selectedTopic,
        placementStatus: selectedPlacement,
      })
      .then((res) => {
        if (active) setRowsData(res);
      })
      .catch(console.error)
      .finally(() => {
        if (active) setLoadingRows(false);
      });
    return () => {
      active = false;
    };
  }, [subView, page, limit, debouncedQuery, selectedTopic, selectedPlacement]);

  const handleExport = async () => {
    setExporting(true);
    try {
      await analyticsDashboardApi.exportFilteredCsv({
        q: debouncedQuery,
        topic: selectedTopic,
        placementStatus: selectedPlacement,
      });
    } finally {
      setExporting(false);
    }
  };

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
        totalMatching={analytics?.total_filtered}
      />

      {/* Sub-view Switcher: 10 Charts | Dataset Explorer (50,000 Rows) | Schema & Stats */}
      <div className="flex flex-wrap items-center gap-2 rounded-2xl border border-slate-800/90 bg-slate-900/80 p-2">
        <button
          type="button"
          onClick={() => setSubView('charts')}
          className={`inline-flex items-center gap-2 rounded-xl px-4 py-2 text-xs font-semibold transition ${
            subView === 'charts'
              ? 'bg-gradient-to-r from-orange-500 via-pink-500 to-purple-600 text-white shadow'
              : 'text-slate-300 hover:bg-slate-800'
          }`}
        >
          <BarChart2 className="h-4 w-4" />
          <span>Student Distribution & Correlation Charts (10)</span>
        </button>

        <button
          type="button"
          onClick={() => {
            setSubView('charts');
            setTimeout(() => {
              document.getElementById('advanced-visualizations')?.scrollIntoView({ behavior: 'smooth' });
            }, 50);
          }}
          className="inline-flex items-center gap-2 rounded-xl border border-pink-500/30 bg-pink-500/10 px-4 py-2 text-xs font-semibold text-pink-200 hover:bg-pink-500/20 transition"
        >
          <Sparkles className="h-4 w-4 text-pink-400" />
          <span>Advanced Visualizations (7)</span>
        </button>

        <button
          type="button"
          onClick={() => setSubView('explorer')}
          className={`inline-flex items-center gap-2 rounded-xl px-4 py-2 text-xs font-semibold transition ${
            subView === 'explorer'
              ? 'bg-gradient-to-r from-orange-500 via-pink-500 to-purple-600 text-white shadow'
              : 'text-slate-300 hover:bg-slate-800'
          }`}
        >
          <Table2 className="h-4 w-4" />
          <span>Dataset Explorer (Paginated 50,000 Rows)</span>
        </button>

        <button
          type="button"
          onClick={() => setSubView('schema')}
          className={`inline-flex items-center gap-2 rounded-xl px-4 py-2 text-xs font-semibold transition ${
            subView === 'schema'
              ? 'bg-gradient-to-r from-orange-500 via-pink-500 to-purple-600 text-white shadow'
              : 'text-slate-300 hover:bg-slate-800'
          }`}
        >
          <FileSpreadsheet className="h-4 w-4" />
          <span>73-Column Schema & Descriptive Stats</span>
        </button>
      </div>

      {error && (
        <div className="rounded-2xl border border-rose-500/40 bg-rose-950/30 p-6 text-sm text-rose-200">
          {error}
        </div>
      )}

      {/* SUBVIEW 1: 10 STUDENT ANALYTICS CHARTS */}
      {subView === 'charts' && (
        <>
          {loadingCharts && !analytics ? (
            <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-12 text-center">
              <div className="mx-auto h-9 w-9 animate-spin rounded-full border-4 border-pink-500 border-t-transparent" />
              <p className="mt-3 text-sm text-slate-400">Loading student analytics charts...</p>
            </div>
          ) : (
            analytics && (
              <div className="space-y-6">
                {/* 6 Distribution Charts */}
                <div className="grid grid-cols-1 gap-6 md:grid-cols-2 xl:grid-cols-3">
                  <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-5">
                    <h3 className="text-sm font-bold text-white">1. CGPA Distribution</h3>
                    <p className="text-xs text-slate-400 mb-3">Cumulative GPA histogram across filtered cohort</p>
                    <InteractiveHistogram bins={analytics.cgpa_distribution} color="#38bdf8" xLabel="CGPA (0–4.0)" />
                  </div>

                  <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-5">
                    <h3 className="text-sm font-bold text-white">2. Programming Skill Distribution</h3>
                    <p className="text-xs text-slate-400 mb-3">Skill rating from 1 to 10</p>
                    <InteractiveVerticalBarChart
                      data={analytics.programming_skill_distribution.map((d, idx) => ({
                        label: d.label,
                        value: d.count,
                        color: CHART_PALETTE[idx % CHART_PALETTE.length],
                      }))}
                    />
                  </div>

                  <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-5">
                    <h3 className="text-sm font-bold text-white">3. Study Hours Distribution</h3>
                    <p className="text-xs text-slate-400 mb-3">Weekly study hours across students</p>
                    <InteractiveHistogram
                      bins={analytics.study_hours_distribution}
                      color="#a855f7"
                      xLabel="Study Hours / Week"
                    />
                  </div>

                  <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-5">
                    <h3 className="text-sm font-bold text-white">4. Projects Completed Distribution</h3>
                    <p className="text-xs text-slate-400 mb-3">Completed technical & academic projects</p>
                    <InteractiveVerticalBarChart
                      data={analytics.projects_completed_distribution.map((d, idx) => ({
                        label: d.label,
                        value: d.count,
                        color: CHART_PALETTE[(idx + 2) % CHART_PALETTE.length],
                      }))}
                    />
                  </div>

                  <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-5">
                    <h3 className="text-sm font-bold text-white">5. Communication Skills Distribution</h3>
                    <p className="text-xs text-slate-400 mb-3">Soft-skill communication rating (1–10)</p>
                    <InteractiveVerticalBarChart
                      data={analytics.communication_skills_distribution.map((d, idx) => ({
                        label: d.label,
                        value: d.count,
                        color: CHART_PALETTE[(idx + 4) % CHART_PALETTE.length],
                      }))}
                    />
                  </div>

                  <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-5">
                    <h3 className="text-sm font-bold text-white">6. Interview Score Distribution</h3>
                    <p className="text-xs text-slate-400 mb-3">Mock & technical interview scores (0–100)</p>
                    <InteractiveHistogram
                      bins={analytics.interview_score_distribution}
                      color="#f97316"
                      xLabel="Interview Score"
                    />
                  </div>
                </div>

                {/* 7. Placement Status by Topic */}
                <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6">
                  <h3 className="text-base font-bold text-white">7. Placement Status by Topic</h3>
                  <p className="text-xs text-slate-400 mb-4">
                    Placed vs Not Placed breakdown across all topics (click legend pills to filter)
                  </p>
                  <GroupedComparisonBarChart
                    rows={analytics.placement_by_topic.map((t) => ({
                      label: t.topic,
                      aValue: t.placed,
                      bValue: t.not_placed,
                    }))}
                    aLabel="Placed"
                    bLabel="Not Placed"
                  />
                </div>

                {/* 8, 9, 10: Scatter Plots */}
                <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
                  <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-5 space-y-3">
                    <div className="flex items-center justify-between">
                      <div>
                        <h3 className="text-sm font-bold text-white">8. CGPA vs Employability Score</h3>
                        <p className="text-xs text-slate-400">Green = Placed • Rose = Not Placed</p>
                      </div>
                      <span className="rounded-full bg-sky-500/10 border border-sky-500/30 px-2.5 py-1 text-[11px] font-mono font-bold text-sky-300">
                        r = {analytics.cgpa_vs_employability.pearson_r.toFixed(3)}
                      </span>
                    </div>
                    <InteractiveScatterPlot
                      points={analytics.cgpa_vs_employability.points.map((p) => ({
                        x: p.x,
                        y: p.y,
                        group: p.placement,
                      }))}
                      xLabel="CGPA"
                      yLabel="Employability Score"
                    />
                  </div>

                  <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-5 space-y-3">
                    <div className="flex items-center justify-between">
                      <div>
                        <h3 className="text-sm font-bold text-white">9. Programming Skill vs Employability</h3>
                        <p className="text-xs text-slate-400">350 stratified sample points</p>
                      </div>
                      <span className="rounded-full bg-purple-500/10 border border-purple-500/30 px-2.5 py-1 text-[11px] font-mono font-bold text-purple-300">
                        r = {analytics.programming_vs_employability.pearson_r.toFixed(3)}
                      </span>
                    </div>
                    <InteractiveScatterPlot
                      points={analytics.programming_vs_employability.points.map((p) => ({
                        x: p.x,
                        y: p.y,
                        group: p.placement,
                      }))}
                      xLabel="Programming Skill"
                      yLabel="Employability Score"
                    />
                  </div>

                  <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-5 space-y-3">
                    <div className="flex items-center justify-between">
                      <div>
                        <h3 className="text-sm font-bold text-white">10. Salary vs Employability Score</h3>
                        <p className="text-xs text-slate-400">Starting Salary (USD) against Employability</p>
                      </div>
                      <span className="rounded-full bg-emerald-500/10 border border-emerald-500/30 px-2.5 py-1 text-[11px] font-mono font-bold text-emerald-300">
                        r = {analytics.salary_vs_employability.pearson_r.toFixed(3)}
                      </span>
                    </div>
                    <InteractiveScatterPlot
                      points={analytics.salary_vs_employability.points.map((p) => ({
                        x: p.x,
                        y: p.y,
                        group: p.placement,
                      }))}
                      xLabel="Employability Score"
                      yLabel="Starting Salary ($)"
                    />
                  </div>
                </div>

                {/* SEPARATE SECTION: ADVANCED VISUALIZATIONS (7) */}
                <section
                  id="advanced-visualizations"
                  className="space-y-6 border-t border-slate-800/90 pt-8"
                  aria-label="Advanced Visualizations"
                >
                  <div className="flex flex-col gap-3 rounded-2xl border border-purple-500/30 bg-gradient-to-r from-slate-900/95 via-purple-950/30 to-slate-900/95 p-5 sm:flex-row sm:items-center sm:justify-between">
                    <div className="flex items-start gap-3">
                      <div className="rounded-xl bg-gradient-to-br from-orange-500/20 via-pink-500/20 to-purple-600/30 border border-pink-500/30 p-2.5 text-pink-400">
                        <Sparkles className="h-5 w-5" />
                      </div>
                      <div>
                        <h2 className="text-lg font-extrabold text-white">Advanced Visualizations</h2>
                        <p className="text-xs text-slate-300 mt-0.5">
                          Multi-dimensional interactive analytics backed by{' '}
                          <span className="font-semibold text-white">
                            {(advancedViz?.total_filtered ?? analytics.total_filtered).toLocaleString()}
                          </span>{' '}
                          filtered PrepGenius fused student records (heavy point plots use stratified sampling).
                        </p>
                      </div>
                    </div>
                    <span className="inline-flex items-center gap-1.5 rounded-full border border-purple-500/30 bg-purple-500/15 px-3 py-1 text-[11px] font-semibold text-purple-200 self-start sm:self-center">
                      7 Interactive Charts • Filter-Synced
                    </span>
                  </div>

                  {loadingAdvanced && !advancedViz ? (
                    <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-10 text-center">
                      <div className="mx-auto h-8 w-8 animate-spin rounded-full border-4 border-purple-500 border-t-transparent" />
                      <p className="mt-3 text-xs text-slate-400">
                        Computing KDE violins, stratified samples, and 12×12 correlation matrix...
                      </p>
                    </div>
                  ) : (
                    advancedViz && (
                      <div className="space-y-6">
                        {/* 1. Bubble Chart + 3. Radar Chart */}
                        <div className="grid grid-cols-1 gap-6 xl:grid-cols-12">
                          <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-5 space-y-3 xl:col-span-7">
                            <div className="flex flex-wrap items-start justify-between gap-2">
                              <div>
                                <h3 className="text-sm font-bold text-white">
                                  1. Bubble Chart — Programming Skill vs Employability Score
                                </h3>
                                <p className="text-xs text-slate-400">
                                  Bubble size encodes Projects Completed; color encodes Placement Status.
                                </p>
                              </div>
                              <span className="rounded-full border border-sky-500/30 bg-sky-500/10 px-2.5 py-1 text-[11px] font-semibold text-sky-300">
                                Sample: {advancedViz.bubble_chart.sample_size.toLocaleString()} /{' '}
                                {advancedViz.bubble_chart.total_records.toLocaleString()}
                              </span>
                            </div>
                            <InteractiveBubbleChart points={advancedViz.bubble_chart.points} />
                          </div>

                          <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-5 space-y-3 xl:col-span-5">
                            <div className="flex flex-wrap items-start justify-between gap-2">
                              <div>
                                <h3 className="text-sm font-bold text-white">
                                  3. Skill Profile Radar — Placed vs Not Placed
                                </h3>
                                <p className="text-xs text-slate-400">
                                  Mean skill comparison across 5 competency dimensions (Interview normalized 0–100 to 0–10).
                                </p>
                              </div>
                              <span className="rounded-full border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-1 text-[11px] font-semibold text-emerald-300">
                                Full Cohort ({advancedViz.radar_chart.total_records.toLocaleString()})
                              </span>
                            </div>
                            <InteractiveRadarChart
                              axes={advancedViz.radar_chart.axes}
                              series={advancedViz.radar_chart.series}
                            />
                          </div>
                        </div>

                        {/* 2. Three Scatter Plots with OLS Trend Lines */}
                        <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-5 space-y-4">
                          <div className="flex flex-wrap items-center justify-between gap-2">
                            <div>
                              <h3 className="text-sm font-bold text-white">
                                2. Bivariate Scatter Plots with OLS Trend Lines
                              </h3>
                              <p className="text-xs text-slate-400">
                                Dashed gold regression trend lines computed across all{' '}
                                {advancedViz.total_filtered.toLocaleString()} filtered records; points show a{' '}
                                {advancedViz.scatter_plots.cgpa_vs_salary.sample_size.toLocaleString()}-student stratified sample.
                              </p>
                            </div>
                          </div>

                          <div className="grid grid-cols-1 gap-5 lg:grid-cols-3">
                            <div className="rounded-xl border border-slate-800 bg-slate-950/50 p-4 space-y-2.5">
                              <div className="flex items-center justify-between gap-2">
                                <div>
                                  <h4 className="text-xs font-bold text-white">CGPA vs Starting Salary</h4>
                                  <p className="text-[11px] text-slate-400">Academic GPA against starting pay</p>
                                </div>
                                <span className="rounded-full border border-sky-500/30 bg-sky-500/10 px-2 py-0.5 text-[11px] font-mono font-bold text-sky-300">
                                  r = {advancedViz.scatter_plots.cgpa_vs_salary.pearson_r.toFixed(3)}
                                </span>
                              </div>
                              <InteractiveTrendScatterPlot
                                series={advancedViz.scatter_plots.cgpa_vs_salary}
                                xLabel="CGPA"
                                yLabel="Starting Salary ($)"
                              />
                            </div>

                            <div className="rounded-xl border border-slate-800 bg-slate-950/50 p-4 space-y-2.5">
                              <div className="flex items-center justify-between gap-2">
                                <div>
                                  <h4 className="text-xs font-bold text-white">Study Hours vs CGPA</h4>
                                  <p className="text-[11px] text-slate-400">Weekly study effort vs cumulative GPA</p>
                                </div>
                                <span className="rounded-full border border-purple-500/30 bg-purple-500/10 px-2 py-0.5 text-[11px] font-mono font-bold text-purple-300">
                                  r = {advancedViz.scatter_plots.study_hours_vs_cgpa.pearson_r.toFixed(3)}
                                </span>
                              </div>
                              <InteractiveTrendScatterPlot
                                series={advancedViz.scatter_plots.study_hours_vs_cgpa}
                                xLabel="Study Hours / Week"
                                yLabel="CGPA"
                              />
                            </div>

                            <div className="rounded-xl border border-slate-800 bg-slate-950/50 p-4 space-y-2.5">
                              <div className="flex items-center justify-between gap-2">
                                <div>
                                  <h4 className="text-xs font-bold text-white">Programming Skill vs Interview Score</h4>
                                  <p className="text-[11px] text-slate-400">Coding proficiency vs interview score</p>
                                </div>
                                <span className="rounded-full border border-emerald-500/30 bg-emerald-500/10 px-2 py-0.5 text-[11px] font-mono font-bold text-emerald-300">
                                  r = {advancedViz.scatter_plots.programming_vs_interview.pearson_r.toFixed(3)}
                                </span>
                              </div>
                              <InteractiveTrendScatterPlot
                                series={advancedViz.scatter_plots.programming_vs_interview}
                                xLabel="Programming Skill (1–10)"
                                yLabel="Interview Score"
                              />
                            </div>
                          </div>
                        </div>

                        {/* 4. Treemap (6 Subject Areas) + 5. Violin Plots */}
                        <div className="grid grid-cols-1 gap-6 xl:grid-cols-12">
                          <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-5 space-y-3 xl:col-span-6">
                            <div className="flex flex-wrap items-start justify-between gap-2">
                              <div>
                                <h3 className="text-sm font-bold text-white">
                                  4. Subject Area Treemap ({advancedViz.treemap.items.length} Subject Areas)
                                </h3>
                                <p className="text-xs text-slate-400">
                                  Rectangle area is proportional to student enrollment; click any area to filter.
                                </p>
                              </div>
                              <span className="rounded-full border border-slate-700 bg-slate-950 px-2.5 py-1 text-[11px] font-semibold text-slate-300">
                                {advancedViz.treemap.total_records.toLocaleString()} Students
                              </span>
                            </div>
                            <InteractiveTreemap
                              items={advancedViz.treemap.items}
                              onSelectTopic={(t) => onTopicChange(selectedTopic === t ? 'All' : t)}
                            />
                          </div>

                          <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-5 space-y-3 xl:col-span-6">
                            <div>
                              <h3 className="text-sm font-bold text-white">
                                5. Violin Plots — CGPA & Starting Salary by Placement Status
                              </h3>
                              <p className="text-xs text-slate-400">
                                Gaussian KDE density with IQR box and median dot (Not Placed salary = $0 point mass).
                              </p>
                            </div>
                            <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
                              {advancedViz.violin_plots.plots.map((vp) => (
                                <div key={vp.variable} className="space-y-1.5">
                                  <div className="text-xs font-semibold text-slate-200">{vp.label}</div>
                                  <InteractiveViolinPlot plot={vp} />
                                </div>
                              ))}
                            </div>
                          </div>
                        </div>

                        {/* 6. Parallel Coordinates */}
                        <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-5 space-y-3">
                          <div className="flex flex-wrap items-start justify-between gap-2">
                            <div>
                              <h3 className="text-sm font-bold text-white">
                                6. Parallel Coordinates — Multi-Feature Student Trajectories
                              </h3>
                              <p className="text-xs text-slate-400">
                                Normalized (0–1) comparison across CGPA, Study Hours, Programming, Communication, Interview, and Employability.
                              </p>
                            </div>
                            <span className="rounded-full border border-pink-500/30 bg-pink-500/10 px-2.5 py-1 text-[11px] font-semibold text-pink-200">
                              Stratified Sample: {advancedViz.parallel_coordinates.sample_size} /{' '}
                              {advancedViz.parallel_coordinates.total_records.toLocaleString()}
                            </span>
                          </div>
                          <InteractiveParallelCoordinates
                            axes={advancedViz.parallel_coordinates.axes}
                            records={advancedViz.parallel_coordinates.records}
                          />
                        </div>

                        {/* 7. Advanced 12x12 Correlation Heatmap */}
                        <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-5 space-y-3">
                          <div className="flex flex-wrap items-start justify-between gap-2">
                            <div>
                              <h3 className="text-sm font-bold text-white">
                                7. Advanced Correlation Heatmap (Academic, Skill, Employability & Salary)
                              </h3>
                              <p className="text-xs text-slate-400">
                                12×12 Pearson correlation matrix across all{' '}
                                {advancedViz.advanced_heatmap.total_records.toLocaleString()} filtered records; filter by feature category or hover cells.
                              </p>
                            </div>
                          </div>
                          <AdvancedCorrelationHeatmap
                            variables={advancedViz.advanced_heatmap.variables}
                            matrix={advancedViz.advanced_heatmap.matrix}
                            topPairs={advancedViz.advanced_heatmap.top_pairs}
                          />
                        </div>
                      </div>
                    )
                  )}
                </section>
              </div>
            )
          )}
        </>
      )}

      {/* SUBVIEW 2: PAGINATED DATASET EXPLORER */}
      {subView === 'explorer' && (
        <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 space-y-4">
          <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
            <div>
              <h3 className="text-base font-bold text-white flex items-center gap-2">
                <Database className="h-4 w-4 text-sky-400" />
                <span>PrepGenius_FUSED_DATASET_50000.csv — Paginated Explorer</span>
              </h3>
              <p className="text-xs text-slate-400">
                Server-side search, topic/placement filtering, and pagination across 50,000 records
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-2">
              <div className="relative">
                <Search className="h-3.5 w-3.5 absolute left-3 top-1/2 -translate-y-1/2 text-slate-400" />
                <input
                  type="text"
                  value={searchQuery}
                  onChange={(e) => setSearchQuery(e.target.value)}
                  placeholder="Search ID, major, career, city, book..."
                  className="w-64 rounded-xl border border-slate-700 bg-slate-950 pl-9 pr-3 py-2 text-xs text-white placeholder:text-slate-500 focus:border-pink-500 focus:outline-none"
                />
              </div>

              <select
                aria-label="Rows per page"
                value={limit}
                onChange={(e) => {
                  setLimit(Number(e.target.value));
                  setPage(1);
                }}
                className="rounded-xl border border-slate-700 bg-slate-950 px-3 py-2 text-xs text-white focus:border-pink-500 focus:outline-none"
              >
                <option value={15}>15 / page</option>
                <option value={20}>20 / page</option>
                <option value={50}>50 / page</option>
                <option value={100}>100 / page</option>
              </select>
            </div>
          </div>

          <div className="overflow-x-auto rounded-xl border border-slate-800">
            <table className="w-full text-left text-xs">
              <thead className="bg-slate-950 text-slate-300">
                <tr>
                  <th className="p-3 font-semibold whitespace-nowrap">Student ID</th>
                  <th className="p-3 font-semibold whitespace-nowrap">Major</th>
                  <th className="p-3 font-semibold whitespace-nowrap">Topic</th>
                  <th className="p-3 font-semibold whitespace-nowrap">CGPA</th>
                  <th className="p-3 font-semibold whitespace-nowrap">Skill</th>
                  <th className="p-3 font-semibold whitespace-nowrap">Employability</th>
                  <th className="p-3 font-semibold whitespace-nowrap">Placement</th>
                  <th className="p-3 font-semibold whitespace-nowrap">Salary (USD)</th>
                  <th className="p-3 font-semibold whitespace-nowrap">City (Demo)</th>
                  <th className="p-3 font-semibold whitespace-nowrap">Resources</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/70">
                {loadingRows ? (
                  <tr>
                    <td colSpan={10} className="p-8 text-center text-slate-400">
                      Loading page {page}...
                    </td>
                  </tr>
                ) : rowsData && rowsData.data.length > 0 ? (
                  rowsData.data.map((row) => (
                    <tr key={String(row.Student_ID)} className="hover:bg-slate-800/40">
                      <td className="p-3 font-mono font-bold text-sky-400 whitespace-nowrap">{row.Student_ID}</td>
                      <td className="p-3 text-slate-200 whitespace-nowrap">{row.Major}</td>
                      <td className="p-3 text-slate-300 max-w-[200px] truncate" title={String(row.topic_name || '')}>
                        {row.topic_name}
                      </td>
                      <td className="p-3 text-white font-semibold">{row.CGPA}</td>
                      <td className="p-3 text-slate-200">{row.Programming_Skill}/10</td>
                      <td className="p-3 text-slate-200">{row.Employability_Score}</td>
                      <td className="p-3 whitespace-nowrap">
                        <span
                          className={`rounded-full px-2.5 py-0.5 text-[11px] font-semibold border ${
                            row.Placement_Status === 'Placed'
                              ? 'border-emerald-500/30 bg-emerald-500/10 text-emerald-300'
                              : 'border-rose-500/30 bg-rose-500/10 text-rose-300'
                          }`}
                        >
                          {row.Placement_Status}
                        </span>
                      </td>
                      <td className="p-3 font-mono text-emerald-300 whitespace-nowrap">
                        ${Number(row.Starting_Salary_USD || 0).toLocaleString()}
                      </td>
                      <td className="p-3 text-slate-300 capitalize whitespace-nowrap">{row.city}</td>
                      <td className="p-3 whitespace-nowrap">
                        <span
                          className={`rounded-full px-2 py-0.5 text-[10px] font-semibold ${
                            row.youtube_resource_available === 'Yes'
                              ? 'bg-sky-500/15 text-sky-300'
                              : 'bg-amber-500/15 text-amber-300'
                          }`}
                        >
                          {row.youtube_resource_available === 'Yes' ? 'Book + YT' : 'No Dyn Match'}
                        </span>
                      </td>
                    </tr>
                  ))
                ) : (
                  <tr>
                    <td colSpan={10} className="p-8 text-center text-slate-400">
                      No matching student records found.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>

          {rowsData && (
            <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between text-xs text-slate-400">
              <span>
                Page <strong className="text-white">{rowsData.page}</strong> of{' '}
                <strong className="text-white">{rowsData.total_pages.toLocaleString()}</strong> •{' '}
                <strong className="text-white">{rowsData.total.toLocaleString()}</strong> total matching rows
              </span>
              <div className="flex items-center gap-2">
                <button
                  type="button"
                  disabled={page <= 1 || loadingRows}
                  onClick={() => setPage((p) => Math.max(1, p - 1))}
                  className="inline-flex items-center gap-1 rounded-xl border border-slate-700 bg-slate-950 px-3 py-1.5 text-white hover:bg-slate-800 disabled:opacity-40"
                >
                  <ChevronLeft className="h-3.5 w-3.5" />
                  Prev
                </button>
                <button
                  type="button"
                  disabled={page >= rowsData.total_pages || loadingRows}
                  onClick={() => setPage((p) => p + 1)}
                  className="inline-flex items-center gap-1 rounded-xl border border-slate-700 bg-slate-950 px-3 py-1.5 text-white hover:bg-slate-800 disabled:opacity-40"
                >
                  Next
                  <ChevronRight className="h-3.5 w-3.5" />
                </button>
              </div>
            </div>
          )}
        </div>
      )}

      {/* SUBVIEW 3: SCHEMA & DESCRIPTIVE STATISTICS */}
      {subView === 'schema' && (
        <div className="space-y-6">
          {!schemaData ? (
            <div className="rounded-2xl border border-slate-800 bg-slate-900/70 p-10 text-center text-sm text-slate-400">
              Loading dataset schema & descriptive statistics...
            </div>
          ) : (
            <>
              <div className="grid grid-cols-2 gap-4 md:grid-cols-5">
                <div className="rounded-2xl border border-slate-800 bg-slate-900/80 p-4">
                  <div className="text-[11px] text-slate-400">Dataset File</div>
                  <div className="mt-1 text-xs font-mono font-bold text-white truncate" title={schemaData.dataset_name}>
                    {schemaData.dataset_name}
                  </div>
                </div>
                <div className="rounded-2xl border border-slate-800 bg-slate-900/80 p-4">
                  <div className="text-[11px] text-slate-400">Rows × Columns</div>
                  <div className="mt-1 text-lg font-extrabold text-white">
                    {schemaData.rows.toLocaleString()} × {schemaData.columns}
                  </div>
                </div>
                <div className="rounded-2xl border border-slate-800 bg-slate-900/80 p-4">
                  <div className="text-[11px] text-slate-400">Duplicate Rows</div>
                  <div className="mt-1 text-lg font-extrabold text-emerald-400">{schemaData.duplicate_rows}</div>
                </div>
                <div className="rounded-2xl border border-slate-800 bg-slate-900/80 p-4">
                  <div className="text-[11px] text-slate-400">Total Missing Cells</div>
                  <div className="mt-1 text-lg font-extrabold text-amber-400">
                    {schemaData.total_missing_cells.toLocaleString()}
                  </div>
                </div>
                <div className="rounded-2xl border border-slate-800 bg-slate-900/80 p-4">
                  <div className="text-[11px] text-slate-400">Cols With Missing</div>
                  <div className="mt-1 text-lg font-extrabold text-sky-400">{schemaData.columns_with_missing} / 73</div>
                </div>
              </div>

              {/* Numerical Descriptive Statistics */}
              <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6">
                <h3 className="text-base font-bold text-white mb-4">Numerical Descriptive Statistics</h3>
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-xs">
                    <thead className="border-b border-slate-800 text-slate-400">
                      <tr>
                        <th className="py-2 pr-4">Column</th>
                        <th className="py-2 pr-4">Count</th>
                        <th className="py-2 pr-4">Mean</th>
                        <th className="py-2 pr-4">Median</th>
                        <th className="py-2 pr-4">Std</th>
                        <th className="py-2 pr-4">Min</th>
                        <th className="py-2 pr-4">25%</th>
                        <th className="py-2 pr-4">75%</th>
                        <th className="py-2">Max</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800/70">
                      {schemaData.descriptive_stats.map((s) => (
                        <tr key={s.column} className="hover:bg-slate-800/30">
                          <td className="py-2.5 pr-4 font-mono font-semibold text-sky-300">{s.column}</td>
                          <td className="py-2.5 pr-4 text-slate-300">{s.count.toLocaleString()}</td>
                          <td className="py-2.5 pr-4 text-white font-semibold">{s.mean.toLocaleString()}</td>
                          <td className="py-2.5 pr-4 text-slate-200">{s.median.toLocaleString()}</td>
                          <td className="py-2.5 pr-4 text-slate-300">{s.std.toLocaleString()}</td>
                          <td className="py-2.5 pr-4 text-slate-400">{s.min.toLocaleString()}</td>
                          <td className="py-2.5 pr-4 text-slate-400">{s.q25.toLocaleString()}</td>
                          <td className="py-2.5 pr-4 text-slate-400">{s.q75.toLocaleString()}</td>
                          <td className="py-2.5 text-slate-200">{s.max.toLocaleString()}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>

              {/* All 73 Columns Schema & Missingness */}
              <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6">
                <h3 className="text-base font-bold text-white mb-4">Complete 73-Column Schema & Missing Summary</h3>
                <div className="max-h-96 overflow-y-auto overflow-x-auto">
                  <table className="w-full text-left text-xs">
                    <thead className="sticky top-0 bg-slate-950 text-slate-400 border-b border-slate-800">
                      <tr>
                        <th className="p-2.5">#</th>
                        <th className="p-2.5">Column Name</th>
                        <th className="p-2.5">Data Type</th>
                        <th className="p-2.5">Non-Null</th>
                        <th className="p-2.5">Missing</th>
                        <th className="p-2.5">Unique</th>
                        <th className="p-2.5">Sample Value</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800/60">
                      {schemaData.schema.map((col, idx) => (
                        <tr key={col.column} className="hover:bg-slate-800/30">
                          <td className="p-2.5 text-slate-500">{idx + 1}</td>
                          <td className="p-2.5 font-mono font-semibold text-white">{col.column}</td>
                          <td className="p-2.5 font-mono text-sky-300">{col.dtype}</td>
                          <td className="p-2.5 text-slate-300">{col.non_null_count.toLocaleString()}</td>
                          <td className="p-2.5">
                            <span
                              className={`rounded px-2 py-0.5 text-[11px] font-semibold ${
                                col.missing_count > 0
                                  ? 'bg-amber-500/15 text-amber-300'
                                  : 'bg-emerald-500/15 text-emerald-300'
                              }`}
                            >
                              {col.missing_count.toLocaleString()} ({col.missing_pct}%)
                            </span>
                          </td>
                          <td className="p-2.5 text-slate-300">{col.unique_count.toLocaleString()}</td>
                          <td className="p-2.5 text-slate-400 max-w-xs truncate">{col.sample_value ?? '—'}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </>
          )}
        </div>
      )}
    </div>
  );
};
