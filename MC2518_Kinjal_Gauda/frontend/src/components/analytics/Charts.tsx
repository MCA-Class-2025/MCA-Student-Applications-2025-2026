import React, { useState } from 'react';
import { BoxplotStat, HistogramBin } from '../../services/analyticsDashboardApi';

export const CHART_PALETTE = [
  '#38bdf8', // sky
  '#a855f7', // purple
  '#f97316', // orange
  '#10b981', // emerald
  '#ec4899', // pink
  '#eab308', // amber
  '#6366f1', // indigo
  '#14b8a6', // teal
];

interface TooltipBoxProps {
  visible: boolean;
  x?: number;
  y?: number;
  title: string;
  lines: string[];
}

export const TooltipOverlay: React.FC<TooltipBoxProps> = ({ visible, title, lines }) => {
  if (!visible) return null;
  return (
    <div className="pointer-events-none absolute right-3 top-3 z-20 min-w-[165px] rounded-xl border border-slate-700/80 bg-slate-950/95 px-3 py-2 text-xs shadow-xl backdrop-blur">
      <div className="font-semibold text-white">{title}</div>
      {lines.map((line, i) => (
        <div key={i} className="mt-0.5 text-slate-300">
          {line}
        </div>
      ))}
    </div>
  );
};

/* ------------------------------------------------------------------ */
/* 1. Interactive Donut Chart                                         */
/* ------------------------------------------------------------------ */
export interface DonutSlice {
  name: string;
  value: number;
  color?: string;
}

