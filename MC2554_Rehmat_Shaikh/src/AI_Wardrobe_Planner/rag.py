import os
import re

import pandas as pd

from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document


# ============================================================
# CONFIGURATION
# ============================================================

DATASET_PATH = "data/fused_fashion_dataset_final.csv"
VECTORSTORE_PATH = "vectorstore"

EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

COLLECTION_NAME = "fashion_products"


# ============================================================
# EMBEDDINGS
# ============================================================

def get_embeddings():

    print("Loading embedding model...")

    return HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL
    )


# ============================================================
# DATASET
# ============================================================

def load_dataset():

    if not os.path.exists(DATASET_PATH):
        raise FileNotFoundError(
            f"Fused dataset not found: {DATASET_PATH}"
        )

    print("Loading fused fashion dataset...")

    df = pd.read_csv(DATASET_PATH)

    print(f"Dataset loaded: {len(df)} records")

    return df


# ============================================================
# CREATE DOCUMENTS
# ============================================================

def create_documents(df):

    documents = []

    for _, row in df.iterrows():

        text = str(row.get("text", ""))
        category = str(row.get("category", "Fashion"))
        source = str(row.get("source", "fashion_dataset"))
        image_path = str(row.get("image_path", ""))

        metadata = {
            "source": source,
            "category": category,
            "image_path": image_path
        }

        documents.append(
            Document(
                page_content=text,
                metadata=metadata
            )
        )

    return documents


# ============================================================
# CREATE VECTOR STORE
# ============================================================

def create_vector_store():

    df = load_dataset()

    print(
        f"Creating embeddings for "
        f"{len(df)} documents..."
    )

    documents = create_documents(df)

    embeddings = get_embeddings()

    os.makedirs(
        VECTORSTORE_PATH,
        exist_ok=True
    )

    vectorstore = Chroma.from_documents(
        documents=documents,
        embedding=embeddings,
        collection_name=COLLECTION_NAME,
        persist_directory=VECTORSTORE_PATH
    )

    print("=" * 50)

    print(
        f"Vector database created with "
        f"{len(documents)} records."
    )

    print(
        f"Collection: {COLLECTION_NAME}"
    )

    print("=" * 50)

    return vectorstore


# ============================================================
# LOAD VECTOR STORE
# ============================================================

def get_vector_store():

    embeddings = get_embeddings()

    return Chroma(
        collection_name=COLLECTION_NAME,
        persist_directory=VECTORSTORE_PATH,
        embedding_function=embeddings
    )


# ============================================================
# TEXT HELPERS
# ============================================================

def normalize_text(text):

    if text is None:
        return ""

    text = str(text).lower().strip()

    text = text.replace("_", " ")
    text = text.replace("-", " ")

    text = re.sub(r"\s+", " ", text)

    return text


def contains_keyword(text, keyword):

    text = normalize_text(text)
    keyword = normalize_text(keyword)

    if not keyword:
        return False

    pattern = r"\b" + re.escape(keyword) + r"\b"

    return re.search(pattern, text) is not None


def contains_any(text, keywords):

    return any(
        contains_keyword(text, keyword)
        for keyword in keywords
    )


# ============================================================
# QUERY UNDERSTANDING
# ============================================================

COLOR_KEYWORDS = [
    "black",
    "white",
    "red",
    "blue",
    "green",
    "yellow",
    "orange",
    "pink",
    "purple",
    "violet",
    "brown",
    "grey",
    "gray",
    "navy",
    "maroon",
    "beige",
    "cream",
    "silver",
    "gold",
    "olive",
    "teal"
]


CLOTHING_KEYWORDS = [
    "shirt",
    "shirts",
    "tshirt",
    "tshirts",
    "t shirt",
    "top",
    "tops",
    "sweater",
    "sweaters",
    "sweatshirt",
    "sweatshirts",
    "hoodie",
    "hoodies",
    "jacket",
    "jackets",
    "blazer",
    "blazers",
    "coat",
    "coats",
    "jeans",
    "trousers",
    "pants",
    "shorts",
    "dress",
    "dresses",
    "skirt",
    "skirts",
    "kurta",
    "kurtas",
    "saree",
    "sarees",
    "shoes",
    "sneakers",
    "sandals",
    "heels",
    "boots",
    "flats"
]


