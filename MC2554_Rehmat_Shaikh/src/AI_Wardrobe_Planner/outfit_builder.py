import os
import base64
import json
import streamlit as st
import streamlit.components.v1 as components


# ============================================================
# IMAGE TO BASE64
# ============================================================

def image_to_base64(path):

    if not os.path.exists(path):
        return ""

    ext = os.path.splitext(path)[1].lower()

    if ext == ".png":
        mime = "image/png"

    elif ext in [".jpg", ".jpeg"]:
        mime = "image/jpeg"

    elif ext == ".webp":
        mime = "image/webp"

    else:
        mime = "image/png"

    with open(path, "rb") as f:
        encoded = base64.b64encode(f.read()).decode()

    return f"data:{mime};base64,{encoded}"


# ============================================================
# GET CLOTHING FILES
# ============================================================

def get_clothes(folder):

    if not os.path.exists(folder):
        return []

    allowed = [
        ".png",
        ".jpg",
        ".jpeg",
        ".webp"
    ]

    files = []

    for filename in sorted(os.listdir(folder)):

        if os.path.splitext(filename)[1].lower() in allowed:

            full_path = os.path.join(
                folder,
                filename
            )

            files.append(full_path)

    return files


# ============================================================
# OUTFIT BUILDER
# ============================================================

