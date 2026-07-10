"""
BEFORE: Code that depends on global state.

Problem: Global config means tests can't use different settings
without modifying the module, which affects ALL tests.
"""

# Global module-level state — any test can modify it for everyone
DATABASE_URL = "localhost:5432"
API_KEY = "prod-key-12345"
DEBUG_MODE = False


class UserRepository:
    """Repository that fetches users from a database."""

    def fetch_all(self) -> list[dict]:
        # Relies on global DATABASE_URL
        print(f"Connecting to database at {DATABASE_URL}")

        # In a real app this would do:
        # import psycopg2
        # conn = psycopg2.connect(DATABASE_URL)
        # cursor = conn.cursor()
        # cursor.execute("SELECT * FROM users")
        # return cursor.fetchall()

        return [{"id": 1, "name": "Alice"}]

    def fetch_by_id(self, user_id: int) -> dict | None:
        print(f"Connecting to database at {DATABASE_URL}")
        # Simulated DB lookup
        users = self.fetch_all()
        for user in users:
            if user["id"] == user_id:
                return user
        return None


def send_notification(user_email: str, message: str) -> bool:
    """Sends a notification using the global API key."""
    # Uses global API_KEY
    print(f"Sending notification via API key: {API_KEY}")
    # In production: requests.post("https://api.example.com/notify",
    #                             headers={"Authorization": API_KEY}, ...)
    return True


if __name__ == "__main__":
    repo = UserRepository()
    users = repo.fetch_all()
    print(f"Found {len(users)} users")

    send_notification("user@example.com", "Welcome!")
