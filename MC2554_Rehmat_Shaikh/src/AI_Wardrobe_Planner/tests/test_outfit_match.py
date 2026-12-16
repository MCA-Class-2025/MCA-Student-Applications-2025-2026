from outfit_match import compare_outfit


top_image = "data/images/brownwomenshirt.jpg"
bottom_image = "data/images/beigepantswomen.jpg"


print("=" * 70)
print("AI OUTFIT COMPATIBILITY TEST")
print("=" * 70)


result = compare_outfit(
    top_image,
    bottom_image
)


print("\n")
print(result)


print("\n" + "=" * 70)