import os
import streamlit as st
import streamlit.components.v1 as components

from vision import analyze_clothing
from rag import retrieve_documents
from llm import generate_outfit_recommendation
from helpers import parse_analysis
from outfit_match import compare_outfit

from location_api import search_location
from weather_api import (
    get_weather_summary,
    weather_description
)

from product_api import search_products
from nearby_places_api import search_nearby_places


# ============================================================
# PAGE CONFIG
# ============================================================

st.set_page_config(
    page_title="AI Wardrobe Planner",
    page_icon="👗",
    layout="wide"
)


# ============================================================
# CSS
# ============================================================

def load_css():

    css_path = "assets/style.css"

    if os.path.exists(css_path):

        with open(css_path, "r") as f:

            st.markdown(
                f"<style>{f.read()}</style>",
                unsafe_allow_html=True
            )


load_css()


# ============================================================
# SESSION STATE
# ============================================================

if "history" not in st.session_state:
    st.session_state.history = []

if "analysis" not in st.session_state:
    st.session_state.analysis = None

if "image_path" not in st.session_state:
    st.session_state.image_path = None

if "weather" not in st.session_state:
    st.session_state.weather = None

if "city" not in st.session_state:
    st.session_state.city = None

if "products" not in st.session_state:
    st.session_state.products = []

if "nearby_places" not in st.session_state:
    st.session_state.nearby_places = []



# ============================================================
# HEADER
# ============================================================

logo_col, title_col = st.columns([1, 5])

with logo_col:

    if os.path.exists("assets/logo.png"):

        st.image(
            "assets/logo.png",
            width=90
        )

with title_col:

    st.title("👗 AI Wardrobe Planner")

    st.caption(
        "AI-powered fashion recommendations using "
        "Gemini Vision • RAG • Dataset Fusion • APIs"
    )

st.divider()


# ============================================================
# SIDEBAR
# ============================================================

st.sidebar.title("👗 AI Wardrobe Planner")

st.sidebar.markdown("---")

st.sidebar.subheader("🛠 Technologies")

st.sidebar.write("🤖 Gemini Vision")
st.sidebar.write("✨ Gemini")
st.sidebar.write("🔗 LangChain")
st.sidebar.write("🗄️ ChromaDB")
st.sidebar.write("🧠 MiniLM Embeddings")
st.sidebar.write("📊 Dataset Fusion")
st.sidebar.write("📍 Location API")
st.sidebar.write("🌦️ Weather API")
st.sidebar.write("🛍️ SerpApi Product Search")
st.sidebar.write("🎨 Color Palette API")
st.sidebar.write("📍 Nearby Places API")

st.sidebar.markdown("---")

st.sidebar.subheader("✨ Features")

st.sidebar.write("📷 Clothing Analysis")
st.sidebar.write("👕 Outfit Compatibility")
st.sidebar.write("🎨 Color Matching")
st.sidebar.write("👖 Bottom Wear")
st.sidebar.write("👟 Footwear")
st.sidebar.write("👜 Accessories")
st.sidebar.write("🌦️ Weather-Based Styling")
st.sidebar.write("💰 Budget-Based Styling")
st.sidebar.write("🛍️ Real Product Suggestions")
st.sidebar.write("🎨 Wardrobe Color Guide")
st.sidebar.write("📍 Nearby Fashion Stores")
st.sidebar.write("📚 RAG Recommendations")
st.sidebar.write("👗 Myntra Dataset Recommendations")
st.sidebar.write("🧩 Outfit Builder")

st.sidebar.markdown("---")

st.sidebar.subheader("💬 Conversation History")

if not st.session_state.history:

    st.sidebar.info(
        "No conversations yet."
    )

else:

    for chat in reversed(
        st.session_state.history
    ):

        st.sidebar.markdown(
            f"**Q:** {chat['question']}"
        )

        st.sidebar.markdown(
            f"**A:** {chat['answer'][:120]}..."
        )

        st.sidebar.markdown("---")


# ============================================================
# WELCOME
# ============================================================

st.info(
    """
### 👋 Welcome to AI Wardrobe Planner!

Upload clothing and get AI-powered fashion advice.

You can ask:

👖 What bottoms go with this?

👟 Which shoes should I wear?

🎨 Which colors match?

👜 Which accessories should I add?

🌦️ Is this suitable for today's weather?

💰 Can you suggest an outfit within my budget?

🧩 Can I build an outfit by selecting a top and bottom?
"""
)


# ============================================================
# WEATHER + LOCATION
# ============================================================

st.header("🌦️ Weather-Based Styling")

st.write(
    "Enter your city to retrieve location and weather information."
)

weather_col1, weather_col2 = st.columns([4, 1])

