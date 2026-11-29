from __future__ import annotations

import sys
from pathlib import Path
from datetime import date
import re
import html
from urllib.parse import quote
from urllib.request import Request, urlopen
import json
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = ROOT / "data"
st.set_page_config(page_title="Atlas — Travel Intelligence", page_icon="✦", layout="wide", initial_sidebar_state="expanded")

# ----------------------------- data layer -----------------------------
@st.cache_data(show_spinner="Loading destination intelligence…")
def load_data():
    candidates = [
        DATA_DIR / "travel_attractions_enriched.csv",
        DATA_DIR / "travel_attractions_1500.csv",
        DATA_DIR / "travel_attractions_master.xlsx",
    ]
    for path in candidates:
        if not path.exists():
            continue
        try:
            if path.suffix.lower() == ".xlsx":
                try:
                    df = pd.read_excel(path, sheet_name="Attractions")
                except Exception:
                    df = pd.read_excel(path)
            else:
                df = pd.read_csv(path, low_memory=False)
            if not df.empty:
                return df, path.name
        except Exception as exc:
            st.warning(f"Could not read {path.name}: {exc}")
    return pd.DataFrame(), "No dataset found"

def numeric(df, col):
    if col not in df.columns:
        return pd.Series(np.nan, index=df.index, dtype="float64")
    return pd.to_numeric(df[col], errors="coerce")

def clean_text(s):
    return s.astype("string").str.strip().replace({"": pd.NA, "nan": pd.NA, "None": pd.NA})

def nice_label(value):
    return str(value).replace("_", " ").title()


def category_emoji(category):
    """Small visual cue for attraction types; falls back gracefully for unknown labels."""
    value = str(category or "").casefold().replace("_", " ").replace("-", " ")
    mapping = {
        "museum": "🏛️", "art museum": "🎨", "gallery": "🖼️", "church": "⛪",
        "cathedral": "⛪", "basilica": "⛪", "mosque": "🕌", "temple": "🛕",
        "synagogue": "🕍", "monastery": "⛪", "palace": "🏰", "castle": "🏰",
        "fort": "🏯", "tower": "🗼", "monument": "🗿", "memorial": "🕊️",
        "park": "🌳", "garden": "🌷", "nature": "🌿", "beach": "🏖️",
        "mountain": "⛰️", "lake": "🏞️", "waterfall": "💧", "zoo": "🦁",
        "aquarium": "🐠", "theatre": "🎭", "theater": "🎭", "opera": "🎼",
        "library": "📚", "university": "🎓", "stadium": "🏟️", "bridge": "🌉",
        "market": "🛍️", "restaurant": "🍽️", "historic": "🕰️", "archaeological": "🏺",
        "attraction": "📍", "transport": "🚉", "harbor": "⚓", "port": "⚓",
    }
    for key, emoji in mapping.items():
        if key in value:
            return emoji
    return "📍"


def weather_emoji(rain_probability=None, temperature=None):
    """Choose a friendly weather symbol from the available city-level forecast."""
    try:
        rain = float(rain_probability)
    except (TypeError, ValueError):
        rain = None
    try:
        temp = float(temperature)
    except (TypeError, ValueError):
        temp = None
    if rain is not None and rain >= 65:
        return "🌧️"
    if rain is not None and rain >= 30:
        return "🌦️"
    if temp is not None and temp >= 30:
        return "☀️"
    if temp is not None and temp <= 8:
        return "❄️"
    if rain is not None and rain < 20:
        return "🌤️"
    return "⛅"


@st.cache_data(ttl=86400, show_spinner=False)
def destination_thumbnail(city, country):
    """Fetch one destination thumbnail from Wikipedia; gracefully return None if unavailable."""
    candidates = [f"{city}, {country}", str(city)]
    for title in candidates:
        try:
            url = "https://en.wikipedia.org/api/rest_v1/page/summary/" + quote(title.replace(" ", "_"), safe="")
            request = Request(url, headers={"User-Agent": "AtlasTravelIntelligence/1.0 (student project)"})
            with urlopen(request, timeout=5) as response:
                payload = json.loads(response.read().decode("utf-8"))
            image_url = (payload.get("thumbnail") or {}).get("source")
            if image_url and image_url.startswith("https://"):
                return image_url
        except Exception:
            continue
    return None


def safe_external_link(url, label):
    url = str(url or "").strip()
    if url.startswith(("https://", "http://")):
        return f'<a href="{html.escape(url, quote=True)}" target="_blank" rel="noopener noreferrer">{html.escape(label)}</a>'
    return ""


df, source_name = load_data()
if df.empty:
    st.error("Dataset not found. Place travel_attractions_enriched.csv or travel_attractions_1500.csv inside the project's data/ folder.")
    st.stop()

# Standardized fields without mutating the source columns.
for col in ["country_en", "city_en", "name_en", "category"]:
    if col in df.columns:
        df[col] = clean_text(df[col])
if "latitude" in df.columns:
    df["latitude"] = numeric(df, "latitude")
if "longitude" in df.columns:
    df["longitude"] = numeric(df, "longitude")
for col in ["wikidata_pagerank", "sitelinks", "search_impressions_decile",
            "forecast_avg_max_temp_c", "forecast_avg_min_temp_c",
            "past_30d_avg_temp_c", "past_30d_precipitation_mm",
            "forecast_max_rain_probability_pct", "currency_inr_per_unit"]:
    if col in df.columns:
        df[col] = numeric(df, col)

# ----------------------------- theme + shell -----------------------------
if "theme_mode" not in st.session_state:
    st.session_state.theme_mode = "Light"
if "active_page" not in st.session_state:
    st.session_state.active_page = "Dashboard"
if "selected_trip_city" not in st.session_state:
    st.session_state.selected_trip_city = None
if "copilot_messages" not in st.session_state:
    st.session_state.copilot_messages = []

dark = st.session_state.theme_mode == "Dark"
if dark:
    bg, panel, panel2, text, muted, border, accent = "#0b1020", "#141d34", "#1a2743", "#edf3ff", "#9fb0d0", "#263756", "#8b5cf6"
    chart_template, palette = "plotly_dark", ["#ff784f", "#b05cff", "#28c5f5", "#27c99a", "#f6bd35", "#f06cae", "#8b9cf6"]
else:
    bg, panel, panel2, text, muted, border, accent = "#f4f7fc", "#ffffff", "#edf3fb", "#17243b", "#65748b", "#dce5f0", "#376ee6"
    chart_template, palette = "plotly_white", ["#376ee6", "#15a6a0", "#f28c45", "#8b5cf6", "#e65b83", "#e0ad32", "#4e9bd8"]

st.markdown(f"""
<style>
:root {{ color-scheme: {'dark' if dark else 'light'}; }}
.stApp {{ background:{bg}; color:{text}; }}
[data-testid="stHeader"] {{ background:transparent; }}
[data-testid="stSidebar"] {{ background:{panel}; border-right:1px solid {border}; }}
[data-testid="stSidebar"] * {{ color:{text}; }}
.block-container {{ max-width: 1600px; padding-top: 1.1rem; padding-bottom: 2.5rem; }}
h1,h2,h3,h4,p, label {{ color:{text}; }}
small,.muted,.stCaption {{ color:{muted} !important; }}
.hero {{
  background:linear-gradient(110deg,#ff7957 0%,#d65fae 52%,#8c55f6 100%);
  color:white; border-radius:20px; padding:22px 26px; margin-bottom:18px;
  box-shadow:0 12px 32px rgba(79,90,170,.18);
}}
.hero h1,.hero p {{ color:white !important; margin:0; }}
.hero p {{ opacity:.92; margin-top:5px; }}
.kpi {{
  background:{panel}; border:1px solid {border}; border-radius:15px;
  padding:15px 16px; min-height:95px; box-shadow:0 3px 12px rgba(20,40,80,.04);
}}
.kpi .k-label {{ color:{muted}; font-size:12px; font-weight:600; letter-spacing:.03em; }}
.kpi .k-value {{ color:{text}; font-size:27px; font-weight:750; margin-top:5px; }}
.kpi .k-note {{ color:{muted}; font-size:11px; margin-top:2px; }}
.panel {{
  background:{panel}; border:1px solid {border}; border-radius:16px;
  padding:14px 15px; margin-bottom:12px;
}}
.panel-title {{ font-size:12px; font-weight:750; letter-spacing:.06em; text-transform:uppercase; color:{muted}; margin-bottom:7px; }}
.trip-card {{
 background:{panel}; border:1px solid {border}; border-radius:18px; padding:18px;
 min-height:185px; box-shadow:0 5px 20px rgba(30,50,90,.05);
}}
.trip-eyebrow {{ color:{accent}; font-size:11px; text-transform:uppercase; letter-spacing:.1em; font-weight:800; }}
.trip-card h3 {{ margin:8px 0 6px 0; }}
.chat-bubble {{ background:{panel2}; border:1px solid {border}; padding:14px 16px; border-radius:16px; }}
.destination-shell {{ background:{panel}; border:1px solid {border}; border-radius:22px; overflow:hidden; margin:8px 0 20px 0; }}
.destination-copy {{ padding:24px 26px; }}
.destination-kicker {{ color:{accent}; font-size:11px; font-weight:800; letter-spacing:.13em; text-transform:uppercase; }}
.destination-title {{ color:{text}; font-size:34px; font-weight:800; line-height:1.08; margin:8px 0; }}
.destination-subtitle {{ color:{muted}; font-size:14px; line-height:1.6; }}
.destination-stat {{ background:{panel2}; border:1px solid {border}; border-radius:14px; padding:13px 15px; min-height:88px; }}
.destination-stat .label {{ color:{muted}; font-size:11px; font-weight:700; text-transform:uppercase; letter-spacing:.06em; }}
.destination-stat .value {{ color:{text}; font-size:24px; font-weight:800; margin-top:5px; }}
.place-card {{ background:{panel}; border:1px solid {border}; border-radius:16px; padding:19px; min-height:190px; margin-bottom:12px; }}
.place-card .place-category {{ color:{accent}; font-size:10px; font-weight:800; text-transform:uppercase; letter-spacing:.1em; }}
.place-card .place-name {{ color:{text}; font-size:19px; font-weight:750; margin:9px 0; }}
.place-card .place-description {{ color:{muted}; font-size:14px; line-height:1.65; }}
.place-links a {{ color:{accent}; font-size:12px; font-weight:700; text-decoration:none; margin-right:12px; }}
.season-card {{ background:{panel2}; border:1px solid {border}; border-radius:14px; padding:13px; min-height:116px; }}
.season-card .season-name {{ color:{text}; font-size:14px; font-weight:800; }}
.season-card .season-months {{ color:{accent}; font-size:12px; font-weight:700; margin:4px 0; }}
.season-card .season-note {{ color:{muted}; font-size:11px; line-height:1.45; }}
.finder-box {{ background:{panel}; border:1px solid {border}; border-radius:18px; padding:16px 18px 8px 18px; margin:6px 0 22px 0; }}
div.stButton > button {{ border-radius:12px; border:1px solid {border}; min-height:42px; }}
div[data-testid="stMetric"] {{ background:{panel}; border:1px solid {border}; border-radius:14px; padding:12px; }}
hr {{ border-color:{border}; }}
/* Theme-aware native controls, including Streamlit chat composer. */
.stTextInput input, .stTextArea textarea, .stSelectbox div[data-baseweb="select"] > div,
.stMultiSelect div[data-baseweb="select"] > div, [data-testid="stChatInput"] textarea,
[data-testid="stChatInput"] div {{ background:{panel2} !important; color:{text} !important; border-color:{border} !important; }}
.stTextInput input::placeholder, .stTextArea textarea::placeholder,
[data-testid="stChatInput"] textarea::placeholder {{ color:{muted} !important; opacity:1; }}
[data-testid="stChatInput"] {{ background:{panel} !important; border-color:{border} !important; }}
[data-testid="stChatInput"] button {{ background:{accent} !important; color:white !important; }}
[data-baseweb="popover"] *, [role="listbox"] * {{ color:{text} !important; }}
</style>
""", unsafe_allow_html=True)

