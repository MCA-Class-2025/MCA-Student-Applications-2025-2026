from PIL import Image
import os


# ============================================================
# REMOVE WHITE BACKGROUND FROM CLOTHING IMAGES
# ============================================================

def remove_white_background(input_path, output_path):

    img = Image.open(input_path).convert("RGBA")

    pixels = img.load()

    width, height = img.size

    # Pixels close to white
    def is_white(pixel):
        r, g, b, a = pixel

        return (
            r > 235
            and g > 235
            and b > 235
        )

    # --------------------------------------------------------
    # Flood fill from the edges
    # --------------------------------------------------------

    visited = set()
    stack = []

    # Start from all border pixels
    for x in range(width):

        stack.append((x, 0))
        stack.append((x, height - 1))

    for y in range(height):

        stack.append((0, y))
        stack.append((width - 1, y))

    while stack:

        x, y = stack.pop()

        if (x, y) in visited:
            continue

        if x < 0 or x >= width:
            continue

        if y < 0 or y >= height:
            continue

        visited.add((x, y))

        pixel = pixels[x, y]

        if not is_white(pixel):
            continue

        # Make background transparent
        pixels[x, y] = (
            pixel[0],
            pixel[1],
            pixel[2],
            0
        )

        # Neighbours
        stack.append((x + 1, y))
        stack.append((x - 1, y))
        stack.append((x, y + 1))
        stack.append((x, y - 1))

    # --------------------------------------------------------
    # Save
    # --------------------------------------------------------

    os.makedirs(
        os.path.dirname(output_path),
        exist_ok=True
    )

    img.save(
        output_path,
        "PNG"
    )


# ============================================================
# PROCESS FOLDER
# ============================================================

def process_folder(input_folder, output_folder):

    os.makedirs(
        output_folder,
        exist_ok=True
    )

    allowed = [
        ".png",
        ".jpg",
        ".jpeg",
        ".webp"
    ]

    for filename in os.listdir(input_folder):

        extension = os.path.splitext(
            filename
        )[1].lower()

        if extension not in allowed:
            continue

        input_path = os.path.join(
            input_folder,
            filename
        )

        output_name = (
            os.path.splitext(filename)[0]
            + ".png"
        )

        output_path = os.path.join(
            output_folder,
            output_name
        )

        print(
            f"Processing: {filename}"
        )

        remove_white_background(
            input_path,
            output_path
        )


# ============================================================
# MAIN
# ============================================================

if __name__ == "__main__":

    print("\n👕 Processing TOPS...\n")

    process_folder(
        "wardrobe/tops",
        "wardrobe/tops_transparent"
    )

    print("\n👖 Processing BOTTOMS...\n")

    process_folder(
        "wardrobe/bottoms",
        "wardrobe/bottoms_transparent"
    )

    print("\n✅ DONE!")
    print(
        "Transparent clothing saved in:"
    )
    print(
        "wardrobe/tops_transparent/"
    )
    print(
        "wardrobe/bottoms_transparent/"
    )