with weather_col1:

    city_input = st.text_input(
        "📍 Enter City",
        placeholder="Example: Mumbai",
        key="city_input"
    )

with weather_col2:

    st.write("")

    get_weather_button = st.button(
        "🔍 Get Weather",
        use_container_width=True
    )


if get_weather_button:

    if not city_input.strip():

        st.warning(
            "Please enter a city name."
        )

    else:

        with st.spinner(
            "📍 Finding location..."
        ):

            try:

                locations = search_location(
                    city_input.strip()
                )

                if not locations:

                    st.error(
                        "❌ Location not found."
                    )

                else:

                    location = locations[0]

                    latitude = location.get(
                        "latitude"
                    )

                    longitude = location.get(
                        "longitude"
                    )

                    location_name = location.get(
                        "name",
                        city_input
                    )

                    country = location.get(
                        "country",
                        ""
                    )

                    st.session_state.city = (
                        f"{location_name}, {country}"
                    )

                    st.session_state.weather = (
                        get_weather_summary(
                            latitude,
                            longitude
                        )
                    )

                    st.success(
                        f"📍 Location found: "
                        f"{st.session_state.city}"
                    )

            except Exception as e:

                st.error(
                    f"Location/Weather API error: {e}"
                )


if st.session_state.weather:

    weather = st.session_state.weather

    st.subheader(
        f"🌦️ Current Weather — "
        f"{st.session_state.city}"
    )

    w1, w2, w3, w4 = st.columns(4)

    with w1:

        st.metric(
            "🌡️ Temperature",
            f"{weather.get('temperature', '-')}"
            " °C"
        )

    with w2:

        st.metric(
            "🌡️ Feels Like",
            f"{weather.get('feels_like', '-')}"
            " °C"
        )

    with w3:

        st.metric(
            "💧 Humidity",
            f"{weather.get('humidity', '-')}"
            "%"
        )

    with w4:

        st.metric(
            "💨 Wind",
            f"{weather.get('wind_speed', '-')}"
            " km/h"
        )

    st.info(
        weather_description(
            weather.get("weather_code")
        )
    )


st.divider()


# ============================================================
# REAL PRODUCT SEARCH
# ============================================================

st.header(
    "🛍️ Shop Within Your Budget"
)

st.write(
    "Search real shopping products and filter them "
    "according to your budget."
)

product_col1, product_col2 = st.columns([4, 2])

with product_col1:

    product_query = st.text_input(
        "🔎 Product to search",
        placeholder="Example: black sneakers"
    )

with product_col2:

    product_budget = st.number_input(
        "💰 Maximum Budget (INR)",
        min_value=0.0,
        value=3000.0,
        step=100.0
    )


search_product_button = st.button(
    "🛍️ Find Products Within Budget",
    use_container_width=True
)


if search_product_button:

    if not product_query.strip():

        st.warning(
            "Please enter a product to search."
        )

    elif product_budget <= 0:

        st.warning(
            "Please enter a valid budget."
        )

    else:

        with st.spinner(
            "🔎 Searching real shopping products..."
        ):

            try:

                products = search_products(

                    query=product_query,

                    location=(
                        st.session_state.city
                        if st.session_state.city
                        else "Mumbai, Maharashtra, India"
                    ),

                    max_results=20,

                    max_price=product_budget
                )

                st.session_state.products = products

            except Exception as e:

                st.error(
                    f"Product Search Error: {e}"
                )

                st.session_state.products = []


# ============================================================
# DISPLAY PRODUCTS
# ============================================================

if st.session_state.products:

    st.subheader(
        "🛍️ Products Within Your Budget"
    )

    st.success(
        f"Found {len(st.session_state.products)} "
        f"products within ₹{product_budget:,.0f}"
    )

    products = st.session_state.products

    for start in range(
        0,
        len(products),
        3
    ):

        row = products[
            start:start + 3
        ]

        columns = st.columns(
            len(row)
        )

        for col, product in zip(
            columns,
            row
        ):

            with col:

                with st.container(
                    border=True
                ):

                    thumbnail = product.get(
                        "thumbnail"
                    )

                    if thumbnail:

                        st.image(
                            thumbnail,
                            use_container_width=True
                        )

                    st.markdown(
                        f"### {product.get('title', 'Product')}"
                    )

                    st.markdown(
                        f"💰 **Price:** "
                        f"{product.get('price', 'N/A')}"
                    )

                    st.markdown(
                        f"🏪 **Store:** "
                        f"{product.get('source', 'Unknown')}"
                    )

                    rating = product.get(
                        "rating"
                    )

                    if rating:

                        st.markdown(
                            f"⭐ **Rating:** {rating}"
                        )

                    reviews = product.get(
                        "reviews"
                    )

                    if reviews:

                        st.markdown(
                            f"👥 **Reviews:** {reviews}"
                        )

                    link = product.get(
                        "link"
                    )

                    if link:

                        st.link_button(
                            "🛒 View Product",
                            link,
                            use_container_width=True
                        )


