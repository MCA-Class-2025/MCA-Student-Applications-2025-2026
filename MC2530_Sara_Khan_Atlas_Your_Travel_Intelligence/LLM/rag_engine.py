"""Country-aware hybrid RAG and analytics for the Travel Destination Intelligence System."""

from pathlib import Path
import json
import re

import numpy as np
import pandas as pd

# rag_engine.py lives in the LLM folder; datasets and FAISS files live
# in the project-level data folder beside LLM.
_MODULE_DIR = Path(__file__).resolve().parent
ROOT = _MODULE_DIR.parent if _MODULE_DIR.name.lower() == "llm" else _MODULE_DIR
DATA = ROOT / "data"
INDEX = DATA / "faiss_attractions.index"
META = DATA / "rag_documents.json"

MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"
OLLAMA_MODEL = "qwen2.5:3b"


def load_source():
    """Load the enriched dataset, falling back to the original dataset/workbook."""
    enriched = DATA / "travel_attractions_enriched.csv"
    original = DATA / "travel_attractions_1500.csv"
    master = DATA / "travel_attractions_master.xlsx"

    if enriched.exists():
        df = pd.read_csv(enriched)
        if not df.empty:
            return df

    if master.exists():
        try:
            df = pd.read_excel(master, sheet_name="Attractions")
            if not df.empty:
                return df
        except Exception:
            pass

    if original.exists():
        return pd.read_csv(original)

    raise FileNotFoundError(
        "Dataset not found. Expected travel_attractions_enriched.csv, "
        "travel_attractions_master.xlsx, or travel_attractions_1500.csv "
        "inside the data folder."
    )


def row_to_text(row):
    fields = [
        "name_en", "city_en", "country_en", "category",
        "wikipedia_summary", "wikidata_description",
        "inception_date", "official_website",
        "forecast_avg_max_temp_c", "forecast_avg_min_temp_c",
        "past_30d_avg_temp_c", "currency_code",
        "currency_inr_per_unit", "next_public_holiday",
        "next_public_holiday_date",
    ]

    parts = []
    for field in fields:
        if field in row.index:
            value = row.get(field)
            if pd.notna(value) and str(value).strip():
                parts.append(f"{field.replace('_', ' ')}: {value}")

    return " | ".join(parts)


def build_index():
    """Build a FAISS index and matching metadata for all usable attraction rows."""
    from sentence_transformers import SentenceTransformer
    import faiss

    df = load_source()
    records = []

    for _, row in df.iterrows():
        text = row_to_text(row)
        if not text.strip():
            continue

        records.append({
            "text": text,
            "country": str(row.get("country_en", "")).strip(),
            "city": str(row.get("city_en", "")).strip(),
            "name": str(row.get("name_en", "")).strip(),
        })

    if not records:
        raise ValueError("No valid attraction records found.")

    print(f"Creating embeddings for {len(records)} records...")
    model = SentenceTransformer(MODEL_NAME)
    vectors = model.encode(
        [record["text"] for record in records],
        normalize_embeddings=True,
        show_progress_bar=True,
    ).astype("float32")

    index = faiss.IndexFlatIP(vectors.shape[1])
    index.add(vectors)

    DATA.mkdir(parents=True, exist_ok=True)
    faiss.write_index(index, str(INDEX))
    META.write_text(
        json.dumps({"records": records}, ensure_ascii=False),
        encoding="utf-8",
    )

    print("FAISS index created successfully.")
    return len(records)


def load_index_data():
    """Load the index and rebuild it if its metadata format/count is outdated."""
    import faiss

    if not INDEX.exists() or not META.exists():
        build_index()

    data = json.loads(META.read_text(encoding="utf-8"))

    # The earlier version stored only {"documents": [...]}.
    if "records" not in data:
        build_index()
        data = json.loads(META.read_text(encoding="utf-8"))

    records = data["records"]
    index = faiss.read_index(str(INDEX))

    if index.ntotal != len(records):
        build_index()
        data = json.loads(META.read_text(encoding="utf-8"))
        records = data["records"]
        index = faiss.read_index(str(INDEX))

    return index, records


