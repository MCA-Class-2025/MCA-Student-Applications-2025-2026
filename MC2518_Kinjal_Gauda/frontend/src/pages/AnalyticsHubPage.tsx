import React, { useEffect, useState } from 'react';
import {
  LayoutGrid,
  Users,
  BarChart3,
  Database,
  BrainCircuit,
  Scale,
  BookOpen,
} from 'lucide-react';
import { analyticsDashboardApi } from '../services/analyticsDashboardApi';
import { OverviewTab } from './analytics/OverviewTab';
import { StudentAnalyticsTab } from './analytics/StudentAnalyticsTab';
import { EdaExplorerTab } from './analytics/EdaExplorerTab';
import { DataFusionTab } from './analytics/DataFusionTab';
import { MachineLearningTab } from './analytics/MachineLearningTab';
import { ModelComparisonTab } from './analytics/ModelComparisonTab';
import { ResourceAnalyticsTab } from './analytics/ResourceAnalyticsTab';

export type AnalyticsSubTab =
  | 'overview'
  | 'student-analytics'
  | 'eda-explorer'
  | 'data-fusion'
  | 'machine-learning'
  | 'model-comparison'
  | 'resource-analytics';

const TABS: { id: AnalyticsSubTab; label: string; icon: React.ComponentType<{ className?: string }> }[] = [
  { id: 'overview', label: 'Overview', icon: LayoutGrid },
  { id: 'student-analytics', label: 'Student Analytics', icon: Users },
  { id: 'eda-explorer', label: 'EDA Explorer', icon: BarChart3 },
  { id: 'data-fusion', label: 'Data Fusion', icon: Database },
  { id: 'machine-learning', label: 'Machine Learning', icon: BrainCircuit },
  { id: 'model-comparison', label: 'Model Comparison', icon: Scale },
  { id: 'resource-analytics', label: 'Resource Analytics', icon: BookOpen },
];

