def parse_analysis(text):
    """
    Parse Gemini clothing analysis text into a dictionary.
    """

    details = {}

    if not text:
        return details

    for line in text.splitlines():

        line = line.strip()

        if not line or ":" not in line:
            continue

        key, value = line.split(":", 1)

        key = key.strip()
        value = value.strip()

        if key in [
            "Clothing Type",
            "Color",
            "Pattern",
            "Material",
            "Style",
            "Season",
            "Occasion"
        ]:
            details[key] = value

    return details