def detect_country(question, records):
    """Detect a country explicitly mentioned in the question."""
    countries = sorted(
        {
            str(record.get("country", "")).strip()
            for record in records
            if str(record.get("country", "")).strip()
            and str(record.get("country", "")).lower() != "nan"
        },
        key=len,
        reverse=True,
    )

    aliases = {
        "india": ["india", "indian"],
        "united states": ["usa", "u.s.a.", "united states", "america"],
        "united kingdom": ["uk", "u.k.", "united kingdom", "britain"],
        "united arab emirates": ["uae", "united arab emirates"],
    }

    question_lower = question.lower()

    for country in countries:
        terms = aliases.get(country.lower(), [country])
        for term in terms:
            pattern = r"(?<!\w)" + re.escape(term.lower()) + r"(?!\w)"
            if re.search(pattern, question_lower):
                return country

    return None


def retrieve(question, k=5):
    """Retrieve relevant records, filtering to a named country when present."""
    from sentence_transformers import SentenceTransformer

    index, records = load_index_data()
    country = detect_country(question, records)

    if country:
        candidate_ids = [
            i for i, record in enumerate(records)
            if str(record.get("country", "")).strip().lower() == country.lower()
        ]
        if not candidate_ids:
            return []
        print(f"Country filter applied: {country}")
    else:
        candidate_ids = list(range(len(records)))

    model = SentenceTransformer(MODEL_NAME)
    query_vector = model.encode(
        [question],
        normalize_embeddings=True,
    ).astype("float32")[0]

    # Apply country filtering before semantic ranking.
    all_vectors = index.reconstruct_n(0, index.ntotal)
    candidate_vectors = all_vectors[candidate_ids]
    scores = np.dot(candidate_vectors, query_vector)
    best_positions = np.argsort(scores)[::-1][:min(k, len(candidate_ids))]

    selected_ids = [candidate_ids[position] for position in best_positions]
    return [records[i]["text"] for i in selected_ids]



def answer_country_comparison(question):
    """Compare explicitly named countries using counts and category breakdowns."""
    df = load_source()
    if "country_en" not in df.columns:
        return "Country information is unavailable in the loaded dataset."

    countries = sorted(
        df["country_en"].dropna().astype(str).str.strip().unique(),
        key=len,
        reverse=True,
    )
    mentioned = []
    q_lower = question.lower()
    for country in countries:
        if re.search(r"(?<!\\w)" + re.escape(country.lower()) + r"(?!\\w)", q_lower):
            mentioned.append(country)

    if len(mentioned) < 2:
        return "Please name at least two countries represented in the dataset to compare."

    # Compare only the first two explicitly named countries to keep the answer focused.
    selected = mentioned[:2]
    country_col = df["country_en"].astype("string").str.strip()
    lines = ["Comparison based on the currently loaded attraction dataset:"]
    counts = {}

    for country in selected:
        subset = df[country_col.str.casefold().eq(country.casefold())]
        counts[country] = len(subset)
        lines.append(f"\n**{country}: {len(subset):,} attraction records**")

        if "category" in subset.columns:
            categories = (
                subset["category"].dropna().astype(str).str.strip()
                .replace("", pd.NA).dropna().value_counts()
            )
            if categories.empty:
                lines.append("- Category information is not available.")
            else:
                lines.append("- Category breakdown:")
                lines.extend(
                    f"  - {category}: {int(count)}"
                    for category, count in categories.items()
                )
        else:
            lines.append("- Category information is not available.")

    first, second = selected
    if counts[first] > counts[second]:
        winner = first
    elif counts[second] > counts[first]:
        winner = second
    else:
        winner = None

    if winner:
        lines.append(f"\n**More attraction records:** {winner} ({abs(counts[first] - counts[second]):,} more).")
    else:
        lines.append("\nBoth countries have the same number of attraction records.")

    return "\\n".join(lines)


def is_country_comparison_question(question):
    q = question.lower()
    comparison_words = ("compare", "versus", " vs ", "which has more", "difference between")
    return any(term in q for term in comparison_words)