def hero(title, subtitle, eyebrow="TRAVEL INTELLIGENCE"):
    st.markdown(f'<div class="hero"><div style="font-size:11px;font-weight:800;letter-spacing:.14em;opacity:.85">{eyebrow}</div><h1>{title}</h1><p>{subtitle}</p></div>', unsafe_allow_html=True)

def section_title(title, subtitle=None):
    st.markdown(f"### {title}")
    if subtitle:
        st.caption(subtitle)

def kpi(label, value, note=""):
    st.markdown(f'<div class="kpi"><div class="k-label">{label}</div><div class="k-value">{value}</div><div class="k-note">{note}</div></div>', unsafe_allow_html=True)

def explain_graph(message):
    st.markdown(f'<div style="color:{muted};font-size:13px;line-height:1.5;margin:2px 0 10px 0"><b style="color:{text}">How to read this:</b> {message}</div>', unsafe_allow_html=True)

def chart(fig, height=620):
    fig.update_layout(template=chart_template, title=dict(text=None, font=dict(size=1, color=bg)),
                      height=height, margin=dict(l=42,r=42,t=18,b=58),
                      paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                      font=dict(family="Inter, Arial", color=text, size=11),
                      legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0,
                                  font=dict(color=text, size=11)),
                      title_font=dict(color=text), xaxis=dict(tickfont=dict(color=text), title_font=dict(color=text)),
                      yaxis=dict(tickfont=dict(color=text), title_font=dict(color=text)))
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": True, "displaylogo": False})

def has(*cols):
    return all(c in df.columns for c in cols)

countries = sorted(df["country_en"].dropna().astype(str).unique()) if has("country_en") else []
categories = sorted(df["category"].dropna().astype(str).unique()) if has("category") else []
cities = sorted(df["city_en"].dropna().astype(str).unique()) if has("city_en") else []

with st.sidebar:
    st.markdown("## ✦ Atlas")
    st.caption("Your travel intelligence copilot")
    theme_choice = st.radio("Appearance", ["Light", "Dark"], horizontal=True,
                            index=0 if st.session_state.theme_mode == "Light" else 1,
                            key="theme_radio")
    if theme_choice != st.session_state.theme_mode:
        st.session_state.theme_mode = theme_choice
        st.rerun()
    st.markdown("---")
    pages = ["Dashboard", "Plan a trip", "AI Copilot", "Destination explorer", "Data & API health", "Project information"]
    current = st.radio("WORKSPACE", pages, index=pages.index(st.session_state.active_page), label_visibility="visible")
    if current != st.session_state.active_page:
        st.session_state.active_page = current
        st.rerun()
    st.markdown("---")
    st.caption(f"Data source: {source_name}")
    st.caption(f"{len(df):,} attraction records loaded")
    st.caption("Findings describe this curated dataset, not every attraction worldwide.")

page = st.session_state.active_page
if st.session_state.get("fusion_last_message"):
    st.success(st.session_state.pop("fusion_last_message"))

# Shared filters belong only to the analytical dashboard and destination explorer.
# The trip planner and AI Copilot intentionally have clean, focused interfaces.
selected_countries, selected_categories, quick_search = [], [], ""
if page in ["Dashboard", "Destination explorer"]:
    with st.container():
        f1, f2, f3 = st.columns([1.1,1.1,1.8])
        with f1:
            selected_countries = st.multiselect("Country filter", countries, key="global_country_filter", placeholder="All countries")
        with f2:
            selected_categories = st.multiselect("Category filter", categories, key="global_category_filter", placeholder="All categories")
        with f3:
            quick_search = st.text_input("Quick search", key="global_quick_search", placeholder="Attraction, city or country")
view = df.copy()
if selected_countries and "country_en" in view:
    view = view[view.country_en.isin(selected_countries)]
if selected_categories and "category" in view:
    view = view[view.category.isin(selected_categories)]
if quick_search:
    search_cols = [c for c in ["name_en","city_en","country_en","category"] if c in view]
    mask = pd.Series(False, index=view.index)
    for c in search_cols:
        mask |= view[c].astype("string").str.contains(re.escape(quick_search), case=False, na=False)
    view = view[mask]

