from PIL import Image
from config import client


def analyze_clothing(image_path):

    image = Image.open(image_path)

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",   # <-- Replace with the model that worked
        contents=[
            image,
            """
            You are a fashion stylist.

            Analyze this clothing item.

            Return:

            Clothing Type:
            Color:
            Pattern:
            Material:
            Style:
            Season:
            Occasion:

            Keep the answer short.
            """
        ]
    )

    return response.text