elif search_product_button:

    st.warning(
        "No products were found within this budget. "
        "Try increasing the budget or changing the search."
    )


st.divider()


# ============================================================
# OUTFIT COMPATIBILITY
# ============================================================

st.header(
    "👕 + 👖 Outfit Compatibility Checker"
)

match_col1, match_col2 = st.columns(2)

with match_col1:

    top_file = st.file_uploader(
        "👕 Upload Top",
        type=[
            "jpg",
            "jpeg",
            "png"
        ],
        key="top_upload"
    )

with match_col2:

    bottom_file = st.file_uploader(
        "👖 Upload Bottom",
        type=[
            "jpg",
            "jpeg",
            "png"
        ],
        key="bottom_upload"
    )


if top_file and bottom_file:

    preview1, preview2 = st.columns(2)

    with preview1:

        st.image(
            top_file,
            caption="Top",
            use_container_width=True
        )

    with preview2:

        st.image(
            bottom_file,
            caption="Bottom",
            use_container_width=True
        )


    if st.button(
        "✨ Check Outfit Match",
        use_container_width=True
    ):

        os.makedirs(
            "uploaded_images",
            exist_ok=True
        )

        top_path = os.path.join(
            "uploaded_images",
            "top_" + top_file.name
        )

        bottom_path = os.path.join(
            "uploaded_images",
            "bottom_" + bottom_file.name
        )


        with open(
            top_path,
            "wb"
        ) as f:

            f.write(
                top_file.getbuffer()
            )


        with open(
            bottom_path,
            "wb"
        ) as f:

            f.write(
                bottom_file.getbuffer()
            )


        try:

            with st.spinner(
                "🤖 Checking compatibility..."
            ):

                match_result = compare_outfit(
                    top_path,
                    bottom_path
                )

            st.subheader(
                "⭐ Outfit Compatibility"
            )

            st.markdown(
                match_result
            )

        except Exception as e:

            st.error(
                f"Unable to check outfit: {e}"
            )


st.divider()


# ============================================================
# CLOTHING ANALYSIS
# ============================================================

st.header(
    "📷 AI Clothing Analysis"
)

uploaded_file = st.file_uploader(
    "📤 Upload a Clothing Image",
    type=[
        "jpg",
        "jpeg",
        "png"
    ],
    key="single_clothing_upload"
)


if uploaded_file:

    os.makedirs(
        "uploaded_images",
        exist_ok=True
    )

    image_path = os.path.join(
        "uploaded_images",
        uploaded_file.name
    )


    with open(
        image_path,
        "wb"
    ) as f:

        f.write(
            uploaded_file.getbuffer()
        )


    st.session_state.image_path = image_path


    image_col, analysis_col = st.columns(
        [1, 1.5]
    )


    with image_col:

        st.image(
            image_path,
            caption="Uploaded Clothing",
            use_container_width=True
        )


    with analysis_col:

        with st.spinner(
            "🔍 Analyzing clothing..."
        ):

            try:

                analysis = analyze_clothing(
                    image_path
                )

                st.session_state.analysis = analysis

            except Exception as e:

                st.error(
                    f"Unable to analyze image: {e}"
                )

                st.stop()


        details = parse_analysis(
            st.session_state.analysis
        )


        a1, a2 = st.columns(2)

        with a1:

            st.metric(
                "👕 Clothing Type",
                details.get(
                    "Clothing Type",
                    "-"
                )
            )

            st.metric(
                "🎨 Color",
                details.get(
                    "Color",
                    "-"
                )
            )

            st.metric(
                "🧵 Material",
                details.get(
                    "Material",
                    "-"
                )
            )


        with a2:

            st.metric(
                "🧩 Pattern",
                details.get(
                    "Pattern",
                    "-"
                )
            )

            st.metric(
                "🍂 Season",
                details.get(
                    "Season",
                    "-"
                )
            )

            st.metric(
                "🎉 Occasion",
                details.get(
                    "Occasion",
                    "-"
                )
            )


st.divider()


# ============================================================
# STYLE PREFERENCES
# ============================================================

st.subheader(
    "🎯 Personalize Your Recommendation"
)

p1, p2 = st.columns(2)

with p1:

    occasion = st.selectbox(
        "🎉 Occasion",
        [
            "Casual",
            "College",
            "Office",
            "Party",
            "Wedding",
            "Travel",
            "Date"
        ]
    )