def render_destination_api_results(city_name=None, country_name=None, country_wide=False):
    """Show API-derived travel information in the same visual card style as attractions."""
    latest = load_data()[0]
    if country_wide and country_name and "country_en" in latest:
        rows = latest[latest.country_en.astype("string").str.casefold().eq(str(country_name).casefold())].copy()
    else:
        rows = latest[latest.city_en.astype("string").str.casefold().eq(str(city_name).casefold())].copy()
        if country_name and "country_en" in rows:
            rows = rows[rows.country_en.astype("string").str.casefold().eq(str(country_name).casefold())]

    st.markdown("### Travel information")
    st.caption("Weather and attraction details are shown per place. Currency and public holidays are shown once for the destination country.")

    def valid(value):
        return value is not None and not pd.isna(value) and str(value).strip().casefold() not in ("", "nan", "none", "nat")

    def display_value(field, value, currency_code=None):
        if not valid(value):
            return "Not available"
        if field.endswith("_temp_c"):
            return f"{float(value):.1f} °C"
        if field.endswith("_probability_pct"):
            return f"{float(value):.0f}%"
        if field.endswith("_precipitation_mm"):
            return f"{float(value):.1f} mm"
        if field == "currency_inr_per_unit":
            return f"₹{float(value):,.4f} for 1 {currency_code or ''}".strip()
        if field == "inception_date":
            raw = str(value)
            match = re.search(r"[+-]?(\d{4})-(\d{2})-(\d{2})", raw)
            return f"{match.group(1)}-{match.group(2)}-{match.group(3)}" if match else raw
        return str(value)

    def card(title, eyebrow, items, links=None, icon="✨"):
        parts = [f'<div class="place-card"><div class="place-category">{html.escape(icon)} &nbsp; {html.escape(eyebrow)}</div>',
                 f'<div class="place-name">{html.escape(str(title))}</div>']
        for label, value in items:
            parts.append(f'<div style="font-size:14px;font-weight:750;margin-top:12px">{html.escape(str(label))}</div>')
            parts.append(f'<div class="place-description" style="margin-top:4px">{html.escape(str(value))}</div>')
        if links:
            parts.append('<div class="place-links" style="margin-top:12px">' + ' '.join(links) + '</div>')
        parts.append('</div>')
        st.markdown(''.join(parts), unsafe_allow_html=True)

    if rows.empty:
        st.info("No matching attractions are available in the Atlas catalogue.")
        return

    # Country-level information is presented once, in a balanced two-card row.
    country_row = rows.iloc[0]
    country_title = str(country_name or country_row.get("country_en") or "Destination")
    currency_code = country_row.get("currency_code")
    currency_items = [
        ("Currency", display_value("currency_code", currency_code)),
        ("Exchange rate", display_value("currency_inr_per_unit", country_row.get("currency_inr_per_unit"), currency_code)),
    ]
    holiday_items = [
        ("Public holidays this year", display_value("public_holidays_this_year", country_row.get("public_holidays_this_year"))),
        ("Next public holiday", display_value("next_public_holiday", country_row.get("next_public_holiday"))),
        ("Date", display_value("next_public_holiday_date", country_row.get("next_public_holiday_date"))),
    ]
    country_cols = st.columns(2, gap="medium")
    with country_cols[0]:
        card(country_title, "LOCAL CURRENCY", currency_items, icon="💱")
    with country_cols[1]:
        card(country_title, "PUBLIC HOLIDAYS", holiday_items, icon="🎉")

    # One visually prominent weather overview per city (not one repeated card
    # for every attraction). The values are shared city-level Open-Meteo data.
    weather_row = rows.iloc[0]
    city_label = city_name or weather_row.get("city_en") or "this city"
    st.markdown(f"#### {weather_emoji(weather_row.get('forecast_max_rain_probability_pct'), weather_row.get('forecast_avg_max_temp_c'))} Weather in {html.escape(str(city_label))}")
    st.caption("One shared city forecast and recent-weather summary, rather than repeated forecasts for every attraction.")
    weather_metrics = [
        ("🌡️", "Forecast high", "forecast_avg_max_temp_c", "Average daily high over the next 7 days"),
        ("🌡️", "Forecast low", "forecast_avg_min_temp_c", "Average daily low over the next 7 days"),
        ("🌧️", "Rain probability", "forecast_max_rain_probability_pct", "Highest daily rain probability in the forecast"),
        ("🌤️", "Recent temperature", "past_30d_avg_temp_c", "Average temperature over the past 30 days"),
        ("💧", "Recent rainfall", "past_30d_precipitation_mm", "Total precipitation over the past 30 days"),
    ]
    weather_cols = st.columns(3, gap="medium")
    for i, (icon, label, field, note) in enumerate(weather_metrics):
        value = weather_row.get(field)
        shown = display_value(field, value)
        with weather_cols[i % 3]:
            st.markdown(
                f'<div class="place-card" style="min-height:150px;margin-bottom:14px;padding:19px">'
                f'<div style="font-size:24px">{icon}</div>'
                f'<div class="place-category" style="margin-top:7px">{html.escape(label)}</div>'
                f'<div style="font-size:27px;font-weight:800;color:{text};margin:7px 0">{html.escape(shown if shown != "Not available" else "—")}</div>'
                f'<div class="place-description">{html.escape(note)}</div></div>',
                unsafe_allow_html=True
            )

    provider_specs = [
        ("ATTRACTION SUMMARY · WIKIPEDIA", [
            ("Summary", "wikipedia_summary"), ("Wikipedia title", "wikipedia_title")]),
        ("ATTRACTION FACTS · WIKIDATA", [
            ("Description", "wikidata_description"), ("Established", "inception_date"),
            ("Architect", "architect_wikidata_id"), ("Heritage designation", "heritage_designation_wikidata_id")]),
    ]
    for eyebrow, fields in provider_specs:
        st.markdown(f"#### {eyebrow.title()}")
        cols = st.columns(3, gap="medium")
        for i, (_, place) in enumerate(rows.iterrows()):
            name = str(place.get("name_en", "Attraction"))
            items = [(label, display_value(field, place.get(field), currency_code)) for label, field in fields]
            links = []
            if eyebrow.startswith("ATTRACTION SUMMARY") and valid(place.get("wikipedia_url")):
                url = str(place.get("wikipedia_url"))
                if url.startswith("https://"):
                    links.append(f'<a href="{html.escape(url, quote=True)}" target="_blank" rel="noopener">Read on Wikipedia ↗</a>')
            if eyebrow.startswith("ATTRACTION FACTS") and valid(place.get("official_website")):
                url = str(place.get("official_website"))
                if url.startswith(("https://", "http://")):
                    links.append(f'<a href="{html.escape(url, quote=True)}" target="_blank" rel="noopener">Official website ↗</a>')
            with cols[i % 3]:
                provider_icon = category_emoji(place.get("category"))
                card(name, f"{eyebrow} · {place.get('category', 'PLACE')}", items, links, icon=provider_icon)


def refresh_destination(city_name, country_name=None, rerun=True, country_wide=False):
    """Run incremental fusion for the chosen destination and reload the UI."""
    fusion_dir = ROOT / "Fusion"
    if str(fusion_dir) not in sys.path:
        sys.path.insert(0, str(fusion_dir))
    from api_enrichment import enrich_destination, enrich_country
    with st.spinner(f"Enriching {country_name if country_wide else city_name} with the available API sources and saving the fused data…"):
        if country_wide:
            updated, logs, count = enrich_country(country_name)
        else:
            updated, logs, count = enrich_destination(city_name, country_name)
    if count:
        st.cache_data.clear()
        # Invalidate the local RAG index so the next Copilot question rebuilds
        # embeddings from the newly fused CSV instead of answering from stale data.
        for index_file in [DATA_DIR / "faiss_attractions.index", DATA_DIR / "rag_documents.json"]:
            try:
                if index_file.exists(): index_file.unlink()
            except OSError:
                pass
        # Do not carry old dashboard filters (e.g. Austria / beach) into the refreshed view.
        st.session_state["global_country_filter"] = []
        st.session_state["global_category_filter"] = []
        st.session_state["global_quick_search"] = ""
        st.session_state["fusion_last_message"] = f"Updated {count} existing attraction records for {country_name if country_wide else city_name}. API results were saved to {ROOT / 'data' / 'travel_attractions_master.xlsx'} and the enriched CSV."
    else:
        st.session_state["fusion_last_message"] = f"No matching attraction records found for {city_name}; no rows were changed."
    if rerun:
        st.rerun()

