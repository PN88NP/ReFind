import httpx

from tests.test_claims import check, create_report, login

API_URL = "http://127.0.0.1:8000/api/v1"


def main():

    auth_a, headers_a, id_a = login("Student A")

    auth_b, headers_b, id_b = login("Student B")

    auth_admin, headers_admin, id_admin = login("Administrator")

    assert len({id_a, id_b, id_admin}) == 3

    try:
        with (
            httpx.Client(headers=headers_a, timeout=300) as student_a,
            httpx.Client(headers=headers_b, timeout=300) as student_b,
            httpx.Client(headers=headers_admin, timeout=300) as admin,
        ):
            print("\n--- STUDENT DASHBOARD ---")

            dashboard = check(student_a.get(f"{API_URL}/dashboard/student"))

            for key, value in dashboard.items():
                if not isinstance(value, list):
                    print(key, ":", value)

            assert "total_reports" in dashboard
            assert "potential_matches" in dashboard

            print("\n--- ADMIN ACCESS CONTROL ---")

            for endpoint in [
                "/dashboard/admin",
                "/admin/reports",
                "/admin/users",
                "/admin/audit-logs",
            ]:
                response = student_a.get(f"{API_URL}{endpoint}")

                assert response.status_code == 403

            print("Student admin access denied")

            print("\n--- ADMIN DASHBOARD ---")

            dashboard_admin = check(admin.get(f"{API_URL}/dashboard/admin"))

            for key, value in dashboard_admin.items():
                if not isinstance(value, list):
                    print(key, ":", value)

            assert dashboard_admin["registered_students"] >= 2

            print("\n--- ADMIN USER LIST ---")

            users = check(admin.get(f"{API_URL}/admin/users"))

            print("Registered accounts:", users["total"])

            assert users["total"] >= 3

            print("\n--- PROFILE TEST ---")

            original = check(student_a.get(f"{API_URL}/profile"))

            try:
                updated = check(
                    student_a.patch(
                        f"{API_URL}/profile",
                        json={
                            "full_name": "Test Student",
                            "department": "AIML",
                            "semester": 3,
                        },
                    )
                )

                assert updated["department"] == "AIML"
                assert updated["semester"] == 3

                print("Profile successfully updated")

                print("\n--- PRIVILEGE ESCALATION TEST ---")

                response = student_a.patch(f"{API_URL}/profile", json={"role": "admin"})

                assert response.status_code == 422

                print("Role modification blocked")

            finally:
                original_updates = {
                    key: original[key]
                    for key in ["full_name", "department", "semester"]
                    if original.get(key) not in (None, "")
                }

                if original_updates:
                    check(student_a.patch(f"{API_URL}/profile", json=original_updates))

            print("\n--- CREATE TEST REPORT ---")

            locations = check(student_a.get(f"{API_URL}/locations"))["locations"]

            library = next(
                location for location in locations if location["name"] == "Library"
            )

            report = create_report(student_a, "lost", library["id"])

            report_id = report["id"]

            print("\n--- UNAUTHORIZED REPORT CLOSURE ---")

            response = student_b.patch(
                f"{API_URL}/reports/{report_id}/close",
                json={"reason": "Unauthorized test"},
            )

            assert response.status_code == 403

            print("Unauthorized closure denied")

            print("\n--- OWNER CLOSES REPORT ---")

            closed = check(
                student_a.patch(
                    f"{API_URL}/reports/{report_id}/close",
                    json={"reason": "Testing report closure"},
                )
            )

            assert closed["status"] == "closed"

            print("Report closed successfully")

            print("\n--- ADMIN MODERATION TEST ---")

            report_b = create_report(student_b, "found", library["id"])

            moderated = check(
                admin.patch(
                    f"{API_URL}/admin/reports/{report_b['id']}/close",
                    json={"reason": "Test moderation"},
                )
            )

            assert moderated["status"] == "closed"

            print("Administrator closed report")

            print("\n--- AUDIT LOG TEST ---")

            logs = check(admin.get(f"{API_URL}/admin/audit-logs"))["logs"]

            assert any(
                log["entity_id"] == report_b["id"] and log["action"] == "close_report"
                for log in logs
            )

            print("Moderation action recorded")

            print("\n--- VERIFY ADMIN REPORT LIST ---")

            reports = check(
                admin.get(f"{API_URL}/admin/reports", params={"status": "closed"})
            )

            assert any(item["id"] == report_b["id"] for item in reports["reports"])

            print("Closed report visible to administrator")

            print("\n--- UNAUTHENTICATED ACCESS TEST ---")

            response = httpx.get(f"{API_URL}/dashboard/student")

            assert response.status_code == 401

            print("Unauthenticated access denied")

    finally:
        auth_a.auth.sign_out()
        auth_b.auth.sign_out()
        auth_admin.auth.sign_out()

    print("\nAll dashboard smoke tests passed!")


if __name__ == "__main__":
    main()