with p2:

    season = st.selectbox(
        "🍂 Preferred Season",
        [
            "Summer",
            "Winter",
            "Monsoon",
            "Spring",
            "Autumn"
        ]
    )


# ============================================================
# GENDER
# ============================================================

gender = st.radio(
    "👤 Style For",
    [
        "Male",
        "Female",
        "Unisex"
    ],
    horizontal=True
)


# ============================================================
# STYLE
# ============================================================

style = st.selectbox(
    "👗 Fashion Style",
    [
        "Casual",
        "Formal",
        "Streetwear",
        "Minimalist",
        "Business Casual",
        "Traditional",
        "Luxury"
    ]
)


st.divider()

# ============================================================
# AI FASHION QUESTION
# ============================================================

st.subheader(
    "💬 Ask Your AI Stylist"
)

user_query = st.text_input(
    "Your Fashion Question",
    placeholder=(
        "Example: What bottoms, shoes and accessories "
        "go well with this top?"
    )
)


# ============================================================
# GENERATE RECOMMENDATION
# ============================================================

if st.button(
    "✨ Generate Recommendation",
    use_container_width=True
):

    # --------------------------------------------------------
    # VALIDATION
    # --------------------------------------------------------

    if st.session_state.analysis is None:

        st.warning(
            "Please upload a clothing image first."
        )

        st.stop()


    if not user_query.strip():

        st.warning(
            "Please enter a fashion question."
        )

        st.stop()


    # ========================================================
    # RAG RETRIEVAL
    # ========================================================

    with st.spinner(
        "📚 Searching your fused fashion dataset..."
    ):

        try:

            docs = retrieve_documents(

                query=user_query,

                k=10,

                clothing_analysis=(
                    st.session_state.analysis
                ),

                occasion=occasion,

                season=season,

                gender=gender,

                style=style,

                weather=(
                    st.session_state.weather
                    if st.session_state.weather
                    else None
                )
            )

        except Exception as e:

            st.error(
                f"RAG retrieval failed: {e}"
            )

            st.stop()


    # --------------------------------------------------------
    # SAFETY
    # --------------------------------------------------------

    if docs is None:

        docs = []

    elif not isinstance(docs, list):

        docs = list(docs)


    # ========================================================
    # ADDITIONAL GENDER FILTER
    # ========================================================

    def app_gender_matches(doc):

        metadata = getattr(
            doc,
            "metadata",
            {}
        )

        if not isinstance(metadata, dict):

            return False


        source = str(
            metadata.get(
                "source",
                ""
            )
        ).lower()


        if source != "myntra":

            return True


        text = str(
            getattr(
                doc,
                "page_content",
                ""
            )
        ).lower()


        if gender == "Female":

            return (
                "gender: women" in text
                or
                "gender: girls" in text
                or
                "gender: female" in text
            )


        if gender == "Male":

            return (
                "gender: men" in text
                or
                "gender: boys" in text
                or
                "gender: male" in text
            )


        return True


    docs = [
        doc
        for doc in docs
        if app_gender_matches(doc)
    ]


    # ========================================================
    # QUERY-SPECIFIC CATEGORY FILTER
    # ========================================================

    query_lower = user_query.lower()


    wants_bottom = any(
        word in query_lower
        for word in [
            "bottom",
            "bottomwear",
            "pant",
            "pants",
            "trouser",
            "trousers",
            "jeans",
            "skirt",
            "shorts",
            "leggings"
        ]
    )


    wants_shoes = any(
        word in query_lower
        for word in [
            "shoe",
            "shoes",
            "footwear",
            "sneaker",
            "sneakers",
            "heels",
            "sandals",
            "flats",
            "boots"
        ]
    )


    bottom_categories = {
        "Jeans",
        "Trousers",
        "Shorts",
        "Track Pants",
        "Capris",
        "Leggings",
        "Skirts"
    }


    footwear_categories = {
        "Casual Shoes",
        "Sports Shoes",
        "Formal Shoes",
        "Heels",
        "Sandals",
        "Flats",
        "Flip Flops"
    }


    if wants_bottom:

        category_docs = [
            doc
            for doc in docs
            if getattr(
                doc,
                "metadata",
                {}
            ).get("category")
            in bottom_categories
        ]

        if category_docs:

            docs = category_docs


    elif wants_shoes:

        category_docs = [
            doc
            for doc in docs
            if getattr(
                doc,
                "metadata",
                {}
            ).get("category")
            in footwear_categories
        ]

        if category_docs:

            docs = category_docs


    docs = docs[:10]


    # ========================================================
    # WEATHER CONTEXT
    # ========================================================

    weather_context = (
        "No live weather information available."
    )


    if st.session_state.weather:

        weather = st.session_state.weather

        weather_context = f"""
Location:
{st.session_state.city}

Temperature:
{weather.get('temperature', '-')} °C

Feels Like:
{weather.get('feels_like', '-')} °C

Humidity:
{weather.get('humidity', '-')}%

Wind:
{weather.get('wind_speed', '-')} km/h

Condition:
{weather_description(
    weather.get('weather_code')
)}
"""


    # ========================================================
    # GEMINI RECOMMENDATION
    # ========================================================

    with st.spinner(
        "🤖 AI Stylist is preparing your recommendation..."
    ):

        try:

            answer = generate_outfit_recommendation(

                clothing_analysis=(
                    st.session_state.analysis
                ),

                user_query=user_query,

                occasion=occasion,

                season=season,

                gender=gender,

                style=style,

                retrieved_docs=docs,

                weather_context=weather_context

            )

        except TypeError:

            try:

                answer = generate_outfit_recommendation(

                    st.session_state.analysis,

                    user_query,

                    occasion,

                    season,

                    gender,

                    style,

                    docs,

                    weather_context
                )

            except Exception as e:

                st.error(
                    f"Recommendation failed: {e}"
                )

                st.stop()

        except Exception as e:

            st.error(
                f"Recommendation failed: {e}"
            )

            st.stop()


    # ========================================================
    # FINAL RECOMMENDATION
    # ========================================================

    st.divider()

    st.subheader(
        "✨ Personalized Fashion Recommendation"
    )


    outfit_col1, outfit_col2 = st.columns(
        [1, 2]
    )


    # --------------------------------------------------------
    # OUTFIT BUILDER NOTE
    # --------------------------------------------------------
    with outfit_col1:
        st.markdown("### 🧩 Outfit Builder")
        st.info(
            "Use the Outfit Builder above to select a top for the upper body "
            "and a bottom for the lower body. The builder is visual only and "
            "does not judge compatibility."
        )

    # --------------------------------------------------------
    # AI RECOMMENDATION
    # --------------------------------------------------------

    with outfit_col2:

        with st.container(
            border=True
        ):

            st.markdown(
                answer
            )


    # ========================================================
    # HISTORY
    # ========================================================

    st.session_state.history.append(
        {
            "question": user_query,
            "answer": answer
        }
    )



