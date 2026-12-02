import React, { useEffect, useState } from 'react';
import { Database, Layers, AlertCircle, ShieldCheck, ArrowRightLeft } from 'lucide-react';
import {
  analyticsDashboardApi,
  DataFusionResponse,
} from '../../services/analyticsDashboardApi';
import {
  CHART_PALETTE,
  GroupedComparisonBarChart,
  InteractiveDonutChart,
  InteractiveHorizontalBarChart,
} from '../../components/analytics/Charts';

export const DataFusionTab: React.FC = () => {
  const [data, setData] = useState<DataFusionResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    let active = true;
    setLoading(true);
    analyticsDashboardApi
      .getDataFusion()
      .then((res) => {
        if (active) setData(res);
      })
      .catch((err) => {
        if (active) setError(err?.response?.data?.error?.message || err.message || 'Failed to load data fusion analytics.');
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
        <div className="mx-auto h-9 w-9 animate-spin rounded-full border-4 border-purple-500 border-t-transparent" />
        <p className="mt-3 text-sm text-slate-400">Analyzing data fusion lineage & coverage...</p>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="rounded-2xl border border-rose-500/40 bg-rose-950/30 p-6 text-sm text-rose-200">
        {error || 'Unable to load Data Fusion analytics.'}
      </div>
    );
  }

  const { original_overview, fused_overview, resource_availability } = data;

  const badgeClass = (classification: string) => {
    if (classification.includes('ORIGINAL')) return 'border-emerald-500/30 bg-emerald-500/10 text-emerald-300';
    if (classification.includes('SYNTHETIC')) return 'border-amber-500/30 bg-amber-500/10 text-amber-300';
    if (classification.includes('DYNAMIC BACKEND')) return 'border-purple-500/30 bg-purple-500/10 text-purple-300';
    return 'border-sky-500/30 bg-sky-500/10 text-sky-300';
  };

  return (
    <div className="space-y-6">
      {/* Original vs Fused Overview Cards */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2.5">
              <Database className="h-5 w-5 text-sky-400" />
              <h3 className="text-base font-bold text-white">Original Source Datasets</h3>
            </div>
            <span className="rounded-full border border-emerald-500/30 bg-emerald-500/10 px-2.5 py-0.5 text-[11px] font-semibold text-emerald-300">
              ORIGINAL RAW FILES
            </span>
          </div>

          <div className="grid grid-cols-2 gap-3 sm:grid-cols-3 text-xs">
            <div className="rounded-xl border border-slate-800 bg-slate-950/75 p-3">
              <div className="text-slate-400">Student Core CSV</div>
              <div className="mt-1 text-lg font-extrabold text-white">
                {original_overview.student_records.toLocaleString()}
              </div>
              <div className="text-[11px] text-slate-500">{original_overview.student_columns} columns</div>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-950/75 p-3">
              <div className="text-slate-400">Books Catalog</div>
              <div className="mt-1 text-lg font-extrabold text-white">
                {original_overview.books_catalog.toLocaleString()}
              </div>
              <div className="text-[11px] text-slate-500">data/books.csv</div>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-950/75 p-3">
              <div className="text-slate-400">YouTube Catalog</div>
              <div className="mt-1 text-lg font-extrabold text-white">
                {original_overview.youtube_catalog.toLocaleString()}
              </div>
              <div className="text-[11px] text-slate-500">data/yt data.csv</div>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-950/75 p-3">
              <div className="text-slate-400">arXiv Indexed</div>
              <div className="mt-1 text-lg font-extrabold text-white">
                {original_overview.arxiv_indexed_catalog.toLocaleString()}
              </div>
              <div className="text-[11px] text-slate-500">arXiv_scientific_dataset.csv</div>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-950/75 p-3">
              <div className="text-slate-400">Cities Master</div>
              <div className="mt-1 text-lg font-extrabold text-white">
                {original_overview.cities_catalog.toLocaleString()}
              </div>
              <div className="text-[11px] text-slate-500">data/cities.xlsx</div>
            </div>
          </div>
        </div>

        <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 space-y-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2.5">
              <Layers className="h-5 w-5 text-pink-400" />
              <h3 className="text-base font-bold text-white">Fused Dataset Overview</h3>
            </div>
            <span className="rounded-full border border-sky-500/30 bg-sky-500/10 px-2.5 py-0.5 text-[11px] font-semibold text-sky-300">
              {fused_overview.student_records.toLocaleString()} × {fused_overview.total_columns}
            </span>
          </div>

          <div className="grid grid-cols-2 gap-3 text-xs">
            <div className="rounded-xl border border-slate-800 bg-slate-950/75 p-3">
              <div className="text-slate-400">Fused Output File</div>
              <div className="mt-1 font-mono font-bold text-white truncate">{fused_overview.filename}</div>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-950/75 p-3">
              <div className="text-slate-400">Topic Categories</div>
              <div className="mt-1 text-lg font-extrabold text-white">{fused_overview.topics_count} Normalized Topics</div>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-950/75 p-3">
              <div className="text-slate-400">Assigned Cities (Synthetic)</div>
              <div className="mt-1 text-lg font-extrabold text-amber-300">
                {fused_overview.unique_cities_assigned.toLocaleString()} unique cities
              </div>
            </div>
            <div className="rounded-xl border border-slate-800 bg-slate-950/75 p-3">
              <div className="text-slate-400">arXiv in Fused CSV?</div>
              <div className="mt-1 text-sm font-bold text-purple-300">
                No — Dynamic Runtime Match
              </div>
            </div>
          </div>

          <div className="rounded-xl border border-purple-500/30 bg-purple-950/20 p-3 text-xs text-purple-200">
            <strong>Transparency Note:</strong> {fused_overview.arxiv_note}
          </div>
        </div>
      </div>

      {/* Resource Availability Donut Charts (Books, YouTube, arXiv) */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 space-y-3">
          <div>
            <h3 className="text-sm font-bold text-white">Books Resource Availability (Fused CSV)</h3>
            <p className="text-xs text-slate-400">{resource_availability.books.origin}</p>
          </div>
          <InteractiveDonutChart
            data={[
              { name: 'Matched', value: resource_availability.books.matched, color: '#10b981' },
              { name: 'No Dynamic Match', value: resource_availability.books.missing, color: '#f59e0b' },
            ]}
            centerLabel="Books Match"
            centerValue={`${resource_availability.books.coverage_pct}%`}
            height={175}
          />
        </div>

        <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 space-y-3">
          <div>
            <h3 className="text-sm font-bold text-white">YouTube Resource Availability (Fused CSV)</h3>
            <p className="text-xs text-slate-400">{resource_availability.youtube.origin}</p>
          </div>
          <InteractiveDonutChart
            data={[
              { name: 'Matched', value: resource_availability.youtube.matched, color: '#38bdf8' },
              { name: 'No Dynamic Match', value: resource_availability.youtube.missing, color: '#f43f5e' },
            ]}
            centerLabel="YT Match"
            centerValue={`${resource_availability.youtube.coverage_pct}%`}
            height={175}
          />
        </div>

        <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 space-y-3">
          <div>
            <h3 className="text-sm font-bold text-white">arXiv Availability (Backend Runtime)</h3>
            <p className="text-xs text-slate-400">{resource_availability.arxiv.origin}</p>
          </div>
          <InteractiveDonutChart
            data={[
              {
                name: 'Dynamic Topic Coverage',
                value: resource_availability.arxiv.students_covered_dynamically,
                color: '#a855f7',
              },
              {
                name: 'Stored in 50k CSV',
                value: 0,
                color: '#475569',
              },
            ]}
            centerLabel="Topics Covered"
            centerValue={`${resource_availability.arxiv.topics_with_candidates}/${resource_availability.arxiv.total_topics}`}
            height={175}
          />
        </div>
      </div>

      {/* Topic-wise Resource Matching & Source Contribution */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 lg:col-span-7">
          <h3 className="text-base font-bold text-white mb-1">Topic-Wise Resource Matching (Books & YouTube)</h3>
          <p className="text-xs text-slate-400 mb-4">
            Matched vs missing dynamic resource records across all 6 topics in PrepGenius_FUSED_DATASET_50000.csv
          </p>
          <GroupedComparisonBarChart
            rows={data.topic_wise_matching.map((t) => ({
              label: t.topic,
              aValue: t.youtube_matched,
              bValue: t.youtube_missing,
            }))}
            aLabel="Matched (Books + YouTube)"
            bLabel="No Current Dynamic Match"
            aColor="#38bdf8"
            bColor="#f59e0b"
          />
        </div>

        <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 lg:col-span-5">
          <h3 className="text-base font-bold text-white mb-1">Source Column Contribution (73 Columns)</h3>
          <p className="text-xs text-slate-400 mb-4">
            Number of columns contributed by each original, derived, or synthetic source
          </p>
          <InteractiveHorizontalBarChart
            data={data.source_contributions.map((s, idx) => ({
              label: s.source,
              value: s.columns_in_fused_csv,
              secondaryText: s.classification,
              color: CHART_PALETTE[idx % CHART_PALETTE.length],
            }))}
            valueFormatter={(v) => `${v} cols`}
          />
        </div>
      </div>

      {/* Data Provenance & Attribution Table */}
      <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 space-y-4">
        <div className="flex items-center gap-2.5">
          <ShieldCheck className="h-5 w-5 text-emerald-400" />
          <div>
            <h3 className="text-base font-bold text-white">Data Provenance & Synthetic vs Original Attribution</h3>
            <p className="text-xs text-slate-400">
              Explicit classification of original datasets, derived topic rules, deterministic SHA-256 demo location mapping, and runtime arXiv matching
            </p>
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-800 text-slate-400">
              <tr>
                <th className="py-2.5 pr-4">Data Source</th>
                <th className="py-2.5 pr-4">Classification</th>
                <th className="py-2.5 pr-4">Cols in CSV</th>
                <th className="py-2.5 pr-4">Source Records</th>
                <th className="py-2.5">Description</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {data.source_contributions.map((src) => (
                <tr key={src.source} className="hover:bg-slate-800/30">
                  <td className="py-3 pr-4 font-semibold text-white whitespace-nowrap">{src.source}</td>
                  <td className="py-3 pr-4 whitespace-nowrap">
                    <span className={`rounded-full border px-2.5 py-0.5 text-[10px] font-bold ${badgeClass(src.classification)}`}>
                      {src.classification}
                    </span>
                  </td>
                  <td className="py-3 pr-4 font-mono text-sky-300">{src.columns_in_fused_csv}</td>
                  <td className="py-3 pr-4 font-mono text-slate-200">{src.records.toLocaleString()}</td>
                  <td className="py-3 text-slate-300">{src.description}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>

        <div className="grid grid-cols-1 gap-3 md:grid-cols-2 text-xs">
          <div className="rounded-xl border border-slate-800 bg-slate-950/75 p-3">
            <span className="text-slate-400">Location Mapping Type: </span>
            <span className="font-mono font-semibold text-amber-300">{data.provenance_breakdown.location_mapping_type}</span>
          </div>
          <div className="rounded-xl border border-slate-800 bg-slate-950/75 p-3">
            <span className="text-slate-400">Fusion Record Type: </span>
            <span className="font-mono font-semibold text-sky-300">{data.provenance_breakdown.fusion_record_type}</span>
          </div>
        </div>
      </div>

      {/* Missing Resource Coverage Analysis */}
      <div className="rounded-2xl border border-amber-500/30 bg-slate-900/80 p-6 space-y-4">
        <div className="flex items-center gap-2.5">
          <AlertCircle className="h-5 w-5 text-amber-400" />
          <div>
            <h3 className="text-base font-bold text-white">Missing Resource Coverage Analysis</h3>
            <p className="text-xs text-slate-400">
              Exact topics in PrepGenius_FUSED_DATASET_50000.csv with NO_CURRENT_DYNAMIC_MATCH for YouTube & Books (10,408 students total), alongside backend arXiv coverage
            </p>
          </div>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-800 text-slate-400">
              <tr>
                <th className="py-2.5 pr-4">Topic</th>
                <th className="py-2.5 pr-4">Students Affected</th>
                <th className="py-2.5 pr-4">% of 50k Dataset</th>
                <th className="py-2.5 pr-4">CSV YouTube / Book Status</th>
                <th className="py-2.5">Backend Runtime arXiv Coverage</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {data.missing_coverage_analysis.map((m) => (
                <tr key={m.topic} className="hover:bg-slate-800/30">
                  <td className="py-3 pr-4 font-semibold text-white">{m.topic}</td>
                  <td className="py-3 pr-4 font-mono font-bold text-amber-300">{m.students_affected.toLocaleString()}</td>
                  <td className="py-3 pr-4 text-slate-300">{m.pct_of_dataset}%</td>
                  <td className="py-3 pr-4 font-mono text-rose-300">{m.youtube_status}</td>
                  <td className="py-3 text-purple-300 flex items-center gap-1.5">
                    <ArrowRightLeft className="h-3.5 w-3.5 shrink-0" />
                    <span>{m.arxiv_backend_status}</span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
