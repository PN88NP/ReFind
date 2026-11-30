from datetime import date
from getpass import getpass
from pathlib import Path

import httpx
from app.core.database import get_auth_client

API_URL = "http://127.0.0.1:8000/api/v1"

IMAGE_DIR = Path(__file__).parent / "images"


def main():

    email = input("Email: ")
    password = getpass("Password: ")

    auth = get_auth_client()

    response = auth.auth.sign_in_with_password({"email": email, "password": password})

    if not response.session:
        raise RuntimeError("Login failed")

    headers = {"Authorization": (f"Bearer {response.session.access_token}")}

    print("\nAuthentication successful")

    with httpx.Client(headers=headers, timeout=300) as client:
        print("\n--- TEST LOCATIONS ---")

        response = client.get(f"{API_URL}/locations")

        response.raise_for_status()

        locations = response.json()["locations"]

        print("Locations available:", len(locations))

        library = next(
            location for location in locations if location["name"] == "Library"
        )

        print("\n--- CREATE LOST REPORT ---")

        lost_data = {
            "report_type": "lost",
            "title": "Black Wallet",
            "description": ("Lost my black leather wallet near the library."),
            "category": "wallet",
            "color": "black",
            "location_id": library["id"],
            "item_date": date.today().isoformat(),
        }

        with open(IMAGE_DIR / "wallet1.jpg", "rb") as image:
            response = client.post(
                f"{API_URL}/reports",
                data=lost_data,
                files={"image": ("wallet1.jpg", image, "image/jpeg")},
            )

        print("Status:", response.status_code)

        print(response.json())

        response.raise_for_status()

        lost = response.json()

        assert lost["processing_status"] == "completed"

        print("\n--- CREATE FOUND REPORT ---")

        found_data = {
            "report_type": "found",
            "title": "Found Black Wallet",
            "description": ("Found a dark leather wallet near the library."),
            "category": "wallet",
            "color": "black",
            "location_id": library["id"],
            "item_date": date.today().isoformat(),
        }

        with open(IMAGE_DIR / "wallet2.jpg", "rb") as image:
            response = client.post(
                f"{API_URL}/reports",
                data=found_data,
                files={"image": ("wallet2.jpg", image, "image/jpeg")},
            )

        print(response.json())

        response.raise_for_status()

        found = response.json()

        assert found["processing_status"] == "completed"

        print("\n--- MY REPORTS ---")

        response = client.get(f"{API_URL}/reports/mine")

        response.raise_for_status()

        reports = response.json()["items"]

        for report in reports:
            print(report["title"], report["status"], report["processing_status"])

        print("\n--- REPORT DETAILS ---")

        response = client.get(f"{API_URL}/reports/{lost['id']}")

        response.raise_for_status()

        print(response.json())

        print("\n--- IMAGE ACCESS ---")

        response = client.get(f"{API_URL}/reports/{lost['id']}/images")

        response.raise_for_status()

        images = response.json()["images"]

        assert images
        assert images[0]["url"]

        print("Signed image URL generated")

        print("\n--- REPORT WITHOUT PHOTO ---")

        response = client.post(
            f"{API_URL}/reports",
            data={**lost_data, "title": "Missing Wallet - No Photo"},
        )

        response.raise_for_status()

        assert response.json()["processing_status"] == "completed"

        print("Text-only report created")

    auth.auth.sign_out()

    print("\nAll report smoke tests passed!")


if __name__ == "__main__":
    main()
