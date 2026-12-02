import React, { useEffect, useState } from 'react';
import { BrainCircuit, Trophy, Image as ImageIcon, BarChart3, Target, TrendingUp } from 'lucide-react';
import {
  analyticsDashboardApi,
  MlResultsResponse,
} from '../../services/analyticsDashboardApi';
import {
  CHART_PALETTE,
  InteractiveHorizontalBarChart,
  InteractiveScatterPlot,
} from '../../components/analytics/Charts';

export const MachineLearningTab: React.FC = () => {
  const [data, setData] = useState<MlResultsResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedClsModel, setSelectedClsModel] = useState<string>('');
  const [selectedRegModel, setSelectedRegModel] = useState<string>('');
  const [showOriginalPlots, setShowOriginalPlots] = useState<boolean>(false);

  useEffect(() => {
    let active = true;
    setLoading(true);
    analyticsDashboardApi
      .getMlResults()
      .then((res) => {
        if (active) {
          setData(res);
          if (res.classification.models.length > 0) {
            setSelectedClsModel(
              res.classification.winners.accuracy || res.classification.models[0].Model
            );
          }
          if (res.regression.models.length > 0) {
            setSelectedRegModel(res.regression.winners.r2 || res.regression.models[0].Model);
          }
        }
      })
      .catch((err) => {
        if (active) setError(err?.response?.data?.error?.message || err.message || 'Failed to load ML results.');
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
        <div className="mx-auto h-9 w-9 animate-spin rounded-full border-4 border-pink-500 border-t-transparent" />
        <p className="mt-3 text-sm text-slate-400">
          Loading Task 2 ML results & evaluating confusion matrices on 10,000 test records...
        </p>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="rounded-2xl border border-rose-500/40 bg-rose-950/30 p-6 text-sm text-rose-200">
        {error || 'Unable to load ML results.'}
      </div>
    );
  }

  const activeCM = data.classification.confusion_matrices[selectedClsModel];
  const activeRegPoints = data.regression.actual_vs_predicted[selectedRegModel] || [];

  return (
    <div className="space-y-8">
      {/* Header Metadata & Plot Mode Toggle */}
      <div className="flex flex-col gap-4 rounded-2xl border border-slate-800/90 bg-slate-900/80 p-5 md:flex-row md:items-center md:justify-between">
        <div>
          <h2 className="text-lg font-bold text-white flex items-center gap-2">
            <BrainCircuit className="h-5 w-5 text-pink-400" />
            <span>Task 2 — Machine Learning Results (8 Algorithms)</span>
          </h2>
          <p className="text-xs text-slate-400 mt-1">
            Read dynamically from{' '}
            <span className="font-mono text-slate-200">{data.source_files.classification_csv}</span> &{' '}
            <span className="font-mono text-slate-200">{data.source_files.regression_csv}</span> •{' '}
            {data.split_info.split_ratio} ({data.split_info.test_size.toLocaleString()} test samples)
          </p>
        </div>

        <button
          type="button"
          onClick={() => setShowOriginalPlots((v) => !v)}
          className="inline-flex items-center gap-2 rounded-xl border border-slate-700 bg-slate-950 px-4 py-2 text-xs font-semibold text-white hover:border-pink-500/50 transition self-start"
        >
          {showOriginalPlots ? <BarChart3 className="h-4 w-4 text-sky-400" /> : <ImageIcon className="h-4 w-4 text-pink-400" />}
          <span>{showOriginalPlots ? 'Show Interactive Charts' : 'View Saved ml_results/*.png Plots'}</span>
        </button>
      </div>

      {showOriginalPlots && (
        <div className="grid grid-cols-1 gap-6 md:grid-cols-2">
          {data.plot_images.map((img) => (
            <div key={img.id} className="rounded-2xl border border-slate-800 bg-slate-900/80 p-4 space-y-3">
              <h4 className="text-sm font-bold text-white">{img.title}</h4>
              <div className="overflow-hidden rounded-xl border border-slate-800 bg-white">
                <img src={img.url} alt={img.title} className="w-full h-auto object-contain" />
              </div>
            </div>
          ))}
        </div>
      )}

      {/* SUBSECTION 1: CLASSIFICATION */}
      <section className="space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2.5">
            <Target className="h-5 w-5 text-sky-400" />
            <div>
              <h3 className="text-base font-extrabold text-white">
                1. Classification Models — Target: {data.split_info.classification_target}
              </h3>
              <p className="text-xs text-slate-400">
                5 algorithms evaluated on 10,000 stratified test records (Placed vs Not Placed)
              </p>
            </div>
          </div>
          {data.classification.winners.accuracy && (
            <span className="inline-flex items-center gap-1.5 rounded-full border border-emerald-500/30 bg-emerald-500/10 px-3 py-1 text-xs font-bold text-emerald-300">
              <Trophy className="h-3.5 w-3.5" />
              Best Accuracy: {data.classification.winners.accuracy}
            </span>
          )}
        </div>

        {/* 5 Classifier Cards */}
        <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-5">
          {data.classification.models.map((m) => {
            const isSelected = selectedClsModel === m.Model;
            const isTop = data.classification.winners.accuracy === m.Model;
            return (
              <button
                key={m.Model}
                type="button"
                onClick={() => setSelectedClsModel(m.Model)}
                className={`rounded-2xl border p-4 text-left transition-all ${
                  isSelected
                    ? 'border-pink-500 bg-gradient-to-br from-pink-500/15 to-purple-600/10 shadow-lg shadow-pink-500/10'
                    : 'border-slate-800/90 bg-slate-900/80 hover:border-slate-600'
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="text-xs font-bold text-white truncate">{m.Model}</span>
                  {isTop && (
                    <span className="rounded bg-emerald-500/20 px-1.5 py-0.5 text-[10px] font-bold text-emerald-300">
                      BEST
                    </span>
                  )}
                </div>
                <div className="mt-2 text-2xl font-extrabold text-sky-400">
                  {(m.Accuracy * 100).toFixed(2)}%
                </div>
                <div className="mt-2 grid grid-cols-3 gap-1 border-t border-slate-800 pt-2 text-[10px] text-slate-400">
                  <div>
                    <span className="block">Prec</span>
                    <strong className="text-slate-200">{(m.Precision * 100).toFixed(1)}%</strong>
                  </div>
                  <div>
                    <span className="block">Rec</span>
                    <strong className="text-slate-200">{(m.Recall * 100).toFixed(1)}%</strong>
                  </div>
                  <div>
                    <span className="block">F1</span>
                    <strong className="text-slate-200">{(m['F1 Score'] * 100).toFixed(1)}%</strong>
                  </div>
                </div>
              </button>
            );
          })}
        </div>

        {/* Comparison Chart + Confusion Matrix Inspector + Table */}
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 lg:col-span-6 space-y-4">
            <h4 className="text-sm font-bold text-white">Classification Accuracy Comparison</h4>
            <InteractiveHorizontalBarChart
              data={data.classification.models.map((m, idx) => ({
                label: m.Model,
                value: Number((m.Accuracy * 100).toFixed(2)),
                secondaryText: `F1: ${(m['F1 Score'] * 100).toFixed(2)}%`,
                color: CHART_PALETTE[idx % CHART_PALETTE.length],
              }))}
              valueFormatter={(v) => `${v.toFixed(2)}%`}
            />

            <div className="overflow-x-auto pt-2">
              <table className="w-full text-left text-xs">
                <thead className="border-b border-slate-800 text-slate-400">
                  <tr>
                    <th className="py-2 pr-3">Model</th>
                    <th className="py-2 pr-3">Accuracy</th>
                    <th className="py-2 pr-3">Precision</th>
                    <th className="py-2 pr-3">Recall</th>
                    <th className="py-2">F1-Score</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/70">
                  {data.classification.models.map((m) => (
                    <tr
                      key={m.Model}
                      onClick={() => setSelectedClsModel(m.Model)}
                      className={`cursor-pointer hover:bg-slate-800/40 ${
                        selectedClsModel === m.Model ? 'bg-slate-800/60' : ''
                      }`}
                    >
                      <td className="py-2.5 pr-3 font-semibold text-white">{m.Model}</td>
                      <td className="py-2.5 pr-3 font-mono text-sky-300">{(m.Accuracy * 100).toFixed(2)}%</td>
                      <td className="py-2.5 pr-3 font-mono text-slate-200">{(m.Precision * 100).toFixed(2)}%</td>
                      <td className="py-2.5 pr-3 font-mono text-slate-200">{(m.Recall * 100).toFixed(2)}%</td>
                      <td className="py-2.5 font-mono text-emerald-300">{(m['F1 Score'] * 100).toFixed(2)}%</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 lg:col-span-6 space-y-4">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h4 className="text-sm font-bold text-white">Confusion Matrix — {selectedClsModel}</h4>
                <p className="text-xs text-slate-400">Click any model card or select below to inspect</p>
              </div>
              <select
                aria-label="Select classification model"
                value={selectedClsModel}
                onChange={(e) => setSelectedClsModel(e.target.value)}
                className="rounded-xl border border-slate-700 bg-slate-950 px-3 py-1.5 text-xs text-white focus:border-pink-500 focus:outline-none"
              >
                {data.classification.models.map((m) => (
                  <option key={m.Model} value={m.Model}>
                    {m.Model}
                  </option>
                ))}
              </select>
            </div>

            {activeCM ? (
              <div className="space-y-4">
                <div className="grid grid-cols-3 gap-2 text-center text-xs">
                  <div />
                  <div className="rounded-lg bg-slate-950 py-1.5 font-semibold text-slate-300">
                    Pred: Not Placed
                  </div>
                  <div className="rounded-lg bg-slate-950 py-1.5 font-semibold text-slate-300">
                    Pred: Placed
                  </div>

                  <div className="flex items-center justify-center rounded-lg bg-slate-950 px-2 font-semibold text-slate-300">
                    Actual: Not Placed
                  </div>
                  <div className="rounded-xl border border-emerald-500/40 bg-emerald-500/15 p-4">
                    <div className="text-xl font-extrabold text-emerald-300">{activeCM.tn.toLocaleString()}</div>
                    <div className="text-[10px] uppercase tracking-wider text-slate-300 mt-1">True Negative</div>
                  </div>
                  <div className="rounded-xl border border-rose-500/30 bg-rose-500/10 p-4">
                    <div className="text-xl font-extrabold text-rose-300">{activeCM.fp.toLocaleString()}</div>
                    <div className="text-[10px] uppercase tracking-wider text-slate-300 mt-1">False Positive</div>
                  </div>

                  <div className="flex items-center justify-center rounded-lg bg-slate-950 px-2 font-semibold text-slate-300">
                    Actual: Placed
                  </div>
                  <div className="rounded-xl border border-amber-500/30 bg-amber-500/10 p-4">
                    <div className="text-xl font-extrabold text-amber-300">{activeCM.fn.toLocaleString()}</div>
                    <div className="text-[10px] uppercase tracking-wider text-slate-300 mt-1">False Negative</div>
                  </div>
                  <div className="rounded-xl border border-sky-500/40 bg-sky-500/15 p-4">
                    <div className="text-xl font-extrabold text-sky-300">{activeCM.tp.toLocaleString()}</div>
                    <div className="text-[10px] uppercase tracking-wider text-slate-300 mt-1">True Positive</div>
                  </div>
                </div>

                <div className="text-[11px] text-slate-400 text-center">
                  Evaluated on {activeCM.test_samples.toLocaleString()} held-out test records using saved{' '}
                  <span className="font-mono text-slate-300">.joblib</span> model.
                </div>
              </div>
            ) : (
              <div className="py-10 text-center text-xs text-slate-400">
                Confusion matrix not available for this model.
              </div>
            )}
          </div>
        </div>
      </section>

      {/* SUBSECTION 2: REGRESSION */}
      <section className="space-y-5">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2.5">
            <TrendingUp className="h-5 w-5 text-emerald-400" />
            <div>
              <h3 className="text-base font-extrabold text-white">
                2. Regression Models — Target: {data.split_info.regression_target}
              </h3>
              <p className="text-xs text-slate-400">
                3 salary prediction models evaluated on 10,000 test records
              </p>
            </div>
          </div>
          {data.regression.winners.r2 && (
            <span className="inline-flex items-center gap-1.5 rounded-full border border-purple-500/30 bg-purple-500/10 px-3 py-1 text-xs font-bold text-purple-300">
              <Trophy className="h-3.5 w-3.5" />
              Highest R² & Lowest MAE: {data.regression.winners.r2}
            </span>
          )}
        </div>

        {/* 3 Regression Cards */}
        <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
          {data.regression.models.map((m) => {
            const isSelected = selectedRegModel === m.Model;
            const isTop = data.regression.winners.r2 === m.Model;
            return (
              <button
                key={m.Model}
                type="button"
                onClick={() => setSelectedRegModel(m.Model)}
                className={`rounded-2xl border p-5 text-left transition-all ${
                  isSelected
                    ? 'border-purple-500 bg-gradient-to-br from-purple-500/15 to-sky-500/10 shadow-lg shadow-purple-500/10'
                    : 'border-slate-800/90 bg-slate-900/80 hover:border-slate-600'
                }`}
              >
                <div className="flex items-center justify-between gap-2">
                  <span className="text-sm font-bold text-white">{m.Model}</span>
                  {isTop && (
                    <span className="rounded bg-emerald-500/20 px-2 py-0.5 text-[10px] font-bold text-emerald-300">
                      BEST FIT
                    </span>
                  )}
                </div>
                <div className="mt-3 flex items-baseline gap-2">
                  <span className="text-2xl font-extrabold text-purple-300">R² = {m.R2.toFixed(4)}</span>
                </div>
                <div className="mt-3 grid grid-cols-2 gap-2 border-t border-slate-800 pt-3 text-xs">
                  <div>
                    <span className="text-slate-400 block">MAE</span>
                    <strong className="font-mono text-white">${m.MAE.toLocaleString()}</strong>
                  </div>
                  <div>
                    <span className="text-slate-400 block">RMSE</span>
                    <strong className="font-mono text-white">${m.RMSE.toLocaleString()}</strong>
                  </div>
                </div>
              </button>
            );
          })}
        </div>

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 lg:col-span-5 space-y-4">
            <h4 className="text-sm font-bold text-white">Regression Model Comparison (R² Score)</h4>
            <InteractiveHorizontalBarChart
              data={data.regression.models.map((m, idx) => ({
                label: m.Model,
                value: m.R2,
                secondaryText: `MAE $${m.MAE.toLocaleString()} • RMSE $${m.RMSE.toLocaleString()}`,
                color: CHART_PALETTE[(idx + 2) % CHART_PALETTE.length],
              }))}
              valueFormatter={(v) => `R² ${v.toFixed(4)}`}
            />

            <div className="overflow-x-auto pt-2">
              <table className="w-full text-left text-xs">
                <thead className="border-b border-slate-800 text-slate-400">
                  <tr>
                    <th className="py-2 pr-3">Model</th>
                    <th className="py-2 pr-3">MAE</th>
                    <th className="py-2 pr-3">RMSE</th>
                    <th className="py-2">R²</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-800/70">
                  {data.regression.models.map((m) => (
                    <tr
                      key={m.Model}
                      onClick={() => setSelectedRegModel(m.Model)}
                      className={`cursor-pointer hover:bg-slate-800/40 ${
                        selectedRegModel === m.Model ? 'bg-slate-800/60' : ''
                      }`}
                    >
                      <td className="py-2.5 pr-3 font-semibold text-white">{m.Model}</td>
                      <td className="py-2.5 pr-3 font-mono text-slate-200">${m.MAE.toLocaleString()}</td>
                      <td className="py-2.5 pr-3 font-mono text-slate-200">${m.RMSE.toLocaleString()}</td>
                      <td className="py-2.5 font-mono text-purple-300 font-bold">{m.R2.toFixed(4)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 lg:col-span-7 space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h4 className="text-sm font-bold text-white">
                  Actual vs Predicted Starting Salary — {selectedRegModel}
                </h4>
                <p className="text-xs text-slate-400">
                  Orange dashed line represents ideal fit (y = x) • 350 sampled test points
                </p>
              </div>
              <select
                aria-label="Select regression model"
                value={selectedRegModel}
                onChange={(e) => setSelectedRegModel(e.target.value)}
                className="rounded-xl border border-slate-700 bg-slate-950 px-3 py-1.5 text-xs text-white focus:border-pink-500 focus:outline-none"
              >
                {data.regression.models.map((m) => (
                  <option key={m.Model} value={m.Model}>
                    {m.Model}
                  </option>
                ))}
              </select>
            </div>

            <InteractiveScatterPlot
              points={activeRegPoints.map((pt) => ({
                x: pt.actual,
                y: pt.predicted,
                group: selectedRegModel,
              }))}
              xLabel="Actual Starting Salary (USD)"
              yLabel="Predicted Starting Salary (USD)"
              showDiagonal
              height={265}
            />
          </div>
        </div>
      </section>
    </div>
  );
};
