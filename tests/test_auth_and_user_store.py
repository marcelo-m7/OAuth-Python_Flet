import types
import unittest

from src.auth import AuthService
from src.config import AppConfig, GitHubOAuthConfig
from src.user_store import ACTIVE_USER_STORAGE_KEY, AppUser, UserStore


class FakeStorage:
    def __init__(self):
        self.data = {}

    def get(self, key):
        return self.data.get(key)

    def set(self, key, value):
        self.data[key] = value

    def remove(self, key):
        self.data.pop(key, None)


class FakePage:
    def __init__(self):
        self.client_storage = FakeStorage()
        self.auth = None
        self.logged_out = False

    def logout(self):
        self.logged_out = True


class UserStoreTests(unittest.TestCase):
    def test_upsert_user_sets_active_user(self):
        page = FakePage()
        store = UserStore(page)
        user = AppUser("1", "octocat", "Octo Cat", "octo@example.com", "")
        store.upsert_user(user)
        self.assertEqual(page.client_storage.get(ACTIVE_USER_STORAGE_KEY), "1")
        self.assertEqual(store.get_active_user().login, "octocat")


class AuthServiceTests(unittest.TestCase):
    def setUp(self):
        self.page = FakePage()
        self.config = AppConfig(
            github_oauth=GitHubOAuthConfig(
                client_id="client",
                client_secret="secret",
                redirect_uri="https://example.com/oauth_callback",
            ),
            fernet_key="a" * 44,
            host="0.0.0.0",
            port=8080,
        )
        self.service = AuthService(self.page, self.config)

    def test_handle_login_event_creates_user(self):
        self.page.auth = types.SimpleNamespace(
            user=types.SimpleNamespace(
                id="42",
                name="The Octocat",
                data={"login": "octocat", "email": "octo@example.com", "avatar_url": "https://img"},
            )
        )
        event = types.SimpleNamespace(error="", error_description="")
        result = self.service.handle_login_event(event)
        self.assertIsNone(result.error_message)
        self.assertTrue(result.is_new_user)
        self.assertEqual(result.user.login, "octocat")
        self.assertEqual(self.service.user_store.get_active_user().user_id, "42")

    def test_handle_login_event_maps_state_error(self):
        event = types.SimpleNamespace(error="invalid_grant", error_description="bad_verification_code")
        result = self.service.handle_login_event(event)
        self.assertIn("start the sign-in flow again", result.error_message)


if __name__ == "__main__":
    unittest.main()