# ============================================================
# OUTFIT BUILDER — VISUAL TOP + BOTTOM DRAG & DROP
# ============================================================

st.divider()

st.subheader("🧩 Outfit Builder")
st.write(
    "Drag any top into the upper-body area and any bottom into the "
    "lower-body area. This is only a visual outfit builder — there is "
    "no AI compatibility score or automatic judgement."
)

builder_upload_col1, builder_upload_col2 = st.columns(2)

with builder_upload_col1:
    builder_top_files = st.file_uploader(
        "👕 Add Tops",
        type=["jpg", "jpeg", "png", "webp"],
        accept_multiple_files=True,
        key="builder_top_files",
        help="Upload one or more tops. They will appear in the Tops panel."
    )

with builder_upload_col2:
    builder_bottom_files = st.file_uploader(
        "👖 Add Bottoms",
        type=["jpg", "jpeg", "png", "webp"],
        accept_multiple_files=True,
        key="builder_bottom_files",
        help="Upload one or more bottoms. They will appear in the Bottoms panel."
    )


def _builder_image_data(uploaded_file):
    import base64
    data = uploaded_file.getvalue()
    encoded = base64.b64encode(data).decode("utf-8")
    mime = uploaded_file.type or "image/jpeg"
    return f"data:{mime};base64,{encoded}"


top_items = []
if builder_top_files:
    for i, file in enumerate(builder_top_files):
        top_items.append({
            "name": file.name,
            "src": _builder_image_data(file)
        })

bottom_items = []
if builder_bottom_files:
    for i, file in enumerate(builder_bottom_files):
        bottom_items.append({
            "name": file.name,
            "src": _builder_image_data(file)
        })


import json

top_json = json.dumps(top_items)
bottom_json = json.dumps(bottom_items)

