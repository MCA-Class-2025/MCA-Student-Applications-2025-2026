"""FishFusion one-page interactive dashboard (Python + Plotly).
Run:  python build_dashboard.py   ->  fishfusion_dashboard.html (self-contained, works offline)
Every chart type is used exactly once."""
from pathlib import Path
import numpy as np, pandas as pd
import plotly.graph_objects as go
import plotly.express as px

ROOT = Path(__file__).parent
df = pd.read_csv(ROOT / "final_fusion_dataset.csv")
df["short"] = df["species"].str.replace(r"^Type \d+ ", "", regex=True)

# ---------- species-level table (enrichment values are constant per species) ----------
sp = df.groupby("short").agg(
    images=("image_path", "size"),
    occ=("gbif_occurrence_count", "first"), countries=("gbif_country_count", "first"),
    lat=("gbif_mean_latitude", "first"), lon=("gbif_mean_longitude", "first"),
    top_country=("gbif_top_country", "first"), sci=("gbif_canonical_name", "first"),
    cal=("usda_calories", "first"), protein=("usda_protein", "first"),
    fat=("usda_fat", "first"), carb=("usda_carbohydrate", "first"),
    temp=("weather_temperature", "first"), hum=("weather_humidity", "first"),
    pres=("weather_pressure", "first"), wind=("weather_wind_speed", "first"),
    clouds=("weather_clouds", "first"),
).reset_index()
species = sp["short"].tolist()
PAL = ["#7F3C8D", "#11A579", "#3969AC", "#F2B701", "#E73F74", "#80BA5A", "#E68310", "#008695"]  # fixed hex palette
COL = {s: PAL[i % len(PAL)] for i, s in enumerate(species)}
BG, FG, GRID = "#0f1629", "#e8ecf8", "#26324f"

def style(fig, title, h=None, legend=False):
    fig.update_layout(title=dict(text=title, x=0.02, y=0.97, font=dict(size=12)), template="plotly_dark",
                      paper_bgcolor=BG, plot_bgcolor=BG, font=dict(color=FG, family="Segoe UI, Arial", size=10),
                      autosize=True, height=None, width=None, margin=dict(l=42, r=12, t=34, b=28),
                      showlegend=legend, legend=dict(orientation="v", x=1.0, font=dict(size=9)))
    fig.update_xaxes(automargin=True); fig.update_yaxes(automargin=True)
    return fig

# 1 SUNBURST: species -> train/test
split = df.groupby(["short", "split"]).size().reset_index(name="n")
f1 = px.sunburst(split, path=["short", "split"], values="n", color="short",
                 color_discrete_map=COL)
f1.update_traces(hovertemplate="<b>%{label}</b><br>%{value:,} images<extra></extra>",
                 textinfo="label+percent entry")
style(f1, "1 · Images: Species → Train/Test (Sunburst)")

# 2 RADAR: nutrition profile (each axis scaled to its max)
nut = {"Calories": "cal", "Protein": "protein", "Fat": "fat", "Carbs": "carb"}
f2 = go.Figure()
for _, r in sp.iterrows():
    vals = [r[c] / sp[c].max() * 100 for c in nut.values()]
    f2.add_trace(go.Scatterpolar(r=vals + vals[:1], theta=list(nut) + [list(nut)[0]],
        fill="toself", opacity=.55, name=r["short"], line=dict(color=COL[r["short"]]),
        hovertemplate="%{theta}: %{r:.0f}% of max<extra>" + r["short"] + "</extra>"))
f2.update_layout(polar=dict(bgcolor=BG, radialaxis=dict(range=[0, 100], gridcolor=GRID),
                            angularaxis=dict(gridcolor=GRID)))
style(f2, "2 · Nutrition Radar (% of max)", legend=True)
f2.update_layout(margin=dict(l=40, r=90, t=40, b=20))

# 3 BUBBLE SCATTER: protein vs fat, size = calories
f3 = px.scatter(sp, x="protein", y="fat", size="cal", color="short", color_discrete_map=COL,
                text="short", size_max=30, hover_data={"cal": True, "carb": True, "short": False})