# ----------------------------- dashboard -----------------------------
if page == "Dashboard":
    hero("Discover the world through data", "A richer view of places, patterns and travel context — powered by curated attraction data and five enrichment APIs.")
    st.markdown("#### Your dataset at a glance")
    total = len(view)
    country_count = view.country_en.nunique() if has("country_en") else 0
    city_count = view[["country_en","city_en"]].dropna().drop_duplicates().shape[0] if has("country_en","city_en") else 0
    category_count = view.category.nunique() if has("category") else 0
    mapped = int(view[["latitude","longitude"]].dropna().shape[0]) if has("latitude","longitude") else 0
    enriched_cols = [c for c in ["wikipedia_summary","wikidata_description","forecast_avg_max_temp_c","currency_inr_per_unit","next_public_holiday"] if c in view]
    coverage = (view[enriched_cols].notna().any(axis=1).mean()*100) if enriched_cols else 0
    kc = st.columns(6)
    values = [("ATTRACTIONS",f"{total:,}","records after filters"),("COUNTRIES",f"{country_count:,}","represented in sample"),("CITY PLACES",f"{city_count:,}","country–city pairs"),("CATEGORIES",f"{category_count:,}","classification groups"),("MAPPED",f"{mapped:,}",f"{mapped/total*100:.0f}% with coordinates" if total else ""),("ENRICHED",f"{coverage:.0f}%","at least one enrichment field")]
    for c,(a,b,d) in zip(kc,values):
        with c: kpi(a,b,d)

    section_title("Destination landscape", "Eight dataset-specific views. Use hover, zoom, legend selection and filters to investigate patterns.")
    # 1 Country-city treemap: hierarchical footprint.
    # Full-width chart layout
    if True:
        st.markdown('<div class="panel"><div class="panel-title">01 · Destination footprint — country → city → category</div>', unsafe_allow_html=True)
        explain_graph("Each rectangle is a group of places. Larger rectangles mean more attraction records. Click a country or city to zoom into its smaller groups.")
        # explain_graph("Each rectangle is a group of places. Larger rectangles mean more attraction records. Click a country or city to zoom into its smaller groups.")
        if has("country_en","city_en","category"):
            t = view.dropna(subset=["country_en","city_en","category"]).groupby(["country_en","city_en","category"]).size().reset_index(name="records")
            t = t.sort_values("records",ascending=False).head(500)
            fig = px.treemap(t,path=["country_en","city_en","category"],values="records",color="records",color_continuous_scale="Blues")
            chart(fig,620)
        else: st.info("Country, city and category fields are required for this view.")
        st.markdown("</div>",unsafe_allow_html=True)
    if True:
        st.markdown('<div class="panel"><div class="panel-title">02 · Category composition — hierarchical sunburst</div>', unsafe_allow_html=True)
        explain_graph("The centre shows countries and the outer rings show attraction categories. A wider slice means more records in that group. Hover to see the exact count.")
        if has("country_en","category"):
            t = view.dropna(subset=["country_en","category"]).groupby(["country_en","category"]).size().reset_index(name="records")
            fig = px.sunburst(t,path=["country_en","category"],values="records",color="records",color_continuous_scale="Tealgrn")
            chart(fig,620)
        else: st.info("Country and category fields are required.")
        st.markdown("</div>",unsafe_allow_html=True)

    # Full-width chart layout
    if True:
        st.markdown('<div class="panel"><div class="panel-title">03 · Country × category fingerprint</div>',unsafe_allow_html=True)
        explain_graph("Rows are countries and columns are attraction types. Darker squares mean more records for that country and category. This helps spot what each country is best represented for in this sample.")
        if has("country_en","category"):
            topc=view.country_en.value_counts().head(14).index
            topk=view.category.value_counts().head(12).index
            mat=pd.crosstab(view[view.country_en.isin(topc)&view.category.isin(topk)].country_en,
                            view[view.country_en.isin(topc)&view.category.isin(topk)].category)
            fig=px.imshow(mat,aspect="auto",color_continuous_scale="Blues",labels={"x":"Category","y":"Country","color":"Records"})
            chart(fig,620)
        else: st.info("Country and category fields are required.")
        st.markdown("</div>",unsafe_allow_html=True)
    if True:
        st.markdown('<div class="panel"><div class="panel-title">04 · Geographic distribution of represented places</div>',unsafe_allow_html=True)
        explain_graph("Each dot marks an attraction using its recorded latitude and longitude. Hover over a dot to see the place. Clusters of dots show where the dataset has more mapped records, not visitor crowds.")
        if has("latitude","longitude"):
            geo=view.dropna(subset=["latitude","longitude"]).copy()
            geo=geo[geo.latitude.between(-90,90)&geo.longitude.between(-180,180)]
            if len(geo)>3000: geo=geo.sample(3000,random_state=42)
            if not geo.empty:
                color_col="category" if "category" in geo else None
                hover=[c for c in ["city_en","country_en","category"] if c in geo]
                fig=px.scatter_geo(geo,lat="latitude",lon="longitude",color=color_col,hover_name="name_en" if "name_en" in geo else None,
                                   hover_data=hover,projection="natural earth",opacity=.82)
                fig.update_traces(marker=dict(size=7, line=dict(width=.35, color=panel)))
                fig.update_geos(bgcolor=panel, landcolor=panel2, oceancolor=bg, lakecolor=bg,
                                showland=True, showocean=True, showlakes=True,
                                showcountries=True, countrycolor=border,
                                showcoastlines=True, coastlinecolor=muted, showframe=False)
                fig.update_layout(legend=dict(font=dict(color=text, size=10), title=dict(font=dict(color=text))))
                chart(fig,640)
            else: st.info("No valid coordinates in the filtered data.")
        else: st.info("Coordinates are unavailable.")
        st.markdown("</div>",unsafe_allow_html=True)

    # Bubble metrics: choose real metadata proxies, never label them as visitor popularity.
    # Full-width chart layout
    if True:
        st.markdown('<div class="panel"><div class="panel-title">05 · City concentration bubbles</div>',unsafe_allow_html=True)
        explain_graph("Each bubble is a city. Bigger bubbles mean more attractions listed for that city in this dataset. Hover to see the city, country and record count.")
        if has("country_en","city_en"):
            g=view.dropna(subset=["country_en","city_en"]).groupby(["country_en","city_en"]).size().reset_index(name="attractions")
            g=g.sort_values("attractions",ascending=False).head(80)
            if not g.empty:
                fig=px.scatter(g,x="country_en",y="city_en",size="attractions",color="attractions",size_max=38,
                               hover_name="city_en",hover_data={"country_en":True,"attractions":True},
                               color_continuous_scale="Viridis")
                fig.update_layout(xaxis_title="Country",yaxis_title="City")
                chart(fig,620)
            else: st.info("No city groupings found.")
        else: st.info("Country and city fields are required.")
        st.markdown("</div>",unsafe_allow_html=True)
    if True:
        st.markdown('<div class="panel"><div class="panel-title">06 · Destination metadata landscape</div>',unsafe_allow_html=True)
        explain_graph("Each dot is an attraction. Its position compares two available Wikidata/search metadata measures; colour identifies its category. These are information signals, not tourist numbers or ratings.")
        metric_x = "wikidata_pagerank" if "wikidata_pagerank" in view else ("sitelinks" if "sitelinks" in view else None)
        metric_y = "sitelinks" if "sitelinks" in view and metric_x!="sitelinks" else ("search_impressions_decile" if "search_impressions_decile" in view and metric_x!="search_impressions_decile" else None)
        if metric_x and metric_y:
            b=view.copy()
            b[metric_x]=numeric(b,metric_x); b[metric_y]=numeric(b,metric_y)
            available_categories=sorted(b["category"].dropna().astype(str).unique()) if "category" in b else []
            category_focus=st.selectbox("Focus on an attraction category", ["All categories"]+available_categories,
                                        key="metadata_category_focus")
            if category_focus != "All categories" and "category" in b:
                b=b[b["category"].astype(str)==category_focus]
            st.caption("You can also click a category in the chart legend to isolate it; double-click the legend to restore all categories.")
            b=b.dropna(subset=[metric_x,metric_y])
            excluded_extreme=0
            # Preserve the original workbook, but exclude extreme PageRank outliers
            # from this chart's plotting view so the main cluster remains readable.
            if metric_x=="wikidata_pagerank" and len(b)>=20:
                upper_limit=float(b[metric_x].quantile(0.99))
                before=len(b)
                b=b[b[metric_x] <= upper_limit].copy()
                excluded_extreme=before-len(b)
                st.caption(f"{excluded_extreme} extreme PageRank record(s) above the 99th percentile are omitted from this chart only. The source Excel/CSV remains unchanged.")
            if "name_en" in b and len(b)>500: b=b.nlargest(500,metric_x)
            if not b.empty:
                size_col="sitelinks" if "sitelinks" in b and "sitelinks" not in [metric_x,metric_y] else None
                fig=px.scatter(b,x=metric_x,y=metric_y,color="category" if "category" in b else None,
                               size=size_col,hover_name="name_en" if "name_en" in b else None,
                               hover_data=[c for c in ["city_en","country_en"] if c in b],opacity=.82)
                fig.update_layout(legend=dict(itemclick="toggleothers",itemdoubleclick="toggle"))
                chart(fig,620)
            else: st.info("No usable numerical metadata for the selected sample.")
        else:
            st.info("This view needs at least two of PageRank, sitelinks and search-impression decile. It will appear when those fields are present.")
        st.markdown("</div>",unsafe_allow_html=True)

    # Full-width chart layout
    if True:
        st.markdown('<div class="panel"><div class="panel-title">07 · Metadata profile by attraction category</div>',unsafe_allow_html=True)
        explain_graph("Each line represents a category across several metadata measures. The measures are scaled to the same 0–1 range so their patterns can be compared; use the note below before interpreting values.")
        possible=[c for c in ["wikidata_pagerank","sitelinks","search_impressions_decile"] if c in view and numeric(view,c).notna().sum()>3]
        if len(possible)>=2 and "category" in view:
            g=view.groupby("category")[possible].mean(numeric_only=True).head(12).reset_index()
            # Normalize each metric to compare shape, not unlike units.
            for col in possible:
                lo,hi=g[col].min(),g[col].max()
                g[col+"_scaled"]=(g[col]-lo)/(hi-lo) if hi>lo else 0
            scaled=[c+"_scaled" for c in possible]
            fig=px.parallel_coordinates(g,dimensions=scaled,color=scaled[0],labels={c+"_scaled":nice_label(c) for c in possible},color_continuous_scale="Tealrose")
            chart(fig,620)
            st.caption("Each metric is min–max scaled within the displayed category averages; this compares profiles, not raw units.")
        else: st.info("At least two varying numerical metadata fields and category are needed.")
        st.markdown("</div>",unsafe_allow_html=True)
    if True:
        st.markdown('<div class="panel"><div class="panel-title">08 · Forecast climate explorer — temperature × rain probability</div>',unsafe_allow_html=True)
        explain_graph("Each dot is a destination record. Left to right means cooler to warmer forecast maximum temperature; bottom to top means lower to higher chance of rain. Use the summary figures and hover details to compare places.")
        wx_x="forecast_avg_max_temp_c" if "forecast_avg_max_temp_c" in view else None
        wx_y="forecast_max_rain_probability_pct" if "forecast_max_rain_probability_pct" in view else None
        if wx_x and wx_y:
            w=view.copy()
            w[wx_x]=numeric(w,wx_x); w[wx_y]=numeric(w,wx_y)
            w=w.dropna(subset=[wx_x,wx_y])
            w=w[w[wx_x].between(-50,60) & w[wx_y].between(0,100)]
            if not w.empty:
                temp_min=float(np.floor(w[wx_x].min()))
                temp_max=float(np.ceil(w[wx_x].max()))
                if temp_min == temp_max:
                    temp_min -= 1
                    temp_max += 1
                st.markdown("**Explore the forecast range**")
                tf,rf=st.columns(2)
                with tf:
                    chosen_temp=st.slider("Maximum temperature range (°C)",min_value=temp_min,max_value=temp_max,
                                          value=(temp_min,temp_max),step=1.0,key="climate_temp_range")
                with rf:
                    chosen_rain=st.slider("Rain probability range (%)",min_value=0,max_value=100,
                                          value=(0,100),step=5,key="climate_rain_range")
                w=w[w[wx_x].between(chosen_temp[0],chosen_temp[1]) & w[wx_y].between(chosen_rain[0],chosen_rain[1])]
            if not w.empty:
                w["place_label"]=w["name_en"] if "name_en" in w else w.index.astype(str)
                hover_cols=[c for c in ["city_en","country_en","forecast_avg_min_temp_c","past_30d_avg_temp_c","forecast_max_rain_probability_pct"] if c in w]
                fig=px.scatter(w,x=wx_x,y=wx_y,color=wx_x,color_continuous_scale="Turbo",
                               size="sitelinks" if "sitelinks" in w and numeric(w,"sitelinks").notna().any() else None,
                               hover_name="place_label",hover_data=hover_cols,opacity=.78)
                fig.update_traces(marker=dict(line=dict(width=.4,color=panel)))
                fig.update_layout(showlegend=False,
                    xaxis_title="Forecast average maximum temperature (°C)",
                    yaxis_title="Forecast maximum rain probability (%)",
                    xaxis=dict(range=[min(-5,float(w[wx_x].min())-2),max(35,float(w[wx_x].max())+2)],dtick=5,gridcolor=border,zerolinecolor=border),
                    yaxis=dict(range=[0,100],dtick=10,gridcolor=border,zerolinecolor=border),
                    coloraxis_colorbar=dict(title="Max temp °C",tickfont=dict(color=text),title_font=dict(color=text)))
                q1,q2,q3,q4=st.columns(4)
                with q1: kpi("DESTINATIONS PLOTTED",f"{len(w):,}","valid temperature + rain values")
                with q2: kpi("COOLEST FORECAST",f"{w[wx_x].min():.1f}°C","lowest maximum-temperature average")
                with q3: kpi("WARMEST FORECAST",f"{w[wx_x].max():.1f}°C","highest maximum-temperature average")
                with q4: kpi("MEDIAN RAIN CHANCE",f"{w[wx_y].median():.0f}%","across plotted records")
                chart(fig,680)
                st.caption("This is a short-range forecast snapshot, not a long-term climate or seasonal suitability score. Hover a dot for its attraction, city and country. Rain probability is restricted to the valid 0–100% range.")
            else: st.info("No records have valid forecast maximum temperature and rain probability together.")
        else: st.info("This view appears after Open-Meteo enrichment populates forecast temperature and rain probability.")
        st.markdown("</div>",unsafe_allow_html=True)

    # Compact paired layout for the two distribution charts.
    left_chart, right_chart = st.columns(2, gap="large")
    with left_chart:
        st.markdown('<div class="panel"><div class="panel-title">09 · PageRank distribution by attraction category</div>',unsafe_allow_html=True)
        explain_graph("Compare the typical PageRank range across the most represented attraction categories. The centre line is the median; the box shows the middle half of records. PageRank is a Wikidata graph signal, not a tourist popularity score.")
        if "wikidata_pagerank" in view and "category" in view:
            box=view.copy()
            box["wikidata_pagerank"]=numeric(box,"wikidata_pagerank")
            box=box.dropna(subset=["wikidata_pagerank","category"])
            topcats=box.category.value_counts().head(10).index
            box=box[box.category.isin(topcats)]
            if not box.empty:
                fig=px.box(box,x="category",y="wikidata_pagerank",color="category",points=False)
                fig.update_layout(showlegend=False,xaxis_title="Attraction category",yaxis_title="Wikidata PageRank")
                chart(fig,430)
                st.caption("PageRank values remain in the source data; this chart compares category distributions.")
            else: st.info("No PageRank observations in this view.")
        else: st.info("Requires Wikidata PageRank and category fields.")
        st.markdown("</div>",unsafe_allow_html=True)

    with right_chart:
        st.markdown('<div class="panel"><div class="panel-title">10 · Sitelink spread by attraction category</div>',unsafe_allow_html=True)
        explain_graph("Compare how many Wikimedia language links attractions have in each category. Wider parts of a violin show where more records are concentrated.")
        if "sitelinks" in view and "category" in view:
            vio=view.copy()
            vio["sitelinks"]=numeric(vio,"sitelinks")
            vio=vio.dropna(subset=["sitelinks","category"])
            topcats=vio.category.value_counts().head(10).index
            vio=vio[vio.category.isin(topcats)]
            if not vio.empty:
                fig=px.violin(vio,x="category",y="sitelinks",color="category",box=True,points=False)
                fig.update_layout(showlegend=False,xaxis_title="Attraction category",yaxis_title="Wikimedia sitelinks")
                chart(fig,430)
                st.caption("Sitelinks reflect linked Wikimedia pages, not tourist arrivals.")
            else: st.info("No sitelink observations in this view.")
        else: st.info("Requires sitelinks and category fields.")
        st.markdown("</div>",unsafe_allow_html=True)

    st.markdown('<div class="panel"><div class="panel-title">Analyst notes · how to interpret this sample</div>',unsafe_allow_html=True)
    notes=[]
    if has("country_en") and not view.empty:
        top=view.country_en.value_counts()
        notes.append(f"Most represented country: **{top.index[0]}** ({top.iloc[0]:,} records in the current view).")
    if has("category") and not view.empty:
        topcat=view.category.value_counts()
        notes.append(f"Largest category: **{topcat.index[0]}** ({topcat.iloc[0]:,} records).")
    if has("latitude","longitude"):
        notes.append(f"Coordinates available for **{mapped:,}** records in the current view.")
    notes.append("Wikidata PageRank, sitelinks and search-impression decile are metadata signals — they are not visitor counts.")
    for n in notes: st.markdown(f"- {n}")
    st.markdown("</div>",unsafe_allow_html=True)