def outfit_builder(
    female_mannequin="assets/female_mannequin.png",
    male_mannequin="assets/male_mannequin.png",
    tops_folder="wardrobe/tops_transparent",
    bottoms_folder="wardrobe/bottoms_transparent"
):

    # ========================================================
    # LOAD MANNEQUINS
    # ========================================================

    mannequin_data = []

    female_image = image_to_base64(
        female_mannequin
    )

    male_image = image_to_base64(
        male_mannequin
    )

    if female_image:

        mannequin_data.append({
            "name": "👩 Female Mannequin",
            "image": female_image
        })

    if male_image:

        mannequin_data.append({
            "name": "👨 Male Mannequin",
            "image": male_image
        })


    # ========================================================
    # LOAD TOPS
    # ========================================================

    tops = get_clothes(
        tops_folder
    )

    top_data = []

    for path in tops:

        image = image_to_base64(
            path
        )

        if image:

            top_data.append({

                "name":
                    os.path.basename(path),

                "image":
                    image

            })


    # ========================================================
    # LOAD BOTTOMS
    # ========================================================

    bottoms = get_clothes(
        bottoms_folder
    )

    bottom_data = []

    for path in bottoms:

        image = image_to_base64(
            path
        )

        if image:

            bottom_data.append({

                "name":
                    os.path.basename(path),

                "image":
                    image

            })


    # ========================================================
    # JSON
    # ========================================================

    mannequins_json = json.dumps(
        mannequin_data
    )

    tops_json = json.dumps(
        top_data
    )

    bottoms_json = json.dumps(
        bottom_data
    )


    # ========================================================
    # HTML
    # ========================================================

    html = """
<!DOCTYPE html>

<html>

<head>

<meta charset="UTF-8">


<style>

/* ==========================================================
   GENERAL
   ========================================================== */

* {
    box-sizing: border-box;
}

html,
body {

    margin: 0;

    padding: 0;

    width: 100%;

    background: #ffffff;

    font-family:
        Arial,
        Helvetica,
        sans-serif;

    color: #222;
}


.main {

    display: flex;

    gap: 22px;

    width: 100%;

    min-height: 800px;
}


/* ==========================================================
   LEFT WARDROBE
   ========================================================== */

.wardrobe {

    width: 34%;

    min-width: 300px;

    max-height: 790px;

    overflow-y: auto;

    background: #f7f7f8;

    border: 1px solid #e0e0e0;

    border-radius: 18px;

    padding: 18px;
}


.wardrobe h2 {

    margin:
        0 0 5px 0;

    font-size: 22px;
}


.subtitle {

    color: #777;

    font-size: 13px;

    margin-bottom: 15px;
}


/* ==========================================================
   MANNEQUIN SELECTOR
   ========================================================== */

.selector-title {

    font-size: 15px;

    font-weight: bold;

    margin-bottom: 7px;
}


#mannequinSelect {

    width: 100%;

    padding: 10px 12px;

    border-radius: 10px;

    border:
        1px solid #cccccc;

    background: white;

    font-size: 14px;

    cursor: pointer;

    outline: none;
}


#mannequinSelect:focus {

    border-color: #555;
}


/* ==========================================================
   SECTION TITLE
   ========================================================== */

.section-title {

    font-size: 16px;

    font-weight: bold;

    margin:
        20px 0 10px 0;
}


/* ==========================================================
   CLOTHING GRID
   ========================================================== */

.items {

    display: grid;

    grid-template-columns:
        repeat(2, 1fr);

    gap: 10px;
}


.item {

    background: white;

    border:
        1px solid #dddddd;

    border-radius: 12px;

    padding: 8px;

    text-align: center;

    cursor: grab;

    user-select: none;

    transition:
        transform 0.15s ease,
        box-shadow 0.15s ease,
        border 0.15s ease;
}


.item:hover {

    transform:
        translateY(-2px);

    border-color: #888;

    box-shadow:
        0 5px 14px
        rgba(0,0,0,0.08);
}


.item:active {

    cursor: grabbing;

    transform:
        scale(0.97);
}


.item img {

    width: 100%;

    height: 120px;

    object-fit: contain;

    display: block;

    background: #ffffff;

    border-radius: 8px;
}


.item-name {

    margin-top: 6px;

    font-size: 11px;

    color: #444;

    word-break: break-word;
}


/* ==========================================================
   INSTRUCTIONS
   ========================================================== */

.instructions {

    margin-top: 18px;

    padding: 13px;

    background: white;

    border:
        1px solid #e0e0e0;

    border-radius: 12px;

    font-size: 13px;

    line-height: 1.7;
}


/* ==========================================================
   CLEAR BUTTON
   ========================================================== */

.clear {

    margin-top: 12px;

    width: 100%;

    padding: 11px;

    border: none;

    border-radius: 10px;

    background: #222;

    color: white;

    font-size: 14px;

    font-weight: bold;

    cursor: pointer;
}


.clear:hover {

    background: #444;
}


/* ==========================================================
   RIGHT SIDE
   ========================================================== */

.model-area {

    width: 66%;

    min-height: 790px;

    background:
        linear-gradient(
            180deg,
            #ffffff 0%,
            #f5f5f5 100%
        );

    border:
        1px solid #e0e0e0;

    border-radius: 18px;

    padding: 20px;

    display: flex;

    justify-content: center;

    align-items: flex-start;

    overflow: auto;
}


/* ==========================================================
   MANNEQUIN STAGE
   ========================================================== */

/*
   IMPORTANT:

   The stage uses the EXACT aspect ratio
   of the selected mannequin.

   Therefore the clothing percentages
   remain aligned for both female and male.
*/

.stage {

    position: relative;

    width: 500px;

    max-width: 100%;

    margin-top: 5px;

    flex-shrink: 0;

    overflow: hidden;

    background: white;

    border-radius: 10px;
}


/* ==========================================================
   MANNEQUIN
   ========================================================== */

.mannequin {

    position: absolute;

    inset: 0;

    width: 100%;

    height: 100%;

    object-fit: fill;

    z-index: 1;

    pointer-events: none;
}


/* ==========================================================
   DROP ZONES
   ========================================================== */

/*
   These zones are percentages because
   different mannequins have different
   image dimensions.
*/

.drop-zone {

    position: absolute;

    z-index: 20;

    border:
        2px dashed transparent;

    border-radius: 18px;

    transition:
        background 0.2s ease,
        border 0.2s ease;

    pointer-events: auto;
}


/* Shoulder → waist */

.top-zone {

    top: 15%;

    left: 27%;

    width: 46%;

    height: 28%;
}


/* Waist → legs */

.bottom-zone {

    top: 39%;

    left: 28%;

    width: 44%;

    height: 48%;
}


.drop-zone.active {

    border-color: #555;

    background:
        rgba(255,255,255,0.22);
}


/* ==========================================================
   CLOTHING OVERLAYS
   ========================================================== */

/*
   IMPORTANT:

   Clothing is positioned using
   percentages of the mannequin image.

   This fixes the old problem where
   the shirt appeared on the face
   and jeans started too high/low.
*/


.clothing {

    position: absolute;

    display: none;

    object-fit: contain;

    pointer-events: none;
}


/* ==========================================================
   TOP
   ========================================================== */

/*
   Shoulder position:

   around 17%

   Waist:

   around 42%

   So the shirt sits between them.
*/

.top-worn {

    top: 15%;

    left: 30%;

    width: 42%;

    height: 32%;

    object-fit: contain;

    transform: none;
    pointer-events:none;

    z-index: 6;
}


/* ==========================================================
   BOTTOM
   ========================================================== */

/*
   Start exactly around the waist.

   This is the most important change
   from the previous version.
*/

.bottom-worn {

    top: 40.5%;

    left: 33%;

    width: 34%;

    height: 47%;

    z-index: 4;
}


/* ==========================================================
   STATUS
   ========================================================== */

.status {

    position: fixed;

    left: 50%;

    bottom: 18px;

    transform:
        translateX(-50%);

    padding:
        8px 15px;

    border-radius: 20px;

    background:
        rgba(0,0,0,0.82);

    color: white;

    font-size: 12px;

    opacity: 0;

    transition:
        opacity 0.2s ease;

    z-index: 100;

    pointer-events: none;
}


.status.show {

    opacity: 1;
}


/* ==========================================================
   RESPONSIVE
   ========================================================== */

@media (max-width: 950px) {

    .main {

        flex-direction: column;
    }

    .wardrobe {

        width: 100%;

        max-height: none;
    }

    .model-area {

        width: 100%;

        min-height: 700px;
    }

}

</style>

</head>


<body>


<div class="main">


<!-- ======================================================
     LEFT SIDE
     ====================================================== -->

<div class="wardrobe">


<h2>
🧥 My Wardrobe
</h2>


<div class="subtitle">

Drag clothes onto the mannequin
to build your outfit.

</div>


<!-- ======================================================
     MANNEQUIN SELECTOR
     ====================================================== -->

<div class="selector-title">

👤 Select Mannequin

</div>


<select
    id="mannequinSelect"
    onchange="changeMannequin()"
>
</select>


<!-- ======================================================
     TOPS
     ====================================================== -->

<div class="section-title">

👕 Tops

</div>


<div
    class="items"
    id="tops"
>
</div>


<!-- ======================================================
     BOTTOMS
     ====================================================== -->

<div class="section-title">

👖 Bottoms

</div>


<div
    class="items"
    id="bottoms"
>
</div>


<!-- ======================================================
     INSTRUCTIONS
     ====================================================== -->

<div class="instructions">

<b>✨ How to use</b>

<br><br>

👤 Select your mannequin

<br>

👕 Drag a top → shoulders / upper body

<br>

👖 Drag a bottom → waist / lower body

<br>

✨ Mix and match both together.

</div>


<button
    class="clear"
    onclick="clearOutfit()"
>
🗑️ Clear Outfit
</button>


</div>


<!-- ======================================================
     RIGHT SIDE
     ====================================================== -->

<div class="model-area">


<div
    class="stage"
    id="stage"
>


<!-- MANNEQUIN -->

<img
    id="mannequin"
    class="mannequin"
>


<!-- TOP DROP AREA -->

<div
    id="topZone"
    class="drop-zone top-zone"

    ondragover="allowDrop(event)"

    ondragenter="dragEnter(this)"

    ondragleave="dragLeave(this)"

    ondrop="dropTop(event)"
>
</div>


<!-- BOTTOM DROP AREA -->

<div
    id="bottomZone"
    class="drop-zone bottom-zone"

    ondragover="allowDrop(event)"

    ondragenter="dragEnter(this)"

    ondragleave="dragLeave(this)"

    ondrop="dropBottom(event)"
>
</div>


<!-- TOP -->

<img
    id="wornTop"
    class="clothing top-worn"
>


<!-- BOTTOM -->

<img
    id="wornBottom"
    class="clothing bottom-worn"
>


</div>


</div>


</div>


<div
    id="status"
    class="status"
>
Outfit updated
</div>


<script>


// ==========================================================
// DATA FROM PYTHON
// ==========================================================

const mannequins =
    __MANNEQUINS__;

const tops =
    __TOPS__;

const bottoms =
    __BOTTOMS__;


// ==========================================================
// CURRENT DRAGGED ITEM
// ==========================================================

let draggedItem = null;


// ==========================================================
// DOM
// ==========================================================

const mannequinSelect =
    document.getElementById(
        "mannequinSelect"
    );

const mannequinImage =
    document.getElementById(
        "mannequin"
    );

const stage =
    document.getElementById(
        "stage"
    );


// ==========================================================
// MANNEQUIN SELECTOR
// ==========================================================

function createMannequinOptions() {

    mannequinSelect.innerHTML = "";


    mannequins.forEach(
        function(item, index) {

            const option =
                document.createElement(
                    "option"
                );

            option.value = index;

            option.textContent =
                item.name;

            mannequinSelect.appendChild(
                option
            );

        }
    );


    if (mannequins.length > 0) {

        mannequinSelect.value = 0;

        setMannequin(0);

    }

}


// ==========================================================
// CHANGE MANNEQUIN
// ==========================================================

function changeMannequin() {

    const index =
        parseInt(
            mannequinSelect.value
        );

    setMannequin(index);

}


// ==========================================================
// SET MANNEQUIN
// ==========================================================

function setMannequin(index) {

    if (!mannequins[index])
        return;


    const item =
        mannequins[index];


    mannequinImage.onload =
        function() {

            /*
             * Make the stage have the
             * exact same aspect ratio
             * as the mannequin image.
             */

            stage.style.aspectRatio =
                mannequinImage.naturalWidth
                + " / "
                + mannequinImage.naturalHeight;

        };


    mannequinImage.src =
        item.image;


    /*
     * Remove existing outfit when
     * switching mannequin.
     *
     * This prevents an outfit positioned
     * for one body from appearing on
     * another body.
     */

    document
        .getElementById("wornTop")
        .style.display = "none";


    document
        .getElementById("wornBottom")
        .style.display = "none";


    showStatus(
        "👤 Mannequin changed"
    );

}


// ==========================================================
// CREATE CLOTHING ITEMS
// ==========================================================

function createItems(
    data,
    containerId,
    type
) {

    const container =
        document.getElementById(
            containerId
        );


    container.innerHTML = "";


    data.forEach(
        function(item, index) {

            const div =
                document.createElement(
                    "div"
                );


            div.className =
                "item";


            div.draggable =
                true;


            div.innerHTML =

                `
                <img
                    src="${item.image}"
                    draggable="false"
                >

                <div class="item-name">
                    ${item.name}
                </div>
                `;


            div.addEventListener(
                "dragstart",
                function(event) {

                    draggedItem = {

                        type: type,

                        image: item.image,

                        name: item.name

                    };


                    event.dataTransfer.effectAllowed =
                        "copy";

                }
            );


            div.addEventListener(
                "dragend",
                function() {

                    draggedItem =
                        null;

                }
            );


            container.appendChild(
                div
            );

        }
    );

}


// ==========================================================
// ALLOW DROP
// ==========================================================

function allowDrop(event) {

    event.preventDefault();

    event.dataTransfer.dropEffect =
        "copy";

}


// ==========================================================
// DRAG ENTER
// ==========================================================

function dragEnter(element) {

    element.classList.add(
        "active"
    );

}


// ==========================================================
// DRAG LEAVE
// ==========================================================

function dragLeave(element) {

    element.classList.remove(
        "active"
    );

}


// ==========================================================
// STATUS
// ==========================================================

function showStatus(text) {

    const status =
        document.getElementById(
            "status"
        );


    status.innerText =
        text;


    status.classList.add(
        "show"
    );


    setTimeout(
        function() {

            status.classList.remove(
                "show"
            );

        },
        1200
    );

}


// ==========================================================
// PLACE CLOTHING
// ==========================================================

function placeClothing(
    sourceImage,
    targetElement
) {

    /*
     * IMPORTANT:
     *
     * We are NOT doing the old
     * white-background cropping.
     *
     * Your folders are:
     *
     * tops_transparent
     * bottoms_transparent
     *
     * Therefore the PNG transparency
     * should be preserved exactly.
     */

    targetElement.onload =
        function() {

            targetElement.style.display =
                "block";

        };


    targetElement.src =
        sourceImage;


    targetElement.style.display =
        "block";

}


// ==========================================================
// TOP DROP
// ==========================================================

function dropTop(event) {

    event.preventDefault();


    document
        .getElementById("topZone")
        .classList.remove(
            "active"
        );


    if (!draggedItem)
        return;


    if (
        draggedItem.type !== "top"
    ) {

        showStatus(
            "👕 Please drop a top here"
        );

        return;

    }


    const target =
        document.getElementById(
            "wornTop"
        );


    placeClothing(
        draggedItem.image,
        target
    );


    showStatus(
        "👕 Top added"
    );

}


// ==========================================================
// BOTTOM DROP
// ==========================================================

function dropBottom(event) {

    event.preventDefault();


    document
        .getElementById("bottomZone")
        .classList.remove(
            "active"
        );


    if (!draggedItem)
        return;


    if (
        draggedItem.type !== "bottom"
    ) {

        showStatus(
            "👖 Please drop a bottom here"
        );

        return;

    }


    const target =
        document.getElementById(
            "wornBottom"
        );


    placeClothing(
        draggedItem.image,
        target
    );


    showStatus(
        "👖 Bottom added"
    );

}


// ==========================================================
// CLEAR
// ==========================================================

function clearOutfit() {

    document
        .getElementById("wornTop")
        .style.display =
        "none";


    document
        .getElementById("wornBottom")
        .style.display =
        "none";


    showStatus(
        "🗑️ Outfit cleared"
    );

}


// ==========================================================
// INITIALIZE
// ==========================================================

createMannequinOptions();


createItems(
    tops,
    "tops",
    "top"
);


createItems(
    bottoms,
    "bottoms",
    "bottom"
);


</script>


</body>

</html>
"""


    # ========================================================
    # INSERT PYTHON DATA
    # ========================================================

    html = html.replace(
        "__MANNEQUINS__",
        mannequins_json
    )

    html = html.replace(
        "__TOPS__",
        tops_json
    )

    html = html.replace(
        "__BOTTOMS__",
        bottoms_json
    )


    # ========================================================
    # DISPLAY
    # ========================================================

    components.html(
        html,
        height=850,
        scrolling=True
    )


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":

    st.set_page_config(

        page_title=
            "AI Wardrobe Outfit Builder",

        page_icon="👗",

        layout="wide"

    )


    female_mannequin = (
        "assets/mannequins/female_mannequin.png"
    )

    male_mannequin = (
        "assets/mannequins/male_mannequin.png"
    )


    if not os.path.exists(
        female_mannequin
    ):

        st.error(
            "❌ Female mannequin not found: "
            + female_mannequin
        )

        st.stop()


    if not os.path.exists(
        male_mannequin
    ):

        st.error(
            "❌ Male mannequin not found: "
            + male_mannequin
        )

        st.stop()


    outfit_builder(

        female_mannequin=
            female_mannequin,

        male_mannequin=
            male_mannequin,

        tops_folder=
            "wardrobe/tops_transparent",

        bottoms_folder=
            "wardrobe/bottoms_transparent"

    )