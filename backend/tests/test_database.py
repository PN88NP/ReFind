from app.core.database import get_database


def main():

    database = get_database()

    response = database.table("campus_locations").select("*").execute()

    print("\n--- DATABASE CONNECTION ---")

    print("Supabase connected successfully")

    print("\n--- CAMPUS LOCATIONS ---")

    for location in response.data:
        print(location["name"])

    assert len(response.data) > 0, "No campus locations found"

    print("\nDatabase smoke test passed!")


if __name__ == "__main__":
    main()