# ----------------------------- trip planner -----------------------------
elif page == "Plan a trip":
    hero(
        "Your next chapter starts here",
        "Find a destination, discover its highlights and use Atlas to turn inspiration into a travel plan.",
        "ATLAS TRIP STUDIO"
    )

    # Build destination suggestions from actual city/country pairs in the loaded sample.
    if has("city_en", "country_en"):
        city_counts = (
            df.dropna(subset=["city_en", "country_en"])
              .groupby(["city_en", "country_en"])
              .size().reset_index(name="places")
              .sort_values("places", ascending=False)
              .reset_index(drop=True)
        )
    else:
        city_counts = pd.DataFrame(columns=["city_en", "country_en", "places"])

    # A selected destination becomes its own focused view. Inspiration and filters
    # are hidden until the user chooses "Back to inspiration".
    selected_city = st.session_state.get("selected_trip_city")
    selected_country = st.session_state.get("selected_trip_country")

    if not selected_city:
        st.markdown(
            f'<div class="finder-box"><div class="destination-kicker">FIND YOUR DESTINATION</div>'
            f'<div style="color:{text};font-size:19px;font-weight:750;margin:5px 0 2px 0">Choose a place to begin exploring</div>'
            f'<div style="color:{muted};font-size:13px;margin-bottom:10px">Use these filters if you already have a destination in mind, or pick one of the curated ideas below.</div></div>',
            unsafe_allow_html=True
        )
        p1, p2, p3 = st.columns([1, 1, 1.35])
        with p1:
            trip_country = st.selectbox("Country", ["Any country"] + countries, key="trip_country")
        scoped = df.copy()
        if trip_country != "Any country" and "country_en" in scoped:
            scoped = scoped[scoped.country_en == trip_country]
        trip_cities = sorted(scoped.city_en.dropna().astype(str).unique()) if "city_en" in scoped else []
        with p2:
            trip_city = st.selectbox("City / destination", ["Choose a city"] + trip_cities, key="trip_city")
        with p3:
            trip_interest = st.selectbox(
                "Travel interest",
                ["Any experience"] + categories,
                key="trip_interest"
            )

        if trip_city != "Choose a city":
            scoped = scoped[scoped.city_en == trip_city]
        if trip_interest != "Any experience" and "category" in scoped:
            scoped = scoped[scoped.category == trip_interest]

        if trip_city != "Choose a city":
            st.caption(f"{len(scoped):,} matching attraction records in this dataset.")
            if st.button("Open destination guide →", type="primary", use_container_width=True):
                st.session_state.selected_trip_city = trip_city
                st.session_state.selected_trip_country = trip_country if trip_country != "Any country" else (
                    str(scoped.country_en.dropna().iloc[0]) if "country_en" in scoped and not scoped.country_en.dropna().empty else None
                )
                st.rerun()

        section_title(
            "A little inspiration",
            "A few places represented in your dataset. Choose one to open its dedicated destination experience."
        )

        # Put Paris and Prague first when present, then add the strongest represented city pairs.
        preferred_names = ["paris", "prague", "london", "rome", "barcelona", "new york"]
        chosen_rows = []
        used = set()
        for name in preferred_names:
            match = city_counts[city_counts.city_en.astype(str).str.casefold().eq(name)]
            if not match.empty:
                row = match.iloc[0]
                key = (str(row.city_en), str(row.country_en))
                if key not in used:
                    chosen_rows.append(row)
                    used.add(key)
        for _, row in city_counts.iterrows():
            if len(chosen_rows) >= 6:
                break
            key = (str(row.city_en), str(row.country_en))
            if key not in used:
                chosen_rows.append(row)
                used.add(key)
        suggestions = pd.DataFrame(chosen_rows[:6])

        if not suggestions.empty:
            cols = st.columns(3, gap="large")
            for i, row in suggestions.reset_index(drop=True).iterrows():
                city_name = str(row.city_en)
                country_name = str(row.country_en)
                count = int(row.places)
                if city_name.casefold() == "paris":
                    tagline = "The city of love, art and iconic landmarks."
                elif city_name.casefold() == "prague":
                    tagline = "A storybook setting of historic streets and architecture."
                else:
                    tagline = "Discover the landmarks and experiences represented in our destination sample."
                with cols[i % 3]:
                    st.markdown(
                        f'<div class="trip-card"><div class="trip-eyebrow">ATLAS DESTINATION PICK · {count} PLACES</div>'
                        f'<h3>Plan your trip to {html.escape(city_name)}</h3>'
                        f'<div style="color:{muted};font-size:13px">{html.escape(country_name)}</div>'
                        f'<p style="color:{muted};font-size:13px;line-height:1.5">{html.escape(tagline)}</p></div>',
                        unsafe_allow_html=True
                    )
                    if st.button(f"Explore {city_name} →", key=f"trip_open_{i}", use_container_width=True):
                        st.session_state.selected_trip_city = city_name
                        st.session_state.selected_trip_country = country_name
                        st.rerun()
        else:
            st.info("No city/country suggestions are available. Check that the dataset contains city_en and country_en fields.")

    else:
        chosen = str(selected_city)
        chosen_country = str(selected_country) if selected_country else None
        city_rows = df[df.city_en.astype("string").str.casefold() == chosen.casefold()].copy() if "city_en" in df else df.iloc[0:0].copy()
        if chosen_country and "country_en" in city_rows:
            city_rows = city_rows[city_rows.country_en.astype(str) == chosen_country]

        st.markdown("### Dataset response")
        st.caption(f"These {len(city_rows):,} attraction records are matched from the existing 1,500-place catalogue. No new attractions are discovered or added.")

        # Keep a clear route back without leaving the Plan a trip workspace.
        back_col, spacer_col = st.columns([1, 4])
        with back_col:
            if st.button("← Back to inspiration", use_container_width=True):
                st.session_state.selected_trip_city = None
                st.session_state.selected_trip_country = None
                st.rerun()
        # Enrich once when this destination is opened. The session key prevents
        # reruns and page navigation from repeatedly calling the same providers.
        destination_key = f"{chosen.casefold()}|{(chosen_country or '').casefold()}"
        if st.session_state.get("auto_enriched_destination") != destination_key:
            st.session_state["auto_enriched_destination"] = destination_key
            with st.status(f"Refreshing destination information for {chosen}…", expanded=True) as status_box:
                try:
                    refresh_destination(chosen, chosen_country, rerun=False)
                    status_box.update(label=f"Destination information ready for {chosen}", state="complete", expanded=False)
                except Exception as exc:
                    st.session_state["auto_enrichment_error"] = str(exc)
                    status_box.update(label="Some live information could not be refreshed", state="error", expanded=True)
        if st.session_state.get("auto_enrichment_error"):
            st.warning(
                "Some live sources could not be refreshed. Previously saved information has been kept. "
                + str(st.session_state.pop("auto_enrichment_error"))
            )
        render_destination_api_results(chosen, chosen_country)

        country_label = chosen_country or (
            ", ".join(city_rows.country_en.dropna().astype(str).unique()[:2])
            if "country_en" in city_rows else "Destination"
        )
        attractions_count = len(city_rows)
        image_url = destination_thumbnail(chosen, country_label) if country_label else destination_thumbnail(chosen, "")
        if not image_url and "image_url" in city_rows:
            candidate_images = city_rows.image_url.dropna().astype(str)
            if not candidate_images.empty and candidate_images.iloc[0].startswith("https://"):
                image_url = candidate_images.iloc[0]

        # Destination cover: real city thumbnail when Wikipedia provides one, otherwise a designed text-led panel.
        cover_left, cover_right = st.columns([1.35, 1], gap="large")
        with cover_left:
            st.markdown(
                f'<div class="destination-shell"><div class="destination-copy">'
                f'<div class="destination-kicker">YOUR DESTINATION GUIDE</div>'
                f'<div class="destination-title">{html.escape(chosen)}</div>'
                f'<div class="destination-subtitle">{html.escape(country_label)} · A destination picked from the Atlas attraction catalogue.</div>'
                f'<div style="height:12px"></div>'
                f'<div class="destination-subtitle">Explore the places in our dataset, review the travel context available for this city and ask Atlas to shape a practical itinerary.</div>'
                f'</div></div>',
                unsafe_allow_html=True
            )
        with cover_right:
            if image_url:
                st.image(image_url, use_container_width=True)
                st.caption(f"Destination image: Wikipedia page thumbnail for {chosen}.")
            else:
                st.markdown(
                    f'<div class="destination-shell" style="min-height:190px;background:linear-gradient(135deg,{accent},{panel2});'
                    f'display:flex;align-items:center;justify-content:center"><div style="text-align:center;padding:28px">'
                    f'<div style="font-size:48px">✦</div><div style="color:white;font-size:22px;font-weight:800">{html.escape(chosen)}</div>'
                    f'<div style="color:white;opacity:.85;font-size:13px">{html.escape(country_label)}</div></div></div>',
                    unsafe_allow_html=True
                )

        # Quick destination facts.
        stat_cols = st.columns(3)
        with stat_cols[0]:
            st.markdown(f'<div class="destination-stat"><div class="label">Attractions in sample</div><div class="value">{attractions_count:,}</div></div>', unsafe_allow_html=True)
        with stat_cols[1]:
            category_count = city_rows.category.nunique() if "category" in city_rows else 0
            st.markdown(f'<div class="destination-stat"><div class="label">Experience types</div><div class="value">{category_count:,}</div></div>', unsafe_allow_html=True)
        with stat_cols[2]:
            coord_count = int(city_rows[["latitude", "longitude"]].dropna().shape[0]) if has("latitude", "longitude") else 0
            st.markdown(f'<div class="destination-stat"><div class="label">Mapped places</div><div class="value">{coord_count:,}</div></div>', unsafe_allow_html=True)

        if city_rows.empty:
            st.warning("No attraction records were found for this city/country combination.")
        else:
            st.markdown("### Places worth exploring")
            st.caption("These places come from the project dataset. Open a source link for more detail where one is available.")
            display_rows = city_rows.head(12)
            place_cols = st.columns(3, gap="medium")
            for idx, (_, place) in enumerate(display_rows.iterrows()):
                place_name = str(place.get("name_en", "Unnamed attraction"))
                category = str(place.get("category", "Attraction"))
                summary = place.get("wikipedia_summary")
                if pd.isna(summary) or not str(summary).strip() or str(summary).casefold() == "none":
                    summary = place.get("wikidata_description")
                if pd.isna(summary) or not str(summary).strip() or str(summary).casefold() == "none":
                    summary = "A place listed in the Atlas destination dataset. Open an available source link to learn more."
                summary = str(summary)
                if len(summary) > 185:
                    summary = summary[:182].rsplit(" ", 1)[0] + "…"
                links = []
                wiki_link = safe_external_link(place.get("wikipedia_url"), "Wikipedia ↗")
                official_link = safe_external_link(place.get("official_website"), "Official site ↗")
                if wiki_link: links.append(wiki_link)
                if official_link: links.append(official_link)
                links_html = " ".join(links) if links else f'<span style="color:{muted};font-size:11px">No external link in dataset</span>'
                with place_cols[idx % 3]:
                    st.markdown(
                        f'<div class="place-card"><div class="place-category">{category_emoji(category)} &nbsp; {html.escape(category.replace("-", " "))}</div>'
                        f'<div class="place-name">{html.escape(place_name)}</div>'
                        f'<div class="place-description">{html.escape(summary)}</div>'
                        f'<div class="place-links" style="margin-top:12px">{links_html}</div></div>',
                        unsafe_allow_html=True
                    )
            if len(city_rows) > 12:
                with st.expander(f"View all {len(city_rows)} attractions in {chosen}"):
                    remaining = city_rows.iloc[12:]
                    for _, place in remaining.iterrows():
                        st.markdown(f"**{place.get('name_en', 'Attraction')}** · {place.get('category', 'Attraction')}")
                        desc = place.get("wikipedia_summary")
                        if pd.isna(desc) or not str(desc).strip():
                            desc = place.get("wikidata_description")
                        if pd.notna(desc) and str(desc).strip():
                            st.caption(str(desc))
                        st.divider()

        st.markdown("### Weather snapshot")
        st.caption("A summary of the weather fields currently stored for this destination. These are not long-term climate averages.")
        def city_mean(col):
            if col not in city_rows:
                return None
            vals = pd.to_numeric(city_rows[col], errors="coerce").dropna()
            return float(vals.mean()) if not vals.empty else None

        max_temp = city_mean("forecast_avg_max_temp_c")
        min_temp = city_mean("forecast_avg_min_temp_c")
        recent_temp = city_mean("past_30d_avg_temp_c")
        rain_prob = city_mean("forecast_max_rain_probability_pct")
        recent_rain = city_mean("past_30d_precipitation_mm")
        weather_values = [
            ("Forecast high", f"{max_temp:.1f}°C" if max_temp is not None else "Not available", "Average maximum temperature"),
            ("Forecast low", f"{min_temp:.1f}°C" if min_temp is not None else "Not available", "Average minimum temperature"),
            ("Rain probability", f"{rain_prob:.0f}%" if rain_prob is not None else "Not available", "Forecast maximum probability"),
            ("Recent temperature", f"{recent_temp:.1f}°C" if recent_temp is not None else "Not available", "Past 30-day average field"),
        ]
        weather_cols = st.columns(4)
        for col, (label, value, note) in zip(weather_cols, weather_values):
            with col:
                st.markdown(
                    f'<div class="destination-stat"><div class="label">{label}</div><div class="value" style="font-size:21px">{value}</div>'
                    f'<div style="color:{muted};font-size:11px;margin-top:4px">{note}</div></div>',
                    unsafe_allow_html=True
                )
        if recent_rain is not None:
            st.caption(f"Recorded past-30-day precipitation summary: {recent_rain:.1f} mm.")
        holiday_names = []
        if "next_public_holiday" in city_rows:
            for _, row in city_rows[["next_public_holiday"] + (["next_public_holiday_date"] if "next_public_holiday_date" in city_rows else [])].dropna(subset=["next_public_holiday"]).drop_duplicates().head(3).iterrows():
                name = str(row["next_public_holiday"])
                date_value = str(row.get("next_public_holiday_date", "") or "")
                holiday_names.append(f"{name} ({date_value})" if date_value and date_value.casefold() != "nan" else name)
        if holiday_names:
            st.markdown(
                f'<div class="finder-box"><div class="destination-kicker">PUBLIC HOLIDAY DATA</div>'
                f'<div style="color:{text};font-size:15px;font-weight:750;margin-top:5px">Available holiday information</div>'
                f'<div style="color:{muted};font-size:13px;margin-top:6px">{html.escape(" · ".join(holiday_names))}</div></div>',
                unsafe_allow_html=True
            )
        else:
            st.caption("No public-holiday information is currently available for this destination in the enrichment file.")

        st.markdown("### When should you consider visiting?")
        if "latitude" in city_rows and city_rows.latitude.notna().any():
            mean_lat = float(city_rows.latitude.dropna().mean())
            if mean_lat > 10:
                season_data = [
                    ("Spring", "March – May", "Milder shoulder-season period to investigate."),
                    ("Summer", "June – August", "Often warmer; check heat, crowds and local events."),
                    ("Autumn", "September – November", "Another useful shoulder-season period to investigate."),
                    ("Winter", "December – February", "Often cooler; check daylight and local conditions.")
                ]
                season_intro = "This destination is in the Northern Hemisphere. These are broad seasonal patterns, not a measured recommendation for this city."
            elif mean_lat < -10:
                season_data = [
                    ("Spring", "September – November", "Milder shoulder-season period to investigate."),
                    ("Summer", "December – February", "Often warmer; check heat, crowds and local events."),
                    ("Autumn", "March – May", "Another useful shoulder-season period to investigate."),
                    ("Winter", "June – August", "Often cooler; check daylight and local conditions.")
                ]
                season_intro = "This destination is in the Southern Hemisphere, where seasons are opposite to the Northern Hemisphere."
            else:
                season_data = [
                    ("Dry period", "Destination-specific", "Check local rainfall patterns and regional guidance."),
                    ("Wet period", "Destination-specific", "Rainfall can affect outdoor activities and transport.")
                ]
                season_intro = "This destination is near the tropics. Wet and dry periods may be more useful than four temperate seasons."
            st.markdown(
                f'<div class="finder-box"><div style="color:{text};font-size:14px;font-weight:700">{html.escape(season_intro)}</div>'
                f'<div style="color:{muted};font-size:12px;margin-top:5px">Use this as a starting point for research; it is not calculated from multi-year climate data.</div></div>',
                unsafe_allow_html=True
            )
            season_cols = st.columns(len(season_data))
            for col, (season, months, note) in zip(season_cols, season_data):
                with col:
                    st.markdown(
                        f'<div class="season-card"><div class="season-name">{season}</div>'
                        f'<div class="season-months">{months}</div><div class="season-note">{note}</div></div>',
                        unsafe_allow_html=True
                    )
        else:
            st.info("Seasonal orientation is unavailable because this destination has no usable latitude in the current dataset.")

        st.markdown("")
        if st.button("✦ Ask Atlas to plan this trip", type="primary", use_container_width=True):
            st.session_state.copilot_prompt = (
                f"Create a practical travel itinerary for {chosen}, {country_label}. "
                "Use the attractions in my dataset, explain the available weather and holiday context, "
                "and clearly identify anything that needs current verification."
            )
            st.session_state.active_page = "AI Copilot"
            st.rerun()