builder_html = f"""
<!DOCTYPE html>
<html>
<head>
<meta charset="UTF-8">
<style>
* {{
    box-sizing: border-box;
}}

body {{
    margin: 0;
    font-family: Arial, sans-serif;
    background: transparent;
    color: #222;
}}

.builder {{
    display: grid;
    grid-template-columns: 1fr 1.25fr 1fr;
    gap: 18px;
    align-items: start;
    width: 100%;
}}

.panel, .canvas {{
    border: 1px solid #dedede;
    border-radius: 16px;
    background: #ffffff;
    padding: 14px;
    min-height: 500px;
}}

.panel-title {{
    font-size: 18px;
    font-weight: 700;
    margin-bottom: 12px;
}}

.library {{
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 10px;
    max-height: 650px;
    overflow-y: auto;
    padding-right: 3px;
}}

.card {{
    border: 1px solid #ddd;
    border-radius: 12px;
    padding: 7px;
    background: #fafafa;
    cursor: grab;
    user-select: none;
    transition: .15s;
}}

.card:hover {{
    border-color: #888;
    transform: translateY(-1px);
}}

.card:active {{
    cursor: grabbing;
}}

.card img {{
    width: 100%;
    height: 145px;
    object-fit: contain;
    border-radius: 8px;
    background: #f5f5f5;
}}

.card-name {{
    font-size: 11px;
    margin-top: 6px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}}

.canvas {{
    display: flex;
    flex-direction: column;
    align-items: center;
}}

.canvas-title {{
    font-size: 18px;
    font-weight: 700;
    margin-bottom: 12px;
}}

.drop-zone {{
    width: min(280px, 100%);
    min-height: 205px;
    border: 2px dashed #b9b9b9;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    flex-direction: column;
    padding: 10px;
    margin-bottom: 10px;
    background: #fafafa;
    transition: .15s;
}}

.drop-zone.drag-over {{
    border-color: #666;
    background: #f0f0f0;
    transform: scale(1.01);
}}

.drop-zone img {{
    max-width: 100%;
    max-height: 190px;
    object-fit: contain;
    border-radius: 10px;
}}

.placeholder {{
    text-align: center;
    color: #777;
    font-size: 13px;
    line-height: 1.4;
}}

.connector {{
    height: 10px;
    border-left: 2px solid #ccc;
}}

.clear-btn {{
    margin-top: 8px;
    border: 1px solid #ccc;
    border-radius: 9px;
    background: white;
    padding: 7px 12px;
    cursor: pointer;
    font-size: 12px;
}}

.clear-btn:hover {{
    background: #f2f2f2;
}}

.hint {{
    font-size: 12px;
    color: #777;
    margin-top: 8px;
    text-align: center;
}}

.empty {{
    color: #777;
    font-size: 13px;
    text-align: center;
    padding: 25px 5px;
}}

@media (max-width: 850px) {{
    .builder {{
        grid-template-columns: 1fr;
    }}

    .panel, .canvas {{
        min-height: auto;
    }}

    .library {{
        max-height: 350px;
    }}
}}
</style>
</head>

<body>
<div class="builder">

    <div class="panel">
        <div class="panel-title">👕 Tops</div>
        <div class="library" id="tops"></div>
        <div class="hint">Drag a top → upper body</div>
    </div>

    <div class="canvas">
        <div class="canvas-title">👗 Outfit</div>

        <div
            class="drop-zone"
            id="topDrop"
            data-type="top"
        >
            <div class="placeholder">
                👕<br>
                Drag a TOP here<br>
                <small>Upper body</small>
            </div>
        </div>

        <div class="connector"></div>

        <div
            class="drop-zone"
            id="bottomDrop"
            data-type="bottom"
        >
            <div class="placeholder">
                👖<br>
                Drag a BOTTOM here<br>
                <small>Lower body</small>
            </div>
        </div>

        <button class="clear-btn" onclick="clearOutfit()">↻ Clear Outfit</button>
        <div class="hint">
            Try different tops and bottoms visually.
        </div>
    </div>

    <div class="panel">
        <div class="panel-title">👖 Bottoms</div>
        <div class="library" id="bottoms"></div>
        <div class="hint">Drag a bottom → lower body</div>
    </div>

</div>

<script>
const tops = {top_json};
const bottoms = {bottom_json};

function makeCard(item, type) {{
    const card = document.createElement("div");
    card.className = "card";
    card.draggable = true;
    card.dataset.type = type;
    card.dataset.src = item.src;
    card.dataset.name = item.name;

    card.innerHTML = `
        <img src="${{item.src}}" alt="">
        <div class="card-name" title="${{item.name}}">${{item.name}}</div>
    `;

    card.addEventListener("dragstart", function(e) {{
        e.dataTransfer.setData(
            "text/plain",
            JSON.stringify({{
                type: type,
                src: item.src,
                name: item.name
            }})
        );
        e.dataTransfer.effectAllowed = "copy";
    }});

    return card;
}}

function renderLibrary(id, items, type) {{
    const el = document.getElementById(id);

    if (!items.length) {{
        el.innerHTML = `
            <div class="empty">
                No ${{type === "top" ? "tops" : "bottoms"}} added yet.<br>
                Upload some above.
            </div>
        `;
        return;
    }}

    items.forEach(item => {{
        el.appendChild(makeCard(item, type));
    }});
}}

function setupDropZone(id, acceptedType) {{
    const zone = document.getElementById(id);

    zone.addEventListener("dragover", function(e) {{
        e.preventDefault();
        zone.classList.add("drag-over");
        e.dataTransfer.dropEffect = "copy";
    }});

    zone.addEventListener("dragleave", function() {{
        zone.classList.remove("drag-over");
    }});

    zone.addEventListener("drop", function(e) {{
        e.preventDefault();
        zone.classList.remove("drag-over");

        try {{
            const data = JSON.parse(
                e.dataTransfer.getData("text/plain")
            );

            if (data.type !== acceptedType) {{
                return;
            }}

            zone.innerHTML = `
                <img src="${{data.src}}" alt="">
                <div class="card-name" title="${{data.name}}">
                    ${{data.name}}
                </div>
            `;
        }} catch (err) {{
            console.error(err);
        }}
    }});
}}

function clearOutfit() {{
    document.getElementById("topDrop").innerHTML = `
        <div class="placeholder">
            👕<br>
            Drag a TOP here<br>
            <small>Upper body</small>
        </div>
    `;

    document.getElementById("bottomDrop").innerHTML = `
        <div class="placeholder">
            👖<br>
            Drag a BOTTOM here<br>
            <small>Lower body</small>
        </div>
    `;
}}

renderLibrary("tops", tops, "top");
renderLibrary("bottoms", bottoms, "bottom");

setupDropZone("topDrop", "top");
setupDropZone("bottomDrop", "bottom");
</script>
</body>
</html>
"""

