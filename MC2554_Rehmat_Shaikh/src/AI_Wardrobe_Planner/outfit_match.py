import os
from PIL import Image
from dotenv import load_dotenv
from google import genai

load_dotenv()

client = genai.Client(
    api_key=os.getenv("GOOGLE_API_KEY")
)


def compare_outfit(top_image_path, bottom_image_path):

    print("\n" + "=" * 70)
    print("OUTFIT MATCH DEBUG")
    print("=" * 70)

    print("Top image:", top_image_path)
    print("Bottom image:", bottom_image_path)

    if not os.path.exists(top_image_path):
        raise FileNotFoundError(
            f"Top image not found: {top_image_path}"
        )

    if not os.path.exists(bottom_image_path):
        raise FileNotFoundError(
            f"Bottom image not found: {bottom_image_path}"
        )

    top_image = Image.open(top_image_path)
    bottom_image = Image.open(bottom_image_path)

    print(
        "Top image size:",
        top_image.size
    )

    print(
        "Bottom image size:",
        bottom_image.size
    )

    prompt = """
Compare these two clothing images.

The first image is the TOP.
The second image is the BOTTOM.

Tell me briefly whether they make a good outfit.

Give:
- Compatibility score out of 10
- Color compatibility
- Style compatibility
- Pattern compatibility
- One final recommendation

Use complete sentences.
"""

    try:

        response = client.models.generate_content(
            model="gemini-3.5-flash",
            contents=[
                prompt,
                top_image,
                bottom_image
            ]
        )

    except Exception as e:

        print("\nGEMINI API ERROR:")
        print(type(e).__name__)
        print(str(e))

        raise


    print("\nRESPONSE OBJECT:")
    print(response)

    print("\nRESPONSE TEXT:")
    print(repr(getattr(response, "text", None)))


    print("\nCANDIDATES:")

    candidates = getattr(
        response,
        "candidates",
        None
    )

    print(candidates)


    if candidates:

        for i, candidate in enumerate(
            candidates
        ):

            print(
                f"\nCandidate {i + 1}:"
            )

            print(
                "Finish reason:",
                getattr(
                    candidate,
                    "finish_reason",
                    None
                )
            )

            print(
                "Safety ratings:",
                getattr(
                    candidate,
                    "safety_ratings",
                    None
                )
            )

            print(
                "Content:",
                getattr(
                    candidate,
                    "content",
                    None
                )
            )


    text = getattr(
        response,
        "text",
        None
    )

    if text and text.strip():

        return text.strip()


    raise RuntimeError(
        "Gemini returned an empty response. "
        "Check the DEBUG output above."
    )