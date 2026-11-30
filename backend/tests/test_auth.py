from getpass import getpass

from app.core.database import get_auth_client


def main():

    email = input("Email: ")
    password = getpass("Password: ")

    client = get_auth_client()

    response = client.auth.sign_in_with_password({"email": email, "password": password})

    if not response.user or not response.session:
        raise RuntimeError("Authentication failed")

    print("\nLogin successful")

    print("User ID:", response.user.id)

    print("Email:", response.user.email)

    print("Access token generated:", bool(response.session.access_token))

    client.auth.sign_out()

    print("Authentication smoke test passed!")


if __name__ == "__main__":
    main()
