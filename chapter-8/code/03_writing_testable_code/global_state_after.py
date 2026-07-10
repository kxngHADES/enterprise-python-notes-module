"""
AFTER: Dependency injection instead of global state.

Changes:
1. Config is a dataclass, passed explicitly
2. UserRepository receives Config in its constructor
3. send_notification also takes Config as parameter
4. Tests can easily create their own Config with test values
"""
from dataclasses import dataclass


@dataclass
class Config:
    """Application configuration — a plain object, not global state."""
    database_url: str = "localhost:5432"
    api_key: str = "prod-key-12345"
    debug_mode: bool = False


class UserRepository:
    """Repository that fetches users from a database."""

    def __init__(self, config: Config):
        self.config = config  # Stored, not referenced globally

    def fetch_all(self) -> list[dict]:
        print(f"Connecting to database at {self.config.database_url}")
        return [{"id": 1, "name": "Alice"}]

    def fetch_by_id(self, user_id: int) -> dict | None:
        print(f"Connecting to database at {self.config.database_url}")
        users = self.fetch_all()
        for user in users:
            if user["id"] == user_id:
                return user
        return None


def send_notification(user_email: str, message: str, config: Config) -> bool:
    """Sends a notification using the provided config."""
    print(f"Sending notification via API key: {config.api_key}")
    if config.debug_mode:
        print(f"  [DEBUG] Would send to {user_email}: {message}")
    return True


if __name__ == "__main__":
    config = Config()
    repo = UserRepository(config)
    users = repo.fetch_all()
    print(f"Found {len(users)} users")

    send_notification("user@example.com", "Welcome!", config)
