"""GeoTime TEMPORAL dashboard - one page, 9 different interactive Plotly charts.
Run: python build_dashboard.py -> geotime_temporal_dashboard.html (self-contained, offline)."""

from pathlib import Path
import datetime as dt
import numpy as np, pandas as pd
import plotly.graph_objects as go
import plotly.express as px

ROOT = Path(__file__).parent
CLEAN = ROOT / "Dataset" / "USGS_Earthquake_Cleaned.csv"
BG, FG, GRID = "#0e1526", "#e8ecf8", "#26324f"
MAG_ORDER = ["<3", "3.0-3.9", "4.0-4.9", "5.0-5.9", "6.0-6.9", "7.0-7.9", "8.0+"]

def prepare(df):
    df = df.copy()
    df["time"] = pd.to_datetime(df["time"], utc=True)
    t = df["time"]
    df["year"], df["month"], df["hour"] = t.dt.year, t.dt.month, t.dt.hour
    df["weekday_num"] = t.dt.dayofweek
    df["ym"] = t.dt.strftime("%Y-%m")
    df["mag_cat"] = pd.cut(df["mag"], [-np.inf, 3, 4, 5, 6, 7, 8, np.inf], labels=MAG_ORDER, right=False).astype(str)
    df["depth_cat"] = pd.cut(df["depth"], [-np.inf, 70, 300, np.inf],
                             labels=["Shallow (<70 km)", "Intermediate (70-300 km)", "Deep (>300 km)"],
                             right=False).astype(str)
    if "place" not in df: df["place"] = "Unknown"
    df["place"] = df["place"].fillna("Unknown").astype(str)
    df["region"] = df["place"].str.split(",").str[-1].str.strip().replace("", "Unknown")
    return df.dropna(subset=["time", "latitude", "longitude", "mag"])

def load():
    """1) cleaned historical CSV  2) live USGS last 30 days  3) labelled synthetic demo."""
    if CLEAN.exists():
        return prepare(pd.read_csv(CLEAN)), "USGS cleaned historical dataset"
    try:
        import requests
        end = dt.datetime.utcnow(); start = end - dt.timedelta(days=30)
        r = requests.get("https://earthquake.usgs.gov/fdsnws/event/1/query", timeout=60, params=dict(
            format="geojson", starttime=start.isoformat(), endtime=end.isoformat(),
            minmagnitude=2.5, orderby="time-asc", limit=20000))
        r.raise_for_status()
        rows = [dict(time=pd.to_datetime(f["properties"]["time"], unit="ms", utc=True),
                     longitude=f["geometry"]["coordinates"][0], latitude=f["geometry"]["coordinates"][1],
                     depth=f["geometry"]["coordinates"][2], mag=f["properties"]["mag"],
                     place=f["properties"]["place"]) for f in r.json()["features"]]
        if rows:
            return prepare(pd.DataFrame(rows)), "Live USGS feed - last 30 days (M2.5+)"
    except Exception as e:
        print("Live fetch failed:", e)
    rng = np.random.default_rng(42); n = 6000
    t0 = pd.Timestamp("2021-01-01", tz="UTC"); span = (pd.Timestamp("2025-12-31", tz="UTC") - t0).total_seconds()
    cen = [(35, 139, "Japan"), (-20, -70, "Chile"), (-6, 105, "Indonesia"), (38, -122, "CA"),
           (37, 25, "Greece"), (28, 85, "Nepal"), (-40, 175, "New Zealand"), (60, -150, "Alaska")]
    k = rng.integers(0, len(cen), n)
    c = np.array([[a, b] for a, b, _ in cen])[k]
    demo = pd.DataFrame(dict(
        time=t0 + pd.to_timedelta(np.sort(rng.uniform(0, span, n)), unit="s"),
        latitude=np.clip(c[:, 0] + rng.normal(0, 4, n), -85, 85), longitude=c[:, 1] + rng.normal(0, 5, n),
        depth=np.clip(rng.gamma(2, 25, n), 1, 650), mag=np.round(2.5 + rng.exponential(0.7, n), 1)))
    demo["place"] = [f"{int(d)} km of Demo, {cen[i][2]}" for d, i in zip(rng.integers(5, 90, n), k)]
    return prepare(demo), "DEMO DATA (synthetic) - run GENERATE_HISTORICAL_DATA.bat for real USGS data"

df, SOURCE = load()
print("Rows:", len(df), "| Source:", SOURCE)

def style(fig, title, h=None, legend=False):
    fig.update_layout(title=dict(text=title, x=0.02, y=0.97, font=dict(size=12)), template="plotly_dark",
                      paper_bgcolor=BG, plot_bgcolor=BG, font=dict(color=FG, family="Segoe UI, Arial", size=10),
                      autosize=True, height=None, width=None, margin=dict(l=42, r=12, t=34, b=28),
                      showlegend=legend, legend=dict(orientation="h", y=-0.22, font=dict(size=9)))
    fig.update_xaxes(automargin=True); fig.update_yaxes(automargin=True)
    return fig

