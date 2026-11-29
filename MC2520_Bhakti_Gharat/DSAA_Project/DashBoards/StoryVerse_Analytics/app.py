"""StoryVerse Analytics — professional 12-visual single-screen dashboard."""
from io import BytesIO
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from src.data_loader import DatasetError, load_excel
from src.preprocessing import preprocess

APP_TITLE = "StoryVerse Analytics"
DEFAULT_DATA_PATH = Path(__file__).parent / "data" / "storyverse_dataset.xlsx"
NAVY = "#17243B"
BLUE = "#3778D5"
PURPLE = "#8154C8"
TEAL = "#159A91"
ORANGE = "#E89B3C"
PINK = "#D65C82"
PALETTE = [BLUE, PURPLE, TEAL, ORANGE, PINK, "#6484A6", "#54B8CE", "#9C78D2"]

st.set_page_config(page_title=APP_TITLE, page_icon="📚", layout="wide", initial_sidebar_state="collapsed")
st.markdown("""<style>
html, body, [data-testid='stAppViewContainer'], [data-testid='stMain'] { overflow: hidden !important; }
[data-testid='stHeader'] { height: 0 !important; visibility: hidden; }
.block-container { max-width: 100% !important; padding: .35rem .65rem .15rem !important; }
[data-testid='stVerticalBlock'] { gap: .22rem !important; }
[data-testid='stHorizontalBlock'] { gap: .38rem !important; }
[data-testid='stMetric'] { background:#F4F7FC; border:1px solid #E5EAF2; border-radius:10px; padding:.32rem .48rem !important; min-height:54px; }
[data-testid='stMetricLabel'] p { color:#66758C !important; font-size:.64rem !important; }
[data-testid='stMetricValue'] { color:#17243B !important; font-size:1.08rem !important; font-weight:750 !important; }
[data-testid='stPlotlyChart'] { border:1px solid #E6ECF3; border-radius:10px; background:#fff; padding:0 !important; }
[data-testid='stSelectbox'] label, [data-testid='stFileUploader'] label { font-size:.68rem !important; }
[data-testid='stDownloadButton'] button { height:2.35rem; font-size:.72rem; }
::-webkit-scrollbar { width:0 !important; height:0 !important; }
</style>""", unsafe_allow_html=True)

@st.cache_data(show_spinner="Loading dataset...")
def load_and_prepare(file_bytes=None, path=None):
    source = BytesIO(file_bytes) if file_bytes is not None else path
    raw, sheet = load_excel(source)
    clean, log = preprocess(raw)
    return raw, clean, log, sheet

# Compact top band
head, ctl = st.columns([2.25, 5.25], vertical_alignment="center")
with head:
    st.markdown(f"<div style='font-size:1.32rem;font-weight:800;color:{NAVY};line-height:1.1'>📚 StoryVerse Analytics</div><div style='font-size:.62rem;color:#78869A'>STORY INTELLIGENCE · EMOTION · LANGUAGE · MEDIA</div>", unsafe_allow_html=True)
with ctl:
    source, upload_col, note_col = st.columns([1, 1.5, 1.8], vertical_alignment="center")
    with source: source_mode = st.selectbox("Dataset", ["Sample dataset", "Upload Excel"], label_visibility="collapsed")
    with upload_col: upload = st.file_uploader("Workbook", type=["xlsx"], label_visibility="collapsed") if source_mode == "Upload Excel" else None
    with note_col: st.caption("12 interactive visuals · overview fit for desktop")
try:
    if source_mode == "Upload Excel" and upload is None:
        st.info("Upload an Excel file to display the dashboard."); st.stop()
    if upload is not None and source_mode == "Upload Excel": raw, df, prep_log, sheet = load_and_prepare(file_bytes=upload.getvalue())
    else: raw, df, prep_log, sheet = load_and_prepare(path=str(DEFAULT_DATA_PATH))
except DatasetError as err:
    st.error(str(err)); st.stop()
except Exception as err:
    st.error(f"Unable to load dataset: {err}"); st.stop()

# Filters and export in a compact row
f1, f2, f3 = st.columns([1, 1, 1.3], vertical_alignment="center")
with f1:
    lang_opts = sorted(x for x in df.Language.dropna().unique() if x != "Not recorded")
    language = st.selectbox("Language filter", ["All languages"] + lang_opts)
with f2:
    emo_opts = sorted(x for x in df["Detected Emotion"].dropna().unique() if x != "Not recorded")
    emotion = st.selectbox("Emotion filter", ["All emotions"] + emo_opts)
with f3:
    export_df = df.drop(columns=["Story Text", "Audio File Path", "Video File Path"], errors="ignore")
    st.download_button("⬇ Export filtered data (CSV)", export_df.to_csv(index=False).encode("utf-8-sig"), "storyverse_filtered.csv", "text/csv", use_container_width=True)
