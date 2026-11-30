from datetime import date
from getpass import getpass

import httpx
from app.core.database import get_auth_client

API_URL = "http://127.0.0.1:8000/api/v1"


def login(label):

    print(f"\n--- LOGIN: {label} ---")

    email = input("Email: ")
    password = getpass("Password: ")

    auth = get_auth_client()

    response = auth.auth.sign_in_with_password({"email": email, "password": password})

    if not response.session:
        raise RuntimeError("Login failed")

    headers = {"Authorization": (f"Bearer {response.session.access_token}")}

    return auth, headers, str(response.user.id)


def create_report(client, report_type, location_id):

    response = client.post(
        f"{API_URL}/reports",
        data={
            "report_type": report_type,
            "title": f"Claim Test - {report_type} Wallet",
            "description": ("Black leather wallet near the library"),
            "category": "wallet",
            "color": "black",
            "location_id": location_id,
            "item_date": date.today().isoformat(),
        },
    )

    response.raise_for_status()

    return response.json()


def check(response, expected_status=200):

    if response.status_code != expected_status:
        print("Unexpected response:")
        print("Status:", response.status_code)
        print(response.text)

        raise RuntimeError("API test failed")

    return response.json()


def main():

    auth_a, headers_a, id_a = login("Student A")
    auth_b, headers_b, id_b = login("Student B")

    assert id_a != id_b, "Use two different accounts"

    try:
        with (
            httpx.Client(headers=headers_a, timeout=300) as student_a,
            httpx.Client(headers=headers_b, timeout=300) as student_b,
        ):
            print("\n--- CREATE TEST REPORTS ---")

            response = student_a.get(f"{API_URL}/locations")

            locations = check(response)["locations"]

            library = next(
                location for location in locations if location["name"] == "Library"
            )

            lost = create_report(student_a, "lost", library["id"])

            found = create_report(student_b, "found", library["id"])

            lost_id = lost["id"]
            found_id = found["id"]

            print("Lost report:", lost_id)
            print("Found report:", found_id)

            print("\n--- ADD VERIFICATION QUESTIONS ---")

            question_data = {
                "questions": [
                    {
                        "question": ("What marking is inside the wallet?"),
                        "expected_answer": ("Blue star sticker"),
                    },
                    {
                        "question": ("What color is the inside lining?"),
                        "expected_answer": "Brown",
                    },
                ]
            }

            response = student_b.put(
                f"{API_URL}/claims/questions/{found_id}", json=question_data
            )

            print(check(response))

            print("\n--- UNAUTHORIZED QUESTION UPDATE ---")

            response = student_a.put(
                f"{API_URL}/claims/questions/{found_id}", json=question_data
            )

            assert response.status_code == 403

            print("Unauthorized update denied")

            print("\n--- GET QUESTIONS AS CLAIMANT ---")

            response = student_a.get(f"{API_URL}/claims/questions/{found_id}")

            questions = check(response)["questions"]

            assert len(questions) == 2

            for question in questions:
                print(question)

                assert "expected_answer" not in question

            print("Expected answers correctly hidden")

            print("\n--- SUBMIT OWNERSHIP CLAIM ---")

            answers = []

            for question in questions:
                if "marking" in question["question"]:
                    answer = "Blue star sticker"

                else:
                    answer = "Brown"

                answers.append({"question_id": question["id"], "answer": answer})

            claim_data = {
                "report_id": found_id,
                "lost_report_id": lost_id,
                "message": ("This is my wallet. I lost it near the library."),
                "answers": answers,
            }

            response = student_a.post(f"{API_URL}/claims", json=claim_data)

            claim = check(response, expected_status=201)

            claim_id = claim["id"]

            print(claim)

            assert claim["status"] == "pending"

            print("\n--- DUPLICATE CLAIM TEST ---")

            response = student_a.post(f"{API_URL}/claims", json=claim_data)

            assert response.status_code == 409

            print("Duplicate claim correctly denied")

            print("\n--- GET SUBMITTED CLAIMS ---")

            response = student_a.get(f"{API_URL}/claims/mine")

            submitted = check(response)["claims"]

            assert any(item["id"] == claim_id for item in submitted)

            print("Submitted claim visible")

            print("\n--- FINDER REVIEWS CLAIM ---")

            response = student_b.get(f"{API_URL}/claims/received/{found_id}")

            received = check(response)["claims"]

            reviewed_claim = next(item for item in received if item["id"] == claim_id)

            for item in reviewed_claim["verification"]:
                print("Question:", item["question"])

                print("Expected:", item["expected_answer"])

                print("Submitted:", item["submitted_answer"])

            print("\n--- CLAIMANT PRIVACY TEST ---")

            response = student_a.get(f"{API_URL}/claims/{claim_id}")

            claimant_view = check(response)

            for item in claimant_view["verification"]:
                assert "expected_answer" not in item

            print("Private answers protected")

            print("\n--- UNAUTHORIZED APPROVAL ---")

            response = student_a.patch(
                f"{API_URL}/claims/{claim_id}", json={"action": "approve"}
            )

            assert response.status_code == 403

            print("Claimant cannot approve own claim")

            print("\n--- APPROVE CLAIM ---")

            response = student_b.patch(
                f"{API_URL}/claims/{claim_id}",
                json={"action": "approve", "note": ("Ownership details verified")},
            )

            approved = check(response)

            print(approved)

            assert approved["status"] == "approved"

            print("\n--- UNAUTHORIZED COMPLETION ---")

            response = student_b.patch(
                f"{API_URL}/claims/{claim_id}", json={"action": "complete"}
            )

            assert response.status_code == 403

            print("Only claimant can confirm recovery")

            print("\n--- CONFIRM RECOVERY ---")

            response = student_a.patch(
                f"{API_URL}/claims/{claim_id}", json={"action": "complete"}
            )

            completed = check(response)

            print(completed)

            assert completed["status"] == "completed"

            print("\n--- VERIFY REPORT CLOSURE ---")

            response = student_a.get(f"{API_URL}/reports/{lost_id}")

            lost_report = check(response)

            response = student_b.get(f"{API_URL}/reports/{found_id}")

            found_report = check(response)

            print("Lost report:", lost_report["status"])
            print("Found report:", found_report["status"])

            assert lost_report["status"] == "recovered"
            assert found_report["status"] == "recovered"

    finally:
        auth_a.auth.sign_out()
        auth_b.auth.sign_out()

    print("\nAll claim smoke tests passed!")


if __name__ == "__main__":
    main()
