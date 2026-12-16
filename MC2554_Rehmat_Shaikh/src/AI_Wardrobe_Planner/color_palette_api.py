import re


def _normalize_color(color):
    return str(color or "").strip().lower()


def _palette_for_color(color):
    c = _normalize_color(color)

    # Blue / denim family — especially suitable for the user's jeans example.
    if any(k in c for k in ["blue", "denim", "navy", "indigo"]):
        return {
            "family": "Blue / Denim",
            "matching": [
                ("Cream", "#F5F0E6"),
                ("Camel", "#C19A6B"),
                ("Olive", "#6B705C"),
                ("Rust", "#B85C38"),
                ("Navy", "#1D3557"),
                ("White", "#FFFFFF"),
            ],
            "complementary": [
                ("Terracotta", "#C76D4B"),
                ("Burnt Orange", "#B95D24"),
                ("Mustard", "#C9A227"),
                ("Warm Brown", "#7A5230"),
                ("Coral", "#D97967"),
            ],
            "neutral": [
                ("Ivory", "#F4F0E6"),
                ("Taupe", "#A89F91"),
                ("Beige", "#D8C3A5"),
                ("Charcoal", "#36454F"),
                ("Black", "#171717"),
            ],
            "warm": [
                ("Camel", "#C19A6B"),
                ("Rust", "#B85C38"),
                ("Mustard", "#C9A227"),
                ("Terracotta", "#C76D4B"),
            ],
            "cool": [
                ("Navy", "#1D3557"),
                ("Slate Blue", "#566172"),
                ("Sage", "#87977A"),
                ("Dusty Blue", "#8CA9BF"),
            ],
            "harmony": [
                ("Denim Blue", "#4F6D8A"),
                ("Ivory", "#F4F0E6"),
                ("Olive", "#6B705C"),
                ("Camel", "#C19A6B"),
                ("Rust", "#B85C38"),
                ("Gold", "#C7A34B"),
            ],
        }

    if any(k in c for k in ["green", "olive", "sage", "mint"]):
        return {
            "family": "Green / Earthy",
            "matching": [("Ivory", "#F4F0E6"), ("Cream", "#F5F0E6"), ("Camel", "#C19A6B"), ("Chocolate", "#5A3E36"), ("Navy", "#1D3557"), ("Blush", "#D9A6A1")],
            "complementary": [("Rust", "#B85C38"), ("Terracotta", "#C76D4B"), ("Burgundy", "#6E2638"), ("Burnt Orange", "#B95D24"), ("Dusty Rose", "#C58C8A")],
            "neutral": [("Ivory", "#F4F0E6"), ("Taupe", "#A89F91"), ("Beige", "#D8C3A5"), ("Charcoal", "#36454F"), ("Black", "#171717")],
            "warm": [("Camel", "#C19A6B"), ("Rust", "#B85C38"), ("Terracotta", "#C76D4B"), ("Mustard", "#C9A227")],
            "cool": [("Navy", "#1D3557"), ("Slate", "#566172"), ("Dusty Blue", "#8CA9BF"), ("Lavender", "#A99BB8")],
            "harmony": [("Sage", "#87977A"), ("Cream", "#F5F0E6"), ("Camel", "#C19A6B"), ("Rust", "#B85C38"), ("Navy", "#1D3557"), ("Gold", "#C7A34B")],
        }

    if any(k in c for k in ["red", "burgundy", "maroon", "wine"]):
        return {
            "family": "Red / Burgundy",
            "matching": [("Ivory", "#F4F0E6"), ("Camel", "#C19A6B"), ("Navy", "#1D3557"), ("Charcoal", "#36454F"), ("Blush", "#D9A6A1"), ("Olive", "#6B705C")],
            "complementary": [("Sage", "#87977A"), ("Forest Green", "#355E3B"), ("Dusty Green", "#71816B"), ("Cream", "#F5F0E6"), ("Muted Teal", "#4F7773")],
            "neutral": [("Ivory", "#F4F0E6"), ("Taupe", "#A89F91"), ("Beige", "#D8C3A5"), ("Charcoal", "#36454F"), ("Black", "#171717")],
            "warm": [("Camel", "#C19A6B"), ("Terracotta", "#C76D4B"), ("Warm Beige", "#CDB79E"), ("Gold", "#C7A34B")],
            "cool": [("Navy", "#1D3557"), ("Slate", "#566172"), ("Dusty Blue", "#8CA9BF"), ("Sage", "#87977A")],
            "harmony": [("Burgundy", "#6E2638"), ("Ivory", "#F4F0E6"), ("Olive", "#6B705C"), ("Camel", "#C19A6B"), ("Navy", "#1D3557"), ("Gold", "#C7A34B")],
        }

    if any(k in c for k in ["pink", "rose", "magenta", "fuchsia"]):
        return {
            "family": "Pink / Rose",
            "matching": [("Ivory", "#F4F0E6"), ("Chocolate", "#5A3E36"), ("Navy", "#1D3557"), ("Sage", "#87977A"), ("Taupe", "#A89F91"), ("Burgundy", "#6E2638")],
            "complementary": [("Olive", "#6B705C"), ("Sage", "#87977A"), ("Forest Green", "#355E3B"), ("Muted Teal", "#4F7773"), ("Khaki", "#B3AA83")],
            "neutral": [("Ivory", "#F4F0E6"), ("Beige", "#D8C3A5"), ("Taupe", "#A89F91"), ("Charcoal", "#36454F"), ("Black", "#171717")],
            "warm": [("Camel", "#C19A6B"), ("Terracotta", "#C76D4B"), ("Soft Brown", "#8B6F5A"), ("Gold", "#C7A34B")],
            "cool": [("Navy", "#1D3557"), ("Slate Blue", "#566172"), ("Dusty Blue", "#8CA9BF"), ("Lavender", "#A99BB8")],
            "harmony": [("Dusty Rose", "#C58C8A"), ("Ivory", "#F4F0E6"), ("Sage", "#87977A"), ("Navy", "#1D3557"), ("Camel", "#C19A6B"), ("Burgundy", "#6E2638")],
        }

    if any(k in c for k in ["brown", "beige", "tan", "camel", "khaki"]):
        return {
            "family": "Brown / Earth Tone",
            "matching": [("Ivory", "#F4F0E6"), ("White", "#FFFFFF"), ("Olive", "#6B705C"), ("Navy", "#1D3557"), ("Burgundy", "#6E2638"), ("Dusty Blue", "#8CA9BF")],
            "complementary": [("Sage", "#87977A"), ("Muted Teal", "#4F7773"), ("Dusty Blue", "#8CA9BF"), ("Soft Rose", "#C58C8A"), ("Deep Green", "#355E3B")],
            "neutral": [("Ivory", "#F4F0E6"), ("Cream", "#F5F0E6"), ("Taupe", "#A89F91"), ("Charcoal", "#36454F"), ("Black", "#171717")],
            "warm": [("Rust", "#B85C38"), ("Terracotta", "#C76D4B"), ("Mustard", "#C9A227"), ("Camel", "#C19A6B")],
            "cool": [("Navy", "#1D3557"), ("Dusty Blue", "#8CA9BF"), ("Slate", "#566172"), ("Sage", "#87977A")],
            "harmony": [("Camel", "#C19A6B"), ("Ivory", "#F4F0E6"), ("Olive", "#6B705C"), ("Rust", "#B85C38"), ("Navy", "#1D3557"), ("Gold", "#C7A34B")],
        }

    if any(k in c for k in ["black", "charcoal", "grey", "gray", "silver"]):
        return {
            "family": "Black / Charcoal",
            "matching": [("Ivory", "#F4F0E6"), ("Camel", "#C19A6B"), ("Burgundy", "#6E2638"), ("Olive", "#6B705C"), ("Navy", "#1D3557"), ("White", "#FFFFFF")],
            "complementary": [("Terracotta", "#C76D4B"), ("Rust", "#B85C38"), ("Mustard", "#C9A227"), ("Cobalt", "#2855A4"), ("Emerald", "#28735B")],
            "neutral": [("White", "#FFFFFF"), ("Ivory", "#F4F0E6"), ("Taupe", "#A89F91"), ("Grey", "#8B8B8B"), ("Charcoal", "#36454F")],
            "warm": [("Camel", "#C19A6B"), ("Rust", "#B85C38"), ("Mustard", "#C9A227"), ("Burgundy", "#6E2638")],
            "cool": [("Navy", "#1D3557"), ("Cobalt", "#2855A4"), ("Sage", "#87977A"), ("Slate Blue", "#566172")],
            "harmony": [("Charcoal", "#36454F"), ("Ivory", "#F4F0E6"), ("Camel", "#C19A6B"), ("Burgundy", "#6E2638"), ("Olive", "#6B705C"), ("Gold", "#C7A34B")],
        }

    # Warm fallback for unknown colors.
    return {
        "family": "Balanced Fashion",
        "matching": [("Ivory", "#F4F0E6"), ("Navy", "#1D3557"), ("Camel", "#C19A6B"), ("Olive", "#6B705C"), ("Taupe", "#A89F91"), ("Burgundy", "#6E2638")],
        "complementary": [("Rust", "#B85C38"), ("Terracotta", "#C76D4B"), ("Sage", "#87977A"), ("Mustard", "#C9A227"), ("Dusty Blue", "#8CA9BF")],
        "neutral": [("Ivory", "#F4F0E6"), ("Beige", "#D8C3A5"), ("Taupe", "#A89F91"), ("Charcoal", "#36454F"), ("Black", "#171717")],
        "warm": [("Camel", "#C19A6B"), ("Rust", "#B85C38"), ("Terracotta", "#C76D4B"), ("Mustard", "#C9A227")],
        "cool": [("Navy", "#1D3557"), ("Slate", "#566172"), ("Sage", "#87977A"), ("Dusty Blue", "#8CA9BF")],
        "harmony": [("Ivory", "#F4F0E6"), ("Navy", "#1D3557"), ("Olive", "#6B705C"), ("Camel", "#C19A6B"), ("Rust", "#B85C38"), ("Gold", "#C7A34B")],
    }


def _items(pairs):
    return [
        {
            "name": name,
            "hex": hex_value,
            "rgb": [int(hex_value[i:i + 2], 16) for i in (1, 3, 5)],
        }
        for name, hex_value in pairs
    ]


def get_fashion_palette(detected_color=None):
    """
    Create a curated fashion palette based on the color detected by
    Gemini Vision. No random colors are generated.

    Returns named groups used by the Streamlit UI:
    matching, complementary, neutral, warm, cool and harmony.
    """
    palette = _palette_for_color(detected_color)
    return {
        "detected_color": detected_color or "Not detected",
        "family": palette["family"],
        "matching": _items(palette["matching"]),
        "complementary": _items(palette["complementary"]),
        "neutral": _items(palette["neutral"]),
        "warm": _items(palette["warm"]),
        "cool": _items(palette["cool"]),
        "harmony": _items(palette["harmony"]),
    }
