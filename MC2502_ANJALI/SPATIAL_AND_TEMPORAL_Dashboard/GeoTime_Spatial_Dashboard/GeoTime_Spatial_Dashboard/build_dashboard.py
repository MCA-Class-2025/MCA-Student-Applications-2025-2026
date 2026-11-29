"""GeoTime SPATIAL dashboard - one page, 9 different interactive Plotly charts.
Run: python build_dashboard.py -> geotime_spatial_dashboard.html (self-contained, offline)."""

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

# 1 GEO MAP: epicentres (size/colour = magnitude)
g = df if len(df) <= 8000 else df.sample(8000, random_state=2)
f1 = go.Figure(go.Scattergeo(lat=g.latitude, lon=g.longitude, mode="markers", text=g.place,
        marker=dict(size=np.clip((g.mag - 1) ** 1.6, 2, 30), color=g.mag, colorscale="YlOrRd", showscale=True,
                    colorbar=dict(title="Mag"), opacity=.7, line=dict(width=0)),
        hovertemplate="M%{marker.color}<br>%{text}<extra></extra>"))
f1.update_geos(projection_type="natural earth", showland=True, landcolor="#1d2744", oceancolor="#0b1020",
               showocean=True, showcountries=True, countrycolor=GRID, bgcolor=BG)
style(f1, "1 · Global Epicentres (Map, size/colour = magnitude)")

# 2 DENSITY CONTOUR: where events concentrate (lon x lat)
f2 = go.Figure(go.Histogram2dContour(x=df.longitude, y=df.latitude, colorscale="Inferno", ncontours=18,
        colorbar=dict(title="Events"), contours=dict(showlines=False)))
f2.update_xaxes(title="Longitude", range=[-180, 180], gridcolor=GRID)
f2.update_yaxes(title="Latitude", range=[-90, 90], gridcolor=GRID)
style(f2, "2 · Event Density Contour (Longitude × Latitude)")

# 3 3D SCATTER: lon / lat / depth
d3 = df if len(df) <= 6000 else df.sample(6000, random_state=3)
f3 = go.Figure(go.Scatter3d(x=d3.longitude, y=d3.latitude, z=-d3.depth, mode="markers", text=d3.place,
        marker=dict(size=2.5, color=d3.mag, colorscale="Turbo", showscale=True, colorbar=dict(title="Mag"), opacity=.8),
        hovertemplate="%{text}<br>Depth %{customdata:.0f} km<extra></extra>", customdata=d3.depth))
f3.update_layout(margin=dict(l=0, r=0, t=30, b=0), scene=dict(xaxis_title="Lon", yaxis_title="Lat", zaxis_title="Depth (km, down)",
                 xaxis=dict(backgroundcolor=BG, gridcolor=GRID), yaxis=dict(backgroundcolor=BG, gridcolor=GRID),
                 zaxis=dict(backgroundcolor=BG, gridcolor=GRID)))
style(f3, "3 · 3D Hypocentres (drag to rotate)")
f3.update_layout(margin=dict(l=0, r=0, t=30, b=0))

# 4 SUNBURST: depth class -> magnitude class
sb = df.groupby(["depth_cat", "mag_cat"]).size().reset_index(name="n")
sb = sb[sb.depth_cat != "nan"]
f4 = px.sunburst(sb, path=["depth_cat", "mag_cat"], values="n", color="depth_cat",
                 color_discrete_sequence=["#4da3ff", "#ffb347", "#ff4d6d"])
f4.update_traces(hovertemplate="<b>%{label}</b><br>%{value:,} events<extra></extra>")
style(f4, "4 · Depth Class → Magnitude Class (Sunburst)")

# 5 TREEMAP: top regions
top = df.region.value_counts().head(25).index
tm = df[df.region.isin(top)].groupby("region").agg(n=("mag", "size"), avg=("mag", "mean")).reset_index()
f5 = px.treemap(tm, path=[px.Constant("World"), "region"], values="n", color="avg", color_continuous_scale="YlOrRd")
f5.update_traces(hovertemplate="<b>%{label}</b><br>%{value:,} events<extra></extra>")
style(f5, "5 · Events by Region (Treemap, colour = mean magnitude)")

# 6 HORIZONTAL BAR: top 12 regions
t12 = df.region.value_counts().head(12).iloc[::-1]
f6 = go.Figure(go.Bar(x=t12.values, y=t12.index, orientation="h", marker=dict(color=t12.values, colorscale="Tealgrn"),
        hovertemplate="%{y}<br>%{x:,} events<extra></extra>"))
f6.update_xaxes(title="Events", gridcolor=GRID)
style(f6, "6 · Top 12 Regions (Bar)")

# 7 VIOLIN: depth distribution by magnitude class
vv = df.dropna(subset=["depth"])
f7 = px.violin(vv, x="mag_cat", y="depth", color="mag_cat", box=True, category_orders={"mag_cat": MAG_ORDER},
               color_discrete_sequence=px.colors.sequential.Turbo)
f7.update_layout(showlegend=False); f7.update_yaxes(title="Depth (km)", autorange="reversed", gridcolor=GRID)
f7.update_xaxes(title="Magnitude class", gridcolor=GRID)
style(f7, "7 · Depth Distribution by Magnitude Class (Violin)")

# 8 2D HISTOGRAM HEATMAP: depth vs magnitude
f8 = go.Figure(go.Histogram2d(x=vv.mag, y=vv.depth, nbinsx=30, nbinsy=30, colorscale="Cividis",
        colorbar=dict(title="Events")))
f8.update_xaxes(title="Magnitude", gridcolor=GRID); f8.update_yaxes(title="Depth (km)", autorange="reversed", gridcolor=GRID)
style(f8, "8 · Depth vs Magnitude (2D Histogram)")

# 9 SANKEY: region -> depth class
r8 = df.region.value_counts().head(8).index.tolist()
sk = df[df.region.isin(r8) & (df.depth_cat != "nan")].groupby(["region", "depth_cat"]).size().reset_index(name="n")
dcl = sorted(sk.depth_cat.unique()); nodes = r8 + dcl
f9 = go.Figure(go.Sankey(node=dict(label=nodes, pad=16, thickness=16,
        color=["#4da3ff"] * len(r8) + ["#ffb347", "#ff4d6d", "#2ec4b6"][:len(dcl)]),
        link=dict(source=[nodes.index(a) for a in sk.region], target=[nodes.index(b) for b in sk.depth_cat],
                  value=sk.n.tolist(), color="rgba(150,160,200,.35)")))
style(f9, "9 · Region → Depth Class Flow (Sankey)")

kp = [("Events", f"{len(df):,}"), ("Regions", df.region.nunique()), ("Max mag", f"{df.mag.max():.1f}"),
      ("Mean depth", f"{df.depth.mean():.0f} km"), ("Shallow share", f"{(df.depth_cat.str.startswith('Shallow')).mean()*100:.0f}%"),
      ("Top region", df.region.value_counts().index[0])]
render([f1, f2, f3, f4, f5, f6, f7, f8, f9], kp, "🌐 GeoTime — Spatial Dashboard",
       "Where do earthquakes happen? 9 different interactive charts · 16:9 one-page layout (1366×768 / 1280×720)",
       "rgba(46,196,182,.28),rgba(77,163,255,.2)", "geotime_spatial_dashboard.html")