export const InteractiveDonutChart: React.FC<{
  data: DonutSlice[];
  centerLabel?: string;
  centerValue?: string;
  height?: number;
}> = ({ data, centerLabel = 'Total', centerValue, height = 220 }) => {
  const [hoveredIdx, setHoveredIdx] = useState<number | null>(null);
  const [hidden, setHidden] = useState<Record<string, boolean>>({});

  const visibleData = data.filter((d) => !hidden[d.name]);
  const total = visibleData.reduce((acc, d) => acc + d.value, 0);
  const radius = 68;
  const circumference = 2 * Math.PI * radius;

  let cumulative = 0;
  const segments = visibleData.map((d, idx) => {
    const pct = total > 0 ? d.value / total : 0;
    const dash = pct * circumference;
    const offset = -cumulative * circumference;
    cumulative += pct;
    return {
      ...d,
      pct: pct * 100,
      dash,
      offset,
      color: d.color || CHART_PALETTE[idx % CHART_PALETTE.length],
    };
  });

  const activeSeg = hoveredIdx !== null ? segments[hoveredIdx] : null;

  return (
    <div className="relative flex flex-col items-center gap-4 sm:flex-row sm:items-center sm:justify-between">
      <TooltipOverlay
        visible={!!activeSeg}
        title={activeSeg?.name || ''}
        lines={
          activeSeg
            ? [`Count: ${activeSeg.value.toLocaleString()}`, `Share: ${activeSeg.pct.toFixed(2)}%`]
            : []
        }
      />

      <div className="relative flex shrink-0 items-center justify-center" style={{ width: height, height }}>
        <svg viewBox="0 0 180 180" className="h-full w-full -rotate-90">
          <circle
            cx="90"
            cy="90"
            r={radius}
            fill="transparent"
            stroke="#1e293b"
            strokeWidth="22"
          />
          {segments.map((seg, i) => (
            <circle
              key={seg.name}
              cx="90"
              cy="90"
              r={radius}
              fill="transparent"
              stroke={seg.color}
              strokeWidth={hoveredIdx === i ? 26 : 22}
              strokeDasharray={`${seg.dash} ${circumference}`}
              strokeDashoffset={seg.offset}
              className="cursor-pointer transition-all duration-200"
              onMouseEnter={() => setHoveredIdx(i)}
              onMouseLeave={() => setHoveredIdx(null)}
            />
          ))}
        </svg>
        <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center text-center">
          <span className="text-[11px] font-medium uppercase tracking-wider text-slate-400">
            {activeSeg ? activeSeg.name : centerLabel}
          </span>
          <span className="mt-0.5 text-lg font-extrabold text-white">
            {activeSeg ? activeSeg.value.toLocaleString() : centerValue ?? total.toLocaleString()}
          </span>
          {activeSeg && (
            <span className="text-[11px] font-semibold text-sky-400">
              {activeSeg.pct.toFixed(1)}%
            </span>
          )}
        </div>
      </div>

      {/* Interactive Legend */}
      <div className="flex flex-1 flex-col gap-2 w-full">
        {data.map((item, idx) => {
          const color = item.color || CHART_PALETTE[idx % CHART_PALETTE.length];
          const isHidden = !!hidden[item.name];
          const pct = total > 0 && !isHidden ? (item.value / total) * 100 : 0;
          return (
            <button
              key={item.name}
              type="button"
              onClick={() => setHidden((prev) => ({ ...prev, [item.name]: !prev[item.name] }))}
              className={`flex items-center justify-between rounded-xl border px-3 py-2 text-left text-xs transition-all ${
                isHidden
                  ? 'border-slate-800 bg-slate-900/40 opacity-45'
                  : 'border-slate-800/80 bg-slate-900/70 hover:border-slate-600'
              }`}
            >
              <div className="flex items-center gap-2.5 min-w-0">
                <span className="h-3 w-3 shrink-0 rounded-full" style={{ backgroundColor: color }} />
                <span className="truncate font-medium text-slate-200">{item.name}</span>
              </div>
              <div className="ml-3 flex items-center gap-2 shrink-0">
                <span className="font-bold text-white">{item.value.toLocaleString()}</span>
                <span className="text-slate-400">({pct.toFixed(1)}%)</span>
              </div>
            </button>
          );
        })}
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------ */
/* 2. Interactive Horizontal Bar Chart                                */
/* ------------------------------------------------------------------ */
export interface HorizontalBarItem {
  label: string;
  value: number;
  secondaryText?: string;
  color?: string;
}

export const InteractiveHorizontalBarChart: React.FC<{
  data: HorizontalBarItem[];
  valueFormatter?: (v: number) => string;
}> = ({ data, valueFormatter = (v) => v.toLocaleString() }) => {
  const [hovered, setHovered] = useState<number | null>(null);
  const maxVal = Math.max(...data.map((d) => d.value), 1);

  return (
    <div className="relative space-y-3">
      <TooltipOverlay
        visible={hovered !== null && !!data[hovered]}
        title={hovered !== null ? data[hovered]?.label : ''}
        lines={
          hovered !== null && data[hovered]
            ? [
                `Value: ${valueFormatter(data[hovered].value)}`,
                ...(data[hovered].secondaryText ? [data[hovered].secondaryText!] : []),
              ]
            : []
        }
      />
      {data.map((item, idx) => {
        const pct = Math.max((item.value / maxVal) * 100, 1.5);
        const color = item.color || CHART_PALETTE[idx % CHART_PALETTE.length];
        return (
          <div
            key={item.label}
            className="group cursor-pointer space-y-1.5"
            onMouseEnter={() => setHovered(idx)}
            onMouseLeave={() => setHovered(null)}
          >
            <div className="flex items-center justify-between text-xs">
              <span className="truncate font-medium text-slate-200 group-hover:text-white pr-3">
                {item.label}
              </span>
              <div className="flex items-center gap-2 shrink-0">
                <span className="font-bold text-white">{valueFormatter(item.value)}</span>
                {item.secondaryText && (
                  <span className="text-[11px] text-slate-400">{item.secondaryText}</span>
                )}
              </div>
            </div>
            <div className="h-3 w-full overflow-hidden rounded-full bg-slate-900/90 border border-slate-800/80">
              <div
                className="h-full rounded-full transition-all duration-500 group-hover:brightness-110"
                style={{ width: `${pct}%`, backgroundColor: color }}
              />
            </div>
          </div>
        );
      })}
    </div>
  );
};

/* ------------------------------------------------------------------ */
/* 3. Interactive Histogram / Vertical Bar Chart                      */
/* ------------------------------------------------------------------ */
export const InteractiveHistogram: React.FC<{
  bins: HistogramBin[];
  color?: string;
  xLabel?: string;
  height?: number;
}> = ({ bins, color = '#38bdf8', xLabel, height = 190 }) => {
  const [hovered, setHovered] = useState<number | null>(null);
  const maxCount = Math.max(...bins.map((b) => b.count), 1);

  if (!bins.length) {
    return <div className="py-10 text-center text-xs text-slate-400">No distribution data available.</div>;
  }

  const active = hovered !== null ? bins[hovered] : null;

  return (
    <div className="relative">
      <TooltipOverlay
        visible={!!active}
        title={active ? `Range: ${active.label}` : ''}
        lines={active ? [`Students: ${active.count.toLocaleString()}`] : []}
      />

      <div
        className="flex items-end gap-1 rounded-xl border border-slate-800/70 bg-slate-950/60 px-3 pt-6 pb-2"
        style={{ height }}
      >
        {bins.map((bin, idx) => {
          const pct = Math.max((bin.count / maxCount) * 100, 2);
          const isHov = hovered === idx;
          return (
            <div
              key={idx}
              className="flex h-full flex-1 flex-col items-center justify-end"
              onMouseEnter={() => setHovered(idx)}
              onMouseLeave={() => setHovered(null)}
            >
              <div
                className="w-full rounded-t-md transition-all duration-200 cursor-pointer"
                style={{
                  height: `${pct}%`,
                  backgroundColor: color,
                  opacity: hovered === null || isHov ? 0.92 : 0.45,
                }}
              />
            </div>
          );
        })}
      </div>

      <div className="mt-2 flex items-center justify-between text-[11px] text-slate-400 px-1">
        <span>{bins[0]?.bin_start}</span>
        {xLabel && <span className="font-medium text-slate-300">{xLabel}</span>}
        <span>{bins[bins.length - 1]?.bin_end}</span>
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------ */
/* 4. Interactive Vertical Discrete Bar Chart                         */
/* ------------------------------------------------------------------ */
export const InteractiveVerticalBarChart: React.FC<{
  data: { label: string; value: number; color?: string }[];
  height?: number;
  valueFormatter?: (v: number) => string;
  defaultColor?: string;
}> = ({ data, height = 190, valueFormatter = (v) => v.toLocaleString(), defaultColor = '#a855f7' }) => {
  const [hovered, setHovered] = useState<number | null>(null);
  const maxVal = Math.max(...data.map((d) => d.value), 1);

  if (!data.length) {
    return <div className="py-10 text-center text-xs text-slate-400">No data available.</div>;
  }

  const active = hovered !== null ? data[hovered] : null;

  return (
    <div className="relative">
      <TooltipOverlay
        visible={!!active}
        title={active?.label || ''}
        lines={active ? [`Value: ${valueFormatter(active.value)}`] : []}
      />
      <div
        className="flex items-end gap-2 rounded-xl border border-slate-800/70 bg-slate-950/60 px-3 pt-6 pb-2"
        style={{ height }}
      >
        {data.map((item, idx) => {
          const pct = Math.max((item.value / maxVal) * 100, 3);
          const barColor = item.color || defaultColor;
          return (
            <div
              key={item.label}
              className="flex h-full flex-1 flex-col items-center justify-end gap-1.5 cursor-pointer"
              onMouseEnter={() => setHovered(idx)}
              onMouseLeave={() => setHovered(null)}
            >
              <div
                className="w-full max-w-[44px] rounded-t-md transition-all duration-200"
                style={{
                  height: `${pct}%`,
                  backgroundColor: barColor,
                  opacity: hovered === null || hovered === idx ? 0.95 : 0.45,
                }}
              />
            </div>
          );
        })}
      </div>
      <div className="mt-2 flex items-center justify-between gap-1 px-2 text-[10px] text-slate-400">
        {data.map((item) => (
          <div key={item.label} className="flex-1 truncate text-center" title={item.label}>
            {item.label}
          </div>
        ))}
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------ */
/* 5. Grouped / Stacked Placement Comparison Chart                    */
/* ------------------------------------------------------------------ */
export const GroupedComparisonBarChart: React.FC<{
  rows: { label: string; aValue: number; bValue: number }[];
  aLabel: string;
  bLabel: string;
  aColor?: string;
  bColor?: string;
}> = ({ rows, aLabel, bLabel, aColor = '#10b981', bColor = '#f43f5e' }) => {
  const [showA, setShowA] = useState(true);
  const [showB, setShowB] = useState(true);
  const [hovered, setHovered] = useState<number | null>(null);

  const maxTotal = Math.max(
    ...rows.map((r) => (showA ? r.aValue : 0) + (showB ? r.bValue : 0)),
    1
  );

  return (
    <div className="relative space-y-4">
      <div className="flex flex-wrap items-center gap-3 text-xs">
        <button
          type="button"
          onClick={() => setShowA((v) => !v)}
          className={`flex items-center gap-2 rounded-lg border px-2.5 py-1 transition ${
            showA ? 'border-slate-700 bg-slate-900 text-white' : 'border-slate-800 bg-slate-950 text-slate-500'
          }`}
        >
          <span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: aColor }} />
          <span>{aLabel}</span>
        </button>
        <button
          type="button"
          onClick={() => setShowB((v) => !v)}
          className={`flex items-center gap-2 rounded-lg border px-2.5 py-1 transition ${
            showB ? 'border-slate-700 bg-slate-900 text-white' : 'border-slate-800 bg-slate-950 text-slate-500'
          }`}
        >
          <span className="h-2.5 w-2.5 rounded-full" style={{ backgroundColor: bColor }} />
          <span>{bLabel}</span>
        </button>
      </div>

      <TooltipOverlay
        visible={hovered !== null && !!rows[hovered]}
        title={hovered !== null ? rows[hovered]?.label : ''}
        lines={
          hovered !== null && rows[hovered]
            ? [
                `${aLabel}: ${rows[hovered].aValue.toLocaleString()}`,
                `${bLabel}: ${rows[hovered].bValue.toLocaleString()}`,
              ]
            : []
        }
      />

      <div className="space-y-3">
        {rows.map((row, idx) => {
          const aPct = showA ? (row.aValue / maxTotal) * 100 : 0;
          const bPct = showB ? (row.bValue / maxTotal) * 100 : 0;
          return (
            <div
              key={row.label}
              className="space-y-1 cursor-pointer"
              onMouseEnter={() => setHovered(idx)}
              onMouseLeave={() => setHovered(null)}
            >
              <div className="flex items-center justify-between text-xs">
                <span className="truncate font-medium text-slate-200 pr-3">{row.label}</span>
                <span className="shrink-0 text-slate-400">
                  {(showA ? row.aValue : 0) + (showB ? row.bValue : 0)} total
                </span>
              </div>
              <div className="flex h-3.5 w-full overflow-hidden rounded-full bg-slate-900 border border-slate-800">
                {showA && (
                  <div
                    className="h-full transition-all duration-300"
                    style={{ width: `${aPct}%`, backgroundColor: aColor }}
                  />
                )}
                {showB && (
                  <div
                    className="h-full transition-all duration-300"
                    style={{ width: `${bPct}%`, backgroundColor: bColor }}
                  />
                )}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------ */
/* 6. Interactive Scatter Plot (Bivariate & Regression Actual/Pred)   */
/* ------------------------------------------------------------------ */
export interface ScatterPoint {
  x: number;
  y: number;
  group?: string;
}

export const InteractiveScatterPlot: React.FC<{
  points: ScatterPoint[];
  xLabel: string;
  yLabel: string;
  showDiagonal?: boolean;
  height?: number;
}> = ({ points, xLabel, yLabel, showDiagonal = false, height = 240 }) => {
  const [hovered, setHovered] = useState<ScatterPoint | null>(null);

  if (!points.length) {
    return <div className="py-12 text-center text-xs text-slate-400">No scatter data available.</div>;
  }

  const xs = points.map((p) => p.x);
  const ys = points.map((p) => p.y);
  const minX = Math.min(...xs);
  const maxX = Math.max(...xs);
  const minY = Math.min(...ys);
  const maxY = Math.max(...ys);
  const spanX = maxX - minX || 1;
  const spanY = maxY - minY || 1;

  const w = 420;
  const h = height;
  const padL = 44;
  const padR = 16;
  const padT = 16;
  const padB = 30;
  const plotW = w - padL - padR;
  const plotH = h - padT - padB;

  const toSvgX = (val: number) => padL + ((val - minX) / spanX) * plotW;
  const toSvgY = (val: number) => padT + plotH - ((val - minY) / spanY) * plotH;

  const diagMin = Math.max(minX, minY);
  const diagMax = Math.min(maxX, maxY);

  return (
    <div className="relative">
      <TooltipOverlay
        visible={!!hovered}
        title={hovered?.group || 'Sample Observation'}
        lines={
          hovered
            ? [`${xLabel}: ${hovered.x.toLocaleString()}`, `${yLabel}: ${hovered.y.toLocaleString()}`]
            : []
        }
      />

      <svg viewBox={`0 0 ${w} ${h}`} className="w-full rounded-xl border border-slate-800/70 bg-slate-950/70">
        {/* Grid lines */}
        {[0, 0.25, 0.5, 0.75, 1].map((t) => {
          const yPos = padT + plotH * t;
          const val = maxY - spanY * t;
          return (
            <g key={t}>
              <line x1={padL} y1={yPos} x2={w - padR} y2={yPos} stroke="#1e293b" strokeDasharray="3 3" />
              <text x={padL - 6} y={yPos + 3} textAnchor="end" fontSize="9" fill="#64748b">
                {val >= 1000 ? `${Math.round(val / 1000)}k` : val.toFixed(1)}
              </text>
            </g>
          );
        })}

        {/* Ideal diagonal for Actual vs Predicted */}
        {showDiagonal && diagMax > diagMin && (
          <line
            x1={toSvgX(diagMin)}
            y1={toSvgY(diagMin)}
            x2={toSvgX(diagMax)}
            y2={toSvgY(diagMax)}
            stroke="#f97316"
            strokeWidth="1.75"
            strokeDasharray="5 4"
          />
        )}

        {/* Points */}
        {points.map((pt, idx) => {
          const fill =
            pt.group === 'Not Placed'
              ? '#f43f5e'
              : pt.group === 'Placed'
              ? '#10b981'
              : '#38bdf8';
          return (
            <circle
              key={idx}
              cx={toSvgX(pt.x)}
              cy={toSvgY(pt.y)}
              r={hovered === pt ? 4.8 : 2.8}
              fill={fill}
              fillOpacity={0.72}
              className="cursor-pointer transition-all"
              onMouseEnter={() => setHovered(pt)}
              onMouseLeave={() => setHovered(null)}
            />
          );
        })}

        <text x={padL + plotW / 2} y={h - 6} textAnchor="middle" fontSize="10" fill="#94a3b8">
          {xLabel}
        </text>
      </svg>
    </div>
  );
};

/* ------------------------------------------------------------------ */
/* 7. Interactive Boxplot Cards (Task 1 EDA)                          */
/* ------------------------------------------------------------------ */
export const InteractiveBoxplotCard: React.FC<{ stat: BoxplotStat }> = ({ stat }) => {
  const span = stat.max - stat.min || 1;
  const pct = (v: number) => ((v - stat.min) / span) * 100;

  return (
    <div className="rounded-xl border border-slate-800/80 bg-slate-950/70 p-4 space-y-3 hover:border-indigo-500/40 transition">
      <div className="flex items-center justify-between">
        <span className="text-xs font-bold text-white">{stat.variable.replace(/_/g, ' ')}</span>
        <span className="text-[11px] rounded-full bg-slate-800 px-2 py-0.5 text-slate-300">
          IQR: {stat.iqr.toLocaleString()}
        </span>
      </div>

      {/* Horizontal Box-and-Whisker Track */}
      <div className="relative h-9 flex items-center">
        <div className="absolute inset-x-0 h-[2px] bg-slate-800" />
        {/* Whisker span */}
        <div
          className="absolute h-[2px] bg-sky-400"
          style={{
            left: `${pct(stat.whisker_low)}%`,
            width: `${Math.max(pct(stat.whisker_high) - pct(stat.whisker_low), 1)}%`,
          }}
        />
        {/* IQR box */}
        <div
          className="absolute h-6 rounded-md border border-violet-400 bg-gradient-to-r from-indigo-500/50 to-purple-500/50"
          style={{
            left: `${pct(stat.q1)}%`,
            width: `${Math.max(pct(stat.q3) - pct(stat.q1), 2)}%`,
          }}
          title={`Q1: ${stat.q1} | Median: ${stat.median} | Q3: ${stat.q3}`}
        />
        {/* Median marker */}
        <div
          className="absolute h-7 w-[3px] rounded bg-amber-400"
          style={{ left: `${pct(stat.median)}%` }}
        />
      </div>

      <div className="grid grid-cols-3 gap-2 text-[11px] text-slate-400">
        <div>
          <span className="block text-slate-500">Min / Q1</span>
          <span className="font-semibold text-slate-200">
            {stat.min.toLocaleString()} / {stat.q1.toLocaleString()}
          </span>
        </div>
        <div>
          <span className="block text-slate-500">Median / Mean</span>
          <span className="font-semibold text-amber-300">
            {stat.median.toLocaleString()} / {stat.mean.toLocaleString()}
          </span>
        </div>
        <div>
          <span className="block text-slate-500">Q3 / Max</span>
          <span className="font-semibold text-slate-200">
            {stat.q3.toLocaleString()} / {stat.max.toLocaleString()}
          </span>
        </div>
      </div>
    </div>
  );
};

/* ------------------------------------------------------------------ */
/* 8. Interactive Correlation Heatmap                                 */
/* ------------------------------------------------------------------ */
export const CorrelationHeatmap: React.FC<{
  labels: string[];
  values: number[][];
}> = ({ labels, values }) => {
  const [hovered, setHovered] = useState<{ r: number; c: number; val: number } | null>(null);

  const cellColor = (v: number) => {
    const abs = Math.min(Math.abs(v), 1);
    if (v >= 0) {
      return `rgba(56, 189, 248, ${0.14 + abs * 0.72})`;
    }
    return `rgba(244, 63, 94, ${0.14 + abs * 0.72})`;
  };

  return (
    <div className="relative overflow-x-auto">
      {hovered && (
        <div className="mb-3 inline-flex items-center gap-2 rounded-lg border border-slate-700 bg-slate-900 px-3 py-1.5 text-xs text-slate-200">
          <span className="font-semibold text-white">{labels[hovered.r]}</span>
          <span className="text-slate-400">×</span>
          <span className="font-semibold text-white">{labels[hovered.c]}</span>
          <span className="ml-2 font-bold text-sky-400">r = {hovered.val.toFixed(4)}</span>
        </div>
      )}

      <table className="w-full border-collapse text-[11px]">
        <thead>
          <tr>
            <th className="p-2 text-left text-slate-400 font-medium">Variable</th>
            {labels.map((lbl) => (
              <th key={lbl} className="p-2 text-center text-slate-300 font-semibold whitespace-nowrap">
                {lbl.replace(/_/g, ' ').replace('Starting Salary USD', 'Salary').replace('Study Hours Per Week', 'Study Hrs')}
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {labels.map((rowLbl, rIdx) => (
            <tr key={rowLbl}>
              <td className="p-2 font-semibold text-slate-200 whitespace-nowrap">
                {rowLbl.replace(/_/g, ' ')}
              </td>
              {values[rIdx]?.map((val, cIdx) => (
                <td
                  key={`${rIdx}-${cIdx}`}
                  onMouseEnter={() => setHovered({ r: rIdx, c: cIdx, val })}
                  onMouseLeave={() => setHovered(null)}
                  className="border border-slate-900/90 p-2 text-center font-mono font-bold text-white cursor-pointer transition hover:ring-1 hover:ring-white/60"
                  style={{ backgroundColor: cellColor(val) }}
                >
                  {val.toFixed(3)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
};