# ----------------------------- AI copilot -----------------------------
elif page == "AI Copilot":
    hero("Meet Atlas, your travel copilot", "Ask questions, explore destinations and turn attraction data into a practical travel starting point.", "YOUR AI TRAVEL COMPANION")
    st.markdown("<div style='text-align:center;padding:18px 8px 10px'><div style='font-size:48px'>✦</div><h2 style='margin:0'>Where would you like your next story to begin?</h2><p style='color:#7c8da8'>I can explore the dataset with you, compare places and help shape an itinerary.</p></div>",unsafe_allow_html=True)
    prompts=[
        ("Paris, the city of love","Build a short Paris discovery plan and list dataset-backed attractions."),
        ("Culture & architecture","Find destinations with strong representation of museums, churches, monuments or buildings."),
        ("A weather-aware getaway","Which destinations have the available weather enrichment, and what does it say?"),
        ("Compare two destinations","Help me compare two cities using attraction coverage and available metadata.")
    ]
    st.markdown("#### Try a starting point")
    pc=st.columns(2)
    for i,(label,prompt) in enumerate(prompts):
        with pc[i%2]:
            if st.button(f"✧  {label}  →",key=f"prompt_{i}",use_container_width=True):
                st.session_state.copilot_prompt=prompt
    for msg in st.session_state.copilot_messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    initial=st.session_state.pop("copilot_prompt","")
    question=st.chat_input("Ask Atlas about a destination, itinerary or travel insight…")
    if initial and not question:
        question=initial

    if question:
        # All exact catalogue queries are answered from this dataframe. The
        # LLM is reserved for open-ended explanations and itinerary planning.
        q=question.strip()
        q_lower=q.casefold()
        data=df.copy()
        for col in ("city_en","country_en","category","name_en"):
            if col in data.columns:
                data[col]=data[col].astype("string").str.strip()

        category_aliases={
            "museum":["museum","museums"], "theatre":["theatre","theatres","theater","theaters"],
            "church":["church","churches"], "temple":["temple","temples"],
            "monument":["monument","monuments"], "park":["park","parks"],
            "bridge":["bridge","bridges"], "library":["library","libraries"],
            "palace":["palace","palaces"], "castle":["castle","castles"],
            "cathedral":["cathedral","cathedrals"], "mosque":["mosque","mosques"],
            "synagogue":["synagogue","synagogues"], "garden":["garden","gardens"],
            "statue":["statue","statues"], "building":["building","buildings"],
        }
        category=None
        available_categories=set(data["category"].dropna().astype(str).str.strip().str.casefold()) if "category" in data else set()
        for key, aliases in category_aliases.items():
            if key in available_categories and any(re.search(r"(?<!\w)"+re.escape(a)+r"(?!\w)",q_lower) for a in aliases):
                category=key
                break
        if category is None and "category" in data:
            # Support exact multiword category labels from the actual dataset.
            for value in sorted(available_categories,key=len,reverse=True):
                phrase=value.replace("-"," ").replace("_"," ")
                if phrase and re.search(r"(?<!\w)"+re.escape(phrase)+r"(?!\w)",q_lower):
                    category=value
                    break

        def mentioned_after_preposition(column):
            if column not in data:
                return None
            vals=sorted(data[column].dropna().astype(str).str.strip().unique(),key=len,reverse=True)
            for val in vals:
                if re.search(r"\b(?:in|at|near|around|within|from)\s+"+re.escape(val)+r"\b",q,re.IGNORECASE):
                    return val
            return None

        # Only accept a city/country when it is introduced as a location.
        # This prevents a name such as "Luxembourg Museum" being read as
        # the city Luxembourg when the user has not asked about that city.
        city=mentioned_after_preposition("city_en")
        country=mentioned_after_preposition("country_en")
        if city and country and "country_en" in data:
            rows=data[data.city_en.str.casefold().eq(city.casefold())]
            rows=rows[rows.country_en.str.casefold().eq(country.casefold())]
        elif city:
            rows=data[data.city_en.str.casefold().eq(city.casefold())]
        elif country:
            rows=data[data.country_en.str.casefold().eq(country.casefold())]
        else:
            rows=data.iloc[0:0].copy()

        asks_count=any(x in q_lower for x in ("how many","number of","count of","count","total"))
        asks_ranking=(any(x in q_lower for x in ("which city","what city","city has","cities have"))
                      and any(x in q_lower for x in ("most","maximum","highest","largest","maximum number","greatest")))
        asks_category_list=category is not None and any(x in q_lower for x in ("what","which","list","show","find","name"))

        if asks_ranking and category:
            ranked=data[data.category.astype("string").str.strip().str.casefold().eq(category.casefold())].copy()
            if ranked.empty or "city_en" not in ranked:
                response=f"No {category} records with city information were found in the loaded dataset."
            else:
                grouped=(ranked.dropna(subset=["city_en"]).groupby(["city_en","country_en"],dropna=False)
                         .size().sort_values(ascending=False))
                highest=int(grouped.max())
                leaders=grouped[grouped.eq(highest)]
                leader_lines=[f"- **{city_name}, {country_name if pd.notna(country_name) else 'Country unavailable'}** — {int(count)} {category} record(s)"
                              for (city_name,country_name),count in leaders.items()]
                response=(f"**Highest number of {category} records by city: {highest}**\n\n"+
                          "\n".join(leader_lines)+
                          f"\n\nCalculated using only rows where `category = {category}` across all {len(data):,} loaded records. No attraction cards are shown for ranking questions.")
            display_rows=None

        elif category and (city or country):
            display_rows=rows[rows.category.astype("string").str.strip().str.casefold().eq(category.casefold())].copy()
            place_label=city or country
            if asks_count:
                response=f"There are **{len(display_rows):,} {category} record(s)** in {place_label}, based on the loaded dataset."
                display_rows=None
            else:
                response=f"Found **{len(display_rows):,} {category} record(s)** in {place_label} in the existing catalogue."

        elif category and asks_count:
            subset=data[data.category.astype("string").str.strip().str.casefold().eq(category.casefold())]
            response=f"There are **{len(subset):,} {category} record(s)** in the loaded dataset ({len(data):,} total attraction records)."
            display_rows=None

        elif category and asks_category_list:
            display_rows=data[data.category.astype("string").str.strip().str.casefold().eq(category.casefold())].copy()
            response=f"Found **{len(display_rows):,} {category} record(s)** in the existing catalogue."

        elif city or country:
            display_rows=rows.copy()
            response=f"Found **{len(display_rows):,} attraction record(s)** in {city or country} in the existing catalogue."

        else:
            display_rows=None
            response=None

        st.session_state.copilot_messages.append({"role":"user","content":question})
        with st.chat_message("user"):
            st.markdown(question)
        with st.chat_message("assistant"):
            if response is None:
                with st.spinner("Checking destination records and preparing a grounded response…"):
                    try:
                        if str(ROOT / "LLM") not in sys.path:
                            sys.path.insert(0,str(ROOT / "LLM"))
                        from rag_engine import answer
                        # Pass the user's original words unchanged. Never inject
                        # detected attraction names into the question.
                        response=answer(question)
                    except Exception as exc:
                        response=("Atlas could not reach the local language model. Your local attraction dataset is still available. "
                                  f"Technical detail: {exc}\n\nStart Ollama, confirm `qwen2.5:3b` is installed (`ollama list`), "
                                  "and check that the FAISS index files are present in the project's data folder.")
            st.markdown(response)

            # Cards appear only when the question requests a list of records.
            # Ranking and count answers intentionally never render attraction cards.
            if display_rows is not None and not display_rows.empty:
                st.markdown("### Matching dataset records")
                attraction_cols=st.columns(3,gap="medium")
                for i,(_,place) in enumerate(display_rows.iterrows()):
                    place_name=str(place.get("name_en") or "Attraction")
                    place_city=str(place.get("city_en") or "Location not available")
                    place_country=str(place.get("country_en") or "")
                    cat=str(place.get("category") or "place")
                    description=place.get("wikidata_description")
                    if pd.isna(description) or not str(description).strip():
                        description=place.get("article_description")
                    if pd.isna(description) or not str(description).strip():
                        description="No description is available in the current dataset."
                    with attraction_cols[i%3]:
                        st.markdown(
                            f'<div class="place-card">'
                            f'<div class="place-category">{category_emoji(cat)} &nbsp; {html.escape(cat.replace("-"," ").replace("_"," ").upper())}</div>'
                            f'<div class="place-name">{html.escape(place_name)}</div>'
                            f'<div class="place-description" style="margin-bottom:8px">📍 {html.escape(place_city)}, {html.escape(place_country)}</div>'
                            f'<div class="place-description">{html.escape(str(description))}</div>'
                            f'<div class="place-description" style="margin-top:12px;font-size:12px">Record ID: {html.escape(str(place.get("record_id","—")))}</div>'
                            f'</div>',unsafe_allow_html=True)
            elif display_rows is not None:
                st.info("No matching records were found in the current dataset.")
        st.session_state.copilot_messages.append({"role":"assistant","content":response})