def extract_query_colors(query):

    query = normalize_text(query)

    found = []

    for color in COLOR_KEYWORDS:

        if contains_keyword(query, color):

            normalized = (
                "grey"
                if color == "gray"
                else color
            )

            if normalized not in found:
                found.append(normalized)

    return found


def extract_query_clothing(query):

    query = normalize_text(query)

    found = []

    mappings = {
        "shirts": "shirt",
        "tshirts": "tshirt",
        "t shirt": "tshirt",
        "tops": "top",
        "sweaters": "sweater",
        "sweatshirts": "sweatshirt",
        "hoodies": "hoodie",
        "jackets": "jacket",
        "blazers": "blazer",
        "coats": "coat",
        "dresses": "dress",
        "skirts": "skirt",
        "kurtas": "kurta",
        "sarees": "saree"
    }

    for item in CLOTHING_KEYWORDS:

        if contains_keyword(query, item):

            normalized = mappings.get(
                item,
                item
            )

            if normalized not in found:
                found.append(normalized)

    return found


# ============================================================
# OCCASION DETECTION
# ============================================================

OCCASION_KEYWORDS = {

    "office": [
        "office",
        "work",
        "workplace",
        "professional",
        "business",
        "corporate"
    ],

    "college": [
        "college",
        "university",
        "campus",
        "class",
        "classes",
        "lecture"
    ],

    "casual": [
        "casual",
        "everyday",
        "daily",
        "regular"
    ],

    "party": [
        "party",
        "club",
        "night out",
        "celebration"
    ],

    "wedding": [
        "wedding",
        "marriage",
        "reception",
        "engagement"
    ],

    "travel": [
        "travel",
        "travelling",
        "traveling",
        "trip",
        "vacation",
        "holiday"
    ],

    "date": [
        "date",
        "date night"
    ]
}


def infer_occasion_from_query(query):

    query = normalize_text(query)

    if not query:
        return None

    for occasion, keywords in OCCASION_KEYWORDS.items():

        for keyword in keywords:

            if contains_keyword(
                query,
                keyword
            ):
                return occasion

    return None


# ============================================================
# KNOWLEDGE QUERY DETECTION
# ============================================================

KNOWLEDGE_QUERY_KEYWORDS = [

    "what colors",
    "which colors",
    "color combination",
    "color combinations",
    "colors go well",
    "colors match",
    "matching colors",
    "color matching",

    "what should i wear",
    "how should i dress",

    "fashion tips",
    "fashion advice",

    "styling tips",
    "styling advice",

    "what goes with",
    "what matches",

    "how to style",
    "best color combination",
    "best color combinations",

    "fashion rules",
    "fashion guide",
    "clothing guide"
]


def is_knowledge_query(query):

    query = normalize_text(query)

    if not query:
        return False

    return any(
        phrase in query
        for phrase in KNOWLEDGE_QUERY_KEYWORDS
    )


# ============================================================
# METADATA HELPERS
# ============================================================

def get_category(doc):

    metadata = getattr(
        doc,
        "metadata",
        {}
    )

    if not isinstance(metadata, dict):
        metadata = {}

    return normalize_text(
        metadata.get(
            "category",
            ""
        )
    )


def get_document_text(doc):

    return normalize_text(
        getattr(
            doc,
            "page_content",
            ""
        )
    )


def get_document_content(doc):

    return (
        get_document_text(doc)
        + " "
        + get_category(doc)
    )


def get_image_path(doc):

    metadata = getattr(
        doc,
        "metadata",
        {}
    )

    if not isinstance(metadata, dict):
        return ""

    path = metadata.get(
        "image_path",
        ""
    )

    if path is None:
        return ""

    path = str(path).strip()

    if path.lower() in [
        "",
        "nan",
        "none"
    ]:
        return ""

    return path


# ============================================================
# COLOR DETECTION
# ============================================================

def extract_document_colors(doc):

    text = get_document_content(doc)

    found = []

    for color in COLOR_KEYWORDS:

        if contains_keyword(
            text,
            color
        ):

            normalized = (
                "grey"
                if color == "gray"
                else color
            )

            if normalized not in found:
                found.append(normalized)

    return found


