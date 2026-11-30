from datetime import date
from getpass import getpass
from pathlib import Path

import httpx
from app.core.database import get_auth_client

API_URL = "http://127.0.0.1:8000/api/v1"

IMAGE_DIR = Path(__file__).parent / "images"


def login(label):

    print(f"\n--- LOGIN: {label} ---")

    email = input("Email: ")
    password = getpass("Password: ")

    auth = get_auth_client()

    response = auth.auth.sign_in_with_password({"email": email, "password": password})

    if not response.session:
        raise RuntimeError("Login failed")

    headers = {"Authorization": (f"Bearer {response.session.access_token}")}

    return (auth, headers, str(response.user.id))


def create_report(client, report_type, title, description, filename, location_id):

    data = {
        "report_type": report_type,
        "title": title,
        "description": description,
        "category": "wallet",
        "color": "black",
        "location_id": location_id,
        "item_date": date.today().isoformat(),
    }

    with open(IMAGE_DIR / filename, "rb") as image:
        response = client.post(
            f"{API_URL}/reports",
            data=data,
            files={"image": (filename, image, "image/jpeg")},
        )

    response.raise_for_status()

    report = response.json()

    print(report)

    assert report["processing_status"] == "completed"
    assert report["matching_status"] == "completed"

    return report


def main():

    auth_a, headers_a, id_a = login("Student A")
    auth_b, headers_b, id_b = login("Student B")

    assert id_a != id_b, "Use two different student accounts"

    try:
        with (
            httpx.Client(headers=headers_a, timeout=300) as student_a,
            httpx.Client(headers=headers_b, timeout=300) as student_b,
        ):
            response = student_a.get(f"{API_URL}/locations")

            response.raise_for_status()

            library = next(
                location
                for location in response.json()["locations"]
                if location["name"] == "Library"
            )

            print("\n--- LOST REPORT ---")

            lost = create_report(
                student_a,
                "lost",
                "Matching Test - Black Wallet",
                "Lost my black leather wallet near the library.",
                "wallet1.jpg",
                library["id"],
            )

            print("\n--- FOUND REPORT ---")

            found = create_report(
                student_b,
                "found",
                "Matching Test - Found Wallet",
                "Found a dark leather wallet near the library.",
                "wallet2.jpg",
                library["id"],
            )

            print("\n--- AUTOMATIC MATCHES ---")

            response = student_a.get(f"{API_URL}/matches/report/{lost['id']}")

            response.raise_for_status()

            matches = response.json()["matches"]

            for match in matches:
                print(match["matched_item"]["title"], "Score:", match["score"])

            assert any(match["found_report_id"] == found["id"] for match in matches), (
                "Expected wallet match not found"
            )

            print("\n--- REFRESH MATCHES ---")

            response = student_a.post(f"{API_URL}/matches/refresh/{lost['id']}")

            response.raise_for_status()

            print("Refresh successful")

            print("\n--- SEMANTIC SEARCH ---")

            response = student_a.post(
                f"{API_URL}/search",
                data={"query": "dark leather purse", "report_type": "found"},
            )

            response.raise_for_status()

            results = response.json()["results"]

            for result in results:
                print(result["title"], result["score"])

            assert results

            print("\n--- IMAGE SEARCH ---")

            with open(IMAGE_DIR / "wallet1.jpg", "rb") as image:
                response = student_a.post(
                    f"{API_URL}/search",
                    data={"report_type": "found"},
                    files={"image": ("wallet1.jpg", image, "image/jpeg")},
                )

            response.raise_for_status()

            print(response.json())

            assert response.json()["results"]

            print("\n--- DUPLICATE CHECK ---")

            with open(IMAGE_DIR / "wallet1.jpg", "rb") as image:
                response = student_a.post(
                    f"{API_URL}/search/duplicates",
                    data={
                        "description": (
                            "Lost my black leather wallet near the library."
                        ),
                        "report_type": "lost",
                    },
                    files={"image": ("wallet1.jpg", image, "image/jpeg")},
                )

            response.raise_for_status()

            print(response.json())

            assert response.json()["possible_duplicate"]

            print("\n--- AUTHORIZATION TEST ---")

            response = student_b.get(f"{API_URL}/matches/report/{lost['id']}")

            assert response.status_code == 404

            print("Unauthorized access correctly denied")

    finally:
        auth_a.auth.sign_out()
        auth_b.auth.sign_out()

    print("\nAll matching smoke tests passed!")


if __name__ == "__main__":
    main()