filtered = df.copy()
if language != "All languages": filtered = filtered[filtered.Language == language]
if emotion != "All emotions": filtered = filtered[filtered["Detected Emotion"] == emotion]
if filtered.empty: st.warning("No data matches these filters."); st.stop()

# KPI tiles
n = len(filtered); conf = filtered["Emotion Confidence"].dropna()
metrics = st.columns(6)
metrics[0].metric("STORIES", f"{n:,}")
metrics[1].metric("LANGUAGES", filtered.Language.nunique())
metrics[2].metric("EMOTIONS", filtered["Detected Emotion"].nunique())
metrics[3].metric("AVG CONFIDENCE", f"{conf.mean():.2f}" if len(conf) else "—")
metrics[4].metric("MUSIC ADDED", f"{filtered['Background Music Added'].fillna(False).astype(bool).mean()*100:.0f}%")
metrics[5].metric("VIDEO CREATED", f"{filtered['Video Created'].fillna(False).astype(bool).mean()*100:.0f}%")

# Shared chart styling
CHART_H = 178
def polish(fig, title, height=CHART_H):
    fig.update_layout(title=dict(text=title, x=.025, xanchor="left", font=dict(size=11, color=NAVY)),
        height=height, margin=dict(l=8, r=8, t=32, b=18), paper_bgcolor="white", plot_bgcolor="white",
        font=dict(family="Arial, sans-serif", size=8, color="#56667B"),
        legend=dict(font=dict(size=7), orientation="h", y=-.22), hoverlabel=dict(bgcolor="white", font_size=9))
    fig.update_xaxes(gridcolor="#EEF2F6", zeroline=False, tickfont=dict(size=7), title_font=dict(size=8))
    fig.update_yaxes(gridcolor="#EEF2F6", zeroline=False, tickfont=dict(size=7), title_font=dict(size=8))
    return fig

def safe_empty(title):
    f = go.Figure(); f.add_annotation(text="Not enough data to plot", x=.5, y=.5, showarrow=False); return polish(f, title)

# Prepare numeric/date/categorical series
plot_df = filtered.copy()
plot_df["Story Word Count"] = pd.to_numeric(plot_df["Story Word Count"], errors="coerce")
plot_df["Emotion Confidence"] = pd.to_numeric(plot_df["Emotion Confidence"], errors="coerce")
plot_df["Temperature (C)"] = pd.to_numeric(plot_df["Temperature (C)"], errors="coerce")
plot_df["Media Count"] = plot_df["Background Music Added"].fillna(False).astype(bool).astype(int) + plot_df["Video Created"].fillna(False).astype(bool).astype(int)

# 1 Bubble: aggregated emotion-language story profile
bdata = plot_df.dropna(subset=["Emotion Confidence", "Story Word Count"]).groupby(["Language", "Detected Emotion"], as_index=False).agg(Stories=("Story ID", "count"), Confidence=("Emotion Confidence", "mean"), Words=("Story Word Count", "mean"))
fig1 = px.scatter(bdata, x="Confidence", y="Words", size="Stories", color="Detected Emotion", hover_name="Language", size_max=30, color_discrete_sequence=PALETTE) if not bdata.empty else safe_empty("01 · Story profile bubble")
if not bdata.empty: fig1.update_traces(marker=dict(opacity=.78, line=dict(width=.7, color="white"))); fig1.update_xaxes(range=[0,1], title="Mean confidence"); fig1.update_yaxes(title="Avg. words")

# 2 Emotion distribution donut
counts = plot_df["Detected Emotion"].value_counts().reset_index(); counts.columns=["Emotion","Stories"]
fig2 = px.pie(counts, names="Emotion", values="Stories", hole=.62, color_discrete_sequence=PALETTE); fig2.update_traces(textinfo="percent", textfont_size=8)

# 3 Story counts by emotion (horizontal bar)
fig3 = px.bar(counts.sort_values("Stories"), x="Stories", y="Emotion", orientation="h", color="Emotion", color_discrete_sequence=PALETTE); fig3.update_layout(showlegend=False)

# 4 Confidence histogram
fig4 = px.histogram(plot_df.dropna(subset=["Emotion Confidence"]), x="Emotion Confidence", nbins=12, color_discrete_sequence=[BLUE]); fig4.update_traces(marker_line_width=0); fig4.update_xaxes(range=[0,1])

# 5 Language share treemap
lang_counts = plot_df.Language.value_counts().reset_index(); lang_counts.columns=["Language","Stories"]
fig5 = px.treemap(lang_counts, path=["Language"], values="Stories", color="Stories", color_continuous_scale="Blues")

