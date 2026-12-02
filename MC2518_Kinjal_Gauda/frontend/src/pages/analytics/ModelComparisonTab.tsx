import React, { useEffect, useState } from 'react';
import { Award, CheckCircle2, Layers, Scale } from 'lucide-react';
import {
  analyticsDashboardApi,
  MlResultsResponse,
} from '../../services/analyticsDashboardApi';
import {
  CHART_PALETTE,
  InteractiveHorizontalBarChart,
} from '../../components/analytics/Charts';

type ClsMetric = 'Accuracy' | 'Precision' | 'Recall' | 'F1 Score';
type RegMetric = 'R2' | 'MAE' | 'RMSE';

export const ModelComparisonTab: React.FC = () => {
  const [data, setData] = useState<MlResultsResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [clsMetric, setClsMetric] = useState<ClsMetric>('Accuracy');
  const [regMetric, setRegMetric] = useState<RegMetric>('R2');
  const [inspectedCls, setInspectedCls] = useState<string>('');
  const [inspectedReg, setInspectedReg] = useState<string>('');

  useEffect(() => {
    let active = true;
    setLoading(true);
    analyticsDashboardApi
      .getMlResults()
      .then((res) => {
        if (active) {
          setData(res);
          if (res.classification.models.length > 0) {
            setInspectedCls(res.classification.winners.accuracy || res.classification.models[0].Model);
          }
          if (res.regression.models.length > 0) {
            setInspectedReg(res.regression.winners.r2 || res.regression.models[0].Model);
          }
        }
      })
      .catch((err) => {
        if (active) setError(err?.response?.data?.error?.message || err.message || 'Failed to load model comparison.');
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
        <p className="mt-3 text-sm text-slate-400">Loading model comparison workspace...</p>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="rounded-2xl border border-rose-500/40 bg-rose-950/30 p-6 text-sm text-rose-200">
        {error || 'Unable to load model comparison.'}
      </div>
    );
  }

  const clsSorted = [...data.classification.models].sort((a, b) => b[clsMetric] - a[clsMetric]);
  const regSorted = [...data.regression.models].sort((a, b) =>
    regMetric === 'R2' ? b.R2 - a.R2 : a[regMetric] - b[regMetric]
  );

  const selectedClsObj = data.classification.models.find((m) => m.Model === inspectedCls);
  const selectedClsCM = data.classification.confusion_matrices[inspectedCls];
  const selectedRegObj = data.regression.models.find((m) => m.Model === inspectedReg);

  return (
    <div className="space-y-8">
      {/* Separation Notice */}
      <div className="flex flex-col gap-2 rounded-2xl border border-indigo-500/30 bg-slate-900/80 p-5 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex items-center gap-3">
          <Scale className="h-5 w-5 text-indigo-400 shrink-0" />
          <div>
            <h2 className="text-base font-bold text-white">Interactive Model Comparison</h2>
            <p className="text-xs text-slate-400">
              Classification (Placement_Status) and Regression (Starting_Salary_USD) are benchmarked independently so incompatible metrics are never mixed.
            </p>
          </div>
        </div>
        <span className="font-mono text-[11px] text-slate-300 bg-slate-950 border border-slate-800 rounded-xl px-3 py-1.5 self-start">
          Source: {data.source_files.comparison_csv}
        </span>
      </div>

      {/* SECTION A: CLASSIFICATION COMPARISON */}
      <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 space-y-6">
        <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
          <div>
            <h3 className="text-base font-extrabold text-white">Classification Model Benchmark (5 Models)</h3>
            <p className="text-xs text-slate-400">Choose a metric to rank models and click any model to inspect details</p>
          </div>

          <div className="flex flex-wrap gap-1.5 rounded-xl border border-slate-800 bg-slate-950 p-1">
            {(['Accuracy', 'Precision', 'Recall', 'F1 Score'] as ClsMetric[]).map((m) => (
              <button
                key={m}
                type="button"
                onClick={() => setClsMetric(m)}
                className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                  clsMetric === m
                    ? 'bg-gradient-to-r from-orange-500 via-pink-500 to-purple-600 text-white'
                    : 'text-slate-400 hover:text-white'
                }`}
              >
                {m}
              </button>
            ))}
          </div>
        </div>

        {/* Metric Winners Strip */}
        <div className="grid grid-cols-2 gap-3 lg:grid-cols-4">
          {[
            { label: 'Best Accuracy', winner: data.classification.winners.accuracy },
            { label: 'Best Precision', winner: data.classification.winners.precision },
            { label: 'Best Recall', winner: data.classification.winners.recall },
            { label: 'Best F1 Score', winner: data.classification.winners.f1_score },
          ].map((w) => (
            <div key={w.label} className="rounded-xl border border-emerald-500/25 bg-emerald-950/15 p-3">
              <div className="text-[11px] text-slate-400 flex items-center gap-1.5">
                <Award className="h-3.5 w-3.5 text-emerald-400" />
                <span>{w.label}</span>
              </div>
              <div className="mt-1 text-sm font-bold text-white">{w.winner || '—'}</div>
            </div>
          ))}
        </div>

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          <div className="lg:col-span-7 space-y-4">
            <InteractiveHorizontalBarChart
              data={clsSorted.map((m, idx) => ({
                label: m.Model,
                value: Number((m[clsMetric] * 100).toFixed(2)),
                secondaryText: `Rank #${idx + 1}`,
                color: CHART_PALETTE[idx % CHART_PALETTE.length],
              }))}
              valueFormatter={(v) => `${v.toFixed(2)}%`}
            />
          </div>

          <div className="lg:col-span-5 rounded-xl border border-slate-800 bg-slate-950/80 p-5 space-y-4">
            <div className="flex items-center justify-between gap-2">
              <h4 className="text-sm font-bold text-white">Model Detail Inspector</h4>
              <select
                aria-label="Inspect classification model"
                value={inspectedCls}
                onChange={(e) => setInspectedCls(e.target.value)}
                className="rounded-lg border border-slate-700 bg-slate-900 px-2.5 py-1 text-xs text-white focus:outline-none"
              >
                {data.classification.models.map((m) => (
                  <option key={m.Model} value={m.Model}>
                    {m.Model}
                  </option>
                ))}
              </select>
            </div>

            {selectedClsObj && (
              <div className="space-y-3 text-xs">
                <div className="grid grid-cols-2 gap-2.5">
                  <div className="rounded-lg bg-slate-900 p-2.5">
                    <span className="text-slate-400 block">Accuracy</span>
                    <strong className="text-base text-sky-400">{(selectedClsObj.Accuracy * 100).toFixed(2)}%</strong>
                  </div>
                  <div className="rounded-lg bg-slate-900 p-2.5">
                    <span className="text-slate-400 block">F1 Score</span>
                    <strong className="text-base text-emerald-400">{(selectedClsObj['F1 Score'] * 100).toFixed(2)}%</strong>
                  </div>
                  <div className="rounded-lg bg-slate-900 p-2.5">
                    <span className="text-slate-400 block">Precision</span>
                    <strong className="text-base text-white">{(selectedClsObj.Precision * 100).toFixed(2)}%</strong>
                  </div>
                  <div className="rounded-lg bg-slate-900 p-2.5">
                    <span className="text-slate-400 block">Recall</span>
                    <strong className="text-base text-white">{(selectedClsObj.Recall * 100).toFixed(2)}%</strong>
                  </div>
                </div>

                {selectedClsCM && (
                  <div className="rounded-lg border border-slate-800 bg-slate-900/70 p-3 space-y-1.5">
                    <div className="font-semibold text-slate-200">Test Confusion Breakdown (10,000 rows)</div>
                    <div className="grid grid-cols-2 gap-2 text-[11px] text-slate-300">
                      <span>True Placed (TP): <strong className="text-sky-300">{selectedClsCM.tp.toLocaleString()}</strong></span>
                      <span>True Not Placed (TN): <strong className="text-emerald-300">{selectedClsCM.tn.toLocaleString()}</strong></span>
                      <span>False Positive (FP): <strong className="text-rose-300">{selectedClsCM.fp.toLocaleString()}</strong></span>
                      <span>False Negative (FN): <strong className="text-amber-300">{selectedClsCM.fn.toLocaleString()}</strong></span>
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      </div>

      {/* SECTION B: REGRESSION COMPARISON */}
      <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 space-y-6">
        <div className="flex flex-col gap-3 md:flex-row md:items-center md:justify-between">
          <div>
            <h3 className="text-base font-extrabold text-white">Regression Model Benchmark (3 Models)</h3>
            <p className="text-xs text-slate-400">Higher R² is better; lower MAE and RMSE indicate lower dollar prediction error</p>
          </div>

          <div className="flex flex-wrap gap-1.5 rounded-xl border border-slate-800 bg-slate-950 p-1">
            {(['R2', 'MAE', 'RMSE'] as RegMetric[]).map((m) => (
              <button
                key={m}
                type="button"
                onClick={() => setRegMetric(m)}
                className={`rounded-lg px-3 py-1.5 text-xs font-semibold transition ${
                  regMetric === m
                    ? 'bg-gradient-to-r from-orange-500 via-pink-500 to-purple-600 text-white'
                    : 'text-slate-400 hover:text-white'
                }`}
              >
                {m}
              </button>
            ))}
          </div>
        </div>

        <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
          {[
            { label: 'Highest R² Score', winner: data.regression.winners.r2 },
            { label: 'Lowest MAE ($)', winner: data.regression.winners.mae },
            { label: 'Lowest RMSE ($)', winner: data.regression.winners.rmse },
          ].map((w) => (
            <div key={w.label} className="rounded-xl border border-purple-500/25 bg-purple-950/15 p-3">
              <div className="text-[11px] text-slate-400 flex items-center gap-1.5">
                <CheckCircle2 className="h-3.5 w-3.5 text-purple-400" />
                <span>{w.label}</span>
              </div>
              <div className="mt-1 text-sm font-bold text-white">{w.winner || '—'}</div>
            </div>
          ))}
        </div>

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          <div className="lg:col-span-7">
            <InteractiveHorizontalBarChart
              data={regSorted.map((m, idx) => ({
                label: m.Model,
                value: m[regMetric],
                secondaryText: `Rank #${idx + 1}`,
                color: CHART_PALETTE[(idx + 3) % CHART_PALETTE.length],
              }))}
              valueFormatter={(v) => (regMetric === 'R2' ? v.toFixed(4) : `$${v.toLocaleString()}`)}
            />
          </div>

          <div className="lg:col-span-5 rounded-xl border border-slate-800 bg-slate-950/80 p-5 space-y-4">
            <div className="flex items-center justify-between gap-2">
              <h4 className="text-sm font-bold text-white">Regression Detail Inspector</h4>
              <select
                aria-label="Inspect regression model"
                value={inspectedReg}
                onChange={(e) => setInspectedReg(e.target.value)}
                className="rounded-lg border border-slate-700 bg-slate-900 px-2.5 py-1 text-xs text-white focus:outline-none"
              >
                {data.regression.models.map((m) => (
                  <option key={m.Model} value={m.Model}>
                    {m.Model}
                  </option>
                ))}
              </select>
            </div>

            {selectedRegObj && (
              <div className="grid grid-cols-3 gap-2.5 text-xs">
                <div className="rounded-lg bg-slate-900 p-2.5">
                  <span className="text-slate-400 block">R² Score</span>
                  <strong className="text-base text-purple-300">{selectedRegObj.R2.toFixed(4)}</strong>
                </div>
                <div className="rounded-lg bg-slate-900 p-2.5">
                  <span className="text-slate-400 block">MAE</span>
                  <strong className="text-base text-white">${selectedRegObj.MAE.toLocaleString()}</strong>
                </div>
                <div className="rounded-lg bg-slate-900 p-2.5">
                  <span className="text-slate-400 block">RMSE</span>
                  <strong className="text-base text-white">${selectedRegObj.RMSE.toLocaleString()}</strong>
                </div>
              </div>
            )}

            <p className="text-xs text-slate-400 leading-relaxed">
              Polynomial Regression (Degree 2) outperforms Simple and Multiple Linear Regression across every regression metric by capturing non-linear interactions among numerical student attributes.
            </p>
          </div>
        </div>
      </div>

      {/* Unified Reference Table from model_comparison.csv */}
      <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 space-y-3">
        <div className="flex items-center gap-2">
          <Layers className="h-4 w-4 text-sky-400" />
          <h3 className="text-sm font-bold text-white">Raw CSV Record — ml_results/model_comparison.csv</h3>
        </div>
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-800 text-slate-400">
              <tr>
                <th className="py-2 pr-3">Model</th>
                <th className="py-2 pr-3">Task Type</th>
                <th className="py-2 pr-3">Primary Metric</th>
                <th className="py-2 pr-3">Precision</th>
                <th className="py-2 pr-3">Recall</th>
                <th className="py-2 pr-3">F1 Score</th>
                <th className="py-2 pr-3">MAE</th>
                <th className="py-2 pr-3">RMSE</th>
                <th className="py-2">R²</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {data.raw_comparison_table.map((row, idx) => (
                <tr key={idx} className="hover:bg-slate-800/30">
                  <td className="py-2.5 pr-3 font-semibold text-white">{row['Model']}</td>
                  <td className="py-2.5 pr-3 text-slate-300">{row['Type']}</td>
                  <td className="py-2.5 pr-3 font-mono text-sky-300">{row['Accuracy/Metric']}</td>
                  <td className="py-2.5 pr-3 font-mono text-slate-300">{row['Precision']}</td>
                  <td className="py-2.5 pr-3 font-mono text-slate-300">{row['Recall']}</td>
                  <td className="py-2.5 pr-3 font-mono text-slate-300">{row['F1 Score']}</td>
                  <td className="py-2.5 pr-3 font-mono text-slate-300">{row['MAE']}</td>
                  <td className="py-2.5 pr-3 font-mono text-slate-300">{row['RMSE']}</td>
                  <td className="py-2.5 font-mono text-purple-300">{row['R2']}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
