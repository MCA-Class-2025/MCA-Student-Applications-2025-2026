import React, { useMemo, useState } from 'react';
import {
  AdvancedScatterSeries,
  BubblePoint,
  ParallelCoordinatesRecord,
  RadarSeriesItem,
  TreemapItem,
  ViolinPlotVariable,
} from '../../services/analyticsDashboardApi';
import { CHART_PALETTE, TooltipOverlay } from './Charts';

/* ------------------------------------------------------------------ */
/* 1. Interactive Bubble Chart                                        */
/* ------------------------------------------------------------------ */
export const InteractiveBubbleChart: React.FC<{
  points: BubblePoint[];
  height?: number;
}> = ({ points, height = 320 }) => {
  const [hovered, setHovered] = useState<BubblePoint | null>(null);
  const [showPlaced, setShowPlaced] = useState(true);
  const [showNotPlaced, setShowNotPlaced] = useState(true);

  const visiblePoints = useMemo(
    () =>
      points.filter((p) =>
        p.placement === 'Placed' ? showPlaced : showNotPlaced
      ),
    [points, showPlaced, showNotPlaced]
  );

  if (!points.length) {
    return <div className="py-12 text-center text-xs text-slate-400">No bubble chart data available.</div>;
  }

  const w = 640;
  const h = height;
  const padL = 54;
  const padR = 24;
  const padT = 20;
  const padB = 42;
  const plotW = w - padL - padR;
  const plotH = h - padT - padB;

  const xs = points.map((p) => p.x);
  const ys = points.map((p) => p.y);
  const minX = Math.max(0, Math.floor(Math.min(...xs)) - 0.5);
  const maxX = Math.min(10.5, Math.ceil(Math.max(...xs)) + 0.5);
  const minY = Math.floor(Math.min(...ys) / 10) * 10;
  const maxY = Math.ceil(Math.max(...ys) / 10) * 10;
  const spanX = maxX - minX || 1;
  const spanY = maxY - minY || 1;
  const maxProjects = Math.max(...points.map((p) => p.size), 1);

  const toX = (val: number) => padL + ((val - minX) / spanX) * plotW;
  const toY = (val: number) => padT + plotH - ((val - minY) / spanY) * plotH;
  const toRadius = (projects: number) => 4 + (projects / maxProjects) * 11;

  return (
    <div className="relative space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
        <div className="flex flex-wrap items-center gap-2">
          <button
            type="button"
            onClick={() => setShowPlaced((v) => !v)}
            className={`inline-flex items-center gap-2 rounded-lg border px-2.5 py-1 transition ${
              showPlaced
                ? 'border-emerald-500/40 bg-emerald-500/10 text-emerald-200'
                : 'border-slate-800 bg-slate-950 text-slate-500'
            }`}
          >
            <span className="h-2.5 w-2.5 rounded-full bg-emerald-500" />
            <span>Placed</span>
          </button>
          <button
            type="button"
            onClick={() => setShowNotPlaced((v) => !v)}
            className={`inline-flex items-center gap-2 rounded-lg border px-2.5 py-1 transition ${
              showNotPlaced
                ? 'border-rose-500/40 bg-rose-500/10 text-rose-200'
                : 'border-slate-800 bg-slate-950 text-slate-500'
            }`}
          >
            <span className="h-2.5 w-2.5 rounded-full bg-rose-500" />
            <span>Not Placed</span>
          </button>
        </div>
        <div className="flex items-center gap-2 text-[11px] text-slate-400">
          <span>Bubble size = Projects Completed (0–{maxProjects})</span>
        </div>
      </div>

      <TooltipOverlay
        visible={!!hovered}
        title={hovered ? `${hovered.student_id} (${hovered.placement})` : ''}
        lines={
          hovered
            ? [
                `Topic: ${hovered.topic}`,
                `Major: ${hovered.major}`,
                `Programming Skill: ${hovered.x}/10`,
                `Employability Score: ${hovered.y}`,
                `Projects Completed: ${hovered.size}`,
                `CGPA: ${hovered.cgpa} • Salary: $${hovered.salary.toLocaleString()}`,
              ]
            : []
        }
      />

      <svg viewBox={`0 0 ${w} ${h}`} className="w-full rounded-xl border border-slate-800/80 bg-slate-950/75">
        {[0, 0.25, 0.5, 0.75, 1].map((t) => {
          const yPos = padT + plotH * t;
          const yVal = maxY - spanY * t;
          return (
            <g key={`y-${t}`}>
              <line x1={padL} y1={yPos} x2={w - padR} y2={yPos} stroke="#1e293b" strokeDasharray="3 3" />
              <text x={padL - 8} y={yPos + 3} textAnchor="end" fontSize="10" fill="#64748b">
                {Math.round(yVal)}
              </text>
            </g>
          );
        })}

        {[1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
          .filter((v) => v >= minX && v <= maxX)
          .map((xVal) => {
            const xPos = toX(xVal);
            return (
              <g key={`x-${xVal}`}>
                <line x1={xPos} y1={padT} x2={xPos} y2={padT + plotH} stroke="#1e293b" strokeDasharray="3 3" />
                <text x={xPos} y={padT + plotH + 16} textAnchor="middle" fontSize="10" fill="#64748b">
                  {xVal}
                </text>
              </g>
            );
          })}

        {visiblePoints.map((pt) => {
          const isHov = hovered?.student_id === pt.student_id;
          const color = pt.placement === 'Placed' ? '#10b981' : '#f43f5e';
          return (
            <circle
              key={pt.student_id}
              cx={toX(pt.x)}
              cy={toY(pt.y)}
              r={isHov ? toRadius(pt.size) + 2 : toRadius(pt.size)}
              fill={color}
              fillOpacity={isHov ? 0.85 : 0.42}
              stroke={isHov ? '#ffffff' : color}
              strokeWidth={isHov ? 2 : 1}
              className="cursor-pointer transition-all duration-150"
              onMouseEnter={() => setHovered(pt)}
              onMouseLeave={() => setHovered(null)}
            />
          );
        })}

        <text x={padL + plotW / 2} y={h - 8} textAnchor="middle" fontSize="11" fill="#94a3b8" fontWeight="600">
          Programming Skill (1–10)
        </text>
        <text
          x={14}
          y={padT + plotH / 2}
          textAnchor="middle"
          fontSize="11"
          fill="#94a3b8"
          fontWeight="600"
          transform={`rotate(-90 14 ${padT + plotH / 2})`}
        >
          Employability Score
        </text>
      </svg>
    </div>
  );
};

/* ------------------------------------------------------------------ */
/* 2. Interactive Scatter Plot with OLS Trend Line                    */
/* ------------------------------------------------------------------ */
export const InteractiveTrendScatterPlot: React.FC<{
  series: AdvancedScatterSeries;
  xLabel: string;
  yLabel: string;
  height?: number;
}> = ({ series, xLabel, yLabel, height = 250 }) => {
  const [hovered, setHovered] = useState<AdvancedScatterSeries['points'][number] | null>(null);
  const [showPlaced, setShowPlaced] = useState(true);
  const [showNotPlaced, setShowNotPlaced] = useState(true);
  const [showTrend, setShowTrend] = useState(true);

  const visiblePoints = useMemo(
    () =>
      series.points.filter((p) =>
        p.placement === 'Placed' ? showPlaced : showNotPlaced
      ),
    [series.points, showPlaced, showNotPlaced]
  );

  if (!series.points.length) {
    return <div className="py-12 text-center text-xs text-slate-400">No scatter data available.</div>;
  }

  const w = 440;
  const h = height;
  const padL = 50;
  const padR = 16;
  const padT = 16;
  const padB = 34;
  const plotW = w - padL - padR;
  const plotH = h - padT - padB;

  const xs = series.points.map((p) => p.x);
  const ys = series.points.map((p) => p.y);
  const minX = Math.min(...xs);
  const maxX = Math.max(...xs);
  const rawMinY = Math.min(...ys, series.trend_line ? Math.min(series.trend_line.y_start, series.trend_line.y_end) : Infinity);
  const rawMaxY = Math.max(...ys, series.trend_line ? Math.max(series.trend_line.y_start, series.trend_line.y_end) : -Infinity);
  const minY = Math.min(rawMinY, Math.min(...ys));
  const maxY = Math.max(rawMaxY, Math.max(...ys));
  const spanX = maxX - minX || 1;
  const spanY = maxY - minY || 1;

  const toX = (v: number) => padL + ((v - minX) / spanX) * plotW;
  const toY = (v: number) => padT + plotH - ((v - minY) / spanY) * plotH;

  const formatTick = (v: number) => {
    if (Math.abs(v) >= 1000) return `${Math.round(v / 1000)}k`;
    return Number.isInteger(v) ? String(v) : v.toFixed(1);
  };

  return (
    <div className="relative space-y-2.5">
      <div className="flex flex-wrap items-center justify-between gap-2 text-[11px]">
        <div className="flex items-center gap-1.5">
          <button
            type="button"
            onClick={() => setShowPlaced((v) => !v)}
            className={`inline-flex items-center gap-1 rounded-md border px-2 py-0.5 transition ${
              showPlaced ? 'border-emerald-500/40 bg-emerald-500/10 text-emerald-300' : 'border-slate-800 text-slate-500'
            }`}
          >
            <span className="h-2 w-2 rounded-full bg-emerald-500" />
            Placed
          </button>
          <button
            type="button"
            onClick={() => setShowNotPlaced((v) => !v)}
            className={`inline-flex items-center gap-1 rounded-md border px-2 py-0.5 transition ${
              showNotPlaced ? 'border-rose-500/40 bg-rose-500/10 text-rose-300' : 'border-slate-800 text-slate-500'
            }`}
          >
            <span className="h-2 w-2 rounded-full bg-rose-500" />
            Not Placed
          </button>
        </div>

        {series.trend_line && (
          <button
            type="button"
            onClick={() => setShowTrend((v) => !v)}
            className={`inline-flex items-center gap-1 rounded-md border px-2 py-0.5 transition ${
              showTrend ? 'border-amber-500/40 bg-amber-500/10 text-amber-300' : 'border-slate-800 text-slate-500'
            }`}
          >
            <span className="h-0.5 w-3 bg-amber-400" />
            OLS Trend
          </button>
        )}
      </div>

      <TooltipOverlay
        visible={!!hovered}
        title={hovered ? `${hovered.student_id} • ${hovered.placement}` : ''}
        lines={
          hovered
            ? [
                `Topic: ${hovered.topic}`,
                `${xLabel}: ${hovered.x.toLocaleString()}`,
                `${yLabel}: ${yLabel.includes('Salary') ? `$${hovered.y.toLocaleString()}` : hovered.y.toLocaleString()}`,
              ]
            : []
        }
      />

      <svg viewBox={`0 0 ${w} ${h}`} className="w-full rounded-xl border border-slate-800/80 bg-slate-950/75">
        {[0, 0.25, 0.5, 0.75, 1].map((t) => {
          const yPos = padT + plotH * t;
          const yVal = maxY - spanY * t;
          return (
            <g key={`gy-${t}`}>
              <line x1={padL} y1={yPos} x2={w - padR} y2={yPos} stroke="#1e293b" strokeDasharray="3 3" />
              <text x={padL - 6} y={yPos + 3} textAnchor="end" fontSize="9" fill="#64748b">
                {formatTick(yVal)}
              </text>
            </g>
          );
        })}

        {[0, 0.5, 1].map((t) => {
          const xVal = minX + spanX * t;
          const xPos = toX(xVal);
          return (
            <text key={`gx-${t}`} x={xPos} y={padT + plotH + 14} textAnchor="middle" fontSize="9" fill="#64748b">
              {formatTick(xVal)}
            </text>
          );
        })}

        {visiblePoints.map((pt) => {
          const isHov = hovered?.student_id === pt.student_id;
          const fill = pt.placement === 'Placed' ? '#10b981' : '#f43f5e';
          return (
            <circle
              key={pt.student_id}
              cx={toX(pt.x)}
              cy={toY(pt.y)}
              r={isHov ? 5 : 2.9}
              fill={fill}
              fillOpacity={isHov ? 0.95 : 0.65}
              stroke={isHov ? '#ffffff' : 'none'}
              strokeWidth={1.5}
              className="cursor-pointer transition-all"
              onMouseEnter={() => setHovered(pt)}
              onMouseLeave={() => setHovered(null)}
            />
          );
        })}

        {showTrend && series.trend_line && (
          <line
            x1={toX(series.trend_line.x_min)}
            y1={toY(series.trend_line.y_start)}
            x2={toX(series.trend_line.x_max)}
            y2={toY(series.trend_line.y_end)}
            stroke="#fbbf24"
            strokeWidth="2.2"
            strokeDasharray="6 3"
          />
        )}

        <text x={padL + plotW / 2} y={h - 5} textAnchor="middle" fontSize="10" fill="#94a3b8" fontWeight="600">
          {xLabel}
        </text>
      </svg>
    </div>
  );
};

/* ------------------------------------------------------------------ */
/* 3. Interactive Radar Chart (Placed vs Not Placed Skill Profiles)   */
/* ------------------------------------------------------------------ */
export const InteractiveRadarChart: React.FC<{
  axes: { key: string; label: string; max_scale: number }[];
  series: RadarSeriesItem[];
}> = ({ axes, series }) => {
  const [hidden, setHidden] = useState<Record<string, boolean>>({});
  const [hoveredAxis, setHoveredAxis] = useState<number | null>(null);

  if (!axes.length || !series.length) {
    return <div className="py-12 text-center text-xs text-slate-400">No radar profile data available.</div>;
  }

  const size = 340;
  const cx = size / 2;
  const cy = size / 2;
  const maxR = 108;
  const levels = [20, 40, 60, 80, 100];
  const nAxes = axes.length;

  const angleFor = (idx: number) => -Math.PI / 2 + (idx * 2 * Math.PI) / nAxes;
  const pointAt = (idx: number, pct: number) => {
    const r = (pct / 100) * maxR;
    const ang = angleFor(idx);
    return { x: cx + r * Math.cos(ang), y: cy + r * Math.sin(ang) };
  };

  const colors: Record<string, { stroke: string; fill: string }> = {
    Placed: { stroke: '#10b981', fill: 'rgba(16, 185, 129, 0.24)' },
    'Not Placed': { stroke: '#f43f5e', fill: 'rgba(244, 63, 94, 0.22)' },
  };

  const activeAxis = hoveredAxis !== null ? axes[hoveredAxis] : null;

  return (
    <div className="relative flex flex-col gap-4 lg:flex-row lg:items-center">
      <div className="relative flex-1 flex justify-center">
        <TooltipOverlay
          visible={!!activeAxis}
          title={activeAxis?.label || ''}
          lines={
            activeAxis
              ? series
                  .filter((s) => !hidden[s.name])
                  .map(
                    (s) =>
                      `${s.name}: ${s.raw_values[activeAxis.key]} / ${activeAxis.max_scale} (${s.normalized_values[activeAxis.key].toFixed(1)}%)`
                  )
              : []
          }
        />

        <svg viewBox={`0 0 ${size} ${size}`} className="w-full max-w-[330px]">
          {levels.map((lvl) => {
            const polyPts = axes
              .map((_, i) => {
                const pt = pointAt(i, lvl);
                return `${pt.x},${pt.y}`;
              })
              .join(' ');
            return (
              <polygon
                key={lvl}
                points={polyPts}
                fill="none"
                stroke="#1e293b"
                strokeWidth="1"
              />
            );
          })}

          {axes.map((ax, i) => {
            const end = pointAt(i, 100);
            const lblPt = pointAt(i, 122);
            const isHov = hoveredAxis === i;
            return (
              <g
                key={ax.key}
                className="cursor-pointer"
                onMouseEnter={() => setHoveredAxis(i)}
                onMouseLeave={() => setHoveredAxis(null)}
              >
                <line
                  x1={cx}
                  y1={cy}
                  x2={end.x}
                  y2={end.y}
                  stroke={isHov ? '#38bdf8' : '#334155'}
                  strokeWidth={isHov ? 1.8 : 1}
                />
                <text
                  x={lblPt.x}
                  y={lblPt.y}
                  textAnchor="middle"
                  dominantBaseline="middle"
                  fontSize="10"
                  fontWeight="600"
                  fill={isHov ? '#ffffff' : '#cbd5e1'}
                >
                  {ax.label.replace(' Skills', '').replace(' Score', '')}
                </text>
              </g>
            );
          })}

          {series
            .filter((s) => !hidden[s.name])
            .map((s) => {
              const palette = colors[s.name] || { stroke: '#38bdf8', fill: 'rgba(56, 189, 248, 0.22)' };
              const polyPts = axes
                .map((ax, i) => {
                  const pt = pointAt(i, s.normalized_values[ax.key] ?? 0);
                  return `${pt.x},${pt.y}`;
                })
                .join(' ');
              return (
                <g key={s.name}>
                  <polygon
                    points={polyPts}
                    fill={palette.fill}
                    stroke={palette.stroke}
                    strokeWidth="2.2"
                  />
                  {axes.map((ax, i) => {
                    const pt = pointAt(i, s.normalized_values[ax.key] ?? 0);
                    return (
                      <circle
                        key={`${s.name}-${ax.key}`}
                        cx={pt.x}
                        cy={pt.y}
                        r={hoveredAxis === i ? 5 : 3.5}
                        fill={palette.stroke}
                        stroke="#0f172a"
                        strokeWidth="1.5"
                        className="cursor-pointer"
                        onMouseEnter={() => setHoveredAxis(i)}
                        onMouseLeave={() => setHoveredAxis(null)}
                      />
                    );
                  })}
                </g>
              );
            })}
        </svg>
      </div>

      {/* Interactive Legend & Axis Comparison Table */}
      <div className="flex-1 space-y-3">
        <div className="flex flex-wrap gap-2">
          {series.map((s) => {
            const palette = colors[s.name] || { stroke: '#38bdf8', fill: '' };
            const isHidden = !!hidden[s.name];
            return (
              <button
                key={s.name}
                type="button"
                onClick={() => setHidden((prev) => ({ ...prev, [s.name]: !prev[s.name] }))}
                className={`inline-flex items-center gap-2 rounded-xl border px-3 py-1.5 text-xs font-semibold transition ${
                  isHidden
                    ? 'border-slate-800 bg-slate-950 text-slate-500 opacity-50'
                    : 'border-slate-700 bg-slate-950/90 text-white'
                }`}
              >
                <span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: palette.stroke }} />
                <span>{s.name}</span>
                <span className="text-[11px] text-slate-400">({s.count.toLocaleString()})</span>
              </button>
            );
          })}
        </div>

        <div className="space-y-1.5">
          {axes.map((ax, i) => {
            const placedVal = series.find((s) => s.name === 'Placed')?.raw_values[ax.key];
            const notPlacedVal = series.find((s) => s.name === 'Not Placed')?.raw_values[ax.key];
            return (
              <div
                key={ax.key}
                onMouseEnter={() => setHoveredAxis(i)}
                onMouseLeave={() => setHoveredAxis(null)}
                className={`flex items-center justify-between rounded-xl border px-3 py-2 text-xs transition cursor-pointer ${
                  hoveredAxis === i
                    ? 'border-sky-500/40 bg-slate-800/80'
                    : 'border-slate-800/80 bg-slate-950/60'
                }`}
              >
                <span className="font-medium text-slate-200">{ax.label}</span>
                <div className="flex items-center gap-3 font-mono text-[11px]">
                  {placedVal !== undefined && (
                    <span className="text-emerald-400 font-bold">
                      {placedVal}/{ax.max_scale}
                    </span>
                  )}
                  {notPlacedVal !== undefined && (
                    <span className="text-rose-400 font-bold">
                      {notPlacedVal}/{ax.max_scale}
                    </span>
                  )}
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------ */
/* 4. Interactive Squarified Treemap (6 Subject Areas)                */
/* ------------------------------------------------------------------ */
interface TreemapRect {
  item: TreemapItem;
  x: number;
  y: number;
  w: number;
  h: number;
  color: string;
}

function layoutTreemapSlice(
  items: { item: TreemapItem; area: number; color: string }[],
  x: number,
  y: number,
  w: number,
  h: number
): TreemapRect[] {
  if (!items.length || w <= 0 || h <= 0) return [];
  if (items.length === 1) {
    return [{ item: items[0].item, x, y, w, h, color: items[0].color }];
  }

  const totalArea = items.reduce((s, d) => s + d.area, 0) || 1;
  let acc = 0;
  let splitIdx = 1;
  for (let i = 0; i < items.length - 1; i++) {
    acc += items[i].area;
    splitIdx = i + 1;
    if (acc >= totalArea * 0.45) break;
  }

  const first = items.slice(0, splitIdx);
  const rest = items.slice(splitIdx);
  const firstRatio = first.reduce((s, d) => s + d.area, 0) / totalArea;

  if (w >= h) {
    const w1 = w * firstRatio;
    return [
      ...layoutTreemapSlice(first, x, y, w1, h),
      ...layoutTreemapSlice(rest, x + w1, y, w - w1, h),
    ];
  }
  const h1 = h * firstRatio;
  return [
    ...layoutTreemapSlice(first, x, y, w, h1),
    ...layoutTreemapSlice(rest, x, y + h1, w, h - h1),
  ];
}

export const InteractiveTreemap: React.FC<{
  items: TreemapItem[];
  onSelectTopic?: (topic: string) => void;
}> = ({ items, onSelectTopic }) => {
  const [hovered, setHovered] = useState<TreemapItem | null>(null);

  const rects = useMemo(() => {
    if (!items.length) return [];
    const sorted = [...items]
      .sort((a, b) => b.count - a.count)
      .map((item, idx) => ({
        item,
        area: Math.max(item.count, 1),
        color: CHART_PALETTE[idx % CHART_PALETTE.length],
      }));
    return layoutTreemapSlice(sorted, 0, 0, 100, 100);
  }, [items]);

  if (!items.length) {
    return <div className="py-12 text-center text-xs text-slate-400">No subject area data available.</div>;
  }

  return (
    <div className="relative space-y-3">
      <TooltipOverlay
        visible={!!hovered}
        title={hovered?.topic || ''}
        lines={
          hovered
            ? [
                `Subject Area: ${hovered.subject_area}`,
                `Students: ${hovered.count.toLocaleString()} (${hovered.percentage}%)`,
                `Placed: ${hovered.placed.toLocaleString()} (${hovered.placement_rate_pct}%)`,
                `Avg CGPA: ${hovered.avg_cgpa} • Avg Emp: ${hovered.avg_employability}`,
                `Avg Salary: $${Math.round(hovered.avg_salary).toLocaleString()}`,
              ]
            : []
        }
      />

      <div className="relative h-72 w-full overflow-hidden rounded-2xl border border-slate-800 bg-slate-950/90">
        {rects.map(({ item, x, y, w, h, color }) => {
          const isHov = hovered?.topic === item.topic;
          const isCompact = w < 22 || h < 28;
          return (
            <button
              key={item.topic}
              type="button"
              onClick={() => onSelectTopic?.(item.topic)}
              onMouseEnter={() => setHovered(item)}
              onMouseLeave={() => setHovered(null)}
              style={{
                left: `${x}%`,
                top: `${y}%`,
                width: `${w}%`,
                height: `${h}%`,
              }}
              className="group absolute p-1 text-left transition-all duration-200 focus:outline-none"
            >
              <div
                className={`flex h-full w-full flex-col justify-between overflow-hidden rounded-xl border p-2.5 transition-all ${
                  isHov ? 'border-white brightness-110 shadow-lg' : 'border-slate-950/80'
                }`}
                style={{
                  background: `linear-gradient(135deg, ${color}38, ${color}18)`,
                  boxShadow: isHov ? `inset 0 0 0 1px ${color}` : `inset 0 0 0 1px ${color}55`,
                }}
              >
                <div className="min-w-0">
                  <div className="text-[11px] font-bold leading-tight text-white line-clamp-2">
                    {item.topic}
                  </div>
                  {!isCompact && (
                    <div className="mt-0.5 text-[10px] text-slate-300 truncate">
                      {item.subject_area}
                    </div>
                  )}
                </div>

                <div className="flex items-baseline justify-between gap-1 pt-1">
                  <span className="text-sm font-extrabold text-white">
                    {item.count.toLocaleString()}
                  </span>
                  <span className="text-[10px] font-semibold text-slate-200">
                    {item.percentage}%
                  </span>
                </div>
              </div>
            </button>
          );
        })}
      </div>

      {/* Interactive Legend Chips */}
      <div className="flex flex-wrap gap-2">
        {items.map((item, idx) => (
          <button
            key={item.topic}
            type="button"
            onClick={() => onSelectTopic?.(item.topic)}
            onMouseEnter={() => setHovered(item)}
            onMouseLeave={() => setHovered(null)}
            className="inline-flex items-center gap-2 rounded-lg border border-slate-800 bg-slate-950/70 px-2.5 py-1 text-[11px] text-slate-200 hover:border-slate-600 transition"
          >
            <span
              className="h-2.5 w-2.5 rounded-sm shrink-0"
              style={{ backgroundColor: CHART_PALETTE[idx % CHART_PALETTE.length] }}
            />
            <span className="truncate max-w-[200px]">{item.topic}</span>
            <span className="font-bold text-white">{item.count.toLocaleString()}</span>
          </button>
        ))}
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------ */
/* 5. Interactive Violin Plots (CGPA & Salary by Placement Status)    */
/* ------------------------------------------------------------------ */
export const InteractiveViolinPlot: React.FC<{
  plot: ViolinPlotVariable;
}> = ({ plot }) => {
  const [hoveredGroup, setHoveredGroup] = useState<string | null>(null);

  if (!plot.groups.length) {
    return <div className="py-10 text-center text-xs text-slate-400">No distribution data available.</div>;
  }

  const w = 420;
  const h = 250;
  const padL = 58;
  const padR = 20;
  const padT = 18;
  const padB = 34;
  const plotW = w - padL - padR;
  const plotH = h - padT - padB;

  const domMin = plot.domain_min;
  const domMax = plot.domain_max > plot.domain_min ? plot.domain_max : plot.domain_min + 1;
  const span = domMax - domMin;

  const toY = (val: number) => padT + plotH - ((val - domMin) / span) * plotH;
  const fmt = (val: number) =>
    plot.unit === '$' ? `$${Math.round(val).toLocaleString()}` : val.toFixed(2);

  const activeGrp = plot.groups.find((g) => g.group === hoveredGroup) || null;
  const maxViolinHalfW = plotW / Math.max(plot.groups.length * 2.5, 4);

  return (
    <div className="relative space-y-2.5">
      <TooltipOverlay
        visible={!!activeGrp}
        title={activeGrp ? `${plot.label} — ${activeGrp.group}` : ''}
        lines={
          activeGrp
            ? [
                `Students: ${activeGrp.count.toLocaleString()}`,
                `Median: ${fmt(activeGrp.median)} • Mean: ${fmt(activeGrp.mean)}`,
                `Q1 / Q3: ${fmt(activeGrp.q1)} / ${fmt(activeGrp.q3)}`,
                `Min / Max: ${fmt(activeGrp.min)} / ${fmt(activeGrp.max)}`,
                ...(activeGrp.is_point_mass ? ['Exact point mass (zero variance)'] : []),
              ]
            : []
        }
      />

      <svg viewBox={`0 0 ${w} ${h}`} className="w-full rounded-xl border border-slate-800/80 bg-slate-950/75">
        {[0, 0.25, 0.5, 0.75, 1].map((t) => {
          const yPos = padT + plotH * t;
          const val = domMax - span * t;
          return (
            <g key={`vy-${t}`}>
              <line x1={padL} y1={yPos} x2={w - padR} y2={yPos} stroke="#1e293b" strokeDasharray="3 3" />
              <text x={padL - 8} y={yPos + 3} textAnchor="end" fontSize="9" fill="#64748b">
                {plot.unit === '$' ? `$${Math.round(val / 1000)}k` : val.toFixed(2)}
              </text>
            </g>
          );
        })}

        {plot.groups.map((grp, idx) => {
          const cx = padL + ((idx + 0.5) / plot.groups.length) * plotW;
          const isPlaced = grp.group === 'Placed';
          const color = isPlaced ? '#10b981' : '#f43f5e';
          const isHov = hoveredGroup === grp.group;

          // Build mirrored closed KDE polygon
          const rightSide = grp.density_curve.map((pt) => {
            const dx = pt.density * maxViolinHalfW;
            return `${cx + dx},${toY(pt.value)}`;
          });
          const leftSide = [...grp.density_curve].reverse().map((pt) => {
            const dx = pt.density * maxViolinHalfW;
            return `${cx - dx},${toY(pt.value)}`;
          });
          const polygonPts = [...rightSide, ...leftSide].join(' ');

          return (
            <g
              key={grp.group}
              className="cursor-pointer"
              onMouseEnter={() => setHoveredGroup(grp.group)}
              onMouseLeave={() => setHoveredGroup(null)}
            >
              {grp.is_point_mass ? (
                <g>
                  <line
                    x1={cx - maxViolinHalfW * 0.75}
                    y1={toY(grp.median)}
                    x2={cx + maxViolinHalfW * 0.75}
                    y2={toY(grp.median)}
                    stroke={color}
                    strokeWidth={isHov ? 6 : 4}
                    strokeLinecap="round"
                  />
                  <text x={cx} y={toY(grp.median) - 10} textAnchor="middle" fontSize="9" fill="#fda4af" fontWeight="600">
                    All {fmt(grp.median)}
                  </text>
                </g>
              ) : (
                <g>
                  <polygon
                    points={polygonPts}
                    fill={color}
                    fillOpacity={isHov ? 0.36 : 0.24}
                    stroke={color}
                    strokeWidth={isHov ? 2.2 : 1.5}
                  />
                  {/* Min-Max stem */}
                  <line
                    x1={cx}
                    y1={toY(grp.min)}
                    x2={cx}
                    y2={toY(grp.max)}
                    stroke="#94a3b8"
                    strokeWidth="1.2"
                  />
                  {/* IQR Box */}
                  <rect
                    x={cx - 6}
                    y={toY(grp.q3)}
                    width={12}
                    height={Math.max(toY(grp.q1) - toY(grp.q3), 2)}
                    rx={3}
                    fill="#0f172a"
                    stroke="#e2e8f0"
                    strokeWidth="1.4"
                  />
                  {/* Median dot */}
                  <circle cx={cx} cy={toY(grp.median)} r="3.5" fill="#fbbf24" />
                </g>
              )}

              <text x={cx} y={h - 10} textAnchor="middle" fontSize="11" fontWeight="600" fill="#cbd5e1">
                {grp.group} ({grp.count.toLocaleString()})
              </text>
            </g>
          );
        })}
      </svg>
    </div>
  );
};

/* ------------------------------------------------------------------ */
/* 6. Interactive Parallel Coordinates                                */
/* ------------------------------------------------------------------ */
export const InteractiveParallelCoordinates: React.FC<{
  axes: { key: string; label: string; min: number; max: number }[];
  records: ParallelCoordinatesRecord[];
}> = ({ axes, records }) => {
  const [hovered, setHovered] = useState<ParallelCoordinatesRecord | null>(null);
  const [showPlaced, setShowPlaced] = useState(true);
  const [showNotPlaced, setShowNotPlaced] = useState(true);

  const visibleRecords = useMemo(
    () =>
      records.filter((r) =>
        r.placement === 'Placed' ? showPlaced : showNotPlaced
      ),
    [records, showPlaced, showNotPlaced]
  );

  if (!axes.length || !records.length) {
    return <div className="py-12 text-center text-xs text-slate-400">No parallel coordinates data available.</div>;
  }

  const w = 780;
  const h = 300;
  const padL = 48;
  const padR = 48;
  const padT = 34;
  const padB = 34;
  const plotW = w - padL - padR;
  const plotH = h - padT - padB;

  const axisX = (idx: number) =>
    axes.length === 1 ? padL + plotW / 2 : padL + (idx / (axes.length - 1)) * plotW;
  const valY = (norm: number) => padT + plotH - norm * plotH;

  return (
    <div className="relative space-y-3">
      <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
        <div className="flex items-center gap-2">
          <button
            type="button"
            onClick={() => setShowPlaced((v) => !v)}
            className={`inline-flex items-center gap-2 rounded-lg border px-2.5 py-1 transition ${
              showPlaced ? 'border-emerald-500/40 bg-emerald-500/10 text-emerald-200' : 'border-slate-800 text-slate-500'
            }`}
          >
            <span className="h-2.5 w-2.5 rounded-full bg-emerald-500" />
            Placed
          </button>
          <button
            type="button"
            onClick={() => setShowNotPlaced((v) => !v)}
            className={`inline-flex items-center gap-2 rounded-lg border px-2.5 py-1 transition ${
              showNotPlaced ? 'border-rose-500/40 bg-rose-500/10 text-rose-200' : 'border-slate-800 text-slate-500'
            }`}
          >
            <span className="h-2.5 w-2.5 rounded-full bg-rose-500" />
            Not Placed
          </button>
        </div>
        <span className="text-[11px] text-slate-400">
          Hover any polyline to inspect normalized (0–1) & raw student metrics
        </span>
      </div>

      <TooltipOverlay
        visible={!!hovered}
        title={hovered ? `${hovered.student_id} (${hovered.placement})` : ''}
        lines={
          hovered
            ? [
                hovered.topic,
                ...axes.map((ax) => `${ax.label}: ${hovered.values[ax.key]}`),
              ]
            : []
        }
      />

      <svg viewBox={`0 0 ${w} ${h}`} className="w-full rounded-xl border border-slate-800/80 bg-slate-950/75">
        {/* Student Polylines */}
        {visibleRecords.map((rec) => {
          const isHov = hovered?.student_id === rec.student_id;
          const color = rec.placement === 'Placed' ? '#10b981' : '#f43f5e';
          const pathD = axes
            .map((ax, idx) => {
              const x = axisX(idx);
              const y = valY(rec.normalized[ax.key] ?? 0.5);
              return `${idx === 0 ? 'M' : 'L'}${x},${y}`;
            })
            .join(' ');
          return (
            <path
              key={rec.student_id}
              d={pathD}
              fill="none"
              stroke={isHov ? '#fbbf24' : color}
              strokeWidth={isHov ? 2.8 : 1.1}
              strokeOpacity={hovered ? (isHov ? 1 : 0.14) : 0.34}
              className="cursor-pointer transition-opacity"
              onMouseEnter={() => setHovered(rec)}
              onMouseLeave={() => setHovered(null)}
            />
          );
        })}

        {/* Vertical Normalized Axes */}
        {axes.map((ax, idx) => {
          const x = axisX(idx);
          return (
            <g key={ax.key}>
              <line x1={x} y1={padT} x2={x} y2={padT + plotH} stroke="#475569" strokeWidth="1.5" />
              <text x={x} y={18} textAnchor="middle" fontSize="10.5" fontWeight="700" fill="#e2e8f0">
                {ax.label}
              </text>
              <text x={x} y={padT - 5} textAnchor="middle" fontSize="9" fill="#94a3b8">
                {ax.max}
              </text>
              <text x={x} y={padT + plotH + 13} textAnchor="middle" fontSize="9" fill="#94a3b8">
                {ax.min}
              </text>
            </g>
          );
        })}
      </svg>
    </div>
  );
};

/* ------------------------------------------------------------------ */
/* 7. Advanced 12x12 Correlation Heatmap                              */
/* ------------------------------------------------------------------ */
export const AdvancedCorrelationHeatmap: React.FC<{
  variables: { key: string; label: string; category: string }[];
  matrix: number[][];
  topPairs: { var_a: string; var_b: string; correlation: number }[];
}> = ({ variables, matrix, topPairs }) => {
  const [hovered, setHovered] = useState<{ r: number; c: number; val: number } | null>(null);
  const [selectedCategory, setSelectedCategory] = useState<string>('All');

  if (!variables.length || !matrix.length) {
    return <div className="py-12 text-center text-xs text-slate-400">Insufficient records for correlation matrix.</div>;
  }

  const categories = ['All', 'Academic', 'Skill', 'Employability', 'Salary'];
  const visibleIndices = variables
    .map((v, idx) => ({ v, idx }))
    .filter(({ v }) => selectedCategory === 'All' || v.category === selectedCategory);

  const cellColor = (v: number) => {
    const abs = Math.min(Math.abs(v), 1);
    if (v >= 0) {
      return `rgba(56, 189, 248, ${0.1 + abs * 0.72})`;
    }
    return `rgba(244, 63, 94, ${0.1 + abs * 0.72})`;
  };

  const catBadgeColor = (cat: string) => {
    if (cat === 'Academic') return 'text-sky-300';
    if (cat === 'Skill') return 'text-purple-300';
    if (cat === 'Employability') return 'text-emerald-300';
    return 'text-amber-300';
  };

  return (
    <div className="space-y-4">
      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <div className="flex flex-wrap items-center gap-1.5">
          {categories.map((cat) => (
            <button
              key={cat}
              type="button"
              onClick={() => setSelectedCategory(cat)}
              className={`rounded-lg border px-2.5 py-1 text-xs font-semibold transition ${
                selectedCategory === cat
                  ? 'border-pink-500/50 bg-gradient-to-r from-orange-500/20 via-pink-500/20 to-purple-600/20 text-white'
                  : 'border-slate-800 bg-slate-950 text-slate-400 hover:text-white'
              }`}
            >
              {cat}
            </button>
          ))}
        </div>

        <div className="flex items-center gap-3 text-[11px] text-slate-400">
          <span className="inline-flex items-center gap-1">
            <span className="h-2.5 w-2.5 rounded bg-rose-500/80" /> Negative (-1.0)
          </span>
          <span className="inline-flex items-center gap-1">
            <span className="h-2.5 w-2.5 rounded bg-sky-400/80" /> Positive (+1.0)
          </span>
        </div>
      </div>

      {hovered && (
        <div className="inline-flex flex-wrap items-center gap-2 rounded-xl border border-slate-700 bg-slate-950 px-3 py-1.5 text-xs text-slate-200">
          <span className="font-semibold text-white">{variables[hovered.r]?.label}</span>
          <span className="text-slate-500">×</span>
          <span className="font-semibold text-white">{variables[hovered.c]?.label}</span>
          <span className="ml-1 font-mono font-bold text-sky-400">r = {hovered.val.toFixed(4)}</span>
        </div>
      )}

      <div className="overflow-x-auto rounded-xl border border-slate-800/80 bg-slate-950/60 p-2">
        <table className="w-full border-collapse text-[11px]">
          <thead>
            <tr>
              <th className="p-2 text-left text-slate-400 font-medium">Feature</th>
              {visibleIndices.map(({ v }) => (
                <th key={v.key} className={`p-1.5 text-center font-semibold whitespace-nowrap ${catBadgeColor(v.category)}`}>
                  {v.label}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {visibleIndices.map(({ v: rowVar, idx: rIdx }) => (
              <tr key={rowVar.key}>
                <td className="p-2 font-semibold text-slate-200 whitespace-nowrap">
                  <span>{rowVar.label}</span>
                  <span className={`ml-1.5 text-[9px] uppercase ${catBadgeColor(rowVar.category)}`}>
                    {rowVar.category.slice(0, 4)}
                  </span>
                </td>
                {visibleIndices.map(({ idx: cIdx }) => {
                  const val = matrix[rIdx]?.[cIdx] ?? 0;
                  const isCross = hovered && (hovered.r === rIdx || hovered.c === cIdx);
                  return (
                    <td
                      key={`${rIdx}-${cIdx}`}
                      onMouseEnter={() => setHovered({ r: rIdx, c: cIdx, val })}
                      onMouseLeave={() => setHovered(null)}
                      className={`border border-slate-900 p-1.5 text-center font-mono font-bold text-white cursor-pointer transition ${
                        isCross ? 'ring-1 ring-white/40' : ''
                      }`}
                      style={{ backgroundColor: cellColor(val) }}
                    >
                      {val.toFixed(2)}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {topPairs.length > 0 && (
        <div className="grid grid-cols-1 gap-2 sm:grid-cols-2 lg:grid-cols-4">
          {topPairs.slice(0, 4).map((pair, i) => (
            <div
              key={`${pair.var_a}-${pair.var_b}-${i}`}
              className="flex items-center justify-between rounded-xl border border-slate-800 bg-slate-950/75 px-3 py-2 text-xs"
            >
              <span className="truncate text-slate-300 pr-2">
                {pair.var_a} × {pair.var_b}
              </span>
              <span className="font-mono font-bold text-sky-400 shrink-0">
                r = {pair.correlation.toFixed(3)}
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
