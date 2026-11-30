import httpx

from tests.test_claims import check, create_report, login

API_URL = "http://127.0.0.1:8000/api/v1"


def send_message(client, claim_id, message):

    response = client.post(
        f"{API_URL}/messages", json={"claim_id": claim_id, "message": message}
    )

    return check(response, expected_status=201)


def get_notifications(client):

    response = client.get(f"{API_URL}/notifications", params={"limit": 100})

    return check(response)["notifications"]


def count_message_notifications(client, claim_id):

    return sum(
        item["type"] == "message" and item["claim_id"] == claim_id
        for item in get_notifications(client)
    )


def main():

    auth_a, headers_a, id_a = login("Student A")
    auth_b, headers_b, id_b = login("Student B")

    assert id_a != id_b

    try:
        with (
            httpx.Client(headers=headers_a, timeout=300) as student_a,
            httpx.Client(headers=headers_b, timeout=300) as student_b,
        ):
            print("\n--- GET ORIGINAL PREFERENCES ---")

            preferences_a = check(student_a.get(f"{API_URL}/preferences"))

            preferences_b = check(student_b.get(f"{API_URL}/preferences"))

            try:
                print("\n--- ENABLE TEST NOTIFICATIONS ---")

                for client in (student_a, student_b):
                    check(
                        client.patch(
                            f"{API_URL}/preferences",
                            json={
                                "message_notifications": True,
                                "claim_notifications": True,
                            },
                        )
                    )

                print("\n--- CREATE TEST REPORT ---")

                locations = check(student_b.get(f"{API_URL}/locations"))["locations"]

                library = next(
                    location for location in locations if location["name"] == "Library"
                )

                found = create_report(student_b, "found", library["id"])

                print("\n--- CREATE TEST CLAIM ---")

                claim = check(
                    student_a.post(
                        f"{API_URL}/claims",
                        json={
                            "report_id": found["id"],
                            "message": ("This wallet may belong to me."),
                            "answers": [],
                        },
                    ),
                    expected_status=201,
                )

                claim_id = claim["id"]

                print("Claim:", claim_id)

                print("\n--- SEND MESSAGE FROM CLAIMANT ---")

                first = send_message(
                    student_a, claim_id, "Hello, is the wallet still available?"
                )

                print(first)

                assert first["is_mine"] is True

                print("\n--- SEND MESSAGE FROM FINDER ---")

                second = send_message(
                    student_b, claim_id, "Yes, please meet at the library reception."
                )

                print(second)

                print("\n--- MESSAGE HISTORY: STUDENT A ---")

                history = check(student_a.get(f"{API_URL}/messages/{claim_id}"))

                messages = history["messages"]

                assert len(messages) == 2

                by_id = {item["id"]: item for item in messages}

                assert by_id[first["id"]]["is_mine"]
                assert not by_id[second["id"]]["is_mine"]

                for item in messages:
                    sender = "Me" if item["is_mine"] else "Finder"

                    print(sender, ":", item["message"])

                print("\n--- MESSAGE HISTORY: STUDENT B ---")

                history_b = check(student_b.get(f"{API_URL}/messages/{claim_id}"))

                assert len(history_b["messages"]) == 2

                by_id_b = {item["id"]: item for item in history_b["messages"]}

                assert not by_id_b[first["id"]]["is_mine"]
                assert by_id_b[second["id"]]["is_mine"]

                print("Sender identification correct")

                print("\n--- CONVERSATION LIST ---")

                for client in (student_a, student_b):
                    conversations = check(
                        client.get(f"{API_URL}/messages/conversations")
                    )["conversations"]

                    assert any(item["claim_id"] == claim_id for item in conversations)

                print("Conversation visible to both users")

                print("\n--- MESSAGE NOTIFICATION TEST ---")

                notifications_b = get_notifications(student_b)

                notification = next(
                    item
                    for item in notifications_b
                    if item["claim_id"] == claim_id and item["type"] == "message"
                )

                notification_id = notification["id"]

                print("Message notification received")

                print("\n--- NOTIFICATION ACCESS CONTROL ---")

                response = student_a.patch(
                    f"{API_URL}/notifications/{notification_id}/read"
                )

                assert response.status_code == 404

                print("Other user's notification protected")

                print("\n--- MARK NOTIFICATION AS READ ---")

                check(
                    student_b.patch(f"{API_URL}/notifications/{notification_id}/read")
                )

                updated = next(
                    item
                    for item in get_notifications(student_b)
                    if item["id"] == notification_id
                )

                assert updated["is_read"] is True

                print("Notification marked as read")

                print("\n--- UNREAD COUNT ---")

                unread = check(student_b.get(f"{API_URL}/notifications/unread-count"))

                print(unread)

                print("\n--- MARK ALL AS READ ---")

                check(student_b.patch(f"{API_URL}/notifications/read-all"))

                unread = check(student_b.get(f"{API_URL}/notifications/unread-count"))

                assert unread["unread_count"] == 0

                print("Unread count is zero")

                print("\n--- UPDATE THEME ---")

                preferences = check(
                    student_a.patch(f"{API_URL}/preferences", json={"theme": "dim"})
                )

                assert preferences["theme"] == "dim"

                preferences = check(student_a.get(f"{API_URL}/preferences"))

                assert preferences["theme"] == "dim"

                print("Theme preference saved")

                print("\n--- DISABLE MESSAGE NOTIFICATIONS ---")

                check(
                    student_b.patch(
                        f"{API_URL}/preferences", json={"message_notifications": False}
                    )
                )

                before = count_message_notifications(student_b, claim_id)

                send_message(student_a, claim_id, "Thank you for finding my wallet.")

                after = count_message_notifications(student_b, claim_id)

                assert before == after

                history = check(student_b.get(f"{API_URL}/messages/{claim_id}"))

                assert len(history["messages"]) == 3

                print("Message saved without notification")

                print("\n--- CLOSE CONVERSATION ---")

                withdrawn = check(
                    student_a.patch(
                        f"{API_URL}/claims/{claim_id}", json={"action": "withdraw"}
                    )
                )

                assert withdrawn["status"] == "withdrawn"

                response = student_b.post(
                    f"{API_URL}/messages",
                    json={"claim_id": claim_id, "message": "Test closed conversation"},
                )

                assert response.status_code == 409

                print("Closed conversation rejects messages")

                print("\n--- READ CLOSED CONVERSATION ---")

                history = check(student_a.get(f"{API_URL}/messages/{claim_id}"))

                assert history["can_send"] is False

                assert len(history["messages"]) == 3

                print("Previous messages remain available")

            finally:
                print("\n--- RESTORE ORIGINAL PREFERENCES ---")

                for client, original in [
                    (student_a, preferences_a),
                    (student_b, preferences_b),
                ]:
                    settings = {
                        key: original[key]
                        for key in [
                            "theme",
                            "message_notifications",
                            "claim_notifications",
                        ]
                        if original.get(key) is not None
                    }

                    check(client.patch(f"{API_URL}/preferences", json=settings))

    finally:
        auth_a.auth.sign_out()
        auth_b.auth.sign_out()

    print("\nAll communication smoke tests passed!")


if __name__ == "__main__":
    main()