# ----------------------------- destination explorer -----------------------------
elif page == "Destination explorer":
    hero("Explore places, not just records", "Search the curated attraction catalogue and inspect the source information behind each place.")
    query=st.text_input("Search attractions, cities, countries or categories",placeholder="Try: museum, Paris, India…")
    res=view.copy()
    if query:
        cols=[c for c in ["name_en","city_en","country_en","category","wikipedia_summary"] if c in res]
        mask=pd.Series(False,index=res.index)
        for c in cols: mask |= res[c].astype("string").str.contains(re.escape(query),case=False,na=False)
        res=res[mask]
    st.markdown(f"**{len(res):,} matching places**")
    if query and not res.empty and "city_en" in res:
        city_matches = res[res.city_en.astype("string").str.casefold().eq(query.strip().casefold())]
        if city_matches.empty and "name_en" in res:
            attraction_matches = res[res.name_en.astype("string").str.casefold().eq(query.strip().casefold())]
            if not attraction_matches.empty:
                city_matches = attraction_matches
        if not city_matches.empty:
            city_value = str(city_matches.iloc[0].city_en)
            country_value = str(city_matches.iloc[0].country_en) if "country_en" in city_matches else None
            if st.button(f"Search & enrich {city_value} — save API data to Excel", type="primary"):
                try: refresh_destination(city_value, country_value)
                except Exception as exc: st.error(f"Enrichment failed: {exc}")
    fields=[c for c in ["name_en","city_en","country_en","category","wikidata_pagerank","sitelinks","forecast_avg_max_temp_c","forecast_avg_min_temp_c","currency_code","next_public_holiday","wikipedia_url","official_website"] if c in res]
    st.dataframe(res[fields],use_container_width=True,hide_index=True,height=520)
    st.download_button("Download current results",res.to_csv(index=False).encode("utf-8-sig"),"atlas_destination_results.csv","text/csv")

