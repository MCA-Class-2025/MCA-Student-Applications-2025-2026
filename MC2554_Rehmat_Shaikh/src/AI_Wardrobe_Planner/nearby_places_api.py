import time
import requests


# ============================================================
# OVERPASS SERVERS
# ============================================================

OVERPASS_SERVERS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
]


# ============================================================
# BUILD OVERPASS QUERY
# ============================================================

def _build_query(latitude, longitude, radius):
    """
    Find:
    1. Shopping malls
    2. Clothing/fashion stores

    The malls are later filtered so that only malls with
    nearby clothing/fashion stores are displayed.
    """

    return f"""
    [out:json][timeout:20];

    (
        nwr["shop"="mall"](around:{radius},{latitude},{longitude});

        nwr["shop"="clothes"](around:{radius},{latitude},{longitude});
        nwr["shop"="fashion"](around:{radius},{latitude},{longitude});

        nwr["shop"="shoes"](around:{radius},{latitude},{longitude});
        nwr["shop"="boutique"](around:{radius},{latitude},{longitude});
    );

    out center tags;
    """


# ============================================================
# GET COORDINATES
# ============================================================

def _coords(element):

    lat = element.get("lat")
    lon = element.get("lon")

    if lat is None or lon is None:

        center = element.get("center", {})

        lat = center.get("lat")
        lon = center.get("lon")

    return lat, lon


# ============================================================
# DISTANCE CALCULATION
# ============================================================

def _distance_km(lat1, lon1, lat2, lon2):

    import math

    dlat = (lat2 - lat1) * 111.0

    dlon = (
        (lon2 - lon1)
        * 111.0
        * math.cos(math.radians(lat1))
    )

    return math.sqrt(
        dlat * dlat +
        dlon * dlon
    )


# ============================================================
# SEARCH NEARBY FASHION MALLS
# ============================================================

def search_nearby_places(
    latitude,
    longitude,
    radius=5000,
    max_results=10
):
    """
    Find nearby shopping malls that have clothing/fashion stores nearby.

    Only malls with at least one clothing/fashion-related store
    within 500 meters are returned.

    Results are sorted by distance from the user's location.
    """

    if latitude is None or longitude is None:

        return []


    query = _build_query(
        latitude,
        longitude,
        radius
    )

    last_error = None


    # ========================================================
    # TRY MULTIPLE OVERPASS SERVERS
    # ========================================================

    for server in OVERPASS_SERVERS:

        try:

            response = requests.post(

                server,

                data={
                    "data": query
                },

                headers={
                    "User-Agent":
                        "AI-Wardrobe-Planner/1.0"
                },

                timeout=30
            )


            response.raise_for_status()


            data = response.json()


            # =================================================
            # STORAGE
            # =================================================

            malls = []

            clothing = []


            # =================================================
            # PROCESS RESULTS
            # =================================================

            for element in data.get(
                "elements",
                []
            ):

                tags = element.get(
                    "tags",
                    {}
                )


                name = tags.get(
                    "name"
                )


                if not name:

                    continue


                lat_value, lon_value = _coords(
                    element
                )


                if (
                    lat_value is None
                    or
                    lon_value is None
                ):

                    continue


                shop_type = tags.get(
                    "shop",
                    ""
                ).lower()


                # =============================================
                # COMMON INFORMATION
                # =============================================

                item = {

                    "name": name,

                    "latitude": lat_value,

                    "longitude": lon_value,

                    "address":
                        tags.get(
                            "addr:street",
                            ""
                        ),

                    "city":
                        (
                            tags.get(
                                "addr:city"
                            )

                            or

                            tags.get(
                                "addr:town"
                            )

                            or

                            tags.get(
                                "addr:suburb"
                            )

                            or

                            ""
                        ),

                    "phone":
                        (
                            tags.get(
                                "phone"
                            )

                            or

                            tags.get(
                                "contact:phone"
                            )

                            or

                            ""
                        ),

                    "website":
                        (
                            tags.get(
                                "website"
                            )

                            or

                            tags.get(
                                "contact:website"
                            )

                            or

                            ""
                        )
                }


                # =============================================
                # SHOPPING MALL
                # =============================================

                if shop_type == "mall":

                    item["type"] = (
                        "shopping mall"
                    )

                    item[
                        "clothing_stores"
                    ] = []

                    item[
                        "distance_km"
                    ] = _distance_km(

                        latitude,
                        longitude,

                        lat_value,
                        lon_value
                    )

                    malls.append(
                        item
                    )


                # =============================================
                # FASHION / CLOTHING STORE
                # =============================================

                elif shop_type in (
                    "clothes",
                    "fashion",
                    "shoes",
                    "boutique"
                ):

                    clothing.append(
                        item
                    )


            # =================================================
            # CONNECT FASHION STORES TO MALLS
            # =================================================

            valid_malls = []


            for mall in malls:

                nearby_brands = []


                for store in clothing:

                    distance = _distance_km(

                        mall["latitude"],
                        mall["longitude"],

                        store["latitude"],
                        store["longitude"]
                    )


                    # -----------------------------------------
                    # STORE MUST BE VERY CLOSE TO MALL
                    # -----------------------------------------

                    if distance <= 0.5:

                        nearby_brands.append(
                            store["name"]
                        )


                # =============================================
                # REMOVE DUPLICATE STORE NAMES
                # =============================================

                nearby_brands = list(
                    dict.fromkeys(
                        nearby_brands
                    )
                )


                # =============================================
                # IMPORTANT:
                # ONLY KEEP FASHION MALLS
                # =============================================

                if not nearby_brands:

                    continue


                mall[
                    "clothing_stores"
                ] = nearby_brands[:15]


                # Number of fashion stores
                mall[
                    "fashion_store_count"
                ] = len(
                    nearby_brands
                )


                valid_malls.append(
                    mall
                )


            # =================================================
            # SORTING
            # =================================================
            #
            # Primary:
            #     nearest mall first
            #
            # Secondary:
            #     malls with more clothing stores first
            #

            valid_malls.sort(
                key=lambda mall: (
                    mall.get(
                        "distance_km",
                        999999
                    ),

                    -mall.get(
                        "fashion_store_count",
                        0
                    )
                )
            )


            # =================================================
            # RETURN ONLY BEST RESULTS
            # =================================================

            return valid_malls[
                :max_results
            ]


        # =====================================================
        # SERVER ERROR
        # =====================================================

        except (
            requests.exceptions.RequestException,
            ValueError
        ) as error:

            last_error = error

            time.sleep(
                0.5
            )

            continue


    # ========================================================
    # ALL SERVERS FAILED
    # ========================================================

    print(
        "Nearby Fashion Malls API temporarily unavailable:",
        last_error
    )

    return []