# ============================================================
# GENDER
# ============================================================

MALE_KEYWORDS = [
    "men",
    "male",
    "man",
    "boys",
    "boy",
    "mens",
    "men's",
    "menswear"
]


FEMALE_KEYWORDS = [
    "women",
    "woman",
    "female",
    "girls",
    "girl",
    "womens",
    "women's",
    "womenswear"
]


def gender_matches(doc, gender):

    gender = normalize_text(
        gender
    )

    if not gender:
        return True

    if gender in [
        "unisex",
        "any"
    ]:
        return True

    text = get_document_content(doc)

    has_male = contains_any(
        text,
        MALE_KEYWORDS
    )

    has_female = contains_any(
        text,
        FEMALE_KEYWORDS
    )

    if gender == "male":

        if has_female and not has_male:
            return False

        return True

    if gender == "female":

        if has_male and not has_female:
            return False

        return True

    return True


# ============================================================
# SEASON
# ============================================================

WINTER_POSITIVE = [
    "winter",
    "cold",
    "jacket",
    "coat",
    "overcoat",
    "sweater",
    "sweatshirt",
    "hoodie",
    "cardigan",
    "blazer",
    "thermal",
    "wool",
    "fleece",
    "warm",
    "layer",
    "layered",
    "pullover",
    "long sleeve",
    "full sleeve",
    "trouser",
    "trousers",
    "pants",
    "jeans",
    "boots"
]


WINTER_NEGATIVE = [
    "shorts",
    "flip flops",
    "flip flop",
    "tank top",
    "tank",
    "sleeveless",
    "swimwear",
    "swimsuit",
    "bikini",
    "beachwear",
    "beach",
    "board shorts"
]


SUMMER_POSITIVE = [
    "summer",
    "hot",
    "heat",
    "lightweight",
    "light",
    "cotton",
    "shorts",
    "tank top",
    "tank",
    "sleeveless",
    "crop top",
    "t shirt",
    "tshirt",
    "shirt",
    "top",
    "dress",
    "skirt",
    "sandals",
    "flip flops",
    "linen",
    "short sleeve"
]


SUMMER_NEGATIVE = [
    "heavy coat",
    "overcoat",
    "thick coat",
    "heavy sweater",
    "thermal",
    "heavy wool",
    "fur",
    "puffer jacket"
]


MONSOON_POSITIVE = [
    "monsoon",
    "rain",
    "rainy",
    "waterproof",
    "water resistant",
    "quick dry",
    "lightweight",
    "windbreaker",
    "raincoat",
    "rain jacket",
    "boots",
    "sneakers",
    "light layer",
    "synthetic"
]


MONSOON_NEGATIVE = [
    "heavy wool",
    "thick coat",
    "fur",
    "suede",
    "heavy sweater",
    "winter coat",
    "snow boots"
]


def infer_season_from_weather(weather):

    weather = normalize_text(
        weather
    )

    if not weather:
        return None

    if contains_any(
        weather,
        [
            "snow",
            "snowing",
            "freezing",
            "very cold",
            "cold",
            "winter",
            "chilly",
            "low temperature"
        ]
    ):
        return "winter"

    if contains_any(
        weather,
        [
            "rain",
            "raining",
            "rainy",
            "showers",
            "thunderstorm",
            "monsoon",
            "wet"
        ]
    ):
        return "monsoon"

    if contains_any(
        weather,
        [
            "hot",
            "heat",
            "sunny",
            "humid",
            "summer",
            "high temperature"
        ]
    ):
        return "summer"

    return None


# ============================================================
# SEASON SCORE
# ============================================================