f3.update_traces(textposition="top center", marker=dict(line=dict(width=1, color="white")))
f3.update_xaxes(title="Protein (g)", gridcolor=GRID); f3.update_yaxes(title="Fat (g)", gridcolor=GRID)
style(f3, "3 · Protein vs Fat (Bubble = calories)")

# 4 GEO MAP: GBIF mean location, bubble = occurrences
f4 = go.Figure(go.Scattergeo(
    lat=sp["lat"], lon=sp["lon"], mode="markers+text", text=sp["short"], textposition="top center",
    marker=dict(size=np.log10(sp["occ"] + 10) * 9, color=[COL[s] for s in sp["short"]],
                line=dict(width=1, color="white"), opacity=.9),
    customdata=np.c_[sp["sci"], sp["occ"], sp["countries"], sp["top_country"]],
    hovertemplate="<b>%{text}</b><br><i>%{customdata[0]}</i><br>Occurrences: %{customdata[1]:,.0f}"
                  "<br>Countries: %{customdata[2]:.0f}<br>Top country: %{customdata[3]}<extra></extra>"))
f4.update_geos(lataxis_range=[-60, 80], projection_type="natural earth", showland=True, landcolor="#1d2744",
               showocean=True, oceancolor="#0b1020", showcountries=True, countrycolor=GRID,
               bgcolor=BG)
style(f4, "4 · GBIF Mean Location (Map)")

# 5 HEATMAP: climate, z-scored per variable
wc = {"Temp °C": "temp", "Humidity %": "hum", "Pressure hPa": "pres", "Wind m/s": "wind", "Clouds %": "clouds"}
raw = sp.set_index("short")[list(wc.values())]
z = (raw - raw.mean()) / raw.std(ddof=0)
f5 = go.Figure(go.Heatmap(z=z.values, x=list(wc), y=z.index, colorscale="RdYlBu_r", zmid=0,
    customdata=raw.values, colorbar=dict(title="z-score"),
    hovertemplate="%{y}<br>%{x}: %{customdata:.1f}<br>z=%{z:.2f}<extra></extra>"))
style(f5, "5 · Climate Heatmap (z-score)")

# 6 PARALLEL COORDINATES: all attributes
pc = sp.copy(); pc["idx"] = range(len(pc))
dims = [dict(label=l, values=pc[c]) for l, c in
        {"Calories": "cal", "Protein": "protein", "Fat": "fat", "Temp": "temp",
         "Humidity": "hum", "Wind": "wind", "Clouds": "clouds", "Countries": "countries"}.items()]
f6 = go.Figure(go.Parcoords(line=dict(color=pc["idx"], colorscale=[[i / max(len(pc) - 1, 1), COL[s]]
               for i, s in enumerate(pc["short"])]), dimensions=dims))
style(f6, "6 · Parallel Coordinates (drag axes)")
f6.update_layout(margin=dict(l=40, r=30, t=70, b=15))

def hex_rgba(h, a=.45):
    if h.startswith('rgb'):
        r, g, b = [int(float(x)) for x in h[h.index('(')+1:h.index(')')].split(',')[:3]]
        return 'rgba(%d,%d,%d,%s)' % (r, g, b, a)
    h = h.lstrip('#'); return 'rgba(%d,%d,%d,%s)' % (int(h[0:2],16), int(h[2:4],16), int(h[4:6],16), a)

# 7 SANKEY: species -> split -> (GBIF top country)
nodes = species + ["train", "test"]
src, tgt, val = [], [], []
for _, r in split.iterrows():
    src.append(nodes.index(r["short"])); tgt.append(nodes.index(r["split"])); val.append(r["n"])
f7 = go.Figure(go.Sankey(node=dict(label=nodes, pad=18, thickness=16,
        color=[COL[s] for s in species] + ["#4da3ff", "#ffb347"]),
        link=dict(source=src, target=tgt, value=val,
                  color=[hex_rgba(COL[nodes[s]]) for s in src])))
style(f7, "7 · Species → Split Flow (Sankey)")

