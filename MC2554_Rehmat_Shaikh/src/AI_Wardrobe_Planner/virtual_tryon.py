import os
from typing import Any

from gradio_client import Client, handle_file


SPACE_ID = "yisol/IDM-VTON"


def _build_human_editor_input(person_image: str) -> dict:
    """
    IDM-VTON's Human input is a Gradio ImageEditor value.
    For auto-masking, only the background/person image is required.
    """
    if not person_image or not os.path.isfile(person_image):
        raise FileNotFoundError(
            f"Person/model image was not found: {person_image}"
        )

    return {
        "background": handle_file(person_image),
        "layers": [],
        "composite": None,
    }


def _extract_result(result: Any):
    """
    Current IDM-VTON Space returns:
        (generated_image, mask_image)

    Keep this tolerant in case Gradio wraps the response differently.
    """
    if result is None:
        raise RuntimeError("IDM-VTON returned no result.")

    if isinstance(result, tuple):
        if not result:
            raise RuntimeError("IDM-VTON returned an empty result.")
        return result[0]

    if isinstance(result, list):
        if not result:
            raise RuntimeError("IDM-VTON returned an empty result.")
        return result[0]

    return result


def virtual_tryon(
    person_image,
    garment_image,
    garment_description="fashion garment",
    category="upper_body",
):
    """
    Generate a virtual try-on image using the public IDM-VTON Space.

    Parameters
    ----------
    person_image:
        Local path to a FRONT-FACING person/model image.

    garment_image:
        Local path to the garment image.

    garment_description:
        Short description such as:
        "black short sleeve round neck t-shirt".

    category:
        Current official IDM-VTON Space performs the try-on as
        upper_body. The argument is kept for compatibility with app.py.
    """

    if not person_image or not os.path.isfile(person_image):
        raise FileNotFoundError(
            "The person/model image could not be found."
        )

    if not garment_image or not os.path.isfile(garment_image):
        raise FileNotFoundError(
            "The garment image could not be found."
        )

    description = str(garment_description or "").strip()
    if not description:
        description = "fashion garment"

    # The current official yisol/IDM-VTON Space hardcodes its automatic
    # mask to upper_body. Do not pretend that lower_body/dresses are
    # supported by this particular endpoint.
    if str(category).lower() not in {"upper_body", "upper body"}:
        raise ValueError(
            "The current official Hugging Face IDM-VTON Space is configured "
            "for upper-body try-on. Please select 'Upper Body' for this "
            "version."
        )

    # Optional Hugging Face token. The public Space can be called without
    # one, but a token can help when anonymous limits are reached.
    hf_token = (
        os.getenv("HF_TOKEN")
        or os.getenv("HUGGINGFACEHUB_API_TOKEN")
        or None
    )

    try:
        client = Client(
            SPACE_ID,
            hf_token=hf_token,
        )
    except TypeError:
        # Compatibility with older gradio_client versions.
        client = Client(SPACE_ID)

    human_input = _build_human_editor_input(person_image)

    try:
        result = client.predict(
            human_input,
            handle_file(garment_image),
            description,
            True,          # use auto-generated mask
            False,         # do not auto-crop by default
            30,            # denoising steps
            42,            # deterministic seed
            api_name="/tryon",
        )
    except Exception as exc:
        message = str(exc)

        if "quota" in message.lower() or "zerogpu" in message.lower():
            raise RuntimeError(
                "Hugging Face ZeroGPU is currently busy or your free "
                "usage quota has been reached. Please wait and try again."
            ) from exc

        raise RuntimeError(
            f"IDM-VTON Hugging Face request failed: {message}"
        ) from exc

    return _extract_result(result)