def season_score(doc, season):

    season = normalize_text(
        season
    )

    if not season:
        return 0

    text = get_document_content(doc)

    score = 0

    if season == "winter":

        for keyword in WINTER_POSITIVE:

            if contains_keyword(
                text,
                keyword
            ):
                score += 4

        for keyword in WINTER_NEGATIVE:

            if contains_keyword(
                text,
                keyword
            ):
                score -= 20

    elif season == "summer":

        for keyword in SUMMER_POSITIVE:

            if contains_keyword(
                text,
                keyword
            ):
                score += 4

        for keyword in SUMMER_NEGATIVE:

            if contains_keyword(
                text,
                keyword
            ):
                score -= 15

    elif season == "monsoon":

        for keyword in MONSOON_POSITIVE:

            if contains_keyword(
                text,
                keyword
            ):
                score += 4

        for keyword in MONSOON_NEGATIVE:

            if contains_keyword(
                text,
                keyword
            ):
                score -= 15

    return score


# ============================================================
# OCCASION PREFERENCES
# ============================================================

OCCASION_PREFERENCES = {

    "office": [
        "shirts",
        "formal shirts",
        "blazers",
        "trousers",
        "formal shoes",
        "dress shoes",
        "suit",
        "coats",
        "sweaters"
    ],

    "college": [
        "shirts",
        "tshirts",
        "tops",
        "jeans",
        "sneakers",
        "hoodies"
    ],

    "casual": [
        "shirts",
        "tshirts",
        "tops",
        "jeans",
        "sneakers",
        "hoodies",
        "sweatshirts"
    ],

    "party": [
        "shirts",
        "dresses",
        "heels",
        "blazers",
        "jackets",
        "tops"
    ],

    "wedding": [
        "sarees",
        "kurtas",
        "dresses",
        "blazers",
        "heels",
        "formal shoes"
    ],

    "travel": [
        "shirts",
        "tshirts",
        "jeans",
        "sneakers",
        "hoodies"
    ],

    "date": [
        "shirts",
        "dresses",
        "jeans",
        "heels",
        "tops",
        "jackets"
    ]
}


def occasion_score(doc, occasion):

    occasion = normalize_text(
        occasion
    )

    if not occasion:
        return 0

    category = get_category(doc)
    text = get_document_content(doc)

    score = 0

    preferred = OCCASION_PREFERENCES.get(
        occasion,
        []
    )

    for keyword in preferred:

        if (
            contains_keyword(
                category,
                keyword
            )
            or
            contains_keyword(
                text,
                keyword
            )
        ):
            score += 5

    if occasion == "office":

        if contains_any(
            text,
            [
                "shorts",
                "flip flops",
                "swimwear",
                "beachwear",
                "sportswear"
            ]
        ):
            score -= 20

    return score


# ============================================================
# STYLE
# ============================================================

STYLE_KEYWORDS = {

    "casual": [
        "casual",
        "jeans",
        "tshirt",
        "t shirt",
        "sneakers",
        "hoodie",
        "sweatshirt"
    ],

    "formal": [
        "formal",
        "blazer",
        "shirt",
        "trousers",
        "formal shoes",
        "dress shoes",
        "suit"
    ],

    "streetwear": [
        "street",
        "oversized",
        "hoodie",
        "sneakers",
        "graphic"
    ],

    "minimalist": [
        "minimal",
        "solid",
        "simple",
        "plain"
    ],

    "business casual": [
        "business",
        "casual",
        "shirt",
        "trousers",
        "blazer"
    ],

    "traditional": [
        "traditional",
        "kurta",
        "saree",
        "ethnic"
    ],

    "luxury": [
        "premium",
        "luxury",
        "designer",
        "leather",
        "elegant"
    ]
}


def style_score(doc, style):

    style = normalize_text(
        style
    )

    if not style:
        return 0

    text = get_document_content(doc)

    score = 0

    for keyword in STYLE_KEYWORDS.get(
        style,
        []
    ):

        if contains_keyword(
            text,
            keyword
        ):
            score += 3

    return score


# ============================================================
# CATEGORY GROUPS
# ============================================================