def answer_analytics(question):
    """Calculate country rankings from every row in the loaded dataset."""
    df = load_source()

    if "country_en" not in df.columns:
        return "Country information is unavailable in the loaded dataset."

    # Normalize whitespace and exclude only missing/blank country values.
    country_values = df["country_en"].astype("string").str.strip()
    country_values = country_values[
        country_values.notna() & country_values.ne("")
    ]

    counts = country_values.value_counts()

    if counts.empty:
        return "No country information was found in the loaded dataset."

    top_n = min(10, len(counts))
    top_countries = counts.head(top_n)
    highest_count = int(counts.max())
    leaders = counts[counts == highest_count]

    ranking_lines = [
        f"{position}. {country}: {int(count)} attractions"
        for position, (country, count) in enumerate(top_countries.items(), start=1)
    ]

    leader_names = ", ".join(str(country) for country in leaders.index)

    return (
        f"Based on the currently loaded dataset ({len(df):,} total rows), "
        f"the highest country count is {highest_count:,} attractions.\n\n"
        f"Country/countries with the most attractions: {leader_names}.\n\n"
        f"Top {top_n} countries by attraction count:\n"
        + "\n".join(ranking_lines)
        + f"\n\nCountries represented: {len(counts):,}."
    )


def is_country_ranking_question(question):
    """Recognize country-level attraction ranking questions."""
    q = re.sub(r"[^a-z0-9\s]", " ", question.lower())
    q = " ".join(q.split())

    mentions_countries = any(
        term in q for term in ("country", "countries", "nation", "nations")
    )
    mentions_attractions = any(
        term in q for term in (
            "attraction", "attractions", "place", "places",
            "destination", "destinations", "tourist spot", "tourist spots",
        )
    )
    asks_for_ranking = any(
        term in q for term in (
            "most", "highest", "top", "maximum", "largest",
            "number of", "how many", "rank", "ranking", "more",
        )
    )

    return mentions_countries and mentions_attractions and asks_for_ranking




def _clean_text(value):
    if pd.isna(value):
        return ""
    return str(value).strip()


def _norm(value):
    return re.sub(r"[^a-z0-9]+", " ", _clean_text(value).casefold()).strip()


def _find_location(question, df):
    """Find the longest exact city/country name in the user's question."""
    q = _norm(question)
    for col in ("city_en", "country_en"):
        if col not in df.columns:
            continue
        vals = sorted({_clean_text(v) for v in df[col].dropna() if _clean_text(v)},
                      key=len, reverse=True)
        for value in vals:
            v = _norm(value)
            if v and re.search(r"(?<!\w)" + re.escape(v) + r"(?!\w)", q):
                return col, value
    return None, None


def _find_category(question, df):
    """Resolve a category phrase, including plural forms, against dataset categories."""
    if "category" not in df.columns:
        return None
    q = _norm(question)
    categories = sorted({_clean_text(v) for v in df.category.dropna() if _clean_text(v)},
                        key=len, reverse=True)
    # Direct dataset category match.
    for category in categories:
        c = _norm(category)
        if c and re.search(r"(?<!\w)" + re.escape(c) + r"(?!\w)", q):
            return category
    aliases = {
        "museum": ("museum", "museums"),
        "church": ("church", "churches"),
        "temple": ("temple", "temples"),
        "monument": ("monument", "monuments"),
        "park": ("park", "parks"),
        "garden": ("garden", "gardens"),
        "theatre": ("theatre", "theatres", "theater", "theaters"),
        "bridge": ("bridge", "bridges"),
        "palace": ("palace", "palaces"),
        "statue": ("statue", "statues"),
        "library": ("library", "libraries"),
        "castle": ("castle", "castles"),
        "cathedral": ("cathedral", "cathedrals"),
        "mosque": ("mosque", "mosques"),
        "building": ("building", "buildings"),
    }
    lookup = {_norm(c): c for c in categories}
    for canonical, words in aliases.items():
        if any(re.search(r"(?<!\w)" + re.escape(w) + r"(?!\w)", q) for w in words):
            if canonical in lookup:
                return lookup[canonical]
    return None


def _is_count_question(q):
    q = _norm(q)
    return any(x in q for x in ("how many", "number of", "count", "total", "are there"))


def _is_ranking_question(q):
    q = _norm(q)
    return any(x in q for x in ("most", "maximum", "highest", "largest", "top", "maximum number", "greatest"))


