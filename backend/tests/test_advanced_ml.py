from pathlib import Path

from app.ml.color import color_similarity, extract_colors
from app.ml.context import date_similarity, location_similarity
from app.ml.duplicate import (
    compare_descriptions,
    compare_image_hashes,
    generate_image_hash,
)
from app.ml.hybrid import rank_hybrid_matches
from app.ml.pipeline import process_item
from PIL import Image

IMAGE_DIR = Path(__file__).parent / "images"


def main():

    wallet1 = Image.open(IMAGE_DIR / "wallet1.jpg")

    wallet2 = Image.open(IMAGE_DIR / "wallet2.jpg")

    bottle = Image.open(IMAGE_DIR / "bottle.jpg")

    print("\n--- COLOR EXTRACTION ---")

    colors1 = extract_colors(wallet1)
    colors2 = extract_colors(wallet2)
    colors3 = extract_colors(bottle)

    print("Wallet 1:", colors1)
    print("Wallet 2:", colors2)
    print("Bottle:", colors3)

    print("Wallet vs Wallet:", color_similarity(colors1, colors2))

    print("Wallet vs Bottle:", color_similarity(colors1, colors3))

    print("\n--- DUPLICATE DETECTION ---")

    hash1 = generate_image_hash(wallet1)
    hash2 = generate_image_hash(wallet2)
    hash3 = generate_image_hash(bottle)

    print("Same image:", compare_image_hashes(hash1, hash1))

    print("Different wallet photos:", compare_image_hashes(hash1, hash2))

    print("Wallet vs Bottle:", compare_image_hashes(hash1, hash3))

    print(
        "Description comparison:",
        compare_descriptions("I lost my black wallet", "My black wallet is missing"),
    )

    print("\n--- LOCATION MATCHING ---")

    print(location_similarity((12.9716, 77.5946), (12.9720, 77.5949)))

    print("\n--- DATE MATCHING ---")

    print(date_similarity("2026-11-28", "2026-11-30"))

    print("\n--- PROCESSING LOST ITEM ---")

    lost = process_item(
        description="I lost my black wallet",
        image=wallet1,
        category="wallet",
        location=(12.9716, 77.5946),
        item_date="2026-11-28",
    )

    print("\n--- PROCESSING FOUND ITEMS ---")

    found_wallet = process_item(
        description="Found a black leather purse",
        image=wallet2,
        category="wallet",
        location=(12.9720, 77.5949),
        item_date="2026-11-30",
    )

    found_wallet.update({"id": 1, "name": "Found Wallet"})

    found_bottle = process_item(
        description="Found a water bottle",
        image=bottle,
        category="water bottle",
        location=(12.9750, 77.5980),
        item_date="2026-11-30",
    )

    found_bottle.update({"id": 2, "name": "Found Bottle"})

    print("\n--- HYBRID MATCHING ---")

    results = rank_hybrid_matches(lost, [found_wallet, found_bottle])

    for result in results:
        print("\nItem:", result["name"])
        print("Score:", result["score"])
        print("Level:", result["match_level"])
        print("Coverage:", result["evidence_coverage"])
        print("Breakdown:", result["breakdown"])

    print("\n--- MATCHING WITHOUT LOST PHOTO ---")

    lost_without_photo = process_item(
        description="I lost my black wallet",
        category="wallet",
        location=(12.9716, 77.5946),
        item_date="2026-11-28",
    )

    results_no_photo = rank_hybrid_matches(
        lost_without_photo, [found_wallet, found_bottle]
    )

    for result in results_no_photo:
        print(result["name"], result["score"])

    assert results[0]["id"] == 1, "Wallet should rank first"

    assert results_no_photo[0]["id"] == 1, "Wallet should rank first without photo"

    print("\nAdvanced ML smoke tests passed!")


if __name__ == "__main__":
    main()