CATEGORY_GROUPS = {

    "top": [
        "shirts",
        "tshirts",
        "tops",
        "blouses",
        "tunics",
        "polos",
        "sweaters",
        "sweatshirts",
        "hoodies",
        "jackets",
        "blazers",
        "coats"
    ],

    "bottom": [
        "jeans",
        "trousers",
        "pants",
        "shorts",
        "skirts",
        "leggings",
        "capris"
    ],

    "dress": [
        "dresses",
        "sarees",
        "jumpsuits"
    ],

    "shoes": [
        "casual shoes",
        "formal shoes",
        "sports shoes",
        "sneakers",
        "sandals",
        "heels",
        "flats",
        "boots",
        "flip flops"
    ],

    "accessory": [
        "watches",
        "belts",
        "wallets",
        "handbags",
        "backpacks",
        "sunglasses",
        "earrings",
        "perfume and body mist",
        "deodorant"
    ]
}


def get_category_group(category):

    category = normalize_text(
        category
    )

    for group, categories in CATEGORY_GROUPS.items():

        for item in categories:

            if category == normalize_text(
                item
            ):
                return group

    return "other"


# ============================================================
# CATEGORY SCORE
# ============================================================

def category_score(doc, query):

    query = normalize_text(
        query
    )

    category = get_category(doc)
    text = get_document_text(doc)

    score = 0

    if category and category in query:
        score += 10

    if category and category in text:
        score += 2

    return score


# ============================================================
# OUTFIT CATEGORY PRIORITY
# ============================================================

def outfit_category_score(
    doc,
    occasion=None,
    season=None
):

    category = get_category(doc)

    group = get_category_group(
        category
    )

    occasion = normalize_text(
        occasion
    )

    season = normalize_text(
        season
    )

    score = 0

    if occasion == "office":

        priority = {
            "top": 10,
            "bottom": 10,
            "shoes": 8,
            "accessory": 3,
            "dress": 5
        }

        score += priority.get(
            group,
            0
        )

    elif occasion == "casual":

        priority = {
            "top": 8,
            "bottom": 8,
            "shoes": 7,
            "accessory": 3,
            "dress": 5
        }

        score += priority.get(
            group,
            0
        )

    elif occasion == "college":

        priority = {
            "top": 8,
            "bottom": 8,
            "shoes": 8,
            "accessory": 3
        }

        score += priority.get(
            group,
            0
        )

    elif occasion == "party":

        priority = {
            "top": 8,
            "bottom": 7,
            "shoes": 8,
            "dress": 10,
            "accessory": 5
        }

        score += priority.get(
            group,
            0
        )

    if season == "winter":

        winter_categories = [
            "jackets",
            "sweaters",
            "sweatshirts",
            "hoodies",
            "coats",
            "blazers",
            "jeans",
            "trousers",
            "boots"
        ]

        if category in winter_categories:
            score += 8

    if season == "summer":

        summer_categories = [
            "tshirts",
            "shirts",
            "tops",
            "shorts",
            "sandals",
            "dresses",
            "skirts"
        ]

        if category in summer_categories:
            score += 8

    if season == "monsoon":

        monsoon_categories = [
            "jackets",
            "shirts",
            "tshirts",
            "jeans",
            "trousers",
            "sneakers",
            "boots"
        ]

        if category in monsoon_categories:
            score += 8

    return score


# ============================================================
# HARD UNSUITABLE FILTER
# ============================================================

def unsuitable_item(
    doc,
    season=None,
    occasion=None,
    gender=None
):

    text = get_document_content(
        doc
    )

    season = normalize_text(
        season
    )

    occasion = normalize_text(
        occasion
    )

    # GENDER FILTER

    if gender and not gender_matches(
        doc,
        gender
    ):
        return True

    # SEASON FILTER

    if season == "winter":

        if contains_any(
            text,
            WINTER_NEGATIVE
        ):
            return True

    elif season == "summer":

        if contains_any(
            text,
            SUMMER_NEGATIVE
        ):
            return True

    elif season == "monsoon":

        if contains_any(
            text,
            MONSOON_NEGATIVE
        ):
            return True

    # OFFICE FILTER

    if occasion == "office":

        if contains_any(
            text,
            [
                "shorts",
                "flip flops",
                "swimwear",
                "swimsuit",
                "beachwear"
            ]
        ):
            return True

    return False


# ============================================================
# STRONG CATEGORY FILTER
# ============================================================