components.html(
    builder_html,
    height=760,
    scrolling=False
)


# ============================================================
# NEARBY FASHION PLACES API
# ============================================================

st.header("📍 Nearby Fashion Malls")
st.write(
    "Find the nearest shopping malls and see clothing brands/stores "
    "listed around each mall."
)

if st.session_state.weather and st.session_state.city:
    if st.button("🔎 Find Nearby Fashion Malls", use_container_width=True):
        try:
            # The weather lookup already resolved the selected city to coordinates.
            # Resolve coordinates again from the city name so this section stays independent.
            locations = search_location(st.session_state.city.split(",")[0].strip())

            if locations:
                selected_location = locations[0]
                nearby = search_nearby_places(
                    selected_location.get("latitude"),
                    selected_location.get("longitude")
                )
                st.session_state.nearby_places = nearby
            else:
                st.warning("Could not resolve the selected city.")
                st.session_state.nearby_places = []

        except Exception as e:
            st.error(f"Nearby Places API error: {e}")
            st.session_state.nearby_places = []

elif not st.session_state.weather:
    st.info("Enter a city and click **Get Weather** first to use Nearby Fashion Places.")

if st.session_state.nearby_places:
    places = st.session_state.nearby_places
    st.success(f"Found {len(places)} nearby shopping malls.")

    for start in range(0, len(places), 3):
        row = places[start:start + 3]
        cols = st.columns(len(row))

        for col, place in zip(cols, row):
            with col:
                with st.container(border=True):
                    name = place.get("name") or "Unnamed Mall"
                    address = place.get("address") or "Address not available"
                    city = place.get("city") or ""
                    phone = place.get("phone") or ""
                    website = place.get("website") or ""
                    latitude = place.get("latitude")
                    longitude = place.get("longitude")
                    distance_km = place.get("distance_km")
                    clothing_stores = place.get("clothing_stores") or []

                    st.markdown(f"### 🏬 {name}")
                    if distance_km is not None:
                        st.caption(f"Shopping Mall • {distance_km:.1f} km away")
                    else:
                        st.caption("Shopping Mall")
                    st.write(f"📍 {address}{', ' + city if city else ''}")

                    if clothing_stores:
                        st.markdown("**👕 Clothing Brands / Stores**")
                        st.write(" • ".join(clothing_stores))
                    else:
                        st.caption("No clothing brands/stores were listed in OpenStreetMap for this mall.")

                    if phone:
                        st.write(f"📞 {phone}")

                    if latitude is not None and longitude is not None:
                        maps_url = (
                            "https://www.google.com/maps/search/?api=1&query="
                            f"{latitude},{longitude}"
                        )
                        st.link_button("🗺️ Open in Maps", maps_url, use_container_width=True)

                    if website:
                        st.link_button("🌐 Website", website, use_container_width=True)


st.divider()


# ============================================================
# MY WARDROBE COLOR GUIDE
# ============================================================

st.divider()