PAGE_CSS = """
*{box-sizing:border-box} body{margin:0;background:#050912;color:#e8ecf8;font-family:Segoe UI,Arial,sans-serif;overflow:auto}
.canvas{width:min(100vw,177.78vh);height:min(100vh,56.25vw);min-width:1100px;min-height:620px;margin:0 auto;padding:6px;
 display:grid;grid-template-rows:44px 46px minmax(0,1fr);gap:6px}
header{display:flex;align-items:center;justify-content:space-between;padding:0 14px;border-radius:10px}
h1{margin:0;font-size:18px} header small{color:#c3cde6;font-size:11px} .badge{font-size:11px;padding:4px 10px;border-radius:12px;background:#14203a}
.badge.demo{background:#7a3414;color:#ffe0b8}
.kpis{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:6px}
.kpi{background:#0e1526;border:1px solid #26324f;border-radius:10px;padding:5px 12px;display:flex;flex-direction:column;justify-content:center;min-width:0}
.kpi span{color:#9fb0d6;font-size:9px;text-transform:uppercase;letter-spacing:.04em} .kpi b{font-size:15px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));grid-template-rows:repeat(3,minmax(0,1fr));gap:6px;min-height:0}
.card{position:relative;background:#0e1526;border:1px solid #26324f;border-radius:10px;overflow:hidden;min-width:0;min-height:0}
.card>div{position:absolute;inset:0} .card .plotly-graph-div{height:100%!important;width:100%!important}
"""

def render(figs, kpis, title, subtitle, accent, outfile):
    kpi_html = "".join(f'<div class="kpi"><span>{k}</span><b>{v}</b></div>' for k, v in kpis)
    cfg = dict(displaylogo=False, responsive=True)
    cells = ['<div class="card">' + f.to_html(full_html=False, include_plotlyjs=True if i == 0 else False,
             config=cfg, default_height="100%", default_width="100%") + "</div>" for i, f in enumerate(figs)]
    demo = SOURCE.startswith("DEMO")
    html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>{title}</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><style>{PAGE_CSS}</style></head><body>