export const AnalyticsHubPage: React.FC = () => {
  const [activeSubTab, setActiveSubTab] = useState<AnalyticsSubTab>('overview');
  const [topics, setTopics] = useState<string[]>([]);
  const [placementStatuses, setPlacementStatuses] = useState<string[]>(['Placed', 'Not Placed']);
  const [selectedTopic, setSelectedTopic] = useState<string>('All');
  const [selectedPlacement, setSelectedPlacement] = useState<string>('All');
  const [headerMeta, setHeaderMeta] = useState<{
    rows: number;
    cols: number;
    bestCls?: string;
    bestReg?: string;
  } | null>(null);

  useEffect(() => {
    analyticsDashboardApi
      .getFilterOptions()
      .then((res) => {
        setTopics(res.topics);
        setPlacementStatuses(res.placement_statuses);
      })
      .catch(console.error);

    Promise.all([
      analyticsDashboardApi.getOverview(),
      analyticsDashboardApi.getMlResults(),
    ])
      .then(([ov, ml]) => {
        const bestClsModel = ml.classification.models.find(
          (m) => m.Model === ml.classification.winners.accuracy
        );
        const bestRegModel = ml.regression.models.find(
          (m) => m.Model === ml.regression.winners.r2
        );
        setHeaderMeta({
          rows: ov.kpis.dataset_total_students,
          cols: ov.kpis.total_attributes,
          bestCls: bestClsModel
            ? `${bestClsModel.Model} ${(bestClsModel.Accuracy * 100).toFixed(2)}%`
            : undefined,
          bestReg: bestRegModel ? `${bestRegModel.Model.split(' ')[0]} R² ${bestRegModel.R2.toFixed(4)}` : undefined,
        });
      })
      .catch(console.error);
  }, []);

  const handleResetFilters = () => {
    setSelectedTopic('All');
    setSelectedPlacement('All');
  };

  return (
    <div className="mx-auto max-w-[1440px] space-y-6">
      {/* Main Gradient Header */}
      <div className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-orange-500 via-pink-500 to-purple-600 p-6 sm:p-8 shadow-xl shadow-pink-950/30">
        <div className="absolute -right-16 -top-16 h-64 w-64 rounded-full bg-white/10 blur-2xl pointer-events-none" />
        <div className="relative z-10 flex flex-col gap-4 md:flex-row md:items-center md:justify-between">
          <div>
            <div className="inline-flex items-center gap-2 rounded-full bg-white/15 px-3 py-1 text-[11px] font-bold uppercase tracking-wider text-white backdrop-blur-sm">
              <span>
                {headerMeta
                  ? `${headerMeta.rows.toLocaleString()} Records • ${headerMeta.cols} Attributes • 8 ML Models`
                  : 'Loading Dataset & ML Metrics...'}
              </span>
            </div>
            <h1 className="mt-3 text-2xl font-extrabold tracking-tight text-white sm:text-3xl lg:text-4xl">
              PrepGenius AI Analytics
            </h1>
            <p className="mt-1 text-sm font-medium text-white/90 sm:text-base">
              Student Data Analytics | Data Fusion | Machine Learning
            </p>
          </div>

          <div className="flex flex-wrap gap-2 text-xs font-semibold text-white">
            <div className="rounded-2xl bg-slate-950/35 px-4 py-2.5 backdrop-blur-sm border border-white/15">
              <div className="text-[10px] uppercase tracking-wider text-white/75">Fused Dataset</div>
              <div className="text-sm font-bold">
                {headerMeta ? `${headerMeta.rows.toLocaleString()} × ${headerMeta.cols}` : '—'}
              </div>
            </div>
            <div className="rounded-2xl bg-slate-950/35 px-4 py-2.5 backdrop-blur-sm border border-white/15">
              <div className="text-[10px] uppercase tracking-wider text-white/75">Best Classifier</div>
              <div className="text-sm font-bold">{headerMeta?.bestCls || '—'}</div>
            </div>
            <div className="rounded-2xl bg-slate-950/35 px-4 py-2.5 backdrop-blur-sm border border-white/15">
              <div className="text-[10px] uppercase tracking-wider text-white/75">Best Regressor</div>
              <div className="text-sm font-bold">{headerMeta?.bestReg || '—'}</div>
            </div>
          </div>
        </div>
      </div>

      {/* Horizontal Tab Navigation Bar */}
      <div className="overflow-x-auto rounded-2xl border border-slate-800/90 bg-slate-900/90 p-1.5 backdrop-blur">
        <nav className="flex min-w-max items-center gap-1.5" aria-label="Analytics Dashboard Tabs">
          {TABS.map((tab) => {
            const Icon = tab.icon;
            const isActive = activeSubTab === tab.id;
            return (
              <button
                key={tab.id}
                type="button"
                onClick={() => setActiveSubTab(tab.id)}
                className={`inline-flex items-center gap-2 rounded-xl px-4 py-2.5 text-xs font-semibold transition-all duration-200 whitespace-nowrap ${
                  isActive
                    ? 'bg-gradient-to-r from-orange-500 via-pink-500 to-purple-600 text-white shadow-md shadow-pink-500/20'
                    : 'text-slate-300 hover:bg-slate-800/80 hover:text-white'
                }`}
              >
                <Icon className="h-4 w-4" />
                <span>{tab.label}</span>
              </button>
            );
          })}
        </nav>
      </div>

      {/* Active Tab Content */}
      <div>
        {activeSubTab === 'overview' && (
          <OverviewTab
            topics={topics}
            placementStatuses={placementStatuses}
            selectedTopic={selectedTopic}
            selectedPlacement={selectedPlacement}
            onTopicChange={setSelectedTopic}
            onPlacementChange={setSelectedPlacement}
            onResetFilters={handleResetFilters}
          />
        )}
        {activeSubTab === 'student-analytics' && (
          <StudentAnalyticsTab
            topics={topics}
            placementStatuses={placementStatuses}
            selectedTopic={selectedTopic}
            selectedPlacement={selectedPlacement}
            onTopicChange={setSelectedTopic}
            onPlacementChange={setSelectedPlacement}
            onResetFilters={handleResetFilters}
          />
        )}
        {activeSubTab === 'eda-explorer' && <EdaExplorerTab />}
        {activeSubTab === 'data-fusion' && <DataFusionTab />}
        {activeSubTab === 'machine-learning' && <MachineLearningTab />}
        {activeSubTab === 'model-comparison' && <ModelComparisonTab />}
        {activeSubTab === 'resource-analytics' && <ResourceAnalyticsTab />}
      </div>
    </div>
  );
};