def _structured_answer(question):
    """Exact dataset-backed lookup/count/ranking; never ask the LLM to calculate."""
    try:
        df = load_source()
    except Exception:
        return None
    required = {"category", "city_en", "country_en"}
    if df.empty or not required.issubset(df.columns):
        return None

    q = question.casefold()
    category = _find_category(question, df)
    location_col, location = _find_location(question, df)

    # Ranking by category across cities (e.g. which city has most museums?)
    if category and _is_ranking_question(question) and any(
        term in _norm(question) for term in ("city", "cities", "town", "towns")
    ):
        data = df[df.category.astype("string").str.strip().str.casefold().eq(category.casefold())].copy()
        data = data.dropna(subset=["city_en"])
        if data.empty:
            return f"No {category} records were found in the dataset."
        counts = data.groupby(["country_en", "city_en"], dropna=False).size().sort_values(ascending=False)
        maximum = int(counts.max())
        leaders = counts[counts == maximum]
        lines = [f"**Highest number of {category} records by city:** {maximum}"]
        lines += [f"- **{city}, {country}** — {int(n)} {category} record(s)"
                  for (country, city), n in leaders.items()]
        lines.append(f"\nCalculated across all {len(df):,} records in the loaded dataset.")
        return "\n".join(lines)

    # Overall category count
    if category and _is_count_question(question) and location is None:
        n = int(df.category.astype("string").str.strip().str.casefold().eq(category.casefold()).sum())
        return f"There are **{n:,} {category} records** in the dataset (out of {len(df):,} attraction records)."

    # Category filtered by a named city/country
    if category and location:
        subset = df.copy()
        subset = subset[subset[location_col].astype("string").str.strip().str.casefold().eq(location.casefold())]
        subset = subset[subset.category.astype("string").str.strip().str.casefold().eq(category.casefold())]
        if _is_count_question(question):
            return f"There are **{len(subset):,} {category} records** in {location}."
        if subset.empty:
            return f"The dataset contains **0 {category} records** in {location}."
        return _format_records(subset, f"{len(subset):,} {category} record(s) in {location}")

    # Named city + "museum located in..." style queries, even if category word is singular.
    if location and location_col == "city_en":
        subset = df[df.city_en.astype("string").str.strip().str.casefold().eq(location.casefold())].copy()
        if category:
            subset = subset[subset.category.astype("string").str.strip().str.casefold().eq(category.casefold())]
        if subset.empty:
            return f"No matching attraction records were found in {location}."
        return _format_records(subset, f"Matching attraction records in {location}")

    # Category count without location (handles count question variants)
    if category and ("dataset" in _norm(question) or "all" in _norm(question)):
        n = int(df.category.astype("string").str.strip().str.casefold().eq(category.casefold()).sum())
        return f"There are **{n:,} {category} records** in the dataset."

    return None


def _format_records(subset, heading):
    lines = [f"**{heading}:**"]
    for _, row in subset.iterrows():
        name = _clean_text(row.get("name_en")) or "Unnamed attraction"
        rid = _clean_text(row.get("record_id")) or "—"
        city = _clean_text(row.get("city_en"))
        country = _clean_text(row.get("country_en"))
        category = _clean_text(row.get("category"))
        place = ", ".join(x for x in (city, country) if x)
        suffix = f" — {place}" if place else ""
        cat = f" [{category}]" if category else ""
        lines.append(f"- **{name}** (Record ID: {rid}){cat}{suffix}")
    return "\n".join(lines)


def answer(question, model_name=OLLAMA_MODEL):
    """Route exact dataset questions to pandas; use RAG only for descriptive questions."""
    exact = _structured_answer(question)
    if exact is not None:
        return exact

    if is_country_comparison_question(question):
        comparison = answer_country_comparison(question)
        if not comparison.startswith("Please name"):
            return comparison

    if is_country_ranking_question(question):
        return answer_analytics(question)

    import ollama
    context_records = retrieve(question, k=12)
    if not context_records:
        return "I could not find matching attraction records in the available travel dataset."

    context = "\n\n".join(context_records)
    prompt = (
        "Answer using only the supplied travel destination records. "
        "Do not invent attraction names, locations, counts, or rankings. "
        "If the records do not contain the answer, say the dataset does not provide enough information. "
        "The context is a retrieved sample, not the entire dataset.\n\n"
        f"CONTEXT:\n{context}\n\nQUESTION: {question}"
    )
    response = ollama.chat(
        model=model_name,
        messages=[
            {"role": "system", "content": "You are a careful travel destination research assistant. Be concise and dataset-grounded."},
            {"role": "user", "content": prompt},
        ],
    )
    return response["message"]["content"]