<div class="canvas">
<header style="background:linear-gradient(110deg,{accent})"><div><h1>{title}</h1><small>{subtitle}</small></div>
<span class="badge {'demo' if demo else ''}" title="Exploratory analysis only - not a prediction or hazard tool. Timestamps are UTC.">Data: {SOURCE}</span></header>
<div class="kpis">{kpi_html}</div>
<div class="grid">{''.join(cells)}</div></div></body></html>"""
    out = ROOT / outfile; out.write_text(html, encoding="utf-8"); print("Created", out)

# 1 LINE: daily events + 30-day rolling mean + anomalies, with range slider
daily = df.set_index("time").resample("D").size().rename("n").to_frame()
daily["roll"] = daily.n.rolling(30, min_periods=7).mean()
daily["sd"] = daily.n.rolling(30, min_periods=7).std()
an = daily[daily.n > daily.roll + 3 * daily.sd]
f1 = go.Figure()
f1.add_trace(go.Scatter(x=daily.index, y=daily.n, name="Daily events", line=dict(color="#4da3ff", width=1)))
f1.add_trace(go.Scatter(x=daily.index, y=daily.roll, name="30-day mean", line=dict(color="#ffb347", width=2.5)))
f1.add_trace(go.Scatter(x=an.index, y=an.n, mode="markers", name="Anomaly (>3 SD)",
                        marker=dict(color="#ff4d6d", size=9, symbol="diamond")))
f1.update_xaxes(gridcolor=GRID); f1.update_yaxes(gridcolor=GRID, title="Events/day")
style(f1, "1 · Daily Events, Rolling Mean & Anomalies (Line)", legend=True)

# 2 STACKED AREA: monthly events by magnitude class
mm = df.groupby(["ym", "mag_cat"]).size().reset_index(name="n")
f2 = px.area(mm, x="ym", y="n", color="mag_cat", category_orders={"mag_cat": MAG_ORDER},
             color_discrete_sequence=px.colors.sequential.Turbo)
f2.update_xaxes(title="", gridcolor=GRID); f2.update_yaxes(title="Events", gridcolor=GRID)
style(f2, "2 · Monthly Events by Magnitude Class (Stacked Area)", legend=True)

# 3 HEATMAP: weekday x hour
days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
hm = df.pivot_table(index="weekday_num", columns="hour", values="mag", aggfunc="size", fill_value=0)\
       .reindex(index=range(7), columns=range(24), fill_value=0)
f3 = go.Figure(go.Heatmap(z=hm.values, x=[f"{h:02d}h" for h in range(24)], y=days, colorscale="Magma",
               colorbar=dict(title="Events"), hovertemplate="%{y} %{x} UTC<br>%{z} events<extra></extra>"))
f3.update_yaxes(autorange="reversed")
style(f3, "3 · Weekday × Hour (UTC) Heatmap")

# 4 BOX: magnitude by year
f4 = px.box(df, x="year", y="mag", color="year", color_discrete_sequence=px.colors.qualitative.Vivid, points=False)
f4.update_layout(showlegend=False); f4.update_xaxes(type="category", title="", gridcolor=GRID)
f4.update_yaxes(title="Magnitude", gridcolor=GRID)
style(f4, "4 · Magnitude Distribution by Year (Box Plot)")

# 5 SCATTER (WebGL): magnitude over time coloured by depth
s = df if len(df) <= 30000 else df.sample(30000, random_state=1)
f5 = go.Figure(go.Scattergl(x=s.time, y=s.mag, mode="markers", text=s.place,
        marker=dict(size=5, color=s.depth, colorscale="Viridis_r", showscale=True,
                    colorbar=dict(title="Depth km"), opacity=.7),
        hovertemplate="%{x|%Y-%m-%d %H:%M}<br>M%{y}<br>%{text}<extra></extra>"))
f5.update_xaxes(gridcolor=GRID); f5.update_yaxes(title="Magnitude", gridcolor=GRID)
style(f5, "5 · Magnitude over Time, coloured by Depth (Scatter)")

# 6 POLAR BAR: 24-hour clock
hc = df.groupby("hour").size().reindex(range(24), fill_value=0)
f6 = go.Figure(go.Barpolar(r=hc.values, theta=hc.index * 15, width=14, customdata=hc.index,
        marker=dict(color=hc.values, colorscale="Plasma"),
        hovertemplate="%{customdata:02d}:00 UTC<br>%{r} events<extra></extra>"))
f6.update_layout(polar=dict(bgcolor=BG, angularaxis=dict(direction="clockwise", rotation=90, tickmode="array",
                 tickvals=list(range(0, 360, 45)), ticktext=[f"{h:02d}h" for h in range(0, 24, 3)], gridcolor=GRID),
                 radialaxis=dict(gridcolor=GRID)))
style(f6, "6 · 24-Hour Clock (Polar Bar)")

# 7 WATERFALL: month-over-month change in event count
mc = df.groupby("ym").size()
chg = mc.diff().dropna().tail(36)
f7 = go.Figure(go.Waterfall(x=list(chg.index), y=list(chg.values), measure=["relative"] * len(chg),
        increasing=dict(marker=dict(color="#ff4d6d")), decreasing=dict(marker=dict(color="#2ec4b6")),
        connector=dict(line=dict(color=GRID))))
f7.update_xaxes(gridcolor=GRID); f7.update_yaxes(title="Change vs previous month", gridcolor=GRID)
style(f7, "7 · Month-over-Month Change in Events (Waterfall)")

# 8 HISTOGRAM: gaps between consecutive events
gaps = df.sort_values("time")["time"].diff().dropna().dt.total_seconds() / 60
gaps = gaps[gaps > 0]
f8 = go.Figure(go.Histogram(x=np.log10(gaps), nbinsx=50, marker=dict(color="#b05cff"),
        hovertemplate="~10^%{x:.1f} min gap<br>%{y} events<extra></extra>"))
f8.update_xaxes(title="log10(minutes between events)", gridcolor=GRID); f8.update_yaxes(title="Count", gridcolor=GRID)
style(f8, "8 · Time Gap Between Consecutive Events (Histogram)")

# 9 CANDLESTICK: monthly magnitude (open=first, close=last, high/low=max/min)
cs = df.sort_values("time").groupby("ym")["mag"].agg(["first", "max", "min", "last"]).reset_index()
f9 = go.Figure(go.Candlestick(x=cs.ym, open=cs["first"], high=cs["max"], low=cs["min"], close=cs["last"],
        increasing_line_color="#ff4d6d", decreasing_line_color="#2ec4b6"))
f9.update_xaxes(gridcolor=GRID, rangeslider_visible=False); f9.update_yaxes(title="Magnitude", gridcolor=GRID)
style(f9, "9 · Monthly Magnitude Range (Candlestick)")

kp = [("Events", f"{len(df):,}"), ("Mean mag", f"{df.mag.mean():.2f}"), ("Max mag", f"{df.mag.max():.1f}"),
      ("Peak day", f"{int(daily.n.max())} events"), ("Anomaly days", len(an)),
      ("Period", f"{df.time.min():%Y-%m-%d} → {df.time.max():%Y-%m-%d}")]
render([f1, f2, f3, f4, f5, f6, f7, f8, f9], kp, "⏱ GeoTime — Temporal Dashboard",
       "When do earthquakes happen? 9 different interactive charts · 16:9 one-page layout (1366×768 / 1280×720)",
       "rgba(77,163,255,.28),rgba(176,92,255,.2)", "geotime_temporal_dashboard.html")