# 8 TREEMAP: GBIF occurrences by species / top country
f8 = px.treemap(sp, path=[px.Constant("GBIF"), "top_country", "short"], values="occ",
                color="short", color_discrete_map=COL)
f8.update_traces(hovertemplate="<b>%{label}</b><br>%{value:,.0f} occurrences<extra></extra>")
style(f8, "8 · GBIF Occurrences by Country (Treemap)")

# 9 FUNNEL: species ranked by number of images
o = sp.sort_values("images", ascending=False)
f9 = go.Figure(go.Funnel(y=o["short"], x=o["images"], textinfo="value+percent initial",
        marker=dict(color=[COL[s] for s in o["short"]])))
style(f9, "9 · Images per Species (Funnel)")

# ---------- KPIs & one-page 16:9 layout (1366x768 / 1280x720 standard dashboard size) ----------
kpis = [("Images", f"{len(df):,}"), ("Species", len(species)),
        ("Train / Test", f"{(df.split=='train').sum():,} / {(df.split=='test').sum():,}"),
        ("GBIF occurrences", f"{sp.occ.sum():,.0f}"),
        ("Avg calories", f"{sp.cal.mean():.0f} kcal"), ("Avg temp", f"{sp.temp.mean():.1f} °C")]
kpi_html = "".join(f'<div class="kpi"><span>{k}</span><b>{v}</b></div>' for k, v in kpis)
PAGE_CSS = """
*{box-sizing:border-box} body{margin:0;background:#050912;color:#e8ecf8;font-family:Segoe UI,Arial,sans-serif;overflow:auto}
.canvas{width:min(100vw,177.78vh);height:min(100vh,56.25vw);min-width:1100px;min-height:620px;margin:0 auto;padding:6px;
 display:grid;grid-template-rows:44px 46px minmax(0,1fr);gap:6px}
header{display:flex;align-items:center;justify-content:space-between;padding:0 14px;border-radius:10px}
h1{margin:0;font-size:18px} header small{color:#c3cde6;font-size:11px} .badge{font-size:11px;padding:4px 10px;border-radius:12px;background:#14203a}
.kpis{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:6px}
.kpi{background:#0f1629;border:1px solid #26324f;border-radius:10px;padding:5px 12px;display:flex;flex-direction:column;justify-content:center;min-width:0}
.kpi span{color:#9fb0d6;font-size:9px;text-transform:uppercase;letter-spacing:.04em} .kpi b{font-size:15px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));grid-template-rows:repeat(3,minmax(0,1fr));gap:6px;min-height:0}
.card{position:relative;background:#0f1629;border:1px solid #26324f;border-radius:10px;overflow:hidden;min-width:0;min-height:0}
.card>div{position:absolute;inset:0} .card .plotly-graph-div{height:100%!important;width:100%!important}
"""
figs = [f1, f2, f3, f4, f5, f6, f7, f8, f9]
cfg = dict(displaylogo=False, responsive=True)
cells = ['<div class="card">' + f.to_html(full_html=False, include_plotlyjs=True if i == 0 else False,
         config=cfg, default_height="100%", default_width="100%") + "</div>" for i, f in enumerate(figs)]
html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>FishFusion Dashboard</title>
<meta name="viewport" content="width=device-width,initial-scale=1"><style>{PAGE_CSS}</style></head><body>
<div class="canvas">
<header style="background:linear-gradient(110deg,rgba(255,122,69,.28),rgba(176,92,255,.28))"><div><h1>🐟 FishFusion Analytics</h1>
<small>Images + GBIF biodiversity + USDA nutrition + weather · 9 different interactive charts · 16:9 one-page layout (1366×768 / 1280×720)</small></div>
<span class="badge" title="GBIF coordinates are species means, not sightings. Weather is a single snapshot.">Dataset: final_fusion_dataset.csv</span></header>
<div class="kpis">{kpi_html}</div>
<div class="grid">{''.join(cells)}</div></div></body></html>"""

out = ROOT / "fishfusion_dashboard.html"
out.write_text(html, encoding="utf-8")
print("Created", out)
