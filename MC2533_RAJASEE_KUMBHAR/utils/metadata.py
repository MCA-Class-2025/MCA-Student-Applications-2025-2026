import re


def detect_category(filename):
    """
    Detect notice category from filename.
    """

    filename = filename.lower()

    categories = {
        "exam": "Exam",
        "assignment": "Assignment",
        "holiday": "Holiday",
        "scholarship": "Scholarship",
        "placement": "Placement",
        "internship": "Internship",
        "admission": "Admission",
        "workshop": "Workshop",
        "fee": "Fee",
        "convocation": "Convocation",
        "calendar": "Academic Calendar"
    }

    for keyword, category in categories.items():
        if keyword in filename:
            return category

    return "General"


def extract_metadata(document):
    """
    Generate additional metadata from document content.
    """

    text = document.page_content

    metadata = document.metadata.copy()

    # Category from filename
    metadata["category"] = detect_category(
        metadata.get("source", "")
    )

    # Detect deadline/date
    date_pattern = r"\b\d{1,2}\s(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec|January|February|March|April|June|July|August|September|October|November|December)\s\d{4}\b"

    match = re.search(date_pattern, text)

    if match:
        metadata["contains_deadline"] = True
        metadata["deadline"] = match.group()
    else:
        metadata["contains_deadline"] = False
        metadata["deadline"] = None

    # Detect email

    metadata["contains_email"] = "@" in text

    # Detect phone number

    phone_pattern = r"\d{10}"

    metadata["contains_phone"] = bool(
        re.search(phone_pattern, text)
    )

    return metadata