def category_allowed(
    doc,
    occasion=None,
    season=None
):

    category = get_category(
        doc
    )

    occasion = normalize_text(
        occasion
    )

    season = normalize_text(
        season
    )

    if occasion == "office":

        allowed_categories = [
            "shirts",
            "formal shirts",
            "blazers",
            "trousers",
            "formal shoes",
            "dress shoes",
            "suits",
            "coats",
            "sweaters"
        ]

        if category in allowed_categories:
            return True

        if category in [
            "tshirts",
            "shorts",
            "flip flops",
            "sports shoes",
            "sportswear",
            "swimwear",
            "sandals",
            "casual shoes",
            "hoodies"
        ]:
            return False

        return False

    if season == "winter":

        if category in [
            "shorts",
            "flip flops",
            "swimwear",
            "tank tops",
            "crop tops"
        ]:
            return False

    if season == "summer":

        if category in [
            "heavy coats",
            "overcoats",
            "winter coats"
        ]:
            return False

    return True


# ============================================================
# QUERY MATCH SCORE
# ============================================================

def query_match_score(
    doc,
    query_colors,
    query_clothing
):

    category = get_category(
        doc
    )

    document_colors = extract_document_colors(
        doc
    )

    score = 0

    # --------------------------------------------------------
    # COLOR
    # --------------------------------------------------------

    if query_colors:

        color_matches = 0

        for color in query_colors:

            if color in document_colors:
                color_matches += 1

        if color_matches == len(
            query_colors
        ):
            score += 35

        elif color_matches > 0:
            score += 15

        else:
            score -= 25

    # --------------------------------------------------------
    # CLOTHING
    # --------------------------------------------------------

    if query_clothing:

        clothing_match = False

        category_matches = {

            "shirt": [
                "shirts"
            ],

            "tshirt": [
                "tshirts"
            ],

            "top": [
                "tops"
            ],

            "sweater": [
                "sweaters"
            ],

            "sweatshirt": [
                "sweatshirts"
            ],

            "hoodie": [
                "hoodies"
            ],

            "jacket": [
                "jackets"
            ],

            "blazer": [
                "blazers"
            ],

            "coat": [
                "coats"
            ],

            "jeans": [
                "jeans"
            ],

            "trousers": [
                "trousers",
                "pants"
            ],

            "pants": [
                "trousers",
                "pants"
            ],

            "shorts": [
                "shorts"
            ],

            "dress": [
                "dresses"
            ],

            "skirt": [
                "skirts"
            ],

            "kurta": [
                "kurtas"
            ],

            "saree": [
                "sarees"
            ]
        }

        for item in query_clothing:

            if item in category_matches:

                if category in category_matches[
                    item
                ]:
                    clothing_match = True

            elif item in [
                "shoes",
                "sneakers",
                "sandals",
                "heels",
                "boots",
                "flats"
            ]:

                if item in category:

                    clothing_match = True

        if clothing_match:
            score += 30

        else:
            score -= 10

    return score


# ============================================================
# DUPLICATE REMOVAL
# ============================================================

def remove_duplicate_documents(
    scored_documents
):

    unique_documents = []

    seen_image_paths = set()
    seen_products = set()

    for score, doc in scored_documents:

        image_path = get_image_path(
            doc
        )

        text = normalize_text(
            getattr(
                doc,
                "page_content",
                ""
            )
        )

        category = get_category(
            doc
        )

        # ----------------------------------------------------
        # IMAGE DUPLICATE
        # ----------------------------------------------------

        if image_path:

            image_key = normalize_text(
                image_path
            )

            if image_key in seen_image_paths:
                continue

            seen_image_paths.add(
                image_key
            )

        else:

            # ------------------------------------------------
            # PDF / TEXT DUPLICATE
            # ------------------------------------------------

            product_key = (
                category,
                text[:500]
            )

            if product_key in seen_products:
                continue

            seen_products.add(
                product_key
            )

        unique_documents.append(
            (
                score,
                doc
            )
        )

    return unique_documents


# ============================================================
# PDF KNOWLEDGE DETECTION
# ============================================================

PDF_KNOWLEDGE_KEYWORDS = [

    "pdf knowledge",
    "mens clothing guide",
    "womens fashion guide",
    "business casual guide",
    "color matching guide",
    "seasonal clothing guide",
    "fashion guide"
]