# 6 Stacked language-mode bar
lm = plot_df.groupby(["Language","Mode"], dropna=False).size().reset_index(name="Stories")
fig6 = px.bar(lm, x="Language", y="Stories", color="Mode", barmode="stack", color_discrete_sequence=PALETTE)

# 7 Timeline area chart (adaptive granularity)
valid_times = plot_df.dropna(subset=["Timestamp"]).copy()
if not valid_times.empty:
    valid_times["Period"] = valid_times.Timestamp.dt.strftime("%Y-%m")
    trend = valid_times.groupby("Period").size().reset_index(name="Stories").sort_values("Period")
    if trend.Period.nunique() <= 1:
        valid_times["Period"] = valid_times.Timestamp.dt.strftime("%m-%d %H:00")
        trend = valid_times.groupby("Period").size().reset_index(name="Stories").sort_values("Period")
    fig7 = px.area(trend, x="Period", y="Stories", markers=True, color_discrete_sequence=[TEAL]); fig7.update_traces(line_width=1.5, fillcolor="rgba(21,154,145,.15)")
else: fig7 = safe_empty("07 · Activity timeline")

# 8 Scatter: confidence vs story length, color emotion
fig8 = px.scatter(plot_df.dropna(subset=["Emotion Confidence","Story Word Count"]), x="Story Word Count", y="Emotion Confidence", color="Detected Emotion", hover_name="Title", color_discrete_sequence=PALETTE) if plot_df[["Emotion Confidence","Story Word Count"]].dropna().shape[0] else safe_empty("08 · Confidence and length")

# 9 Box plot: word counts by emotion
fig9 = px.box(plot_df.dropna(subset=["Story Word Count"]), x="Detected Emotion", y="Story Word Count", color="Detected Emotion", color_discrete_sequence=PALETTE) if plot_df["Story Word Count"].notna().any() else safe_empty("09 · Story length range")

# 10 Heatmap: weekday x hour story counts
heatdata = plot_df.dropna(subset=["Timestamp"]).copy()
if not heatdata.empty:
    heatdata["Weekday"] = heatdata.Timestamp.dt.day_name()
    heatdata["Hour"] = heatdata.Timestamp.dt.hour
    weekday_order=["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    pivot=heatdata.pivot_table(index="Weekday", columns="Hour", values="Story ID", aggfunc="count", fill_value=0).reindex(weekday_order, fill_value=0)
    fig10=go.Figure(data=go.Heatmap(z=pivot.values, x=[str(c) for c in pivot.columns], y=pivot.index, colorscale="Blues", hovertemplate="%{y}<br>Hour %{x}<br>Stories %{z}<extra></extra>"))
else: fig10=safe_empty("10 · Time activity heatmap")

# 11 Sunburst: emotion > language hierarchy
hier=plot_df.groupby(["Detected Emotion","Language"], dropna=False).size().reset_index(name="Stories")
fig11=px.sunburst(hier, path=["Detected Emotion","Language"], values="Stories", color="Stories", color_continuous_scale="Purples")

# 12 Weather temperature/confidence scatter (only applicable records)
weather=plot_df.dropna(subset=["Temperature (C)","Emotion Confidence"]).copy()
weather=weather[weather["City"].notna() & (weather["City"] != "Not recorded")]
fig12=px.scatter(weather, x="Temperature (C)", y="Emotion Confidence", color="Weather Condition", size="Story Word Count", hover_name="City", size_max=24, color_discrete_sequence=PALETTE) if not weather.empty else safe_empty("12 · Weather and confidence")

charts=[
    (fig1,"01 · Bubble: story profile"),(fig2,"02 · Donut: emotion share"),(fig3,"03 · Bar: emotion counts"),(fig4,"04 · Histogram: confidence"),
    (fig5,"05 · Treemap: language share"),(fig6,"06 · Stacked bar: mode by language"),(fig7,"07 · Area: activity trend"),(fig8,"08 · Scatter: confidence vs length"),
    (fig9,"09 · Box: word-count spread"),(fig10,"10 · Heatmap: weekday × hour"),(fig11,"11 · Sunburst: emotion / language"),(fig12,"12 · Scatter: weather context")]
# Four visual columns, three rows for a compact overview; no charts below this grid.
for row in range(3):
    cols=st.columns(4)
    for j in range(4):
        idx=row*4+j
        with cols[j]: st.plotly_chart(polish(charts[idx][0], charts[idx][1]), use_container_width=True, config={"displayModeBar":False}, key=f"chart_{idx+1}")
st.markdown(f"<div style='text-align:right;font-size:.58rem;color:#8994A6;margin-top:-4px'>StoryVerse Analytics · 12 chart executive view · {sheet}</div>", unsafe_allow_html=True)