st.header("🎨 My Wardrobe Color Guide")
st.write(
    "Build a versatile wardrobe with these useful clothing colors. "
    "These are curated closet recommendations — they are not generated "
    "from the uploaded clothing item."
)

WARDROBE_COLORS = {
    "🤍 Essential Basics": [
        ("White", "#FFFFFF"),
        ("Black", "#171717"),
        ("Grey", "#808080"),
        ("Beige", "#D8C3A5"),
        ("Cream", "#F4F0E6"),
        ("Navy", "#1D3557"),
    ],
    "🌸 Everyday / Stylish": [
        ("Light Pink", "#F4B6C2"),
        ("Dusty Pink", "#CFA3A8"),
        ("Burgundy", "#6E2638"),
        ("Olive", "#6B705C"),
        ("Sage", "#87977A"),
        ("Denim Blue", "#4F6F8F"),
        ("Brown", "#795548"),
        ("Camel", "#C19A6B"),
    ],
    "🌈 Statement Colors": [
        ("Mustard", "#C9A227"),
        ("Rust", "#B85C38"),
        ("Terracotta", "#C76D4B"),
        ("Emerald Green", "#00875A"),
        ("Teal", "#008C95"),
        ("Dark Red", "#8B1E2D"),
        ("Royal Blue", "#4169E1"),
        ("Plum", "#5A315D"),
    ],
    "💼 Formal / Meeting": [
        ("Black", "#171717"),
        ("Charcoal", "#36454F"),
        ("Grey", "#808080"),
        ("Navy", "#1D3557"),
        ("White", "#FFFFFF"),
        ("Cream", "#F4F0E6"),
        ("Beige", "#D8C3A5"),
        ("Dark Brown", "#4A3325"),
    ],
    "🌷 Soft / Feminine": [
        ("Blush Pink", "#F3C6D3"),
        ("Dusty Rose", "#C88A9A"),
        ("Lavender", "#B7A4D8"),
        ("Mauve", "#A67C8B"),
        ("Powder Blue", "#B0CBEF"),
        ("Sage", "#87977A"),
        ("Cream", "#F4F0E6"),
    ],
    "🖤 Dark / Rich Colors": [
        ("Black", "#171717"),
        ("Charcoal", "#36454F"),
        ("Burgundy", "#6E2638"),
        ("Dark Navy", "#142B4A"),
        ("Forest Green", "#1F4D3A"),
        ("Plum", "#5A315D"),
        ("Chocolate Brown", "#4A2C20"),
    ],
}

st.subheader("🧺 Colors to Keep in Your Closet")
st.caption(
    "Start with the basics, then add stylish, statement, formal and rich colors "
    "to create more outfit combinations."
)

def render_wardrobe_color(name, hex_value):
    rgb = tuple(int(hex_value[i:i + 2], 16) for i in (1, 3, 5))
    return f"""
    <div style="
        border:1px solid #dddddd;
        border-radius:14px;
        padding:8px;
        background:#ffffff;
        box-shadow:0 3px 10px rgba(0,0,0,.07);
        text-align:center;
        height:100%;
    ">
        <div style="
            height:72px;
            border-radius:10px;
            background:{hex_value};
            border:1px solid rgba(0,0,0,.14);
            margin-bottom:8px;
        "></div>
        <div style="font-weight:700;font-size:13px;">{name}</div>
        <div style="font-size:11px;color:#777;margin-top:3px;">
            {hex_value}
        </div>
        <div style="font-size:10px;color:#999;">
            RGB{rgb}
        </div>
    </div>
    """

for category, colors in WARDROBE_COLORS.items():
    st.markdown(f"### {category}")

    # Six cards per row. The list can be longer and will automatically
    # continue onto additional rows.
    for start in range(0, len(colors), 6):
        row = colors[start:start + 6]
        cols = st.columns(len(row))

        for col, (name, hex_value) in zip(cols, row):
            with col:
                st.markdown(
                    render_wardrobe_color(name, hex_value),
                    unsafe_allow_html=True
                )

    st.write("")

st.info(
    "💡 Tip: Keep more neutral basics (white, black, grey, beige, cream and navy) "
    "and use pink, burgundy, olive, mustard, rust, blue and green as accent colors."
)


# ============================================================
# FOOTER
# ============================================================

st.divider()

st.markdown(
    """
<div style="text-align:center;">

<h3>👗 AI Wardrobe Planner</h3>

AI-powered fashion recommendations using

<strong>
Gemini Vision • RAG • ChromaDB • Dataset Fusion •
Location API • Weather API • SerpApi Product Search • Wardrobe Color Guide • Nearby Places API
</strong>

<br><br>

Developed by <strong>Rehmat Shaikh</strong>

</div>
""",
    unsafe_allow_html=True
)