def is_pdf_knowledge_document(doc):

    metadata = getattr(
        doc,
        "metadata",
        {}
    )

    if not isinstance(
        metadata,
        dict
    ):
        metadata = {}

    source = normalize_text(
        metadata.get(
            "source",
            ""
        )
    )

    category = normalize_text(
        metadata.get(
            "category",
            ""
        )
    )

    text = get_document_text(
        doc
    )

    combined = (
        source
        + " "
        + category
        + " "
        + text[:500]
    )

    return any(
        keyword in combined
        for keyword in PDF_KNOWLEDGE_KEYWORDS
    )


# ============================================================
# RETRIEVE DOCUMENTS
# ============================================================

def retrieve_documents(
    query,
    k=10,
    clothing_analysis=None,
    occasion=None,
    season=None,
    gender=None,
    style=None,
    weather=None
):

    vectorstore = get_vector_store()

    # ========================================================
    # WEATHER → SEASON
    # ========================================================

    if not season and weather:

        season = infer_season_from_weather(
            weather
        )

        if season:

            print(
                f"Weather detected: {weather}"
            )

            print(
                f"Inferred season: {season}"
            )

    # ========================================================
    # AUTOMATIC OCCASION DETECTION
    # ========================================================

    if not occasion:

        occasion = infer_occasion_from_query(
            query
        )

    # ========================================================
    # QUERY EXTRACTION
    # ========================================================

    query_colors = extract_query_colors(
        query
    )

    query_clothing = extract_query_clothing(
        query
    )

    # ========================================================
    # KNOWLEDGE QUERY
    # ========================================================

    knowledge_query = is_knowledge_query(
        query
    )

    print(
        "Detected occasion:",
        occasion
    )

    print(
        "Requested colors:",
        query_colors
    )

    print(
        "Requested clothing:",
        query_clothing
    )

    print(
        "Knowledge query:",
        knowledge_query
    )

    print(
        "Detected season:",
        season
    )

    print(
        "Detected gender:",
        gender
    )

    print(
        "Detected style:",
        style
    )

    # ========================================================
    # BUILD ENHANCED QUERY
    # ========================================================

    query_parts = [
        str(query)
    ]

    if clothing_analysis:

        query_parts.append(
            str(clothing_analysis)
        )

    if occasion:

        query_parts.append(
            f"occasion: {occasion}"
        )

    if season:

        query_parts.append(
            f"season: {season}"
        )

    if weather:

        query_parts.append(
            f"weather: {weather}"
        )

    if gender:

        query_parts.append(
            f"gender: {gender}"
        )

    if style:

        query_parts.append(
            f"style: {style}"
        )

    if knowledge_query:

        query_parts.append(
            "fashion knowledge"
        )

    enhanced_query = " ".join(
        query_parts
    )

    print("=" * 60)

    print(
        "RAG SEARCH"
    )

    print("=" * 60)

    print(
        "Query:",
        enhanced_query
    )

    print(
        "Season:",
        season
    )

    print(
        "Weather:",
        weather
    )

    print(
        "Gender:",
        gender
    )

    print(
        "Occasion:",
        occasion
    )

    print(
        "Style:",
        style
    )

    # ========================================================
    # SEMANTIC SEARCH
    # ========================================================

    retrieval_k = max(
        k * 20,
        200
    )

    try:

        documents = vectorstore.similarity_search(
            enhanced_query,
            k=retrieval_k
        )

    except Exception as e:

        print(
            f"Vector search failed: {e}"
        )

        return []

    if not documents:
        return []

    # ========================================================
    # SCORE DOCUMENTS
    # ========================================================

    scored_documents = []

    for index, doc in enumerate(
        documents
    ):

        # ----------------------------------------------------
        # HARD FILTER
        # ----------------------------------------------------

        if unsuitable_item(
            doc,
            season=season,
            occasion=occasion,
            gender=gender
        ):
            continue

        # ----------------------------------------------------
        # CATEGORY FILTER
        # ----------------------------------------------------

        if not category_allowed(
            doc,
            occasion=occasion,
            season=season
        ):
            continue

        # ----------------------------------------------------
        # BASE SEMANTIC SCORE
        # ----------------------------------------------------

        score = max(
            0,
            retrieval_k - index
        ) * 0.10

        # ----------------------------------------------------
        # QUERY MATCH
        # ----------------------------------------------------

        score += query_match_score(
            doc,
            query_colors,
            query_clothing
        )

        # ----------------------------------------------------
        # PDF KNOWLEDGE
        # ----------------------------------------------------

        is_pdf_knowledge = (
            is_pdf_knowledge_document(
                doc
            )
        )

        if is_pdf_knowledge:

            if knowledge_query:

                # General knowledge question:
                # strongly prioritize PDF knowledge.
                score += 100

            else:

                # Product query:
                # allow PDF knowledge but don't let it
                # dominate actual products.
                score += 25

        elif knowledge_query:

            # Random products should not dominate
            # a knowledge-based fashion question.
            score -= 40

        # ----------------------------------------------------
        # GENDER
        # ----------------------------------------------------

        if gender and gender_matches(
            doc,
            gender
        ):
            score += 15

        # ----------------------------------------------------
        # SEASON
        # ----------------------------------------------------

        if season:

            score += season_score(
                doc,
                season
            )

        # ----------------------------------------------------
        # OCCASION
        # ----------------------------------------------------

        if occasion:

            score += occasion_score(
                doc,
                occasion
            )

        # ----------------------------------------------------
        # STYLE
        # ----------------------------------------------------

        if style:

            score += style_score(
                doc,
                style
            )

        # ----------------------------------------------------
        # CATEGORY
        # ----------------------------------------------------

        score += category_score(
            doc,
            query
        )

        # ----------------------------------------------------
        # OUTFIT TYPE
        # ----------------------------------------------------

        score += outfit_category_score(
            doc,
            occasion=occasion,
            season=season
        )

        scored_documents.append(
            (
                score,
                doc
            )
        )

    # ========================================================
    # SORT
    # ========================================================

    scored_documents.sort(
        key=lambda x: x[0],
        reverse=True
    )

    # ========================================================
    # REMOVE DUPLICATES
    # ========================================================

    before_duplicates = len(
        scored_documents
    )

    scored_documents = (
        remove_duplicate_documents(
            scored_documents
        )
    )

    after_duplicates = len(
        scored_documents
    )

    removed_duplicates = (
        before_duplicates
        - after_duplicates
    )

    if removed_duplicates > 0:

        print(
            f"Removed {removed_duplicates} "
            f"duplicate products."
        )

    # ========================================================
    # DIVERSITY
    # ========================================================

    final_documents = []

    category_counts = {}

    for score, doc in scored_documents:

        category = get_category(
            doc
        )

        if category:

            count = category_counts.get(
                category,
                0
            )

            # Maximum 4 same-category
            # results for normal queries.
            #
            # Knowledge queries are allowed
            # to return multiple PDF pages.

            if (
                not knowledge_query
                and count >= 4
            ):
                continue

            category_counts[
                category
            ] = count + 1

        final_documents.append(
            doc
        )

        if len(final_documents) >= k:
            break

    # ========================================================
    # OUTPUT
    # ========================================================

    print("=" * 60)

    print(
        f"Retrieved {len(final_documents)} "
        f"unique filtered documents."
    )

    print("=" * 60)

    for i, doc in enumerate(
        final_documents
    ):

        print(
            f"\nResult {i + 1}:"
        )

        print(
            "Category:",
            get_category(doc)
        )

        print(
            "Group:",
            get_category_group(
                get_category(doc)
            )
        )

        print(
            "Colors:",
            extract_document_colors(
                doc
            )
        )

        print(
            "Image:",
            get_image_path(doc)
        )

        print(
            "PDF Knowledge:",
            is_pdf_knowledge_document(
                doc
            )
        )

        print(
            "Metadata:",
            getattr(
                doc,
                "metadata",
                {}
            )
        )

    return final_documents


# ============================================================
# SIMPLE SEARCH
# ============================================================

def search_fashion(
    query,
    k=10
):

    vectorstore = get_vector_store()

    return vectorstore.similarity_search(
        query,
        k=k
    )