# ----------------------------- data quality -----------------------------
elif page == "Data & API health":
    hero("Data quality & source health", "Understand where the information comes from, how complete it is and which enrichment fields are available.")
    missing=view.isna().sum().sort_values(ascending=False)
    completeness=pd.DataFrame({"field":view.columns,"filled_pct":[round(view[c].notna().mean()*100,1) for c in view.columns]})
    a,b,c=st.columns(3)
    with a: kpi("ROWS IN VIEW",f"{len(view):,}","after filters")
    with b: kpi("COLUMNS",f"{len(view.columns):,}","available source fields")
    with c: kpi("TOTAL MISSING CELLS",f"{int(view.isna().sum().sum()):,}","across visible fields")
    # Full-width chart layout
    if True:
        st.markdown('<div class="panel"><div class="panel-title">Field completeness</div>',unsafe_allow_html=True)
        fig=px.bar(completeness.sort_values("filled_pct").tail(25),x="filled_pct",y="field",orientation="h",range_x=[0,100],color="filled_pct",color_continuous_scale="Teal")
        chart(fig,640); st.markdown("</div>",unsafe_allow_html=True)
    if True:
        st.markdown('<div class="panel"><div class="panel-title">Missing-value profile</div>',unsafe_allow_html=True)
        m=missing[missing>0].head(25).rename_axis("field").reset_index(name="missing")
        if not m.empty:
            fig=px.bar(m,x="missing",y="field",orientation="h",color="missing",color_continuous_scale="Oranges")
            chart(fig,640)
        else: st.success("No missing values in the current filtered view.")
        st.markdown("</div>",unsafe_allow_html=True)
    st.markdown("#### API enrichment indicators")
    status_cols=[c for c in view.columns if c.endswith("_status") or c in ["wikipedia_summary","forecast_avg_max_temp_c","wikidata_description","currency_inr_per_unit","next_public_holiday"]]
    if status_cols:
        st.dataframe(pd.DataFrame({"field":status_cols,"records_filled":[int(view[c].notna().sum()) for c in status_cols],
                                   "coverage_pct":[round(view[c].notna().mean()*100,1) for c in status_cols]}).sort_values("coverage_pct",ascending=False),
                     use_container_width=True,hide_index=True)
    else: st.info("No API enrichment columns found. Run the Fusion enrichment pipeline to populate them.")
    log_path=ROOT/"reports"/"api_processing_log.csv"
    if log_path.exists():
        st.markdown("#### Latest API processing log")
        try: st.dataframe(pd.read_csv(log_path),use_container_width=True,hide_index=True)
        except Exception as exc: st.warning(f"Could not read API log: {exc}")
    st.caption("Missing values can mean provider coverage limits, unavailable source facts or request failures. They do not automatically mean the fact does not exist.")

# ----------------------------- project information -----------------------------
else:
    hero("Built to turn travel data into decisions", "A portfolio project combining multi-source enrichment, exploratory analytics and retrieval-augmented generation.")
    st.markdown("""
    **Core workflow**
    1. Curated attraction records provide names, categories, countries, cities and coordinates.
    2. Five external providers enrich records with weather, descriptions, structured facts, exchange rates and public holidays.
    3. The analytics workspace reveals destination representation, category composition, geography and metadata patterns.
    4. A local RAG assistant retrieves relevant attraction records and generates grounded answers.

    **Integrated providers**
    - Open-Meteo — forecast and recent historical weather.
    - Wikipedia REST — attraction summaries and page links.
    - Wikidata — structured entity descriptions and properties.
    - Frankfurter — reference exchange rates.
    - Nager.Date — public holidays where the country is supported.

    **Interpretation safeguards**
    - The 1,500-record sample is curated, not a global census.
    - PageRank, sitelinks and search-impression deciles are metadata signals, not visitor statistics.
    - Weather and holiday details are shown only where the enrichment data contains them.
    - Travel seasons and current conditions should be verified with up-to-date local sources before booking.
    """)
