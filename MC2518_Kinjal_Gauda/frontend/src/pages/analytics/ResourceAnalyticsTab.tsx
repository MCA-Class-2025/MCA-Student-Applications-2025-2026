import React, { useEffect, useState } from 'react';
import { BookOpen, Video, FileCode, Sparkles, CheckCircle2, AlertTriangle } from 'lucide-react';
import {
  analyticsDashboardApi,
  ResourceAnalyticsResponse,
} from '../../services/analyticsDashboardApi';
import {
  CHART_PALETTE,
  InteractiveHorizontalBarChart,
} from '../../components/analytics/Charts';

export const ResourceAnalyticsTab: React.FC = () => {
  const [data, setData] = useState<ResourceAnalyticsResponse | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedTopicId, setSelectedTopicId] = useState<string>('');

  useEffect(() => {
    let active = true;
    setLoading(true);
    analyticsDashboardApi
      .getResourceAnalytics()
      .then((res) => {
        if (active) {
          setData(res);
          if (res.topic_availability.length > 0) {
            setSelectedTopicId(res.topic_availability[0].topic_id);
          }
        }
      })
      .catch((err) => {
        if (active) setError(err?.response?.data?.error?.message || err.message || 'Failed to load resource analytics.');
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
        <div className="mx-auto h-9 w-9 animate-spin rounded-full border-4 border-emerald-500 border-t-transparent" />
        <p className="mt-3 text-sm text-slate-400">Aggregating Books, YouTube & arXiv catalog analytics...</p>
      </div>
    );
  }

  if (error || !data) {
    return (
      <div className="rounded-2xl border border-rose-500/40 bg-rose-950/30 p-6 text-sm text-rose-200">
        {error || 'Unable to load learning resource analytics.'}
      </div>
    );
  }

  const { summary } = data;
  const activeTopic =
    data.topic_availability.find((t) => t.topic_id === selectedTopicId) || data.topic_availability[0];

  return (
    <div className="space-y-6">
      {/* Top Resource KPI Cards */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="rounded-2xl border border-emerald-500/30 bg-slate-900/80 p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs text-slate-400">Books Catalog (books.csv)</span>
            <BookOpen className="h-4 w-4 text-emerald-400" />
          </div>
          <div className="mt-2 text-2xl font-extrabold text-white">
            {summary.books_catalog_total.toLocaleString()}
          </div>
          <div className="mt-1 text-[11px] text-emerald-300">
            Avg Rating: {summary.books_avg_rating} ★ • {summary.csv_matched_students.toLocaleString()} CSV matches
          </div>
        </div>

        <div className="rounded-2xl border border-sky-500/30 bg-slate-900/80 p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs text-slate-400">YouTube Catalog (yt data.csv)</span>
            <Video className="h-4 w-4 text-sky-400" />
          </div>
          <div className="mt-2 text-2xl font-extrabold text-white">
            {summary.youtube_catalog_total.toLocaleString()}
          </div>
          <div className="mt-1 text-[11px] text-sky-300">
            {summary.youtube_edu_sci_count.toLocaleString()} in Edu/Sci categories (27/28)
          </div>
        </div>

        <div className="rounded-2xl border border-purple-500/30 bg-slate-900/80 p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs text-slate-400">arXiv Research Papers</span>
            <FileCode className="h-4 w-4 text-purple-400" />
          </div>
          <div className="mt-2 text-2xl font-extrabold text-white">
            {summary.arxiv_indexed_total.toLocaleString()}
          </div>
          <div className="mt-1 text-[11px] text-purple-300">
            Indexed by FusionService (runtime topic matching)
          </div>
        </div>

        <div className="rounded-2xl border border-amber-500/30 bg-slate-900/80 p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs text-slate-400">Fused CSV Resource Coverage</span>
            <Sparkles className="h-4 w-4 text-amber-400" />
          </div>
          <div className="mt-2 text-2xl font-extrabold text-white">
            {((summary.csv_matched_students / summary.total_students) * 100).toFixed(2)}%
          </div>
          <div className="mt-1 text-[11px] text-amber-300">
            {summary.csv_unmatched_students.toLocaleString()} students without dynamic match
          </div>
        </div>
      </div>

      {/* Category Distributions: Books, YouTube, arXiv */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-3">
        <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 space-y-4">
          <div className="flex items-center gap-2">
            <BookOpen className="h-4 w-4 text-emerald-400" />
            <h3 className="text-sm font-bold text-white">Top Book Categories (books.csv)</h3>
          </div>
          <InteractiveHorizontalBarChart
            data={data.category_distributions.books.slice(0, 8).map((c, idx) => ({
              label: c.category,
              value: c.count,
              color: CHART_PALETTE[idx % CHART_PALETTE.length],
            }))}
          />
        </div>

        <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 space-y-4">
          <div className="flex items-center gap-2">
            <Video className="h-4 w-4 text-sky-400" />
            <h3 className="text-sm font-bold text-white">YouTube Category Distribution</h3>
          </div>
          <InteractiveHorizontalBarChart
            data={data.category_distributions.youtube.slice(0, 8).map((c, idx) => ({
              label: c.category,
              value: c.count,
              color: CHART_PALETTE[(idx + 2) % CHART_PALETTE.length],
            }))}
          />

          <div className="pt-2 border-t border-slate-800 space-y-2">
            <h4 className="text-xs font-bold text-slate-300">Top Matched Channels (50k CSV)</h4>
            {data.fused_top_matches.channels.slice(0, 4).map((ch) => (
              <div key={ch.name} className="flex items-center justify-between text-xs">
                <span className="text-slate-300 truncate pr-2">{ch.name}</span>
                <span className="font-mono font-bold text-sky-300">{ch.count.toLocaleString()}</span>
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 space-y-4">
          <div className="flex items-center gap-2">
            <FileCode className="h-4 w-4 text-purple-400" />
            <h3 className="text-sm font-bold text-white">Top arXiv Category Codes</h3>
          </div>
          <InteractiveHorizontalBarChart
            data={data.category_distributions.arxiv.slice(0, 8).map((c, idx) => ({
              label: c.category,
              value: c.count,
              color: CHART_PALETTE[(idx + 4) % CHART_PALETTE.length],
            }))}
          />
        </div>
      </div>

      {/* Topic-Wise Availability Table & Live Backend Preview */}
      <div className="rounded-2xl border border-slate-800/90 bg-slate-900/80 p-6 space-y-5">
        <div>
          <h3 className="text-base font-bold text-white">Topic-Wise Learning Resource Availability</h3>
          <p className="text-xs text-slate-400">
            Compares static fused CSV matches against live FusionService domain-filtered candidates across Books, YouTube, and arXiv. Click a topic row to preview top matched resources.
          </p>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-slate-800 text-slate-400">
              <tr>
                <th className="py-2.5 pr-4">Topic</th>
                <th className="py-2.5 pr-4">Students</th>
                <th className="py-2.5 pr-4">CSV Books & YT</th>
                <th className="py-2.5 pr-4">Backend Book Pool</th>
                <th className="py-2.5 pr-4">Backend YT Pool</th>
                <th className="py-2.5">Backend arXiv Pool</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/70">
              {data.topic_availability.map((t) => {
                const isSelected = activeTopic?.topic_id === t.topic_id;
                return (
                  <tr
                    key={t.topic_id}
                    onClick={() => setSelectedTopicId(t.topic_id)}
                    className={`cursor-pointer transition hover:bg-slate-800/40 ${
                      isSelected ? 'bg-slate-800/60' : ''
                    }`}
                  >
                    <td className="py-3 pr-4 font-semibold text-white">{t.topic_name}</td>
                    <td className="py-3 pr-4 font-mono text-slate-200">{t.student_count.toLocaleString()}</td>
                    <td className="py-3 pr-4">
                      {t.csv_books_matched > 0 ? (
                        <span className="inline-flex items-center gap-1 text-emerald-300 font-semibold">
                          <CheckCircle2 className="h-3.5 w-3.5" />
                          {t.csv_books_matched.toLocaleString()}
                        </span>
                      ) : (
                        <span className="inline-flex items-center gap-1 text-amber-300 font-semibold">
                          <AlertTriangle className="h-3.5 w-3.5" />
                          0 (Unmatched in CSV)
                        </span>
                      )}
                    </td>
                    <td className="py-3 pr-4 font-mono text-emerald-300">
                      {t.backend_books_candidates.toLocaleString()}
                    </td>
                    <td className="py-3 pr-4 font-mono text-sky-300">
                      {t.backend_youtube_candidates.toLocaleString()}
                    </td>
                    <td className="py-3 font-mono text-purple-300">
                      {t.backend_arxiv_candidates.toLocaleString()}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        {/* Live Sample Resources for Selected Topic */}
        {activeTopic && (
          <div className="grid grid-cols-1 gap-4 pt-2 md:grid-cols-3">
            <div className="rounded-xl border border-emerald-500/25 bg-slate-950/80 p-4 space-y-2.5">
              <div className="text-xs font-bold text-emerald-400 flex items-center gap-1.5">
                <BookOpen className="h-3.5 w-3.5" />
                <span>Top Books — {activeTopic.topic_name}</span>
              </div>
              {activeTopic.sample_books.length > 0 ? (
                activeTopic.sample_books.map((b, i) => (
                  <div key={i} className="rounded-lg bg-slate-900 p-2.5 text-xs">
                    <div className="font-semibold text-white line-clamp-1">{b.title}</div>
                    <div className="text-[11px] text-slate-400 mt-0.5">
                      {b.authors || 'Unknown'} • ★ {b.rating ?? 'N/A'}
                    </div>
                  </div>
                ))
              ) : (
                <div className="text-xs text-slate-400">No strict-domain books matched.</div>
              )}
            </div>

            <div className="rounded-xl border border-sky-500/25 bg-slate-950/80 p-4 space-y-2.5">
              <div className="text-xs font-bold text-sky-400 flex items-center gap-1.5">
                <Video className="h-3.5 w-3.5" />
                <span>Top YouTube — {activeTopic.topic_name}</span>
              </div>
              {activeTopic.sample_youtube.length > 0 ? (
                activeTopic.sample_youtube.map((v, i) => (
                  <div key={i} className="rounded-lg bg-slate-900 p-2.5 text-xs">
                    <div className="font-semibold text-white line-clamp-1">{v.title}</div>
                    <div className="text-[11px] text-slate-400 mt-0.5">
                      {v.channel} • {v.views.toLocaleString()} views
                    </div>
                  </div>
                ))
              ) : (
                <div className="text-xs text-slate-400">No strict-domain YouTube videos matched.</div>
              )}
            </div>

            <div className="rounded-xl border border-purple-500/25 bg-slate-950/80 p-4 space-y-2.5">
              <div className="text-xs font-bold text-purple-400 flex items-center gap-1.5">
                <FileCode className="h-3.5 w-3.5" />
                <span>Top arXiv Papers — {activeTopic.topic_name}</span>
              </div>
              {activeTopic.sample_arxiv.length > 0 ? (
                activeTopic.sample_arxiv.map((p, i) => (
                  <div key={i} className="rounded-lg bg-slate-900 p-2.5 text-xs">
                    <div className="font-semibold text-white line-clamp-1">{p.title}</div>
                    <div className="text-[11px] text-slate-400 mt-0.5">
                      {p.id} • {p.category_code}
                    </div>
                  </div>
                ))
              ) : (
                <div className="text-xs text-slate-400">No arXiv papers matched.</div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
